#!/usr/bin/env python3
"""출처 기반 개선. 이미 있는 노트를 공식 문서와 먼저 비교하고, 그 결과로 고친다.

  audit    source-auditor가 공식 문서와 양방향 비교 → docs/sources/<노트>.md (여기서 멈추고 사람이 출처를 본다)
  improve  그 결과를 처방으로 ② 개선 → ③ 검사 → ④ 출처 재확인(고친 것·넣은 것 전부) → ⑤ 마무리 (pipeline.py의 단계를 그대로 쓴다)
  record   저장된 감사 결과로 docs/sources/의 출처 기록만 다시 쓴다 (비용 없음)
  status   실행별 요약

pipeline.py batch와 다른 점
  - 기준이 before-improve 태그가 아니라 audit할 때의 노트다 (before.md로 떠 둔다)
  - 공식 문서와 반대되는 원래 사실은 지키지 않는다
  - 분량 상한이 작다 (원래 줄 수 + 25, 최소 220). 넣은 만큼 줄인다
  - 기록은 eval/sourced/<run>/<노트>/ 에 따로 쌓고 eval/pipeline/progress.json은 건드리지 않는다

예시
  S=.claude/skills/improve-notes/scripts/sourced.py
  python3 $S audit --run r1 network/unit16 lang-java/unit02
  python3 $S improve --run r1 network/unit16
"""
import argparse, html, json, re, subprocess, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pipeline as P  # noqa: E402
import pdftext  # noqa: E402
import run  # noqa: E402
from run import ROOT, EVAL, dump, note_id  # noqa: E402

RECORDS = ROOT / "docs" / "sources"
BAD = ["wrong", "outdated", "missing_condition", "overstated"]
VERDICT_KO = {"supported": "확인", "wrong": "틀림", "outdated": "옛 정보", "missing_condition": "조건 빠짐",
              "overstated": "과장", "not_found": "근거 못 찾음"}
GRADE_KO = {"standard": "표준", "official": "공식", "textbook": "교재"}
S = {"type": "string"}

def arr(props, required=None):
    return {"type": "array", "items": {"type": "object", "required": required or list(props), "properties": props}}

AUDIT_SCHEMA = {"type": "object", "required": ["sources", "claims", "diagrams", "missing", "flow", "cut"], "properties": {
    "sources": arr({"id": S, "title": S, "url": S, "grade": {"type": "string", "enum": list(GRADE_KO)},
                    "version": S, "opened": {"type": "boolean"}, "note": S}),
    "claims": arr({"excerpt": S, "verdict": {"type": "string", "enum": list(VERDICT_KO)},
                   "severity": {"type": "string", "enum": ["high", "medium", "low", "none"]},
                   "source_id": S, "quote": S, "fix": S}),
    "diagrams": arr({"path": S, "trace": S, "ok": {"type": "boolean"}, "problem": S}),
    "missing": arr({"concept": S, "class": {"type": "string", "enum": ["add", "reference"]}, "why": S, "size": S,
                    "source_id": S, "quote": S, "other_unit": S}),
    "flow": arr({"where": S, "problem": S, "fix": S}),
    "cut": {"type": "array", "items": S}}}

def setup(name):
    """pipeline의 저장 위치와 기준을 이 실행 것으로 바꾼다."""
    P.PIPE = EVAL / "sourced" / name
    P.PROGRESS = P.PIPE / "progress.json"
    P.BASE = "HEAD"
    P.RISKY = re.compile("")  # 새로 넣은 사실도 전부 출처를 다시 연다
    P.head_text = lambda f: (P.wd(f) / "before.md").read_text()
    P.line_cap = lambda f: max(220, len(P.head_text(f).splitlines()) + 25)
    P.REDRAW = True  # 원본 없는 옛 그림이 남으면 검사에서 떨어진다
    P.improve = resumable(P.improve, lambda a: f"improve-{a[0]}.json")
    P.gate = resumable(P.gate, lambda a: f"gate-{a[0]}.json")
    P.verify_sources = resumable(P.verify_sources, lambda a: "sources.json")
    P.diagnose = lambda f: {"cost_usd": 0.0}  # 처방은 audit이 만들었다

