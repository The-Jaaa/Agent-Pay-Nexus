import pdfplumber

path = r"C:\Users\USER\Documents\ChatGPT\proj\output\AgentPay_Nexus_AP2_Corrected_Final\report\AgentPay_Nexus_Interim_Report_AP2_Corrected.pdf"
needles = [
    "AP2 v0.2.0 human-present flow",
    "corrected UML distinguishes",
    "blob/v0.2.0/docs/ap2/specification.md",
    "Figure C.1:", "Figure C.3:", "Figure C.4:", "Figure C.5:",
    "Figure C.8:", "Figure C.9:", "Figure C.10:", "Figure C.11:",
    "Figure C.13:", "Figure C.14:", "Figure C.15:",
]
with pdfplumber.open(path) as pdf:
    for num, page in enumerate(pdf.pages, 1):
        text = page.extract_text() or ""
        hits = [needle for needle in needles if needle in text]
        if hits:
            print(num, hits)
