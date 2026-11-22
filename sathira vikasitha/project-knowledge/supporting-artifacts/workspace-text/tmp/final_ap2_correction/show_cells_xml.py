import sys
import xml.etree.ElementTree as ET

path = sys.argv[1]
page_no = int(sys.argv[2])
ids = set(sys.argv[3:])
diagram = ET.parse(path).getroot().findall("diagram")[page_no - 1]
for cell in diagram.iter("mxCell"):
    if cell.get("id") in ids:
        print(ET.tostring(cell, encoding="unicode"))
