from pathlib import Path
from copy import deepcopy
import json
from docx import Document
from docx.shared import Inches,Pt
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/AgentPay_Nexus_Interim_Report_Academic_Revision'
QA=ROOT/'tmp/interim_academic_revision'
path=OUT/'AgentPay_Nexus_Interim_Report_Revised.docx'
d=Document(path)
assert len(d.sections)==3,'Insert exactly once'
heading=next(p for p in d.paragraphs if p.text=='5.4 Component design responsibilities')
interaction=next(p for p in d.paragraphs if p.text.startswith('The Shopping Agent coordinates the purchase request'))
interaction.text='Figure 5.1 shows the proposed component architecture. '+interaction.text
explanation=heading.insert_paragraph_before('The Web Client and identity controls support the five component areas. The language-model provider sits outside the system boundary, while the application uses its proposed adapter for intent interpretation. The transaction and audit stores show logical responsibilities; the figure does not confirm separate deployed databases or a finalized physical schema. Dashed arrows indicate that the source uses a capability of the target, rather than the order in which messages execute. The overview condenses labels from the existing component model; component responsibilities are described below.')

portrait=deepcopy(d.element.body.sectPr)
landscape=deepcopy(portrait)
size=landscape.find(qn('w:pgSz'));w=size.get(qn('w:w'));h=size.get(qn('w:h'))
size.set(qn('w:w'),h);size.set(qn('w:h'),w);size.set(qn('w:orient'),'landscape')
for sp in [portrait,landscape]:
    tp=sp.find(qn('w:type'))
    if tp is None:tp=OxmlElement('w:type');sp.insert(0,tp)
    tp.set(qn('w:val'),'nextPage')
# The original main section begins at 1; only its first (portrait) portion keeps
# that restart. Both following sections continue the same Arabic numbering.
for sp in [landscape,d.element.body.sectPr]:
    num=sp.find(qn('w:pgNumType'))
    if num is not None:num.attrib.pop(qn('w:start'),None)
break_before=heading.insert_paragraph_before()
break_before._p.get_or_add_pPr().append(portrait)
image=heading.insert_paragraph_before()
image.alignment=WD_ALIGN_PARAGRAPH.CENTER
image.paragraph_format.line_spacing=1
image.paragraph_format.space_before=Pt(0);image.paragraph_format.space_after=Pt(6)
image.paragraph_format.keep_with_next=True
image.add_run().add_picture(str(OUT/'Architecture/Component_Architecture_Report_View.png'),width=Inches(9.10))
caption=heading.insert_paragraph_before(style='Caption')
caption.alignment=WD_ALIGN_PARAGRAPH.CENTER
caption.paragraph_format.line_spacing=1
caption.paragraph_format.space_before=Pt(0);caption.paragraph_format.space_after=Pt(0)
caption.add_run('Figure ')
field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),' SEQ Figure \\* ARABIC ');field.set(qn('w:fldLock'),'1')
r=OxmlElement('w:r');t=OxmlElement('w:t');t.text='5.1';r.append(t);field.append(r);caption._p.append(field)
caption.add_run(': Proposed component architecture from the existing model')
break_after=heading.insert_paragraph_before()
break_after._p.get_or_add_pPr().append(landscape)

# Add only resource requirements already stated in the final proposal.
resource=next(p for p in d.paragraphs if p.text.startswith('Table 3.1 summarizes the selected test tools'))
resource.text='Table 3.1 summarizes the selected test tools and intended evidence. They remain part of the implementation and evaluation plan. The proposal assumes a Windows or Linux development computer with at least 8 GB of memory, with 16 GB recommended, internet access and the selected development tools. Language-model availability and cost still need confirmation [2]. These are proposed resources, not a record of a measured test environment.'
d.save(path)
(QA/'architecture_insertion.json').write_text(json.dumps({'user_approval':'Yes, add that picture','figure':'5.1','placement':'Chapter 5, Section 5.3, landscape A4 page','added_paragraphs':6,'individual_spaces':25,'additional_resource_information':'Verified proposal resource requirements; no new technology or measured environment.'},indent=2),encoding='utf-8')
print('Inserted existing architecture overview; sections:',len(d.sections),'inline images:',len(d.inline_shapes))
