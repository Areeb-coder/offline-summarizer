"""Local web server for TinyWorld UI + API (offline)."""

import json
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .summarizer import TinyWorldSummarizer

ROOT = Path(__file__).resolve().parent.parent
WEB_DIR = ROOT / "web"


class Handler(SimpleHTTPRequestHandler):
    summarizer = TinyWorldSummarizer(common_vocab_path=str(ROOT / "data" / "common_5k.txt"))

    def do_POST(self):
        if self.path != "/api/summarize":
            self.send_error(404)
            return

        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length).decode("utf-8")
        data = json.loads(raw or "{}")

        text = (data.get("text") or "").strip()
        mode = data.get("mode") or "normal"

        if not text:
            result = {
                "output": "",
                "segments": [],
                "sections": [],
                "mode": mode,
                "confidence": 0.0,
                "path": "none",
                "language": "en",
                "lang_conf": 0.0,
                "latency_ms": 0,
            }
        else:
            result = self.summarizer.summarize(text, mode=mode)
        payload = json.dumps(result).encode("utf-8")

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, fmt, *args):
        return


def main():
    if not WEB_DIR.exists():
        raise SystemExit("web directory not found")

    port = 8080
    server_address = ("", port)

    class WebHandler(Handler):
        def translate_path(self, path):
            rel = path.lstrip("/") or "index.html"
            return str(WEB_DIR / rel)

    httpd = ThreadingHTTPServer(server_address, WebHandler)
    print(f"TinyWorld UI running at http://localhost:{port}")
    httpd.serve_forever()


if __name__ == "__main__":
    main()
