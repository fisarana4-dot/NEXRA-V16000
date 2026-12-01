import hashlib,json,time,uuid
class EvidenceEngine:
 def __init__(self,d): self.d=d
 def gen(self):
  c=json.dumps(self.d,sort_keys=True)
  h=hashlib.sha256(c.encode()).hexdigest()
  return {"status":"VALIDATED","hash":h}
 def save(self):
  r=self.gen()
  open("audit_log.json","a").write(str(r)+"\n")
  return r
