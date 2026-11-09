from pathlib import Path
from lxml import etree
import html, re

root=Path(r"C:\Users\USER\Documents\ChatGPT\proj\output\individual_contributions_focused_review")
out=Path(r"C:\Users\USER\Documents\ChatGPT\proj\tmp\diagram_descriptions\drawio_labels.txt")
lines=[]
for folder in sorted(p for p in root.iterdir() if p.is_dir() and p.name[:2].isdigit()):
    lines.append(f"\n{'='*80}\n{folder.name}\n")
    for f in sorted(folder.glob('[0-9][0-9]_*.drawio')):
        if f.name.startswith('00_'): continue
        lines.append(f"\n--- {f.name} ---")
        doc=etree.parse(str(f))
        vals=[]
        for cell in doc.xpath('//mxCell[@value]'):
            v=cell.get('value','')
            v=html.unescape(re.sub(r'<[^>]+>',' ',v))
            v=' '.join(v.split())
            if v and v not in vals:
                vals.append(v)
        lines.extend(vals)
out.write_text('\n'.join(lines),encoding='utf-8')
print(out)
