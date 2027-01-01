#!/usr/bin/env python3
"""개념노트 평가 하네스.

계층
  L0 form      결정적 형식 검사 (줄 수·절·콜아웃·코드·표·헤딩)
  L1 judge     분석적 루브릭 + LLM 판정 (근거 인용 후 채점)
  L2 coverage  꼬리질문 커버리지 (노트를 안 본 면접관이 질문 → 별도 판정자가 답변 가능성 채점)
  CAL          캘리브레이션 (사람 라벨이 붙은 블라인드 쌍으로 판정자 일치율·위치 편향 측정)

예시
  python3 .claude/skills/improve-notes/scripts/run.py sample --per-gen 10
  python3 .claude/skills/improve-notes/scripts/run.py all --sample samples/baseline.txt --run baseline-v0
  python3 .claude/skills/improve-notes/scripts/run.py calibrate --run cal-v0
  python3 .claude/skills/improve-notes/scripts/run.py report --run baseline-v0
"""
import argparse, hashlib, json, random, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import os
# 코드·지시문은 이 스킬 폴더(.claude/skills/improve-notes/), 데이터는 레포의 eval/에 둔다.
# NOTES_REPO로 다른 위치의 노트 레포 사본을 돌릴 수 있다 (파일럿용). 그때 데이터도 그 사본의 eval/에 쌓인다.
SKILL = Path(__file__).resolve().parent.parent
ROOT = Path(os.environ.get("NOTES_REPO", SKILL.parents[2])).resolve()
EVAL = ROOT / "eval"
# 개념노트는 notes/<과목>/unitNN.md (2026-12-23 루트에서 옮김). 노트 ID(진행 기록 키, 목표 파일의 note)는
# 계속 "<과목>/unitNN"으로 쓴다. notes/가 없는 옛 사본은 루트에서 찾는다.
NOTES = ROOT / "notes" if (ROOT / "notes").is_dir() else ROOT
NOTES_PREFIX = NOTES.relative_to(ROOT).as_posix() + "/" if NOTES != ROOT else ""
PROMPTS = SKILL / "prompts"

CHAPTERS = {
    "algorithm": "CS 기초 · 알고리즘", "data-structure": "CS 기초 · 자료구조", "database": "CS 기초 · 데이터베이스",
    "network": "CS 기초 · 네트워크", "operating-system": "CS 기초 · 운영체제", "web-security": "CS 기초 · 웹 보안",
    "common-server": "Common · Server", "common-web": "Common · Web", "common-aos": "Common · AOS", "common-ios": "Common · iOS",
    "be-spring": "BE · Spring", "be-nodejs": "BE · Node.js", "be-django": "BE · Django",
    "fe-react": "FE · React", "fe-vue": "FE · Vue.js", "fe-nextjs": "FE · Next.js",
    "mobile-android": "Mobile · Android", "mobile-ios": "Mobile · iOS",
    "lang-java": "Language · Java", "lang-kotlin": "Language · Kotlin", "lang-typescript": "Language · TypeScript",
    "lang-python": "Language · Python", "lang-swift": "Language · Swift", "lang-javascript": "Language · JavaScript",
}

# ---------------------------------------------------------------- 공통

def note_file(x):
    """노트 ID("algorithm/unit06"), 상대 경로("algorithm/unit06.md", "notes/algorithm/unit06.md"), 절대 경로를 모두 받는다."""
    p = Path(x)
    if p.is_absolute():
        return p
    s = p.as_posix().removeprefix(NOTES_PREFIX) if NOTES_PREFIX else p.as_posix()
    return NOTES / (s if s.endswith(".md") else s + ".md")

def note_rel(f):
    """노트 ID + .md ("algorithm/unit06.md"). 진행 기록 키·기록 파일의 note 값에 쓴다."""
    return Path(f).resolve().relative_to(NOTES.resolve()).as_posix()

def repo_path(f):
    """레포 기준 실제 경로 ("notes/algorithm/unit06.md"). 로봇에게 파일을 고치라고 줄 때 쓴다."""
    return Path(f).resolve().relative_to(ROOT.resolve()).as_posix()

def git_show(ref, rel):
    """ref 시점의 노트 원문. 옮기기 전 커밋(notes-v4까지, before-improve)은 루트에, 뒤로는 notes/ 아래에 있다."""
    rel = rel.removeprefix(NOTES_PREFIX) if NOTES_PREFIX else rel
    for path in ([NOTES_PREFIX + rel] if NOTES_PREFIX else []) + [rel]:
        r = subprocess.run(["git", "show", f"{ref}:{path}"], cwd=ROOT, capture_output=True, text=True)
        if r.returncode == 0:
            return r.stdout
    raise subprocess.CalledProcessError(128, "git show", f"{ref}:{rel} 없음")

