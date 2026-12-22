import json,csv
f=open("data/leads_master.csv","w",newline="");w=csv.writer(f)
w.writerow(["company","domain","website","mx_count","http","status",
"contact_email","email_source_url","verified_date","role","next_action"])
for r in json.load(open("leads.json")):
 w.writerow([r["company"],r["domain"],r["website"],"","","AMBER","","","","","call first"])
f.close()
