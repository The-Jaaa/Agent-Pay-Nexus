from pathlib import Path
from docx import Document
from pypdf import PdfReader
import re, json, hashlib

docx_path = Path(r"C:\Users\USER\Downloads\AgentPay_Nexus_Interim_Report_Guideline_Corrected (1).docx")
pdf_path = Path(r"C:\Users\USER\Downloads\AgentPay_Nexus_Interim_Report_Guideline_Corrected (2) (2).pdf")
doc = Document(docx_path)

print("DOCX_SHA256", hashlib.sha256(docx_path.read_bytes()).hexdigest())
print("PDF_SHA256", hashlib.sha256(pdf_path.read_bytes()).hexdigest())
print("PDF_PAGES", len(PdfReader(str(pdf_path)).pages))
print("PARAGRAPHS", len(doc.paragraphs), "TABLES", len(doc.tables), "SECTIONS", len(doc.sections))

targets = [
    r"^Abstract$", r"^1\.5\b", r"^3\.2\b", r"^4\.", r"^5\.6\b",
    r"^6\.", r"^7\.[235]\b", r"^Appendix D\b", r"^D\."
]
for i,p in enumerate(doc.paragraphs):
    t = p.text.strip()
    if any(re.search(pat,t) for pat in targets):
        print(f"\n### P{i} style={p.style.name!r} {t}")
        for j in range(i+1, min(i+12, len(doc.paragraphs))):
            q=doc.paragraphs[j]
            if q.style.name.startswith('Heading') and j>i+1:
                break
            print(f"P{j} [{q.style.name}] {q.text}")

for ti, table in enumerate(doc.tables):
    rows = [[cell.text.replace('\n',' | ') for cell in row.cells] for row in table.rows]
    joined=' '.join(' '.join(r) for r in rows)
    if 'Interface prototype coverage' in joined or 'Current project status' in joined or ti in [3,4,5,6,7,8]:
        print(f"\n### TABLE {ti} {len(table.rows)}x{len(table.columns)}")
        for r in rows:
            print(' || '.join(r))

