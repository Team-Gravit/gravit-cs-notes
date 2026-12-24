#!/usr/bin/env python3
"""블라인드 비교 페이지 생성기: 같은 노트의 원본(git 기준 버전)과 현재본을 A/B로 섞어 보여 준다.

예시
  python3 .claude/skills/improve-notes/compare/build.py --out /tmp/compare-6 web-security/unit01 common-server/unit04
  python3 .claude/skills/improve-notes/compare/build.py --out /tmp/compare-6 --base HEAD common-web/unit07

- 원본은 노트 레포의 --base 커밋(기본: 개선 직전 태그 before-improve), 개선본은 작업 트리의 파일이다.
- 그림은 원본이면 gravit-images, 개선본이면 이 레포의 images/에서 찾아 out/img로 복사한다.
- A/B 위치는 --seed로 섞되, 한쪽에 몰리지 않게 원본이 A인 쌍과 B인 쌍의 수를 맞춘다.
- 사람이 고른 결과(요약 표)는 페이지에서 복사해 eval/golden/에 라벨로 저장한다.
"""
import argparse, json, random, re, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts")); sys.path.insert(0, str(HERE))
from run import ROOT, CHAPTERS, git_show, note_file  # noqa: E402
from md2html import md2html  # noqa: E402

IMGREPO = ROOT.parent / "gravit-images"
NAMES = {"orig": "원본", "new": "개선본"}

def source(note, ver, base):
    if ver == "orig":
        return git_show(base, f"{note}.md")
    return note_file(note).read_text()

def render(note, ver, base, out):
    s, u = note.split("/")
    md, missing = source(note, ver, base), []
    def img(m):
        name = m.group(1).rsplit("/", 1)[-1]
        cands = [IMGREPO / s / u / name] if ver == "orig" else [ROOT / "images" / s / u / name]
        src = next((c for c in cands if c.exists()), None)
        if not src:
            missing.append(name); return f'<p style="color:#c00">[그림 없음: {name}]</p>'
        dst = out / "img" / ver / s / u / name; dst.parent.mkdir(parents=True, exist_ok=True); shutil.copy(src, dst)
        return f"@@IMG img/{ver}/{s}/{u}/{name}@@"
    h = md2html(re.sub(r'<img src="(https://raw.githubusercontent.com/Team-Gravit/(?:gravit-images|gravit-cs-notes)/[^"]+)"[^>]*>', img, md))
    h = re.sub(r"<p>@@IMG (\S+)@@</p>|@@IMG (\S+)@@",
               lambda m: f'<img src="{m.group(1) or m.group(2)}" alt="" style="width:100%;display:block;margin:10px 0">', h)
    title = (re.search(r"^##\s+(.+)$", md, re.M) or [None, ""])[1]
    return h, len(md.splitlines()), missing, title

def main():
    ap = argparse.ArgumentParser(description="원본 vs 개선본 블라인드 비교 페이지")
    ap.add_argument("notes", nargs="+", help="과목/unitNN (예: common-web/unit07)")
    ap.add_argument("--out", required=True); ap.add_argument("--base", default="before-improve")
    ap.add_argument("--seed", type=int, default=20261213); ap.add_argument("--name", default="블라인드 비교")
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    rnd = random.Random(a.seed)
    flips = [i % 2 == 0 for i in range(len(a.notes))]; rnd.shuffle(flips)
    P = []
    for note, orig_first in zip(a.notes, flips):
        sides = ["orig", "new"] if orig_first else ["new", "orig"]
        d = {"st": note.replace("/unit", " "), "src": f"{note}.md", "dim": "어느 쪽이 더 잘 이해되는가", "n": {}, "lines": {}}
        for lab, ver in zip("AB", sides):
            h, n, miss, title = render(note, ver, a.base, out)
            if miss: print("그림 없음:", note, ver, miss)
            d[lab] = h; d["n"][lab] = NAMES[ver]; d["lines"][lab] = n
            d["title"] = f"{note} {title}"
        P.append(d)
    t = (HERE / "template.html").read_text()
    t = t.replace("const P=[];", "const P=" + json.dumps(P, ensure_ascii=False) + ";", 1)
    t = t.replace('const KEY="note-compare-5-v1";', f'const KEY="note-compare-{a.seed}";')
    t = re.sub(r"<title>.*?</title>", f"<title>{a.name}</title>", t)
    (out / "index.html").write_text(t)
    for p in P: print(p["st"], p["n"], p["lines"])
    print(f"→ {out / 'index.html'}")

if __name__ == "__main__":
    main()
