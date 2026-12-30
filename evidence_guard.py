import hashlib
import sqlite3
def verify(db="nexra_evidence.db"):
 c=sqlite3.connect(db)
 rows=c.execute("SELECT id,data,hash FROM evidence").fetchall()
 bad=[i for i,d,h in rows if hashlib.sha256(d.encode()).hexdigest()!=h]
 c.close()
 return {"total":len(rows),"verified":len(rows)-len(bad),"mismatches":bad}
if __name__=="__main__": print(verify())
