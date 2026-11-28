from pathlib import Path
from zipfile import ZipFile
from lxml import etree

docx=Path(r"C:\Users\USER\Downloads\AgentPay_Nexus_Interim_Report_UI_Updated.docx")
ns={
 'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
 'a':'http://schemas.openxmlformats.org/drawingml/2006/main',
 'r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
 'pr':'http://schemas.openxmlformats.org/package/2006/relationships',
}
with ZipFile(docx) as z:
    doc=etree.fromstring(z.read('word/document.xml'))
    rels=etree.fromstring(z.read('word/_rels/document.xml.rels'))
relmap={r.get('Id'):r.get('Target') for r in rels}
paras=doc.xpath('//w:body/w:p',namespaces=ns)
for i,p in enumerate(paras):
    embeds=p.xpath('.//a:blip/@r:embed',namespaces=ns)
    if embeds:
        before=' | '.join(''.join(x.xpath('.//w:t/text()',namespaces=ns)) for x in paras[max(0,i-2):i])
        after=' | '.join(''.join(x.xpath('.//w:t/text()',namespaces=ns)) for x in paras[i+1:i+3])
        for rid in embeds:
            print(i, rid, relmap.get(rid), 'BEFORE:',before[:250], 'AFTER:',after[:250])
