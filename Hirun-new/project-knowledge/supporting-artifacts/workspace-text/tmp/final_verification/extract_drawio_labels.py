import html
import re
import sys
import xml.etree.ElementTree as ET

for path in sys.argv[1:]:
    print(f"\nFILE {path}")
    root = ET.parse(path).getroot()
    for cell in root.iter("mxCell"):
        value = html.unescape(cell.get("value", ""))
        plain = re.sub(r"<br\s*/?>", " | ", value, flags=re.I)
        plain = re.sub(r"<[^>]+>", "", plain)
        if any(term.lower() in plain.lower() for term in ("CheckoutMandate", "PaymentMandate", "approved mandate", "signed checkout")):
            print(cell.get("id"), plain)
