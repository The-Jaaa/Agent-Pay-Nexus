from pathlib import Path
import sys, os
_deps = Path(r"C:\Users\USER\Documents\ChatGPT\proj\tmp\ui_report_update\pydeps")
for _p in [_deps, _deps/'win32', _deps/'win32'/'lib', _deps/'pythonwin']:
    sys.path.insert(0, str(_p))
os.add_dll_directory(str(_deps/'pywin32_system32'))
import pythoncom
import win32com.client

src=Path(sys.argv[1]).resolve()
pdf=Path(sys.argv[2]).resolve()
pythoncom.CoInitialize()
word=win32com.client.DispatchEx('Word.Application')
word.Visible=False
word.DisplayAlerts=0
doc=None
try:
    doc=word.Documents.Open(str(src), ReadOnly=False, AddToRecentFiles=False)
    doc.Repaginate()
    for i in range(1, doc.TablesOfContents.Count+1):
        doc.TablesOfContents(i).Update()
    for i in range(1, doc.TablesOfFigures.Count+1):
        doc.TablesOfFigures(i).Update()
    doc.Repaginate()
    doc.Save()
    doc.ExportAsFixedFormat(str(pdf), 17, OpenAfterExport=False, OptimizeFor=0, CreateBookmarks=1)
    print('TOC',doc.TablesOfContents.Count,'TOF',doc.TablesOfFigures.Count)
    print(pdf)
finally:
    if doc is not None: doc.Close(False)
    word.Quit()
    pythoncom.CoUninitialize()
