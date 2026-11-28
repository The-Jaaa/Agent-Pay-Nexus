from pathlib import Path
import difflib
from pypdf import PdfReader

root = Path(r"C:\Users\USER\Documents\ChatGPT\proj")
base = PdfReader(str(root / "output" / "AgentPay_Nexus_Interim_Report_Submission_Ready" / "AgentPay_Nexus_Interim_Report_Submission_Ready.pdf"))
final = PdfReader(str(root / "output" / "AgentPay_Nexus_AP2_Corrected_Final" / "report" / "AgentPay_Nexus_Interim_Report_AP2_Corrected.pdf"))
for page in [5, 20, 21, 22, 33, 34, 35, 51, 53, 54, 55, 58, 59, 60, 61, 62, 63, 64, 65, 70, 71, 72, 73]:
    a = (base.pages[page-1].extract_text() or "").splitlines()
    b = (final.pages[page-1].extract_text() or "").splitlines()
    diff = list(difflib.unified_diff(a, b, fromfile=f"baseline-p{page}", tofile=f"final-p{page}", lineterm=""))
    if diff:
        print("\n" + "="*18 + f" PAGE {page} " + "="*18)
        print("\n".join(diff[:300]))
