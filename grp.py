import xml.etree.ElementTree as ET
from collections import Counter
r=ET.parse("pytest_report.xml").getroot()
c=Counter(t.attrib.get("file","").split("/")[1] if "/" in t.attrib.get("file","") else "root" for t in r.iter("testcase"))
for k,v in c.most_common(15): print(k,v)
