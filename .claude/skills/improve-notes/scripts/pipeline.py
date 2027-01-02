#!/usr/bin/env python3
"""개념노트 개선 파이프라인. 노트 한 장을 네 로봇이 나눠 처리하고, 이 코드는 순서와 통과 조건만 강제한다.

  ① 진단        reviewer(진단 채점) + 측정용 면접관·채점자 → prescription.md
  ② 개선        note-editor
  ③ 자동 검사   코드 검사 + reviewer(그림 확인, 변경 검토) + 숨긴 질문 커버리지
               실패하면 실패 사유를 들고 ②로 (최대 2회)
  ④ 출처 확인   source-verifier (Opus)
  ⑤ 마무리      finisher: 범위 정리 + 출처에 맞추기

로봇의 지시문·모델·도구는 노트 레포의 .claude/agents/<이름>.md 가 원본이다. 이 파일은 그 내용을 읽어 쓴다.
측정용 지시문(면접관·답변 가능성·루브릭)은 이 스킬 폴더의 prompts/ 와 rubric/, 데이터는 레포의 eval/ 에 있다.

질문 은행을 둘로 나눈다 (Goodhart 방지)
  측정용(숨김)  questions/<id>.json        개선·마무리 로봇은 읽지 못한다 (HIDE). 전후 커버리지 측정에만 쓴다.
  힌트용        questions-hint/<id>.json   측정용과 겹치지 않는 질문. 처방에 "부족한 곳"으로 들어간다.

노트별 작업 기록은 pipeline/<id>/, 전체 진행은 pipeline/progress.json. 개선 전 원본은 노트 레포의 git 태그 before-improve.

예시
  python3 .claude/skills/improve-notes/scripts/pipeline.py batch --subject common-server --jobs 4
  python3 .claude/skills/improve-notes/scripts/pipeline.py batch common-server/unit03.md
  python3 .claude/skills/improve-notes/scripts/pipeline.py status
"""
import argparse, fcntl, json, os, re, subprocess, sys, threading, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run  # noqa: E402
sys.path.insert(0, str(run.ROOT / "tools"))
import check_note  # noqa: E402
from run import ROOT, NOTES, EVAL, PROMPTS, claude, dump, note_id, note_title, CHAPTERS  # noqa: E402

PIPE = EVAL / "pipeline"
HINT = EVAL / "questions-hint"
PROGRESS = PIPE / "progress.json"
AGENTS = ROOT / ".claude" / "agents"
MEASURE = "sonnet"  # 측정(질문 만들기·커버리지 채점) 모델. 로봇 모델은 .claude/agents 에서 정한다
LOCK = threading.Lock()
STOP = threading.Event()  # 사용 한도에 걸리면 켜진다. 켜진 뒤에는 새 노트를 시작하지 않는다
LIMIT = re.compile(r"hit your (weekly |session )?limit|usage limit|rate limit|limit reached", re.I)
VERIFY_MODEL = None  # ④ 출처 확인 모델 덮어쓰기 (--verify-model). None이면 source-verifier.md의 model

class LimitHit(RuntimeError):
    """사용 한도. 노트 탓이 아니므로 '오류'로 덮지 않고 원래 상태를 지킨다."""
# 로봇은 eval/ 전체를 읽지 못한다. 숨긴 질문(questions/)뿐 아니라 작업 기록(pipeline/<노트>/의 커버리지 결과)에도
# 질문과 답이 들어 있기 때문이다. 로봇에게 필요한 내용은 모두 메시지로 넘긴다. (Read 규칙은 Grep·Glob에도 적용)
HIDE = f"Read(/{EVAL}/**)"
IMG_URL = "https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/"
ASCII_ART = re.compile(r"[─│┌┐└┘├┤┬┴┼═║▶►◀◄]|-{3,}>|<-{3,}|={3,}>")

# ---------------------------------------------------------------- 공통

def rel(f):
    return run.note_rel(f)

def wd(f):
    d = PIPE / note_id(f)
    d.mkdir(parents=True, exist_ok=True)
    return d

# 개선 전 원본은 git 태그 before-improve(개선 시작 직전 커밋)에서 읽는다. 개선본을 커밋해도 원본 기준이 바뀌지 않게 하려는 것이다.
# 태그 뒤에 새로 만든 유닛은 HEAD에서 읽는다.
BASE = "before-improve" if subprocess.run(["git", "rev-parse", "-q", "--verify", "refs/tags/before-improve"],
                                          cwd=ROOT, capture_output=True).returncode == 0 else "HEAD"

def git_text(f):
    for ref in (BASE, "HEAD"):
        try:
            return run.git_show(ref, rel(f))
        except subprocess.CalledProcessError:
            pass
    raise subprocess.CalledProcessError(128, "git show", f"{rel(f)}: {BASE}·HEAD 어디에도 없음")

def head_text(f):
    return git_text(f)

def scope_map(f):
    """이 노트가 다루지 말아야 할 범위: 같은 과목 다른 유닛이 이미 다루는 절 + 전 과목 유닛 주제표."""
    L = [f"## 같은 과목({f.parent.name})의 다른 유닛이 다루는 내용 (원본 기준 절 제목)", ""]
    for g in sorted(f.parent.glob("unit*.md")):
        if g == f:
            continue
        try:
            t = git_text(g)
        except subprocess.CalledProcessError:
            t = g.read_text()
        title = next((l[3:].strip() for l in t.splitlines() if l.startswith("## ")), g.stem)
        secs = [re.sub(r"^###\s*", "", l).strip() for l in strip_code(t).splitlines() if l.startswith("### ")]
        L.append(f"- **{g.stem} {title}**: " + " · ".join(secs))
    cm = (ROOT / "CLAUDE.md").read_text()
    # 주제표는 표 원문 대신 한 줄씩 압축해 넘긴다 (같은 정보, 약 29% 짧음). 이 지도는 편집·검사·마무리마다 반복 전송된다.
    topic, subj, rows = cm[cm.index("## 10. Subject Unit Topic Map"):], "", []
    for line in topic.splitlines():
        m = re.match(r"### (\S+)", line)
        if m:
            subj = m.group(1)
            continue
        m = re.match(r"\| (unit\d+) \| (.+?) \|", line)
        if m:
            rows.append(f"{subj}/{m.group(1)} {m.group(2).strip()}")
    L += ["", "## 전 과목 유닛 주제표", "", "\n".join(rows) if rows else topic]
    return "\n".join(L)

def sha_file(p):
    import hashlib
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()[:16] if Path(p).exists() else ""

def load(p, default=None):
    return json.loads(p.read_text()) if p.exists() else default

