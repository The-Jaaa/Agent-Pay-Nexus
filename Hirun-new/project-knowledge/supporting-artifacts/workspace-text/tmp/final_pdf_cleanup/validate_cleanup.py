from __future__ import annotations

import hashlib
import zipfile
from pathlib import Path

from docx import Document
from PIL import Image, ImageChops, ImageStat
from pypdf import PdfReader


ROOT = Path(r"C:\Users\USER\Documents\ChatGPT\proj")
BASE_DOCX = ROOT / "output/AgentPay_Nexus_Interim_Report_With_UML/AgentPay_Nexus_Interim_Report_With_UML.docx"
BASE_PDF = ROOT / "output/AgentPay_Nexus_Interim_Report_With_UML/AgentPay_Nexus_Interim_Report_With_UML.pdf"
FINAL_DOCX = ROOT / "output/AgentPay_Nexus_Interim_Report_Submission_Ready/AgentPay_Nexus_Interim_Report_Submission_Ready.docx"
FINAL_PDF = ROOT / "output/AgentPay_Nexus_Interim_Report_Submission_Ready/AgentPay_Nexus_Interim_Report_Submission_Ready.pdf"
BASE_RENDER = ROOT / "tmp/final_uml_insertion/render_final"
FINAL_RENDER = ROOT / "tmp/final_pdf_cleanup/render"

base_doc = Document(BASE_DOCX)
final_doc = Document(FINAL_DOCX)

base_paras = [p.text for p in base_doc.paragraphs]
final_paras = [p.text for p in final_doc.paragraphs]
changed_paragraphs = [i for i, (a, b) in enumerate(zip(base_paras, final_paras)) if a != b]
print("paragraph_counts", len(base_paras), len(final_paras))
print("changed_paragraphs", changed_paragraphs)
print("changed_paragraph_count", len(changed_paragraphs))

expected_changed = {120, 214, 277, 303, 308, 460, 461, 462}
expected_changed.update(range(464, 537, 3))
print("paragraph_change_set_matches", set(changed_paragraphs) == expected_changed)

bad_phrases = [
    "Reserved UML Diagram Spaces",
    "diagram spaces",
    "preserves spaces for the 25 individual",
    "is reserved for the diagram showing",
    "Space reserved for draw.io diagram",
    "Insert the final export",
    "The empty frames still need",
    "Insert final diagram exports",
    "After insertion, update the contents",
]
all_text = "\n".join(final_paras)
all_text += "\n" + "\n".join(
    cell.text for table in final_doc.tables for row in table.rows for cell in row.cells
)
for phrase in bad_phrases:
    print("outdated_phrase", repr(phrase), all_text.lower().count(phrase.lower()))

print("toc_title_present", any(p.text.startswith("Appendix C Individual UML and ER Diagrams\t40") for p in final_doc.paragraphs))
print("appendix_heading_present", any(p.text == "Appendix C\nIndividual UML and ER Diagrams" for p in final_doc.paragraphs))
print("illustrates_descriptions", sum("Figure C." in p.text and " illustrates " in p.text for p in final_doc.paragraphs))
print("placeholder_tables", sum("Space reserved for draw.io diagram" in t.cell(0, 0).text for t in final_doc.tables))
print("tables_with_drawings", sum(bool(t._tbl.xpath(".//w:drawing")) for t in final_doc.tables))

with zipfile.ZipFile(BASE_DOCX) as zf:
    base_svg = sorted(
        hashlib.sha256(zf.read(n)).hexdigest()
        for n in zf.namelist()
        if n.startswith("word/media/") and n.lower().endswith(".svg")
    )
with zipfile.ZipFile(FINAL_DOCX) as zf:
    print("final_docx_zip_test", zf.testzip())
    final_svg = sorted(
        hashlib.sha256(zf.read(n)).hexdigest()
        for n in zf.namelist()
        if n.startswith("word/media/") and n.lower().endswith(".svg")
    )
print("svg_counts", len(base_svg), len(final_svg))
print("svg_hashes_identical", base_svg == final_svg)

base_pdf = PdfReader(BASE_PDF)
final_pdf = PdfReader(FINAL_PDF)
print("pdf_page_counts", len(base_pdf.pages), len(final_pdf.pages))

text_changed_pages = []
raster_changed_pages = []
for page in range(1, 90):
    a_text = (base_pdf.pages[page - 1].extract_text() or "").strip()
    b_text = (final_pdf.pages[page - 1].extract_text() or "").strip()
    if a_text != b_text:
        text_changed_pages.append(page)

    a = Image.open(BASE_RENDER / f"page-{page}.png").convert("RGB")
    b = Image.open(FINAL_RENDER / f"page-{page}.png").convert("RGB")
    diff = ImageChops.difference(a, b)
    if diff.getbbox() is not None:
        mean = sum(ImageStat.Stat(diff).mean) / 3
        raster_changed_pages.append((page, round(mean, 6)))

print("text_changed_pages", text_changed_pages)
print("raster_changed_pages", raster_changed_pages)
print("unchanged_page_count", 89 - len(raster_changed_pages))

for page in range(51, 76):
    text = (final_pdf.pages[page - 1].extract_text() or "").replace("\n", " ")
    expected = f"Figure C.{page - 50}:"
    if expected not in text:
        print("missing_caption", page, expected)

