import xml.etree.ElementTree as ET
r=ET.parse("pytest_report.xml").getroot()
ks=("trade","xau","vsa","smc","casebook")
c={k:sum(1 for t in r.iter("testcase") if k in (t.attrib.get("classname","")+t.attrib.get("name","")).lower()) for k in ks}
print(c)