def set_progress(f, **kw):
    """배치와 재판정 같은 여러 프로세스가 동시에 써도 기록이 사라지지 않게 파일 잠금을 걸고, 다 쓴 뒤 한 번에 바꿔 끼운다."""
    PIPE.mkdir(parents=True, exist_ok=True)
    with LOCK, open(PIPE / ".progress.lock", "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        pr = load(PROGRESS, {})
        pr.setdefault(rel(f), {}).update(kw, updated=time.strftime("%Y-%m-%d %H:%M"))
        tmp = PROGRESS.with_suffix(".tmp")
        tmp.write_text(json.dumps(pr, ensure_ascii=False, indent=2))
        os.replace(tmp, PROGRESS)

def plain_blocks(text):
    """언어 표시가 없는 코드블록의 내용. 여는/닫는 울타리를 줄 단위로 추적한다."""
    blocks, cur, lang = [], None, None
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("```"):
            if cur is None:
                cur, lang = [], s[3:].strip()
            else:
                if not lang:
                    blocks.append("\n".join(cur))
                cur = None
            continue
        if cur is not None:
            cur.append(line)
    return blocks

def strip_code(text):
    """코드블록을 지운 본문 (코드 안의 # 주석을 헤딩으로 오인하지 않게)."""
    out, inside = [], False
    for line in text.splitlines():
        if line.strip().startswith("```"):
            inside = not inside
            continue
        if not inside:
            out.append(line)
    return "\n".join(out)

def is_haeyo(text):
    """해요체로 쓴 노트인가 (docs/writing-guide.md). 본문 문장의 끝이 '~요.'인 쪽이 더 많으면 그렇다."""
    t = strip_code(text)
    return len(re.findall(r"요[.?](?=\s|$)", t)) > len(re.findall(r"다\.(?=\s|$)", t))

ANCHOR = re.compile(r'^<a id="([^"]*)"></a>\s*$', re.M)

def app_issues(f, text):
    """앱 화면 규칙 (CLAUDE.md §4·§7-2). 태그·표·수식·alt는 tools/check_note.py가, ❗️와 절 이름은 여기서 본다.
    해요체 노트는 말투·용어·코드 폭도 함께 본다. 로봇이 쓴 코드를 확인 없이 실행하지 않도록 --no-run."""
    r = subprocess.run([sys.executable, str(ROOT / "tools/check_note.py"), "--no-run" if is_haeyo(text) else "--render", str(f)],
                       capture_output=True, text=True)
    out = []
    if r.returncode:
        found = [x.strip() for x in r.stdout.splitlines()[1:] if not x.strip().startswith("안내")]
        out.append("노트 검사(check_note.py): " + " / ".join((found or [r.stderr[-300:]])[:12]))
    if not is_haeyo(text):  # "~다" 노트도 용어집(docs/glossary/)을 따른다. 해요체 노트는 위에서 이미 봤다
        words, keep = check_note.banned(f)
        terms = [f"{n}행 {m}" for n, l in enumerate(text.splitlines(), 1) for m in check_note.wrong_terms(l, words, keep)]
        if terms:
            out.append(f"용어집과 다른 말 {len(terms)}곳: " + " / ".join(terms[:30]))
    lines = [l for l in strip_code(text).splitlines() if l.strip()]
    bang = sum(l.startswith("❗") for l in lines)
    if bang:
        out.append(f"❗️ 경고 {bang}개 남음: `> ⚠️` 상자로 바꾼다")
    bare = [l[4:] for prev, l in zip([""] + lines, lines) if l.startswith("### ") and not ANCHOR.match(prev)]
    if bare:
        out.append('절 이름 없음 (### 바로 위에 <a id="영어-이름"></a>): ' + " / ".join(bare[:12]))
    gone = set(ANCHOR.findall(head_text(f))) - set(ANCHOR.findall(text))
    if gone:
        out.append("원래 있던 절 이름이 사라지거나 바뀜: " + ", ".join(sorted(gone)))
    return out

def ascii_art_blocks(text):
    """언어 없는 코드블록 중 상자·선 문자로 그린 도식. 단계별 값 추적(→ 한 개짜리)은 허용한다."""
    return [b for b in plain_blocks(text) if ASCII_ART.search(b)]

# ---------------------------------------------------------------- 질문 은행

def hint_bank(f, model):
    dest = HINT / f"{note_id(f)}.json"
    if dest.exists():
        return load(dest), 0.0
    hidden, c0 = run.questions_for(f, model)
    avoid = "\n".join(f"- {q['text']}" for q in hidden["questions"])
    user = (f"과목(챕터): {CHAPTERS.get(f.parent.name, f.parent.name)}\n유닛 주제: {note_title(f.read_text())}{run.scope_hint(f)}\n\n"
            f"아래 질문은 다른 면접관이 이미 했다. 이 질문들과 같은 것을 묻지 말고, 같은 주제의 다른 측면을 물어라.\n{avoid}")
    out, c1 = claude((PROMPTS / "interviewer.md").read_text(), user, run.Q_SCHEMA, model)
    qs = []
    for i, ch in enumerate(out["chains"], 1):
        qs.append({"id": f"h{i}", "depth": 0, "text": ch["question"]})
        for j, fu in enumerate(ch["followups"], 1):
            qs.append({"id": f"h{i}-f{j}", "depth": j, "text": fu})
    bank = {"note": rel(f), "role": "hint", "model": model, "questions": qs}
    dump(dest, bank)
    return bank, c0 + c1

def coverage_of(text, bank, model):
    qtext = "\n".join(f"[{q['id']}] {q['text']}" for q in bank["questions"])
    out, cost = claude((PROMPTS / "answerability.md").read_text(),
                       f"<note>\n{text}\n</note>\n\n<questions>\n{qtext}\n</questions>", run.A_SCHEMA, model)
    w = {"full": 1.0, "partial": 0.5, "none": 0.0}
    ans = {a["id"]: a for a in out["answers"]}
    rows = [{**q, **{k: ans.get(q["id"], {}).get(k, "") for k in ("verdict", "evidence", "missing")}} for q in bank["questions"]]
    scored = [r for r in rows if r["verdict"] in w]
    return {"coverage": round(sum(w[r["verdict"]] for r in scored) / max(len(scored), 1), 3), "answers": rows}, cost


def coverage_cached(f, text, bank, model):
    """노트 본문이 그대로면 커버리지를 다시 재지 않는다. 재판정은 노트를 고치지 않으므로, 이 캐시가 없으면
    같은 본문에 같은 질문을 또 보내고 판정 잡음만 새로 생긴다."""
    import hashlib
    key = hashlib.sha256(text.encode()).hexdigest()[:16]
    dest = wd(f) / f"coverage-after-{key}.json"
    if dest.exists():
        return load(dest), 0.0
    res, cost = coverage_of(text, bank, model)
    dump(dest, res)
    return res, cost

# ---------------------------------------------------------------- 로봇 부르기

def ctx(f, stage):
    """토큰 기록(usage.jsonl)에 남길 노트·단계 이름. 스레드마다 따로 둔다."""
    run.CTX.note, run.CTX.stage = rel(f), stage

def load_agent(name):
    """.claude/agents/<name>.md → (설정, 지시문). 설정의 model·tools가 이 로봇의 모델과 도구다."""
    t = (AGENTS / f"{name}.md").read_text()
    m = re.match(r"---\n(.*?)\n---\n", t, re.S)
    meta = {k.strip(): v.strip() for k, v in (l.split(":", 1) for l in m.group(1).splitlines() if ":" in l)}
    meta["tools"] = [x.strip() for x in meta.get("tools", "").split(", ") if x.strip()]
    body = re.sub(r"<!--.*?-->\s*", "", t[m.end():], flags=re.S).strip()
    return meta, body

def stream_result(stdout):
    """stream-json 출력에서 마지막 결과를 꺼내고, 도구 호출마다 (이름, 대상, 결과 글자 수)를 _tools에 붙인다.
    토큰이 어느 도구 결과에서 불어나는지 보려고 넣었다 (2026-12-20)."""
    uses, tools, res = {}, [], None
    for line in stdout.splitlines():
        if not line.startswith("{"):
            continue
        d = json.loads(line)
        if d.get("type") == "assistant":
            for c in d["message"].get("content", []):
                if c.get("type") == "tool_use":
                    inp = c.get("input") or {}
                    uses[c["id"]] = [c["name"], str(inp.get("file_path") or inp.get("url") or inp.get("pattern") or inp.get("query") or inp.get("command") or "")[:80]]
        elif d.get("type") == "user":
            for c in d["message"].get("content", []) if isinstance(d["message"].get("content"), list) else []:
                if isinstance(c, dict) and c.get("type") == "tool_result" and c.get("tool_use_id") in uses:
                    tools.append(uses[c["tool_use_id"]] + [len(json.dumps(c.get("content"), ensure_ascii=False))])
        elif d.get("type") == "result":
            res = d
    if res is None:
        raise json.JSONDecodeError("결과 없음", stdout[:200], 0)
    res["_tools"] = [t for t in tools if t[0] != "StructuredOutput"]
    return res

def agent(name, user, schema, tools=None, timeout=1800, model=None):
    """로봇 한 번 호출. tools=[]면 도구 없이 판정만 한다. 로봇은 노트 레포에서 작업하고 eval/을 못 읽는다."""
    meta, body = load_agent(name)
    tools = meta["tools"] if tools is None else tools
    edits = any(t.split("(")[0] in ("Edit", "Write") for t in tools)
    cmd = ["claude", "-p", "--output-format", "stream-json", "--verbose", "--json-schema", json.dumps(schema, ensure_ascii=False),
           "--model", model or meta["model"], "--no-session-persistence", "--setting-sources", "",
           "--tools", ",".join(sorted({t.split("(")[0] for t in tools})), "--disallowedTools", HIDE] + run.NOMCP
    if tools:
        cmd += ["--allowedTools", ",".join(tools)]
    cmd += ["--permission-mode", "acceptEdits", "--append-system-prompt", body] if edits else ["--system-prompt", body]
    last = None
    for attempt in range(1 if edits else 3):
        # 도구 없는 판정은 한 턴이라 캐시를 다시 읽지 않는다 → 캐시를 꺼서 쓰기 비용 2배를 피한다 (run.NOCACHE 설명)
        r = subprocess.run(cmd, input=user, capture_output=True, text=True, cwd=ROOT, timeout=timeout,
                           env=run.NOCACHE if not tools else run.ISOLATED)
        try:
            out = stream_result(r.stdout)
            run.log_usage(name, model or meta["model"], out)
            if not out.get("is_error") and out.get("structured_output") is not None:
                return out["structured_output"], float(out.get("total_cost_usd") or 0), out
            last = out.get("result")
        except json.JSONDecodeError:
            last = (r.stderr or r.stdout)[:500]
        if LIMIT.search(str(last)):
            STOP.set()
            raise LimitHit(f"{name} 사용 한도: {str(last)[:200]}")
        time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"{name} 실패: {str(last)[:300]}")

