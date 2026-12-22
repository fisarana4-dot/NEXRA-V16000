import csv,sys
p="data/leads_master.csv";R=list(csv.reader(open(p)))
k=sys.argv[1].lower();n=0
for r in R[1:]:
 if k in r[0].lower():
  r[6],r[7],r[8],r[9],r[5]=sys.argv[2:7];n+=1
csv.writer(open(p,"w",newline="")).writerows(R);print(n,"updated")
