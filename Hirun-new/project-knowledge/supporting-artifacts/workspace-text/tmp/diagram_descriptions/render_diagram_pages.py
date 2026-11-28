from pathlib import Path
import subprocess
from PIL import Image, ImageOps, ImageDraw
from pypdf import PdfReader

src=Path(r"C:\Users\USER\Documents\ChatGPT\proj\output\individual_contributions_focused_review\All_25_Individual_Diagrams.pdf")
out=Path(r"C:\Users\USER\Documents\ChatGPT\proj\tmp\diagram_descriptions\rendered")
out.mkdir(parents=True,exist_ok=True)
for p in out.glob('page-*.png'): p.unlink()
exe=Path(r"C:\Users\USER\.cache\codex-runtimes\codex-primary-runtime\dependencies\native\poppler\Library\bin\pdftoppm.exe")
subprocess.run([str(exe),'-r','110','-png',str(src),str(out/'page')],check=True)
pages=sorted(out.glob('page-*.png'))
print('PAGES',len(PdfReader(str(src)).pages),len(pages))
for batch in range(5):
    selected=pages[batch*5:(batch+1)*5]
    cell=(520,380); cols=2; rows=3
    canvas=Image.new('RGB',(cell[0]*cols,cell[1]*rows),'#d8d8d8')
    draw=ImageDraw.Draw(canvas)
    for i,p in enumerate(selected):
        im=Image.open(p).convert('RGB')
        thumb=ImageOps.contain(im,(cell[0]-20,cell[1]-35),Image.Resampling.LANCZOS)
        x=(i%cols)*cell[0]+(cell[0]-thumb.width)//2
        y=(i//cols)*cell[1]+25
        canvas.paste(thumb,(x,y))
        draw.text(((i%cols)*cell[0]+8,(i//cols)*cell[1]+5),p.stem,fill='black')
    dest=out/f'contact-{batch+1}.png'; canvas.save(dest); print(dest)
