from __future__ import annotations

import html
import re
from pathlib import Path

from docx import Document
from lxml import etree
from pypdf import PdfReader


ROOT = Path(r"C:\Users\USER\Documents\ChatGPT\proj")
REPORT = ROOT / "output/AgentPay_Nexus_Interim_Report_Submission_Ready/AgentPay_Nexus_Interim_Report_Submission_Ready.docx"
PROPOSAL = Path(r"C:\Users\USER\Desktop\30_AgentOps_Final Proposal.pdf")
GUIDELINES = Path(r"C:\Users\USER\Desktop\Guidelines to Prepare the Interim Report.pdf")
DRAWIO = ROOT / "tmp/final_uml_insertion/extracted"


def print_docx_section(doc: Document, start: str, end: str) -> None:
    active = False
    for i, p in enumerate(doc.paragraphs):
        if p.text == start:
            active = True
        if active:
            print(i, p.style.name, p.text)
        if active and p.text == end:
            break


def clean(value: str | None) -> str:
    if not value:
        return ""
    value = re.sub(r"<br\s*/?>", " | ", value, flags=re.I)
    value = re.sub(r"<[^>]+>", "", value)
    return " ".join(html.unescape(value).split())


def print_diagram(path: Path) -> None:
    root = etree.parse(str(path)).getroot()
    print("DRAWIO FILE", path.name)
    for diagram in root.findall("diagram"):
        print("PAGE", diagram.get("name"))
        for cell in diagram.xpath(".//mxCell"):
            value = clean(cell.get("value"))
            if not value:
                continue
            print(
                " CELL",
                cell.get("id"),
                "VALUE=", repr(value),
                "SOURCE=", cell.get("source"),
                "TARGET=", cell.get("target"),
                "EDGE=", cell.get("edge"),
            )


doc = Document(REPORT)
print("=== SECTION 4.3 ===")
print_docx_section(doc, "4.3 Checkout evidence and approval boundary", "4.4 Payment authorization and idempotency")
print("=== SECTION 7.3 ===")
print_docx_section(doc, "7.3 Design findings and limitations", "7.4 Planned evaluation")
print("=== REFERENCES ===")
print_docx_section(doc, "References", "Appendix A\nIndividual's Contribution to the Project")
print("=== APPENDIX A ===")
print_docx_section(doc, "Appendix A\nIndividual's Contribution to the Project", "Appendix B\nRequirements and User Stories")

print("=== PROPOSAL TERM CONTEXT ===")
proposal_reader = PdfReader(PROPOSAL)
for page_no, page in enumerate(proposal_reader.pages, 1):
    text = (page.extract_text() or "").replace("\u00a0", " ")
    low = text.lower()
    if any(term in low for term in ["checkoutmandate", "checkout mandate", "paymentmandate", "payment mandate", "approval", "signature", "signed"]):
        print(f"--- PROPOSAL PAGE {page_no} ---")
        print(text)

print("=== GUIDELINES ===")
guide_reader = PdfReader(GUIDELINES)
for page_no, page in enumerate(guide_reader.pages, 1):
    print(f"--- GUIDELINE PAGE {page_no} ---")
    print(page.extract_text() or "")

print("=== MERCHANT DIAGRAMS ===")
print_diagram(DRAWIO / "02_Dahamsa_Merchant_Cart.drawio")
print("=== WALLET DIAGRAMS ===")
print_diagram(DRAWIO / "03_Seneviratne_Wallet_AP2.drawio")

