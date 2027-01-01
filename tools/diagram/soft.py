"""부드러운 그림 틀 (STYLE.md v1). 그림마다 짧은 JSON만 쓰면 render.py가 PNG로 만든다.

색·글꼴·간격은 이 파일에만 있다. 여기를 고치고 JSON을 다시 렌더하면 모든 그림에 반영된다.

{"type": "rows",   "rows": [{"code": "let a =", "label": "설명", "value": "1", "tone": "old"}], "caption": "..."}
          "down": "전달"을 넣으면 줄 사이에 그 글자를 붙인 아래 화살표를 그리고, 값으로 가는 화살표는 뺀다.
          화살표마다 글자가 다르면 ["거부", "이행"]처럼 위에서부터 적는다.
{"type": "groups", "groups": [{"title": "제목", "sub": "설명", "tone": "new", "chips": [["a", "b"], ["c"]]}], "caption": "..."}
{"type": "links",  "groups": [{"title": "제목", "sub": "설명", "left": ["a", "b"], "right": ["x"], "links": [[0, 0], [1, 0]]}], "caption": "..."}
{"type": "nest",   "label": "있는 변수", "start": "x 찾기 시작", "levels": [{"title": "가장 바깥", "text": "x", "step": "x 있음", "tone": "ok!"}, {"title": "안쪽", "text": "y", "step": "x 없음"}], "caption": "..."}
{"type": "time",   "ticks": ["10ms", "20ms"], "groups": [{"title": "요청", "sub": "설명", "tracks": [{"name": "1번", "at": 0, "text": "실패", "tone": "warn"}]}], "caption": "..."}
          시간은 왼쪽에서 오른쪽으로 간다. at은 결과가 나온 시점의 번호(ticks의 순서)이고, 시점은 세 개까지다.
          앞 작업이 끝난 뒤 시작하면 "from"에 시작한 시점의 번호를 적는다. 없으면 처음부터 시작한다.

tone에는 색이 아니라 역할(ROLES의 이름)을 적는다. "ok!"처럼 !를 붙이면 그림의 핵심이라는 뜻으로 진해진다.
chips의 한 칸만 역할이 다르면 {"text": "0", "tone": "ok"}처럼 적는다.
caption 안에서 {old|글자}처럼 쓰면 그 색으로 칠한다.
역할을 고르는 순서와 개수 제한은 STYLE.md에 있고, 개수는 check()가 막는다.
"""
import re
from xml.sax.saxutils import escape

W = 720
PANEL, INK, SUB, LINE = "#F7F6F9", "#3A3F41", "#666B70", "#B4B4B4"
ROLES = {  # 역할: (연한 바탕, 테두리, 진한 바탕, 색 글자). 글자와 바탕의 명암비는 5:1 이상
    "warn": ("#FFF4F2", "#F4D8D5", "#FEE0DD", "#A1252A"),  # 빨강: 문제가 되는 결과
    "ok": ("#F1F9F2", "#D1E6D5", "#D8EFDD", "#2A6A3F"),    # 초록: 좋은 결과와 그 근거
    "new": ("#F9F4FC", "#E7DAEF", "#F0E2F9", "#78389A"),   # 보라: 새로 생기거나 바뀐 것
    "old": ("#FEF8EE", "#F4E4C7", "#FFF0D1", "#8F5200"),   # 노랑: 바뀌기 전의 원래 값
    "kind": ("#F1F7FE", "#D0E2F5", "#D8EBFF", "#065DA0"),  # 하늘: 우열 없는 분류의 한쪽
}
NEUTRAL = {  # 뜻이 없어 개수에 세지 않는 역할: (바탕, 테두리, 글자)
    "wait": ("#ECEEF1", "#ECEEF1", "#5C6268"),   # 회색: 기다리거나 멈춘 것
    "plain": ("#FFFFFF", "#E4E6E9", INK),        # 흰색: 보통
}
MAX_ROLES, MAX_KEY = 3, 2  # 한 그림에 쓸 수 있는 역할 색과 핵심(!)의 수
CSS = """svg{display:block}text{font-family:Pretendard,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;white-space:pre}
.code{font-family:"JetBrains Mono",Menlo,Consolas,Pretendard,monospace;font-variant-ligatures:none}"""
FONTS = "".join(f'<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fontsource/jetbrains-mono@5/{w}.css">' for w in (500, 600))
CODE_W = 0.6  # JetBrains Mono 글자 폭 / 글자 크기


