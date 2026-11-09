"""Small layout repairs after reviewing the first native PDF export."""
from pathlib import Path
from docx import Document
from docx.shared import Inches
import json
ROOT=Path(__file__).resolve().parents[1]
path=ROOT/'output/AgentPay_Nexus_Interim_Report_Academic_Revision/AgentPay_Nexus_Interim_Report_Revised.docx'
d=Document(path)
# Avoid a reference page containing only the final entry. Balance the two pages.
refs=[p for p in d.paragraphs if p.text.startswith('[9] OpenAI.')]
assert len(refs)==1
refs[0].paragraph_format.page_break_before=True
# Keep this scenario-matrix introduction together rather than leaving its last
# two lines above the table on the next page.
ps=[p for p in d.paragraphs if p.text.startswith('Table E.2 records proposed test scenarios')]
assert len(ps)==1
ps[0].paragraph_format.keep_together=True
# Give "administration" sufficient width; retain every table cell's text.
t=d.tables[5]
assert t.cell(0,0).text=='Area'
widths=[1.22,2.38,2.10]
for col,w in zip(t.columns,widths):col.width=Inches(w)
for row in t.rows:
    for c,w in zip(row.cells,widths):c.width=Inches(w)
d.save(path)
(ROOT/'tmp/interim_academic_revision/layout_repairs.json').write_text(json.dumps([
 'Balanced references across two pages by starting entry 9 on the second page.',
 'Kept the Appendix E scenario-matrix introductory paragraph together.',
 'Widened the prototype coverage table Area column to avoid splitting administration within a word.'
],indent=2),encoding='utf-8')
print('Layout repaired in revised copy only')
