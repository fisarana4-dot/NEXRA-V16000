import csv
w=csv.writer(open("data/dir_leads.csv","w",newline=""))
w.writerow(["company","city","dir_email","date","status","verified"])
for l in open("data/dir_raw.txt"):
    p=l.strip().split("|")
    w.writerow(p+["2026-12-16","AMBER","NO"])
