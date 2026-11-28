from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from pypdf import PdfReader
import hashlib, shutil

base = Path(r"C:\Users\USER\Downloads\AgentPay_Nexus_Interim_Report_UI_Updated.docx")
docx = Path(r"C:\Users\USER\Downloads\AgentPay_Nexus_Interim_Report_UI_Colour.docx")
pdf = Path(r"C:\Users\USER\Downloads\AgentPay_Nexus_Interim_Report_UI_Colour.pdf")
package = Path(r"C:\Users\USER\Downloads\AgentPay_Nexus_Interim_Report_UI_Colour_Package.zip")
output_dir = Path(r"C:\Users\USER\Documents\ChatGPT\proj\output\AgentPay_Nexus_Interim_Report_UI_Updated")

with ZipFile(base) as a, ZipFile(docx) as b:
    an={i.filename:a.read(i.filename) for i in a.infolist()}
    bn={i.filename:b.read(i.filename) for i in b.infolist()}
changed=[n for n in an if an[n]!=bn[n]]
expected={f"word/media/image{n}.png" for n in [25,21,28,22,13,14,18,12,27,9,6,1,8,2,26,4,7,3,15,11,5,10]}
assert set(changed)==expected, changed
assert len(PdfReader(str(pdf)).pages)==91

output_dir.mkdir(parents=True,exist_ok=True)
shutil.copy2(pdf, output_dir/pdf.name)
with ZipFile(package,"w",ZIP_DEFLATED) as z:
    z.write(docx,docx.name)
    z.write(pdf,pdf.name)

print("VALIDATION_PASS")
print("PDF_PAGES",len(PdfReader(str(pdf)).pages))
print("CHANGED_MEDIA",len(changed))
for p in (docx,pdf,package):
    print(p, p.stat().st_size, hashlib.sha256(p.read_bytes()).hexdigest())
