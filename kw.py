import xml.etree.ElementTree as ET
from collections import Counter
r=ET.parse("pytest_report.xml").getroot()
ks=("gold","export","llm","lms","mcp","mcs","audit","provider")
c=Counter(k for t in r.iter("testcase") for k in ks if k in t.attrib.get("classname","").lower())
print(dict(c))
