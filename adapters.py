import json, os, urllib.request
def local_rule(t,p): return "NEXRA_PONG" if p.strip().lower()=="ping" else None
def gemini_free(p):
 k=os.getenv("GEMINI_API_KEY","").strip(); u=f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={k}" if k else ""
 if not u: return None
 pay=json.dumps({"contents":[{"parts":[{"text":p}]}]}).encode()
 try:
  req=urllib.request.Request(u,data=pay,headers={"Content-Type":"application/json"})
  with urllib.request.urlopen(req,timeout=15) as r: return json.loads(r.read())["candidates"][0]["content"]["parts"][0]["text"]
 except Exception: return None
def fetch_reply(t,p): r=local_rule(t,p); return (r,"local_rule") if r else ((gemini_free(p),"gemini_free") if os.getenv("GEMINI_API_KEY","").strip() else (None,"offline"))
