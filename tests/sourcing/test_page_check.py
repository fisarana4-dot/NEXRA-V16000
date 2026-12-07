from app.sourcing.page_check import classify_page
OK_HTML = "<html><head><title>Dell Precision 5470</title></head><body>" + "x" * 3000 + "</body></html>"
def test_ok_page(): assert classify_page(200, {}, OK_HTML) == "OK"
def test_cloudflare_blocked(): assert classify_page(403, {"cf-mitigated": "challenge"}, "<html><title>Just a moment...</title></html>") == "BLOCKED"
def test_404_not_found(): assert classify_page(404, {}, "<html><body>Page not found</body></html>") == "NOT_FOUND"
def test_truncated_incomplete(): assert classify_page(200, {}, "<html><head><title>Dell</title></head><body>abc") == "INCOMPLETE"