# ---------------------------------------------------------------- ① 진단 (reviewer)

F_SCHEMA = {"type": "object", "required": ["facts"], "properties": {"facts": {"type": "array", "items": {"type": "string"}}}}

def facts_before(f):
    """고치기 전 노트의 원자적 사실 목록. ③에서 남았는지 대조한다."""
    dest = wd(f) / "facts-before.json"
    if dest.exists():
        return load(dest), 0.0
    out, cost, _ = agent("reviewer", f"## 작업: 사실 뽑기\n\n<note>\n{head_text(f)}\n</note>", F_SCHEMA, tools=[])
    facts = [{"id": f"F{i}", "text": t} for i, t in enumerate(out["facts"], 1)]
    dump(dest, facts)
    return facts, cost

def diagnose(f):
    ctx(f, "diagnose")
    d = wd(f)
    text = f.read_text()
    cost = 0.0
    hb, c = hint_bank(f, MEASURE); cost += c
    cov, c = coverage_of(text, hb, MEASURE); cost += c
    rtext, ids = run.load_rubric("v2")
    judge, c, _ = agent("reviewer", f"## 작업: 진단 채점\n\n<rubric>\n{rtext}\n</rubric>\n\n<note>\n{text}\n</note>",
                        run.judge_schema(ids), tools=[]); cost += c
    dm = run.delivery_metrics(text)
    diag = {"note": rel(f), "lines": len(text.splitlines()), "delivery": dm, "ascii_art": ascii_art_blocks(text),
            "plain_blocks": [b for b in plain_blocks(text) if b not in ascii_art_blocks(text)],
            "hint_coverage": cov["coverage"], "gaps": [a for a in cov["answers"] if a["verdict"] != "full"],
            "judge": {c_["id"]: {"score": c_["score"], "reasoning": c_["reasoning"]} for c_ in judge["criteria"]},
            "suspicious": judge["suspicious_claims"], "cost_usd": round(cost, 4)}
    dump(d / "diagnosis.json", diag)
    (d / "prescription.md").write_text(prescription(diag))
    return diag

def prescription(dg):
    L = [f"# 처방: {dg['note']}", "", f"현재 {dg['lines']}줄 (목표 80–200줄)", ""]
    if dg["ascii_art"]:
        L += [f"## 1. 글자 그림 {len(dg['ascii_art'])}개를 실제 그림으로 교체", ""]
        for i, b in enumerate(dg["ascii_art"], 1):
            L += [f"**글자 그림 {i}** (앞 3줄)", "```", "\n".join(b.splitlines()[:3]), "```", ""]
    else:
        L += ["## 1. 그림", "", "상자 문자로 그린 글자 그림은 없음.", ""]
    if dg["plain_blocks"]:
        L += [f"**언어 표시 없는 코드블록 {len(dg['plain_blocks'])}개**: 흐름·상태·구조를 그린 도식이면 실제 그림으로 바꾸고, "
              "단계별 값 추적·명령 출력·형식 예시면 그대로 둔다.", ""]
        for b in dg["plain_blocks"]:
            L += ["```", "\n".join(b.splitlines()[:3]), "```", ""]
    L += ["상호작용·시간 순서·상태 변화를 글로만 설명하는 곳이 있으면 그림을 추가한다.", ""]
    dm = dg["delivery"]
    L += ["## 2. 전달", "",
          f"- 서술 문단 평균 {dm['prose_para_avg']}자, 불릿 비율 {dm['bullet_ratio']}",
          f"- 가장 넓은 표 {dm['max_table_cols']}열 (목표 3열 이하), 60자 넘는 코드 줄 비율 {dm['long_code_ratio']}",
          f"- 회피성 문장 {dm['hedges']}개 (목표 0)", ""]
    L += ["## 3. 꼬리질문 대비: 이 노트만으로 답하지 못한 질문", "",
          "질문을 노트에 옮기지 말고, 답할 수 있는 원리·이유·조건을 본문에 녹인다. 범위 밖이면 무시한다.", ""]
    for g in dg["gaps"]:
        L.append(f"- [{g['verdict']}] {g['text']} → 부족: {g['missing']}")
    L += ["", "## 4. 내용 진단 (2점 미만 항목)", ""]
    for k, v in dg["judge"].items():
        if v["score"] < 2:
            L.append(f"- **{k}** {v['score']}/2: {v['reasoning']}")
    if dg["suspicious"]:
        L += ["", "## 5. 확인이 필요한 문장 (1차 출처로 확인 후 맞으면 유지, 틀리면 수정, 확인 불가면 삭제)", ""]
        L += [f"- {s}" for s in dg["suspicious"]]
    return "\n".join(L) + "\n"

# ---------------------------------------------------------------- ② 개선 (note-editor)

IMPROVE_SCHEMA = {"type": "object", "required": ["summary", "removed_facts", "corrected_facts", "added_facts", "diagrams", "new_sections"],
    "properties": {"summary": {"type": "string"},
        "removed_facts": {"type": "array", "items": {"type": "object", "required": ["fact", "reason"],
            "properties": {"fact": {"type": "string"}, "reason": {"type": "string"}}}},
        "corrected_facts": {"type": "array", "items": {"type": "object", "required": ["before", "after", "source"],
            "properties": {"before": {"type": "string"}, "after": {"type": "string"}, "source": {"type": "string"}}}},
        "added_facts": {"type": "array", "items": {"type": "object", "required": ["fact", "source"],
            "properties": {"fact": {"type": "string"}, "source": {"type": "string"}}}},
        "diagrams": {"type": "array", "items": {"type": "string"}},
        "new_sections": {"type": "array", "items": {"type": "object", "required": ["title", "reason"],
            "properties": {"title": {"type": "string"}, "reason": {"type": "string"}}}}}}

def line_cap(f):
    """분량 상한: 원본의 1.3배와 250줄 중 큰 값. 블라인드 비교 30에서 '간결하다'를 고른 쌍이 1개뿐이었고,
    200줄 넘는 노트가 63→162개로 늘었다. 새 개념이 필요한지는 계속 검사관이 따로 본다 (2026-12-20)."""
    return max(250, round(len(head_text(f).splitlines()) * 1.3))

