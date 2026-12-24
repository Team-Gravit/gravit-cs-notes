"""2쪽: 노트–문제 공유 온톨로지. harness.drawio에 두 번째 <diagram>으로 붙인다.
사용: python3 gen_onto.py docs/architecture/harness.drawio"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
src = (HERE / "gen_arch.py").read_text()
helpers = src.split("# ---------------------------------------------------------------- 제목")[0]
OUTFILE = sys.argv[1]
sys.argv = ["x", "/dev/null"]
exec(helpers)  # v, e, text, pill, num, box, panel, flow, dash, 색 상수, cells

GREEN = "#2B8A3E"

# ---------------------------------------------------------------- 제목
text(40, 24, 1300, 44, "노트–문제 공유 온톨로지 — 번호로 잇는 두 레포", 28, DARK, True)
text(40, 66, 1500, 26, "노트 레포는 유닛·학습 목표·사실과 그 번호를 정한다. 문제 레포는 문제마다 어느 번호에 걸리는지만 정한다. 두 레포는 번호로만 이어진다", 15, GRAY)

# ---------------------------------------------------------------- 왼쪽: 노트 레포
panel(40, 112, 1016, 700, "#F8F9FB", "#D0D7F5")
pill(60, 128, 96, "노트 레포", BLUE)
text(164, 124, 500, 30, "gravit-cs-notes · 번호를 정하는 쪽", 17, DARK, True)
text(60, 154, 960, 22, "eval/objectives/&lt;과목&gt;-unitNN.json 263개 · objectives.py가 노트에서 뽑고, 노트가 바뀌면 --sync로 다시 맞춘다", 13, GRAY)

# 층 이름 (왼쪽 띠)
for y, h, lab, sub in [(196, 96, "유닛", "unit"), (310, 170, "학습 목표", "O1, O2 …"), (498, 150, "사실", "F1, F2 …")]:
    v(60, y, 96, h, f'<b style="font-size:15px">{lab}</b><br><span style="font-size:11px;color:#868E96">{sub}</span>',
      "rounded=1;arcSize=8;html=1;whiteSpace=wrap;fillColor=#EDF2FF;strokeColor=none;fontColor=#212529;")

U = box(176, 206, 420, 76, "예: operating-system/unit09 · 데드락", "unit_id = 운영 DB 유닛 번호 (점검 결과로 채움)", "노트 notes/operating-system/unit09.md", color=DARK, width=2.5)
text(616, 200, 430, 90, "유닛 하나에 목표 7~10개. 목표는 <b>한 행동</b>만 담고, 동사가 요구 수준이다 (구분한다 · 고른다 · 설명한다).<br>문장을 다듬어도 <b>같은 능력이면 같은 번호</b>, 새 목표는 끝 번호 다음을 받는다", 12, "#495057")

O1 = v(176, 330, 300, 96, '<b>O1</b> 스레드가 락을 잡는 상황에서 네 조건이 각각 어디에 해당하는지 <b>구분할 수 있다</b><br><span style="font-size:11px;color:#868E96">개념: 데드락 발생 조건 · 사실 F3~F8, F20</span>',
       f"rounded=1;arcSize=8;html=1;whiteSpace=wrap;align=left;spacingLeft=10;fillColor=#FFFFFF;strokeColor={BLUE};strokeWidth=2;fontSize=13;")
O7 = v(490, 330, 300, 96, '<b>O7</b> 탐지 실행 시점별 장단점을 비교해 <b>고를 수 있다</b><br><span style="font-size:11px;color:#868E96">개념: 데드락 탐지 · 사실 F44~F46</span>',
       f"rounded=1;arcSize=8;html=1;whiteSpace=wrap;align=left;spacingLeft=10;fillColor=#FFFFFF;strokeColor={BLUE};strokeWidth=2;fontSize=13;")
RET = v(804, 330, 236, 96, '<b>retired</b> 폐기한 목표는 지우지 않고 이유와 함께 남긴다<br><span style="font-size:11px;color:#868E96">번호는 다시 쓰지 않는다 (예: mobile-ios/unit09 O4)</span>',
        "rounded=1;arcSize=8;html=1;whiteSpace=wrap;align=left;spacingLeft=10;fillColor=#F1F3F5;strokeColor=#ADB5BD;strokeWidth=1.5;dashed=1;dashPattern=5 4;fontSize=12;fontColor=#495057;")

chip = "rounded=1;arcSize=30;html=1;whiteSpace=wrap;fontSize=12;fontStyle=1;"
fx = 176
F = {}
for fid, kind in [("F3", "core"), ("F4", "core"), ("F5", "core"), ("F20", "core"), ("F44", "core"), ("F45", "core"), ("F12", "gone"), ("F33", "depth")]:
    if kind == "core":
        st_ = f"{chip}fillColor=#FFFFFF;strokeColor={BLUE};strokeWidth=2;fontColor={DARK};"
    elif kind == "depth":
        st_ = f"{chip}fillColor=#FFFFFF;strokeColor=#ADB5BD;strokeWidth=1.5;fontColor=#868E96;"
    else:
        st_ = f"{chip}fillColor=#F1F3F5;strokeColor=#ADB5BD;strokeWidth=1.5;dashed=1;dashPattern=4 3;fontColor=#ADB5BD;fontStyle=1;"
    F[fid] = v(fx, 512, 92, 34, fid, st_)
    fx += 104
e(O1, F["F4"], flow(BLUE, 1.5), exit_=(0.5, 1), entry=(0.4, 0))
e(O1, F["F3"], flow(BLUE, 1.5), exit_=(0.15, 1), entry=(0.5, 0))
e(O7, F["F44"], flow(BLUE, 1.5), exit_=(0.2, 1), entry=(0.5, 0))
e(O7, F["F45"], flow(BLUE, 1.5), exit_=(0.55, 1), entry=(0.5, 0))
legend_y = 560
for x, st_, lab in [(176, f"{chip}fillColor=#FFFFFF;strokeColor={BLUE};strokeWidth=2;", "<b>핵심</b> 목표에 걸린 사실"),
                    (430, f"{chip}fillColor=#FFFFFF;strokeColor=#ADB5BD;strokeWidth=1.5;", "<b>심화</b> 목표에 안 걸린 사실"),
                    (690, f"{chip}fillColor=#F1F3F5;strokeColor=#ADB5BD;strokeWidth=1.5;dashed=1;dashPattern=4 3;", "<b>gone</b> 노트에서 사라짐 (번호 유지)")]:
    v(x, legend_y + 4, 30, 16, "", st_)
    text(x + 38, legend_y, 230, 24, lab, 12, "#495057")
text(176, 590, 820, 50, "사실 = 노트 문장 하나에 담긴 원자적 사실. 노트를 고쳐 문장이 바뀌면 같은 번호로 갱신하고, 빠진 문장은 끝 번호 다음으로 덧붙인다", 12, "#495057")

# 원본 노트 → 사실 뽑기
NOTE = v(60, 660, 300, 76, '<b style="font-size:14px">노트 본문</b><br><span style="font-size:11px;color:#868E96">notes/&lt;과목&gt;/unitNN.md</span><br><span style="font-size:11px">objectives.py가 목표·사실을 뽑는다</span>',
         f"shape=document;boundedLbl=1;size=0.16;html=1;whiteSpace=wrap;fillColor=#FFFFFF;strokeColor={DARK};strokeWidth=2;")
CON = box(400, 668, 300, 64, "개념 정규화", "concepts.json · 2,621 이름 → 2,553 개념", "데드락 = 교착 상태 = Deadlock", color="#495057")
text(720, 668, 320, 64, "목표에 붙은 개념 이름을 한 이름으로 묶어,<br><b>다른 유닛·과목의 같은 개념</b>을 잇는다 (유닛 사이 338개)", 12, "#495057")
text(60, 744, 980, 50, "<b>노트 레포는 문제 본문을 읽지 않는다.</b> 받은 결과는 번호와 개수만 집계한다 (eval/audit-intake/&lt;run&gt;/)", 12, "#495057")

# ---------------------------------------------------------------- 경계
v(1078, 112, 1, 700, "", "html=1;shape=line;direction=south;strokeColor=#495057;dashed=1;dashPattern=8 5;strokeWidth=2;")

# ---------------------------------------------------------------- 오른쪽: 문제 레포
panel(1100, 112, 680, 700, "#FAFAFA", "#CED4DA")
pill(1120, 128, 96, "문제 레포", DARK)
text(1224, 124, 540, 30, "gravit-learning-contents-generator", 17, DARK, True)
text(1120, 154, 650, 22, "문제마다 어느 목표·사실에 걸리는지 판정기(audit-problems)가 정한다", 13, GRAY)

P1 = box(1404, 330, 340, 74, "문제 A (예시)", "목표 O1 · 사실 F4 에 걸림", "→ 핵심을 묻는 문제", color=DARK, width=2.5)
P2 = box(1404, 492, 340, 74, "문제 B (예시)", "사실 F33 에만 걸림 · 목표 없음", "→ 심화 문제 (전체의 51%)", color="#868E96", width=2)
# 문제 → 번호 (경계를 넘어 노트 쪽 번호를 가리킨다)
e(P1, O1, dash(DARK, 2) + "jumpStyle=arc;jumpSize=10;", pts=[(1300, 345), (1300, 312), (326, 312)], exit_=(0, 0.2), entry=(0.5, 0))
e(P1, F["F4"], dash(DARK, 2) + "jumpStyle=arc;jumpSize=10;", pts=[(1250, 380), (1250, 470), (350, 470)], exit_=(0, 0.8), entry=(0.75, 0))
e(P2, F["F33"], dash("#868E96", 2) + "jumpStyle=arc;jumpSize=10;", pts=[(1300, 529)], exit_=(0, 0.5), entry=(1, 0.5))
text(1120, 280, 270, 24, "문제가 노트 쪽 번호를 가리킨다", 12, DARK, True)

LINKS = v(1120, 640, 640, 120,
          '<b style="font-size:14px">links.jsonl</b> <span style="font-size:11px;color:#868E96">문제 한 줄 = 연결 하나 · 6,646줄</span><br>'
          '<span style="font-family:monospace;font-size:12px">{ problem_id, unit, unit_id, notes_ref,<br>&nbsp;&nbsp;objective_ids, fact_ids, grounding, source_unit }</span><br>'
          '<span style="font-size:12px;color:#495057">grounding: supported · off_note · contradicts · other_unit · note_suspect</span>',
          "rounded=1;arcSize=5;html=1;whiteSpace=wrap;align=left;spacingLeft=14;fillColor=#FFFFFF;strokeColor=#212529;strokeWidth=2;")

# ---------------------------------------------------------------- 아래: 폴더 단위로 주고받기
panel(40, 832, 1740, 420, "#F1FAF9", TEAL)
pill(60, 846, 150, "폴더 단위 주고받기", TEAL)
text(220, 842, 1100, 30, "두 레포는 서로의 파일을 고치지 않는다. 노트 레포는 태그로 읽히고, 문제 레포의 결과 폴더는 노트 레포가 읽어 사본을 남긴다", 13, GRAY)
text(60, 878, 640, 24, "<b>gravit-cs-notes</b> (노트 레포)", 14, BLUE)
text(1120, 878, 640, 24, "<b>gravit-learning-contents-generator</b> (문제 레포)", 14, DARK)

row = "rounded=1;arcSize=10;html=1;whiteSpace=wrap;align=left;spacingLeft=12;fontSize=12;fillColor=#FFFFFF;"
mono = '<span style="font-family:monospace;font-size:12px"><b>{}</b></span>'
def item(x, y, w, h, path, desc, color, dashed=False):
    st_ = row + f"strokeColor={color};strokeWidth={1.5 if dashed else 2};" + ("dashed=1;dashPattern=5 4;fontColor=#868E96;" if dashed else "")
    return v(x, y, w, h, mono.format(path) + ("<br>" + desc if desc else ""), st_)

# 왼쪽: 태그 시점 묶음
G = v(60, 908, 640, 128, "", f"rounded=1;arcSize=4;html=1;fillColor=#EDF2FF;strokeColor={BLUE};strokeWidth=1.5;dashed=1;dashPattern=6 4;")
text(76, 912, 600, 22, "<b>태그 notes-vN</b> 시점의 파일만 넘어간다 (작업 트리 아님)", 12, BLUE)
item(76, 938, 608, 42, "notes/&lt;과목&gt;/unitNN.md", '<span style="color:#495057">노트 본문 · 판정 근거 (notes-v1~v4 태그는 루트 &lt;과목&gt;/unitNN.md)</span>', BLUE)
item(76, 986, 608, 42, "eval/objectives/&lt;과목&gt;-unitNN.json", '<span style="color:#495057">목표·사실·번호, retired, gone, unit_id</span>', BLUE)

# 오른쪽: 문제 원본과 판정기
item(1120, 908, 640, 42, "problems/&lt;과목&gt;/unitNN/lesson-&lt;id&gt;.yaml", "운영 DB 문제 스냅샷 · 노트 레포는 열지 않는다", "#ADB5BD", dashed=True)
R2 = item(1120, 958, 640, 70, ".claude/skills/audit-problems/scripts/audit.py",
          '<span style="color:#495057">판정기. 노트 레포 위치: 기본 ../gravit-cs-notes (환경변수 NOTES_REPO)<br>git show notes-vN:&lt;경로&gt; 로 읽는다</span>', DARK)
e(G, R2, flow(BLUE, 2), pts=[(1092, 958), (1092, 976)], exit_=(1, 0.39), entry=(0, 0.26))
num(744, 945, "1", BLUE)
text(744, 974, 340, 40, "판정할 때 태그로 읽는다<br><span style=\"color:#868E96\">(노트 레포를 고치는 중이어도 흔들리지 않음)</span>", 12, DARK)

# 오른쪽: 점검 결과 폴더
R3 = v(1120, 1050, 640, 150,
       mono.format("problem-improvement/audit/&lt;run&gt;/") + ' <span style="color:#868E96">full-v1 · full-v2 · full-v3 …</span><br>'
       '<span style="font-family:monospace">links.jsonl</span> — 문제 한 줄 = O·F 번호 연결<br>'
       '<span style="font-family:monospace">note-suspects · missing-facts · objective-feedback · uncovered-objectives</span> (.json)<br>'
       '<span style="color:#868E96"><span style="font-family:monospace">results/ · actions.json</span> — 문제별 판정·처방 (넘기지 않음)<br>'
       '<span style="font-family:monospace">problem-improvement/review/ · improve/</span> — 사람 검토·문제 개선 (넘기지 않음)</span>',
       row + f"strokeColor={DARK};strokeWidth=2;spacingTop=4;")
e(R2, R3, flow(DARK, 2), exit_=(0.5, 1), entry=(0.5, 0))

# 왼쪽: 받은 결과 사본
L4 = v(60, 1050, 640, 150,
       mono.format("eval/audit-intake/&lt;run&gt;/") + ' <span style="color:#868E96">받은 결과 사본 (커밋)</span><br>'
       '<span style="font-family:monospace">note-suspects · missing-facts · objective-feedback · uncovered-objectives</span> — 복사<br>'
       '<span style="font-family:monospace">problem-counts.json · summary.md</span> — links.jsonl을 집계 (문제 본문 없음)<br>'
       '<span style="font-family:monospace">revised-objectives.json</span> — 목표를 고친 뒤 바뀐 목표·사실 목록<br>'
       '<span style="color:#868E96">eval/objectives/*.json 의 unit_id도 links.jsonl 값으로 채운다</span>',
       row + f"strokeColor={BLUE};strokeWidth=2;spacingTop=4;")
e(R3, L4, flow(DARK, 2) + "jumpStyle=arc;jumpSize=10;", exit_=(0, 0.3), entry=(1, 0.3))
num(744, 1060, "2", DARK)
text(776, 1050, 330, 40, "<span style=\"font-family:monospace\">ontology.py intake &lt;문제 레포&gt;/problem-improvement/audit/&lt;run&gt; --write</span>", 11, DARK)
text(744, 1102, 360, 20, "links.jsonl은 복사하지 않고 그 자리에서 읽는다", 11, GRAY)

# 노트 레포 → 문제 레포: 바뀐 목표 알림
e(L4, R2, dash(BLUE, 2) + "jumpStyle=arc;jumpSize=10;", pts=[(1106, 1182), (1106, 1010)], exit_=(1, 0.88), entry=(0, 0.74))
num(744, 1169, "3", BLUE)
text(744, 1124, 350, 40, "목표를 고치면 새 태그 + revised-objectives.json →<br>바뀐 목표에 걸린 문제만 다시 판정", 12, DARK)

# 공유하지 않는 것
item(60, 1210, 640, 30, "eval/questions/ · eval/pipeline/ · eval/golden/", "", "#ADB5BD", dashed=True)
text(420, 1210, 270, 30, "노트 측정·작업 기록 · 넘기지 않음", 11, GRAY, align="right")

# ---------------------------------------------------------------- 하단 설명
notes_ = [("1", BLUE, "왜 번호인가", "문제 쪽 판정이 O·F 번호를 인용한다. 번호를 다시 매기면 6,646개 연결이 한꺼번에 어긋난다 (12-21에 연결이 1~3칸 밀린 버그로 실제로 겪었다)."),
          ("2", DARK, "핵심과 심화", "목표에 걸린 사실이 핵심이다. 목표에 안 걸린 문제는 틀린 문제가 아니라 심화 문제로 본다 (교체·표시 방침은 문제 레포에서 정한다)."),
          ("3", ORANGE, "경계에서 지키는 것", "노트 레포는 문제 본문을 열지 않고 번호·개수만 다룬다. 문제 레포는 노트를 태그 시점으로만 읽어, 고치는 중인 노트에 흔들리지 않는다.")]
x = 40
for k, c, t, body in notes_:
    num(x, 1278, k, c)
    text(x + 34, 1272, 540, 64, f"<b>{t}</b> — {body}", 12, "#343A40")
    x += 590

diagram = ('<diagram id="ontology" name="공유 온톨로지">'
           '<mxGraphModel dx="1800" dy="1350" grid="0" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" '
           'pageScale="1" pageWidth="1820" pageHeight="1360" background="#FFFFFF" math="0" shadow="0"><root>'
           '<mxCell id="0"/><mxCell id="1" parent="0"/>' + "".join(cells).replace('id="c', 'id="o').replace('source="c', 'source="o').replace('target="c', 'target="o') + "</root></mxGraphModel></diagram>")
x_ = Path(OUTFILE).read_text()
x_ = re.sub(r'<diagram id="ontology".*?</diagram>', "", x_, flags=re.S)
x_ = x_.replace("</mxfile>", diagram + "</mxfile>")
Path(OUTFILE).write_text(x_)
print("cells", len(cells))
