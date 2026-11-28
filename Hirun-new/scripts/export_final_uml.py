from __future__ import annotations

import base64
import io
import shutil
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas


ROOT = Path(r"C:\Users\USER\Documents\ChatGPT\proj")
OUT = ROOT / "output" / "uml_exports"
TMP = ROOT / "tmp" / "uml_export_final"
DRAWIO = Path(r"C:\Users\USER\AppData\Local\Programs\draw.io\draw.io.exe")


def draw_centered(draw: ImageDraw.ImageDraw, box, text: str, font, fill, spacing=3):
    left, top, right, bottom = box
    bbox = draw.multiline_textbbox((0, 0), text, font=font, spacing=spacing, align="center")
    width = bbox[2] - bbox[0]
    height = bbox[3] - bbox[1]
    x = left + (right - left - width) / 2
    y = top + (bottom - top - height) / 2 - bbox[1]
    draw.multiline_text((x, y), text, font=font, fill=fill, spacing=spacing, align="center")


def make_activity_image() -> Path:
    source = ROOT / "tmp" / "pdfs" / "complete_uml" / "figures" / "activity.png"
    target = TMP / "AgentOps_Activity_Diagram.png"
    image = Image.open(source).convert("RGB")
    draw = ImageDraw.Draw(image)
    offset_y = 1882
    blue_fill = image.getpixel((1200, offset_y + 430))
    pink_fill = image.getpixel((1741, offset_y + 780))
    navy = (15, 23, 42)
    red = (148, 21, 67)
    font18 = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 18)
    font17 = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 17)

    boxes = [
        ((1090, offset_y + 404, 1430, offset_y + 466), "Create & Sign Checkout Mandate", font18),
        ((1574, offset_y + 576, 1908, offset_y + 664), "Verify Checkout Mandate,\nSignature, Expiry & Identity", font17),
        ((612, offset_y + 914, 948, offset_y + 982), "Display Checkout Mandate\nRejection", font18),
        ((2534, offset_y + 1110, 2868, offset_y + 1168), "Record Checkout Mandate\nVerification Outcome", font17),
    ]
    for box, label, font in boxes:
        draw.rectangle(box, fill=blue_fill)
        draw_centered(draw, box, label, font, navy)

    diamond = [
        (1741, offset_y + 707),
        (1801, offset_y + 782),
        (1741, offset_y + 856),
        (1681, offset_y + 782),
    ]
    draw.polygon(diamond, fill=pink_fill)
    draw_centered(
        draw,
        (1685, offset_y + 724, 1797, offset_y + 840),
        "Checkout\nMandate\nValid?",
        font17,
        red,
        spacing=1,
    )
    image.save(target, "PNG", optimize=True)
    return target


def write_raster_pdf(image_path: Path, pdf_path: Path, dpi: int = 150):
    image = Image.open(image_path)
    width_pt = image.width / dpi * 72
    height_pt = image.height / dpi * 72
    pdf = canvas.Canvas(str(pdf_path), pagesize=(width_pt, height_pt))
    pdf.drawImage(ImageReader(image), 0, 0, width=width_pt, height=height_pt, preserveAspectRatio=True)
    pdf.showPage()
    pdf.save()


def write_svg_wrapper(image_path: Path, svg_path: Path):
    image = Image.open(image_path)
    encoded = base64.b64encode(image_path.read_bytes()).decode("ascii")
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{image.width}" height="{image.height}" viewBox="0 0 {image.width} {image.height}">'
        f'<image width="{image.width}" height="{image.height}" '
        f'href="data:image/png;base64,{encoded}" xlink:href="data:image/png;base64,{encoded}"/>'
        '</svg>'
    )
    svg_path.write_text(svg, encoding="utf-8")