def improve(f, attempt, feedback=""):
    ctx(f, f"improve-{attempt}")
    d = wd(f)
    n0, cap = len(head_text(f).splitlines()), line_cap(f)
    facts, fcost = facts_before(f)  # 처음이면 여기서 뽑는다 (검사는 캐시를 쓴다)
    keep = "\n".join(f"- [{x['id']}] {x['text']}" for x in facts)
    user = (f"개선할 노트: `{run.repo_path(f)}`\n그림 폴더: `tools/diagram/src/{f.parent.name}/{f.stem}/`\n\n")
    if feedback:  # 재작업: 고칠 곳만 고친다. 처방·사실 목록·범위 지도는 1회차에서 이미 반영됐다
        user += (f"# 재작업 (검사 실패)\n\n노트는 이미 1회차 개선이 끝난 상태다. **기준 파일·예시를 다시 읽지 말고, 아래 실패 항목이 가리키는 곳만 "
                 f"Edit로 고친다. 노트를 처음부터 다시 쓰지 않는다.** 분량 상한 {cap}줄.\n\n{feedback}\n")
        t0 = time.time()
        out, cost, raw = agent("note-editor", user, IMPROVE_SCHEMA, timeout=2400)
        res = {**out, "cost_usd": round(cost, 4), "seconds": round(time.time() - t0), "turns": raw.get("num_turns"), "rework": True}
        dump(d / f"improve-{attempt}.json", res)
        return res
    user += (f"# 분량 예산\n\n원본 {n0}줄 → **최대 {cap}줄** (넘으면 자동 검사 실패). 늘려야 하면 원본의 반복·공식 목록 표·다른 유닛 주제부터 줄인다.\n\n"
             f"# 지켜야 할 원래 사실\n\n자동 검사가 아래 사실이 남았는지 하나씩 대조한다. 표현·위치·형식(표·그림)은 바꿔도 되지만 의미는 남긴다. "
             f"틀려서 고쳤으면 corrected_facts, 뺐으면 removed_facts에 이유와 함께 적는다. 그림으로 옮긴 사실은 그림 앞뒤 문장에 한 줄로 남긴다.\n\n{keep}\n\n"
             f"{(d / 'prescription.md').read_text()}\n\n"
            "# 다른 유닛의 범위 (중복 금지)\n\n아래 유닛이 주제로 다루는 개념은 이 노트에서 설명하지 않는다. "
            "이 노트의 흐름에 꼭 필요하면 한두 문장으로 언급하고 `(unitNN 참고)` 또는 `(<과목> unitNN 참고)`로 넘긴다. "
            "처방의 꼬리질문 중 답이 다른 유닛의 주제인 질문은 채우지 않는다.\n\n" + scope_map(f))
    t0 = time.time()
    out, cost, raw = agent("note-editor", user, IMPROVE_SCHEMA, timeout=2400)
    cost += fcost
    res = {**out, "cost_usd": round(cost, 4), "seconds": round(time.time() - t0), "turns": raw.get("num_turns")}
    dump(d / f"improve-{attempt}.json", res)
    return res

# ---------------------------------------------------------------- ③ 자동 검사 (코드 + reviewer + 숨긴 질문)

IMG_SCHEMA = {"type": "object", "required": ["images"], "properties": {"images": {"type": "array", "items": {
    "type": "object", "required": ["path", "ok", "problems"], "properties": {
        "path": {"type": "string"}, "ok": {"type": "boolean"}, "problems": {"type": "string"}}}}}}

REDRAW = False  # 원본 없는 옛 그림을 실패로 볼지 (sourced.py가 켠다)

def diagram_source(rel):
    """그림의 원본 파일(v0 SVG·v1 JSON)이 있는가. rel은 images/ 아래 경로."""
    return any((ROOT / "tools/diagram/src" / rel).with_suffix(x).exists() for x in (".svg", ".json"))

def check_images(paths):
    """검사관이 그림을 본다. PNG는 Read 도구 대신 메시지에 직접 붙인다 (Read는 한 장에 8만–14만 토큰, 직접은 약 3천)."""
    if not paths:
        return [], 0.0
    _, body = load_agent("reviewer")
    parts = ["## 작업: 그림 확인\n\n아래 그림을 하나씩 확인하고, images의 path에는 그림 앞에 적힌 경로를 그대로 쓴다."]
    for p in paths:
        parts += [f"그림: {p}", Path(p)]
    out, cost = run.see(body, parts, IMG_SCHEMA, load_agent("reviewer")[0]["model"])
    return out["images"], cost

FACT_STATUS = ["kept", "changed", "changed_with_reason", "dropped", "dropped_with_reason"]
REVIEW_SCHEMA = {"type": "object", "required": ["facts", "concepts"], "properties": {
    "facts": {"type": "array", "items": {"type": "object", "required": ["id", "status", "note"], "properties": {
        "id": {"type": "string"}, "status": {"type": "string", "enum": FACT_STATUS}, "note": {"type": "string"}}}},
    "concepts": {"type": "array", "items": {"type": "object", "required": ["concept", "where", "verdict", "other_unit", "action", "reason"], "properties": {
        "concept": {"type": "string"}, "where": {"type": "string"},
        "verdict": {"type": "string", "enum": ["core", "useful", "out_of_scope", "duplicate"]},
        "other_unit": {"type": "string"}, "action": {"type": "string", "enum": ["keep", "shorten", "remove"]},
        "reason": {"type": "string"}}}}}}

def review(f, text, facts, report=None):
    """변경 검토 한 번: 원래 사실이 남았나 + 새로 덧붙인 개념이 필요한가. necessity.json에 개념 판정을 남긴다."""
    rep = json.dumps({k: (report or {}).get(k, []) for k in ("removed_facts", "corrected_facts", "diagrams")}, ensure_ascii=False)
    ftxt = "\n".join(f"[{x['id']}] {x['text']}" for x in facts) or "(이번에는 사실 대조 없음: facts는 빈 배열로 둔다)"
    out, cost, _ = agent("reviewer",
        f"## 작업: 변경 검토\n\n<unit>{run.repo_path(f)}</unit>\n\n<unit_map>\n{scope_map(f)}\n</unit_map>\n\n"
        f"<facts_before>\n{ftxt}\n</facts_before>\n\n<editor_report>\n{rep}\n</editor_report>\n\n"
        f"<before>\n{head_text(f)}\n</before>\n\n<after>\n{text}\n</after>", REVIEW_SCHEMA, tools=[])
    dump(wd(f) / "necessity.json", {"concepts": out["concepts"]})
    return out, cost

def to_finish(concepts):
    return [x for x in concepts if x["verdict"] in ("duplicate", "out_of_scope") and x["action"] != "keep"]

