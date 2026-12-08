# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed.
See `ISSUE.md` for the task and `NOTES.md` for what changed.

**Live API:** https://beep-job-feed-eight.vercel.app/jobs?city=Pune&q=analyst (JSON)  
**Browse it:** https://beep-job-feed-eight.vercel.app/ (mobile-first page with a city filter and search box, built on `/jobs`)

## Tests

```
pip install pytest && pytest -q
```

## API (backend track)

```
python -m jobfeed.api            # http://127.0.0.1:8000, or set PORT
curl "http://127.0.0.1:8000/jobs?city=Pune&q=analyst"
```

`GET /jobs` returns a JSON array of posts sorted newest first, with the count in the `X-Total-Count` header.

| param          | meaning                                                         |
|----------------|-----------------------------------------------------------------|
| `city`         | city name; case and aliases are ignored (`bangalore` = Bengaluru) |
| `q`            | case-insensitive substring of the job title                    |
| `fresher_only` | `true` (default) or `false`                                    |

The API has no dependencies outside the standard library. On Vercel, `api/index.py` exposes the same code as a WSGI `app`, and no `vercel.json` is needed.
