from pathlib import Path
from pypdf import PdfReader
import re

base=Path(r"C:\Users\USER\Documents\ChatGPT\proj\tmp\ui_report_update\handoff\AgentPay_Nexus_Presentation_Assets\04_Reference_Documents")
for name in ["AgentOps_Proposal.pdf","Guidelines_Interim_Report.pdf","IN2901_Interim_Evaluation_Criteria.pdf"]:
    path=base/name
    reader=PdfReader(str(path))
    print(f"\n===== {name} pages={len(reader.pages)} =====")
    for i,p in enumerate(reader.pages):
        text=(p.extract_text() or '').replace('\x00',' ')
        if re.search(r'prototype|interface|UI|Figma|implementation|diagram|screen|interim', text, re.I):
            compact=re.sub(r'\s+',' ',text)
            print(f"PAGE {i+1}: {compact[:2200]}")
