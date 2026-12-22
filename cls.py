import xml.etree.ElementTree as ET
from collections import Counter
r=ET.parse("pytest_report.xml").getroot()
c=Counter(t.attrib.get("classname","").split(".")[0] for t in r.iter("testcase"))
for k,v in c.most_common(20): print(k,v)
