from docx import Document

p = r"C:\Users\USER\Documents\ChatGPT\proj\output\AgentPay_Nexus_Interim_Report_With_UML\AgentPay_Nexus_Interim_Report_With_UML.docx"
d = Document(p)
terms = ("reserved", "diagram space", "empty frame", "insert the final", "appendix c", "missing diagram", "placeholder")

print("PARAGRAPHS")
for i, para in enumerate(d.paragraphs):
    text = para.text.strip()
    if any(term in text.lower() for term in terms):
        print(i, repr(text), "STYLE=", para.style.name)

print("TABLE CELLS")
for ti, table in enumerate(d.tables):
    for ri, row in enumerate(table.rows):
        for ci, cell in enumerate(row.cells):
            text = " | ".join(p.text.strip() for p in cell.paragraphs if p.text.strip())
            if any(term in text.lower() for term in terms):
                print(ti, ri, ci, repr(text))

print("TARGET SECTIONS")
for i, para in enumerate(d.paragraphs):
    text = para.text.strip()
    if text.startswith(("1.6", "5.1", "5.5", "5.7", "7.1")):
        print("TARGET", i, repr(text), para.style.name)
        for j in range(i, min(i + 8, len(d.paragraphs))):
            print(" ", j, repr(d.paragraphs[j].text), d.paragraphs[j].style.name)

for ti, table in enumerate(d.tables):
    joined = " ".join(cell.text for row in table.rows for cell in row.cells)
    if "Table 7.1" in joined or "UML" in joined or "diagram" in joined.lower():
        print("TABLE", ti)
        for ri, row in enumerate(table.rows):
            print(" ", ri, [cell.text for cell in row.cells])
