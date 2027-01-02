#!/usr/bin/env python3
"""PDF 문서의 글자를 쪽 번호와 함께 보여 준다. WebFetch가 PDF를 읽지 못해서 감사·검증 로봇이 대신 쓴다 (macOS 전용).

  python3 .claude/skills/improve-notes/scripts/pdftext.py <https URL>              쪽마다 첫 줄 (목차 대신)
  python3 .claude/skills/improve-notes/scripts/pdftext.py <https URL> 단어 [단어…]  그 단어가 있는 쪽의 글자
  python3 .claude/skills/improve-notes/scripts/pdftext.py <https URL> p12 p13      그 쪽의 글자
"""
import hashlib, re, subprocess, sys, tempfile, threading
from pathlib import Path

LOCK = threading.Lock()  # 같은 PDF를 동시에 두 번 받지 않는다
CACHE = Path(tempfile.gettempdir()) / "gravit-pdf"
LIMIT = 24000  # 한 번에 보여 줄 글자 수
SWIFT = """import PDFKit
guard let d = PDFDocument(url: URL(fileURLWithPath: CommandLine.arguments[1])) else { exit(1) }
for i in 0..<d.pageCount { print("\\u{0C}" + (d.page(at: i)?.string ?? "")) }
"""

def pages(url):
    with LOCK:
        return _pages(url)

def _pages(url):
    """쪽별 글자 목록. 받을 수 없거나 PDF가 아니면 None."""
    if not re.match(r"https?://", url):
        return None
    CACHE.mkdir(exist_ok=True)
    key = CACHE / hashlib.sha256(url.encode()).hexdigest()[:20]
    txt, pdf, sw = key.with_suffix(".txt"), key.with_suffix(".pdf"), CACHE / "pdf.swift"
    if not txt.exists():
        for ua in ([], ["-A", "Mozilla/5.0"]):  # 사이트마다 받아 주는 쪽이 다르다
            r = subprocess.run(["curl", "-sfL", "--proto", "=http,https", "--max-time", "90", "--max-filesize", "60000000",
                                *ua, "-o", str(pdf), "--", url])
            if r.returncode == 0:
                break
        if r.returncode or not pdf.exists() or pdf.read_bytes()[:5] != b"%PDF-":
            return None
        sw.write_text(SWIFT)
        r = subprocess.run(["swift", str(sw), str(pdf)], capture_output=True, text=True, timeout=180)
        if r.returncode or not r.stdout.strip():
            return None
        txt.write_text(r.stdout)
    return [p.strip() for p in txt.read_text().split("\f")[1:]]

def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    ps = pages(sys.argv[1])
    if ps is None:
        sys.exit("열지 못함: 주소가 잘못됐거나 PDF가 아니다")
    if not any(ps):
        sys.exit("글자가 없는 PDF다 (스캔본). 근거로 쓸 수 없다")
    words = sys.argv[2:]
    if not words:
        out = [f"p{i}: {(p.splitlines() or [''])[0][:90]}" for i, p in enumerate(ps, 1)]
    else:
        nums = {int(w[1:]) for w in words if re.fullmatch(r"p\d+", w)}
        keys = [w.lower() for w in words if not re.fullmatch(r"p\d+", w)]
        out = [f"[p{i}]\n{p}" for i, p in enumerate(ps, 1)
               if i in nums or any(k in re.sub(r"\s+", " ", p).lower() for k in keys)]
    s = "\n".join(out) or "그 단어가 있는 쪽이 없다"
    print(f"전체 {len(ps)}쪽\n{s[:LIMIT]}" + ("\n…(잘림. 단어를 좁히거나 쪽을 지정한다)" if len(s) > LIMIT else ""))

if __name__ == "__main__":
    main()
