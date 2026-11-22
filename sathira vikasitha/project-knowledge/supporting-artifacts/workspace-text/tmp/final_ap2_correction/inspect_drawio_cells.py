import html
import re
import sys
import xml.etree.ElementTree as ET

path, page_no = sys.argv[1], int(sys.argv[2])
root = ET.parse(path).getroot()
diagram = root.findall("diagram")[page_no - 1]
print("PAGE", page_no, diagram.get("name"))
for cell in diagram.iter("mxCell"):
    value = html.unescape(cell.get("value", ""))
    plain = re.sub(r"<br\s*/?>", " | ", value, flags=re.I)
    plain = re.sub(r"<[^>]+>", "", plain).strip()
    geom = cell.find("mxGeometry")
    xywh = ""
    if geom is not None:
        xywh = f"x={geom.get('x')} y={geom.get('y')} w={geom.get('width')} h={geom.get('height')}"
    if plain or cell.get("vertex") == "1" or cell.get("edge") == "1":
        link = ""
        if cell.get("edge") == "1":
            link = f" edge {cell.get('source')}->{cell.get('target')}"
        print(cell.get("id"), "parent=" + str(cell.get("parent")), xywh + link, "::", plain)