SEE_SCHEMA = {"type": "object", "required": ["images"], "properties": {"images": arr({"path": S, "content": S})}}

def old_images(f, text):
    """원본(SVG·JSON)이 없는 옛 PNG를 글로 옮긴다. 감사관이 내용을 대조하고 편집자가 이 글을 보고 다시 그린다."""
    dest = P.wd(f) / "old-images.json"
    if dest.exists():
        return P.load(dest), 0.0
    olds = [r for r in re.findall(r'<img src="' + re.escape(P.IMG_URL) + r'([^"]+)"', text) if not P.diagram_source(r)]
    out, cost = [], 0.0
    if olds:
        parts = ["각 그림을 보지 못하는 사람이 똑같이 다시 그릴 수 있게 글로 옮긴다. 모든 글자와 값, 상자·표·노드의 배치, "
                 "화살표가 어디에서 어디로 가는지, 단계의 순서, 색이 뜻하는 것을 빠짐없이 적는다. 틀려 보여도 고치지 말고 보이는 대로 적는다. "
                 "path에는 그림 앞에 적힌 이름을 그대로 쓴다."]
        for r in olds:
            parts += [f"그림: {r}", ROOT / "images" / r]
        res, cost = run.see("너는 그림을 정확하게 글로 옮기는 사람이다.", parts, SEE_SCHEMA, P.load_agent("source-auditor")[0]["model"])
        out = res["images"]
        if {x["path"] for x in out} != set(olds):
            raise RuntimeError(f"옛 그림을 글로 옮기지 못함: {olds}")
    dump(dest, out)
    return out, cost

def diagram_text(f, text, olds=()):
    """그림 원본(SVG·JSON)의 글자. PNG를 보내지 않고도 그림 속 사실을 대조할 수 있다."""
    out = [f"[{x['path']}] (원본 파일이 없어 그림을 글로 옮긴 것)\n{x['content']}" for x in olds]
    for r in re.findall(r'<img src="' + re.escape(P.IMG_URL) + r'([^"]+)"', text):
        src = ROOT / "tools/diagram/src" / r
        svg, js = src.with_suffix(".svg"), src.with_suffix(".json")
        if svg.exists():
            t = re.findall(r'<text[^>]*?x="([\d.]+)"[^>]*?y="([\d.]+)"[^>]*>(.*?)</text>', svg.read_text(), re.S)
            out.append(f"[{r}] (x,y 글자)\n" + "\n".join(f"{x},{y} {html.unescape(re.sub('<[^>]+>', '', s)).strip()}" for x, y, s in t))
        elif js.exists():
            out.append(f"[{r}]\n{js.read_text()}")
    return "\n\n".join(out) or "(없음)"

NORM = lambda s: re.sub(r"[\W_]+", "", html.unescape(s)).lower()
PAGES = {}
MYSQL = re.compile(r"https?://dev\.mysql\.com/doc/refman/(\d+\.\d+)/en/")

def same_text(url):
    """자동 접속을 막는 문서를 같은 내용의 공식 PDF로 바꾼다."""
    m = MYSQL.match(url)
    return f"https://downloads.mysql.com/docs/refman-{m.group(1)}-en.a4.pdf" if m else url

