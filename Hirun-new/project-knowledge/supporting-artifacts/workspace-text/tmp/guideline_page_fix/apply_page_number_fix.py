from pathlib import Path
import hashlib
import shutil
import tempfile
import zipfile
from lxml import etree

SOURCE = Path(r"C:\Users\USER\Downloads\AgentPay_Nexus_Interim_Report_Diagrams_Cleaned.docx")
OUT_DIR = Path(r"C:\Users\USER\Documents\ChatGPT\proj\output\AgentPay_Nexus_Interim_Report_Guideline_Corrected")
OUTPUT = OUT_DIR / "AgentPay_Nexus_Interim_Report_Guideline_Corrected.docx"
EXPECTED_SOURCE_SHA = "de5c901ebd6286d4b94db98d507c0085a1da15a4522715ce892f5d9afedc5ae9"

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


if sha256(SOURCE) != EXPECTED_SOURCE_SHA:
    raise RuntimeError("The baseline DOCX changed after inspection; refusing to edit a different file.")

OUT_DIR.mkdir(parents=True, exist_ok=True)
tmp = OUT_DIR / (OUTPUT.name + ".tmp")

with zipfile.ZipFile(SOURCE, "r") as zin, zipfile.ZipFile(tmp, "w") as zout:
    document_xml = zin.read("word/document.xml")
    root = etree.fromstring(document_xml)
    sects = root.xpath("//w:sectPr", namespaces={"w": W})
    if len(sects) != 5:
        raise RuntimeError(f"Expected five sections, found {len(sects)}")

    preliminary = sects[1]
    pg_num = preliminary.find(f"{{{W}}}pgNumType")
    if pg_num is None:
        pg_num = etree.SubElement(preliminary, f"{{{W}}}pgNumType")
    pg_num.set(f"{{{W}}}start", "1")
    pg_num.set(f"{{{W}}}fmt", "lowerRoman")

    corrected_xml = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)

    footer_names = [n for n in zin.namelist() if n.startswith("word/footer") and n.endswith(".xml")]
    corrected_footers = {}
    for footer_name in footer_names:
        footer_root = etree.fromstring(zin.read(footer_name))
        paragraphs = footer_root.xpath("//w:p", namespaces={"w": W})
        if not paragraphs:
            raise RuntimeError(f"No footer paragraph in {footer_name}")
        for paragraph in paragraphs:
            ppr = paragraph.find(f"{{{W}}}pPr")
            if ppr is None:
                ppr = etree.Element(f"{{{W}}}pPr")
                paragraph.insert(0, ppr)
            jc = ppr.find(f"{{{W}}}jc")
            if jc is None:
                jc = etree.SubElement(ppr, f"{{{W}}}jc")
            jc.set(f"{{{W}}}val", "center")
            ind = ppr.find(f"{{{W}}}ind")
            if ind is None:
                ind = etree.SubElement(ppr, f"{{{W}}}ind")
            # The document uses 1.5-inch left and 1-inch right margins.
            # Offsetting both paragraph edges by 0.25 inch centers the PAGE
            # field on the physical page without changing the page margins.
            ind.set(f"{{{W}}}left", "-360")
            ind.set(f"{{{W}}}right", "360")
            ind.set(f"{{{W}}}firstLine", "0")
        corrected_footers[footer_name] = etree.tostring(
            footer_root, xml_declaration=True, encoding="UTF-8", standalone=True
        )

    for info in zin.infolist():
        if info.filename == "word/document.xml":
            data = corrected_xml
        elif info.filename in corrected_footers:
            data = corrected_footers[info.filename]
        else:
            data = zin.read(info.filename)
        zout.writestr(info, data)

tmp.replace(OUTPUT)

with zipfile.ZipFile(SOURCE) as a, zipfile.ZipFile(OUTPUT) as b:
    names_a = a.namelist()
    names_b = b.namelist()
    if names_a != names_b:
        raise RuntimeError("DOCX package entries changed")
    changed = [name for name in names_a if hashlib.sha256(a.read(name)).digest() != hashlib.sha256(b.read(name)).digest()]
    expected_changed = {"word/document.xml", *footer_names}
    if set(changed) != expected_changed:
        raise RuntimeError(f"Unexpected changed package parts: {changed}")

print(f"SOURCE_SHA256={sha256(SOURCE)}")
print(f"OUTPUT_SHA256={sha256(OUTPUT)}")
print(f"CHANGED_PACKAGE_PARTS={changed}")
print(f"OUTPUT={OUTPUT}")
