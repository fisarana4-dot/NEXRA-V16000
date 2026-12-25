import re,sqlite3,sys
db=sqlite3.connect("nexra_v16000.db")
T=sys.argv[1] if len(sys.argv)>1 else "default"
R=re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
Q="SELECT id,email FROM leads WHERE tenant_id=?"
rows=db.execute(Q,(T,)).fetchall()
ok=bad=0
for i,e in rows:
 if e and R.match(e.strip()):ok+=1
 else:bad+=1;print("BAD:",i,e)
print("ok:",ok,"bad:",bad)
