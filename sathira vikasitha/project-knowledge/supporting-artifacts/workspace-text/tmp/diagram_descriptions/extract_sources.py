from pathlib import Path
from docx import Document
import pdfplumber

out=Path(r"C:\Users\USER\Documents\ChatGPT\proj\tmp\diagram_descriptions")
out.mkdir(parents=True,exist_ok=True)

docx=Path(r"C:\Users\USER\Downloads\AgentPay_Nexus_Interim_Report_UI_Colour.docx")
doc=Document(docx)
lines=[]
for i,p in enumerate(doc.paragraphs):
    t=p.text.strip()
    if t:
        lines.append(f"P{i}: {t}")
for ti,table in enumerate(doc.tables):
    lines.append(f"TABLE {ti}")
    for row in table.rows:
        lines.append(" | ".join(cell.text.replace('\n',' / ').strip() for cell in row.cells))
(out/'report_text.txt').write_text('\n'.join(lines),encoding='utf-8')

proposal=Path(r"C:\Users\USER\Desktop\30_AgentOps_Final Proposal.pdf")
with pdfplumber.open(proposal) as pdf:
    text=[]
    for i,p in enumerate(pdf.pages,1):
        text.append(f"\n===== PAGE {i} =====\n")
        text.append(p.extract_text() or '')
(out/'proposal_text.txt').write_text('\n'.join(text),encoding='utf-8')
print(out/'report_text.txt')
print(out/'proposal_text.txt')
