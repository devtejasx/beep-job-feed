"""GET /jobs?city=Pune&q=analyst -> JSON array of fresher posts, newest first.

Standard library only. Run locally with `python -m jobfeed.api` (port 8000, or $PORT).
The same handler class is what Vercel runs (see api/index.py).
"""
import json, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from jobfeed.feed import load, search

JOBS = load()
TRUE, FALSE = {"1", "true", "yes"}, {"0", "false", "no"}


class JobsHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlsplit(self.path)
        path = url.path.rstrip("/") or "/"
        if path == "/health":
            return self._send(200, {"ok": True})
        if path != "/jobs":
            return self._send(404, {"error": "not found", "try": "/jobs?city=Pune&q=analyst"})

        params = {k: v[-1] for k, v in parse_qs(url.query).items()}
        fresher = params.get("fresher_only", "true").strip().lower()
        if fresher not in TRUE | FALSE:
            return self._send(400, {"error": "fresher_only must be true or false"})
        results = search(JOBS, city=params.get("city"), role_contains=params.get("q"),
                         fresher_only=fresher in TRUE)
        self._send(200, results, {"X-Total-Count": str(len(results))})

    def do_OPTIONS(self):
        self._send(204, None)

    def _send(self, status, body, headers=None):
        data = b"" if body is None else json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Expose-Headers", "X-Total-Count")
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        if body is not None:
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def serve(port=None):
    port = int(port or os.environ.get("PORT", 8000))
    print(f"Serving on http://127.0.0.1:{port}/jobs")
    ThreadingHTTPServer(("0.0.0.0", port), JobsHandler).serve_forever()


if __name__ == "__main__":
    serve()
