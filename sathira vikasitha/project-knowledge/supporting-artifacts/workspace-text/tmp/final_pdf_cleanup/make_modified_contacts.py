from pathlib import Path
from PIL import Image, ImageDraw

src = Path(r"C:\Users\USER\Documents\ChatGPT\proj\tmp\final_pdf_cleanup\render")
out = Path(r"C:\Users\USER\Documents\ChatGPT\proj\tmp\final_pdf_cleanup\contacts")
out.mkdir(parents=True, exist_ok=True)
pages = [7, 13, 23, 27, 28, 32] + list(range(50, 76))

for group_index in range(0, len(pages), 4):
    group = pages[group_index:group_index + 4]
    sheet = Image.new("RGB", (1000, 1420), "white")
    for i, page in enumerate(group):
        im = Image.open(src / f"page-{page}.png").convert("RGB")
        im.thumbnail((480, 680))
        cell = Image.new("RGB", (500, 710), "white")
        cell.paste(im, ((500 - im.width) // 2, 25))
        ImageDraw.Draw(cell).text((10, 6), f"PDF page {page}", fill="black")
        sheet.paste(cell, ((i % 2) * 500, (i // 2) * 710))
    sheet.save(out / f"modified_{group_index // 4 + 1}.png")

