"""유닛별 학습 목표·사실 파일을 만든다. 문제 레포(gravit-learning-contents-generator)의 기존 문제 점검이 이 파일을 읽는다.

    python3 .claude/skills/improve-notes/scripts/objectives.py [--base 00d91dc] <과목>/unitNN.md ...
    python3 .claude/skills/improve-notes/scripts/objectives.py --all
    python3 .claude/skills/improve-notes/scripts/objectives.py --relink --all   # 목표·사실은 두고 연결만 다시
    python3 .claude/skills/improve-notes/scripts/objectives.py --revise eval/audit-intake/full-v1 [노트 ...]  # 판정 지적 반영
    python3 .claude/skills/improve-notes/scripts/objectives.py --sync [노트 ...]  # 노트가 바뀐 유닛만 목표·사실을 노트에 맞춤

- 2026-12-22: --sync. 반영 뒤 노트를 고치면(마무리 정리, 사람 수정) 목표·사실이 노트와 어긋난다. 파일마다 마지막으로 맞춘
  노트의 해시(note_sha)를 두고, 다르면 지적 없이 다시 맞춘다. 노트에서 사라진 사실은 번호를 지우지 않고 gone 표시만 한다
  (문제 쪽이 ID를 인용한다). 근거가 사라진 목표는 retired로 보낸다.

- 2026-12-21: 처음 263개는 사실을 번호 없는 목록으로 받아 모델이 순서를 세어 번호를 적었고, 연결이 한두 칸씩 밀렸다
  (operating-system unit09 O7·O8). 이제 사실마다 모델이 번호를 직접 적고, 기존 파일은 --relink로 연결만 다시 만들었다.

- 노트는 작업 트리가 아니라 기준 커밋(--base)에서 읽는다. 문제 쪽도 태그 notes-v1 시점으로 읽으므로 둘이 같은 본문을 본다.
- 결과: eval/objectives/<과목>-unitNN.json
    note, unit_id(운영 DB unit.id, 처음엔 null), base_commit, model, created,
    objectives[{id: "O1", text, concepts[], facts: ["F3", ...]}], facts[{id: "F1", text}]
- ID는 유닛 안에서 고정이다. 이미 파일이 있으면 건너뛴다. 노트를 다시 고쳐 사실이 바뀌면 바뀐 사실에만 새 번호를 붙이고
  옛 번호는 재사용하지 않는다 (문제 쪽 판정 결과가 사실 ID를 인용한다).
"""
import argparse, datetime, hashlib, json, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import run

MODEL = "sonnet"
OUT = run.EVAL / "objectives"
SCHEMA = {"type": "object", "required": ["facts", "objectives"], "properties": {
    "facts": {"type": "array", "minItems": 5, "items": {
        "type": "object", "required": ["id", "text"], "properties": {
            "id": {"type": "string", "pattern": "^F[0-9]+$"}, "text": {"type": "string"}}}},
    "objectives": {"type": "array", "minItems": 3, "maxItems": 8, "items": {
        "type": "object", "required": ["text", "concepts", "facts"], "properties": {
            "text": {"type": "string"},
            "concepts": {"type": "array", "minItems": 1, "maxItems": 2, "items": {"type": "string"}},
            "facts": {"type": "array", "minItems": 1, "items": {"type": "string", "pattern": "^F[0-9]+$"}}}}}}}
LINK_SCHEMA = {"type": "object", "required": ["links"], "properties": {"links": {"type": "array", "items": {
    "type": "object", "required": ["objective", "facts"], "properties": {
        "objective": {"type": "string", "pattern": "^O[0-9]+$"},
        "facts": {"type": "array", "minItems": 1, "items": {"type": "string", "pattern": "^F[0-9]+$"}}}}}}}


def clean(ids, valid):
    """모델이 적은 사실 번호 중 실제로 있는 것만, 중복 없이. 버린 번호도 돌려준다."""
    keep = [i for i in dict.fromkeys(ids) if i in valid]
    return keep, sorted(set(ids) - valid)


