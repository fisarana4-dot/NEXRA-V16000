import json,os,time,tempfile
P=os.path.join(tempfile.gettempdir(),"nexra_reddit_cache.json")
def load():
 try: return json.load(open(P))
 except Exception: return {}
def save(d):
 json.dump(d,open(P,"w"))
def get_cached(k,ttl=1800,allow_stale=False):
 d=load().get(k) or {};n=time.time()
 if d.get("cd",0)>n and allow_stale: return d.get("items")
 if d.get("items") and n-d.get("ts",0)<ttl: return d["items"]
def set_cached(k,items):
 d=load();d[k]={"ts":time.time(),"cd":0,"items":items};save(d)
def mark_429(k,wait=900):
 d=load();x=d.get(k) or {};x["cd"]=time.time()+wait;d[k]=x;save(d)