def note_id(path):
    p = Path(path)
    return f"{p.parent.name}-{p.stem}"

def note_title(text):
    m = re.search(r"^##\s+(.+)$", text, re.M) or re.search(r"^#\s+(.+)$", text, re.M)
    return m.group(1).strip() if m else ""

def generation(path):
    """G0: 2025~2026-01 사람 작성 / G1: 2026-08 AI / G2: 2026-09 AI 일괄 생성"""
    out = subprocess.run(["git", "log", "--diff-filter=A", "--follow", "--format=%ad", "--date=short", "--", str(path)],
                         cwd=ROOT, capture_output=True, text=True).stdout.split()
    d = out[-1] if out else "9999"
    return "G0" if d < "2026-08" else ("G1" if d < "2026-09" else "G2")

def load_rubric(version):
    text = (SKILL / "rubric" / f"{version}.md").read_text()
    ids = re.findall(r"^###\s+(\w+)\s+—", text, re.M)
    if not ids:
        sys.exit(f"루브릭 {version}에서 항목 id를 찾지 못했습니다")
    return text, ids

def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()[:12]

def files_from(args):
    if getattr(args, "sample", None):
        lines = Path(args.sample).read_text().splitlines()
        return [note_file(l.split("\t")[0]) for l in lines if l.strip() and not l.startswith("#")]
    if getattr(args, "files", None):
        return [note_file(f).resolve() for f in args.files]  # 노트 ID 또는 레포 기준 상대 경로
    sys.exit("--sample 또는 파일 경로를 지정하세요")

# 토큰 기록: 로봇·측정 호출마다 입력·캐시·출력 토큰을 eval/pipeline/usage.jsonl에 한 줄씩 남긴다.
# 금액만으로는 어디서 새는지(입력 반복인지, 출력인지, 턴 수인지) 알 수 없어서 넣었다 (2026-12-20).
import threading
CTX = threading.local()  # 호출한 스레드의 노트·단계. pipeline.py가 단계마다 채운다
_ULOCK = threading.Lock()

def log_usage(kind, model, d):
    try:
        u = d.get("usage") or {}
        rec = {"t": time.strftime("%Y-%m-%d %H:%M:%S"), "note": getattr(CTX, "note", None), "stage": getattr(CTX, "stage", None),
               "kind": kind, "model": model, "cost": d.get("total_cost_usd"), "turns": d.get("num_turns"), "ms": d.get("duration_ms"),
               "in": u.get("input_tokens"), "cache_write": u.get("cache_creation_input_tokens"),
               "cache_read": u.get("cache_read_input_tokens"), "out": u.get("output_tokens"), "error": bool(d.get("is_error")), "tools": d.get("_tools")}
        (EVAL / "pipeline").mkdir(parents=True, exist_ok=True)
        with _ULOCK, open(EVAL / "pipeline" / "usage.jsonl", "a") as fp:
            fp.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except Exception:
        pass  # 기록 실패가 작업을 멈추게 하지 않는다

# 한 번 묻고 끝나는 호출(도구 없음)은 프롬프트 캐시를 끈다. Claude Code는 입력을 1시간 캐시로 쓰는데(입력 단가의 2배),
# 다시 읽을 턴이 없으면 쓰기 비용만 2배로 낸다. 실측: 2만 토큰 입력 $0.084 → $0.043 (2026-12-20)
# claude.ai 계정에 연결된 커넥터(Figma·Gmail·Notion 등)는 첫 턴이 끝난 뒤 도구 목록으로 늦게 붙는다.
# 도구를 쓰는 로봇은 둘째 턴부터 턴마다 약 14만–20만 토큰을 더 읽었다(마무리·출처 확인 호출당 약 22만 캐시 쓰기의 원인).
# 실측: 같은 3턴 작업 $0.586 → $0.027 (2026-12-21). 로봇은 커넥터를 쓰지 않으므로 모두 끈다.
NOMCP = ["--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}']
ISOLATED = {**os.environ, "ENABLE_CLAUDEAI_MCP_SERVERS": "false"}
NOCACHE = {**ISOLATED, "DISABLE_PROMPT_CACHING": "1"}

def see(system, parts, schema, model, retries=2):
    """그림을 메시지에 직접 붙여 판정한다. parts: 문자열(글) 또는 Path(PNG) 목록.
    Read 도구로 PNG를 열면 한 장에 8만–14만 토큰이 들었다(2026-12-20 실측). 직접 붙이면 약 3천 토큰이다."""
    import base64
    content = []
    for p in parts:
        if isinstance(p, Path):
            content.append({"type": "image", "source": {"type": "base64", "media_type": "image/png",
                                                         "data": base64.b64encode(p.read_bytes()).decode()}})
        else:
            content.append({"type": "text", "text": p})
    msg = json.dumps({"type": "user", "message": {"role": "user", "content": content}}, ensure_ascii=False) + "\n"
    cmd = ["claude", "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose",
           "--json-schema", json.dumps(schema, ensure_ascii=False), "--tools", "", "--model", model,
           "--no-session-persistence", "--setting-sources", "", "--system-prompt", system] + NOMCP
    last = None
    for attempt in range(retries + 1):
        r = subprocess.run(cmd, input=msg, capture_output=True, text=True, env=NOCACHE)
        d = next((json.loads(l) for l in reversed(r.stdout.splitlines()) if l.startswith("{") and '"type":"result"' in l), None)
        if d:
            log_usage("see", model, d)
            if not d.get("is_error") and d.get("structured_output") is not None:
                return d["structured_output"], float(d.get("total_cost_usd") or 0)
            last = d.get("result")
        else:
            last = (r.stderr or r.stdout)[:500]
        time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"그림 판정 실패: {last}")

