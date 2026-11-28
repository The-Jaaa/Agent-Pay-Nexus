import re
from docx import Document
import pdfplumber

docx_path = r"C:\Users\USER\Documents\ChatGPT\proj\output\AgentPay_Nexus_Interim_Report_Submission_Ready\AgentPay_Nexus_Interim_Report_Submission_Ready.docx"
pdf_path = r"C:\Users\USER\Documents\ChatGPT\proj\output\AgentPay_Nexus_Interim_Report_Submission_Ready\AgentPay_Nexus_Interim_Report_Submission_Ready.pdf"

doc = Document(docx_path)
paras = [p.text.strip() for p in doc.paragraphs]

# Abstract block.
start = paras.index("Abstract")
end = paras.index("Table of Contents")
abstract = "\n".join(p for p in paras[start + 1:end] if p)
print("ABSTRACT")
print(abstract)
print("ABSTRACT_CITATIONS", re.findall(r"\[(\d+(?:\s*,\s*\d+)*)\]", abstract))

# Body citation coverage, including grouped citations such as [7, 12].
refs_start = paras.index("References")
body = "\n".join(paras[:refs_start])
cited = set()
for group in re.findall(r"\[([0-9,\s\-]+)\]", body):
    for token in [t.strip() for t in group.split(",")]:
        if "-" in token:
            a, b = [int(x.strip()) for x in token.split("-", 1)]
            cited.update(range(a, b + 1))
        elif token.isdigit():
            cited.add(int(token))
print("CITED_REFERENCES", sorted(cited))
print("MISSING_REFERENCES", sorted(set(range(1, 15)) - cited))

# Required Appendix A names and one-page placement from PDF text.
names = ["Jayalath", "Dahamsa", "Seneviratne", "Udeshika", "Kamburawala"]
with pdfplumber.open(pdf_path) as pdf:
    print("PDF_PAGES", len(pdf.pages))
    for name in names:
        matches = []
        for n, page in enumerate(pdf.pages, 1):
            if name.lower() in (page.extract_text() or "").lower():
                matches.append(n)
        print("NAME_PAGES", name, matches)
