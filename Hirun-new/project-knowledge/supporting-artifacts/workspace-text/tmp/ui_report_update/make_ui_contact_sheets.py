from pathlib import Path
from zipfile import ZipFile
from PIL import Image, ImageOps, ImageDraw
import io

root = Path(r"C:\Users\USER\Documents\ChatGPT\proj\tmp\ui_report_update")
docx = Path(r"C:\Users\USER\Downloads\AgentPay_Nexus_Interim_Report_UI_Updated.docx")
handoff = root / "handoff" / "AgentPay_Nexus_Presentation_Assets"

def sheet(items, out, cols=3, cell=(480, 400)):
    rows = (len(items) + cols - 1)//cols
    canvas = Image.new("RGB", (cols*cell[0], rows*cell[1]), "white")
    draw = ImageDraw.Draw(canvas)
    for i,(label,im) in enumerate(items):
        im = im.convert("RGB")
        thumb = ImageOps.contain(im, (cell[0]-20, cell[1]-45))
        x=(i%cols)*cell[0]+(cell[0]-thumb.width)//2
        y=(i//cols)*cell[1]+30+(cell[1]-45-thumb.height)//2
        canvas.paste(thumb,(x,y))
        draw.text(((i%cols)*cell[0]+8,(i//cols)*cell[1]+7),label,fill="black")
    canvas.save(out)

with ZipFile(docx) as z:
    media=[]
    for n in range(1,13):
        name=f"word/media/image{n}.png"
        media.append((f"image{n}",Image.open(io.BytesIO(z.read(name))).copy()))
sheet(media, root/"docx_ui_media_contact.png")

assets=[]
for p in sorted(handoff.rglob("*.png")):
    if "Contact" in p.name or "Logo" in p.name: continue
    assets.append((p.stem,Image.open(p).copy()))
sheet(assets, root/"handoff_ui_contact.png")
