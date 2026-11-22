from pathlib import Path
import zipfile
import shutil

source = Path(r"C:\Users\USER\Documents\ChatGPT\proj\output\AgentPay_Nexus_Interim_Report_UI_Updated")
destination = Path(r"C:\Users\USER\Downloads\AgentPay_Nexus_Interim_Report_UI_Updated_Package.zip")
files = [
    (source / "AgentPay_Nexus_Interim_Report_UI_Updated.docx", "AgentPay_Nexus_Interim_Report_UI_Updated.docx"),
    (Path(r"C:\Users\USER\Downloads\AgentPay_Nexus_Interim_Report_UI_Updated.pdf"), "AgentPay_Nexus_Interim_Report_UI_Updated.pdf"),
    (source / "UI_Update_Validation_Report.md", "UI_Update_Validation_Report.md"),
]

for path, archive_name in files:
    download_copy = destination.parent / archive_name
    if path.resolve() != download_copy.resolve():
        shutil.copy2(path, download_copy)

with zipfile.ZipFile(destination, "w", zipfile.ZIP_DEFLATED) as archive:
    for path, archive_name in files:
        archive.write(path, archive_name)

print(destination)
print(destination.stat().st_size)