def text(x, y, s, size=28, weight=500, color=INK, anchor="start", code=False):
    cls = ' class="code"' if code else ""
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" dominant-baseline="central"{cls} '
            f'style="font-size:{size}px;font-weight:{weight};fill:{color}">{escape(s)}</text>')


def rect(x, y, w, h, r, fill):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"/>'


def chip(x, y, w, h, s, tone="plain", code=True):
    if tone in NEUTRAL:
        bg, line, fg = NEUTRAL[tone]
    else:
        soft_bg, soft_line, key_bg, key_fg = ROLES[tone.rstrip("!")]
        bg, line, fg = (key_bg, key_bg, key_fg) if tone.endswith("!") else (soft_bg, soft_line, INK)
    box = f'<rect x="{x + 1.5}" y="{y + 1.5}" width="{w - 3}" height="{h - 3}" rx="19" fill="{bg}" stroke="{line}" stroke-width="3"/>'
    return box + text(x + w / 2, y + h / 2 + (0 if code else -1), s, 28, 600, fg, "middle", code)


def cell(c, tone):
    """chips의 한 칸을 (글자, 역할)로 바꾼다."""
    return (c["text"], c.get("tone", tone)) if isinstance(c, dict) else (c, tone)


def check(d):
    """역할 이름과 개수가 STYLE.md 규칙에 맞는지 확인한다. 뜻에 맞게 골랐는지는 사람이 본다."""
    boxes = [r.get("tone", "plain") for r in d.get("rows", [])]
    boxes += [cell(c, g.get("tone", "plain"))[1] for g in d.get("groups", []) for line in [*g.get("chips", []), g.get("left", []), g.get("right", [])] for c in line]
    boxes += [v.get("tone", "plain") for v in d.get("levels", [])]
    boxes += [t.get("tone", "plain") for g in d.get("groups", []) for t in g.get("tracks", [])]
    words = re.findall(r"\{(\w+)\|", d.get("caption", ""))
    for t in boxes + words:
        if t not in NEUTRAL and re.sub("!$", "", t) not in ROLES:
            raise SystemExit(f"없는 역할: {t} (쓸 수 있는 것: {', '.join([*ROLES, *NEUTRAL])}. 핵심은 ok!처럼 !를 붙인다)")
    if bad := [t for t in words if t in NEUTRAL]:
        raise SystemExit(f"요약 글자에는 뜻이 있는 역할만 쓴다: {bad[0]}")
    used = {t.rstrip("!") for t in boxes + words} - set(NEUTRAL)
    if len(used) > MAX_ROLES:
        raise SystemExit(f"뜻이 있는 색이 {len(used)}가지다 (최대 {MAX_ROLES}): {', '.join(sorted(used))}. 빼도 뜻이 통하는 색은 plain으로 둔다")
    if (n := sum(t.endswith("!") for t in boxes)) > MAX_KEY:
        raise SystemExit(f"핵심(!)이 {n}곳이다 (최대 {MAX_KEY})")


def link(x1, y1, x2, y2):
    m, st = (x1 + x2) / 2, f'fill="none" stroke="{LINE}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"'
    return f'<path d="M{x1},{y1} C{m},{y1} {m},{y2} {x2},{y2}" {st}/><path d="M{x2 - 11},{y2 - 10} L{x2},{y2} L{x2 - 11},{y2 + 10}" {st}/>'


