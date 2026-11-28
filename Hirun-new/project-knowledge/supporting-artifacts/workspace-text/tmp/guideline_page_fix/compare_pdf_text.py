from pathlib import Path
import re,difflib
from pypdf import PdfReader
b=PdfReader(r'C:\Users\USER\Downloads\AgentPay_Nexus_Interim_Report_Diagrams_Cleaned.pdf')
f=PdfReader(r'C:\Users\USER\Documents\ChatGPT\proj\output\AgentPay_Nexus_Interim_Report_Guideline_Corrected\AgentPay_Nexus_Interim_Report_Guideline_Corrected.pdf')
pat=re.compile(r'^(?:[ivxlcdm]+|\d+)$',re.I)
for i in range(89):
 a=[x.strip() for x in (b.pages[i].extract_text() or '').splitlines() if x.strip() and not pat.fullmatch(x.strip())]
 c=[x.strip() for x in (f.pages[i].extract_text() or '').splitlines() if x.strip() and not pat.fullmatch(x.strip())]
 if a!=c:
  print('PAGE',i+1)
  print('\n'.join(list(difflib.unified_diff(a,c,lineterm=''))[:60]))
