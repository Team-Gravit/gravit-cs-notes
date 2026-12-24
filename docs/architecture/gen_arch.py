"""그래빗 개념노트 하네스 아키텍처 (draw.io) 생성기. 출력: docs/architecture/harness.drawio"""
import sys
from xml.sax.saxutils import escape

OUT = sys.argv[1]
FONT = "fontFamily=Pretendard;"
BLUE, ORANGE, DARK, TEAL, GRAY = "#3B5BDB", "#E8590C", "#212529", "#0C8599", "#868E96"
cells = []
n = [0]


def nid():
    n[0] += 1
    return f"c{n[0]}"


def v(x, y, w, h, label, style, id_=None):
    i = id_ or nid()
    cells.append(f'<mxCell id="{i}" value="{escape(label, {chr(34): "&quot;"})}" style="{FONT}{style}" vertex="1" parent="1">'
                 f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
    return i


def e(src, tgt, style, pts=(), label="", exit_=None, entry=None):
    i = nid()
    s = f"{FONT}{style}"
    if exit_:
        s += f"exitX={exit_[0]};exitY={exit_[1]};exitDx=0;exitDy=0;"
    if entry:
        s += f"entryX={entry[0]};entryY={entry[1]};entryDx=0;entryDy=0;"
    p = "".join(f'<mxPoint x="{x}" y="{y}"/>' for x, y in pts)
    cells.append(f'<mxCell id="{i}" value="{escape(label)}" style="{s}" edge="1" parent="1" source="{src}" target="{tgt}">'
                 f'<mxGeometry relative="1" as="geometry">{"<Array as=" + chr(34) + "points" + chr(34) + ">" + p + "</Array>" if p else ""}</mxGeometry></mxCell>')
    return i


def text(x, y, w, h, label, size=13, color=DARK, bold=False, align="left"):
    return v(x, y, w, h, label, f"text;html=1;whiteSpace=wrap;align={align};verticalAlign=middle;fontSize={size};"
             f"fontColor={color};{'fontStyle=1;' if bold else ''}strokeColor=none;fillColor=none;")


def pill(x, y, w, label, color, size=12):
    return v(x, y, w, 24, label, f"rounded=1;arcSize=50;html=1;fillColor={color};strokeColor=none;fontColor=#FFFFFF;"
             f"fontStyle=1;fontSize={size};")


def num(x, y, label, color, w=26):
    return v(x, y, w, 26, label, f"ellipse;html=1;fillColor={color};strokeColor=#FFFFFF;strokeWidth=2;fontColor=#FFFFFF;"
             f"fontStyle=1;fontSize=12;" if w == 26 else
             f"rounded=1;arcSize=50;html=1;fillColor={color};strokeColor=#FFFFFF;strokeWidth=2;fontColor=#FFFFFF;fontStyle=1;fontSize=12;")


def box(x, y, w, h, title, sub="", sub2="", color=DARK, dashed=False, fill="#FFFFFF", shadow=False, width=2):
    lab = f'<b style="font-size:16px">{title}</b>'
    if sub:
        lab += f'<br><span style="font-size:12px;color:{GRAY}">{sub}</span>'
    if sub2:
        lab += f'<br><span style="font-size:12px;color:#495057">{sub2}</span>'
    return v(x, y, w, h, lab, f"rounded=1;arcSize=6;html=1;whiteSpace=wrap;fillColor={fill};strokeColor={color};strokeWidth={width};"
             f"{'dashed=1;dashPattern=6 4;' if dashed else ''}{'shadow=1;' if shadow else ''}fontColor={DARK};")


def panel(x, y, w, h, fill, stroke):
    return v(x, y, w, h, "", f"rounded=1;arcSize=2;html=1;fillColor={fill};strokeColor={stroke};strokeWidth=1.5;")


ARROW = "edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;endArrow=block;endFill=1;endSize=7;fontSize=12;"


def flow(c, w=2.5):
    return f"{ARROW}strokeColor={c};strokeWidth={w};"


def dash(c, w=1.8):
    return f"{ARROW}strokeColor={c};strokeWidth={w};dashed=1;dashPattern=5 4;"


# ---------------------------------------------------------------- 제목
text(40, 24, 1200, 44, "그래빗 개념노트 하네스 — 로봇 분업 개선과 문제 점검 연동", 28, DARK, True)
text(40, 66, 1300, 26, "개념노트 263개(23과목)를 로봇 4명이 나눠 고치고 검사한다. 단계 순서와 통과 조건은 코드(pipeline.py)가 강제한다", 15, GRAY)
pill(1330, 34, 64, "범위 밖", GRAY)
text(1402, 30, 380, 32, "<b>서버 배포</b>는 사람이 정한 뒤 별도로 진행", 13, "#495057")

# ---------------------------------------------------------------- 왼쪽: 사람·입력
actor_style = "shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;outlineConnect=0;strokeColor=#495057;strokeWidth=2;fillColor=#FFFFFF;"
v(86, 118, 26, 46, "", actor_style)
v(126, 112, 30, 52, "", actor_style)
v(170, 118, 26, 46, "", actor_style)
text(40, 186, 206, 22, "<b>운영자</b> <span style='color:#868E96;font-size:12px'>Claude Code 세션</span>", 14, DARK, align="center")
op = box(40, 214, 206, 74, "실행 명령", "pipeline.py batch · status", "objectives.py · ontology.py", color="#495057")

notes = v(40, 330, 206, 96, '<b style="font-size:16px">개념노트</b><br><span style="font-size:12px;color:#868E96">notes/&lt;과목&gt;/unitNN.md</span>'
          '<br><span style="font-size:12px;color:#495057">263개 · 그 자리에서 고친다</span><br><span style="font-size:11px;color:#868E96">원본: 태그 before-improve</span>',
          f"shape=document;boundedLbl=1;size=0.12;html=1;whiteSpace=wrap;fillColor=#FFFFFF;strokeColor={DARK};strokeWidth=2;")
rules = v(40, 452, 206, 80, '<b style="font-size:16px">작성 규칙</b><br><span style="font-size:12px;color:#868E96">CLAUDE.md · tools/diagram/STYLE.md</span>'
          '<br><span style="font-size:12px;color:#495057">구조·콜아웃·그림·분량</span>',
          f"shape=document;boundedLbl=1;size=0.14;html=1;whiteSpace=wrap;fillColor=#FFFFFF;strokeColor={DARK};strokeWidth=2;")

# 외부 (사람이 반영)
v(40, 862, 206, 100, "", "rounded=1;arcSize=4;html=1;fillColor=none;strokeColor=#ADB5BD;dashed=1;dashPattern=6 4;strokeWidth=1.5;")
text(52, 870, 190, 22, "다른 레포 · 사람이 반영", 12, GRAY, True)
box(54, 898, 178, 54, "Gravit-Server", "서브모듈로 노트 제공", color="#868E96", dashed=True)

# ---------------------------------------------------------------- 코드 게이트 (세로 점선)
v(279, 110, 1, 850, "", "html=1;shape=line;direction=south;strokeColor=#495057;dashed=1;dashPattern=6 4;strokeWidth=1.5;")
v(268, 112, 18, 1, "", "strokeColor=none;fillColor=none;")
text(257, 112, 46, 40, "<b>코드<br>게이트</b>", 12, DARK, align="center")
for i, (yy, lab) in enumerate([(560, "순서<br>강제"), (612, "통과<br>조건"), (664, "한도<br>감지"), (716, "비용<br>기록")]):
    v(259, yy, 42, 44, f"<b>{lab}</b>", "rounded=1;arcSize=10;html=1;whiteSpace=wrap;fillColor=#FFFFFF;strokeColor=#495057;strokeWidth=1.5;fontSize=11;")

# ---------------------------------------------------------------- 1단계 패널
panel(310, 110, 1470, 316, "#F8F9FB", "#E9ECEF")
pill(330, 126, 56, "1단계", BLUE)
text(394, 122, 300, 30, "노트 개선 파이프라인", 18, DARK, True)
text(330, 152, 620, 22, "노트 한 장마다 진단 → 개선 → 검사 → 출처 확인 → 마무리. 고친 쪽과 채점하는 쪽을 나눈다", 13, GRAY)

# 로봇 4명 (단계별로 나눠 맡는다)
text(1000, 124, 80, 24, "<b>로봇 4명</b>", 13, DARK, align="right")
robots = [("reviewer", "①③ · Sonnet", BLUE), ("note-editor", "② · Sonnet", BLUE), ("source-verifier", "④ · Opus", "#5F3DC4"), ("finisher", "⑤·3-a · Sonnet", BLUE)]
rx = 1090
for nm, role, c in robots:
    v(rx, 120, 166, 34, f'<b style="font-size:12px">{nm}</b> <span style="font-size:11px;color:#868E96">{role}</span>',
      f"rounded=1;arcSize=30;html=1;whiteSpace=wrap;fillColor=#FFFFFF;strokeColor={c};strokeWidth=1.5;shadow=1;")
    rx += 172
X = [340, 628, 916, 1204, 1492]
Y, W, H = 214, 248, 112
specs = [("진단", "reviewer 채점 + 측정 질문 + 코드 지표", "→ 코드가 처방전을 쓴다"),
         ("개선", "note-editor · Sonnet", "노트 수정 + 그림 SVG→PNG"),
         ("자동 검사", "코드 + reviewer + 숨긴 질문", "사실 보존 · 범위 · 그림 · 커버리지"),
         ("출처 확인", "source-verifier · Opus", "문장마다 맞음 / 과장 / 반대"),
         ("마무리", "finisher · Sonnet", "중복·범위 밖 정리, 출처로 좁히기")]
st = []
for i, (x, (t, s1, s2)) in enumerate(zip(X, specs)):
    st.append(box(x, Y, W, H, t, s1, s2, color=BLUE if i != 3 else "#5F3DC4", shadow=True, width=2.5))
    num(x - 12, Y - 12, str(i + 1), BLUE)
for a, b in zip(st, st[1:]):
    e(a, b, flow(BLUE))
# 3-a 재시도 루프
e(st[2], st[1], dash(BLUE), pts=[(990, 362), (727, 362)], exit_=(0.3, 1), entry=(0.4, 1))
num(744, 349, "3-a", BLUE, w=40)
text(340, 340, 330, 40, "<b>3-a</b> 실패 사유를 들고 ②로 (재시도 1회)<br>사실 누락만이면 finisher가 그 사실만 복원", 12, "#495057", align="right")
# 입력
e(notes, st[0], flow(BLUE), pts=[(300, 378), (300, 270)], exit_=(1, 0.5), entry=(0, 0.5))
e(rules, st[1], dash(GRAY), pts=[(318, 492), (318, 400), (665, 400)], exit_=(1, 0.5), entry=(0.15, 1))
text(326, 380, 120, 20, "규칙 읽기", 11, GRAY)

# ---------------------------------------------------------------- eval/ 데이터 띠
panel(310, 446, 1470, 196, "#F1FAF9", TEAL)
pill(1470, 458, 64, "eval/", TEAL)
text(1542, 454, 230, 30, "<b>데이터만</b> · 코드는 .claude/ 에", 13, "#495057")
text(330, 456, 700, 26, "<b>저장소</b> <span style='color:#868E96'>모든 단계의 입력·결과를 파일로 남긴다 (다음 실행·사람 확인이 이 파일을 본다)</span>", 14)
BX = [340, 628, 916, 1204, 1492]
BY, BW, BH = 498, 248, 118
stores = [("objectives/", "학습 목표·사실 263개", "목표 O · 사실 F 번호 고정"),
          ("pipeline/", "작업 기록 · progress.json", "노트별 단계 결과 · 비용"),
          ("audit-intake/", "문제 점검 결과 사본", "links · note_suspect · 피드백"),
          ("questions/", "숨긴 질문", "편집자에게 보이지 않는 측정용"),
          ("golden/", "사람 판단", "블라인드 비교 · 사람 라벨")]
sb = []
for x, (t, s1, s2) in zip(BX, stores):
    sb.append(box(x, BY, BW, BH, t, s1, s2, color=DARK, width=2.5))
e(st[1], sb[1], dash(BLUE), exit_=(0.9, 1), entry=(0.9, 0))
text(856, 410, 100, 20, "단계마다 기록", 11, BLUE)
e(st[2], sb[3], dash(BLUE), pts=[(1090, 436), (1328, 436)], exit_=(0.7, 1), entry=(0.5, 0))
text(1336, 414, 120, 20, "커버리지 측정", 11, BLUE)

# ---------------------------------------------------------------- 3단계 패널 (왼쪽 아래)
panel(310, 662, 880, 300, "#FAFAFA", "#DEE2E6")
pill(400, 678, 56, "3단계", DARK)
text(464, 674, 420, 30, "학습 목표·사실과 문제 점검 연동", 18, DARK, True)
text(400, 704, 700, 22, "노트에서 뽑은 목표·사실을 기준으로 기존 문제 6,646개가 노트와 맞는지 다른 세션이 점검한다", 13, GRAY)
A = box(340, 752, 248, 104, "목표·사실 만들기", "objectives.py · Sonnet", "유닛당 목표 7~10 · --sync", color=DARK, width=2.5)
B = box(662, 752, 200, 104, "문제 판정기", "audit-problems (문제 레포)", "근거 · 정답 · 문항 모양 · 연결", color="#495057", dashed=True)
C = box(916, 752, 248, 104, "점검 결과 받아들이기", "ontology.py intake · check", "review: 사람 확인 대상 정하기", color=DARK, width=2.5)
e(A, B, flow(DARK))
num(612, 772, "6", DARK)
text(590, 810, 70, 34, "notes-vN<br>태그", 11, "#495057", align="center")
e(B, C, flow(DARK))
num(876, 772, "7", DARK)
text(860, 810, 60, 34, "결과<br>파일", 11, "#495057", align="center")
e(A, sb[0], flow(DARK, 2), exit_=(0.12, 0), entry=(0.12, 1))
e(C, sb[2], flow(DARK, 2), exit_=(0.88, 0), entry=(0.88, 1))
e(C, A, dash(DARK), pts=[(1040, 900), (464, 900)], exit_=(0.5, 1), entry=(0.5, 1))
text(560, 904, 420, 22, "노트를 고치면 --sync로 목표·사실을 다시 맞춘다 (ID는 고정, 사라진 사실은 gone 표시)", 11, "#495057")

# ---------------------------------------------------------------- 2단계 패널 (오른쪽 아래)
panel(1210, 662, 570, 300, "#FFF8F3", "#FFD8BF")
pill(1230, 678, 56, "2단계", ORANGE)
text(1294, 674, 300, 30, "사람 확인", 18, DARK, True)
text(1230, 702, 470, 44, "노트 263개를 전부 읽지 않는다.<br>판정이 가리킨 곳과 비교 표본만 본다", 13, GRAY)
D = box(1230, 752, 252, 104, "노트 의심 확인", "문제 판정이 노트를 가리킨 곳만", "지금까지 13건 · 모두 실제 오류", color=ORANGE, width=2.5)
E_ = box(1508, 752, 252, 104, "블라인드 비교", "원본 vs 개선본 (어느 쪽인지 숨김)", "30쌍 · 피드백은 규칙으로", color=ORANGE, width=2.5)
e(C, D, flow(ORANGE))
num(1174, 776, "8", ORANGE)
e(st[4], E_, flow(ORANGE), pts=[(1772, 270), (1772, 804)], exit_=(1, 0.5), entry=(1, 0.5))
text(1698, 432, 70, 20, "개선본", 11, ORANGE, align="right")
e(E_, sb[4], flow(ORANGE, 2), exit_=(0.85, 0), entry=(0.85, 1))
F = v(1230, 880, 530, 62, '<b style="font-size:14px">규칙으로 되돌리기</b><br><span style="font-size:12px;color:#495057">사람 판단 → 로봇 지시문(.claude/agents) · CLAUDE.md 규칙 · 틀린 문장 직접 수정</span>',
      f"rounded=1;arcSize=8;html=1;whiteSpace=wrap;fillColor=#FFFFFF;strokeColor={ORANGE};strokeWidth=1.5;dashed=1;dashPattern=6 4;")
e(D, F, dash(ORANGE), exit_=(0.5, 1), entry=(0.25, 0))
e(E_, F, dash(ORANGE), exit_=(0.5, 1), entry=(0.75, 0))

# ---------------------------------------------------------------- 범례
LY = 982
items = [(BLUE, False, "1단계"), (ORANGE, False, "2단계"), (DARK, False, "3단계"), ("#495057", False, "흐름·쓰기"), ("#495057", True, "읽기·기록")]
x = 340
for c, d_, lab in items:
    a = v(x, LY + 11, 1, 1, "", "strokeColor=none;fillColor=none;")
    b = v(x + 40, LY + 11, 1, 1, "", "strokeColor=none;fillColor=none;")
    e(a, b, (dash(c) if d_ else flow(c, 3 if lab.endswith("단계") else 2)).replace("endArrow=block", "endArrow=none" if lab.endswith("단계") else "endArrow=block"))
    text(x + 48, LY, 90, 22, lab, 12, "#495057")
    x += 140
v(x, LY + 2, 34, 18, "", "rounded=1;html=1;fillColor=none;strokeColor=#868E96;dashed=1;dashPattern=4 3;")
text(x + 42, LY, 120, 22, "다른 레포", 12, "#495057")
x += 150
v(x, LY + 2, 34, 18, "", "rounded=1;html=1;fillColor=#FFFFFF;strokeColor=#3B5BDB;strokeWidth=2;shadow=1;")
text(x + 42, LY, 150, 22, "로봇 (Claude 호출)", 12, "#495057")

# ---------------------------------------------------------------- 하단 설명
notes_ = [("3", BLUE, "자동 검사", "편집자가 \"다 지켰다\"고 보고해도 코드와 reviewer가 다시 잰다. 사실 누락만이면 다시 쓰지 않고 그 사실만 복원한다 (재작성의 약 1/4 비용)."),
          ("4", BLUE, "출처 확인", "편집자가 \"출처로 확인했다\"는 문장을 Opus가 문서를 직접 열어 대조한다. 자기 보고에서 출처에 없는 주장 25개를 잡았다."),
          ("6", DARK, "목표·사실 ID", "목표(O)·사실(F) 번호는 유닛 안에서 고정한다. 문제 쪽 판정이 번호를 인용하므로 고쳐도 번호는 유지하고 덧붙이기만 한다."),
          ("8", ORANGE, "사람 확인 범위", "문제 점검이 노트 문장을 가리킨 곳만 사람이 본다. 나머지는 점검 통과로 승인한다 (사용자 결정, 2026-12-22).")]
x = 40
for k, c, t, body in notes_:
    num(x, 1030, k, c)
    text(x + 34, 1024, 380, 64, f"<b>{t}</b> — {body}", 12, "#343A40")
    x += 440

xml = ('<mxfile host="Electron" agent="gen_arch.py"><diagram id="harness" name="하네스 아키텍처">'
       '<mxGraphModel dx="1800" dy="1120" grid="0" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" '
       'pageScale="1" pageWidth="1820" pageHeight="1110" background="#FFFFFF" math="0" shadow="0"><root>'
       '<mxCell id="0"/><mxCell id="1" parent="0"/>' + "".join(cells) + "</root></mxGraphModel></diagram></mxfile>")
open(OUT, "w").write(xml)
print("cells", len(cells))
