"""Final structural/content audit. Visual page inspection is separately recorded."""
from pathlib import Path
import re,json,hashlib,zipfile,collections,shutil,csv
import xml.etree.ElementTree as E
from docx import Document
from docx.oxml.ns import qn
from pypdf import PdfReader
import pdfplumber

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'output/AgentPay_Nexus_Interim_Report_Individual_UML'
OUT=ROOT/'output/AgentPay_Nexus_Interim_Report_Academic_Revision'
QA=ROOT/'tmp/interim_academic_revision'
src=BASE/'AgentPay_Nexus_Interim_Report.docx'
dst=OUT/'AgentPay_Nexus_Interim_Report_Revised.docx'
pdf=dst.with_suffix('.pdf')
old=Document(src);new=Document(dst)
mapping={int(k):v for k,v in json.loads((QA/'citation_mapping.json').read_text()).items()}
def mapcite(s):
 return re.sub(r'\[(\d+(?:,\s*\d+)*)\]',lambda m:'['+', '.join(str(mapping[int(n)]) for n in re.findall(r'\d+',m[1]))+']',s)
def text(p):return ''.join(p._p.xpath('.//w:t/text()'))
revisions=json.loads((QA/'paragraph_revisions.json').read_text())
byid={x['source_paragraph']:x['after'] for x in revisions}
expected=[]
for i,p in enumerate(old.paragraphs):
 if i<171:continue
 s=byid.get(i,p.text)
 if not 319<=i<=332:s=mapcite(s)
 if i==229:s=next(p.text for p in new.paragraphs if p.text.startswith('Table 3.1 summarizes the selected test tools'))
 if i==260:
  s='Figure 5.1 shows the proposed component architecture. '+s
 expected.append(s)
 if i==260:
  explanation=next(p.text for p in new.paragraphs if p.text.startswith('The Web Client and identity controls support'))
  expected += [explanation,'','','Figure : Proposed component architecture from the existing model','']
start=next(i for i,p in enumerate(new.paragraphs) if p.style.name=='Heading 1' and p.text.startswith('Chapter 1\n'))
actual=[p.text for p in new.paragraphs[start:]]
actual=[s.replace('Figure 5.1: Proposed component architecture from the existing model','Figure : Proposed component architecture from the existing model') for s in actual]
assert expected==actual,[(i,a,b) for i,(a,b) in enumerate(zip(expected,actual)) if a!=b][:3]
assert len(new.tables)==36 and len(new.inline_shapes)==23
for a,b in zip(old.tables,new.tables):
 assert [[mapcite(c.text) for c in row.cells] for row in a.rows]==[[c.text for c in row.cells] for row in b.rows]
def images(p):
 with zipfile.ZipFile(p) as z:
  assert z.testzip() is None
  return collections.Counter(hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if n.startswith('word/media/'))
assert not images(src)-images(dst),'Every original embedded image must be preserved byte-for-byte'
caps=[text(p) for p in new.paragraphs if p.style.name=='Caption']
figs=[s.split(':')[0] for s in caps if s.startswith('Figure')]
tabs=[s.split(':')[0] for s in caps if s.startswith('Table')]
assert len(figs)==37 and len(tabs)==9
assert figs==['Figure 5.1']+[f'Figure C.{i}' for i in range(1,26)]+[f'Figure D.{i}' for i in range(1,12)]
for chapter in range(1,8):
 ps=[p.text for p in new.paragraphs[start:] if p.style.name=='Heading 2' and p.text.startswith(f'{chapter}.')]
 assert ps[0]==f'{chapter}.1 Introduction' and ps[-1].endswith(' Summary')
assert sum('Space reserved for draw.io diagram' in '\n'.join(c.text for r in t.rows for c in r.cells) for t in new.tables)==25
assert len(new.tables[7].rows)==18 and len(new.tables[8].rows)==14
assert len([p for p in new.paragraphs if p.style.name=='Heading 3' and re.match('US\\d{2} ',p.text)])==17