def gate(f, attempt, report=None, upto=None, prev=None, only=None):
    """only: 사실 id 목록. 복원 뒤에는 지난 검사에서 빠졌던 사실만 다시 대조한다 (나머지는 지난 검사에서 남은 것으로 확인됐고,
    복원은 목록 밖 문장을 건드리지 않는다). 커버리지도 prev 값을 쓴다: 복원은 문장을 더하기만 한다."""
    ctx(f, f"gate-{attempt}")
    d = wd(f)
    text = f.read_text()
    fails, warns, cost = [], [], 0.0
    n = len(text.splitlines()) - 2 * len(ANCHOR.findall(text))  # 절 이름과 그 아래 빈 줄은 화면에 보이지 않으므로 세지 않는다
    dm = run.delivery_metrics(text)
    n0 = len(head_text(f).splitlines()) - 2 * len(ANCHOR.findall(head_text(f)))
    # 형식 (코드로 판정). 분량은 기준이 아니다: 필요한 개념인지는 변경 검토가 본다
    cap = line_cap(f)
    if n < 60:
        fails.append(f"분량 {n}줄 (최소 60)")
    elif n > cap:
        fails.append(f"분량 {n0}→{n}줄 (상한 {cap}): 반복·공식 목록 표·다른 유닛 주제부터 줄인다")
    elif n > n0 * 1.25:
        warns.append(f"분량 {n0}→{n}줄")
    art = ascii_art_blocks(text)
    if art:
        fails.append(f"글자 그림 {len(art)}개 남음: " + " / ".join(b.splitlines()[0][:40] for b in art))
    rest = [b for b in plain_blocks(text) if b not in art]
    if rest:
        warns.append(f"언어 없는 코드블록 {len(rest)}개 (도식인지 사람 확인): " + " / ".join(b.splitlines()[0][:40] for b in rest))
    if dm["hedges"]:  # 정규식이 정상 문장("값이 다를 수 있다")에도 걸려 잘못된 탈락을 냈다 → 경고로 (2026-12-20)
        warns.append(f"회피성 표현 후보 {dm['hedges']}개 (사람 확인)")
    if re.search(r"^#{4,}\s|^#\s", strip_code(text), re.M):
        fails.append("H1 또는 H4 이하 헤딩 사용")
    fails += app_issues(f, text)
    # 그림: 원본 SVG와 PNG가 있고, 검사관이 봐도 문제가 없는가 (바뀌지 않은 그림은 다시 보지 않는다)
    pngs = []
    for url in re.findall(r'<img src="([^"]+)"', text):
        if "/Team-Gravit/gravit-images/" in url:  # 2026-12-25 그림을 이 레포 images/로 합쳤다
            fails.append(f"옛 이미지 레포 주소: {url} → {IMG_URL}<과목>/unitNN/<이름>.png")
            continue
        if not url.startswith(IMG_URL):
            continue
        rel = url[len(IMG_URL):]
        p = ROOT / "images" / rel
        if not p.exists():
            fails.append(f"PNG 없음: images/{rel}")
        elif diagram_source(rel):
            pngs.append(p)
        elif REDRAW:  # 꺼져 있으면 원본 없는 옛 이미지는 판정하지 않는다
            fails.append(f"원본 없는 옛 그림이 남음: {rel}. 처방의 내용으로 새로 그려 바꾼다")
    # 코드로 이미 실패가 정해졌으면 AI 검사(그림·커버리지·사실 대조)를 하지 않고 바로 돌려보낸다 (2026-12-20)
    if fails:
        res = {"attempt": attempt, "pass": False, "fails": fails, "warns": warns, "lines": n, "delivery": dm, "lost_facts": [],
               "short_circuit": True, "coverage_before": (prev or {}).get("coverage_before"),
               "coverage_after": (prev or {}).get("coverage_after"), "coverage_after_answers": [], "cost_usd": 0.0}
        dump(d / f"gate-{attempt}.json", res)
        return res
    seen = load(d / "images-ok.json", {})
    imgs, c = check_images([p for p in pngs if seen.get(str(p)) != sha_file(p)]); cost += c
    for im in imgs:
        if not im["ok"]:
            fails.append(f"그림 문제 {Path(im['path']).name}: {im['problems']}")
        else:
            seen[im["path"]] = sha_file(Path(im["path"]))
    dump(d / "images-ok.json", seen)
    # 숨긴 질문 커버리지: 개선 전보다 떨어지면 실패 (판정 잡음을 고려해 0.06까지 허용)
    # prev가 있으면 노트가 지난 검사 이후 바뀌지 않았다는 뜻이라, 커버리지를 다시 재지 않고 지난 값을 쓴다.
    if prev and prev.get("coverage_after") is not None:
        before = {"coverage": prev["coverage_before"]}
        after = {"coverage": prev["coverage_after"], "answers": prev.get("coverage_after_answers", [])}
    else:
        hidden, c = run.questions_for(f, MEASURE); cost += c
        before = load(d / "coverage-before.json")
        if before is None:
            before, c = coverage_of(head_text(f), hidden, MEASURE); cost += c
            dump(d / "coverage-before.json", before)
        after, c = coverage_cached(f, text, hidden, MEASURE); cost += c
    # 기준: 질문 1개 무게(1/문항 수)보다 크게 떨어질 때만. 한 번 더 재서 평균으로 확인한다 (2026-12-20)
    # 예전 기준 0.06은 질문 1개(약 0.11)보다 작아서, 같은 본문을 다시 재도 생기는 채점 잡음에 떨어졌다.
    nq = len(after.get("answers") or []) or 9
    thr = 1 / nq + 1e-9
    if after["coverage"] < before["coverage"] - thr and not prev:
        again, c = coverage_of(text, hidden, MEASURE); cost += c
        after = {**after, "coverage": round((after["coverage"] + again["coverage"]) / 2, 3), "rescored": again["coverage"]}
    if after["coverage"] < before["coverage"] - thr:
        fails.append(f"측정용 꼬리질문 커버리지 하락 {before['coverage']} → {after['coverage']} (질문 1개 넘게)")
    # 변경 검토 (reviewer): 원래 사실 보존 + 새 개념 필요성
    facts, c = facts_before(f); cost += c
    if only is not None:
        facts = [x for x in facts if x["id"] in set(only)]
    rv, c = review(f, text, facts, reports(f, upto or attempt)); cost += c
    lost = [r for r in rv["facts"] if r["status"] in ("dropped", "changed")]
    tmap = {x["id"]: x["text"] for x in facts}
    if lost:
        fails.append(f"설명 없이 빠지거나 바뀐 사실 {len(lost)}개: " + " / ".join(f"{tmap.get(r['id'], r['id'])} ({r['status']})" for r in lost[:8]))
    fin = to_finish(rv["concepts"])
    if fin:  # 중복·범위 밖은 실패로 돌려보내지 않고 ⑤ 마무리에서 정리한다
        warns.append(f"마무리에서 정리할 개념 {len(fin)}개: " + " / ".join(f"{x['concept']} ({x['verdict']} → {x['action']})" for x in fin))
    res = {"attempt": attempt, "pass": not fails, "fails": fails, "warns": warns, "lines": n, "delivery": dm,
           "lost_facts": [{"id": r["id"], "text": tmap.get(r["id"], ""), "status": r["status"], "note": r["note"]} for r in lost],
           "coverage_before": before["coverage"], "coverage_after": after["coverage"],
           "coverage_after_answers": after["answers"], "facts": len(facts),
           "facts_status": {s: sum(r["status"] == s for r in rv["facts"]) for s in FACT_STATUS},
           "images_checked": len(pngs), "cost_usd": round(cost, 4)}
    dump(d / f"gate-{attempt}.json", res)
    return res

def cmd_necessity(args):
    res, err = run.parallel(lambda f: review(f, f.read_text(), []), targets(args), args.jobs)
    print(f"비용 ${sum(c for _, c in res.values()):.2f}", err or "")

# ---------------------------------------------------------------- ④ 출처 확인 (source-verifier, Opus)

RISKY = re.compile(r"\d|버전|기본값|기본으로|default|deprecated|더 이상|권장|RFC|명세|표준|최대|최소|한도|이상|이하|초과|미만|항상|절대|반드시|유일")
VERDICTS = ["supported", "overstated", "contradicted", "not_supported", "unverifiable"]
SRC_SCHEMA = {"type": "object", "required": ["claims"], "properties": {"claims": {"type": "array", "items": {
    "type": "object", "required": ["id", "verdict", "quote", "note", "fix"], "properties": {
        "id": {"type": "string"}, "verdict": {"type": "string", "enum": VERDICTS},
        "quote": {"type": "string"}, "note": {"type": "string"}, "fix": {"type": "string"}}}}}}

def improve_files(f, upto=None):
    xs = sorted(wd(f).glob("improve-*.json"), key=lambda p: int(p.stem.split("-")[1]))
    return [x for x in xs if upto is None or int(x.stem.split("-")[1]) <= upto]

def latest_improve(f, upto=None):
    xs = improve_files(f, upto)
    return load(xs[-1]) if xs else None

def reports(f, upto=None):
    """1~upto회차 편집 보고를 합친다. 회차마다 보고서에는 그 회차에 한 일만 적히므로, 앞 회차에 이유를 적고 고친 사실도
    마지막 검사와 출처 확인에 넘어가야 한다. (예전에는 마지막 회차 보고만 봐서 정당한 수정이 '설명 없이 바뀜'으로 떨어졌다)"""
    out = {k: [] for k in ("removed_facts", "corrected_facts", "added_facts", "diagrams")}
    for x in improve_files(f, upto):
        r = load(x)
        for k in out:
            for it in r.get(k, []):
                if it not in out[k]:
                    out[k].append(it)
    # 복원 단계에서 되살리지 않기로 한 사실은 이유와 함께 removed_facts로 넘긴다 (검사관이 dropped_with_reason으로 볼 수 있게)
    for it in (load(wd(f) / "restore.json") or {}).get("not_restored", []):
        entry = {"fact": it["fact"], "reason": it["reason"]}
        if entry not in out["removed_facts"]:
            out["removed_facts"].append(entry)
    return out

