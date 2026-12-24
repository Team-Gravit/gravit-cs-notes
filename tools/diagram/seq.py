#!/usr/bin/env python3
"""타임라인 틀: 두 주체가 시간 순서대로 주고받는 그림을 SVG로 만든다. 시간은 위 → 아래.

seq(actors=("트랜잭션 A", "트랜잭션 B"),
    steps=[(열 0|1, ["① 첫 줄", "둘째 줄(선택)"], "box"|"bad"|"ok"|"res"), ...],
    arrows=[(from_step, to_step, "라벨", "flow"|"flowr"|"solid")],
    caption="한 줄 요약")
"""
from xml.sax.saxutils import escape

W, COLX, BW, BH, TOP, ROW = 720, (190, 530), 310, 96, 30, 122

def seq(actors, steps, arrows=(), caption=""):
    h = TOP + 70 + len(steps) * ROW + (70 if caption else 10)
    o = [f'<svg width="{W}" height="{h}" viewBox="0 0 {W} {h}" xmlns="http://www.w3.org/2000/svg"><!--DEFS-->']
    for x, name in zip(COLX, actors):
        o.append(f'<rect class="res" x="{x - BW / 2}" y="{TOP}" width="{BW}" height="64" rx="32"/>'
                 f'<text class="t" x="{x}" y="{TOP + 32}">{escape(name)}</text>'
                 f'<line class="tick" x1="{x}" y1="{TOP + 64}" x2="{x}" y2="{TOP + 70 + len(steps) * ROW - 10}"/>')
    ys = []
    for i, (col, lines, cls) in enumerate(steps):
        x, y = COLX[col], TOP + 70 + i * ROW + (ROW - BH) / 2
        ys.append((x, y))
        o.append(f'<rect class="{cls}" x="{x - BW / 2}" y="{y}" width="{BW}" height="{BH}" rx="14"/>')
        n = len(lines)
        for j, t in enumerate(lines):
            ty = y + BH / 2 + (j - (n - 1) / 2) * 36
            o.append(f'<text class="{"t" if j == 0 else "ts"}" x="{x}" y="{ty}"{" style=\"font-weight:500;fill:#555\"" if j else ""}>{escape(t)}</text>')
    for a, b, label, cls in arrows:
        (x1, y1), (x2, y2) = ys[a], ys[b]
        mk = {"flow": "p", "flowr": "rd", "solid": "k"}[cls]
        sx = x1 - BW / 2 - 4 if x2 < x1 else x1 + BW / 2 + 4
        ex = x2 + BW / 2 + 6 if x2 < x1 else x2 - BW / 2 - 6
        o.append(f'<path class="{cls}" d="M{sx},{y1 + BH / 2} C{(sx + ex) / 2},{y1 + BH / 2} {(sx + ex) / 2},{y2 + BH / 2} {ex},{y2 + BH / 2}" marker-end="url(#{mk})"/>')
        if label:
            o.append(f'<text class="{"w" if cls == "flow" else "r" if cls == "flowr" else "l"}" x="{W / 2}" y="{(y1 + y2) / 2 + BH / 2 + 10}" text-anchor="middle" style="paint-order:stroke;stroke:#fff;stroke-width:8px">{escape(label)}</text>')
    if caption:
        o.append(f'<text class="cap" x="{W / 2}" y="{h - 28}">{escape(caption)}</text>')
    o.append("</svg>")
    return "\n".join(o)
