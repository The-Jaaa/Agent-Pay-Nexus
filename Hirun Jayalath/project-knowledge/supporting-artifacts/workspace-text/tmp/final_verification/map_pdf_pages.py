import re
import pdfplumber

path = r"C:\Users\USER\Documents\ChatGPT\proj\output\AgentPay_Nexus_Interim_Report_Submission_Ready\AgentPay_Nexus_Interim_Report_Submission_Ready.pdf"
needles = [
    "4.3 Normal purchase journey",
    "7.3 Interpretation of current results",
    "Individual's Contribution to the Project",
    "Secure Wallet",
    "Merchant and Cart",
    "AP2 Mandates",
    "CheckoutMandate",
]
with pdfplumber.open(path) as pdf:
    for page_num, page in enumerate(pdf.pages, 1):
        text = page.extract_text() or ""
        hits = [n for n in needles if n.lower() in text.lower()]
        if hits:
            print(f"PAGE {page_num}: {hits}")
            for line in text.splitlines():
                if any(n.lower() in line.lower() for n in needles):
                    print("  " + line)
