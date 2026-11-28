from __future__ import annotations

import hashlib
import re
import subprocess
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

from PIL import Image, ImageChops
from pypdf import PdfReader


ROOT = Path(r"C:\Users\USER\Documents\ChatGPT\proj")
BASE_DIR = ROOT / "output" / "AgentPay_Nexus_Interim_Report_Submission_Ready"
FINAL_DIR = ROOT / "output" / "AgentPay_Nexus_AP2_Corrected_Final"
BASE_PDF = BASE_DIR / "AgentPay_Nexus_Interim_Report_Submission_Ready.pdf"
BASE_DOCX = BASE_DIR / "AgentPay_Nexus_Interim_Report_Submission_Ready.docx"
FINAL_PDF = FINAL_DIR / "report" / "AgentPay_Nexus_Interim_Report_AP2_Corrected.pdf"
FINAL_DOCX = FINAL_DIR / "report" / "AgentPay_Nexus_Interim_Report_AP2_Corrected.docx"
EDIT_DIR = FINAL_DIR / "editable"
BASE_RENDER = ROOT / "tmp" / "final_ap2_correction" / "baseline_render"
FINAL_RENDER = ROOT / "tmp" / "final_ap2_correction" / "pdf_render"
PDFTOPPM = Path(r"C:\Users\USER\.cache\codex-runtimes\codex-primary-runtime\dependencies\native\poppler\Library\bin\pdftoppm.exe")

EXPECTED_BASE_PDF_SHA = "11e9cfc0d6ac96d164f36139a9d90d4db6cd2a4f32069bb4cf7a0b155f63a2f6"
EXPECTED_BASE_DOCX_SHA = "0e1278082c63d8b0751cdd5408bde1ff957adb54fa5fec2147317570b6f72060"
# Pages with requested text/image edits plus adjacent pagination/TOC effects.
INTENDED_CHANGED_PAGES = {5, 20, 21, 22, 33, 34, 35, 51, 53, 54, 55, 58, 59, 60, 61, 63, 64, 65}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def xml_text_from_docx(path: Path) -> str:
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read("word/document.xml"))
    return "\n".join(t.text or "" for t in root.iter() if t.tag.endswith("}t"))


def render_baseline() -> None:
    BASE_RENDER.mkdir(parents=True, exist_ok=True)
    current = list(BASE_RENDER.glob("page-*.png"))
    if len(current) != 89:
        for p in current:
            p.unlink()
        subprocess.run(
            [str(PDFTOPPM), "-r", "120", "-png", str(BASE_PDF), str(BASE_RENDER / "page")],
            check=True,
        )


def image_path(folder: Path, page: int) -> Path:
    candidates = [folder / f"page-{page:02d}.png", folder / f"page-{page}.png", folder / f"page-{page:03d}.png"]
    for p in candidates:
        if p.exists():
            return p
    raise FileNotFoundError(f"No render found for page {page} in {folder}")


def compare_pages() -> tuple[list[int], dict[int, float]]:
    differing = []
    ratios: dict[int, float] = {}
    for page in range(1, 90):
        a = Image.open(image_path(BASE_RENDER, page)).convert("RGB")
        b = Image.open(image_path(FINAL_RENDER, page)).convert("RGB")
        if a.size != b.size:
            differing.append(page)
            ratios[page] = 1.0
            continue
        diff = ImageChops.difference(a, b)
        bbox = diff.getbbox()
        if bbox is None:
            ratios[page] = 0.0
            continue
        differing.append(page)
        # Fraction of RGB channel values that differ. Useful for detecting broad layout drift.
        hist = diff.histogram()
        unchanged = hist[0] + hist[256] + hist[512]
        total = a.size[0] * a.size[1] * 3
        ratios[page] = (total - unchanged) / total
    return differing, ratios


def drawio_checks() -> tuple[int, list[str]]:
    files = sorted(EDIT_DIR.glob("*.drawio"))
    assert len(files) == 5, f"Expected 5 combined drawio files, found {len(files)}"
    total_pages = 0
    forbidden = [
        "CheckoutMandate.signByMerchant",
        "sign approved CheckoutMandate",
        "bind/sign approved CheckoutMandate",
        "createPaymentMandate(); signByWallet",
        "createPaymentMandate(approval, credentialRef); signByWallet",
    ]
    hits: list[str] = []
    for f in files:
        root = ET.parse(f).getroot()
        diagrams = root.findall("diagram")
        assert len(diagrams) == 5, f"{f.name}: expected 5 diagrams, found {len(diagrams)}"
        total_pages += len(diagrams)
        raw = f.read_text(encoding="utf-8")
        for phrase in forbidden:
            if phrase in raw:
                hits.append(f"{f.name}: {phrase}")
    return total_pages, hits


