from docx import Document

path = r"C:\Users\USER\Documents\ChatGPT\proj\output\AgentPay_Nexus_AP2_Corrected_Final\report\AgentPay_Nexus_Interim_Report_AP2_Corrected.docx"
doc = Document(path)
for i, p in enumerate(doc.paragraphs):
    t = p.text.strip()
    if "Figure C." in t or t in {"Appendix C", "Individual UML and ER Diagrams"}:
        print(i, p.style.name, bool(p._p.xpath('.//w:drawing')), repr(t))
print("paragraphs", len(doc.paragraphs), "inline_shapes", len(doc.inline_shapes))
