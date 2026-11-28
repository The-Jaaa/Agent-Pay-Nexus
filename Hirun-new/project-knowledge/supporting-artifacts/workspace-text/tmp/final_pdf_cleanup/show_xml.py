from docx import Document
from lxml import etree

p = r"C:\Users\USER\Documents\ChatGPT\proj\output\AgentPay_Nexus_Interim_Report_With_UML\AgentPay_Nexus_Interim_Report_With_UML.docx"
d = Document(p)
for idx in [120, 214, 277, 303, 308, 460, 461, 462, 464]:
    para = d.paragraphs[idx]
    print("IDX", idx, repr(para.text), "RUNS", [r.text for r in para.runs])
    if idx == 120:
        print(etree.tostring(para._p, pretty_print=True, encoding="unicode"))
