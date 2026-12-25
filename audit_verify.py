import hashlib
p="audit/log.txt";h="0"
for x in open(p,encoding="utf-8"):
 s=x.strip()
 if s:h=hashlib.sha256((h+s).encode()).hexdigest()
print("OK_LOG:",h[:16])