def build(rel_path, base):
    nid = rel_path.removesuffix(".md").replace("/", "-")
    dest = OUT / f"{nid}.json"
    if dest.exists():
        return dest, 0.0, "있음"
    text = run.git_show(base, rel_path)
    subject = rel_path.split("/")[0]
    user = (f"과목(챕터): {run.CHAPTERS.get(subject, subject)}\n유닛: {rel_path.removesuffix('.md')}{run.scope_hint(run.note_file(rel_path))}"
            f"\n\n<note>\n{text}\n</note>")
    run.CTX.note, run.CTX.stage = rel_path, "objectives"
    out, cost = run.claude((run.PROMPTS / "objectives.md").read_text(), user, SCHEMA, MODEL)
    ids = [f["id"] for f in out["facts"]]
    if ids != [f"F{i}" for i in range(1, len(ids) + 1)]:
        raise RuntimeError(f"사실 번호가 F1부터 차례가 아님: {ids[:5]}...")
    facts = out["facts"]
    valid, bad, objs = set(ids), [], []
    for i, o in enumerate(out["objectives"], 1):
        keep, b = clean(o["facts"], valid)
        bad += b
        objs.append({"id": f"O{i}", "text": o["text"], "concepts": o["concepts"], "facts": keep})
    full = subprocess.run(["git", "rev-parse", base], cwd=run.ROOT, capture_output=True, text=True).stdout.strip()
    run.dump(dest, {"note": rel_path.removesuffix(".md"), "unit_id": None, "base_commit": full, "model": MODEL,
                    "created": datetime.date.today().isoformat(), "objectives": objs, "facts": facts,
                    "note_sha": note_sha(text)})
    return dest, cost, f"사실 {len(facts)} · 목표 {len(objs)}" + (f" · 범위 밖 번호 버림 {bad}" if bad else "")


def relink(rel_path):
    """목표·사실 문장은 두고 목표→사실 연결만 다시 만든다. 사실은 번호를 붙여 보여 준다."""
    nid = rel_path.removesuffix(".md").replace("/", "-")
    dest = OUT / f"{nid}.json"
    d = json.loads(dest.read_text())
    user = ("<objectives>\n" + "\n".join(f"{o['id']}. {o['text']}" for o in d["objectives"]) + "\n</objectives>\n\n<facts>\n"
            + "\n".join(f"{f['id']}. {f['text']}" for f in d["facts"] if not f.get("gone")) + "\n</facts>")
    run.CTX.note, run.CTX.stage = rel_path, "objectives-link"
    out, cost = run.claude((run.PROMPTS / "objectives-link.md").read_text(), user, LINK_SCHEMA, MODEL)
    got = {l["objective"]: l["facts"] for l in out["links"]}
    if set(got) != {o["id"] for o in d["objectives"]}:
        raise RuntimeError(f"목표 번호 불일치: {sorted(got)}")
    valid, bad, changed = {f["id"] for f in d["facts"]}, [], 0
    for o in d["objectives"]:
        keep, b = clean(got[o["id"]], valid)
        if not keep:
            raise RuntimeError(f"{o['id']} 연결 없음")
        bad += b
        changed += set(keep) != set(o["facts"])
        o["facts"] = keep
    d["linked"] = datetime.date.today().isoformat()
    run.dump(dest, d)
    return dest, cost, f"연결 바뀐 목표 {changed}/{len(d['objectives'])}" + (f" · 없는 번호 버림 {bad}" if bad else "")


def note_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()[:16]


REVISE_SCHEMA = {"type": "object", "required": ["decisions", "fact_updates", "new_facts", "objectives", "retired", "gone_facts"], "properties": {
    "gone_facts": {"type": "array", "items": {"type": "string", "pattern": "^F[0-9]+$"}},
    "decisions": {"type": "array", "items": {"type": "object", "required": ["feedback", "accept", "reason"], "properties": {
        "feedback": {"type": "integer"}, "accept": {"type": "boolean"}, "reason": {"type": "string"}}}},
    "fact_updates": {"type": "array", "items": {"type": "object", "required": ["id", "text"], "properties": {
        "id": {"type": "string", "pattern": "^F[0-9]+$"}, "text": {"type": "string"}}}},
    "new_facts": {"type": "array", "items": {"type": "object", "required": ["id", "text"], "properties": {
        "id": {"type": "string", "pattern": "^N[0-9]+$"}, "text": {"type": "string"}}}},
    "objectives": {"type": "array", "minItems": 3, "maxItems": 10, "items": {
        "type": "object", "required": ["id", "text", "concepts", "facts"], "properties": {
            "id": {"type": "string", "pattern": "^(O[0-9]+|new)$"}, "text": {"type": "string"},
            "concepts": {"type": "array", "minItems": 1, "maxItems": 2, "items": {"type": "string"}},
            "facts": {"type": "array", "minItems": 1, "items": {"type": "string", "pattern": "^[FN][0-9]+$"}}}}},
    "retired": {"type": "array", "items": {"type": "object", "required": ["id", "reason"], "properties": {
        "id": {"type": "string", "pattern": "^O[0-9]+$"}, "reason": {"type": "string"}}}}}}


