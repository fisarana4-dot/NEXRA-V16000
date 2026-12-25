import csv,sqlite3
T="default";S="unverified"
P="auto/research/candidates.csv"
Q="INSERT OR IGNORE INTO leads("
Q+="tenant_id,company_name,email,"
Q+="lead_score,sector,verification_status)"
Q+=" VALUES(?,?,?,?,?,?)"
db=sqlite3.connect("nexra_v16000.db")
a=b=0
f=open(P,newline="",encoding="utf-8-sig")
rows=list(csv.reader(f))[1:];f.close()
for r in rows:
 r=[x.strip() for x in r]
 if len(r) not in(4,5)or not r[0]:b+=1;continue
 try:sc=int(float(r[2]))
 except Exception:b+=1;continue
 st=r[4] if len(r)==5 and r[4] else S
 v=(T,r[0],r[1]or None,sc,r[3]or"general",st)
 a+=db.execute(Q,v).rowcount
db.commit();print("added:",a,"bad:",b)
