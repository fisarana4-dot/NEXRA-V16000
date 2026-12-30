import csv, os, re

d = os.path.expanduser("~/NEXRA-V16000/data/")
out = {"READY": [], "REVIEW": [], "QUARANTINE": []}
seen = set()

with open(d + "raw_leads.csv", encoding="utf-8-sig", errors="replace", newline="") as f:
    rd = csv.DictReader(f)
    fields = rd.fieldnames + ["Score_100", "Bucket"]
    for r in rd:
        v = lambda k: (r.get(k) or "").strip()
        email, phone = v("Email").lower(), v("Phone")
        e = bool(re.fullmatch(r"[^@\s,;]+@[^@\s,;]+\.[a-z]{2,}", email))
        num = re.sub(r"\D", "", phone)
        p = bool(re.fullmatch(r"[\d+\-() .]+", phone)) and 8 <= len(num) <= 15
        score = (20 * bool(v("Company")) + 10 * bool(v("Contact Person"))
                 + 30 * e + 20 * p + 10 * bool(v("Country"))
                 + 10 * bool(v("Service")))
        keys = {k for k, ok in ((email, e), (num, p)) if ok}
        status = (v("Status") + " " + v("Email Status")).lower()
        if keys & seen or not keys or re.search("bounce|unsub", status):
            bucket = "QUARANTINE"
        elif e and v("Company") and score >= 80:
            bucket = "READY"
        else:
            bucket = "REVIEW"
        seen |= keys
        r.update(Score_100=score, Bucket=bucket)
        out[bucket].append(r)

for bucket, rows in out.items():
    with open(d + bucket + ".csv", "w", encoding="utf-8", newline="") as g:
        w = csv.DictWriter(g, fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(bucket, len(rows))