def claude(system, user, schema, model, retries=2):
    """헤드리스 Claude 호출. 도구 없음, 설정 파일 미로드, 세션 저장 안 함."""
    cmd = ["claude", "-p", "--output-format", "json", "--json-schema", json.dumps(schema, ensure_ascii=False),
           "--tools", "", "--model", model, "--no-session-persistence", "--setting-sources", "",
           "--system-prompt", system] + NOMCP
    last = None
    for attempt in range(retries + 1):
        r = subprocess.run(cmd, input=user, capture_output=True, text=True, env=NOCACHE)
        try:
            d = json.loads(r.stdout)
            log_usage("measure", model, d)
            if not d.get("is_error") and d.get("structured_output") is not None:
                return d["structured_output"], float(d.get("total_cost_usd") or 0)
            last = d.get("result") or r.stderr
        except json.JSONDecodeError:
            last = (r.stderr or r.stdout)[:500]
        time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"Claude 호출 실패: {last}")

def parallel(fn, items, jobs):
    results, errors = {}, {}
    with ThreadPoolExecutor(max_workers=jobs) as ex:
        futs = {ex.submit(fn, it): it for it in items}
        for f in as_completed(futs):
            it = futs[f]
            try:
                results[str(it)] = f.result()
                print(f"  ✓ {Path(str(it)).parent.name}/{Path(str(it)).name}" if "/" in str(it) else f"  ✓ {it}", flush=True)
            except Exception as e:
                errors[str(it)] = str(e)
                print(f"  ✗ {it}: {e}", file=sys.stderr, flush=True)
    return results, errors

def run_dir(name):
    d = EVAL / "results" / name
    d.mkdir(parents=True, exist_ok=True)
    return d

def dump(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2))

# ---------------------------------------------------------------- 샘플링

def cmd_sample(args):
    random.seed(args.seed)
    groups = {"G0": [], "G1": [], "G2": []}
    for f in sorted(NOTES.glob("*/unit*.md")):
        groups[generation(f)].append(note_rel(f))
    out = [f"# 층화 샘플: 세대별 {args.per_gen}개, seed={args.seed}"]
    for g, fs in groups.items():
        for f in sorted(random.sample(fs, min(args.per_gen, len(fs)))):
            out.append(f"{f}\t{g}")
    dest = EVAL / "samples" / f"{args.name}.txt"
    dest.parent.mkdir(exist_ok=True)
    dest.write_text("\n".join(out) + "\n")
    print(f"{dest.relative_to(ROOT)}: {len(out) - 1}개 ({', '.join(f'{g} {len(v)}' for g, v in groups.items())} 중)")

# ---------------------------------------------------------------- L0 형식 검사

def form_score(text):
    L = text.splitlines()
    sec = sum(l.startswith("### ") for l in L)
    co = sum(l.startswith(("> 💡", "> ⚠️")) for l in L)
    code = len(re.findall(r"^```\w+", text, re.M))
    tab = bool(re.search(r"^\|\s*-{3,}", text, re.M))
    h4 = sum(l.startswith("####") for l in L)
    first = next((l for l in L if l.startswith("#")), "")
    s = (20 if len(L) >= 80 else 10 if len(L) >= 50 else 0) + (20 if sec >= 6 else 10 if sec >= 4 else 0) \
        + (15 if co >= 2 else 8 if co == 1 else 0) + (15 if code else 0) + (15 if tab else 0) \
        + (10 if h4 == 0 else 0) + (5 if first.startswith("## ") else 0)
    return {"score": s, "lines": len(L), "sections": sec, "callouts": co, "code_blocks": code, "has_table": tab}

