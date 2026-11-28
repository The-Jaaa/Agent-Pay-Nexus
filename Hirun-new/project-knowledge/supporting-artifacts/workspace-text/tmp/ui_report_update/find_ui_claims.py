from pathlib import Path
from docx import Document
import re
p=Path(r"C:\Users\USER\Downloads\AgentPay_Nexus_Interim_Report_Guideline_Corrected (1).docx")
d=Document(p)
for i,para in enumerate(d.paragraphs):
    t=para.text.strip()
    if re.search(r'eleven|prototype|screen|Figma|HTML|Stitch|sidebar|interface',t,re.I):
        print(f"P{i} [{para.style.name}] {t}")
