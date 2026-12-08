# Vercel entry point: Vercel's Python runtime serves this WSGI `app` for every path.
import os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from jobfeed.api import app  # noqa: E402,F401