HEDGE = re.compile(r"다를 수 있|따라 달라질 수|버전·설정에 따라|환경에 따라 다")

def delivery_metrics(text):
    """전달 품질의 결정적 대리 지표. LLM 판정이 사람과 맞지 않았던 영역(가독성·시각화·간결함)을 숫자로 남긴다.
    - prose_para_avg / long_paras: 서술 문단의 평균 글자 수, 300자 넘는 문단 수 (모바일에서 한 화면을 넘는 덩어리)
    - max_table_cols / wide_tables: 가장 넓은 표의 열 수, 4열 이상 표 수 (모바일에서 가로 스크롤)
    - long_code_ratio: 코드 줄 중 60자 넘는 비율 (모바일에서 줄바꿈·가로 스크롤)
    - images: 실제 이미지 수
    - ascii_diagrams: 언어 없는 코드블록(텍스트로 그린 그림) 수. 블라인드 비교 2에서 사람이 10쌍 중 8쌍 메모에
      "텍스트로 그린 그림은 가독성이 떨어진다, 실제 그림이 필요하다"고 남겨, 좋은 신호로 세지 않고 따로 센다
    - bullet_ratio: 본문 줄 중 불릿 비율 (메모처럼 끊긴 서술의 신호)
    - hedges: 회피성 문장 수"""
    L = text.splitlines()
    paras, cur, code_lines, long_code, diagrams, in_code = [], [], 0, 0, 0, False
    tables, tcols, bullets, body = 0, [], 0, 0
    for l in L + [""]:
        st = l.strip()
        if st.startswith("```"):
            if not in_code and st == "```":
                diagrams += 1
            in_code = not in_code
            continue
        if in_code:
            code_lines += 1
            long_code += len(l) > 60
            continue
        if st and not st.startswith(("#", "<", "---")):
            body += 1
            bullets += bool(re.match(r"([-*]|\d+\.)\s", st))
        if st.startswith("|") and re.match(r"^\|\s*:?-{3,}", st):
            tables += 1
            tcols.append(st.count("|") - 1)
        prose = st and not st.startswith(("#", "|", "<", ">", "-", "*", "---", "❗")) and not re.match(r"\d+\.\s", st)
        if prose:
            cur.append(st)
        elif cur:
            paras.append(len(" ".join(cur))); cur = []
    images = len(re.findall(r"<img\s", text))
    return {"prose_para_avg": round(sum(paras) / len(paras)) if paras else 0, "long_paras": sum(p > 300 for p in paras),
            "max_table_cols": max(tcols, default=0), "wide_tables": sum(c >= 4 for c in tcols),
            "long_code_ratio": round(long_code / code_lines, 3) if code_lines else 0.0, "images": images, "ascii_diagrams": diagrams,
            "bullet_ratio": round(bullets / body, 3) if body else 0.0, "hedges": len(HEDGE.findall(text))}

def cmd_form(args):
    d = run_dir(args.run)
    out = {note_id(f): {"path": note_rel(f), "generation": generation(f), **form_score(f.read_text()),
                       "delivery": delivery_metrics(f.read_text())}
           for f in files_from(args)}
    dump(d / "form.json", out)
    print(f"L0 form: {len(out)}개 → {(d / 'form.json').relative_to(ROOT)}")

# ---------------------------------------------------------------- L2 꼬리질문 커버리지

Q_SCHEMA = {"type": "object", "required": ["chains"], "properties": {"chains": {"type": "array", "minItems": 3, "maxItems": 3,
    "items": {"type": "object", "required": ["question", "followups"], "properties": {
        "question": {"type": "string"}, "followups": {"type": "array", "minItems": 2, "maxItems": 2, "items": {"type": "string"}}}}}}}

A_SCHEMA = {"type": "object", "required": ["answers"], "properties": {"answers": {"type": "array", "items": {
    "type": "object", "required": ["id", "verdict", "evidence", "missing"], "properties": {
        "id": {"type": "string"}, "verdict": {"type": "string", "enum": ["full", "partial", "none"]},
        "evidence": {"type": "string"}, "missing": {"type": "string"}}}}}}

def chapter_units(subject):
    """CLAUDE.md 주제표에서 이 과목의 (unit, 주제) 목록."""
    cm = (ROOT / "CLAUDE.md").read_text()
    m = re.search(rf"^### {re.escape(subject)} .*?$(.*?)(?=^### |^## |\Z)", cm, re.M | re.S)
    return re.findall(r"^\| (unit\d+) \| (.+?) \|", m.group(1), re.M) if m else []

