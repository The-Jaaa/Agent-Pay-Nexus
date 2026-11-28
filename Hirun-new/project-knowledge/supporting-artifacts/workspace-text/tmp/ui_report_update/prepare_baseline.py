from pathlib import Path
import shutil
src=Path(r"C:\Users\USER\Downloads\AgentPay_Nexus_Interim_Report_Guideline_Corrected (1).docx")
dst=Path(r"C:\Users\USER\Documents\ChatGPT\proj\tmp\ui_report_update\baseline.docx")
dst.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(src,dst)
print(dst)
