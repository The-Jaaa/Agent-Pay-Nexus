from pathlib import Path
import subprocess

pdf=Path(r"C:\Users\USER\Downloads\AgentPay_Nexus_Interim_Report_Diagrams_Cleaned.pdf")
out=Path(r"C:\Users\USER\Documents\ChatGPT\proj\tmp\guideline_page_fix\baseline_render")
out.mkdir(parents=True,exist_ok=True)
exe=Path(r"C:\Users\USER\.cache\codex-runtimes\codex-primary-runtime\dependencies\native\poppler\Library\bin\pdftoppm.exe")
subprocess.run([str(exe),'-r','120','-png',str(pdf),str(out/'page')],check=True)
print(len(list(out.glob('page-*.png'))))
