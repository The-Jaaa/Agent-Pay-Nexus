from pathlib import Path
from zipfile import ZipFile
import csv, json, shutil

root = Path(r"C:\Users\USER\Documents\ChatGPT\proj")
zip_path = Path(r"C:\Users\USER\Downloads\AgentPay_Nexus_Interim_Presentation_Handoff.zip")
docx = Path(r"C:\Users\USER\Downloads\AgentPay_Nexus_Interim_Report_Guideline_Corrected (1).docx")
pdf = Path(r"C:\Users\USER\Downloads\AgentPay_Nexus_Interim_Report_Guideline_Corrected (2) (2).pdf")
extract = root / "tmp" / "ui_report_update" / "handoff"
extract.mkdir(parents=True, exist_ok=True)

with ZipFile(zip_path) as z:
    names = z.namelist()
    z.extractall(extract)

print("INPUTS", json.dumps({
    "zip_exists": zip_path.exists(), "zip_size": zip_path.stat().st_size,
    "docx_exists": docx.exists(), "docx_size": docx.stat().st_size if docx.exists() else None,
    "pdf_exists": pdf.exists(), "pdf_size": pdf.stat().st_size if pdf.exists() else None,
    "zip_entries": len(names), "extract": str(extract)
}, indent=2))
for n in names:
    print(n)