def scope_hint(f):
    """질문 생성에 챕터 범위를 알려 준다. 제목만 주면 'Common · AOS / 네트워크 계층'이 OSI 네트워크 계층으로,
    'OWASP Top 10' 개요가 XSS 심화 질문으로 읽혀 노트가 답할 수 없는 질문이 나왔다 (커버리지 전후 0, 2026-12-21)."""
    rows = [f"- {u} {t}" for u, t in chapter_units(f.parent.name) if u != f.stem]
    if not rows:
        return ""
    return ("\n\n이 챕터의 다른 유닛 주제 (이 유닛은 챕터 맥락 안에서 읽고, 아래 유닛이 맡는 주제를 깊이 묻지 마라):\n"
            + "\n".join(rows))

def questions_for(f, model, refresh=False):
    """질문 은행은 run과 무관하게 고정 저장한다. 개선 전후에 같은 질문으로 재야 비교가 성립한다."""
    dest = EVAL / "questions" / f"{note_id(f)}.json"
    if dest.exists() and not refresh:
        return json.loads(dest.read_text()), 0.0
    subject = f.parent.name
    title = note_title(f.read_text())
    user = f"과목(챕터): {CHAPTERS.get(subject, subject)}\n유닛 주제: {title}" + scope_hint(f)
    out, cost = claude((PROMPTS / "interviewer.md").read_text(), user, Q_SCHEMA, model)
    qs = []
    for i, ch in enumerate(out["chains"], 1):
        qs.append({"id": f"q{i}", "depth": 0, "text": ch["question"]})
        for j, fu in enumerate(ch["followups"], 1):
            qs.append({"id": f"q{i}-f{j}", "depth": j, "text": fu})
    bank = {"note": note_rel(f), "topic": title, "model": model, "questions": qs}
    dump(dest, bank)
    return bank, cost

def coverage_for(f, run, model):
    dest = run_dir(run) / "coverage" / f"{note_id(f)}.json"
    if dest.exists():
        return json.loads(dest.read_text())
    bank, c1 = questions_for(f, model)
    qtext = "\n".join(f"[{q['id']}] {q['text']}" for q in bank["questions"])
    user = f"<note>\n{f.read_text()}\n</note>\n\n<questions>\n{qtext}\n</questions>"
    out, c2 = claude((PROMPTS / "answerability.md").read_text(), user, A_SCHEMA, model)
    w = {"full": 1.0, "partial": 0.5, "none": 0.0}
    ans = {a["id"]: a for a in out["answers"]}
    rows = [{**q, **{k: ans.get(q["id"], {}).get(k, "") for k in ("verdict", "evidence", "missing")}} for q in bank["questions"]]
    scored = [r for r in rows if r["verdict"] in w]
    by_depth = {}
    for dep in (0, 1, 2):
        xs = [w[r["verdict"]] for r in scored if r["depth"] == dep]
        by_depth[str(dep)] = round(sum(xs) / len(xs), 3) if xs else None
    res = {"note": bank["note"], "generation": generation(f), "model": model,
           "coverage": round(sum(w[r["verdict"]] for r in scored) / max(len(scored), 1), 3),
           "coverage_by_depth": by_depth, "answers": rows, "cost_usd": round(c1 + c2, 4)}
    dump(dest, res)
    return res

def cmd_questions(args):
    fs = files_from(args)
    print(f"질문 은행 생성: {len(fs)}개")
    parallel(lambda f: questions_for(f, args.model, args.refresh), fs, args.jobs)

def cmd_coverage(args):
    fs = files_from(args)
    print(f"L2 coverage: {len(fs)}개")
    _, err = parallel(lambda f: coverage_for(f, args.run, args.model), fs, args.jobs)
    if err:
        dump(run_dir(args.run) / "errors-coverage.json", err)

def load_pairs(args):
    """golden/pairs.json(현재 노트 vs 재작성안) 또는 golden/holdout.json(기존 노트끼리)을 읽는다.
    holdout 쌍은 A/B가 {src, gen, md, html} 객체이고, 사람 라벨이 content(내용만)와 overall(전체) 두 개다."""
    return json.loads((EVAL / "golden" / (args.pairs or "pairs.json")).read_text())

def pair_text(p, side):
    v = p[side]
    return v["md"] if isinstance(v, dict) else v

def cached(d, key, fn):
    """판정 원본을 저장해 두고, 사람 라벨을 나중에 채운 뒤 다시 돌려도 API를 또 부르지 않게 한다."""
    f = d / "raw" / f"{key.replace(':', '-')}.json"
    if f.exists():
        return json.loads(f.read_text())
    out = fn(key)
    dump(f, out)
    return out

def side_label(p, side):
    """판정 결과(A/B/tie)를 사람 라벨과 같은 이름으로 바꾼다."""
    if side == "tie":
        return "tie"
    if "current_side" in p:
        return "current" if side == p["current_side"] else "rewrite"
    return side

