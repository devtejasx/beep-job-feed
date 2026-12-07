# Notes

- **Broke:** `min_years` took the *last* number, so "0-2 yrs" read as 2 and "1-3 years" as 3. Freshers got dropped.
- **Broke:** alias lookup was case-sensitive, so "bangalore" became "Bangalore" and not "Bengaluru". Dedupe compared raw strings, so "DATA ANALYST" and `?utm_source=feed` copies slipped through.
- **Broke (not in the issue):** the company+title+city dedupe key also merged *different* posts. 56 groups in the data share that key but have different URLs, experience and dates. It ran before the fresher filter too, so a "5+ years" post could hide a fresher one. Plain `pytest -q` also failed to import `jobfeed`.
- **Changed:** `min_years` takes the smallest number. City lookup ignores case and extra spaces. Dedupe keys on the URL with `utm_*` and click IDs removed, and falls back to company+title+city (ignoring case) when a post has no URL. Result: 325 posts become 300 unique ones, and the fresher feed grows from 132 to 206.
- **Added:** `search()` is the fresher feed filtered by city (aliases work) and a case-insensitive title substring, sorted newest first. `GET /jobs?city=&q=&fresher_only=` uses only the standard library and also runs on Vercel. `pyproject.toml` sets the pytest path. `tests/test_search.py` covers the new code. The original tests are unchanged.
- **Threw away:** the field-based dedupe key, and the idea of a title filter for "Senior ... / Fresher" posts. Those are data issues, so the feed trusts the experience field.
