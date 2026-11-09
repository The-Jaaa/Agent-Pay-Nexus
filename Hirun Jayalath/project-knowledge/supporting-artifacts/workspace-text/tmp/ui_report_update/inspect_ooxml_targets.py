from pathlib import Path
from zipfile import ZipFile
from lxml import etree

path=Path(r"C:\Users\USER\Downloads\AgentPay_Nexus_Interim_Report_Guideline_Corrected (1).docx")
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
with ZipFile(path) as z:
    root=etree.fromstring(z.read('word/document.xml'))
for p in root.xpath('.//w:p',namespaces=ns):
    texts=p.xpath('.//w:t/text()',namespaces=ns)
    full=''.join(texts)
    if any(s in full for s in ['Figure D.1', 'Figure D.11', 'Table 6.1: Interface prototype coverage', 'eleven interface prototypes']):
        print('FULL:',repr(full))
        print('NODES:',[repr(x) for x in texts])
        print('---')
