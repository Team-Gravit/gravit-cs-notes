"""문제 레포 점검 결과를 노트 쪽 온톨로지(eval/objectives/)와 맞춘다.

    python3 .claude/skills/improve-notes/scripts/ontology.py check  <점검 결과 폴더>            # 연결 무결성만 (쓰기 없음)
    python3 .claude/skills/improve-notes/scripts/ontology.py intake <점검 결과 폴더> [--write]  # 노트 쪽으로 받아들이기
    python3 .claude/skills/improve-notes/scripts/ontology.py concepts [--write]                # 개념 이름 정규화 (모델 1회)
    python3 .claude/skills/improve-notes/scripts/ontology.py review <받아들인 폴더> [--write]   # 사람 확인 대상 정하기

점검 결과 폴더: gravit-learning-contents-generator/audit/<run>/ (links.jsonl, missing-facts.json,
objective-feedback.json, uncovered-objectives.json, note-suspects.json). 문제 본문은 읽지 않는다.

층 구조: 유닛 → 학습 목표(O) → 사실(F) ← 문제.  개념은 목표에 붙은 이름이고, concepts.json이 같은 개념의
다른 이름을 한 이름으로 묶어 유닛 사이를 잇는다.

intake --write가 하는 일
- eval/objectives/*.json의 unit_id를 운영 DB 값으로 채운다 (links.jsonl의 unit → unit_id)
- eval/audit-intake/<run>/에 네 파일을 복사하고, objectives별 문제 수(problem-counts.json)와 요약(summary.md)을 쓴다
- 목표 문장·사실은 고치지 않는다. 반영은 summary.md를 보고 사람이 정한다 (여러 유닛에서 반복되는 지적만)

review (2026-12-22 사용자 결정: 판정이 가리킨 노트만 사람이 확인)
- 받아들인 폴더(eval/audit-intake/<run>/)의 note-suspects.json에 나온 노트 → "사람 확인 필요 · 문제 점검 노트 의심"
  (이미 "사람 수정 · 확인 대기"면 그대로 둔다: 고친 문장을 사람이 보면 된다)
- 나머지 "검사 통과 · 사람 확인 대기" 노트 → "검사 통과 · 문제 점검 통과" (audit_ok에 run 이름)
- 이미 통과한 노트도 뒤 점검에서 노트 의심이 나오면 다시 사람 확인 대상으로 돌린다
"""
import argparse, collections, datetime, json, shutil, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import run

OBJ = run.EVAL / "objectives"
INTAKE = run.EVAL / "audit-intake"
ONTO = run.EVAL / "ontology"
FILES = ["note-suspects.json", "missing-facts.json", "objective-feedback.json", "uncovered-objectives.json"]


def load_objectives():
    return {json.loads(p.read_text())["note"]: (p, json.loads(p.read_text())) for p in sorted(OBJ.glob("*.json"))}


def load_links(d):
    return [json.loads(l) for l in (d / "links.jsonl").read_text().splitlines() if l.strip()]


def check(d, objs):
    """links.jsonl의 유닛·목표·사실 ID가 노트 쪽 파일에 실제로 있는지 본다."""
    links = load_links(d)
    bad = collections.Counter()
    examples = []
    unit_ids = {}
    for l in links:
        u = l["unit"]
        if u not in objs:
            bad["없는 유닛"] += 1; examples.append((l["problem_id"], u, "unit")); continue
        o = objs[u][1]
        if l.get("unit_id") is not None:
            if unit_ids.setdefault(u, l["unit_id"]) != l["unit_id"]:
                bad["unit_id 불일치"] += 1
        fo = {f["id"] for f in o["facts"]}; oo = {x["id"] for x in o["objectives"]}
        gone = {r["id"] for r in o.get("retired", [])}
        gone_f = {f["id"] for f in o["facts"] if f.get("gone")}
        for f in l.get("fact_ids", []):
            if f not in fo: bad["없는 사실 ID"] += 1; examples.append((l["problem_id"], u, f))
            elif f in gone_f: bad["노트에서 사라진 사실에 연결 (다시 확인 대상)"] += 1; examples.append((l["problem_id"], u, f))
        for x in l.get("objective_ids", []):
            if x in gone: bad["폐기된 목표에 연결 (다시 확인 대상)"] += 1; examples.append((l["problem_id"], u, x))
            elif x not in oo: bad["없는 목표 ID"] += 1; examples.append((l["problem_id"], u, x))
    tag = subprocess.run(["git", "rev-parse", "--short", "notes-v1^{commit}"], cwd=run.ROOT, capture_output=True, text=True).stdout.strip()
    print(f"문제 연결 {len(links)}개 · 유닛 {len({l['unit'] for l in links})}개 · notes-v1 = {tag}")
    print("무결성: " + (", ".join(f"{k} {v}" for k, v in bad.items()) if bad else "이상 없음"))
    for e in examples[:10]:
        print("  ", e)
    return links, unit_ids, bad


