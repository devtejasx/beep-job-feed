"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs.json"

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

# Query params that only say where a click came from, not which post it is.
TRACKING_PARAMS = {"fbclid", "gclid", "msclkid", "ref", "ref_src"}

def load(path=DATA_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def normalize_city(city):
    c = " ".join((city or "").split())
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = (experience or "").lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience"))
    return y is not None and y <= 1

def canonical_url(url):
    """Same post, same URL: drop utm_*/click-id params, fragment, case of host, trailing slash."""
    parts = urlsplit((url or "").strip())
    query = sorted((k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True)
                   if not k.lower().startswith("utm_") and k.lower() not in TRACKING_PARAMS)
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), parts.path.rstrip("/"), urlencode(query), ""))

def _key(job):
    if job.get("url"):
        return canonical_url(job["url"])
    return (job.get("company", "").strip().lower(), " ".join(job.get("title", "").split()).lower(),
            normalize_city(job.get("city")))

def dedupe(jobs):
    """Remove the same post listed twice: same URL once tracking params are stripped
    (or, for posts without a URL, same company + title + city ignoring case)."""
    seen, out = set(), []
    for j in jobs:
        k = _key(j)
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter the cleaned feed by city (aliases and case ignored) and a case-insensitive
    substring of the title. Newest first."""
    pool = fresher_feed(jobs) if fresher_only else [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]
    if city and city.strip():
        want = normalize_city(city)
        pool = [j for j in pool if j["city"] == want]
    if role_contains and role_contains.strip():
        q = " ".join(role_contains.split()).lower()
        pool = [j for j in pool if q in " ".join(j["title"].split()).lower()]
    return sorted(pool, key=lambda j: j.get("posted_on") or "", reverse=True)
