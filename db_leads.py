import csv, sqlite3, sys
def conn(p="leads.db"):
    c=sqlite3.connect(p)
    c.execute("CREATE TABLE IF NOT EXISTS suppression(email TEXT PRIMARY KEY,reason TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS outbox(hash16 TEXT PRIMARY KEY,email TEXT,state TEXT)")
    return c
def suppress(c,email,reason):
    e=email.strip().lower()
    c.execute("INSERT OR REPLACE INTO suppression VALUES(?,?)",(e,reason)); c.commit()
def load_csv(p,csv_p="mx_leads.csv"):
    c=conn(p); rows=list(csv.DictReader(open(csv_p)))
    for r in rows:
        e=r["email"].strip().lower(); h=r["hash16"]
        blk=c.execute("SELECT 1 FROM suppression WHERE email=?",(e,)).fetchone()
        st="SUPPRESSED" if blk else ("QUEUED" if r.get("mx")=="MX_OK" else "SKIP")
        c.execute("INSERT OR IGNORE INTO outbox VALUES(?,?,?)",(h,e,st))
    c.commit()
if __name__=="__main__":
    if sys.argv[1]=="load": load_csv("leads.db",sys.argv[2])