def verify_sources(f, upto=None, out_name="sources.json"):
    """편집자가 출처로 확인했다고 보고한 사실(고친 것·새로 넣은 것, 모든 회차)을 검증자가 출처를 직접 열어 대조한다."""
    rep = reports(f, upto) if improve_files(f, upto) else None
    if rep is None:
        raise RuntimeError("개선 기록 없음")
    claims = [{"id": f"C{i}", "claim": c["after"], "before": c["before"], "source": c["source"]}
              for i, c in enumerate(rep.get("corrected_facts", []), 1)]
    # 새로 넣은 사실은 틀리기 쉬운 것(수치·버전·기본값·한도·명세)만 Opus로 확인한다. 12-12~18 실행에서 주장의 74%가 supported였다.
    # 고친 사실(corrected)은 원본이 틀렸다는 주장이라 모두 확인한다 (2026-12-20)
    added = [{"id": f"A{i}", "claim": a["fact"], "source": a["source"]} for i, a in enumerate(rep.get("added_facts", []), 1)]
    claims += [a for a in added if RISKY.search(a["claim"])]
    skipped = [a for a in added if not RISKY.search(a["claim"])]
    ctx(f, "sources")
    if not claims:
        res = {"claims": [], "counts": {}, "skipped_low_risk": skipped, "cost_usd": 0.0}
        dump(wd(f) / out_name, res)
        return res
    out, cost, _ = agent("source-verifier", f"<claims>\n{json.dumps(claims, ensure_ascii=False, indent=1)}\n</claims>\n\n"
                         f"<note path=\"{rel(f)}\">\n{f.read_text()}\n</note>", SRC_SCHEMA, timeout=2400, model=VERIFY_MODEL)
    cm = {c["id"]: c for c in claims}
    rows = [{**cm.get(x["id"], {}), **x} for x in out["claims"]]
    res = {"model": VERIFY_MODEL or load_agent("source-verifier")[0]["model"], "claims": rows, "skipped_low_risk": skipped,
           "counts": {v: sum(x["verdict"] == v for x in rows) for v in VERDICTS}, "cost_usd": round(cost, 4)}
    dump(wd(f) / out_name, res)
    if out_name == "sources.json":
        set_progress(f, sources=res["counts"], sources_cost=res["cost_usd"])
    return res

def cmd_verify_sources(args):
    res, err = run.parallel(lambda f: verify_sources(f, out_name=args.out), targets(args), args.jobs)
    tot = {}
    for r in res.values():
        for k, v in r["counts"].items():
            tot[k] = tot.get(k, 0) + v
    print("합계:", tot, f"비용 ${sum(r['cost_usd'] for r in res.values()):.2f}", err or "")

# ---------------------------------------------------------------- ⑤ 마무리 (finisher)

FINISH_SCHEMA = {"type": "object", "required": ["scope", "owner_missing", "sources", "restored"], "properties": {
    "restored": {"type": "array", "items": {"type": "object", "required": ["fact", "action", "reason"], "properties": {
        "fact": {"type": "string"},
        "action": {"type": "string", "enum": ["restored", "already_present", "wrong_original", "duplicate_other_unit"]},
        "reason": {"type": "string"}}}} ,
    "scope": {"type": "array", "items": {"type": "object", "required": ["concept", "other_unit", "action"], "properties": {
        "concept": {"type": "string"}, "other_unit": {"type": "string"},
        "action": {"type": "string", "enum": ["shortened", "removed", "kept_owner_missing", "kept"]}}}},
    "owner_missing": {"type": "array", "items": {"type": "object", "required": ["concept", "other_unit"], "properties": {
        "concept": {"type": "string"}, "other_unit": {"type": "string"}}}},
    "sources": {"type": "array", "items": {"type": "object", "required": ["id", "action", "after"], "properties": {
        "id": {"type": "string"}, "action": {"type": "string", "enum": ["softened", "fixed", "removed", "skipped"]},
        "after": {"type": "string"}}}}}}

def finish(f):
    """검사관이 표시한 중복·범위 밖 개념과, 출처 검증자가 표시한 문장을 한 번에 정리한다. 끝나면 숨긴 질문 커버리지를 다시 잰다."""
    ctx(f, "finish")
    d = wd(f)
    scope = to_finish((load(d / "necessity.json") or {}).get("concepts", []))
    srcs = [{k: c.get(k, "") for k in ("id", "verdict", "claim", "quote", "note", "fix")}
            for c in (load(d / "sources.json") or {}).get("claims", []) if c["verdict"] in ("overstated", "contradicted", "not_supported")]
    n0 = len(f.read_text().splitlines())
    if not scope and not srcs:
        return {"scope": [], "owner_missing": [], "sources": [], "restored": [], "lines": [n0, n0], "cost_usd": 0.0}
    items = "\n".join(f"- [{'중복' if x['verdict'] == 'duplicate' else '범위 밖'} · {x['action']}] {x['concept']} (위치: {x['where']})"
                      + (f" → 담당: {x['other_unit']}" if x["verdict"] == "duplicate" else f" — 이유: {x['reason']}") for x in scope)
    user = (f"노트: `{run.repo_path(f)}`\n\n# 1. 범위 정리 목록\n\n{items or '(없음)'}\n\n# 2. 출처에 맞출 문장\n\n"
            f"<items>\n{json.dumps(srcs, ensure_ascii=False, indent=1) if srcs else '(없음)'}\n</items>\n\n"
            f"# 3. 빠진 사실 복원 목록\n\n(없음)\n\n# 유닛 범위\n\n{scope_map(f)}")
    out, cost, _ = agent("finisher", user, FINISH_SCHEMA)
    text = f.read_text()
    hidden, c = run.questions_for(f, MEASURE); cost += c
    cv, c = coverage_cached(f, text, hidden, MEASURE); cost += c
    res = {**out, "lines": [n0, len(text.splitlines())], "coverage_after": cv["coverage"], "cost_usd": round(cost, 4)}
    dump(d / "finish.json", res)
    return res

def cmd_finish(args):
    res, err = run.parallel(finish, targets(args), args.jobs)
    for k, r in sorted(res.items()):
        print(f"{Path(k).parent.name}/{Path(k).name}: {r['lines'][0]}→{r['lines'][1]}줄, 범위 {len(r['scope'])}, "
              f"출처 {len(r['sources'])}, 커버리지 {r.get('coverage_after')}, ${r['cost_usd']:.2f}")
    print(f"합계 ${sum(r['cost_usd'] for r in res.values()):.2f}", err or "")

# ---------------------------------------------------------------- 묶음 실행

def process(f, max_retry, verify=True):
    """① 진단 → ② 개선 → ③ 검사. 떨어지면 최대 max_retry번 다시 한다.
    사실 누락만으로 떨어졌으면 노트를 다시 쓰지 않고 finisher가 그 사실만 복원한 뒤 그 사실만 다시 대조한다 (편집자 재작성의 약 1/4 비용).
    다른 이유(그림·형식·커버리지)로 떨어졌을 때만 편집자가 다시 쓴다."""
    if STOP.is_set():
        return None
    try:
        set_progress(f, status="① 진단")
        dg = diagnose(f)
        total, attempt = dg["cost_usd"], 1
        set_progress(f, status="② 개선 1회차")
        rep = improve(f, 1); total += rep["cost_usd"]
        set_progress(f, status="③ 검사 1회차")
        g = gate(f, 1, rep); total += g["cost_usd"]
        for r in range(max_retry):
            if g["pass"]:
                break
            if fact_only(g):
                set_progress(f, status=f"③ 복원 {r + 1}회차")
                total += restore_facts(f, g["lost_facts"])
                g = gate(f, f"{attempt}s{r + 1}", upto=attempt, prev=g, only=[x["id"] for x in g["lost_facts"]]); total += g["cost_usd"]
                continue
            feedback = "\n".join(f"- {x}" for x in g["fails"])
            if g.get("lost_facts"):
                feedback += ("\n\n위 사실은 항목마다 둘 중 하나로 처리한다. 원래 문장이 맞으면 의미를 되살린다. "
                             "원래 문장이 틀렸거나 지나치게 단순해서 고친 것이면 그대로 두고, 보고서의 corrected_facts에 "
                             "before(원래 문장), after(고친 문장), source(확인한 공식 문서 URL)로 적는다. 뺀 것이면 removed_facts에 이유와 함께 적는다.")
            attempt += 1
            set_progress(f, status=f"② 개선 {attempt}회차")
            rep = improve(f, attempt, feedback); total += rep["cost_usd"]
            set_progress(f, status=f"③ 검사 {attempt}회차")
            g = gate(f, attempt, rep); total += g["cost_usd"]
        return complete(f, g, attempt, total, verify)
    except Exception as e:
        set_progress(f, status="오류", error=str(e)[:300])
        raise

