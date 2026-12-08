"""GET /jobs?city=Pune&q=analyst -> JSON array of fresher posts, newest first.

Standard library only. Run locally with `python -m jobfeed.api` (port 8000, or $PORT).
`app` is a WSGI callable and `JobsHandler` a BaseHTTPRequestHandler; both share `route()`,
so the same code runs locally and on Vercel (see api/index.py).
"""
import json, os
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from jobfeed.feed import load, search

JOBS = load()
TRUE, FALSE = {"1", "true", "yes"}, {"0", "false", "no"}
JOBS_PATHS = {"/jobs", "/api/index"}  # Vercel passes the rewritten path (see vercel.json)
HEALTH_PATHS = {"/health", "/api/health"}


def route(method, path, query):
    """Return (status, body, extra_headers). body=None means no content."""
    if method == "OPTIONS":
        return 204, None, {}
    if method not in ("GET", "HEAD"):
        return 405, {"error": "method not allowed"}, {"Allow": "GET, HEAD, OPTIONS"}
    path = path.rstrip("/") or "/"
    if path in HEALTH_PATHS:
        return 200, {"ok": True}, {}
    if path not in JOBS_PATHS:
        return 404, {"error": "not found", "try": "/jobs?city=Pune&q=analyst"}, {}

    params = {k: v[-1] for k, v in parse_qs(query).items()}
    fresher = params.get("fresher_only", "true").strip().lower()
    if fresher not in TRUE | FALSE:
        return 400, {"error": "fresher_only must be true or false"}, {}
    results = search(JOBS, city=params.get("city"), role_contains=params.get("q"),
                     fresher_only=fresher in TRUE)
    return 200, results, {"X-Total-Count": str(len(results))}


def _encode(status, body, extra):
    headers = {"Access-Control-Allow-Origin": "*", "Access-Control-Expose-Headers": "X-Total-Count", **extra}
    data = b""
    if body is not None:
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json; charset=utf-8"
        headers["Content-Length"] = str(len(data))
    return data, headers


def app(environ, start_response):
    status, body, extra = route(environ.get("REQUEST_METHOD", "GET"), environ.get("PATH_INFO", "/"),
                                environ.get("QUERY_STRING", ""))
    data, headers = _encode(status, body, extra)
    start_response(f"{status} {HTTPStatus(status).phrase}", list(headers.items()))
    return [b""] if environ.get("REQUEST_METHOD") == "HEAD" else [data]


class JobsHandler(BaseHTTPRequestHandler):
    def _handle(self):
        url = urlsplit(self.path)
        status, body, extra = route(self.command, url.path, url.query)
        data, headers = _encode(status, body, extra)
        self.send_response(status)
        for k, v in headers.items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    do_GET = do_HEAD = do_OPTIONS = do_POST = _handle


def serve(port=None):
    port = int(port or os.environ.get("PORT", 8000))
    print(f"Serving on http://127.0.0.1:{port}/jobs")
    ThreadingHTTPServer(("0.0.0.0", port), JobsHandler).serve_forever()


if __name__ == "__main__":
    serve()
