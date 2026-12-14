import hashlib, time, httpx
from app.sourcing.page_check import classify_page
def fetch_page(url):
    r = httpx.get(url, timeout=10, follow_redirects=True)
    v = classify_page(r.status_code, r.headers, r.text)
    h = hashlib.sha256(r.text.encode()).hexdigest()
    return {"url": str(r.url), "status": r.status_code, "verdict": v,
            "sha256": h, "fetched_at": time.time(), "text": r.text}
