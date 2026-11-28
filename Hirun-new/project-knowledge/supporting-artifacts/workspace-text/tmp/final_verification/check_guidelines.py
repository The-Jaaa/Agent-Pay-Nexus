from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from pypdf import PdfReader


ROOT = Path(r"C:\Users\USER\Documents\ChatGPT\proj")
DOCX = ROOT / "output/AgentPay_Nexus_Interim_Report_Submission_Ready/AgentPay_Nexus_Interim_Report_Submission_Ready.docx"
PDF = DOCX.with_suffix(".pdf")
d = Document(DOCX)
r = PdfReader(PDF)

print("pages", len(r.pages))
for i, sec in enumerate(d.sections):
    print(
        "section", i,
        "size", round(sec.page_width.inches, 2), round(sec.page_height.inches, 2),
        "margins", round(sec.left_margin.inches, 2), round(sec.top_margin.inches, 2), round(sec.right_margin.inches, 2), round(sec.bottom_margin.inches, 2),
    )

for name in ["Normal", "Heading 1", "Heading 2", "Heading 3", "Caption"]:
    s = d.styles[name]
    print(
        "style", name,
        "font", s.font.name,
        "size", s.font.size.pt if s.font.size else None,
        "bold", s.font.bold,
        "spacing", s.paragraph_format.line_spacing,
    )

headings = [(i, p.text, p.style.name) for i, p in enumerate(d.paragraphs) if p.style.name.startswith("Heading")]
chapter_starts = [(i, t) for i, t, s in headings if s == "Heading 1" and t.startswith("Chapter ")]
for i, title in chapter_starts:
    chapter_no = title.split()[1].split("\n")[0]
    later = [t for j, t, s in headings if j > i and (not t.startswith("Chapter ") or j == i)]
    intro = any(t == f"{chapter_no}.1 Introduction" for j, t, s in headings if j > i)
    summary = any(t.startswith(f"{chapter_no}.") and t.endswith("Summary") for j, t, s in headings if j > i)
    print("chapter", chapter_no, "intro", intro, "summary", summary)

print("preliminary_headings", [p.text for p in d.paragraphs if p.text in ["Abstract", "Table of Contents", "List of Figures", "List of Tables"]])
for page in range(1, 12):
    text = (r.pages[page-1].extract_text() or "").strip().replace("\n", " | ")
    print("front_page", page, text[:160])

ref_start = next(i for i, p in enumerate(d.paragraphs) if p.text == "References")
app_a_start = next(i for i, p in enumerate(d.paragraphs) if p.text.startswith("Appendix A\n"))
refs = [p.text for p in d.paragraphs[ref_start+1:app_a_start] if re.match(r"^\[\d+\]", p.text)]
print("reference_count", len(refs))
print("reference_first_authors", [re.sub(r"^\[\d+\]\s*", "", x).split(".")[0] for x in refs])
body_text = "\n".join(p.text for p in d.paragraphs[:ref_start])
for n in range(1, len(refs)+1):
    print("citation", n, len(re.findall(rf"\[{n}\]", body_text)))

for letter in "BCDE":
    print("appendix_cited", letter, f"Appendix {letter}" in body_text)

print("caption_paragraphs", sum(p.style.name == "Caption" for p in d.paragraphs))
print("tables", len(d.tables))