def human_labels(p):
    h = p.get("human") or {}
    if "current_side" in p:
        return {"overall": h.get("winner")}
    m = {"S": "tie", "A": "A", "B": "B", None: None}
    return {"content": m.get(h.get("content")), "overall": m.get(h.get("overall"))}

def agreement(rows):
    out = {}
    for k in ("content", "overall"):
        lab = [r for r in rows if r["human"].get(k)]
        if lab:
            out[f"agree_{k}"] = round(sum(r["judge"] == r["human"][k] for r in lab) / len(lab), 3)
            out[f"labeled_{k}"] = len(lab)
    return out

def calibrate_score(args):
    """쌍의 두 버전을 각각 따로 채점하고 총점 차이로 승자를 정한다(|차이| <= margin 이면 tie).
    통째 비교(pairwise)와 달리 항목별 점수가 남으므로, 사람 판단이 어느 항목과 맞는지 볼 수 있다."""
    pairs = load_pairs(args)
    rtext, ids = load_rubric(args.rubric)
    system = (PROMPTS / "judge.md").read_text().replace("{{RUBRIC}}", rtext)
    d = run_dir(args.run)

    def one(key):
        pid, side = key.split(":")
        p = next(x for x in pairs if x["id"] == pid)
        out, cost = claude(system, f"주제: {p['title']} (개념노트의 한 구간)\n\n<note>\n{pair_text(p, side)}\n</note>", judge_schema(ids), args.model)
        return {"scores": {c["id"]: c["score"] for c in out["criteria"]}, "criteria": out["criteria"], "cost_usd": cost}

    keys = [f"{p['id']}:{s}" for p in pairs for s in ("A", "B")]
    print(f"CAL(score): 쌍 {len(pairs)}개 × 2버전")
    res, err = parallel(lambda k: cached(d, k, one), keys, args.jobs)
    rows = []
    for p in pairs:
        a, b = res.get(f"{p['id']}:A"), res.get(f"{p['id']}:B")
        if not (a and b):
            continue
        diff = sum(b["scores"].values()) - sum(a["scores"].values())
        win = "tie" if abs(diff) <= args.margin else ("B" if diff > 0 else "A")
        rows.append({"id": p["id"], "title": p["title"], "A": a["scores"], "B": b["scores"], "diff_B_minus_A": diff,
                     "judge": side_label(p, win), "human": human_labels(p)})
    summary = {"mode": "score", "pairs_file": args.pairs or "pairs.json", "rubric": args.rubric, "model": args.model,
               "margin": args.margin, "pairs": len(rows), **agreement(rows),
               "cost_usd": round(sum(x["cost_usd"] for x in res.values()), 4), "errors": err}
    dump(d / "calibration.json", {"summary": summary, "rows": rows})
    print(json.dumps(summary, ensure_ascii=False, indent=2))

# ---------------------------------------------------------------- L1 루브릭 판정

def judge_schema(ids):
    return {"type": "object", "required": ["criteria", "suspicious_claims", "summary"], "properties": {
        "criteria": {"type": "array", "minItems": len(ids), "maxItems": len(ids), "items": {
            "type": "object", "required": ["id", "evidence", "reasoning", "score"], "properties": {
                "id": {"type": "string", "enum": ids}, "evidence": {"type": "array", "items": {"type": "string"}},
                "reasoning": {"type": "string"}, "score": {"type": "integer", "enum": [0, 1, 2]}}}},
        "suspicious_claims": {"type": "array", "items": {"type": "string"}}, "summary": {"type": "string"}}}

def judge_for(f, run, model, rubric):
    dest = run_dir(run) / "judge" / f"{note_id(f)}.json"
    if dest.exists():
        return json.loads(dest.read_text())
    rtext, ids = load_rubric(rubric)
    system = (PROMPTS / "judge.md").read_text().replace("{{RUBRIC}}", rtext)
    out, cost = claude(system, f"<note>\n{f.read_text()}\n</note>", judge_schema(ids), model)
    scores = {c["id"]: c["score"] for c in out["criteria"]}
    missing = [i for i in ids if i not in scores]
    if missing:
        raise RuntimeError(f"판정 누락 항목: {missing}")
    res = {"note": note_rel(f), "generation": generation(f), "model": model, "rubric": rubric,
           "rubric_hash": sha(rtext), "scores": scores, "total": sum(scores.values()),
           "score100": round(sum(scores.values()) / (2 * len(ids)) * 100, 1), **out, "cost_usd": round(cost, 4)}
    dump(dest, res)
    return res

def cmd_judge(args):
    fs = files_from(args)
    print(f"L1 judge ({args.rubric}): {len(fs)}개")
    _, err = parallel(lambda f: judge_for(f, args.run, args.model, args.rubric), fs, args.jobs)
    if err:
        dump(run_dir(args.run) / "errors-judge.json", err)

