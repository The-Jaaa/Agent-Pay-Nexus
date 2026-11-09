import html
import re
import sys
import xml.etree.ElementTree as ET

for path in sys.argv[1:]:
    print(f"\nFILE {path}")
    root = ET.parse(path).getroot()
    for i, diagram in enumerate(root.findall("diagram"), 1):
        print(f"\nPAGE {i}: {diagram.get('name')}")
        for cell in diagram.iter("mxCell"):
            value = html.unescape(cell.get("value", ""))
            plain = re.sub(r"<br\s*/?>", " | ", value, flags=re.I)
            plain = re.sub(r"<[^>]+>", "", plain).strip()
            if plain:
                print(f"{cell.get('id')}: {plain}")
