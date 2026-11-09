from pathlib import Path
from PIL import Image, ImageOps, ImageDraw

src = Path(r"C:\Users\USER\Documents\ChatGPT\proj\tmp\final_pdf_cleanup\render")
out = Path(r"C:\Users\USER\Documents\ChatGPT\proj\tmp\final_verification\sheets")
out.mkdir(parents=True, exist_ok=True)

groups = {
    "report_sections": [20, 21, 30, 33],
    "contributions": [37, 38, 39, 40, 41],
    "merchant_diagrams": [56, 57, 58, 59, 60],
    "wallet_diagrams": [61, 62, 63, 64, 65],
}

for name, nums in groups.items():
    thumbs = []
    for num in nums:
        img = Image.open(src / f"page-{num}.png").convert("RGB")
        img.thumbnail((900, 1250), Image.Resampling.LANCZOS)
        canvas = Image.new("RGB", (920, 1300), "white")
        canvas.paste(img, ((920-img.width)//2, 35))
        ImageDraw.Draw(canvas).text((15, 10), f"PDF page {num}", fill="black")
        thumbs.append(canvas)
    cols = 2
    rows = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols*920, rows*1300), "white")
    for i, thumb in enumerate(thumbs):
        sheet.paste(thumb, ((i%cols)*920, (i//cols)*1300))
    sheet.save(out / f"{name}.png")
    print(out / f"{name}.png")
