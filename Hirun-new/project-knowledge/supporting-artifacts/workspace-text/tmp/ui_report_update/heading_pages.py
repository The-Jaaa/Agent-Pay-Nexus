from pypdf import PdfReader
from pathlib import Path
import sys,re
p=Path(sys.argv[1]); r=PdfReader(str(p))
patterns=[r'^Chapter [1-7]$',r'^References$',r'^Appendix [A-E]$',r'^UI Prototype Screens$',r'^Table of Contents$',r'^List of Figures$',r'^List of Tables$']
for i,page in enumerate(r.pages,1):
    lines=[x.strip() for x in (page.extract_text() or '').splitlines() if x.strip()]
    hits=[]
    for line in lines:
        if any(re.match(pat,line) for pat in patterns): hits.append(line)
    if hits:
        print(i, ' | '.join(hits), 'FOOTER', lines[-1] if lines else '')
