from pathlib import Path
from zipfile import ZipFile
from lxml import etree
from pypdf import PdfReader
import pdfplumber, hashlib, re

src=Path(r"C:\Users\USER\Downloads\AgentPay_Nexus_Interim_Report_Guideline_Corrected (1).docx")
docx=Path(r"C:\Users\USER\Documents\ChatGPT\proj\output\AgentPay_Nexus_Interim_Report_UI_Updated\AgentPay_Nexus_Interim_Report_UI_Updated.docx")
pdf=Path(r"C:\Users\USER\Documents\ChatGPT\proj\output\AgentPay_Nexus_Interim_Report_UI_Updated\AgentPay_Nexus_Interim_Report_UI_Updated.pdf")
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

with ZipFile(src) as a, ZipFile(docx) as b:
    an=set(a.namelist()); bn=set(b.namelist()); assert an==bn
    changed=[]
    for n in sorted(an):
        if a.read(n)!=b.read(n): changed.append(n)
    assert changed==['word/document.xml'], changed
    media=[n for n in an if n.startswith('word/media/')]
    assert len(media)==48
    for n in media: assert a.read(n)==b.read(n)
    ar=etree.fromstring(a.read('word/document.xml')); br=etree.fromstring(b.read('word/document.xml'))
    asects=[etree.tostring(x) for x in ar.xpath('.//w:sectPr',namespaces=ns)]
    bsects=[etree.tostring(x) for x in br.xpath('.//w:sectPr',namespaces=ns)]
    assert asects==bsects
    text='\n'.join(br.xpath('.//w:t/text()',namespaces=ns))
    assert 'fifteen active core screens' in text
    assert 'six module-oriented flows' in text
    assert text.count('earlier Google Stitch and HTML mockup')==11
    assert 'Table 6.1: Earlier and current interface prototype coverage' in text

r=PdfReader(str(pdf)); assert len(r.pages)==91
texts=[p.extract_text() or '' for p in r.pages]
assert sum(len(re.findall(r'Figure C\.\d+:',t)) for t in texts[52:77])==25
for i in range(1,12):
    assert f'Figure D.{i}:' in texts[76+i], (i,76+i+1)

with pdfplumber.open(pdf) as p:
    expected={1:'',2:'',3:'i',4:'ii',5:'iii',6:'iv',7:'v',8:'vi',9:'vii',10:'viii',11:'1'}
    got={}
    for pn in expected:
        page=p.pages[pn-1]
        words=page.extract_words() or []
        bottom=[w for w in words if w['top']>page.height-55]
        bottom=sorted(bottom,key=lambda w:w['x0'])
        got[pn]=' '.join(w['text'] for w in bottom)
    for pn,val in expected.items():
        if val=='': assert got[pn]=='', (pn,got[pn])
        else: assert val in got[pn].split(), (pn,val,got[pn])

front='\n'.join(texts[3:10])
for required in [
    'Chapter 4 Proposed Agent Assisted Payment Approach', '11',
    'Chapter 6 UI Prototyping and Early Implementation', '20',
    'Chapter 7 Discussion and Remaining Work', '24',
    'Appendix D UI Prototype Screens', '68',
    'Table 6.1: Earlier and current interface prototype coverage',
    'Figure D.11: Earlier shared administration controls mockup and enlarged detail'
]: assert required in front, required

print('VALIDATION_PASS')
print('SOURCE_SHA256',sha(src))
print('OUTPUT_DOCX_SHA256',sha(docx))
print('OUTPUT_PDF_SHA256',sha(pdf))
print('PDF_PAGES',len(r.pages))
print('CHANGED_PACKAGE_PARTS',changed)
print('MEDIA_PRESERVED',len(media))
print('PRELIMINARY_FOOTERS',got)
print('UML_CAPTIONS',25,'APPENDIX_D_CAPTIONS',11)
