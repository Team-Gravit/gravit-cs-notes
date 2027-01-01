#!/usr/bin/env python3
"""SVG 또는 JSON 다이어그램을 그래빗 규격 PNG(2배 해상도)로 변환한다.

사용: python3 tools/diagram/render.py <a.svg|a.json> [...]
- JSON은 soft.py의 틀로 그린다 (STYLE.md v1). 바깥 배경은 투명하다
- SVG 안에 <!--DEFS--> 를 넣으면 defs.svg(화살표 마커)가 그 자리에 들어간다
- SVG의 width/height 속성이 그림 크기다. 폭은 720 고정 (STYLE.md)
- tools/diagram/src/<과목>/unitNN/<이름>.svg 는 images/<과목>/unitNN/<이름>.png 로 저장된다 (그 밖의 SVG는 같은 위치)
"""
import json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

import soft

HERE = Path(__file__).resolve().parent
CHROME = next((c for c in (
    os.environ.get("CHROME"), "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe", shutil.which("google-chrome"), shutil.which("chromium"),
) if c and Path(c).exists()), None)

def png_path(svg_path):
    p = Path(svg_path).resolve().with_suffix(".png")
    src = HERE / "src"
    return HERE.parents[1] / "images" / p.relative_to(src) if p.is_relative_to(src) else p

def render(svg_path):
    if not CHROME:
        sys.exit("Chrome을 찾지 못했다. CHROME 환경 변수에 실행 파일 경로를 넣는다")
    src, is_soft = Path(svg_path).read_text(encoding="utf-8"), Path(svg_path).suffix == ".json"
    svg = soft.build(json.loads(src)) if is_soft else src.replace("<!--DEFS-->", (HERE / "defs.svg").read_text(encoding="utf-8"))
    css = "body{margin:0}" + soft.CSS if is_soft else (HERE / "base.css").read_text(encoding="utf-8")
    w = int(re.search(r'<svg[^>]*\swidth="(\d+)"', svg).group(1))
    h = int(re.search(r'<svg[^>]*\sheight="(\d+)"', svg).group(1))
    if w != 720:
        print(f"⚠️ {svg_path}: 폭 {w} (규격은 720)")
    html = f'<!DOCTYPE html><html><head><meta charset="utf-8">{soft.FONTS if is_soft else ""}<style>{css}</style></head><body>{svg}</body></html>'
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
        f.write(html)
    out = png_path(svg_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                    f"--window-size={w},{h}", f"--screenshot={out}", *(["--default-background-color=00000000", "--virtual-time-budget=5000"] if is_soft else []),
                    Path(f.name).as_uri()], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    os.unlink(f.name)
    print(f"✓ {out} ({w * 2}×{h * 2})")

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for p in sys.argv[1:]:
        render(p)
