import csv,hashlib as H
r=list(csv.DictReader(open("branches/seed.csv")))
p={"r":"nexra","n":[x["id"] for x in r],"e":len(r)}
h=H.sha256(str(p).encode()).hexdigest()[:12]
open("s.json","w").write(h);print("SAVED",h)
