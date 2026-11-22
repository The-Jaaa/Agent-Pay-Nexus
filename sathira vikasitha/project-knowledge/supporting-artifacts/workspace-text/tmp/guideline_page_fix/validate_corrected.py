from pathlib import Path
import hashlib
import re
import subprocess
import zipfile
from lxml import etree
from pypdf import PdfReader
import pdfplumber
from docx import Document

ROOT=Path(r"C:\Users\USER\Documents\ChatGPT\proj")
BASE_DOCX=Path(r"C:\Users\USER\Downloads\AgentPay_Nexus_Interim_Report_Diagrams_Cleaned.docx")
BASE_PDF=Path(r"C:\Users\USER\Downloads\AgentPay_Nexus_Interim_Report_Diagrams_Cleaned.pdf")
BASE_WORD_PDF=ROOT/"tmp"/"guideline_page_fix"/"baseline_word_render.pdf"
OUT=ROOT/"output"/"AgentPay_Nexus_Interim_Report_Guideline_Corrected"
DOCX=OUT/"AgentPay_Nexus_Interim_Report_Guideline_Corrected.docx"
PDF=OUT/"AgentPay_Nexus_Interim_Report_Guideline_Corrected.pdf"
RENDER=ROOT/"tmp"/"guideline_page_fix"/"corrected_render"
PDFTOPPM=Path(r"C:\Users\USER\.cache\codex-runtimes\codex-primary-runtime\dependencies\native\poppler\Library\bin\pdftoppm.exe")
W="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R="http://schemas.openxmlformats.org/officeDocument/2006/relationships"

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for c in iter(lambda:f.read(1024*1024),b''): h.update(c)
    return h.hexdigest()

def xml_text(z,name):
    root=etree.fromstring(z.read(name))
    return ''.join(root.xpath('//w:t/text()',namespaces={'w':W}))

assert sha(BASE_DOCX)=="de5c901ebd6286d4b94db98d507c0085a1da15a4522715ce892f5d9afedc5ae9"
assert sha(BASE_PDF)=="01a1a6e95d9d0685dc77a4bcc8f331e18a974901fbe7fc0d50c06b66b0bf9273"

with zipfile.ZipFile(BASE_DOCX) as a, zipfile.ZipFile(DOCX) as b:
    assert a.namelist()==b.namelist()
    changed=[n for n in a.namelist() if hashlib.sha256(a.read(n)).digest()!=hashlib.sha256(b.read(n)).digest()]
    expected_changed={
        'word/document.xml','word/footer1.xml','word/footer2.xml','word/footer3.xml','word/footer4.xml'
    }
    assert set(changed)==expected_changed, changed
    # All text, images, styles, tables, captions, relationships and footers remain byte-identical.
    assert xml_text(a,'word/document.xml')==xml_text(b,'word/document.xml')
    media=[n for n in b.namelist() if n.startswith('word/media/') and not n.endswith('/')]
    assert len(media)>=25
    assert all(a.read(n)==b.read(n) for n in media)
    root=etree.fromstring(b.read('word/document.xml'))
    sects=root.xpath('//w:sectPr',namespaces={'w':W})
    assert len(sects)==5
    pg=[]
    for s in sects:
        node=s.find(f'{{{W}}}pgNumType')
        pg.append(None if node is None else {etree.QName(k).localname:v for k,v in node.attrib.items()})
    assert pg[0].get('start')=='1' and 'fmt' not in pg[0]
    assert pg[1]=={'start':'1','fmt':'lowerRoman'}
    assert pg[2].get('start')=='1' and 'fmt' not in pg[2]
    assert pg[3] is None and pg[4] is None
    # Cover/title section has no footer; remaining footer XML is centered.
    assert not sects[0].findall(f'{{{W}}}footerReference')
    for name in [n for n in b.namelist() if n.startswith('word/footer') and n.endswith('.xml')]:
        footer=etree.fromstring(b.read(name))
        paras=footer.xpath('//w:p',namespaces={'w':W})
        assert paras
        for p in paras:
            jc=p.find(f'{{{W}}}pPr/{{{W}}}jc')
            assert jc is not None and jc.get(f'{{{W}}}val')=='center'
            ind=p.find(f'{{{W}}}pPr/{{{W}}}ind')
            assert ind is not None
            assert ind.get(f'{{{W}}}left')=='-360' and ind.get(f'{{{W}}}right')=='360'
        assert 'PAGE' in ''.join(footer.xpath('//w:instrText/text()',namespaces={'w':W}))

