"""Remove optional system diagram spaces; preserve all 25 individual spaces."""
from pathlib import Path
import shutil,json,re,hashlib
from docx import Document
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'output/AgentPay_Nexus_Interim_Report'
OUT=ROOT/'output/AgentPay_Nexus_Interim_Report_Individual_UML'
QA=ROOT/'tmp/interim_report_individual_uml'
assert not OUT.exists(),'Preserve existing revision.'
QA.mkdir(exist_ok=True)
originals={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in BASE.iterdir() if p.is_file()}
(QA/'original_hashes.json').write_text(json.dumps(originals,indent=2))
shutil.copytree(BASE,OUT)
doc=Document(OUT/'AgentPay_Nexus_Interim_Report.docx')
paras=doc.paragraphs
def replace_exact(old,new):
    matches=[p for p in doc.paragraphs if p.text==old];assert len(matches)==1,(old,len(matches))
    p=matches[0];p.text=new
def replace_text(old,new):
    matches=[p for p in doc.paragraphs if old in p.text];assert len(matches)==1,(old,len(matches))
    p=matches[0];p.text=p.text.replace(old,new)
replace_text('The existing overall use case model covers these functions. ','')
replace_text('Appendix C reserves labelled spaces for the existing overall and individual diagrams, which will be inserted from draw.io without recreating the models.','Appendix C reserves labelled spaces for the 25 individual diagrams built in draw.io, grouped by member and component, without recreating the models.')
replace_exact('5.3 Top level architecture','5.3 Component interactions')
replace_text('Figure 5.1 is reserved for the top level component diagram. ','')
# Delete the optional architecture frame and its caption, not the architecture explanation.
for table in list(doc.tables):
    text=' '.join(c.text for row in table.rows for c in row.cells)
    if 'Space reserved for draw.io diagram' in text and 'Top level architecture of AgentPay Nexus' in text:
        table._element.getparent().remove(table._element)
matches=[p for p in doc.paragraphs if p.style.name=='Caption' and p.text=='Figure 5.1: Top level architecture of AgentPay Nexus']
assert len(matches)==1
matches[0]._p.getparent().remove(matches[0]._p)
replace_text('This appendix provides insertion space for the final draw.io exports. Figures C.1 to C.5 cover the overall system models. Figures C.6 to C.30 cover the five individual diagrams of each member.','This appendix provides insertion space for the 25 individual diagrams built in draw.io. Figures C.1 to C.25 cover five diagrams for each member: Use Case, Entity Relationship, Activity, Sequence and Class. Each individual diagram appears once, grouped by its member and component.')
# Remove exactly the five optional system diagram pages.
start=next(p._p for p in doc.paragraphs if p.style.name=='Heading 2' and p.text=='Overall use case diagram')
end=next(p._p for p in doc.paragraphs if p.style.name=='Heading 2' and p.text=='Conversational Shopping Agent')
body=doc.element.body;children=list(body);a=children.index(start);b=children.index(end)
assert a<b
for element in children[a:b]:body.remove(element)
# Update individual captions, their locked SEQ caches, and their prose references.
# Generated TOC/list caches are refreshed by Word after editing.
for el in doc.element.body.xpath('.//w:t'):
    if el.text:
        el.text=re.sub(r'\bC\.(\d+)\b',lambda m:'C.'+str(int(m.group(1))-5) if int(m.group(1))>=6 else m.group(0),el.text)
# Restore the explicit range in the appendix introduction (already newly numbered).
for p in doc.paragraphs:
    if p.text.startswith('This appendix provides insertion space for the 25 individual diagrams'):
        p.text=p.text.replace('Figures C.1 to C.20','Figures C.1 to C.25')
doc.save(OUT/'AgentPay_Nexus_Interim_Report.docx')
slots=json.loads((BASE/'UML_Insertion_Guide.json').read_text())
slots=[s for s in slots if s['figure'].startswith('C.') and int(s['figure'][2:])>=6]
assert len(slots)==25
for s in slots:s['figure']='C.'+str(int(s['figure'][2:])-5)
(OUT/'UML_Insertion_Guide.json').write_text(json.dumps(slots,indent=2),encoding='utf-8')
lines=['# Individual UML insertion guide','','The report contains only the 25 individual diagram spaces, each once. Insert the existing draw.io exports in these spaces, update Word fields, and export the PDF again.','','| Figure | Individual diagram | Existing editable file |','|---|---|---|']
modelbase=ROOT/'output/AgentPay_Nexus_Final_UML_Corrected'
for s in slots:
    src=modelbase/s['source'];assert src.exists()
    lines.append(f'| {s["figure"]} | {s["title"]} | [{src.name}]({src.as_posix()}) |')
(OUT/'UML_Insertion_Guide.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
check=(OUT/'Before_Submission.md').read_text(encoding='utf-8')
check=re.sub(r'^1\. Replace the 31 labelled diagram spaces:.*$', '1. Replace the 25 labelled individual diagram spaces, with each member\'s Use Case, ER, Activity, Sequence and Class diagram appearing once. There are no separate system diagram spaces. UML_Insertion_Guide.md and .json map Figures C.1 to C.25 to the existing editable files. The source draw.io files are preserved.',check,flags=re.M)
(OUT/'Before_Submission.md').write_text(check,encoding='utf-8')
d=Document(OUT/'AgentPay_Nexus_Interim_Report.docx')
frames=[t for t in d.tables if 'Space reserved for draw.io diagram' in ' '.join(c.text for row in t.rows for c in row.cells)]
assert len(frames)==25
caps=[p.text for p in d.paragraphs if p.style.name=='Caption' and p.text.startswith('Figure C.')]
assert len(caps)==25
assert [int(re.match(r'Figure C\.(\d+):',s).group(1)) for s in caps]==list(range(1,26))
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==v for p,v in originals.items())
print('UPDATED',OUT,'individual spaces:',len(frames))