def prepare_payment_source() -> Path:
    source = ROOT / "output" / "diagrams" / "AgentOps_UML_State_Diagram.drawio"
    target = TMP / "PaymentTransaction_Final.drawio"
    tree = ET.parse(source)
    root = tree.getroot()
    cells = {cell.get("id"): cell for cell in root.iter("mxCell")}
    for cell_id in ("scope", "objectNote", "idempotencyNote", "terminalNote", "legend"):
        cell = cells[cell_id]
        parent = next(p for p in root.iter() if cell in list(p))
        parent.remove(cell)

    replacements = {
        "label4": "[mandate valid]",
        "label7": "[authorized] / recordDecision()",
        "label8": "finalize() / recordLedgerEntry(), generateReceipt()",
        "label10": "[mandate invalid] / recordRejection()",
        "label12": "[declined] / recordDecision(reason)",
        "label14": "[decision unavailable] / returnPending()",
    }
    for cell_id, value in replacements.items():
        cells[cell_id].set("value", value)
    label7_geometry = cells["label7"].find("mxGeometry")
    label7_geometry.set("x", "700")
    label7_geometry.set("y", "915")
    label7_geometry.set("width", "320")
    for cell_id in ("label9", "label11", "label13", "label15"):
        cell = cells[cell_id]
        parent = next(p for p in root.iter() if cell in list(p))
        parent.remove(cell)
    tree.write(target, encoding="utf-8", xml_declaration=True)
    return target


def prepare_checkout_source() -> Path:
    source = ROOT / "tmp" / "pdfs" / "complete_uml" / "sources" / "checkout_mandate_final.drawio"
    target = TMP / "CheckoutMandate_Final.drawio"
    tree = ET.parse(source)
    root = tree.getroot()
    cells = {cell.get("id"): cell for cell in root.iter("mxCell")}
    cells["e3"].set("value", "")
    cells["e4"].set("value", "")
    graph_root = next(node for node in root.iter("root"))
    style = (
        "text;html=1;strokeColor=none;fillColor=#FFFFFF;align=center;"
        "verticalAlign=middle;whiteSpace=wrap;rounded=1;fontSize=15;"
        "fontFamily=Arial;fontColor=#111827;spacing=4;"
    )
    for cell_id, value, x in (
        ("guardRejected", "[rejected or invalid] / reject()", "255"),
        ("guardApproved", "[approved & valid] / bind()", "695"),
    ):
        cell = ET.SubElement(
            graph_root,
            "mxCell",
            {"id": cell_id, "value": value, "style": style, "vertex": "1", "parent": "1"},
        )
        ET.SubElement(
            cell,
            "mxGeometry",
            {"x": x, "y": "470", "width": "250", "height": "34", "as": "geometry"},
        )
    tree.write(target, encoding="utf-8", xml_declaration=True)
    return target


def export_drawio(source: Path, stem: str):
    pdf = OUT / f"{stem}.pdf"
    svg = OUT / f"{stem}.svg"
    subprocess.run([str(DRAWIO), "--export", "--format", "pdf", "--crop", "--output", str(pdf), str(source)], check=True)
    subprocess.run([str(DRAWIO), "--export", "--format", "svg", "--crop", "--output", str(svg), str(source)], check=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    TMP.mkdir(parents=True, exist_ok=True)

    activity = make_activity_image()
    write_raster_pdf(activity, OUT / "AgentOps_Activity_Diagram.pdf")
    write_svg_wrapper(activity, OUT / "AgentOps_Activity_Diagram.svg")

    sources = {
        "AgentOps_Class_Diagram": ROOT / "tmp" / "pdfs" / "complete_uml" / "sources" / "class_cart_mandate_alias.drawio",
        "AgentOps_Sequence_Diagram": ROOT / "output" / "diagrams" / "AgentOps_UML_Sequence_Diagram_Submission.drawio",
        "AgentOps_PaymentTransaction_State_Diagram": prepare_payment_source(),
        "AgentOps_Order_State_Diagram": ROOT / "tmp" / "pdfs" / "complete_uml" / "sources" / "order_final_labels.drawio",
        "AgentOps_CheckoutMandate_State_Diagram": prepare_checkout_source(),
    }
    for stem, source in sources.items():
        export_drawio(source, stem)


if __name__ == "__main__":
    main()
