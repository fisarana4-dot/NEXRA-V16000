import hashlib
brands=["Duniya Traders","NEXRA"]
hooks=["Verified buyers","Zero-fluff audit"]
for b in brands:
 for h in hooks:
  t=f"{b}: {h}"
  print(t,"|",hashlib.sha256(t.encode()).hexdigest()[:12])
