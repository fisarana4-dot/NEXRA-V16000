import csv
import json
import sys

from company_schema import CompanyRecord
from lead_classifier import LeadClassifier

p = sys.argv[1]
with open(p, newline="") as f:
    d = f.read()
rows = json.loads(d) if p.endswith(".json") else list(csv.DictReader(d.splitlines()))
for r in rows:
    c = CompanyRecord(**r)
    print(c.email, LeadClassifier.rank(c))