refstart=next(i for i,p in enumerate(new.paragraphs) if p.style.name=='Heading 1' and p.text=='References')
refs=[p.text for p in new.paragraphs[refstart+1:refstart+15]]
assert [int(re.match(r'\[(\d+)\]',s)[1]) for s in refs]==list(range(1,15))
authors=[re.sub(r'^\[\d+\]\s*','',s).split('.')[0] for s in refs]
assert authors==sorted(authors,key=str.casefold),authors
body='\n'.join(p.text for i,p in enumerate(new.paragraphs) if i>=start and not refstart<i<refstart+15)
body+='\n'+'\n'.join(c.text for t in new.tables for r in t.rows for c in r.cells)
cited={int(n) for a in re.findall(r'\[(\d+(?:,\s*\d+)*)\]',body) for n in re.findall(r'\d+',a)}
assert cited==set(range(1,15)),cited
for f in figs+tabs:assert f in body,f
for letter in 'BCDE':assert f'Appendix {letter}' in body
for s in new.sections:
 assert abs(s.left_margin.inches-1.5)<.01
 assert all(abs(getattr(s,a).inches-1)<.01 for a in ['top_margin','bottom_margin','right_margin'])
 assert sorted([round(s.page_width.inches,2),round(s.page_height.inches,2)])==[8.27,11.69]
assert len(new.sections)==5
assert any('TOC \\o "1-3"' in f.text for f in new.element.body.xpath('.//w:instrText'))
assert new.styles['Normal'].font.size.pt==12
assert new.styles['Normal'].paragraph_format.line_spacing==1.5
def effective_style_size(s):
 while s is not None:
  if s.font.size is not None:return s.font.size.pt
  s=s.base_style
 return 12
assert all(effective_style_size(new.styles[n])==v for n,v in [('Heading 1',18),('Heading 2',12),('Heading 3',12),('Title',14)])

hashes=json.loads((QA/'source_hashes.json').read_text())
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in hashes.items())
pages=[];outside=[];nonblack=[];fonts=collections.Counter()
with pdfplumber.open(pdf) as book:
 assert len(book.pages)==89
 for n,page in enumerate(book.pages,1):
  t=page.extract_text() or '';pages.append(t)
  lines=t.splitlines()
  footer=[c for c in page.chars if c['top']>page.height-60]
  actual_footer=''.join(c['text'] for c in footer).strip()
  expected_footer='' if n<3 else ['i','ii','iii','iv','v','vi','vii','viii'][n-3] if n<=10 else str(n-10)
  assert actual_footer==expected_footer,(n,actual_footer,expected_footer)
  assert abs(page.width-(841.9 if n==25 else 595.3))<1
  for c in page.chars:
   fonts[(c['fontname'],round(c['size'],1))]+=1
   if c['text'].strip() and (c['x0']<107 or c['x1']>page.width-70 or c['top']<69 or c['bottom']>page.height-35):outside.append((n,c['text'],c['x0'],c['top']))
   col=c.get('non_stroking_color')
   if isinstance(col,(tuple,list)) and len(col)>=3 and max(col[:3])-min(col[:3])>.002:nonblack.append((n,col))
  # Find accidental blank pages and malformed field results.
  assert len(t.strip())>15,(n,'Blank page')
  assert not any(x in t for x in ['Error! Reference source not found','Error! Bookmark not defined','TOC \\o','SEQ Figure'])
 assert not nonblack
 assert not outside,outside[:10]
abstract=pages[2]
assert 'Abstract' in abstract and 'Table of Contents' not in abstract
assert not re.search(r'\[\d',abstract)
assert not re.search(r'\b(AP2|A2A|MCP|UML|HTML|API|UI|FR-\d)\b',abstract)
assert not re.search(r'\b(will|future work|next step|remaining development)\b',abstract,re.I)
names=['Jayalath J.H.P.H.K. 244082X','Dahamsa WKMS 244039A','Seneviratne MVTP 244195V','Udeshika P S 244211U','Kamburawala K.K.D.S.V. 244098C']
for name,n in zip(names,range(37,42)):assert name in pages[n-1],(name,n)
# Contents and caption lists updated by native Word. Verify their cached page
# numbers against the actual PDF location, excluding preliminary list pages.
toc=new.element.body.xpath('.//w:hyperlink')
heads=[]
for p in new.paragraphs[start:]:
 if p.style.name in ['Heading 1','Heading 2'] and p.text:
  # Repeated component titles intentionally have one TOC entry per member.
  s=' '.join(p.text.split())
  if s not in heads:heads.append(s)
