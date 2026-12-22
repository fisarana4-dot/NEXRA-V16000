import json,subprocess,urllib.request as u,urllib.error as e
H={"User-Agent":"Mozilla/5.0"}
def mx(d):
 try:o=subprocess.check_output(["nslookup","-type=mx",d],text=True,timeout=10)
 except Exception:return 0
 return o.lower().count("mail exchanger")
def web(s):
 try:return u.urlopen(u.Request(s,headers=H),timeout=10).status
 except e.HTTPError as x:return x.code
 except Exception:return 0
for r in json.load(open("leads.json")):
 m=mx(r["domain"]);w=web(r["website"])
 print(r["company"],m,w,"PASS" if m and w==200 else "REVIEW")
