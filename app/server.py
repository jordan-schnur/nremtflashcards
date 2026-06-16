"""Local triage server for NREMT missed-question review.

Stdlib only (http.server) so the whole app runs with one dependency
(`anthropic`, and that only for the chat features). Binds to 127.0.0.1 — it's
a personal tool, so there's no auth/login gating; only you can reach it.

Run:  python3 app/server.py   then open http://127.0.0.1:8000
"""

from __future__ import annotations

import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import chat  # noqa: E402
import store  # noqa: E402
from generate import generate  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
STATIC = os.path.join(HERE, "static")
HOST, PORT = "127.0.0.1", 8000


class Handler(BaseHTTPRequestHandler):
    # --- helpers -------------------------------------------------------------
    def _send_json(self, obj, status=200):
        body = json.dumps(obj).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, path, content_type):
        try:
            with open(path, "rb") as fh:
                body = fh.read()
        except FileNotFoundError:
            self._send_json({"error": "not found"}, 404)
            return
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self) -> dict:
        n = int(self.headers.get("Content-Length", 0))
        if not n:
            return {}
        return json.loads(self.rfile.read(n).decode("utf-8"))

    def log_message(self, *args):  # quieter console
        pass

    # --- routing -------------------------------------------------------------
    def do_GET(self):
        path = urlparse(self.path).path
        if path in ("/", "/index.html"):
            return self._send_file(os.path.join(STATIC, "index.html"), "text/html; charset=utf-8")
        if path == "/api/status":
            ok, err = chat.available()
            return self._send_json({"chat_available": ok, "error": err})
        if path == "/api/questions":
            return self._send_json([store.summary(r) for r in store.load()])
        if path.startswith("/api/questions/"):
            qid = path.rsplit("/", 1)[-1]
            r = store.get(qid)
            return self._send_json(r) if r else self._send_json({"error": "not found"}, 404)
        return self._send_json({"error": "not found"}, 404)

    def do_POST(self):
        path = urlparse(self.path).path
        try:
            body = self._read_json()
        except json.JSONDecodeError:
            return self._send_json({"error": "bad json"}, 400)

        if path.startswith("/api/triage/"):
            qid = path.rsplit("/", 1)[-1]
            try:
                r = store.update_triage(qid, body)
            except ValueError as e:
                return self._send_json({"error": str(e)}, 400)
            return self._send_json(r) if r else self._send_json({"error": "not found"}, 404)

        if path == "/api/draft":
            r = store.get(body.get("id", ""))
            if not r:
                return self._send_json({"error": "not found"}, 404)
            return self._send_json(chat.draft_artifact(r, body.get("label", "")))

        if path == "/api/export":
            return self._send_json(generate())

        if path == "/api/chat":
            r = store.get(body.get("id", ""))
            if not r:
                return self._send_json({"error": "not found"}, 404)
            return self._stream_chat(r, body.get("messages", []))

        return self._send_json({"error": "not found"}, 404)

    # --- SSE chat ------------------------------------------------------------
    def _stream_chat(self, record, messages):
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        try:
            for chunk in chat.stream_chat(record, messages):
                payload = json.dumps({"text": chunk})
                self.wfile.write(f"data: {payload}\n\n".encode("utf-8"))
                self.wfile.flush()
            self.wfile.write(b"data: [DONE]\n\n")
            self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError):
            pass  # client navigated away mid-stream


def main():
    if not os.path.exists(store.DATA_PATH):
        print("questions.json not found — run:  python3 app/extract.py", file=sys.stderr)
        return 1
    srv = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"NREMT triage running at http://{HOST}:{PORT}  (Ctrl-C to stop)")
    ok, err = chat.available()
    print("chat:", "ready" if ok else f"disabled — {err}")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nbye")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
