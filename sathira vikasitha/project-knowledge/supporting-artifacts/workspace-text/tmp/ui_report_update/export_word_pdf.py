from pathlib import Path
import sys, os
_deps = Path(r"C:\Users\USER\Documents\ChatGPT\proj\tmp\ui_report_update\pydeps")
for _p in [_deps, _deps/'win32', _deps/'win32'/'lib', _deps/'pythonwin']:
    sys.path.insert(0, str(_p))
os.add_dll_directory(str(_deps/'pywin32_system32'))
import pythoncom
import win32com.client

src=Path(sys.argv[1]).resolve()
dst=Path(sys.argv[2]).resolve()
dst.parent.mkdir(parents=True, exist_ok=True)
pythoncom.CoInitialize()
word=win32com.client.DispatchEx('Word.Application')
word.Visible=False
word.DisplayAlerts=0
doc=None
try:
    doc=word.Documents.Open(str(src), ReadOnly=True, AddToRecentFiles=False)
    doc.ExportAsFixedFormat(str(dst), 17, OpenAfterExport=False, OptimizeFor=0, CreateBookmarks=1)
    print(dst)
finally:
    if doc is not None: doc.Close(False)
    word.Quit()
    pythoncom.CoUninitialize()
