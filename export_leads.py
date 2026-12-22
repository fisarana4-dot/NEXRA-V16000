import csv, json
d=json.load(open('verified_leads.json'))[:500]
f=open('leads_500.csv','w',newline='')
w=csv.writer(f); w.writerow(['email','hash'])
[w.writerow([x.get('email',''),x.get('hash','')]) for x in d]
f.close()
