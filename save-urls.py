import json;d=json.load(open("trending.json"));open("trending-urls.txt","w").write("\n".join(r["url"] for r in d["results"][:10]))