def problem_counts(links, objs):
    """목표마다 연결된 문제 수 (supported·other_unit 구분 없이 objective_ids 기준)."""
    out = {}
    for u, (_, o) in objs.items():
        out[u] = {x["id"]: 0 for x in o["objectives"]}
    for l in links:
        for x in l.get("objective_ids", []):
            if l["unit"] in out and x in out[l["unit"]]:
                out[l["unit"]][x] += 1
    return {u: c for u, c in out.items() if any(l["unit"] == u for l in links)}


def summary(d, links, objs, counts):
    j = lambda f: json.loads((d / f).read_text()) if (d / f).exists() else []
    sus, mf, fb, unc = (j(f) for f in FILES)
    units = sorted({l["unit"] for l in links})
    subj = lambda u: u.split("/")[0]
    L = [f"# 점검 결과 받아들이기: {d.name}", "", f"- 대상 유닛 {len(units)}개 · 문제 {len(links)}개 · 받은 날 {datetime.date.today()}", ""]

    total = sum(len(c) for c in counts.values()); zero = sum(1 for c in counts.values() for v in c.values() if v == 0)
    unlinked = sum(1 for l in links if not l.get("objective_ids"))
    g = collections.Counter(l.get("grounding") for l in links)
    L += ["## 연결", "", f"- 목표 {total}개 중 연결된 문제가 0개인 목표 **{zero}개** ({zero / max(total, 1):.0%})",
          f"- 남는 문제가 없는 목표(uncovered): {sum(len(x['objective_ids']) for x in unc)}개",
          f"- 목표에 연결되지 않은 문제 {unlinked}개 ({unlinked / max(len(links), 1):.0%})",
          "- 근거 판정: " + ", ".join(f"{k} {v}" for k, v in g.most_common()), ""]

    L += ["## 노트 의심", ""] + ([f"- {s.get('unit')} {s.get('fact_ids', '')} 문제 {s.get('problem_ids', s.get('problem_id'))}: {s.get('evidence', s.get('note', ''))}" for s in sus] or ["- 없음"]) + [""]

    by_unit = collections.Counter(m["unit"] for m in mf)
    L += ["## 사실 목록에서 빠진 노트 문장", "", f"- {len(mf)}건, 유닛 {len(by_unit)}개"]
    L += [f"  - {u}: {n}건" for u, n in by_unit.most_common(15)] + [""]

    kinds = collections.Counter(f["kind"] for f in fb)
    ks = collections.defaultdict(collections.Counter)
    for f in fb:
        ks[f["kind"]][subj(f["unit"])] += 1
    L += ["## 목표 피드백", "", "| **종류** | **건수** | **유닛 수** | **과목별** |", "| --- | --- | --- | --- |"]
    for k, n in kinds.most_common():
        nu = len({f["unit"] for f in fb if f["kind"] == k})
        L.append(f"| {k} | {n} | {nu} | " + ", ".join(f"{s} {c}" for s, c in ks[k].most_common(6)) + " |")
    many = collections.Counter(f["unit"] for f in fb)
    L += ["", "지적이 3건 이상인 유닛 (목표 재작성 후보):", ""] + [f"- {u}: {n}건 ({', '.join(sorted({f['kind'] for f in fb if f['unit'] == u}))})" for u, n in many.most_common() if n >= 3] + [""]
    return "\n".join(L) + "\n"


def intake(d, write):
    objs = load_objectives()
    links, unit_ids, bad = check(d, objs)
    counts = problem_counts(links, objs)
    text = summary(d, links, objs, counts)
    if not write:
        print(text)
        return
    dest = INTAKE / d.name
    dest.mkdir(parents=True, exist_ok=True)
    for f in FILES:
        if (d / f).exists():
            shutil.copy(d / f, dest / f)
    run.dump(dest / "problem-counts.json", counts)
    (dest / "summary.md").write_text(text)
    filled = 0
    for u, uid in unit_ids.items():
        p, o = objs[u]
        if o.get("unit_id") != uid:
            o["unit_id"] = uid; run.dump(p, o); filled += 1
    print(f"썼음: {dest.relative_to(run.ROOT)} · unit_id 채움 {filled}개")


PENDING = "검사 통과 · 사람 확인 대기"
APPROVED = "검사 통과 · 문제 점검 통과"
SUSPECT = "사람 확인 필요 · 문제 점검 노트 의심"
FIXED = "사람 수정 · 확인 대기"


