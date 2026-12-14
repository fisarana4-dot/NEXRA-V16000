import os,json,urllib.request
class GeminiProvider:
 def __init__(s):s.key=os.getenv("GEMINI_API_KEY");s.model="gemini-3.6-flash"
 def generate(s,p):
  f=os.path.dirname(__file__)+"/../../config/ai_system_prompt.txt"
  sp={"parts":[{"text":open(f).read()}]}
  if not s.key: raise RuntimeError("GEMINI_API_KEY is not set")
  u="https://generativelanguage.googleapis.com/v1beta/models/"+s.model+":generateContent"
  d=json.dumps({"systemInstruction":sp,"contents":[{"parts":[{"text":p}]}]}).encode()
  r=urllib.request.Request(u,data=d,headers={"x-goog-api-key":s.key,"Content-Type":"application/json"})
  with urllib.request.urlopen(r,timeout=30)as x:return json.load(x)
gemini_provider=GeminiProvider()
