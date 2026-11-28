from pathlib import Path
import subprocess

drawio = Path(r"C:\Users\USER\AppData\Local\Programs\draw.io\draw.io.exe")
src = Path(r"C:\Users\USER\Documents\ChatGPT\proj\output\AgentPay_Nexus_AP2_Corrected_Final\editable")
out_root = Path(r"C:\Users\USER\Documents\ChatGPT\proj\output\AgentPay_Nexus_AP2_Corrected_Final\diagram_exports")
png_dir = out_root / "png"
pdf_dir = out_root / "pdf"
png_dir.mkdir(parents=True, exist_ok=True)
pdf_dir.mkdir(parents=True, exist_ok=True)

targets = {
    "01_Jayalath_Shopping_Agent.drawio": {1: "Figure_C.1_Shopping_Agent_Use_Case", 3: "Figure_C.3_Shopping_Agent_Activity", 4: "Figure_C.4_Shopping_Agent_Sequence", 5: "Figure_C.5_Shopping_Agent_Class"},
    "02_Dahamsa_Merchant_Cart.drawio": {3: "Figure_C.8_Merchant_Activity", 4: "Figure_C.9_Merchant_Sequence", 5: "Figure_C.10_Merchant_Class"},
    "03_Seneviratne_Wallet_AP2.drawio": {1: "Figure_C.11_Wallet_Use_Case", 3: "Figure_C.13_Wallet_Activity", 4: "Figure_C.14_Wallet_Sequence", 5: "Figure_C.15_Wallet_Class"},
}

for filename, pages in targets.items():
    infile = src / filename
    for page_number, stem in pages.items():
        png = png_dir / f"{stem}.png"
        pdf = pdf_dir / f"{stem}.pdf"
        # draw.io v27.0.2+ uses one-based page indexes and does not reliably
        # replace an existing export, so remove the prior file first.
        png.unlink(missing_ok=True)
        pdf.unlink(missing_ok=True)
        page_index = page_number
        commands = [
            [str(drawio), "--export", "--format", "png", "--scale", "2", "--page-index", str(page_index), "--output", str(png), str(infile)],
            [str(drawio), "--export", "--format", "pdf", "--crop", "--page-index", str(page_index), "--output", str(pdf), str(infile)],
        ]
        for cmd in commands:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
            if result.returncode != 0:
                raise RuntimeError(f"Export failed: {cmd}\nSTDOUT: {result.stdout}\nSTDERR: {result.stderr}")
        print(stem, png.stat().st_size, pdf.stat().st_size)
