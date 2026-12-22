import csv,hashlib,json
rows=list(csv.DictReader(open("data/leads_batches/ads_ready.csv")))
jobs=[{"id":i+1,"copy":r["ad_copy"],"hash":r["sha256_hash"],"engine":"remote_3d"} for i,r in enumerate(rows)]
open("data/render_jobs/jobs.json","w").write(json.dumps(jobs,indent=2))
print("JOBS:",len(jobs))
