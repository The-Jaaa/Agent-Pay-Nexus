from pathlib import Path
import subprocess

pdf = Path(r"C:\Users\USER\Downloads\AgentPay_Nexus_Interim_Report_UI_Colour.pdf")
out = Path(r"C:\Users\USER\Documents\ChatGPT\proj\tmp\ui_report_update\colour_appendix_render")
out.mkdir(parents=True, exist_ok=True)
for old in out.glob("page-*.png"):
    old.unlink()
exe = Path(r"C:\Users\USER\.cache\codex-runtimes\codex-primary-runtime\dependencies\native\poppler\Library\bin\pdftoppm.exe")
subprocess.run([str(exe), "-f", "78", "-l", "88", "-r", "120", "-png", str(pdf), str(out / "page")], check=True)
print("\n".join(str(p) for p in sorted(out.glob("*.png"))))
