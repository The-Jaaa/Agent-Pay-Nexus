from pathlib import Path
from PIL import Image, ImageDraw

src = Path(r"C:\Users\USER\Documents\ChatGPT\proj\tmp\final_uml_insertion\render_final")
out = Path(r"C:\Users\USER\Documents\ChatGPT\proj\tmp\final_uml_insertion\contacts")
out.mkdir(parents=True, exist_ok=True)

for member in range(5):
    pages = list(range(51 + member * 5, 56 + member * 5))
    thumbs = []
    for page in pages:
        im = Image.open(src / f"page-{page}.png").convert("RGB")
        im.thumbnail((500, 710))
        canvas = Image.new("RGB", (520, 750), "white")
        x = (520 - im.width) // 2
        canvas.paste(im, (x, 30))
        ImageDraw.Draw(canvas).text((10, 8), f"PDF page {page} / Figure C.{page-50}", fill="black")
        thumbs.append(canvas)
    sheet = Image.new("RGB", (1040, 2250), "white")
    for i, im in enumerate(thumbs):
        sheet.paste(im, ((i % 2) * 520, (i // 2) * 750))
    sheet.save(out / f"member_{member+1}.png")

