from pathlib import Path
import zipfile
from lxml import etree

p=Path(r"C:\Users\USER\Downloads\AgentPay_Nexus_Interim_Report_Diagrams_Cleaned.docx")
with zipfile.ZipFile(p) as z:
    for n in sorted(x for x in z.namelist() if x.startswith('word/footer') and x.endswith('.xml')):
        print('\n===',n,'===')
        root=etree.fromstring(z.read(n))
        print(etree.tostring(root,pretty_print=True,encoding='unicode'))
