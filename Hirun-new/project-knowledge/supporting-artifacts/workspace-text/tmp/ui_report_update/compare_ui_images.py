from pathlib import Path
from zipfile import ZipFile
import hashlib

docx=Path(r"C:\Users\USER\Downloads\AgentPay_Nexus_Interim_Report_Guideline_Corrected (1).docx")
assets=Path(r"C:\Users\USER\Documents\ChatGPT\proj\tmp\ui_report_update\handoff\AgentPay_Nexus_Presentation_Assets")
def h(b): return hashlib.sha256(b).hexdigest()
asset_files=list((assets/'01_Recommended_Slide_Images').glob('*.png'))+list((assets/'02_Appendix_Images').glob('*.png'))
ah={h(p.read_bytes()):p.name for p in asset_files}
with ZipFile(docx) as z:
    media=[n for n in z.namelist() if n.startswith('word/media/')]
    matched=[]
    for n in media:
        digest=h(z.read(n))
        if digest in ah: matched.append((n,ah[digest]))
print('ASSETS',len(asset_files),'DOCX_MEDIA',len(media),'EXACT_MATCHES',len(matched))
for x in matched: print(*x)
