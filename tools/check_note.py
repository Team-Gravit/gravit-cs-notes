#!/usr/bin/env python3
"""해요체 노트 검사 (docs/writing-guide.md, docs/glossary/). AI를 쓰지 않는다.

    python3 tools/check_note.py [--render | --no-run] notes/<과목>/unitNN.md [...]

말투·용어·코드 폭·굵은 글씨와 앱에서 깨지는 표기(CLAUDE.md §7-2)를 보고, JavaScript 예제를 실행해 console.log 결과를 주석과 비교한다.
예제를 실제로 실행하므로 내용을 확인한 노트에만 쓴다. 문제가 있으면 종료 코드 1.
--render는 앱에서 깨지는 표기만 본다. 예제를 실행하지 않고, "~다" 말투인 노트에도 쓸 수 있다.
--no-run은 전체 검사를 하되 예제만 실행하지 않는다.
"안내"는 문제로 세지 않는다.
"""
import re, subprocess, sys, tempfile, unicodedata
from pathlib import Path

ROOT, MAX_W = Path(__file__).resolve().parents[1], 38
TAGS, MAX_COLS = {"img", "br", "sup", "sub", "a"}, 4  # 웹과 Android가 지원한 뒤에만 늘린다


def banned(path):
    """docs/glossary/README.md의 표에서 과목에 맞는 용어집을 찾아 (쓰지 않는 말, 검사에서 뺄 말)을 읽는다."""
    folder, words, keep = ROOT / "docs/glossary", {}, []
    subject = Path(path).resolve().parent.name
    row = re.search(rf"^\| \*\*{re.escape(subject)}\*\* \| (.+) \|$", (folder / "README.md").read_text(encoding="utf-8"), re.M)
    for name in re.findall(r"\(([\w-]+\.md)\)", row[1]) if row else []:
        table = (folder / name).read_text(encoding="utf-8").split("## 쓰는 말과 쓰지 않는 말")[1].split("\n## ")[0]
        rows = [r for r in re.findall(r"^\| \*\*(.+?)\*\* \| [^|]+ \| ([^|]*) \|$", table, re.M) if r[0] != "쓰는 말"]
        for good, _ in rows:
            words.pop(good, None)  # 뒤에 적은 파일이 앞의 파일보다 우선한다
        words.update({bad.strip(): good for good, bads in rows for bad in bads.split(",") if bad.strip()})
        skip = re.search(r"^검사에서 빼는 말: (.+)$", table, re.M)
        keep += skip[1].split(", ") if skip else []
    return words, keep


def wrong_terms(line, words, keep):
    """용어집에서 쓰지 않기로 한 말. 유닛 제목과 '**교착 상태**(Deadlock, 데드락)'처럼 쓰는 말 바로 뒤의 괄호 안은 보지 않는다."""
    if line.startswith("## ") or not words:
        return []
    rest = re.sub("|".join(map(re.escape, keep)), "", line) if keep else line
    rest = re.sub(rf"({'|'.join(map(re.escape, set(words.values())))})(\*\*)?\s?\([^)]*\)", r"\1", rest)
    return [f"'{bad}' 대신 '{good}'" for bad, good in words.items() if bad in rest]


def wrong_josa(line, terms):
    """용어를 바꾼 뒤 남기 쉬운 '프로퍼티은' 같은 조사 실수를 찾는다."""
    for t in terms:
        if "가" <= t[-1] <= "힣":
            bad = "는|를|가|와" if (ord(t[-1]) - 0xAC00) % 28 else "은|을|이|과"
            m = re.search(rf"{t}(?:\*\*)?(?:{bad})(?=\s|$)", line)
            if m:
                return m[0]


def width(s):
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in s)


def leaked_bold(line):
    """표준 Markdown에서 굵은 글씨로 처리되지 않는 ** 를 찾는다."""
    line = re.sub(r"`[^`]*`", lambda m: "`" + "x" * (len(m[0]) - 2) + "`", line)
    punct = lambda c: bool(c) and unicodedata.category(c)[0] in "PS"
    letter = lambda c: bool(c) and not c.isspace() and not punct(c)  # ❗️ 뒤의 보이지 않는 글자도 여기에 든다
    for i, m in enumerate(re.finditer(r"\*\*", line)):
        before, after = line[m.start() - 1:m.start()], line[m.end():m.end() + 1]
        inner, outer = (after, before) if i % 2 == 0 else (before, after)
        if punct(inner) and letter(outer):
            return True
    return False


