from pypdf import PdfReader
from pathlib import Path
import sys,re
for arg in sys.argv[1:]:
    p=Path(arg); r=PdfReader(str(p)); print('\n',p.name,len(r.pages))
    needles=['Abstract','Table of Contents','List of Figures','List of Tables','Chapter 1','Chapter 3','Chapter 4','Chapter 5','Chapter 6','Chapter 7','References','Appendix A','Appendix B','Appendix C','Appendix D','Appendix E']
    found={n:[] for n in needles}
    figs={f'Figure D.{i}:':[] for i in range(1,12)}
    for i,page in enumerate(r.pages,1):
        t=page.extract_text() or ''
        for n in needles:
            if n in t: found[n].append(i)
        for n in figs:
            if n in t: figs[n].append(i)
    for n,v in found.items():
        if v: print(n,v[:8])
    print('D_CAPTIONS',figs)