def quote_in(url, quote):
    """인용문이 문서에 실제로 있는지 글자로 확인한다. True/False, 문서를 받을 수 없으면 None."""
    if not quote or not re.match(r"https?://", url):
        return None
    url = same_text(url)
    if url.startswith("https://downloads.mysql.com/") and url not in PAGES:
        PAGES[url] = NORM(" ".join(pdftext.pages(url) or [])) or None
    if url not in PAGES:
        r = subprocess.run(["curl", "-sL", "--proto", "=http,https", "--max-time", "30", "--max-filesize", "20000000",
                            "-A", "Mozilla/5.0", "-w", "\n%{http_code}", "--", url], capture_output=True)
        body, _, code = r.stdout.decode("utf-8", "ignore").rpartition("\n")
        ok = r.returncode == 0 and code == "200" and not body.startswith("%PDF") and len(body) > 3000
        # 표준 RFC 글의 쪽 머리글이 문장 중간에 끼면 못 찾으므로 없앤다
        body = re.sub(r"\n[^\n]*\[Page \d+\]\n\f?\n?[^\n]*\n", "\n", body)
        PAGES[url] = NORM(re.sub(r"<(script|style).*?</\1>|<[^>]+>", " ", body, flags=re.S)) if ok else None
        if r.stdout.startswith(b"%PDF"):
            PAGES[url] = NORM(" ".join(pdftext.pages(url) or [])) or None
    page = PAGES[url]
    if page is None:
        return None
    return all(x in page for x in quote_parts(quote))

def quote_parts(quote):
    """이어 적은 인용(… 또는 /)을 문장마다 나눈다. 따옴표로 묶은 문장이 있으면 그 안만 본다."""
    inner = re.findall(r'"([^"]{15,})"', quote)
    return [n for q in (inner or [quote]) for x in re.split(r"\[?\.\.\.\]?|…|\s/\s", q) if (n := NORM(x))]

def quote_in_any(urls, quote):
    """근거 문서가 여럿이면 문장마다 어느 한 문서에 있으면 된다."""
    if not urls or not quote:
        return None
    res = [[quote_in(u, p) for u in urls] for p in quote_parts(quote)]
    return True if all(True in r for r in res) else None if any(True not in r and None in r for r in res) else False

def locate(text, excerpt):
    """노트에서 그 문장의 줄 번호. 마크다운 기호와 공백은 무시한다."""
    x = NORM(excerpt)
    return next((i for i, l in enumerate(text.splitlines(), 1) if x and x in NORM(l)), None)

def audit(f):
    P.ctx(f, "audit")
    d, text = P.wd(f), f.read_text()
    (d / "before.md").write_text(text)
    olds, ocost = old_images(f, text)
    out, cost, _ = P.agent("source-auditor",
        f"오늘 날짜: {time.strftime('%Y-%m-%d')}\n\n<unit>{run.repo_path(f)}</unit>\n\n<note>\n{text}\n</note>\n\n"
        f"<diagrams>\n{diagram_text(f, text, olds)}\n</diagrams>\n\n<unit_map>\n{P.scope_map(f)}\n</unit_map>", AUDIT_SCHEMA, timeout=2400)
    cost += ocost
    src = {s["id"]: s for s in out["sources"]}
    for c in out["claims"] + out["missing"]:
        s = src.get(c["source_id"])
        c["quote_ok"] = quote_in(s["url"], c["quote"]) if s else None
        if not s or not s["opened"]:
            c["no_source"] = True  # 열지 않은 문서는 근거가 아니다
    for c in out["claims"]:
        c["line"] = locate(text, c["excerpt"])
    res = {"note": P.rel(f), "date": time.strftime("%Y-%m-%d"), "sha": run.sha(text), "model": P.load_agent("source-auditor")[0]["model"], "old_images": olds,
           **out, "cost_usd": round(cost, 4)}
    dump(d / "audit.json", res)
    (d / "prescription.md").write_text(prescription(res))
    record(f, res)
    P.set_progress(f, status="출처 확인 대기", audit=counts(res), cost_usd=res["cost_usd"])
    return res

def counts(a):
    c = {v: sum(x["verdict"] == v for x in a["claims"]) for v in VERDICT_KO}
    return {**{k: v for k, v in c.items() if v}, "빠진 개념": sum(m["class"] == "add" for m in a["missing"]), "그림 오류": sum(not x["ok"] for x in a["diagrams"]), "흐름": len(a["flow"]),
            "인용 불일치": sum(x.get("quote_ok") is False for x in a["claims"] + a["missing"])}

