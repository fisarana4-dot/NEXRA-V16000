import json;d=json.load(open("trending.json"));[print(r["url"]) for r in d["results"][:5]]
