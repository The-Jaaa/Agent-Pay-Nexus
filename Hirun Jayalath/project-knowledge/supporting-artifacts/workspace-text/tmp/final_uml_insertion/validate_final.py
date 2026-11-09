from __future__ import annotations

import hashlib
import zipfile
from pathlib import Path

from docx import Document
from PIL import Image, ImageChops, ImageStat
from pypdf import PdfReader


ROOT = Path(r"C:\Users\USER\Documents\ChatGPT\proj")
BASE_DOCX = ROOT / "output/AgentPay_Nexus_Interim_Report_Final_Writing_Pass/AgentPay_Nexus_Interim_Report_Final.docx"
BASE_PDF = ROOT / "output/AgentPay_Nexus_Interim_Report_Final_Writing_Pass/AgentPay_Nexus_Interim_Report_Final.pdf"
FINAL_DOCX = ROOT / "output/AgentPay_Nexus_Interim_Report_With_UML/AgentPay_Nexus_Interim_Report_With_UML.docx"
FINAL_PDF = ROOT / "output/AgentPay_Nexus_Interim_Report_With_UML/AgentPay_Nexus_Interim_Report_With_UML.pdf"
EXPORTS = ROOT / "tmp/final_uml_insertion/exports"
BASE_RENDER = ROOT / "tmp/final_writing_pass/render"
FINAL_RENDER = ROOT / "tmp/final_uml_insertion/render_final"


base_doc = Document(BASE_DOCX)
final_doc = Document(FINAL_DOCX)

base_paragraphs = [p.text for p in base_doc.paragraphs]
final_paragraphs = [p.text for p in final_doc.paragraphs]
print("paragraph_text_identical", base_paragraphs == final_paragraphs)
print("paragraph_counts", len(base_paragraphs), len(final_paragraphs))

base_placeholders = sum(
    "Space reserved for draw.io diagram" in table.cell(0, 0).text
    for table in base_doc.tables
)
final_placeholders = sum(
    "Space reserved for draw.io diagram" in table.cell(0, 0).text
    for table in final_doc.tables
)
final_drawings = 0
for table in final_doc.tables:
    if table._tbl.xpath(".//w:drawing"):
        final_drawings += 1
print("placeholder_tables", base_placeholders, final_placeholders)
print("tables_with_drawings", final_drawings)

with zipfile.ZipFile(FINAL_DOCX) as zf:
    print("docx_zip_test", zf.testzip())
    media = [n for n in zf.namelist() if n.startswith("word/media/")]
    svg_media = [n for n in media if n.lower().endswith(".svg")]
    print("docx_media_total", len(media))
    print("docx_svg_media", len(svg_media))

svg_files = sorted(EXPORTS.glob("*.svg"))
svg_hashes = [hashlib.sha256(p.read_bytes()).hexdigest() for p in svg_files]
print("source_svg_count", len(svg_files))
print("unique_source_svg_hashes", len(set(svg_hashes)))

base_pdf = PdfReader(BASE_PDF)
final_pdf = PdfReader(FINAL_PDF)
print("pdf_page_counts", len(base_pdf.pages), len(final_pdf.pages))
sizes = {
    (round(float(page.mediabox.width), 1), round(float(page.mediabox.height), 1))
    for page in final_pdf.pages
}
print("final_page_sizes", sorted(sizes))

outside_pages = list(range(1, 51)) + list(range(76, 90))
text_mismatches = []
for page in outside_pages:
    a = (base_pdf.pages[page - 1].extract_text() or "").strip()
    b = (final_pdf.pages[page - 1].extract_text() or "").strip()
    if a != b:
        text_mismatches.append(page)
print("outside_appendix_text_mismatches", text_mismatches)

raster_mismatches = []
max_mean_diff = 0.0
for page in outside_pages:
    a = Image.open(BASE_RENDER / f"page-{page}.png").convert("RGB")
    b = Image.open(FINAL_RENDER / f"page-{page}.png").convert("RGB")
    if a.size != b.size:
        raster_mismatches.append((page, "size"))
        continue
    diff = ImageChops.difference(a, b)
    if diff.getbbox() is not None:
        mean = sum(ImageStat.Stat(diff).mean) / 3
        max_mean_diff = max(max_mean_diff, mean)
        raster_mismatches.append((page, round(mean, 6)))
print("outside_appendix_raster_mismatches", raster_mismatches)
print("outside_appendix_max_mean_pixel_diff", round(max_mean_diff, 6))

appendix_page_files = [FINAL_RENDER / f"page-{p}.png" for p in range(51, 76)]
print("appendix_rendered_pages", sum(p.exists() for p in appendix_page_files))

for page in range(51, 76):
    text = (final_pdf.pages[page - 1].extract_text() or "").replace("\n", " ")
    expected = f"Figure C.{page - 50}:"
    if expected not in text:
        print("missing_caption", page, expected)

