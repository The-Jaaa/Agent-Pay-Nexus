from pathlib import Path
from docx import Document
from zipfile import ZipFile
from lxml import etree as E
from pypdf import PdfReader,PdfWriter
from PIL import Image,ImageChops
import hashlib,json,re
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'output/AgentPay_Nexus_Interim_Report_Academic_Revision'
OUT=ROOT/'output/AgentPay_Nexus_Chapter_1_Targeted_Review'
QA=ROOT/'tmp/chapter_1_targeted_review'
a=BASE/'AgentPay_Nexus_Interim_Report_Revised.docx'
b=OUT/'AgentPay_Nexus_Interim_Report_Chapter_1_Review.docx'
old=Document(a);new=Document(b)
changes=[i for i,(p,q) in enumerate(zip(old.paragraphs,new.paragraphs)) if p.text!=q.text]
assert changes==[198,199,201,211,212]
assert len(old.paragraphs)==len(new.paragraphs)
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
with ZipFile(a) as az,ZipFile(b) as bz:
 assert bz.testzip() is None
 assert [n for n in az.namelist() if az.read(n)!=bz.read(n)]==['word/document.xml']
 x=E.fromstring(az.read('word/document.xml'));y=E.fromstring(bz.read('word/document.xml'))
 xp=x.find('w:body',ns).findall('w:p',ns);yp=y.find('w:body',ns).findall('w:p',ns)
 for i,(p,q) in enumerate(zip(xp,yp)):
  if i in changes:
   for t in p.findall('.//w:t',ns):t.text=''
   for t in q.findall('.//w:t',ns):t.text=''
  assert E.tostring(p,method='c14n')==E.tostring(q,method='c14n'),i
r=PdfReader(QA/'Full_Report_Final.pdf');assert len(r.pages)==89
texts=[p.extract_text() or '' for p in r.pages]
start=next(i for i,t in enumerate(texts) if re.search(r'(?m)^Chapter 1[ \t]*$',t))
end=next(i for i,t in enumerate(texts) if re.search(r'(?m)^Chapter 2[ \t]*$',t))
assert (start,end)==(10,13)
w=PdfWriter()
for p in r.pages[start:end]:w.add_page(p)
w.add_metadata({'/Title':'AgentPay Nexus Chapter 1 targeted review','/Subject':'Chapter 1 only; five paragraph edits awaiting review'})
with (OUT/'Chapter_1_Review.pdf').open('wb') as f:w.write(f)
changed_images=[];same_images=[]
for n in range(1,90):
 p=Image.open(ROOT/f'tmp/interim_academic_revision/submission_render/page-{n}.png').convert('RGB')
 q=Image.open(QA/f'render_final/page-{n}.png').convert('RGB')
 if p.size==q.size and ImageChops.difference(p,q).getbbox() is None:same_images.append(n)
 else:changed_images.append(n)
assert set(changed_images)<=set([8,9,11,12,13]),changed_images
baseline_pdf=PdfReader(BASE/'AgentPay_Nexus_Interim_Report_Revised.pdf')
assert all(baseline_pdf.pages[i].extract_text()==r.pages[i].extract_text() for i in [7,8])
assert all(n in same_images for n in range(14,90))
for n in range(1,4):
 assert PdfReader(OUT/'Chapter_1_Review.pdf').pages[n-1].extract_text()==r.pages[start+n-1].extract_text()
h=json.loads((QA/'source_hashes.json').read_text())
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==v for p,v in h.items())
record=json.loads((QA/'five_paragraph_changes.json').read_text(encoding='utf-8'))
assert all(row['after']==new.paragraphs[row['paragraph_index']].text for row in record)
summary={'baseline_pages':89,'review_copy_pages':89,'chapter_1_pages':3,'changed_paragraphs':5,'reviewed_unchanged_paragraphs':10,'paragraph_indices':changes,'other_docx_parts':'byte-identical','non_target_paragraph_xml':'canonical XML identical','formatting_of_changed_paragraphs':'identical after removing text values','unchanged_rendered_page_count':len(same_images),'changed_rendered_pages':changed_images,'figure_list_render_note':'Two figure-list pages have identical extracted text and unchanged DOCX XML, with minor pixel differences in the read-only export. Both were visually inspected; only Chapter 1 PDF is delivered.','original_files_preserved':True,'chapter_2_and_later':'unchanged XML and all 76 rendered pages pixel-identical; not revised in this turn','approval_status':'Chapter 1 awaiting user review; no Chapter 2 editing authorized'}
(QA/'validation.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
with (OUT/'Chapter_1_Paragraph_Audit.md').open('a',encoding='utf-8') as f:
 f.write('\n## File and layout checks\n\nOnly five paragraph texts changed. All other DOCX package parts are byte-identical, and all non-target paragraph XML is unchanged. The changed paragraphs retain their original formatting. The review copy remains 89 pages and Chapter 1 remains three pages. All 76 rendered pages from Chapter 2 onward match the baseline pixel-for-pixel; no contents or page-number update was needed. The source report and project files retain their recorded hashes. All three Chapter 1 pages were visually inspected and have no clipped or overlapping text. Two preliminary figure-list pages have identical text and unchanged XML, with minor export rendering differences; both were inspected. The delivered PDF contains Chapter 1 only.\n')
print(json.dumps(summary,indent=2))
