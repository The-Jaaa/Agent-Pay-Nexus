from pathlib import Path
from PIL import Image, ImageDraw

src = Path(r"C:\Users\USER\Documents\ChatGPT\proj\output\AgentPay_Nexus_AP2_Corrected_Final\diagram_exports\png")
out = Path(r"C:\Users\USER\Documents\ChatGPT\proj\tmp\final_ap2_correction\sheets")
out.mkdir(parents=True, exist_ok=True)

groups = {
    "shopping": ["Figure_C.1_Shopping_Agent_Use_Case", "Figure_C.3_Shopping_Agent_Activity", "Figure_C.4_Shopping_Agent_Sequence", "Figure_C.5_Shopping_Agent_Class"],
    "merchant": ["Figure_C.8_Merchant_Activity", "Figure_C.9_Merchant_Sequence", "Figure_C.10_Merchant_Class"],
    "wallet": ["Figure_C.11_Wallet_Use_Case", "Figure_C.13_Wallet_Activity", "Figure_C.14_Wallet_Sequence", "Figure_C.15_Wallet_Class"],
}

for group, stems in groups.items():
    cards = []
    for stem in stems:
        img = Image.open(src / f"{stem}.png").convert("RGB")
        img.thumbnail((1400, 1600), Image.Resampling.LANCZOS)
        card = Image.new("RGB", (1440, 1660), "white")
        card.paste(img, ((1440 - img.width)//2, 45))
        ImageDraw.Draw(card).text((20, 15), stem, fill="black")
        cards.append(card)
    cols = 2
    rows = (len(cards) + 1) // 2
    sheet = Image.new("RGB", (cols*1440, rows*1660), "white")
    for i, card in enumerate(cards):
        sheet.paste(card, ((i%2)*1440, (i//2)*1660))
    sheet.save(out / f"{group}.png")
    print(out / f"{group}.png")
