import csv
def sc(x):
    if x["dup"]=="yes" or x["mx"] in ("DROP","NO_MX","NO_MAIL"): return "DROP"
    if x["mx"]=="RETRY": return "HOLD_RETRY"
    return "REVIEW_ROLE" if x.get("role_addr")=="yes" else "SEND_READY"
rows=list(csv.DictReader(open("mx_leads.csv"))); [x.update(score=sc(x)) for x in rows]
w=csv.DictWriter(open("scored_leads.csv","w",newline=""),rows[0].keys()); w.writeheader(); w.writerows(rows)
