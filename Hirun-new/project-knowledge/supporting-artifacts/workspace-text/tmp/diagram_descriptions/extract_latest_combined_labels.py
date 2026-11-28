from pathlib import Path
from lxml import etree
import zlib, base64, urllib.parse, html, re

root=Path(r"C:\Users\USER\Documents\ChatGPT\proj\output\AgentPay_Nexus_AP2_Corrected_Final\editable")
out=Path(r"C:\Users\USER\Documents\ChatGPT\proj\tmp\diagram_descriptions\latest_drawio_labels.txt")

def decode_diagram(d):
    if len(d):
        return d[0]
    raw=(d.text or '').strip()
    try:
        data=base64.b64decode(raw)
        dec=zlib.decompress(data,-15).decode('utf-8')
        xml=urllib.parse.unquote(dec)
        return etree.fromstring(xml.encode())
    except Exception as e:
        raise RuntimeError(f"cannot decode {d.get('name')}: {e}")

lines=[]
for f in sorted(root.glob('*.drawio')):
    lines.append(f"\n{'='*90}\n{f.name}\n")
    doc=etree.parse(str(f))
    for idx,d in enumerate(doc.xpath('//diagram'),1):
        page=decode_diagram(d)
        lines.append(f"\n--- PAGE {idx} {d.get('name','')} ---")
        vals=[]
        for cell in page.xpath('.//mxCell[@value]'):
            v=html.unescape(re.sub(r'<[^>]+>',' ',cell.get('value','')))
            v=' '.join(v.split())
            if v and v not in vals: vals.append(v)
        lines.extend(vals)
out.write_text('\n'.join(lines),encoding='utf-8')
print(out)