def revise(rel_path, intake, dry=False):
    """문제 점검 지적(objective-feedback)·빠진 사실(missing-facts)을 받아 목표·사실을 고친다. ID는 유지·추가만 한다.
    intake가 None이면 동기화(--sync): 지적 없이, 마지막으로 맞춘 뒤 바뀐 노트에 목표·사실을 맞춘다."""
    note = rel_path.removesuffix(".md")
    dest = OUT / f"{note.replace('/', '-')}.json"
    d = json.loads(dest.read_text())
    text = run.note_file(rel_path).read_text()
    if intake is None:
        if d.get("note_sha") == note_sha(text):
            return dest, 0.0, "노트 변화 없음"
        fb, mf = [], []
    else:
        if d.get("revised", {}).get("from") == intake.name:
            return dest, 0.0, "이미 반영"
        fb = [f for f in json.loads((intake / "objective-feedback.json").read_text()) if f["unit"] == note]
        mf = [m for m in json.loads((intake / "missing-facts.json").read_text()) if m["unit"] == note]
    user = (f"과목(챕터): {run.CHAPTERS.get(note.split('/')[0], note.split('/')[0])}\n유닛: {note}{run.scope_hint(run.note_file(rel_path))}"
            f"\n\n<note>\n{text}\n</note>\n\n<objectives>\n"
            + "\n".join(f"{o['id']}. {o['text']} [개념: {', '.join(o['concepts'])}] [사실: {', '.join(o['facts'])}]" for o in d["objectives"])
            + "\n</objectives>\n\n<facts>\n" + "\n".join(f"{f['id']}. {f['text']}" for f in d["facts"] if not f.get("gone")) + "\n</facts>\n\n<feedback>\n"
            + ("\n".join(f"{i}. [{f['kind']}] {f.get('objective_id') or '-'}: {f['note']} (관련 문제 {len(f.get('problem_ids', []))}개)" for i, f in enumerate(fb)) or "없음")
            + "\n</feedback>\n\n<missing>\n" + ("\n".join(f"- {m['note_quote']}" for m in mf) or "없음") + "\n</missing>")
    system = (run.PROMPTS / "objectives.md").read_text() + (run.PROMPTS / "objectives-revise.md").read_text()
    if intake is None:
        system += (run.PROMPTS / "objectives-sync.md").read_text()
    run.CTX.note, run.CTX.stage = rel_path, "objectives-revise"
    out, cost = run.claude(system, user, REVISE_SCHEMA, MODEL)

    facts = {f["id"]: f for f in d["facts"]}
    nf = max(int(i[1:]) for i in facts)
    for u in out["fact_updates"]:
        if u["id"] in facts and u["text"] != facts[u["id"]]["text"]:
            facts[u["id"]]["text"] = u["text"]
    tmp = {}
    for n in out["new_facts"]:
        nf += 1
        tmp[n["id"]] = f"F{nf}"
        d["facts"].append({"id": f"F{nf}", "text": n["text"]})
    old = {o["id"]: o for o in d["objectives"]}
    retired = {r["id"]: r["reason"] for r in out["retired"] if r["id"] in old}
    used = set(old) | {r["id"] for r in d.get("retired", [])}
    no = max(int(i[1:]) for i in used)
    today = datetime.date.today().isoformat()
    gone = [g for g in out["gone_facts"] if g in facts and not facts[g].get("gone")]
    for g in gone:
        facts[g]["gone"] = today
    valid = {f["id"] for f in d["facts"] if not f.get("gone")}
    objs, seen, changed, added = [], set(), [], []
    for o in out["objectives"]:
        oid = o["id"]
        if oid == "new" or oid not in old or oid in seen or oid in retired:
            no += 1; oid = f"O{no}"; added.append(oid)
        seen.add(oid)
        fl = [tmp.get(x, x) for x in o["facts"]]
        keep, _ = clean(fl, valid)
        if not keep:
            if oid in old and intake is None:  # 동기화에서 연결 사실이 모두 사라진 기존 목표는 폐기
                retired[oid] = "노트에서 근거 문장이 모두 사라짐"; seen.discard(oid); continue
            raise RuntimeError(f"{oid} 연결 없음")
        new = {"id": oid, "text": o["text"], "concepts": o["concepts"], "facts": keep}
        if oid in old and (new["text"] != old[oid]["text"] or set(keep) != set(old[oid]["facts"])):
            changed.append(oid)
        objs.append(new)
    dropped = [i for i in old if i not in seen and i not in retired]
    for i in dropped:  # 모델이 말없이 뺀 목표는 되살린다 (사라진 사실 연결은 뺀다)
        o = {**old[i], "facts": [x for x in old[i]["facts"] if x in valid]}
        if o["facts"]:
            objs.append(o)
        else:
            retired[i] = "노트에서 근거 문장이 모두 사라짐"
    dropped = [i for i in dropped if i not in retired]
    objs.sort(key=lambda o: int(o["id"][1:]))
    d["objectives"] = objs
    d.setdefault("retired", []).extend({"id": i, "reason": r, "date": datetime.date.today().isoformat()} for i, r in retired.items())
    if "revised" in d:
        d.setdefault("history", []).append(d["revised"])
    d["note_sha"] = note_sha(text)
    d["revised"] = {"date": today, "from": intake.name if intake else "sync", "changed": changed, "added": added,
                    "retired": list(retired), "fact_updates": [u["id"] for u in out["fact_updates"]], "new_facts": list(tmp.values()),
                    "gone_facts": gone,
                    "decisions": [{"kind": fb[x["feedback"]]["kind"], "objective": fb[x["feedback"]].get("objective_id"),
                                   "accept": x["accept"], "reason": x["reason"]} for x in out["decisions"] if 0 <= x["feedback"] < len(fb)]}
    if not dry:
        run.dump(dest, d)
    acc = sum(x["accept"] for x in out["decisions"])
    return dest, cost, (f"지적 {len(fb)}건 중 수용 {acc} · 고침 {changed} · 추가 {added} · 폐기 {list(retired)} · 사실 수정 {len(out['fact_updates'])} 추가 {len(tmp)} · 사라짐 {gone}"
                        + (f" · 되살림 {dropped}" if dropped else ""))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--base", default="00d91dc")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--relink", action="store_true", help="이미 있는 파일의 목표→사실 연결만 다시 만든다")
    ap.add_argument("--revise", metavar="INTAKE", help="eval/audit-intake/<run> 의 지적을 반영 (노트를 안 주면 지적·빠진 사실·노트 수정이 있는 유닛 전부)")
    ap.add_argument("--sync", action="store_true", help="노트가 마지막으로 맞춘 뒤 바뀐 유닛만 목표·사실을 노트에 맞춘다 (노트를 안 주면 바뀐 것 전부)")
    ap.add_argument("--also", nargs="*", default=[], help="--revise에 함께 넣을 노트 (지적이 없어도, 예: 노트를 고친 유닛)")
    a = ap.parse_args()
    files = a.files or (sorted(run.note_rel(p) for p in run.NOTES.glob("*/unit[0-9][0-9].md")) if a.all else [])
    if a.revise and not files:
        it = Path(a.revise)
        units = {f["unit"] for f in json.loads((it / "objective-feedback.json").read_text())}
        units |= {m["unit"] for m in json.loads((it / "missing-facts.json").read_text())}
        files = sorted({u + ".md" for u in units} | set(a.also))
    if a.sync and not files:
        for j in sorted(OUT.glob("*.json")):
            o = json.loads(j.read_text())
            if o.get("note_sha") != note_sha(run.note_file(o["note"]).read_text()):
                files.append(o["note"] + ".md")
    if not files:
        ap.error("노트 경로나 --all" + (" (--sync: 바뀐 노트 없음)" if a.sync else ""))
    files = [run.note_rel(run.note_file(f)) for f in files]  # notes/ 붙인 경로도 노트 ID로
    OUT.mkdir(parents=True, exist_ok=True)
    fn = (lambda f: revise(f, None)) if a.sync else (lambda f: revise(f, Path(a.revise).resolve())) if a.revise else (lambda f: relink(f)) if a.relink else (lambda f: build(f, a.base))
    res, err = run.parallel(fn, files, a.jobs)
    total = 0.0
    for f in files:
        if f in res and res[f]:
            dest, cost, info = res[f]
            total += cost
            print(f"  ✓ {f}: {info} (${cost:.3f})")
    for f, e in (err or {}).items():
        print(f"  ✗ {f}: {e}")
    print(f"합계 ${total:.2f}")


if __name__ == "__main__":
    main()