def mark(x):
    if x.get("no_source"):
        return " **[출처를 열지 못함: 직접 공식 문서로 확인되지 않으면 고치지 않는다]**"
    if x.get("quote_ok") is False:
        return " **[인용문이 문서에서 그대로 찾아지지 않음: 문서를 직접 열어 확인한 뒤에만 반영한다]**"
    return ""

def prescription(a):
    src = {s["id"]: s for s in a["sources"]}
    url = lambda x: src.get(x["source_id"], {}).get("url", "없음")
    bad = sorted((c for c in a["claims"] if c["verdict"] in BAD), key=lambda c: ["high", "medium", "low", "none"].index(c["severity"]))
    L = ["# 처방: 공식 문서 기준 개선", "",
         "독립된 감사관이 이 노트를 공식 문서와 비교한 결과다. 아래 항목을 반영하고, 지적되지 않은 맞는 설명·예시·그림은 살린다.", "",
         "## 1. 공식 문서와 다른 곳 (지켜야 할 원래 사실보다 우선)", "",
         "아래 문장의 사실은 지키지 않고 고친다. 고친 것은 모두 corrected_facts에 출처 URL과 함께 적는다. 같은 내용이 표·그림·정리에 또 있으면 함께 고친다.", ""]
    L += [f"- [{VERDICT_KO[c['verdict']]} · {c['severity']}] \"{c['excerpt']}\"\n  - 원문: {c['quote'] or '(없음)'}\n  - 출처: {url(c)}\n  - 고칠 방향: {c['fix']}{mark(c)}" for c in bad] or ["(없음)"]
    L += [f"- [그림] {x['path']}: {x['problem']} 그림 원본을 고치고 PNG를 다시 만든다. 보고는 corrected_facts가 아니라 diagrams에만 적는다 (그림은 검사관이 따로 본다)" for x in a["diagrams"] if not x["ok"]]
    L += [f"- [옛 그림] {x['path']}: 원본이 없다. 아래 내용을 이 노트의 다른 그림과 같은 판으로 새로 그려 바꾼다 (표나 코드로 더 잘 보이면 그렇게 한다). "
          f"새 파일 이름은 내용을 뜻하는 영어로 짓고, 글자는 용어집에 맞춘다. 위에 이 그림의 지적이 있으면 함께 고친다. 옛 PNG는 지우지 않는다. diagrams에 적는다\n  - 내용: {x['content']}"
          for x in a.get("old_images", [])]
    nf = [c for c in a["claims"] if c["verdict"] == "not_found"]
    L += ["", "## 2. 근거를 찾지 못한 문장", "", "틀렸다는 뜻이 아니다. 널리 알려진 기본 사실은 둔다. 수치·용어·권장은 공식 문서에서 찾으면 그에 맞추고, 못 찾으면 관행이나 경험칙임을 밝히거나 뺀다.", ""]
    L += [f"- \"{c['excerpt']}\" {c['fix']}" for c in nf] or ["(없음)"]
    L += ["", "## 3. 빠진 개념", "", "`추가`만 넣는다. 분량 상한 안에서 짧게 넣고 added_facts에 출처를 적는다. `참조`는 필요할 때 한 줄 참조로 끝낸다.", ""]
    L += [f"- [{'추가' if m['class'] == 'add' else '참조 ' + m['other_unit']}] **{m['concept']}** ({m['size']}): {m['why']}\n  - 출처: {url(m)}{mark(m)}" for m in a["missing"]] or ["(없음)"]
    L += ["", "## 4. 흐름", "", "배우는 순서로 놓는다: 왜 필요한가 → 핵심 개념 → 동작 원리 → 예외와 한계 → 선택 기준. 공식 문서의 목차를 따라가지 않는다.", ""]
    L += [f"- {x['where']}: {x['problem']} → {x['fix']}" for x in a["flow"]] or ["(문제 없음. 순서를 바꾸지 않는다)"]
    L += ["", "## 5. 줄일 수 있는 곳", ""] + ([f"- {x}" for x in a["cut"]] or ["(없음)"])
    return "\n".join(L) + "\n"

