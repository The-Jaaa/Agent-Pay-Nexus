from docx import Document
from docx.oxml.ns import qn

path = r"C:\Users\USER\Documents\ChatGPT\proj\output\AgentPay_Nexus_AP2_Corrected_Final\report\AgentPay_Nexus_Interim_Report_AP2_Corrected.docx"
doc = Document(path)

targets = ["4.3 Normal purchase journey", "7.3 Design findings and limitations", "[6] Google Agentic Commerce"]
captions = {"C.1", "C.3", "C.4", "C.5", "C.8", "C.9", "C.10", "C.11", "C.13", "C.14", "C.15"}

for i, p in enumerate(doc.paragraphs):
    t = p.text.strip()
    if any(t.startswith(x) for x in targets) or any(t.startswith(f"Figure {c}:") for c in captions):
        print(f"P{i} [{p.style.name}] {t}")
        for j in range(max(0, i-3), min(len(doc.paragraphs), i+4)):
            q = doc.paragraphs[j]
            if j != i:
                drawing = bool(q._p.xpath('.//w:drawing'))
                print(f"  P{j} drawing={drawing} [{q.style.name}] {q.text.strip()}")
        print("---")

print("APPENDIX C TARGETS")
for i, p in enumerate(doc.paragraphs):
    if i < 360:
        continue
    t = p.text.strip()
    if any(f"Figure {c}:" in t for c in captions):
        print(f"P{i} [{p.style.name}] {t}")
        for j in range(max(0, i-3), i):
            q = doc.paragraphs[j]
            print(f"  P{j} drawing={bool(q._p.xpath('.//w:drawing'))} [{q.style.name}] {q.text.strip()}")