all_pdf='\n'.join(pages[10:])
assert all(s in ' '.join(all_pdf.split()) for s in heads)

# Copy unchanged individual/combined files for portable screen-sharing package.
source_models=ROOT/'output/AgentPay_Nexus_Final_UML_Corrected'
copies=0
for folder in sorted(source_models.glob('0*')):
 target=OUT/'Individual_UML'/folder.name;target.mkdir(parents=True,exist_ok=True)
 for p in folder.iterdir():
  if p.suffix.lower() in ['.drawio','.pdf']:
   shutil.copy2(p,target/p.name)
   assert hashlib.sha256(p.read_bytes()).digest()==hashlib.sha256((target/p.name).read_bytes()).digest()
   copies+=1
assert len(list((OUT/'Individual_UML').glob('*/*.drawio')))==30
assert len(list((OUT/'Individual_UML').glob('*/00_All_Five_Diagrams.drawio')))==5
slots=json.loads((BASE/'UML_Insertion_Guide.json').read_text())
for slot in slots:
 slot['source']='Individual_UML/'+slot['source']
 assert (OUT/slot['source']).exists()
(OUT/'UML_Insertion_Guide.json').write_text(json.dumps(slots,indent=2),encoding='utf-8')
guide=['# Individual diagram insertion guide','','The 25 spaces are intentionally preserved. Each source below is an unchanged copy of the latest local draw.io model. Insert a readable export, retaining the caption; update Word fields and re-export the PDF afterward. Figure 5.1 is already embedded in Chapter 5.','','| Figure | Diagram | Editable source |','|---|---|---|']
for s in slots:guide.append(f'| {s["figure"]} | {s["title"]} | [{Path(s["source"]).name}]({s["source"]}) |')
(OUT/'UML_Insertion_Guide.md').write_text('\n'.join(guide)+'\n',encoding='utf-8')

def words(d):
 return len(('\n'.join(p.text for p in d.paragraphs)+'\n'+'\n'.join(c.text for t in d.tables for r in t.rows for c in r.cells)).split())
result={
 'source_pdf_pages':len(PdfReader(BASE/'AgentPay_Nexus_Interim_Report.pdf').pages),
 'revised_pdf_pages':len(pages),'source_words_approx':words(old),'revised_words_approx':words(new),
 'word_count_method':'Whitespace-separated paragraph and table-cell text including cached TOC/lists; excludes headers/footers. Approximate, not a Word word-count statistic.',
 'source_paragraphs':len(old.paragraphs),'revised_paragraphs':len(new.paragraphs),
 'source_body_paragraphs':len(old.paragraphs)-171,'revised_body_paragraphs':len(actual),
 'original_body_paragraphs_preserved':True,'original_tables_preserved':36,
 'original_embedded_images_preserved_byte_identically':22,'total_embedded_images':23,
 'individual_uml_spaces':25,'figure_captions':37,'table_captions':9,
 'functional_requirements':17,'nonfunctional_requirements':13,'user_stories':17,'references':14,
 'reference_numbers_all_cited':True,'original_sources_hash_verified':len(hashes),
 'individual_and_combined_editable_copies':30,'copied_uml_files_including_pdfs':copies,
 'page_number_sequence':'2 unnumbered covers; i-viii; 1-79, continuous through landscape page',
 'visual_inspection':'All 89 pages visually reviewed using 110-dpi PNGs at original resolution. After the final TOC update, its four pages were inspected again and the other 85 page images matched the inspected export pixel-for-pixel. No new body-text/table clipping found. Existing UI detail crops and small dark screenshot labels remain a print-readability limitation.',
 'verification_limits':['25 UML images not embedded','Personal contribution/learning/challenge narratives unverified','Mandate signing roles unresolved','No independent validation of inaccessible Lucidchart versions','No runtime or performance tests established by report review'],
}
(QA/'validation.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
(OUT/'Validation_Record.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
with (QA/'revision_checklist.csv').open('w',encoding='utf-8',newline='') as f:
 writer=csv.writer(f);writer.writerow(['stage','source_paragraph','status'])
 for row in revisions:writer.writerow([row['stage'],row['source_paragraph'],'Edited and source-compared'])
print(json.dumps(result,indent=2))
