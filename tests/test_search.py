import json, threading, urllib.request
from http.server import ThreadingHTTPServer

from jobfeed.api import JobsHandler
from jobfeed.feed import dedupe, fresher_feed, is_fresher, load, min_years, normalize_city, search

JOBS = load()


def test_data_has_300_posts_after_dedupe():
    assert len(JOBS) == 325
    assert len(dedupe(JOBS)) == 300


def test_dedupe_keeps_different_posts_with_same_company_title_city():
    a = {"company": "Acme Labs", "title": "Data Analyst", "city": "Pune", "url": "https://x/1"}
    b = dict(a, url="https://x/2")
    assert len(dedupe([a, b])) == 2


def test_dedupe_without_url_falls_back_to_fields():
    a = {"company": "Acme Labs", "title": "Data Analyst", "city": "Bangalore"}
    b = {"company": "acme labs", "title": "data  analyst", "city": "Bengaluru"}
    assert len(dedupe([a, b])) == 1


def test_city_whitespace_and_multiword_aliases():
    assert normalize_city("  Navi   Mumbai ") == "Mumbai"
    assert normalize_city("new delhi") == "New Delhi"


def test_min_years_unparseable():
    assert min_years("") is None
    assert min_years("Freshers welcome") == 0
    assert not is_fresher({"experience": "2+ years"})


def test_search_city_alias_and_query_case_insensitive():
    got = search(JOBS, city="bangalore", role_contains="ENGINEER")
    assert got and all(j["city"] == "Bengaluru" and "engineer" in j["title"].lower() for j in got)
    assert all(is_fresher(j) for j in got)


def test_search_sorted_newest_first_and_defaults_to_fresher_feed():
    got = search(JOBS)
    assert len(got) == len(fresher_feed(JOBS))
    dates = [j["posted_on"] for j in got]
    assert dates == sorted(dates, reverse=True)


def test_search_fresher_only_false_returns_every_unique_post():
    assert len(search(JOBS, fresher_only=False)) == 300


def test_search_unknown_city_is_empty():
    assert search(JOBS, city="Atlantis") == []


def test_http_endpoint():
    server = ThreadingHTTPServer(("127.0.0.1", 0), JobsHandler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        base = f"http://127.0.0.1:{server.server_address[1]}"
        with urllib.request.urlopen(base + "/jobs?city=Pune&q=analyst") as r:
            body = json.load(r)
            assert r.headers["Content-Type"].startswith("application/json")
            assert int(r.headers["X-Total-Count"]) == len(body)
        assert body == search(JOBS, city="Pune", role_contains="analyst")
        try:
            urllib.request.urlopen(base + "/jobs?fresher_only=maybe")
            assert False, "expected 400"
        except urllib.error.HTTPError as e:
            assert e.code == 400
    finally:
        server.shutdown()


def test_wsgi_app_matches_search():
    from wsgiref.util import setup_testing_defaults
    from jobfeed.api import app

    def call(path, query=""):
        env = {"PATH_INFO": path, "QUERY_STRING": query}
        setup_testing_defaults(env)
        seen = {}
        body = b"".join(app(env, lambda s, h: seen.update(status=s, headers=dict(h))))
        return seen["status"], seen["headers"], body

    status, headers, body = call("/jobs", "city=bangalore&q=engineer")
    assert status.startswith("200") and headers["Content-Type"].startswith("application/json")
    assert json.loads(body) == search(JOBS, city="bangalore", role_contains="engineer")
    assert call("/api/index", "city=Pune")[0].startswith("200")
    assert call("/jobs", "fresher_only=maybe")[0].startswith("400")
    assert call("/nope")[0].startswith("404")
    assert json.loads(call("/health")[2]) == {"ok": True}
    status, headers, body = call("/")
    assert status.startswith("200") and headers["Content-Type"].startswith("text/html") and b"/jobs" in body
