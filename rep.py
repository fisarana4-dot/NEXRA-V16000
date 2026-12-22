import csv,collections as c
R=list(csv.reader(open("data/leads_master.csv")))[1:]
print(dict(c.Counter(r[5] for r in R)))
for r in R:print(r[0],"|",r[5],"|",r[6] or "NO EMAIL","|",r[10])
