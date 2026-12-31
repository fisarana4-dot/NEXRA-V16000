#!/usr/bin/env python3
"""bid_v2: add-on for bid_intel.py. Stdlib only. Never touches your existing tables."""
import csv, datetime as dt, html, os, re, sqlite3, statistics as st, subprocess, sys

os.chdir(os.path.dirname(os.path.abspath(__file__)))

SQL = """
CREATE TABLE IF NOT EXISTS tender_fields(
  tender_id INTEGER, field TEXT, value TEXT,
  confidence TEXT CHECK(confidence IN('HIGH','LOW','MISSING','MANUAL')),
  evidence TEXT, updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY(tender_id, field));
CREATE TABLE IF NOT EXISTS unit_rates(
  item TEXT, unit TEXT, rate REAL CHECK(rate>0), rate_date TEXT, source TEXT,
  UNIQUE(item, unit, rate_date, source));
"""
FIELDS = ("estimated_rs", "security_rs", "portal_type", "closing_date")
URDU = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩٫٬", "01234567890123456789.,")
MULT = {"million": 1e6, "mn": 1e6, "m": 1e6, "lakh": 1e5, "lac": 1e5, "crore": 1e7,
        "ملین": 1e6, "لاکھ": 1e5, "کروڑ": 1e7}
MONEY = re.compile(r"(rs\.?|pkr|روپے)?\s*(\d[\d,]*(?:\.\d+)?)\s*"
                   r"(million|mn|m\b|lakh|lac|crore|ملین|لاکھ|کروڑ)?\s*(/-|روپے|%)?", re.I)
DATE = re.compile(r"\b(\d{1,2})[./-](\d{1,2})[./-](20\d\d)\b")
EST_KEY = r"estimat|approx\w* cost|tender value|تخمین|تخمینی|مالیت"
SEC_KEY = r"(bid|tender) security|earnest|\bCDR\b|زر ?ضمانت|سیکیورٹی|بیعانہ"
CLOSE_KEY = r"clos|last date|submi|deadline|آخری تاریخ|جمع"

def db():
    c = sqlite3.connect("bids.db")
    c.executescript(SQL)
    return c

def read_text(path):
    ext = path.lower().rsplit(".", 1)[-1]
    if ext in ("jpg", "jpeg", "png"):
        cmd = ["tesseract", path, "stdout", "-l", "eng+urd", "--psm", "6"]
    elif ext == "pdf":
        cmd = ["pdftotext", "-layout", path, "-"]
    else:
        return open(path, encoding="utf-8-sig", errors="replace").read()
    return subprocess.run(cmd, capture_output=True, text=True, check=True).stdout

def money_near(lines, key):
    """Return (amounts, percents, evidence) on lines matching key (or the next line)."""
    for i, line in enumerate(lines):
        if not re.search(key, line, re.I):
            continue
        for s in (line, line + " " + " ".join(lines[i+1:i+2])):
            amts, pcts = [], []
            for m in MONEY.finditer(DATE.sub(" ", s)):
                cur, num, mult, suf = m.groups()
                v = float(num.replace(",", ""))
                if suf == "%":
                    pcts.append(v)
                elif mult:
                    amts.append(v * MULT[mult.lower()])
                elif cur or suf or v >= 10000:
                    if not (2000 <= v <= 2100 and not (cur or suf)):
                        amts.append(v)
            if amts or pcts:
                return amts, pcts, s.strip()[:120]
    return [], [], ""

def parse(text):
    text = text.translate(URDU)
    lines = [l for l in text.splitlines() if l.strip()]
    out = {f: (None, "MISSING", "") for f in FIELDS}
    amts, _, ev = money_near(lines, EST_KEY)
    if amts:
        out["estimated_rs"] = (round(amts[0]), "HIGH" if len(set(amts)) == 1 else "LOW", ev)
    amts, pcts, ev = money_near(lines, SEC_KEY)
    est = out["estimated_rs"][0]
    calc = round(est * pcts[0] / 100) if est and pcts and 0 < pcts[0] <= 10 else None
    amts = [a for a in amts if not est or a < est * 0.2]
    if amts:
        ok = not calc or abs(amts[0] - calc) <= calc * 0.01
        out["security_rs"] = (round(amts[0]), "HIGH" if ok else "LOW", ev)
    elif calc:
        out["security_rs"] = (calc, "LOW", f"computed {pcts[0]}% of estimate | {ev}")
    epad = re.search(r"e-?pads?\b|e-?procurement|ای ?پیڈ|ای ?پروکیورمنٹ", text, re.I)
    cdr = re.search(r"\bCDR\b|call deposit|سی ?ڈی ?آر", text, re.I)
    if epad or cdr:
        kind = "both" if epad and cdr else "epads" if epad else "cdr"
        out["portal_type"] = (kind, "HIGH" if epad else "LOW",
                              ", ".join(m.group() for m in (epad, cdr) if m))
    found = []
    for i, line in enumerate(lines):
        near = (lines[i-1] if i else "") + " " + line
        for d, m, y in DATE.findall(line):
            try:
                found.append((bool(re.search(CLOSE_KEY, near, re.I)),
                              dt.date(int(y), int(m), int(d)).isoformat(), line.strip()[:120]))
            except ValueError:
                pass
    keyed = [f for f in found if f[0]] or found
    if keyed:
        _, d, ev = max(keyed, key=lambda f: f[1])
        sure = keyed[0][0] and len({f[1] for f in keyed}) == 1
        out["closing_date"] = (d, "HIGH" if sure else "LOW", ev)
    return out

