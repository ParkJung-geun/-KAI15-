"""로컬 웹 서버. 기본 주소는 127.0.0.1:8000 입니다.

실행: python server.py
  - 환경변수 OPENAI_API_KEY, ANTHROPIC_API_KEY 가 없으면 고정 응답으로 동작합니다.
"""

from __future__ import annotations

import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from llm_clients import Config
from pipeline import run_question

HOST = "127.0.0.1"
PORT = int(os.environ.get("PORT", "8000"))  # 8000 이 막혀 있으면 PORT=8001 로 실행합니다.
STATIC = Path(__file__).parent / "static" / "index.html"
MAX_QUESTION = 500


class Handler(BaseHTTPRequestHandler):
    config: Config  # main() 에서 주입

    def log_message(self, format: str, *args) -> None:  # 콘솔을 조용하게
        return

    def _send(self, status: int, body: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, status: int, payload: dict) -> None:
        self._send(status, json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                   "application/json; charset=utf-8")

    def do_GET(self) -> None:
        if self.path in ("/", "/index.html"):
            self._send(200, STATIC.read_bytes(), "text/html; charset=utf-8")
        elif self.path == "/api/health":
            self._json(200, {"ok": True, "mode": self.config.mode})
        else:
            self._json(404, {"error": "not found"})

    def do_POST(self) -> None:
        if self.path != "/api/ask":
            self._json(404, {"error": "not found"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            body = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
        except (ValueError, json.JSONDecodeError):
            self._json(400, {"error": "JSON 본문이 잘못되었습니다."})
            return
        role = body.get("role")
        question = str(body.get("question", ""))
        if role not in ("employee", "hr", "guest"):
            self._json(400, {"error": "역할은 employee, hr, guest 중 하나여야 합니다."})
            return
        if len(question) > MAX_QUESTION:
            self._json(400, {"error": f"질문은 {MAX_QUESTION}자 이하로 적어 주세요."})
            return
        try:
            result = run_question(question, role, self.config)
        except Exception as error:  # 데모 서버가 죽지 않도록 한 번 감쌉니다.
            self._json(500, {"error": f"처리 중 오류: {error}"})
            return
        self._json(200, result)


def main() -> None:
    Handler.config = Config.from_env()
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"모드: {Handler.config.mode}")
    print(f"http://{HOST}:{PORT} 에서 실행 중 (종료: Ctrl+C)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n종료합니다.")
    finally:
        server.server_close()


if __name__ == "__main__":
    sys.exit(main())