def caption(y, s):
    parts = re.split(r"\{(\w+)\|([^}]*)\}", s)
    spans = "".join(escape(p) if i % 3 == 0 else f'<tspan fill="{ROLES[parts[i - 1]][3]}">{escape(p)}</tspan>' if i % 3 == 2 else ""
                    for i, p in enumerate(parts))
    return f'<text x="{W / 2}" y="{y}" text-anchor="middle" dominant-baseline="central" style="font-size:30px;font-weight:600;fill:{INK}">{spans}</text>'


def rows(d):
    """코드 한 줄마다 오른쪽에 값을 붙인다."""
    b, y = "", 28
    cw = max(120, max(len(r["value"]) for r in d["rows"]) * 28 * CODE_W + 52)
    down = d.get("down")
    downs = [down] * (len(d["rows"]) - 1) if isinstance(down, str) else down
    if down and len(downs) != len(d["rows"]) - 1:
        raise SystemExit(f"화살표는 {len(d['rows']) - 1}개인데 글자는 {len(downs)}개다")
    st = f'fill="none" stroke="{LINE}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"'
    for i, r in enumerate(d["rows"]):
        if down and i:
            b += f'<path d="M84,{y - 8} V{y + 44} M74,{y + 33} L84,{y + 44} L94,{y + 33}" {st}/>' + text(112, y + 18, downs[i - 1], color=SUB)
            y += 52
        x = W - 54 - cw
        end = 56 + len(r["code"]) * 28 * CODE_W + 16
        if end > x - 40:
            raise SystemExit(f"코드가 길어 값과 겹친다: {r['code']}")
        b += rect(28, y, W - 56, 126, 22, "#fff") + text(56, y + 42, r["code"], code=True) + text(56, y + 88, r["label"], color=SUB)
        b += "" if down else link(end, y + 42, x - 12, y + 63)
        b += chip(x, y + 31, cw, 64, r["value"], r.get("tone", "plain"))
        y += 142
    return b, y


def groups(d):
    """제목이 있는 묶음 안에 상자를 늘어놓는다."""
    b, y = "", 28
    for g in d["groups"]:
        h = 90 + len(g["chips"]) * 78 + 8
        b += rect(28, y, W - 56, h, 22, "#fff") + text(56, y + 46, g["title"], 32, 700)
        b += text(W - 56, y + 47, g["sub"], color=SUB, anchor="end")
        for i, line in enumerate(g["chips"]):
            w = (W - 112 - 14 * (len(line) - 1)) / len(line)
            b += "".join(chip(56 + j * (w + 14), y + 86 + i * 78, w, 64, *cell(c, g.get("tone", "plain")), g.get("code", True)) for j, c in enumerate(line))
        y += h + 16
    return b, y


def links(d):
    """왼쪽 상자가 오른쪽의 무엇과 이어지는지 보여 준다. links는 [왼쪽 번호, 오른쪽 번호]."""
    b, y = "", 28
    for g in d["groups"]:
        n = max(len(g["left"]), len(g["right"]))
        h, tone, code = 90 + n * 78 + 8, g.get("tone", "plain"), g.get("code", True)
        b += rect(28, y, W - 56, h, 22, "#fff") + text(56, y + 46, g["title"], 32, 700)
        b += text(W - 56, y + 47, g["sub"], color=SUB, anchor="end")
        at = lambda side, i: y + 86 + (n - len(g[side])) * 39 + i * 78
        for side, x in (("left", 56), ("right", 406)):
            b += "".join(chip(x, at(side, i), 258, 64, *cell(c, tone), code) for i, c in enumerate(g[side]))
        b += "".join(link(326, at("left", i) + 32, 394, at("right", j) + 32) for i, j in g["links"])
        y += h + 16
    return b, y