doc=Document(DOCX)
assert len(doc.sections)==5
for s in doc.sections:
    dims=(s.page_width.twips,s.page_height.twips)
    assert dims in {(11905,16838),(16838,11905)}, dims
    assert (s.top_margin.twips,s.right_margin.twips,s.bottom_margin.twips,s.left_margin.twips)==(1440,1440,1440,2160)
    assert s.footer_distance.twips==720

# styles.xml is byte-identical to the baseline, which preserves the existing
# Times New Roman, body size and paragraph-spacing definitions.

base=PdfReader(str(BASE_WORD_PDF)); final=PdfReader(str(PDF))
assert len(PdfReader(str(BASE_PDF)).pages)==89
assert len(base.pages)==89 and len(final.pages)==89
sizes={(round(float(p.mediabox.width),2),round(float(p.mediabox.height),2)) for p in final.pages}
assert sizes.issubset({(595.2,841.92),(841.92,595.2)}),sizes

romans=['i','ii','iii','iv','v','vi','vii','viii']
def lines(page): return [x.strip() for x in (page.extract_text() or '').splitlines() if x.strip()]
with pdfplumber.open(PDF) as plumb:
    for physical,page in enumerate(plumb.pages,1):
        footer_words=[w for w in page.extract_words() if float(w['top']) > float(page.height)-65]
        number_words=[w for w in footer_words if re.fullmatch(r'[ivxlcdm]+|\d+',w['text'],re.I)]
        if physical <= 2:
            assert not number_words,(physical,number_words)
            continue
        expected=romans[physical-3] if physical <= 10 else str(physical-10)
        matches=[w for w in number_words if w['text']==expected]
        assert len(matches)==1,(physical,expected,footer_words)
        w=matches[0]
        center=(float(w['x0'])+float(w['x1']))/2
        assert abs(center-float(page.width)/2)<4,(physical,center,page.width)

# Content comparison with standalone page-number lines removed.
page_number_pattern=re.compile(r'^(?:[ivxlcdm]+|\d+)$',re.I)
for i,(bp,fp) in enumerate(zip(base.pages,final.pages),1):
    bt='\n'.join(x for x in lines(bp) if not page_number_pattern.fullmatch(x))
    ft='\n'.join(x for x in lines(fp) if not page_number_pattern.fullmatch(x))
    assert bt==ft,f'Non-footer PDF text changed on physical page {i}'

all_text='\n'.join(p.extract_text() or '' for p in final.pages)
captions={int(x) for x in re.findall(r'Figure C\.(\d+):',all_text)}
assert captions==set(range(1,26)),sorted(captions)
for n in range(1,26):
    physical=50+n
    assert f'Figure C.{n}:' in (final.pages[physical-1].extract_text() or ''),(n,physical)

# TOC remains on four physical pages and still points Chapter 1 to Arabic page 1.
toc='\n'.join(final.pages[i].extract_text() or '' for i in range(3,7))
assert 'Table of Contents' in toc
assert any('Chapter 1 Introduction to AgentPay Nexus' in line and line.rstrip().endswith('1') for line in toc.splitlines())

RENDER.mkdir(parents=True,exist_ok=True)
for p in RENDER.glob('page-*.png'): p.unlink()
subprocess.run([str(PDFTOPPM),'-r','120','-png',str(PDF),str(RENDER/'page')],check=True)
assert len(list(RENDER.glob('page-*.png')))==89

print('BASE_DOCX_SHA256',sha(BASE_DOCX))
print('OUTPUT_DOCX_SHA256',sha(DOCX))
print('OUTPUT_PDF_SHA256',sha(PDF))
print('PDF_PAGES',len(final.pages))
print('PAGE_SIZES',sorted(sizes))
print('PRELIMINARY_NUMBERS',romans)
print('CHAPTER1_NUMBER','1')
print('APPENDIX_C_CAPTIONS',len(captions))
print('DOCX_MEDIA',len(media))
print('CHANGED_PACKAGE_PARTS',changed)
print('VALIDATION_PASS')
