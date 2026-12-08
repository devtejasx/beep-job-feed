# Vercel entry point. Vercel's Python runtime serves either a WSGI `app` or a
# BaseHTTPRequestHandler `handler` from api/*.py; export the WSGI app.
import os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from jobfeed.api import app  # noqa: E402,F401
