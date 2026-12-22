import json,datetime
j=json.load(open("data/render_jobs/jobs.json"))
t=datetime.datetime.now(datetime.timezone.utc).isoformat()
for x in j: print(x["id"],x["hash"],"queued",t)