def main() -> None:
    for p in [BASE_PDF, BASE_DOCX, FINAL_PDF, FINAL_DOCX]:
        assert p.exists() and p.stat().st_size > 0, f"Missing or empty: {p}"

    base_pdf_sha = sha256(BASE_PDF)
    base_docx_sha = sha256(BASE_DOCX)
    assert base_pdf_sha == EXPECTED_BASE_PDF_SHA, "Baseline PDF was altered"
    assert base_docx_sha == EXPECTED_BASE_DOCX_SHA, "Baseline DOCX was altered"

    base_reader = PdfReader(str(BASE_PDF))
    final_reader = PdfReader(str(FINAL_PDF))
    assert len(base_reader.pages) == 89
    assert len(final_reader.pages) == 89
    page_sizes = {
        (round(float(p.mediabox.width), 2), round(float(p.mediabox.height), 2))
        for p in final_reader.pages
    }
    expected_a4 = {(595.2, 841.92), (841.92, 595.2)}
    assert page_sizes.issubset(expected_a4), page_sizes

    pdf_text = "\n".join((p.extract_text() or "") for p in final_reader.pages)
    docx_text = xml_text_from_docx(FINAL_DOCX)
    for text_name, text in [("PDF", pdf_text), ("DOCX", docx_text)]:
        compact = re.sub(r"\s+", "", text)
        normalized = re.sub(r"\s+", " ", text)
        assert "https://github.com/google-agentic-commerce/AP2/blob/v0.2.0/docs/ap2/specification.md" in compact, f"Pinned [6] URL missing from {text_name}"
        assert "blob/main/docs/ap2/specification.md" not in compact, f"Mutable [6] URL remains in {text_name}"
        assert "Merchant-signedCheckoutJWT" in compact, f"Checkout JWT distinction missing from {text_name}"
        assert "user-authorizedCheckoutMandate" in compact, f"User-authorized mandate wording missing from {text_name}"
        assert "fullAP2conformanceisthereforenotclaimed" in compact, f"Conformance limitation missing from {text_name}"

    figure_captions = re.findall(r"Figure C\.(\d+)\s*[-\u2013:]", pdf_text)
    caption_numbers = {int(n) for n in figure_captions}
    assert set(range(1, 26)).issubset(caption_numbers), f"Missing Appendix C captions: {sorted(set(range(1,26)) - caption_numbers)}"

    with zipfile.ZipFile(FINAL_DOCX) as z:
        media_files = [n for n in z.namelist() if n.startswith("word/media/") and not n.endswith("/")]
        assert len(media_files) >= 25, f"Only {len(media_files)} media items in DOCX"

    total_drawio_pages, forbidden_hits = drawio_checks()
    assert total_drawio_pages == 25
    assert not forbidden_hits, "Forbidden old UML terms remain: " + "; ".join(forbidden_hits)

    export_pngs = sorted((FINAL_DIR / "diagram_exports" / "png").glob("*.png"))
    export_pdfs = sorted((FINAL_DIR / "diagram_exports" / "pdf").glob("*.pdf"))
    assert len(export_pngs) == 11 and len(export_pdfs) == 11
    assert all(p.stat().st_size > 0 for p in export_pngs + export_pdfs)

    render_baseline()
    assert len(list(FINAL_RENDER.glob("page-*.png"))) == 89
    differing, ratios = compare_pages()
    unexpected = [p for p in differing if p not in INTENDED_CHANGED_PAGES]
    benign_render_only = []
    materially_unexpected = []
    for p in unexpected:
        base_page_text = re.sub(r"\s+", "", base_reader.pages[p - 1].extract_text() or "")
        final_page_text = re.sub(r"\s+", "", final_reader.pages[p - 1].extract_text() or "")
        if base_page_text == final_page_text and ratios[p] < 0.001:
            benign_render_only.append(p)
        else:
            materially_unexpected.append(p)
    missing_expected = [p for p in sorted(INTENDED_CHANGED_PAGES) if p not in differing]

    print(f"baseline_pdf_sha256={base_pdf_sha}")
    print(f"baseline_docx_sha256={base_docx_sha}")
    print(f"final_pdf_pages={len(final_reader.pages)}")
    print(f"final_pdf_page_sizes={sorted(page_sizes)}")
    print(f"appendix_c_caption_numbers={sorted(caption_numbers)}")
    print(f"docx_media_items={len(media_files)}")
    print(f"combined_drawio_files=5 total_drawio_pages={total_drawio_pages}")
    print(f"affected_exports_png={len(export_pngs)} pdf={len(export_pdfs)}")
    print(f"raster_differing_pages={differing}")
    print(f"raster_unexpected_differences={unexpected}")
    print(f"raster_benign_render_only={benign_render_only}")
    print(f"raster_materially_unexpected={materially_unexpected}")
    print(f"raster_expected_pages_with_no_difference={missing_expected}")
    print("raster_change_ratios=" + ", ".join(f"{p}:{ratios[p]:.6f}" for p in differing))
    print("VALIDATION_PASS" if not materially_unexpected and not missing_expected else "VALIDATION_REVIEW")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"VALIDATION_FAIL: {exc}", file=sys.stderr)
        raise