# ---------------------------------------------------------------- 캘리브레이션

P_SCHEMA = {"type": "object", "required": ["winner", "deciding_criteria", "reasoning"], "properties": {
    "winner": {"type": "string", "enum": ["A", "B", "tie"]}, "deciding_criteria": {"type": "array", "items": {"type": "string"}},
    "reasoning": {"type": "string"}}}

def cmd_calibrate(args):
    """블라인드 쌍을 A→B, B→A 두 순서로 판정한다.
    - 위치 일관성: 순서를 바꿔도 같은 쪽을 고르는가 → 위치 편향 측정
    - 사람 일치율: pairs.json은 human.winner(current/rewrite/tie), holdout.json은 human.content / human.overall과 비교"""
    if args.mode == "score":
        return calibrate_score(args)
    pairs = load_pairs(args)
    rtext, _ = load_rubric(args.rubric)
    system = (PROMPTS / "pairwise.md").read_text().replace("{{RUBRIC}}", rtext)
    d = run_dir(args.run)

    def one(key):
        pid, order = key.split(":")
        p = next(x for x in pairs if x["id"] == pid)
        first, second = (pair_text(p, "A"), pair_text(p, "B")) if order == "AB" else (pair_text(p, "B"), pair_text(p, "A"))
        user = f"주제: {p['title']}\n\n<version_A>\n{first}\n</version_A>\n\n<version_B>\n{second}\n</version_B>"
        out, cost = claude(system, user, P_SCHEMA, args.model)
        w = out["winner"]
        orig = w if (order == "AB" or w == "tie") else ("B" if w == "A" else "A")
        return {**out, "label": side_label(p, orig), "cost_usd": cost}

    keys = [f"{p['id']}:{o}" for p in pairs for o in ("AB", "BA")]
    print(f"CAL: 쌍 {len(pairs)}개 × 2순서")
    res, err = parallel(lambda k: cached(d, k, one), keys, args.jobs)
    rows = []
    for p in pairs:
        ab, ba = res.get(f"{p['id']}:AB"), res.get(f"{p['id']}:BA")
        if not (ab and ba):
            continue
        consistent = ab["label"] == ba["label"]
        rows.append({"id": p["id"], "title": p["title"], "AB": ab, "BA": ba, "consistent": consistent,
                     "judge": ab["label"] if consistent else "inconsistent", "human": human_labels(p)})
    summary = {"mode": "pairwise", "pairs_file": args.pairs or "pairs.json", "rubric": args.rubric, "model": args.model,
               "pairs": len(rows), "position_consistency": round(sum(r["consistent"] for r in rows) / max(len(rows), 1), 3),
               **agreement(rows), "cost_usd": round(sum(x["cost_usd"] for x in res.values()), 4), "errors": err}
    dump(d / "calibration.json", {"summary": summary, "rows": rows})
    print(json.dumps(summary, ensure_ascii=False, indent=2))

# ---------------------------------------------------------------- 리포트

