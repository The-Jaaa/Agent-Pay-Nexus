from pathlib import Path
from PIL import Image, ImageChops

root = Path(r"C:\Users\USER\Documents\ChatGPT\proj\tmp\final_ap2_correction")
for page in [5,22,34,62,70,71,72,73]:
    a = Image.open(root / "baseline_render" / f"page-{page:02d}.png").convert("RGB")
    b = Image.open(root / "pdf_render" / f"page-{page:02d}.png").convert("RGB")
    d = ImageChops.difference(a,b)
    print(page, a.size, d.getbbox())
    if d.getbbox():
        x0,y0,x1,y1=d.getbbox()
        pad=20
        crop_box=(max(0,x0-pad),max(0,y0-pad),min(a.width,x1+pad),min(a.height,y1+pad))
        sheet=Image.new("RGB", ((crop_box[2]-crop_box[0])*2+10,crop_box[3]-crop_box[1]), "white")
        sheet.paste(a.crop(crop_box),(0,0))
        sheet.paste(b.crop(crop_box),(crop_box[2]-crop_box[0]+10,0))
        sheet.save(root / f"diff-page-{page}.png")
