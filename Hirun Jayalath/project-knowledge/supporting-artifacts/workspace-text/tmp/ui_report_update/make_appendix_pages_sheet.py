from pathlib import Path
from PIL import Image, ImageOps, ImageDraw

root=Path(r"C:\Users\USER\Documents\ChatGPT\proj\tmp\ui_report_update\colour_appendix_render")
items=[]
for p in sorted(root.glob("page-*.png")):
    items.append((p.stem,Image.open(p).convert("RGB")))
cell=(430,620); cols=3; rows=(len(items)+cols-1)//cols
canvas=Image.new("RGB",(cell[0]*cols,cell[1]*rows),"#dddddd")
draw=ImageDraw.Draw(canvas)
for i,(label,im) in enumerate(items):
    thumb=ImageOps.contain(im,(cell[0]-20,cell[1]-35),Image.Resampling.LANCZOS)
    x=(i%cols)*cell[0]+(cell[0]-thumb.width)//2
    y=(i//cols)*cell[1]+25
    canvas.paste(thumb,(x,y))
    draw.text(((i%cols)*cell[0]+8,(i//cols)*cell[1]+5),label,fill="black")
out=root/"contact.png"; canvas.save(out); print(out)
