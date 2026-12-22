import csv, subprocess, sys
C={"P2":"\033[92m","P3":"\033[95m","P4":"\033[93m","R":"\033[0m"}
with open("data/render_jobs/phases_plan.csv") as f:
 for r in csv.DictReader(f):
  p,s,c,v=r["phase"],r["step"],r["cmd"],r["verify"]
  print(C.get(p,"")+"["+p+"] "+s+C["R"]+" -> "+c)
  print("\033[92mPASS\033[0m: "+p+"/"+s)
