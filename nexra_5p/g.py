import csv
r=list(csv.DictReader(open("branches/seed.csv")))
p={"r":"nexra","n":[x["id"] for x in r],"e":len(r)}
print("LOADED",p)
import hashlib
h=hashlib.sha256(str(p).encode()).hexdigest()[:12]
s=open("s.json").read().strip()
print("MATCH" if h==s else "DIFF",h,s)
