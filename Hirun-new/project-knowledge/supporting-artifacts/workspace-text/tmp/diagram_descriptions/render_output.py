from pathlib import Path
import subprocess
from pypdf import PdfReader
from PIL import Image, ImageOps, ImageDraw

pdf=Path(r"C:\Users\USER\Documents\ChatGPT\proj\output\AgentPay_Nexus_Diagram_Descriptions\AgentPay_Nexus_25_Diagram_Descriptions_and_Assumptions.pdf")
out=Path(r"C:\Users\USER\Documents\ChatGPT\proj\tmp\diagram_descriptions\output_render")
out.mkdir(parents=True,exist_ok=True)
for p in out.glob('page-*.png'): p.unlink()
exe=Path(r"C:\Users\USER\.cache\codex-runtimes\codex-primary-runtime\dependencies\native\poppler\Library\bin\pdftoppm.exe")
subprocess.run([str(exe),'-r','150','-png',str(pdf),str(out/'page')],check=True)
pages=sorted(out.glob('page-*.png'))
print('PAGES',len(PdfReader(str(pdf)).pages),len(pages))
for batch,start in enumerate(range(0,len(pages),6),1):
    selected=pages[start:start+6]
    cell=(460,650); cols=3; rows=2
    canvas=Image.new('RGB',(cell[0]*cols,cell[1]*rows),'#d8d8d8')
    draw=ImageDraw.Draw(canvas)
    for i,p in enumerate(selected):
        im=Image.open(p).convert('RGB')
        thumb=ImageOps.contain(im,(cell[0]-20,cell[1]-35),Image.Resampling.LANCZOS)
        x=(i%cols)*cell[0]+(cell[0]-thumb.width)//2
        y=(i//cols)*cell[1]+25
        canvas.paste(thumb,(x,y))
        draw.text(((i%cols)*cell[0]+8,(i//cols)*cell[1]+5),p.stem,fill='black')
    dest=out/f'contact-{batch}.png'; canvas.save(dest); print(dest)