def complete(f, g, attempt, total, verify=True, **extra):
    """검사를 통과했으면 ④ 출처 확인과 ⑤ 마무리를 하고, 결과를 progress.json에 적는다."""
    cov, lines = g["coverage_after"], g["lines"]
    if g["pass"]:
        if verify:
            set_progress(f, status="④ 출처 확인")
            sv = verify_sources(f, attempt); total += sv["cost_usd"]
        set_progress(f, status="⑤ 마무리")
        fn = finish(f); total += fn["cost_usd"]
        if fn["cost_usd"]:
            cov, lines = fn["coverage_after"], fn["lines"][1]
            g["warns"].append(f"마무리: 범위 {len(fn['scope'])}개, 출처 {len(fn['sources'])}개 처리 (finish.json)")
            broken = app_issues(f, f.read_text())  # 마무리에서 다시 깨졌을 수 있다
            if broken:
                g["pass"] = False
                g["fails"] += ["마무리 뒤 " + x for x in broken]
    rep = latest_improve(f, attempt) or {}
    set_progress(f, status="검사 통과 · 사람 확인 대기" if g["pass"] else "검사 실패 · 사람 확인 필요",
                 new_sections=rep.get("new_sections", []), attempts=attempt, fails=g["fails"], warns=g["warns"],
                 coverage_before=g["coverage_before"], coverage_after=cov,
                 lines_before=len(head_text(f).splitlines()), lines_after=lines, cost_usd=round(total, 3), **extra)
    return g

def recheck(f, verify=True):
    """검사에서 떨어진 노트를 고치지 않고 다시 판정한다 (모든 회차 보고를 합쳐서). 통과하면 ④·⑤까지 한다."""
    pr = load(PROGRESS, {}).get(rel(f), {})
    attempt, total = pr.get("attempts"), pr.get("cost_usd") or 0
    if STOP.is_set() or not attempt or not pr.get("status", "").startswith("검사 실패"):
        return None
    set_progress(f, status="③ 재판정")
    try:
        # 노트가 지난 검사 이후 바뀌지 않았으면 커버리지는 지난 값을 재사용한다 (같은 본문 재측정은 잡음만 만든다)
        prev_path = latest_gate_path(f, attempt)
        prev = load(prev_path) if prev_path else None
        if prev_path is None or f.stat().st_mtime > prev_path.stat().st_mtime:
            prev = None
        g = gate(f, f"{attempt}r", upto=attempt, prev=prev); total += g["cost_usd"]
        return complete(f, g, attempt, total, verify, rechecked=True)
    except LimitHit:
        set_progress(f, status=pr["status"])
        raise
    except Exception as e:
        set_progress(f, status="오류", error=str(e)[:300])
        raise

def cmd_recheck(args):
    fs = targets(args) if (args.subject or args.files) else sorted(NOTES / k for k, v in load(PROGRESS, {}).items() if v.get("status", "").startswith("검사 실패"))
    print(f"재판정: {len(fs)}개 (검사 실패 상태만)")
    res, err = run.parallel(lambda f: recheck(f, not args.no_verify), fs, args.jobs)
    done = [r for r in res.values() if r]
    print(f"통과 {sum(r['pass'] for r in done)} / {len(done)}", err or "")

def latest_gate_path(f, attempt):
    """마지막 회차의 가장 최근 검사 파일 (gate-<회차>.json, 재판정 r, 복원 s… 중 가장 늦게 쓴 것)."""
    xs = [x for x in wd(f).glob(f"gate-{attempt}*.json") if re.fullmatch(rf"gate-{attempt}([rs]\w*)?", x.stem)]
    return max(xs, key=lambda x: x.stat().st_mtime) if xs else None

def latest_gate(f, attempt):
    p = latest_gate_path(f, attempt)
    return load(p) if p else None

def restore_facts(f, lost):
    """finisher가 빠진 사실만 되살린다. 되살리지 않은 사실은 이유와 함께 restore.json에 쌓여 다음 검사에 removed_facts로 간다."""
    ctx(f, "restore")
    items = "\n".join(f"- [{x['id']} · {x['status']}] {x['text']}" + (f" (검사관 메모: {x['note']})" if x.get("note") else "")
                      for x in lost)
    user = (f"노트: `{run.repo_path(f)}`\n\n# 1. 범위 정리 목록\n\n(없음)\n\n# 2. 출처에 맞출 문장\n\n<items>\n(없음)\n</items>\n\n"
            f"# 3. 빠진 사실 복원 목록\n\n{items}\n\n<before>\n{head_text(f)}\n</before>\n\n# 유닛 범위\n\n{scope_map(f)}")
    out, cost, _ = agent("finisher", user, FINISH_SCHEMA)
    old = load(wd(f) / "restore.json") or {}
    nr = old.get("not_restored", []) + [{"fact": x["fact"], "reason": x["reason"]} for x in out["restored"]
                                         if x["action"] in ("wrong_original", "duplicate_other_unit")]
    dump(wd(f) / "restore.json", {"restored": old.get("restored", []) + out["restored"], "not_restored": nr,
                                  "cost_usd": round((old.get("cost_usd") or 0) + cost, 4)})
    return cost

def fact_only(g):
    """떨어진 이유가 '설명 없이 빠지거나 바뀐 사실' 하나뿐인가. 그렇다면 노트를 다시 쓰지 않고 그 사실만 복원한다."""
    return bool(g["fails"]) and bool(g.get("lost_facts")) and all(x.startswith("설명 없이 빠지거나 바뀐 사실") for x in g["fails"])

def restore(f, verify=True):
    """재판정에서도 '설명 없이 빠지거나 바뀐 사실'로 떨어진 노트만, finisher가 그 사실만 되살린 뒤 다시 판정한다.
    원래 문장이 틀렸거나 다른 유닛 담당이면 되살리지 않고 이유를 restore.json에 남긴다. 그 이유는 reports()를 통해
    다음 검사에 removed_facts로 넘어가므로, 검사관이 이유 있는 삭제로 볼 수 있다."""
    pr = load(PROGRESS, {}).get(rel(f), {})
    attempt, total = pr.get("attempts"), pr.get("cost_usd") or 0
    if STOP.is_set() or not attempt or not pr.get("status", "").startswith("검사 실패"):
        return None
    g0 = latest_gate(f, attempt)
    lost = (g0 or {}).get("lost_facts")
    if lost is None:
        raise RuntimeError("lost_facts 없는 옛 검사 결과다. 먼저 recheck로 다시 판정해야 한다")
    if not lost:
        return None  # 사실 누락이 아닌 이유로 떨어진 노트는 복원 대상이 아니다
    set_progress(f, status="③ 복원")
    try:
        total += restore_facts(f, lost)
        set_progress(f, status="③ 복원 후 재판정")
        g = gate(f, f"{attempt}s", upto=attempt, prev=g0, only=[x["id"] for x in lost]); total += g["cost_usd"]
        return complete(f, g, attempt, total, verify, restored=True)
    except LimitHit:
        set_progress(f, status=pr["status"])
        raise
    except Exception as e:
        set_progress(f, status="오류", error=str(e)[:300])
        raise

def cmd_restore(args):
    fs = targets(args) if (args.subject or args.files) else sorted(NOTES / k for k, v in load(PROGRESS, {}).items() if v.get("status", "").startswith("검사 실패"))
    print(f"복원: {len(fs)}개 (검사 실패 상태만, 사실 누락이 없으면 건너뜀)")
    res, err = run.parallel(lambda f: restore(f, not args.no_verify), fs, args.jobs)
    done = [r for r in res.values() if r]
    print(f"통과 {sum(r['pass'] for r in done)} / {len(done)} (복원 대상 {len(done)}개)", err or "")

def failed_files(subject=None):
    return sorted(NOTES / k for k, v in load(PROGRESS, {}).items()
                  if v.get("status", "").startswith("검사 실패") and (not subject or k.startswith(subject + "/")))

def error_files(subject=None):
    return sorted(NOTES / k for k, v in load(PROGRESS, {}).items()
                  if v.get("status") == "오류" and (not subject or k.startswith(subject + "/")))

