from pathlib import Path
from PIL import Image, ImageOps, ImageDraw

src=Path(r"C:\Users\USER\Documents\ChatGPT\proj\tmp\ui_report_update\final_render")
out=src/'sheets'; out.mkdir(exist_ok=True)
pages=sorted(src.glob('page-*.png'))
thumb_w,thumb_h=520,735
for start in range(0,len(pages),6):
    group=pages[start:start+6]
    canvas=Image.new('RGB',(thumb_w*3,thumb_h*2),(210,210,210))
    for j,p in enumerate(group):
        im=Image.open(p).convert('RGB')
        im.thumbnail((thumb_w-10,thumb_h-24))
        x=(j%3)*thumb_w+(thumb_w-im.width)//2
        y=(j//3)*thumb_h+22
        canvas.paste(im,(x,y))
        d=ImageDraw.Draw(canvas)
        d.text(((j%3)*thumb_w+8,(j//3)*thumb_h+4),f"Page {start+j+1}",fill=(0,0,0))
    canvas.save(out/f"sheet_{start+1:02d}_{start+len(group):02d}.png")
print(len(pages), len(list(out.glob('*.png'))))