def record(f, a, after=None):
    """사람이 보는 출처 기록. 근거 문서, 그 문서로 확인한 곳, 지적, 근거를 못 찾은 것을 남긴다."""
    c, esc = counts(a), lambda s: s.replace("|", "\\|").replace("\n", " ")
    where = lambda x: f"{x['line']}행" if x.get("line") else "위치 못 찾음·그림"
    def quote(x):
        """근거가 된 원문 한두 문장. 문서에서 글자로 확인하지 못한 인용은 그렇다고 적는다."""
        q = re.sub(r"\s+", " ", x.get("quote") or "").strip()
        return f"\n  - 원문: \"{q}\"" + ("" if x.get("quote_ok") else " (문서에서 글자로 확인하지 못함)") if q else ""
    title = {s["id"]: f"[{esc(s['title'])}]({s['url']})" for s in a["sources"]}
    source = lambda x: f"\n  - 출처: {title[x['source_id']]}" if x["source_id"] in title and x.get("quote") else ""
    L = [f"# 출처 기록: {P.rel(f)[:-3]}", "",
         f"{a['date']} 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `{a['sha']}`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.", "",
         " · ".join(f"{VERDICT_KO.get(k, k)} {v}" for k, v in c.items()), "", "## 근거 문서", "",
         "| **등급** | **문서** | **확인한 곳** |", "| --- | --- | --- |"]
    for s in sorted(a["sources"], key=lambda s: list(GRADE_KO).index(s["grade"])):
        used = [where(x) for x in a["claims"] if x["source_id"] == s["id"]]
        name = f"[{esc(s['title'])}]({s['url']})" + (f" ({esc(s['version'])})" if s["version"] else "")
        L.append(f"| {GRADE_KO[s['grade']]} | {name} | {', '.join(dict.fromkeys(used)) or '직접 근거 아님'}{'' if s['opened'] else ' (열지 못함)'} |")
    L += ["", "## 고칠 곳", ""]
    L += [f"- **{where(x)} {VERDICT_KO[x['verdict']]}**: {x['excerpt']}\n  - {x['fix']}" + quote(x) + source(x)
          for x in a["claims"] if x["verdict"] in BAD] or ["- 없음"]
    L += [f"- **그림 {x['path']}**: {x['problem']}" for x in a["diagrams"] if not x["ok"]]
    L += ["", "## 빠진 개념", ""] + ([f"- **{m['concept']}**: {m['why']}" + quote(m) + source(m) for m in a["missing"] if m["class"] == "add"] or ["- 없음"])
    L += ["", "## 근거를 찾지 못한 곳", ""] + ([f"- {where(x)}: {x['excerpt']}" for x in a["claims"] if x["verdict"] == "not_found"] or ["- 없음"])
    if after:
        L += ["", "## 개선 뒤 재확인", "", "고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.", ""]
        L += [f"- [{x['verdict']}] {x.get('claim', '')} ({x.get('source', '')})" + quote(x) for x in after["claims"]] or ["- 대조할 주장 없음"]
    RECORDS.mkdir(parents=True, exist_ok=True)
    (RECORDS / f"{note_id(f)}.md").write_text("\n".join(L) + "\n")

def rerecord(f):
    """저장된 감사 결과로 출처 기록만 다시 쓴다. AI를 부르지 않는다."""
    d = P.wd(f)
    a, sv = P.load(d / "audit.json"), P.load(d / "sources.json")
    for c in (sv or {}).get("claims", []):
        if not c.get("quote_ok"):
            c["quote_ok"] = quote_in_any(re.findall(r"https?://[^\s),]+", c.get("source", "")), c.get("quote", ""))
    url = {s["id"]: s["url"] for s in a["sources"]}
    for c in a["claims"] + a["missing"]:
        if c.get("quote") and not c.get("quote_ok") and c["source_id"] in url:
            c["quote_ok"] = quote_in(url[c["source_id"]], c["quote"])
    record(f, a, sv)
    dump(d / "audit.json", a)
    if not (d / "improve-1.json").exists():  # 아직 고치기 전이면 처방의 인용 표시도 맞춘다
        (d / "prescription.md").write_text(prescription(a))
    if sv:
        dump(d / "sources.json", sv)

