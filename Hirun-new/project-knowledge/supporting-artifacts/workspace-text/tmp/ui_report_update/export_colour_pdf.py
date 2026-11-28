from pathlib import Path
import sys

pydeps = Path(r"C:\Users\USER\Documents\ChatGPT\proj\tmp\ui_report_update\pydeps")
for entry in (pydeps, pydeps / "win32", pydeps / "win32" / "lib"):
    sys.path.insert(0, str(entry))
if hasattr(__import__('os'), 'add_dll_directory'):
    __import__('os').add_dll_directory(str(pydeps / "pywin32_system32"))
import win32com.client

docx = Path(r"C:\Users\USER\Downloads\AgentPay_Nexus_Interim_Report_UI_Colour.docx")
pdf = Path(r"C:\Users\USER\Downloads\AgentPay_Nexus_Interim_Report_UI_Colour.pdf")

word = win32com.client.DispatchEx("Word.Application")
word.Visible = False
word.DisplayAlerts = 0
doc = None
try:
    doc = word.Documents.Open(str(docx), ReadOnly=True, AddToRecentFiles=False)
    doc.ExportAsFixedFormat(str(pdf), 17, OpenAfterExport=False, OptimizeFor=0, Range=0, Item=0, IncludeDocProps=True, KeepIRM=True, CreateBookmarks=1, DocStructureTags=True, BitmapMissingFonts=True, UseISO19005_1=False)
finally:
    if doc is not None:
        doc.Close(False)
    word.Quit()

print(pdf)
print(pdf.stat().st_size)
