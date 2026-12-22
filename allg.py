import xml.etree.ElementTree as ET
from collections import Counter
r=ET.parse("pytest_report.xml").getroot()
c=Counter(t.attrib.get("classname","").split(".")[1] if "." in t.attrib.get("classname","") else "other" for t in r.iter("testcase"))
for k,v in c.most_common()[12:]: print(k,v)
print("REST:", sum(v for k,v in c.most_common()[12:]))
