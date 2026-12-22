import csv
r=list(csv.DictReader(open('client_sample.csv')))
for x in r: print(x['domain'], '| Audit + SHA-256')
