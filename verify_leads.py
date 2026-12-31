import re, dns.exception, dns.resolver
R = dns.resolver.Resolver(configure=False)
R.nameservers = ["8.8.8.8", "1.1.1.1"]
PAT = re.compile(r"[\w.%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", re.ASCII)
def check_email(e):
    e = e.strip()
    if not PAT.fullmatch(e): return "Invalid Syntax"
    try: recs = R.resolve(e.split("@")[1], "MX", lifetime=5)
    except dns.resolver.NXDOMAIN: return "Dead Domain"
    except (dns.exception.Timeout, dns.resolver.NoNameservers): return "Unknown"
    if all(r.exchange.to_text() == "." for r in recs): return "Rejects Email"
    return "Domain OK"
if __name__=="__main__": print(check_email("info@google.com"))
import csv, hashlib
def run_csv(inp, out):
    rows = []
    with open(inp, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            em = (r.get("email") or "").strip()
            st = check_email(em)
            h = hashlib.sha256(em.lower().encode()).hexdigest()[:16]
            r["status"], r["hash16"] = st, h
            rows.append(r)
    rows = dedup_rows(rows)
    fn = list(rows[0].keys()) if rows else ["email","status","hash16"]
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fn)
        w.writeheader(); w.writerows(rows)
ROLE_PREFIXES = ("info","sales","admin","support","contact","noreply")
def is_role_email(e):
    e=e.strip().lower(); return "@" in e and e.split("@")[0] in ROLE_PREFIXES
def dedup_rows(rows):
    seen, out = set(), []
    for r in rows:
        k = (r.get("email") or "").strip().lower()
        r["dup"] = "yes" if k in seen else "no"; seen.add(k)
        r["role_addr"] = "yes" if is_role_email(k) else "no"; out.append(r)
    return out
