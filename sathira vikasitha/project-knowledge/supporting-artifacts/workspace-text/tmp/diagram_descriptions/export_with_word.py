from pathlib import Path
import sys, os

pydeps=Path(r"C:\Users\USER\Documents\ChatGPT\proj\tmp\ui_report_update\pydeps")
for entry in (pydeps, pydeps/'win32', pydeps/'win32'/'lib'):
    sys.path.insert(0,str(entry))
if hasattr(os,'add_dll_directory'):
    os.add_dll_directory(str(pydeps/'pywin32_system32'))
import win32com.client

docx=Path(r"C:\Users\USER\Documents\ChatGPT\proj\output\AgentPay_Nexus_Diagram_Descriptions\AgentPay_Nexus_25_Diagram_Descriptions_and_Assumptions.docx")
pdf=docx.with_suffix('.pdf')
word=win32com.client.DispatchEx('Word.Application')
word.Visible=False; word.DisplayAlerts=0
doc=None
try:
    doc=word.Documents.Open(str(docx),ReadOnly=False,AddToRecentFiles=False)
    doc.Fields.Update()
    for sec in doc.Sections:
        for header in sec.Headers:
            header.Range.Fields.Update()
        for footer in sec.Footers:
            footer.Range.Fields.Update()
    doc.Save()
    doc.ExportAsFixedFormat(str(pdf),17,OpenAfterExport=False,OptimizeFor=0,Range=0,Item=0,IncludeDocProps=True,KeepIRM=True,CreateBookmarks=1,DocStructureTags=True,BitmapMissingFonts=True,UseISO19005_1=False)
finally:
    if doc is not None: doc.Close(False)
    word.Quit()
print(docx)
print(pdf)