def cmd_report(args):
    d = run_dir(args.run)
    form = json.loads((d / "form.json").read_text()) if (d / "form.json").exists() else {}
    judge = {p.stem: json.loads(p.read_text()) for p in sorted((d / "judge").glob("*.json"))} if (d / "judge").exists() else {}
    cov = {p.stem: json.loads(p.read_text()) for p in sorted((d / "coverage").glob("*.json"))} if (d / "coverage").exists() else {}
    ids = sorted(set(form) | set(judge) | set(cov))
    gen = lambda i: (form.get(i) or judge.get(i) or cov.get(i))["generation"]
    avg = lambda xs: round(sum(xs) / len(xs), 1) if xs else None
    crit = list(next(iter(judge.values()))["scores"]) if judge else []

    L = [f"# 평가 리포트: {args.run}", ""]
    if judge:
        j0 = next(iter(judge.values()))
        L.append(f"루브릭 `{j0['rubric']}` (hash `{j0['rubric_hash']}`), 판정 모델 `{j0['model']}`")
    L += ["", "## 세대별 요약", "", "| 세대 | 노트 수 | 형식 점수 | 루브릭 점수 | 꼬리질문 커버리지 | 대표 질문 | 꼬리 1 | 꼬리 2 |",
          "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for g in ("G0", "G1", "G2", "전체"):
        sel = [i for i in ids if g == "전체" or gen(i) == g]
        if not sel:
            continue
        fs = [form[i]["score"] for i in sel if i in form]
        js = [judge[i]["score100"] for i in sel if i in judge]
        cs = [cov[i]["coverage"] * 100 for i in sel if i in cov]
        dep = [avg([cov[i]["coverage_by_depth"][k] * 100 for i in sel if i in cov and cov[i]["coverage_by_depth"][k] is not None]) for k in ("0", "1", "2")]
        L.append(f"| **{g}** | {len(sel)} | {avg(fs)} | {avg(js)} | {avg(cs)} | {dep[0]} | {dep[1]} | {dep[2]} |")
    dkeys = list(next(iter(form.values()))["delivery"]) if form and "delivery" in next(iter(form.values())) else []
    if dkeys:
        L += ["", "## 전달 지표 (결정적, 세대별 평균)", "", "| 세대 | " + " | ".join(dkeys) + " |", "| --- |" + " --- |" * len(dkeys)]
        for g in ("G0", "G1", "G2", "전체"):
            sel = [i for i in form if g == "전체" or form[i]["generation"] == g]
            if sel:
                L.append(f"| **{g}** | " + " | ".join(str(round(sum(form[i]["delivery"][k] for i in sel) / len(sel), 2)) for k in dkeys) + " |")
    if crit:
        L += ["", "## 루브릭 항목별 평균 (0–2)", "", "| 세대 | " + " | ".join(crit) + " |", "| --- |" + " --- |" * len(crit)]
        for g in ("G0", "G1", "G2", "전체"):
            sel = [i for i in judge if g == "전체" or gen(i) == g]
            if sel:
                L.append(f"| **{g}** | " + " | ".join(str(round(sum(judge[i]["scores"][c] for i in sel) / len(sel), 2)) for c in crit) + " |")
    L += ["", "## 노트별", "", "| 노트 | 세대 | 형식 | 루브릭 | 커버리지 | 판정 요약 |", "| --- | --- | --- | --- | --- | --- |"]
    for i in ids:
        L.append(f"| {i} | {gen(i)} | {form.get(i, {}).get('score', '')} | {judge.get(i, {}).get('score100', '')} | "
                 f"{round(cov[i]['coverage'] * 100, 1) if i in cov else ''} | {judge.get(i, {}).get('summary', '').replace('|', '/')} |")
    sus = [(i, s) for i in judge for s in judge[i].get("suspicious_claims", [])]
    if sus:
        L += ["", "## 사람 검토가 필요한 문장 (suspicious_claims)", ""] + [f"- `{i}`: {s}" for i, s in sus]
    cost = sum(x.get("cost_usd", 0) for x in list(judge.values()) + list(cov.values()))
    L += ["", f"총 비용: ${cost:.2f}"]
    (d / "report.md").write_text("\n".join(L) + "\n")
    print(f"리포트 → {(d / 'report.md').relative_to(ROOT)}")

def cmd_all(args):
    cmd_form(args); cmd_coverage(args); cmd_judge(args); cmd_report(args)

# ---------------------------------------------------------------- CLI

def main():
    ap = argparse.ArgumentParser(description="개념노트 평가 하네스")
    sp = ap.add_subparsers(dest="cmd", required=True)

    def common(p, run=True):
        p.add_argument("files", nargs="*", help="평가할 노트 경로")
        p.add_argument("--sample", help="샘플 목록 파일 (samples/*.txt)")
        p.add_argument("--model", default="sonnet", help="판정 모델 (기본 sonnet)")
        p.add_argument("--rubric", default="v2")
        p.add_argument("--jobs", type=int, default=4)
        if run:
            p.add_argument("--run", required=True, help="결과 저장 이름 (results/<run>)")

    p = sp.add_parser("sample"); p.add_argument("--per-gen", type=int, default=10); p.add_argument("--seed", type=int, default=42)
    p.add_argument("--name", default="baseline"); p.set_defaults(fn=cmd_sample)
    for name, fn in (("form", cmd_form), ("coverage", cmd_coverage), ("judge", cmd_judge), ("all", cmd_all)):
        p = sp.add_parser(name); common(p); p.set_defaults(fn=fn)
    p = sp.add_parser("questions"); common(p, run=False); p.add_argument("--refresh", action="store_true"); p.set_defaults(fn=cmd_questions)
    p = sp.add_parser("calibrate"); p.add_argument("--run", required=True); p.add_argument("--model", default="sonnet")
    p.add_argument("--rubric", default="v0"); p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--mode", choices=["pairwise", "score"], default="pairwise"); p.add_argument("--margin", type=int, default=1)
    p.add_argument("--pairs", help="golden/ 아래 쌍 파일 (기본 pairs.json, 새 쌍 검증은 holdout.json)")
    p.set_defaults(fn=cmd_calibrate)
    p = sp.add_parser("report"); p.add_argument("--run", required=True); p.set_defaults(fn=cmd_report)

    args = ap.parse_args()
    args.fn(args)

if __name__ == "__main__":
    main()
