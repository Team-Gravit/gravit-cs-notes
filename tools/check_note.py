#!/usr/bin/env python3
"""해요체 노트 검사 (docs/writing-guide.md, docs/glossary/). AI를 쓰지 않는다.

    python3 tools/check_note.py notes/<과목>/unitNN.md [...]

말투·용어·코드 폭·굵은 글씨를 보고, JavaScript 예제를 실행해 console.log 결과를 주석과 비교한다.
예제를 실제로 실행하므로 내용을 확인한 노트에만 쓴다. 문제가 있으면 종료 코드 1.
"""
import re, subprocess, sys, tempfile, unicodedata
from pathlib import Path

ROOT, MAX_W = Path(__file__).resolve().parents[1], 38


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


def check(path):
    text, out, words, keep = Path(path).read_text(encoding="utf-8"), [], *banned(path)
    terms = {*words.values(), "프로퍼티", "객체", "클로저", "변수", "함수", "배열", "문자열"}
    lang, code, start, compared, skipped = None, [], 0, 0, 0
    for n, line in enumerate(text.split("\n"), 1):
        if line.startswith("```"):
            if lang is None:
                lang, code, start = line[3:].strip() or "text", [], n
            else:
                if lang in ("javascript", "js"):
                    problem, count = run_js("\n".join(code))
                    compared, skipped = compared + count, skipped + (not count)
                    if problem:
                        out.append((start, problem))
                lang = None
            continue
        rest = re.sub("|".join(map(re.escape, keep)), "", line) if keep else line
        for bad, good in words.items():
            if bad in rest:
                out.append((n, f"'{bad}' 대신 '{good}'"))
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
    print(f"{'✗' if out else '✓'} {path}: 문제 {len(out)}개, 비교한 코드 결과 {compared}개, 비교하지 않은 예제 {skipped}개")
    for n, msg in sorted(out):
        print(f"  {n}행: {msg}")
    return not out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sys.exit(0 if all([check(p) for p in sys.argv[1:]]) else 1)
