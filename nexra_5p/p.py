import hashlib,json
p={"r":"nexra","n":[],"e":[]}
h=hashlib.sha256(str(p).encode()).hexdigest()[:12]
open("s.json","w").write(h)
print("OK",h)
