import json,os,shutil
P="out/email_queue.json";q=json.load(open(P))
FOOD=("food","rice","spice","fruit","meat","grocery")
shutil.copy(P,P+".bak")
shutil.copy(P,P+".bak")
for x in q: x.update({"status":"BLOCKED","reason":"non_food"}) if x.get("status")!="BLOCKED" and not any(w in x.get("service","").lower() for w in FOOD) else None
json.dump(q,open(P+".tmp","w"),indent=2);os.replace(P+".tmp",P)
