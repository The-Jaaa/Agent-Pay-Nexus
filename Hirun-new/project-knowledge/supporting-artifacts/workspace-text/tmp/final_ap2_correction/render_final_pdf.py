from pathlib import Path
import subprocess

root = Path(r"C:\Users\USER\Documents\ChatGPT\proj")
pdf = root / "output" / "AgentPay_Nexus_AP2_Corrected_Final" / "report" / "AgentPay_Nexus_Interim_Report_AP2_Corrected.pdf"
out = root / "tmp" / "final_ap2_correction" / "pdf_render"
out.mkdir(parents=True, exist_ok=True)
for p in out.glob("page-*.png"):
    p.unlink()
exe = Path(r"C:\Users\USER\.cache\codex-runtimes\codex-primary-runtime\dependencies\native\poppler\Library\bin\pdftoppm.exe")
subprocess.run([str(exe), "-r", "120", "-png", str(pdf), str(out / "page")], check=True)
pages = sorted(out.glob("page-*.png"))
print(f"Rendered {len(pages)} pages")