def cmd_recover(args):
    """승인된 정리 순서 한 번에: ① 실패 노트 재판정 ② 그래도 떨어진 노트 복원 후 재판정 ③ 오류 노트 전체 재실행.
    단계마다 대상을 progress.json에서 다시 읽으므로, 앞 단계에서 통과한 노트는 다음 단계에 들어가지 않는다."""
    print("① 재판정")
    res, err = run.parallel(lambda f: recheck(f, not args.no_verify), failed_files(args.subject), args.jobs)
    done = [r for r in res.values() if r]
    print(f"재판정 통과 {sum(r['pass'] for r in done)} / {len(done)}", err or "")
    print("② 복원")
    res, err = run.parallel(lambda f: restore(f, not args.no_verify), failed_files(args.subject), args.jobs)
    done = [r for r in res.values() if r]
    print(f"복원 후 통과 {sum(r['pass'] for r in done)} / {len(done)} (복원 대상 {len(done)}개)", err or "")
    if not args.no_errors and not STOP.is_set():
        fs = error_files(args.subject)
        print(f"③ 오류 노트 재실행: {len(fs)}개")
        res, err = run.parallel(lambda f: process(f, args.max_retry, not args.no_verify), fs, args.jobs)
        print(f"재실행 완료 {len(res)} / {len(fs)}", err or "")
    stopped(); cmd_status(args)

def stopped():
    if STOP.is_set():
        print("⛔ 사용 한도에 걸려 새 노트를 시작하지 않고 멈췄다. 한도에 걸린 재판정·복원 노트는 원래 상태로 되돌렸다. 한도가 풀리면 같은 명령을 다시 돌린다.")

def targets(args):
    if args.subject:
        return sorted((NOTES / args.subject).glob("unit*.md"))
    return [run.note_file(x).resolve() for x in args.files]  # 노트 ID 또는 레포 기준 상대 경로

def cmd_batch(args):
    fs = targets(args)
    print(f"파이프라인: {len(fs)}개, 로봇 " + ", ".join(f"{a}={load_agent(a)[0]['model']}" for a in ("note-editor", "reviewer", "source-verifier", "finisher")) + f", 재시도 최대 {args.max_retry}회")
    res, err = run.parallel(lambda f: process(f, args.max_retry, not args.no_verify), fs, args.jobs)
    stopped(); cmd_status(args)
    # 허용 범위 밖 파일 변경 감시 (노트 파일, tools/diagram/src, images 이외)
    out = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True).stdout.splitlines()
    odd = [l for l in out if not re.search(r"^.. (\S+/unit\d+\.md|tools/\S*|images/\S*|\.claude/\S*|CLAUDE\.md|\.gitignore)$", l)]
    if odd:
        print("⚠️ 예상 밖 파일 변경:\n" + "\n".join(odd))

def cmd_usage(args):
    """usage.jsonl을 로봇·단계별로 묶어 토큰과 금액을 보여 준다. --since 로 날짜 이후만."""
    rows = [json.loads(l) for l in open(PIPE / "usage.jsonl")] if (PIPE / "usage.jsonl").exists() else []
    rows = [r for r in rows if not args.since or r["t"] >= args.since]
    agg = {}
    for r in rows:
        k = (r["kind"], re.sub(r"-\w+$", "", r.get("stage") or "-"))
        a = agg.setdefault(k, {"n": 0, "in": 0, "cache_write": 0, "cache_read": 0, "out": 0, "cost": 0.0, "turns": 0})
        a["n"] += 1
        for x in ("in", "cache_write", "cache_read", "out", "turns"):
            a[x] += r.get(x) or 0
        a["cost"] += r.get("cost") or 0
    print(f"{'로봇':16}{'단계':10}{'호출':>5}{'입력':>10}{'캐시쓰기':>10}{'캐시읽기':>11}{'출력':>9}{'턴':>6}{'금액':>9}")
    for (kind, st), a in sorted(agg.items(), key=lambda x: -x[1]["cost"]):
        print(f"{kind:16}{st:10}{a['n']:>5}{a['in']:>10,}{a['cache_write']:>10,}{a['cache_read']:>11,}{a['out']:>9,}{a['turns']:>6}{a['cost']:>9.2f}")
    print(f"합계 ${sum(a['cost'] for a in agg.values()):.2f} · 호출 {len(rows)}번")

def cmd_status(args):
    pr = load(PROGRESS, {})
    sel = {k: v for k, v in pr.items() if not getattr(args, "subject", None) or k.startswith(args.subject + "/")}
    if not getattr(args, "full", False):  # 기본은 요약: 상태별 개수와 비용만 (대화에 263줄 표를 싣지 않는다)
        from collections import Counter
        for st, n in Counter(v["status"] for v in sel.values()).most_common():
            print(f"{n:4d}  {st}")
        bad = [k for k, v in sel.items() if v["status"] == "오류" and not LIMIT.search(v.get("error", ""))]
        if bad:
            print("한도 아닌 오류:", ", ".join(sorted(bad)))
        print(f"합계 비용 ${sum(v.get('cost_usd') or 0 for v in sel.values()):.2f} (노트 {len(sel)}개, 전체 표는 --full)")
        return
    print(f"\n{'노트':28} {'상태':22} {'회차':>3} {'커버리지 전→후':>14} {'줄 전→후':>10} {'비용':>6}")
    for k, v in sorted(sel.items()):
        cov = f"{v.get('coverage_before', '')}→{v.get('coverage_after', '')}" if "coverage_after" in v else ""
        ln = f"{v.get('lines_before', '')}→{v.get('lines_after', '')}" if "lines_after" in v else ""
        print(f"{k:28} {v['status']:22} {v.get('attempts', ''):>3} {cov:>14} {ln:>10} {v.get('cost_usd', ''):>6}")
    tot = sum(v.get("cost_usd") or 0 for v in sel.values())
    print(f"합계 비용 ${tot:.2f}")

def main():
    ap = argparse.ArgumentParser(description="개념노트 개선 파이프라인 (로봇 설정: 노트 레포 .claude/agents)")
    sp = ap.add_subparsers(dest="cmd", required=True)
    def sub(name, fn, help, jobs=4):
        p = sp.add_parser(name, help=help); p.add_argument("files", nargs="*"); p.add_argument("--subject")
        p.add_argument("--jobs", type=int, default=jobs); p.set_defaults(fn=fn); return p
    p = sub("batch", cmd_batch, "①~⑤ 전체", jobs=4)
    p.add_argument("--max-retry", type=int, default=1, help="떨어졌을 때 다시 하는 횟수 (사실 누락이면 복원, 그 밖이면 재작성)")
    p.add_argument("--no-verify", action="store_true", help="④ 출처 확인(Opus) 생략")
    sub("necessity", cmd_necessity, "개선된 노트의 새 개념 필요성만 다시 판정 (reviewer)")
    p = sub("verify-sources", cmd_verify_sources, "④ 출처 확인만 (source-verifier)", jobs=3)
    p.add_argument("--out", default="sources.json", help="다른 이름이면 진행 기록을 바꾸지 않는다 (모델 비교용)")
    sub("finish", cmd_finish, "⑤ 마무리만 (finisher)")
    p = sub("recheck", cmd_recheck, "검사 실패 노트를 고치지 않고 다시 판정, 통과하면 ④·⑤ (대상 생략 시 실패 노트 전부)")
    p.add_argument("--no-verify", action="store_true")
    p = sub("restore", cmd_restore, "재판정에서도 사실 누락으로 떨어진 노트만 finisher가 그 사실만 복원 후 재판정 (대상 생략 시 실패 노트 전부)")
    p.add_argument("--no-verify", action="store_true")
    p = sp.add_parser("recover", help="재판정 → 복원 → 오류 노트 재실행 순서로 한 번에 (대상은 progress.json에서 읽음)")
    p.add_argument("--subject"); p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--max-retry", type=int, default=1)
    p.add_argument("--no-verify", action="store_true", help="④ 출처 확인(Opus) 생략")
    p.add_argument("--no-errors", action="store_true", help="③ 오류 노트 재실행 생략")
    p.set_defaults(fn=cmd_recover)
    p = sp.add_parser("usage", help="토큰 기록(usage.jsonl)을 로봇·단계별로 집계"); p.add_argument("--since"); p.set_defaults(fn=cmd_usage)
    p = sp.add_parser("status"); p.add_argument("--subject"); p.add_argument("--full", action="store_true"); p.set_defaults(fn=cmd_status)
    for p in sp.choices.values():
        p.add_argument("--verify-model", help="④ 출처 확인 모델 덮어쓰기 (예: sonnet). 생략하면 source-verifier.md의 model")
    args = ap.parse_args()
    global VERIFY_MODEL
    VERIFY_MODEL = args.verify_model
    args.fn(args)

if __name__ == "__main__":
    main()
