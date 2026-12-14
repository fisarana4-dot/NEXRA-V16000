from app.sourcing import fetch_page as m
class R:
    status_code = 200; url = "https://x.test/p"
    headers = {"a": "b"}; text = "<html>hi</html>"
def test_fetch_returns_evidence_fields(monkeypatch):
    monkeypatch.setattr(m.httpx, "get", lambda url, **kw: R())
    e = m.fetch_page("https://x.test")
    assert (e["status"], e["url"]) == (200, R.url)
    assert e["verdict"] == "INCOMPLETE" and len(e["sha256"]) == 64