def nest(d):
    """상자 안의 상자. levels는 바깥부터 적는다. 왼쪽은 상자에 든 것, 오른쪽은 start에서 시작해 밖으로 나가는 순서다."""
    b, n, row, mid = "", len(d["levels"]), 140, 506
    st = f'fill="none" stroke="{LINE}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"'
    if n > 3:
        raise SystemExit("nest는 세 겹까지 그린다. 더 깊으면 글자가 들어가지 않는다")
    bottom = 28 + n * row + 140  # 가장 안쪽 상자의 아래쪽. 시작 칸이 들어갈 만큼 한 줄 더 길다
    for i, v in enumerate(d["levels"]):
        x, y = 28 + i * 28, 28 + i * row
        b += f'<rect x="{x}" y="{y}" width="{W - 2 * x}" height="{bottom + (n - 1 - i) * 20 - y}" rx="22" fill="{PANEL if i % 2 else "#fff"}" stroke="#E4E6E9" stroke-width="3"/>'
    for i, v in enumerate(d["levels"]):
        x, y = 56 + i * 28, 28 + i * row
        b += text(x, y + 47, v["title"], 30, 700) + text(x, y + 93, d["label"], color=SUB)
        b += text(x + len(d["label"]) * 22 + 6, y + 93, v["text"], weight=600, code=True)
        b += chip(mid - 100, y + 38, 200, 64, v["step"], v.get("tone", "plain"), code=False)
        b += f'<path d="M{mid},{y + row + 26} V{y + 114} M{mid - 10},{y + 125} L{mid},{y + 114} L{mid + 10},{y + 125}" {st}/>'
    b += chip(mid - 100, 28 + n * row + 38, 200, 64, d["start"], code=False)
    return b, bottom + (n - 1) * 20 + 16


def time(d):
    """시간 축. 줄마다 시작부터 결과가 나온 시점까지 선을 긋고 그 끝에 결과를 놓는다."""
    n, x0, cw = len(d["ticks"]), 236, 124
    if n > 3:
        raise SystemExit("time의 시점은 세 개까지다. 더 많으면 글자가 들어가지 않는다")
    mid = [x0 + (W - 56 - cw / 2 - x0) * (i + 1) / n for i in range(n)]  # 시작점부터 같은 간격이라야 선 길이로 걸린 시간을 견줄 수 있다
    b, y = text(56, 50, "시간", color=SUB) + "".join(text(m, 50, t, color=SUB, anchor="middle") for m, t in zip(mid, d["ticks"])), 84
    st = f'fill="none" stroke="{LINE}" stroke-width="4" stroke-linecap="round"'
    for g in d["groups"]:
        h = 90 + len(g["tracks"]) * 78 + 8
        b += rect(28, y, W - 56, h, 22, "#fff") + text(56, y + 46, g["title"], 32, 700)
        b += text(W - 56, y + 47, g["sub"], color=SUB, anchor="end")
        b += "".join(f'<path d="M{m},{y + 78} V{y + h - 14}" stroke="#E4E6E9" stroke-width="3" stroke-dasharray="6 8"/>' for m in mid)
        for i, t in enumerate(g["tracks"]):
            cy, x = y + 118 + i * 78, mid[t["at"]] - cw / 2
            b += text(56, cy, t["name"], weight=600, code=True)
            start = mid[t["from"]] if "from" in t else x0
            b += f'<path d="M{start},{cy} H{x - 6}" {st}/>' + chip(x, cy - 32, cw, 64, t["text"], t.get("tone", "plain"), code=False)
        y += h + 16
    return b, y


def build(d):
    check(d)
    b, y = {"rows": rows, "groups": groups, "links": links, "nest": nest, "time": time}[d["type"]](d)
    if d.get("caption"):
        b += caption(y + 30, d["caption"])
        y += 60
    h = int(y + 14)
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}">{rect(0, 0, W, h, 28, PANEL)}{b}</svg>'
