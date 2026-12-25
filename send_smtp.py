import os,smtplib,sqlite3,sys,time
SEND="--send" in sys.argv
u=os.environ.get("SMTP_USER","")
pw=os.environ.get("SMTP_PASS","")
if SEND and(not u or not pw):sys.exit(1)
db=sqlite3.connect("nexra_v16000.db",timeout=10)
Q="SELECT id,email FROM leads WHERE tenant_id=? "
Q+="AND verification_status=? LIMIT 5"
rows=db.execute(Q,("default","verified")).fetchall()
print("dry" if not SEND else "live",len(rows))
def smtp_ready():
 return bool(os.environ.get("SMTP_USER") and os.environ.get("SMTP_PASS"))
if __name__=="__main__":print("ready:",smtp_ready())
