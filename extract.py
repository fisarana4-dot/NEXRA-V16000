import json;d=json.load(open("trending.json"));[print(r["title"]) for r in d["results"][:5]]
