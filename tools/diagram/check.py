#!/usr/bin/env python3
"""그림 확인: PNG를 모델에 직접 붙여 글자 겹침·잘림을 판정한다.

    python3 tools/diagram/check.py images/<과목>/unit<NN>/<이름>.png [...]

편집 로봇은 PNG를 Read로 열지 않고 이 스크립트를 쓴다. Read로 PNG를 열면 한 장에 8만–14만 토큰이
대화에 실리고 이후 모든 턴에 다시 실린다. 여기서는 그림을 따로 한 번만 보내 약 3천 토큰이다 (2026-12-20 실측).
"""
import base64, json, os, subprocess, sys
from pathlib import Path

SYSTEM = ("너는 다이어그램 검수자다. 그림마다 글자끼리 겹침, 글자가 상자나 그림 밖으로 잘림, 화살표가 글자를 가림, "
          "읽기 어려울 만큼 작은 글자, 빈 그림이 있는지 본다. 사소한 미감 차이는 문제로 보지 않는다. "
          "문제가 있으면 어느 글자·상자인지와 고칠 방향을 한 문장으로 적는다.")
SCHEMA = {"type": "object", "required": ["images"], "properties": {"images": {"type": "array", "items": {
    "type": "object", "required": ["path", "ok", "problems"], "properties": {
        "path": {"type": "string"}, "ok": {"type": "boolean"}, "problems": {"type": "string"}}}}}}

def main(paths):
    content = []
    for p in paths:
        content += [{"type": "text", "text": f"그림: {p}"},
                    {"type": "image", "source": {"type": "base64", "media_type": "image/png",
                                                 "data": base64.b64encode(Path(p).read_bytes()).decode()}}]
    msg = json.dumps({"type": "user", "message": {"role": "user", "content": content}}, ensure_ascii=False) + "\n"
    cmd = ["claude", "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose",
           "--json-schema", json.dumps(SCHEMA, ensure_ascii=False), "--tools", "", "--model", "sonnet",
           "--no-session-persistence", "--setting-sources", "", "--system-prompt", SYSTEM,
           "--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}']  # 계정 커넥터가 붙으면 입력이 크게 늘어난다
    r = subprocess.run(cmd, input=msg, capture_output=True, text=True,
                       env={**os.environ, "ENABLE_CLAUDEAI_MCP_SERVERS": "false", "DISABLE_PROMPT_CACHING": "1"})
    res = next((json.loads(l) for l in reversed(r.stdout.splitlines()) if '"type":"result"' in l), None)
    if not res or res.get("structured_output") is None:
        sys.exit(f"판정 실패: {(res or {}).get('result') or r.stderr[:300]}")
    for im in res["structured_output"]["images"]:
        print(("✓ " if im["ok"] else "✗ ") + im["path"] + ("" if im["ok"] else f": {im['problems']}"))

if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