def save(c, tid, field, value, conf, ev):
    old = c.execute("SELECT confidence FROM tender_fields WHERE tender_id=? AND field=?",
                    (tid, field)).fetchone()
    rank = {"MISSING": 0, "LOW": 1, "HIGH": 2, "MANUAL": 3}
    if conf != "MANUAL" and old and rank[old[0]] > rank[conf]:
        return
    c.execute("INSERT OR REPLACE INTO tender_fields(tender_id,field,value,confidence,evidence)"
              " VALUES(?,?,?,?,?)", (tid, field, None if value is None else str(value), conf, ev))

def fields(c, tid):
    q = "SELECT field,value,confidence FROM tender_fields WHERE tender_id=?"
    return {f: (v, k) for f, v, k in c.execute(q, (tid,))}

def show(c, tid):
    got = fields(c, tid)
    for f in FIELDS:
        v, k = got.get(f, (None, "MISSING"))
        print(f"{f:13} {v or '-':>12}  [{k}]{'' if k in ('HIGH','MANUAL') else '  <- VERIFY'}")

def load_rates(c, path):
    good = bad = 0
    with open(path, encoding="utf-8-sig", newline="") as fh:
        for n, r in enumerate(csv.DictReader(fh), 2):
            try:
                row = (r["item"].strip().lower(), r["unit"].strip().lower(),
                       float(r["rate"].replace(",", "")),
                       dt.date.fromisoformat(r["rate_date"].strip()).isoformat(),
                       r["source"].strip())
                c.execute("INSERT OR REPLACE INTO unit_rates VALUES(?,?,?,?,?)", row)
                good += 1
            except Exception as e:
                bad += 1
                print(f"line {n} skipped: {e}")
    print(f"loaded {good}, skipped {bad}")

