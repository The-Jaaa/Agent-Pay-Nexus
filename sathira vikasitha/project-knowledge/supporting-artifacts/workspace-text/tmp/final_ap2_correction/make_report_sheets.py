from pathlib import Path
from PIL import Image, ImageDraw

src = Path(r"C:\Users\USER\Documents\ChatGPT\proj\tmp\final_ap2_correction\pdf_render")
out = Path(r"C:\Users\USER\Documents\ChatGPT\proj\tmp\final_ap2_correction\report_sheets")
out.mkdir(parents=True, exist_ok=True)

groups = {
    "text": [20, 21, 33, 35],
    "shopping": [51, 53, 54, 55],
    "merchant_wallet1": [58, 59, 60, 61],
    "wallet2": [63, 64, 65],
}

for name, nums in groups.items():
    cards = []
    for num in nums:
        img = Image.open(src / f"page-{num:02d}.png").convert("RGB")
        img.thumbnail((850, 1200), Image.Resampling.LANCZOS)
        card = Image.new("RGB", (880, 1250), "white")
        card.paste(img, ((880-img.width)//2, 35))
        ImageDraw.Draw(card).text((15, 10), f"PDF page {num}", fill="black")
        cards.append(card)
    cols = 2
    rows = (len(cards)+1)//2
    sheet = Image.new("RGB", (cols*880, rows*1250), "white")
    for i, card in enumerate(cards):
        sheet.paste(card, ((i%2)*880, (i//2)*1250))
    sheet.save(out / f"{name}.png")
    print(out / f"{name}.png")
