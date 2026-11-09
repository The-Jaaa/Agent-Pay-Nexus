from docx import Document
from docx.oxml.ns import qn

path = r"C:\Users\USER\Documents\ChatGPT\proj\output\AgentPay_Nexus_AP2_Corrected_Final\report\AgentPay_Nexus_Interim_Report_AP2_Corrected.docx"
doc = Document(path)
body = doc._body._element
active = False
seen_c = 0
for i, child in enumerate(body.iterchildren()):
    tag = child.tag.split('}')[-1]
    texts = child.xpath('.//w:t/text()')
    text = ''.join(texts).strip()
    drawings = child.xpath('.//w:drawing')
    if text.startswith('Appendix C'):
        seen_c += 1
        if seen_c == 2:
            active = True
    if active:
        print(i, tag, 'drawings='+str(len(drawings)), repr(text[:180]))
    if active and text.startswith('Appendix D'):
        break
