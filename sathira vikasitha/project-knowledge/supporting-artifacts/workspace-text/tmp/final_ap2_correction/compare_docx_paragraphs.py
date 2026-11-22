from pathlib import Path
import zipfile
from lxml import etree

root=Path(r"C:\Users\USER\Documents\ChatGPT\proj\output")
base=root/"AgentPay_Nexus_Interim_Report_Submission_Ready"/"AgentPay_Nexus_Interim_Report_Submission_Ready.docx"
final=root/"AgentPay_Nexus_AP2_Corrected_Final"/"report"/"AgentPay_Nexus_Interim_Report_AP2_Corrected.docx"
NS={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
def paragraphs(path):
    with zipfile.ZipFile(path) as z:
        doc=etree.fromstring(z.read('word/document.xml'))
    return [''.join(p.xpath('.//w:t/text()',namespaces=NS)) for p in doc.xpath('.//w:p',namespaces=NS)]
a=paragraphs(base); b=paragraphs(final)
print('paragraph_counts',len(a),len(b))
if len(a)!=len(b): raise SystemExit(1)
changed=[(i,x,y) for i,(x,y) in enumerate(zip(a,b)) if x!=y]
print('changed_count',len(changed))
for i,x,y in changed:
    print(f'INDEX {i}\nOLD: {x}\nNEW: {y}\n')
