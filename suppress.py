import sqlite3,sys
db=sqlite3.connect("nexra_v16000.db")
Q="INSERT OR REPLACE INTO suppressions "
Q+="VALUES(?,?,?)"
e=sys.argv[1].strip().lower()
with db:
 db.execute(Q,("default",e,sys.argv[2]))
