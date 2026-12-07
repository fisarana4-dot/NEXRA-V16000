def classify_page(status, headers, html):
    h = {k.lower(): str(v).lower() for k, v in (headers or {}).items()}
    t = (html or "").lower()
    strong = ("just a moment", "cf-chl", "g-recaptcha", "hcaptcha", "attention required")
    if status in (403, 429, 503) or h.get("cf-mitigated") == "challenge" or any(m in t for m in strong) or ("captcha" in t and len(t) < 2500): return "BLOCKED"
    if status in (404, 410): return "NOT_FOUND"
    if status != 200: return "INCOMPLETE"
    if "</html>" not in t or len(t) < 2000: return "INCOMPLETE"
    return "OK"
