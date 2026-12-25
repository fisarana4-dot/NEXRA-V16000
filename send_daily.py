import os,sqlite3,sys
T="default";C="v1"
SEND="--send" in sys.argv
db=sqlite3.connect("nexra_v16000.db",timeout=10)
Q="SELECT id,company_name,email FROM leads "
Q+="WHERE tenant_id=? AND email IS NOT NULL "
Q+="AND email NOT IN(SELECT email FROM "
Q+="suppressions WHERE tenant_id=?) LIMIT 5"
rows=db.execute(Q,(T,T)).fetchall()
print("mode:","LIVE" if SEND else "DRY-RUN")
print("ready:",len(rows))
for i,n,e in rows:
 if not SEND:
  print("DRY:",i,n,e);continue
 print("PENDING_SMTP:",i,e)
db.close()
