import json
j=json.load(open("data/render_jobs/jobs.json"))
p=[{"id":x["id"],"hash":x["hash"],"lut":"cine_dark_v1","fps":30} for x in j]
open("data/render_jobs/lut_plan.json","w").write(json.dumps(p,indent=2))