def bid(c, tid, boq, overhead=8.0, inflation=1.5):
    today = dt.date.today()
    low = med = 0.0
    warn = []
    with open(boq, encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            item, unit, qty = r["item"].strip().lower(), r["unit"].strip().lower(), float(r["qty"])
            latest = {}
            for rate, date, src in c.execute("SELECT rate,rate_date,source FROM unit_rates "
                    "WHERE lower(trim(item))=? AND lower(trim(unit))=? ORDER BY rate_date", (item, unit)):
                latest[src] = (rate, date)
            if not latest:
                sys.exit(f"STOP: no rate for '{item}' ({unit}). A bid without it would be too low.")
            adj = []
            for src, (rate, date) in latest.items():
                age = max(0, (today - dt.date.fromisoformat(date)).days)
                adj.append((rate * (1 + inflation / 100) ** (age / 30), src))
                if age > 30:
                    warn.append(f"{item}: {src} quote is {age} days old, re-confirm")
            mid = st.median(a for a, _ in adj)
            keep = [a for a, _ in adj if abs(a - mid) <= 0.25 * mid]
            warn += [f"{item}: outlier {a:,.0f} from {s} excluded" for a, s in adj
                     if abs(a - mid) > 0.25 * mid]
            if len(adj) < 3:
                warn.append(f"{item}: only {len(adj)} source(s), get 3")
            if not keep:
                sys.exit(f"STOP: quotes for '{item}' disagree too much, get a third.")
            low += qty * min(keep)
            med += qty * st.median(keep)
    if not med:
        sys.exit("STOP: BOQ is empty")
    k = 1 + overhead / 100
    price = lambda cost, m: cost * k / (1 - m)
    floor, mid_bid = price(low, .05), price(med, .10)
    est = float(fields(c, tid).get("estimated_rs", (0, 0))[0] or 0)
    rec = price(med, .12)
    if est:
        rec = max(price(med, .05), min(rec, est * 0.95))
    for name, v in (("MIN", floor), ("MEDIAN", mid_bid), ("RECOMMENDED", rec)):
        margin = (v - med * k) / v * 100
        print(f"{name:12} Rs {v:>14,.0f}  margin at median cost {margin:5.1f}%")
    if floor < med * k:
        print("NOTE: MIN loses money unless you actually get the cheapest quotes")
    if est:
        ratio = rec / est * 100
        note = ("over estimate: weak, check rates/scope" if ratio > 100 else
                "close to estimate: weak if several bidders" if ratio > 95 else
                "competitive range" if ratio >= 80 else
                "far below estimate: check BOQ for missing items")
        print(f"Win note: {ratio:.0f}% of estimate, {note} (heuristic, not a probability)")
    print("Before submitting: confirm GST/withholding, delivery, install and warranty costs.")
    for w in warn:
        print("WARN:", w)

YES = {"yes", "y", "1", "true", "verified"}
CHECKS = ["NTN", "GST/STRN (FBR)", "PRA registration", "ATL (FBR Active Taxpayer)",
          "PEC registration", "OEM authorization", "e-PADS vendor registration"]

def report(c):
    if not os.path.exists("compliance.csv"):
        with open("compliance.csv", "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["item", "status", "expiry"])
            w.writerows([[x, "PENDING", ""] for x in CHECKS])
    orders = []
    if os.path.exists("orders.csv"):
        with open("orders.csv", encoding="utf-8-sig", newline="") as fh:
            orders = [{k.strip().lower(): (v or "").strip().lower()
                       for k, v in r.items() if k} for r in csv.DictReader(fh)]
    ver = [o for o in orders if o.get("verified") in YES]
    timed = [o for o in ver if o.get("on_time")]
    pct = (f"{100 * sum(o['on_time'] in YES for o in timed) / len(timed):.0f}% "
           f"({len(timed)} orders with data)") if timed else "not recorded"
    rows = ""
    with open("compliance.csv", encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            stat, exp = r["status"].strip().upper(), (r.get("expiry") or "").strip()
            if exp and exp < dt.date.today().isoformat():
                stat = "EXPIRED"
            rows += "<tr>" + "".join(f"<td>{html.escape(x)}</td>"
                    for x in (r["item"], stat, exp or "-")) + "</tr>"
    block = f"""<!--V2-->
<style>.v2 table{{border-collapse:collapse;width:100%}}.v2 td{{border:1px solid #999;padding:4px}}
@media print{{@page{{size:A4;margin:12mm}}body{{background:#fff!important;color:#000!important;
font-size:11pt}}table{{width:100%!important}}tr,.v2{{break-inside:avoid}}button,nav{{display:none}}}}</style>
<section class="v2"><h2>Credibility &amp; Compliance</h2>
<p>Verified orders: <b>{len(ver)}</b> of {len(orders)} recorded<br>On-time delivery: <b>{pct}</b></p>
<table>{rows}</table><p>Self-declared; documents available on request. {dt.date.today()}</p></section>
<!--/V2-->"""
    page = (open("summary.html", encoding="utf-8").read() if os.path.exists("summary.html")
            else '<!doctype html><meta charset="utf-8"><body></body>')
    page = re.sub(r"<!--V2-->.*?<!--/V2-->\n?", "", page, flags=re.S)
    page = (page.replace("</body>", block + "\n</body>", 1) if "</body>" in page
            else page + block)
    open("summary.html", "w", encoding="utf-8").write(page)
    print("summary.html updated")

def main(a):
    cmd, c = a[0] if a else "", db()
    if cmd == "migrate":
        print("tables ready")
    elif cmd == "extract" and len(a) == 3:
        for f, (v, k, ev) in parse(read_text(a[2])).items():
            save(c, int(a[1]), f, v, k, ev)
        show(c, int(a[1]))
    elif cmd == "set" and len(a) == 4 and a[2] in FIELDS:
        save(c, int(a[1]), a[2], a[3], "MANUAL", "typed by user")
        show(c, int(a[1]))
    elif cmd == "rates" and len(a) == 2:
        load_rates(c, a[1])
    elif cmd == "bid" and len(a) >= 3:
        bid(c, int(a[1]), a[2], *map(float, a[3:5]))
    elif cmd == "report":
        report(c)
    else:
        print("usage: migrate | extract ID FILE | set ID FIELD VALUE | rates CSV |"
              " bid ID BOQ.csv [overhead% inflation%/month] | report")
    c.commit()

if __name__ == "__main__":
    main(sys.argv[1:])
