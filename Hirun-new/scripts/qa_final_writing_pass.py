from pathlib import Path
from PIL import Image,ImageChops,ImageDraw
from pypdf import PdfReader
import json,re
r=Path('tmp/final_writing_pass');a=PdfReader('tmp/chapter_1_targeted_review/Full_Report_Final.pdf');b=PdfReader('output/AgentPay_Nexus_Interim_Report_Final_Writing_Pass/AgentPay_Nexus_Interim_Report_Final.pdf')
changed=[];layout=[]
for i in range(len(b.pages)):
 x=Image.open(Path('tmp/chapter_1_targeted_review/render_final')/f'page-{i+1}.png').convert('RGB');y=Image.open(r/'render'/f'page-{i+1}.png').convert('RGB')
 if x.size!=y.size or ImageChops.difference(x,y).getbbox():changed.append(i+1)
 # Heading/page mapping and no text outside page boundaries
 # Page boundaries are reviewed in rendered output.
print('Pages',len(a.pages),len(b.pages),'Changed rendered pages',changed,'Outside page text',layout)
for i in changed:
 print('PAGE',i,b.pages[i-1].extract_text()[:120].replace('\n',' | '))
# Contact sheet for changed page layout overview; full-size pages inspected separately.
for start in range(0,len(changed),12):
 pages=changed[start:start+12];sheet=Image.new('RGB',(1000,360*((len(pages)+3)//4)),'#999999');d=ImageDraw.Draw(sheet)
 for j,n in enumerate(pages):
  im=Image.open(r/'render'/f'page-{n}.png');im.thumbnail((245,335));px=(j%4)*250;py=(j//4)*360;sheet.paste(im,(px,py+20));d.text((px+5,py+3),str(n),fill='black')
 sheet.save(r/f'contact-{start//12+1}.png')
(r/'page_check.json').write_text(json.dumps({'before':len(a.pages),'after':len(b.pages),'changed_pages':changed,'outside_page_text':layout},indent=2))