def improve(f, retry):
    d = P.wd(f)
    a = P.load(d / "audit.json")
    if not a:
        raise RuntimeError("audit을 먼저 돌린다")
    st = (P.load(P.PROGRESS) or {}).get(P.rel(f), {}).get("status", "")
    if st.startswith(("검사", "근거 미확인")):
        raise RuntimeError("이미 개선이 끝났다")
    if not (d / "improve-1.json").exists() and (d / "before.md").read_text() != f.read_text():
        raise RuntimeError("audit 뒤에 노트가 바뀌었다. 고치다 멈춘 것이면 before.md로 되돌리고, 사람이 고친 것이면 audit을 다시 돌린다")
    P.process(f, retry)
    rerecord(f)
    sv = P.load(d / "sources.json")
    # 출처로 확인되지 않았는데 마무리에서도 고치지 않은 문장이 있으면 통과로 표시하지 않는다
    acts = {x["id"]: x["action"] for x in (P.load(d / "finish.json") or {}).get("sources", [])}
    left = [c for c in (sv or {}).get("claims", []) if c["verdict"] != "supported" and acts.get(c["id"], "skipped") == "skipped"]
    pr = P.load(P.PROGRESS)[P.rel(f)]
    if left and pr["status"].startswith("검사 통과"):
        P.set_progress(f, status=f"근거 미확인 {len(left)}개 · 사람 확인 필요",
                       fails=[f"[{c['verdict']}] {c.get('claim', '')}" for c in left])
    P.set_progress(f, cost_usd=round((P.load(P.PROGRESS)[P.rel(f)].get("cost_usd") or 0) + a["cost_usd"], 3))

def status():
    for k, v in sorted((P.load(P.PROGRESS) or {}).items()):
        print(f"{k}: {v['status']} ${v.get('cost_usd', 0):.2f}\n  감사 {v.get('audit')}")
        if "lines_after" in v:
            print(f"  줄 {v['lines_before']}→{v['lines_after']}, 커버리지 {v['coverage_before']}→{v['coverage_after']}, 재확인 {v.get('sources')}")
        for x in v.get("fails", []):
            print(f"  ✗ {x[:300]}")
        if v["status"] == "오류":
            print(f"  ✗ {v.get('error')}")

def resumable(fn, name):
    """사용 한도로 멈춘 노트를 이어서 돌릴 때, 끝난 단계는 저장된 결과를 쓴다."""
    def run_once(f, *args, **kw):
        path = P.wd(f) / name(args)
        return P.load(path) if path.exists() else fn(f, *args, **kw)
    return run_once

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["audit", "improve", "record", "status"])
    ap.add_argument("files", nargs="*")
    ap.add_argument("--run", required=True, help="실행 이름. audit과 improve에 같은 이름을 쓴다")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--max-retry", type=int, default=1)
    a = ap.parse_args()
    if not re.fullmatch(r"[\w-]+", a.run):
        ap.error("--run은 글자·숫자·-·_만 쓴다")
    setup(a.run)
    fs = [run.note_file(x).resolve() for x in a.files]
    if a.cmd != "status":
        if not fs:
            ap.error("노트를 적는다")
        _, err = run.parallel({"audit": audit, "record": rerecord}.get(a.cmd) or (lambda f: improve(f, a.max_retry)), fs, a.jobs)
        P.stopped()
    status()
    return 1 if a.cmd != "status" and err else 0

if __name__ == "__main__":
    sys.exit(main())
