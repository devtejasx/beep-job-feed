# Vercel entry point: Vercel's Python runtime serves the `handler` class from api/*.py.
import os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from jobfeed.api import JobsHandler as handler  # noqa: E402,F401
