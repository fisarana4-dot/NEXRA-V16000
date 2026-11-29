import hashlib,sqlite3,uuid
class Store:
 def __init__(self):
  self.c=sqlite3.connect(":memory:")
  self.c.execute("CREATE TABLE t(k TEXT,d TEXT,u INT)")
 def d(self,a,b): return hashlib.sha256(f"{a}:{b}".encode()).hexdigest()
 def issue(self,a,b=""): k=str(uuid.uuid4()); self.c.execute("INSERT INTO t VALUES(?,?,0)",(k,self.d(a,b))); return k
 def use(self,k,a,b=""): r=self.c.execute("UPDATE t SET u=1 WHERE k=? AND d=? AND u=0",(k,self.d(a,b))); return r.rowcount==1