def approved_cols(path):
    """개발자에게 확인받은 표의 열 수. 없으면 기본값."""
    for line in (ROOT / "tools/note-exceptions.txt").read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.split("|")]
        if not line.startswith("#") and len(cells) == 3 and cells[2] and (ROOT / cells[0]).resolve() == Path(path).resolve():
            return int(cells[1])
    return MAX_COLS


def render_issues(path, text):
    """앱에서 사라지거나 깨지는 표기를 찾는다. (문제, 안내)를 돌려준다."""
    out, tips, ids, fence, header, max_cols = [], [], set(), None, 0, approved_cols(path)
    sections = 0
    for n, line in enumerate(text.split("\n"), 1):
        body = re.sub(r"^\s*(?:>\s?)*", "", line)
        mark = re.match(r"`{3,}|~{3,}", body)
        if fence:
            if mark and mark[0].startswith(fence) and not body[len(mark[0]):].strip():
                fence = None
            continue
        if mark:
            fence = mark[0]
        quoted = line.lstrip().startswith(">")
        if quoted and (mark or body.startswith("|")):
            tips.append((n, "상자 안의 코드나 표는 밖에 두는 편이 좋다"))
        if mark:
            continue
        plain = re.sub(r"(`+).+?\1", "", line)
        for tag in re.findall(r"</?([a-zA-Z][\w-]*)[^<>]*>", plain):
            if tag.lower() not in TAGS:
                out.append((n, f"<{tag}>는 앱에서 사라진다. 코드라면 백틱으로 감싸고, 태그가 꼭 필요하면 개발자에게 확인 (CLAUDE.md §7-3)"))
        if re.search(r"\$\$|\$[^$]*\\[a-zA-Z]+[^$]*\$", plain):
            out.append((n, "LaTeX 수식은 그대로 보인다. 한 줄로 풀어 쓴다"))
        for img in re.findall(r"<img\b[^>]*>", plain):
            if not re.search(r'alt="[^"]+"', img):
                out.append((n, "그림에 alt가 없다"))
        for anchor in re.findall(r"<a\b[^>]*>", plain):
            name = re.fullmatch(r'<a id="([a-z0-9]+(?:-[a-z0-9]+)*)">', anchor)
            if not name:
                out.append((n, '절 이름은 <a id="pass-object"></a>처럼 영어 소문자와 -로 적는다'))
            elif name[1] in ids:
                out.append((n, f"절 이름 '{name[1]}'이 겹친다"))
            else:
                ids.add(name[1])
        if line.startswith("❗"):
            tips.append((n, "❗️ 대신 > ⚠️ 상자를 쓴다"))
        sections += line.startswith("### ")
        if not body.startswith("|"):
            header = 0
            continue
        cols = len(re.findall(r"(?<!\\)\|", body.rstrip())) - 1
        if not header:
            header = cols
            if cols > max_cols:
                out.append((n, f"표가 {cols}열이다 (기준 {max_cols}). 나누거나 행과 열을 바꾸고, 꼭 필요하면 개발자에게 확인 (CLAUDE.md §7-3)"))
        elif cols != header:
            out.append((n, f"표의 칸이 {cols}개다 (머리글 {header}개). 칸 안의 |는 \\|로 적는다"))
    if sections > len(ids):
        tips.append((1, f"이름이 없는 절이 {sections - len(ids)}개 있다"))
    return out, tips


