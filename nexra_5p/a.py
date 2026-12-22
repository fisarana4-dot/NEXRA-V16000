import csv,datetime as D,hashlib as H
r=list(csv.DictReader(open("branches/seed.csv")))
h=H.sha256(str([x["id"] for x in r]).encode()).hexdigest()[:12]
t=D.datetime.now(D.timezone.utc).isoformat()
open("audit/log.txt","a").write(f"{t} {h}\n")
