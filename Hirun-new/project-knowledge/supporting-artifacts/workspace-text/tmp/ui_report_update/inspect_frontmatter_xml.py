from zipfile import ZipFile
from lxml import etree
from pathlib import Path

path=Path(r"C:\Users\USER\Downloads\AgentPay_Nexus_Interim_Report_Guideline_Corrected (1).docx")
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
with ZipFile(path) as z: root=etree.fromstring(z.read('word/document.xml'))
for i,p in enumerate(root.xpath('.//w:body//w:p',namespaces=ns)):
    txt=''.join(p.xpath('.//w:t/text()',namespaces=ns))
    instr=' | '.join(p.xpath('.//w:instrText/text()',namespaces=ns))
    style=p.xpath('./w:pPr/w:pStyle/@w:val',namespaces=ns)
    if txt=='Chapter 1': break
    if txt or instr:
        nodes=p.xpath('.//w:t/text()',namespaces=ns)
        print(i,style,repr(txt),nodes,'INSTR',repr(instr))
