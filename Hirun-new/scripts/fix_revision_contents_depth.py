from pathlib import Path
from copy import deepcopy
from docx import Document
from docx.shared import Pt,RGBColor,Inches
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
ROOT=Path(__file__).resolve().parents[1]
p=ROOT/'output/AgentPay_Nexus_Interim_Report_Academic_Revision/AgentPay_Nexus_Interim_Report_Revised.docx'
d=Document(p)
if 'Continuation Heading' not in d.styles:
 s=d.styles.add_style('Continuation Heading',WD_STYLE_TYPE.PARAGRAPH)
 s.base_style=d.styles['Heading 3'];s.font.name='Times New Roman';s.font.size=Pt(12);s.font.bold=True;s.font.color.rgb=RGBColor(0,0,0)
 ol=OxmlElement('w:outlineLvl');ol.set(qn('w:val'),'9');s.element.get_or_add_pPr().append(ol)
for x in d.paragraphs:
 if x.style.name=='Heading 3' and not (x.text.startswith('5.4.') or x.text.startswith('US')):
  x.style=d.styles['Continuation Heading']
for f in d.element.body.xpath('.//w:instrText'):
 if 'TOC \\o "1-2"' in f.text:f.text=f.text.replace('"1-2"','"1-3"')
s=next((s for s in d.styles if s.name.lower()=='toc 3'),None)
if s is None:
 s=d.styles.add_style('TOC 3',WD_STYLE_TYPE.PARAGRAPH)
 s.base_style=next((s for s in d.styles if s.name.lower()=='toc 2'),d.styles['Normal'])
s.font.name='Times New Roman';s.font.size=Pt(12);s.font.color.rgb=RGBColor(0,0,0)
s.paragraph_format.left_indent=Inches(.30)
d.save(p)
print('Contents includes substantive third-level headings; continuation labels retain their appearance.')