def run_js(code):
    """(문제, 비교한 개수). 결과 주석은 같은 줄이나 바로 다음 줄에 있다.

    `// cart.js`처럼 파일 이름만 적은 줄이 있으면 파일을 나눠 만들고 마지막 파일을 실행한다.
    """
    want = [(m[1] or m[2] or "").strip() for m in re.finditer(r"^[ \t]*console\.log\(.*\);(?:[ \t]*// (.*)|\n[ \t]*// (.*))?", code, re.M)]
    if not want or not all(want):
        return None, 0
    _, *parts = re.split(r"^// ([\w-]+\.js)\n", code, flags=re.M)
    try:
        with tempfile.TemporaryDirectory() as tmp:
            args = ["--input-type=module", "-"]
            if parts:
                for name, body in [("package.json", '{"type": "module"}'), *zip(parts[::2], parts[1::2])]:
                    (Path(tmp) / name).write_text(body, encoding="utf-8")
                args = [str(Path(tmp) / parts[-2])]
            r = subprocess.run(["node", *args], input=code, capture_output=True, text=True, encoding="utf-8", timeout=10)
    except FileNotFoundError:
        return "node가 없어 예제를 실행하지 못했다", 0
    except subprocess.TimeoutExpired:
        return "10초 안에 끝나지 않는다", 0
    got = r.stdout.rstrip("\n").split("\n")
    same = len(got) == len(want) and all(w == g or w.startswith(g + ". ") for w, g in zip(want, got))
    if r.returncode or not same:
        return f"결과가 다르다. 주석 {want} / 실제 {got} {r.stderr.strip()[:200]}", len(want)
    return None, len(want)


def report(path, out, tips, detail=""):
    print(f"{'✗' if out else '✓'} {path}: 문제 {len(out)}개{detail}")
    for n, msg in sorted(out):
        print(f"  {n}행: {msg}")
    for n, msg in sorted(tips):
        print(f"  안내 {n}행: {msg}")
    return not out


def check_render(path):
    return report(path, *render_issues(path, Path(path).read_text(encoding="utf-8")))


def check(path, run=True):
    text, words, keep = Path(path).read_text(encoding="utf-8"), *banned(path)
    out, tips = render_issues(path, text)
    terms = {*words.values(), "프로퍼티", "객체", "클로저", "변수", "함수", "배열", "문자열"}
    lang, code, start, compared, skipped = None, [], 0, 0, 0
    for n, line in enumerate(text.split("\n"), 1):
        if line.startswith("```"):
            if lang is None:
                lang, code, start = line[3:].strip() or "text", [], n
            else:
                if run and lang in ("javascript", "js"):
                    problem, count = run_js("\n".join(code))
                    compared, skipped = compared + count, skipped + (not count)
                    if problem:
                        out.append((start, problem))
                lang = None
            continue
        out += [(n, msg) for msg in wrong_terms(line, words, keep)]
        if wrong_josa(line, terms):
            out.append((n, f"조사가 틀렸다: {wrong_josa(line, terms)}"))
        if lang is not None:
            code.append(line)
            if width(line) > MAX_W:
                out.append((n, f"코드 폭 {width(line)}칸 (기준 {MAX_W})"))
            continue
        if leaked_bold(line):
            out.append((n, "** 가 그대로 보일 수 있다"))
        if line.startswith("<"):
            continue
        plain = re.sub(r"`[^`]*`|\*\*", "", line)
        if not line.startswith("#") and re.search(r"[가-힣](?:다|까)[.?!](?:\s|$|\")", plain):
            out.append((n, "해요체가 아닌 문장"))
        if re.search(r"거든요|답니다|랍니다|여러분", plain):
            out.append((n, "담백하지 않은 말투"))
    asks = [n for n, line in enumerate(text.split("\n"), 1) for _ in re.findall(r"세요(?=[.\s(]|$)", line)]
    if len(asks) > 2:
        out.append((asks[2], f"'~하세요'가 {len(asks)}번 (두 번까지, 설명은 '~해요')"))
    return report(path, out, tips, f", 비교한 코드 결과 {compared}개, 비교하지 않은 예제 {skipped}개" if run else ", 예제 실행 안 함")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    paths = [a for a in sys.argv[1:] if a not in ("--render", "--no-run")]
    if not paths:
        sys.exit(__doc__)
    if "--render" in sys.argv[1:]:
        sys.exit(0 if all([check_render(p) for p in paths]) else 1)
    sys.exit(0 if all([check(p, "--no-run" not in sys.argv[1:]) for p in paths]) else 1)