def review(d, write):
    import pipeline
    suspects = collections.defaultdict(list)
    for s in json.loads((d / "note-suspects.json").read_text()):
        suspects[s["unit"] + ".md"].append(s)
    progress = json.loads(pipeline.PROGRESS.read_text())
    moves = collections.Counter()
    for note, v in progress.items():
        st = v.get("status")
        if note in suspects and st != FIXED:
            new = {"status": SUSPECT, "audit_suspect": f"{d.name}: {len(suspects[note])}건"}
        elif note not in suspects and st == PENDING:
            new = {"status": APPROVED, "audit_ok": d.name}
        else:
            continue
        moves[f"{st} → {new['status']}"] += 1
        if write:
            pipeline.set_progress(run.note_file(note), **new)
    for m, n in moves.most_common():
        print(f"{n:4d}  {m}")
    queue = sorted(n for n, v in progress.items() if v.get("status") in (FIXED, SUSPECT) or n in suspects)
    print(f"\n사람 확인 대상 {len(queue)}개" + ("" if write else " (미리보기, --write로 반영)"))
    for n in queue:
        tag = f" · 노트 의심 {len(suspects[n])}건" if n in suspects else ""
        print(f"  {n}  [{progress[n].get('status')}]{tag}")


CONCEPT_SCHEMA = {"type": "object", "required": ["groups"], "properties": {"groups": {"type": "array", "items": {
    "type": "object", "required": ["canonical", "aliases"], "properties": {
        "canonical": {"type": "string"}, "aliases": {"type": "array", "minItems": 1, "items": {"type": "string"}}}}}}}
CONCEPT_PROMPT = """너는 CS 용어 사전 편집자다. 학습 목표에 붙은 개념 이름 목록이 주어진다 (이름 [사용 횟수]).
**같은 개념을 가리키는 다른 이름**만 묶는다: 한글/영문 표기 (데드락 = 교착 상태 = Deadlock), 띄어쓰기·괄호 차이, 약어 (SOP = 동일 출처 정책).
- 상위·하위 개념이나 관련 개념은 묶지 않는다 (해시 충돌 ≠ 해시 테이블, 낙관적 락 ≠ 락).
- canonical은 묶음에서 한국 CS 교재에 가장 흔한 이름으로, 목록에 있는 이름 중 하나를 고른다.
- 묶을 것이 없는 이름은 출력하지 않는다. aliases에는 canonical을 뺀 나머지 이름을 목록에 적힌 그대로 쓴다."""


def concepts(write):
    objs = load_objectives()
    use = collections.defaultdict(list)
    for u, (_, o) in objs.items():
        for x in o["objectives"]:
            for c in x["concepts"]:
                use[c].append(f"{u}#{x['id']}")
    names = sorted(use, key=lambda c: (-len(use[c]), c))
    user = "\n".join(f"{c} [{len(use[c])}]" for c in names)
    run.CTX.note, run.CTX.stage = "-", "concepts"
    out, cost = run.claude(CONCEPT_PROMPT, user, CONCEPT_SCHEMA, "sonnet")
    alias_of, groups = {}, []
    for g in out["groups"]:
        members = [m for m in dict.fromkeys([g["canonical"], *g["aliases"]]) if m in use and m not in alias_of]
        if len(members) < 2 or g["canonical"] not in members:
            continue
        for m in members:
            alias_of[m] = g["canonical"]
        groups.append(members)
    table = {}
    for c in names:
        k = alias_of.get(c, c)
        e = table.setdefault(k, {"aliases": [], "objectives": []})
        if c != k:
            e["aliases"].append(c)
        e["objectives"] += use[c]
    for e in table.values():
        e["units"] = sorted({r.split("#")[0] for r in e["objectives"]})
    cross = {k: v for k, v in table.items() if len(v["units"]) > 1}
    print(f"이름 {len(names)}개 → 개념 {len(table)}개 (묶음 {len(groups)}개, ${cost:.2f}) · 여러 유닛에 걸친 개념 {len(cross)}개")
    for m in groups[:15]:
        print("  ", " = ".join(m))
    if write:
        run.dump(ONTO / "concepts.json", {"created": datetime.date.today().isoformat(), "model": "sonnet",
                                           "source": "eval/objectives/*.json concepts", "concepts": table})
        print(f"썼음: {(ONTO / 'concepts.json').relative_to(run.ROOT)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["check", "intake", "concepts", "review"])
    ap.add_argument("dir", nargs="?")
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    if a.cmd == "concepts":
        return concepts(a.write)
    if not a.dir:
        ap.error("점검 결과 폴더")
    d = Path(a.dir).resolve()
    if a.cmd == "check":
        check(d, load_objectives())
    elif a.cmd == "review":
        review(d, a.write)
    else:
        intake(d, a.write)


if __name__ == "__main__":
    main()
