import json
j=json.load(open("data/render_jobs/jobs.json"))
m=[{"id":x["id"],"hash":x["hash"],"cuts":["0-3s","3-7s","7-10s"]} for x in j]
open("data/render_jobs/edit_markers.json","w").write(json.dumps(m,indent=2))
