import sys,faulthandler
faulthandler.dump_traceback_later(20)
print("Starting Word export",flush=True)
from pathlib import Path
from comtypes.client import CreateObject
root=Path(r'C:/Users/USER/Documents/ChatGPT/proj/output/AgentPay_Nexus_Interim_Report_Final_Writing_Pass')
word=None;doc=None
try:
 word=CreateObject('Word.Application',dynamic=True)
 word.Visible=False;word.DisplayAlerts=0;word.AutomationSecurity=3
 doc=word.Documents.Open(str(root/'AgentPay_Nexus_Interim_Report_Final.docx'),False,True)
 doc.Repaginate()
 doc.ExportAsFixedFormat(str(root/'AgentPay_Nexus_Interim_Report_Final.pdf'),17)
 print('Pages',doc.ComputeStatistics(2),flush=True)
finally:
 if doc is not None:doc.Close(0)
 if word is not None:word.Quit()
