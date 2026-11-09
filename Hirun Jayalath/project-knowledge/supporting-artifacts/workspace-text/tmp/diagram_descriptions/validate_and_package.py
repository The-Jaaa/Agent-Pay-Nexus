from pathlib import Path
from docx import Document
from pypdf import PdfReader
from zipfile import ZipFile, ZIP_DEFLATED
import hashlib, shutil

source=Path(r"C:\Users\USER\Documents\ChatGPT\proj\output\AgentPay_Nexus_Diagram_Descriptions")
docx=source/'AgentPay_Nexus_25_Diagram_Descriptions_and_Assumptions.docx'
pdf=source/'AgentPay_Nexus_25_Diagram_Descriptions_and_Assumptions.pdf'
downloads=Path(r"C:\Users\USER\Downloads")
docx_dl=downloads/docx.name; pdf_dl=downloads/pdf.name
shutil.copy2(docx,docx_dl); shutil.copy2(pdf,pdf_dl)

d=Document(docx)
text='\n'.join(p.text for p in d.paragraphs)
table_text='\n'.join(cell.text for table in d.tables for row in table.rows for cell in row.cells)
full_text=text+'\n'+table_text
for n in range(1,26):
    assert f'Figure C.{n} ' in full_text, n
for name in ['Jayalath J.H.P.H.K. ([REDACTED:student-id])','Dahamsa WKMS ([REDACTED:student-id])','Seneviratne MVTP ([REDACTED:student-id])','Udeshika P S ([REDACTED:student-id])','Kamburawala K.K.D.S.V. ([REDACTED:student-id])']:
    assert name in full_text, name
assert len(PdfReader(str(pdf)).pages)==19
assert 'Needs confirmation' in full_text

package=downloads/'AgentPay_Nexus_25_Diagram_Descriptions_Package.zip'
with ZipFile(package,'w',ZIP_DEFLATED) as z:
    z.write(docx_dl,docx_dl.name); z.write(pdf_dl,pdf_dl.name)

print('VALIDATION_PASS')
print('FIGURES',sum(text.count(f'Figure C.{n} ') for n in range(1,26)))
print('PDF_PAGES',len(PdfReader(str(pdf)).pages))
for p in [docx_dl,pdf_dl,package]:
    print(p,p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest())
