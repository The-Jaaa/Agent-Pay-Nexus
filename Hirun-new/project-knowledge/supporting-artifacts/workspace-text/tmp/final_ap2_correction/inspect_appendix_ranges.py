from docx import Document

path = r"C:\Users\USER\Documents\ChatGPT\proj\output\AgentPay_Nexus_AP2_Corrected_Final\report\AgentPay_Nexus_Interim_Report_AP2_Corrected.docx"
doc = Document(path)
for i in range(458, 509):
    p = doc.paragraphs[i]
    print(i, p.style.name, "drawing=" + str(bool(p._p.xpath('.//w:drawing'))), repr(p.text.strip()))
