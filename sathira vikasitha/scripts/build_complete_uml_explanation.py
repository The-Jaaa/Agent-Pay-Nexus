from __future__ import annotations

import html
import re
import shutil
import subprocess
from pathlib import Path

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Flowable,
    Frame,
    Image,
    KeepTogether,
    PageBreak,
    NextPageTemplate,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents


ROOT = Path(r"C:\Users\USER\Documents\ChatGPT\proj")
DIAGRAMS = ROOT / "output" / "diagrams"
PDF_DIR = ROOT / "output" / "pdf"
TMP = ROOT / "tmp" / "pdfs" / "complete_uml"
FIG = TMP / "figures"
SRC = TMP / "sources"
OUT = PDF_DIR / "AgentOps - Complete UML Diagrams Explanation.pdf"
DRAWIO = ROOT / "tmp" / "tools" / "drawio" / "app" / "draw.io.exe"
PYTHON = Path(r"C:\Users\USER\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe")

NAVY = colors.HexColor("#0B1F3A")
BLUE = colors.HexColor("#2563EB")
CYAN = colors.HexColor("#0EA5E9")
GOLD = colors.HexColor("#D99A20")
INK = colors.HexColor("#172033")
MUTED = colors.HexColor("#5E6B7E")
PALE = colors.HexColor("#EEF4FC")
PALE2 = colors.HexColor("#F7F9FC")
GREEN = colors.HexColor("#16803D")
RED = colors.HexColor("#B42318")
AMBER = colors.HexColor("#9A6700")
LINE = colors.HexColor("#CBD5E1")
WHITE = colors.white


def ensure_dirs() -> None:
    for p in (PDF_DIR, TMP, FIG, SRC):
        p.mkdir(parents=True, exist_ok=True)


def font_setup() -> None:
    candidates = {
        "Calibri": Path(r"C:\Windows\Fonts\calibri.ttf"),
        "Calibri-Bold": Path(r"C:\Windows\Fonts\calibrib.ttf"),
        "Calibri-Italic": Path(r"C:\Windows\Fonts\calibrii.ttf"),
    }
    for name, path in candidates.items():
        if path.exists():
            pdfmetrics.registerFont(TTFont(name, str(path)))


def export_drawio(source: Path, output: Path, scale: int = 2) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        output.unlink()
    subprocess.run(
        [str(DRAWIO), "--export", "--format", "png", "--scale", str(scale), "--border", "12", "--output", str(output), str(source)],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    for _ in range(80):
        if output.exists() and output.stat().st_size > 1000:
            return
        import time
        time.sleep(0.25)
    raise RuntimeError(f"Diagram export did not appear: {output}")


def prepare_sources_and_figures() -> None:
    # These are rendering copies only; the validated source diagrams remain untouched.
    class_source = DIAGRAMS / "AgentOps_UML_Class_Diagram_Routed.drawio"
    class_copy = SRC / "class_cart_mandate_alias.drawio"
    class_text = class_source.read_text(encoding="utf-8")
    # The proposal's formal mandate term is "Checkout Mandate"; keep the
    # established UML entity name without introducing a second alias.
    class_copy.write_text(class_text, encoding="utf-8")

    order_source = DIAGRAMS / "AgentOps_Order_State_Diagram.drawio"
    order_copy = SRC / "order_final_labels.drawio"
    order_text = order_source.read_text(encoding="utf-8")
    replacements = {
        "[approved and valid] / complete(), updateInventory()": "[approved] / complete(payment)",
        "[declined, rejected or invalid] / reject(reason)": "[declined / invalid] / reject(reason)",
        "[pending] / retainIncompleteState()": "[pending]",
    }
    for old, new in replacements.items():
        order_text = order_text.replace(old, new)
    order_copy.write_text(order_text, encoding="utf-8")

    checkout_copy = SRC / "checkout_mandate_final.drawio"
    checkout_copy.write_text(checkout_drawio_xml(), encoding="utf-8")

    exports = [
        (class_copy, FIG / "class.png", 2),
        (DIAGRAMS / "AgentOps_UML_Sequence_Diagram_Submission.drawio", FIG / "sequence.png", 2),
        (DIAGRAMS / "AgentOps_UML_State_Diagram.drawio", FIG / "payment.png", 2),
        (order_copy, FIG / "order.png", 3),
        (checkout_copy, FIG / "checkout.png", 3),
    ]
    for source, output, scale in exports:
        export_drawio(source, output, scale)

    # Derive readable detail panels without changing the underlying diagram.
    shutil.copyfile(DIAGRAMS / "AgentPay_Nexus_Proposed_UML_Activity_Diagram_Clean.png", FIG / "activity.png")
    trim_white(FIG / "activity.png", pad=28)
    make_vertical_details(FIG / "activity.png", "activity", 3)
    make_vertical_details(FIG / "sequence.png", "sequence", 3)


def checkout_drawio_xml() -> str:
    return """<mxfile host="app.diagrams.net" agent="Codex" version="24.7.17">
<diagram id="checkout-mandate-final" name="CheckoutMandate State Diagram">
<mxGraphModel dx="1240" dy="930" grid="1" gridSize="10" guides="1" page="1" pageScale="1" pageWidth="1200" pageHeight="900"><root>
<mxCell id="0"/><mxCell id="1" parent="0"/>
<mxCell id="title" value="CheckoutMandate State Diagram" style="text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;fontSize=28;fontFamily=Arial;fontStyle=1;fontColor=#0F172A;" vertex="1" parent="1"><mxGeometry x="180" y="35" width="840" height="50" as="geometry"/></mxCell>
<mxCell id="subtitle" value="AgentPay - Nexus | Validated lifecycle from the proposal" style="text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;fontSize=15;fontFamily=Arial;fontColor=#64748B;" vertex="1" parent="1"><mxGeometry x="250" y="85" width="700" height="34" as="geometry"/></mxCell>
<mxCell id="start" value="" style="ellipse;aspect=fixed;fillColor=#0F172A;strokeColor=#0F172A;" vertex="1" parent="1"><mxGeometry x="585" y="145" width="30" height="30" as="geometry"/></mxCell>
<mxCell id="await" value="Awaiting Approval" style="rounded=1;arcSize=18;whiteSpace=wrap;html=1;align=center;verticalAlign=middle;fillColor=#EAF3FF;strokeColor=#2563EB;strokeWidth=2.5;fontSize=20;fontFamily=Arial;fontStyle=1;fontColor=#0F172A;spacing=12;" vertex="1" parent="1"><mxGeometry x="440" y="235" width="320" height="86" as="geometry"/></mxCell>
<mxCell id="choice" value="" style="rhombus;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#334155;strokeWidth=2.5;" vertex="1" parent="1"><mxGeometry x="570" y="400" width="60" height="60" as="geometry"/></mxCell>
<mxCell id="rejected" value="Rejected" style="rounded=1;arcSize=18;whiteSpace=wrap;html=1;align=center;verticalAlign=middle;fillColor=#FFF0F3;strokeColor=#BE3455;strokeWidth=2.5;fontSize=20;fontFamily=Arial;fontStyle=1;fontColor=#7F1D1D;spacing=12;" vertex="1" parent="1"><mxGeometry x="125" y="540" width="300" height="86" as="geometry"/></mxCell>
<mxCell id="bound" value="Bound for Payment" style="rounded=1;arcSize=18;whiteSpace=wrap;html=1;align=center;verticalAlign=middle;fillColor=#E8F7EE;strokeColor=#238636;strokeWidth=2.5;fontSize=20;fontFamily=Arial;fontStyle=1;fontColor=#14532D;spacing=12;" vertex="1" parent="1"><mxGeometry x="775" y="540" width="300" height="86" as="geometry"/></mxCell>
<mxCell id="final" value="" style="ellipse;aspect=fixed;fillColor=#FFFFFF;strokeColor=#0F172A;strokeWidth=2.5;" vertex="1" parent="1"><mxGeometry x="579" y="735" width="42" height="42" as="geometry"/></mxCell>
<mxCell id="finalIn" value="" style="ellipse;aspect=fixed;fillColor=#0F172A;strokeColor=#0F172A;" vertex="1" parent="1"><mxGeometry x="587" y="743" width="26" height="26" as="geometry"/></mxCell>
<mxCell id="e1" value="create() / signByMerchant()" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#334155;strokeWidth=2;endArrow=block;endFill=1;endSize=7;fontSize=15;fontFamily=Arial;labelBackgroundColor=#FFFFFF;" edge="1" parent="1" source="start" target="await"><mxGeometry relative="1" as="geometry"/></mxCell>
<mxCell id="e2" value="reviewAndVerify()" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#334155;strokeWidth=2;endArrow=block;endFill=1;endSize=7;fontSize=15;fontFamily=Arial;labelBackgroundColor=#FFFFFF;" edge="1" parent="1" source="await" target="choice"><mxGeometry relative="1" as="geometry"/></mxCell>
<mxCell id="e3" value="[rejected or invalid] / reject()" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#334155;strokeWidth=2;endArrow=block;endFill=1;endSize=7;fontSize=15;fontFamily=Arial;labelBackgroundColor=#FFFFFF;exitX=0;exitY=0.5;entryX=1;entryY=0.5;" edge="1" parent="1" source="choice" target="rejected"><mxGeometry relative="1" as="geometry"><Array as="points"><mxPoint x="510" y="430"/><mxPoint x="510" y="583"/></Array></mxGeometry></mxCell>
<mxCell id="e4" value="[approved &amp; valid] / bind()" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#334155;strokeWidth=2;endArrow=block;endFill=1;endSize=7;fontSize=15;fontFamily=Arial;labelBackgroundColor=#FFFFFF;exitX=1;exitY=0.5;entryX=0;entryY=0.5;" edge="1" parent="1" source="choice" target="bound"><mxGeometry relative="1" as="geometry"><Array as="points"><mxPoint x="690" y="430"/><mxPoint x="690" y="583"/></Array></mxGeometry></mxCell>
<mxCell id="e5" value="" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#334155;strokeWidth=2;endArrow=block;endFill=1;endSize=7;exitX=0.5;exitY=1;entryX=0;entryY=0.5;" edge="1" parent="1" source="rejected" target="final"><mxGeometry relative="1" as="geometry"><Array as="points"><mxPoint x="275" y="690"/><mxPoint x="545" y="690"/><mxPoint x="545" y="756"/></Array></mxGeometry></mxCell>
<mxCell id="e6" value="" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#334155;strokeWidth=2;endArrow=block;endFill=1;endSize=7;exitX=0.5;exitY=1;entryX=1;entryY=0.5;" edge="1" parent="1" source="bound" target="final"><mxGeometry relative="1" as="geometry"><Array as="points"><mxPoint x="925" y="690"/><mxPoint x="655" y="690"/><mxPoint x="655" y="756"/></Array></mxGeometry></mxCell>
</root></mxGraphModel></diagram></mxfile>"""


def make_vertical_details(path: Path, prefix: str, parts: int) -> None:
    img = PILImage.open(path).convert("RGB")
    w, h = img.size
    overlap = int(h * 0.025)
    for i in range(parts):
        top = max(0, int(i * h / parts) - (overlap if i else 0))
        bottom = min(h, int((i + 1) * h / parts) + (overlap if i < parts - 1 else 0))
        img.crop((0, top, w, bottom)).save(FIG / f"{prefix}_detail_{i+1}.png", quality=94)


def make_grid_details(path: Path, prefix: str, cols: int, rows: int) -> None:
    img = PILImage.open(path).convert("RGB")
    w, h = img.size
    overlap_x = int(w * 0.018)
    overlap_y = int(h * 0.025)
    index = 1
    for row in range(rows):
        for col in range(cols):
            left = max(0, int(col * w / cols) - (overlap_x if col else 0))
            right = min(w, int((col + 1) * w / cols) + (overlap_x if col < cols - 1 else 0))
            top = max(0, int(row * h / rows) - (overlap_y if row else 0))
            bottom = min(h, int((row + 1) * h / rows) + (overlap_y if row < rows - 1 else 0))
            img.crop((left, top, right, bottom)).save(FIG / f"{prefix}_detail_{index}.png", quality=94)
            index += 1


def trim_white(path: Path, pad: int = 20) -> None:
    from PIL import ImageChops
    img = PILImage.open(path).convert("RGB")
    background = PILImage.new("RGB", img.size, "white")
    bbox = ImageChops.difference(img, background).getbbox()
    if not bbox:
        return
    left = max(0, bbox[0] - pad)
    top = max(0, bbox[1] - pad)
    right = min(img.width, bbox[2] + pad)
    bottom = min(img.height, bbox[3] + pad)
    img.crop((left, top, right, bottom)).save(path, quality=95)


class AccentRule(Flowable):
    def __init__(self, width: float, color=GOLD, thickness=2.2):
        super().__init__()
        self.width = width
        self.height = 5
        self.color = color
        self.thickness = thickness

    def draw(self):
        self.canv.setStrokeColor(self.color)
        self.canv.setLineWidth(self.thickness)
        self.canv.line(0, 2, self.width, 2)


class NumberedDocTemplate(BaseDocTemplate):
    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph):
            style = flowable.style.name
            if style in ("H1", "H2"):
                level = 0 if style == "H1" else 1
                text = flowable.getPlainText()
                key = f"bookmark-{self.page}-{len(text)}-{level}"
                self.canv.bookmarkPage(key)
                self.canv.addOutlineEntry(text, key, level=level, closed=False)
                self.notify("TOCEntry", (level, text, self.page, key))


def build_styles():
    styles = getSampleStyleSheet()
    font = "Calibri" if "Calibri" in pdfmetrics.getRegisteredFontNames() else "Helvetica"
    bold = "Calibri-Bold" if "Calibri-Bold" in pdfmetrics.getRegisteredFontNames() else "Helvetica-Bold"
    italic = "Calibri-Italic" if "Calibri-Italic" in pdfmetrics.getRegisteredFontNames() else "Helvetica-Oblique"
    custom = {}
    custom["Body"] = ParagraphStyle("Body", fontName=font, fontSize=10.2, leading=14.3, textColor=INK, spaceAfter=7, alignment=TA_LEFT)
    custom["BodySmall"] = ParagraphStyle("BodySmall", parent=custom["Body"], fontSize=8.8, leading=12)
    custom["Lead"] = ParagraphStyle("Lead", parent=custom["Body"], fontSize=12.2, leading=17, textColor=colors.HexColor("#334155"), spaceAfter=12)
    custom["H1"] = ParagraphStyle("H1", fontName=bold, fontSize=21, leading=25, textColor=NAVY, spaceBefore=2, spaceAfter=8)
    custom["H2"] = ParagraphStyle("H2", fontName=bold, fontSize=14.2, leading=18, textColor=BLUE, spaceBefore=12, spaceAfter=6)
    custom["H3"] = ParagraphStyle("H3", fontName=bold, fontSize=11.4, leading=14, textColor=NAVY, spaceBefore=8, spaceAfter=4)
    custom["Caption"] = ParagraphStyle("Caption", fontName=italic, fontSize=8.6, leading=11, textColor=MUTED, alignment=TA_CENTER, spaceBefore=4, spaceAfter=6)
    custom["Callout"] = ParagraphStyle("Callout", parent=custom["Body"], fontSize=10.1, leading=14, textColor=NAVY)
    custom["Bullet"] = ParagraphStyle("Bullet", parent=custom["Body"], leftIndent=14, firstLineIndent=-8, bulletIndent=0, spaceAfter=4)
    custom["TableHead"] = ParagraphStyle("TableHead", fontName=bold, fontSize=8.6, leading=10.5, textColor=WHITE, alignment=TA_LEFT)
    custom["TableBody"] = ParagraphStyle("TableBody", fontName=font, fontSize=8.2, leading=10.2, textColor=INK)
    custom["Code"] = ParagraphStyle("Code", fontName="Courier", fontSize=8.2, leading=10.5, textColor=NAVY, backColor=PALE2, borderPadding=6)
    custom["TOC0"] = ParagraphStyle("TOC0", fontName=bold, fontSize=10.8, leading=14, leftIndent=0, firstLineIndent=0, textColor=NAVY, spaceBefore=4)
    custom["TOC1"] = ParagraphStyle("TOC1", fontName=font, fontSize=9.3, leading=12, leftIndent=12, firstLineIndent=0, textColor=MUTED)
    return custom


def page_chrome(canvas, doc, label="AGENTOPS / AGENTPAY - NEXUS"):
    w, h = doc.pagesize
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, h - 16 * mm, w, 16 * mm, fill=1, stroke=0)
    canvas.setFont("Calibri-Bold" if "Calibri-Bold" in pdfmetrics.getRegisteredFontNames() else "Helvetica-Bold", 8.5)
    canvas.setFillColor(WHITE)
    canvas.drawString(15 * mm, h - 10.5 * mm, label)
    canvas.drawRightString(w - 15 * mm, h - 10.5 * mm, f"PAGE {doc.page}")
    canvas.setStrokeColor(LINE)
    canvas.setLineWidth(0.5)
    canvas.line(15 * mm, 13 * mm, w - 15 * mm, 13 * mm)
    canvas.setFont("Calibri" if "Calibri" in pdfmetrics.getRegisteredFontNames() else "Helvetica", 7.6)
    canvas.setFillColor(MUTED)
    canvas.drawString(15 * mm, 8 * mm, "Software Engineering UML documentation")
    canvas.drawRightString(w - 15 * mm, 8 * mm, "AgentOps | Group 30")
    canvas.restoreState()


def cover_page(canvas, doc):
    w, h = doc.pagesize
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, 0, w, h, fill=1, stroke=0)
    canvas.setFillColor(colors.HexColor("#112D52"))
    canvas.circle(w * 0.84, h * 0.83, 78 * mm, fill=1, stroke=0)
    canvas.setFillColor(colors.HexColor("#173B68"))
    canvas.circle(w * 0.12, h * 0.12, 55 * mm, fill=1, stroke=0)
    canvas.setStrokeColor(GOLD)
    canvas.setLineWidth(3)
    canvas.line(22 * mm, h - 58 * mm, 78 * mm, h - 58 * mm)
    canvas.setFont("Calibri-Bold" if "Calibri-Bold" in pdfmetrics.getRegisteredFontNames() else "Helvetica-Bold", 12)
    canvas.setFillColor(GOLD)
    canvas.drawString(22 * mm, h - 48 * mm, "AGENTOPS  /  GROUP 30")
    canvas.setFont("Calibri-Bold" if "Calibri-Bold" in pdfmetrics.getRegisteredFontNames() else "Helvetica-Bold", 31)
    canvas.setFillColor(WHITE)
    canvas.drawString(22 * mm, h - 83 * mm, "AgentPay - Nexus")
    canvas.setFont("Calibri-Bold" if "Calibri-Bold" in pdfmetrics.getRegisteredFontNames() else "Helvetica-Bold", 22)
    canvas.drawString(22 * mm, h - 103 * mm, "Complete UML Diagrams")
    canvas.drawString(22 * mm, h - 116 * mm, "Explanation")
    canvas.setFont("Calibri" if "Calibri" in pdfmetrics.getRegisteredFontNames() else "Helvetica", 12)
    canvas.setFillColor(colors.HexColor("#DCE8F7"))
    canvas.drawString(22 * mm, h - 137 * mm, "Proposal-grounded analysis of six final UML diagrams")
    canvas.setFillColor(colors.HexColor("#E8EFF8"))
    canvas.roundRect(22 * mm, 42 * mm, w - 44 * mm, 37 * mm, 4 * mm, fill=1, stroke=0)
    canvas.setFillColor(NAVY)
    canvas.setFont("Calibri-Bold" if "Calibri-Bold" in pdfmetrics.getRegisteredFontNames() else "Helvetica-Bold", 10)
    canvas.drawString(30 * mm, 66 * mm, "DOCUMENT SCOPE")
    canvas.setFont("Calibri" if "Calibri" in pdfmetrics.getRegisteredFontNames() else "Helvetica", 9.5)
    canvas.drawString(30 * mm, 56 * mm, "Activity • Class • Sequence • PaymentTransaction • Order • Checkout Mandate")
    canvas.drawString(30 * mm, 48 * mm, "Prepared for university Software Engineering submission")
    canvas.restoreState()


def make_document(styles):
    portrait_size = A4
    landscape_size = landscape(A4)
    doc = NumberedDocTemplate(
        str(OUT),
        pagesize=portrait_size,
        leftMargin=17 * mm,
        rightMargin=17 * mm,
        topMargin=24 * mm,
        bottomMargin=19 * mm,
        title="AgentOps - Complete UML Diagrams Explanation",
        author="AgentOps, Group 30",
        subject="AgentPay - Nexus UML documentation",
    )
    pw, ph = portrait_size
    lw, lh = landscape_size
    cover_frame = Frame(0, 0, pw, ph, id="cover", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    pframe = Frame(17 * mm, 19 * mm, pw - 34 * mm, ph - 43 * mm, id="portrait")
    lframe = Frame(15 * mm, 17 * mm, lw - 30 * mm, lh - 39 * mm, id="landscape")
    doc.addPageTemplates([
        PageTemplate(id="Cover", pagesize=portrait_size, frames=[cover_frame], onPage=cover_page, autoNextPageTemplate="Portrait"),
        PageTemplate(id="Portrait", pagesize=portrait_size, frames=[pframe], onPage=page_chrome),
        PageTemplate(id="Landscape", pagesize=landscape_size, frames=[lframe], onPage=page_chrome),
    ])
    return doc


def p(text, style):
    return Paragraph(text, style)


def bullets(items, styles):
    return [p(f"•&nbsp;&nbsp;{html.escape(item)}", styles["Bullet"]) for item in items]


def callout(title, text, styles, color=BLUE):
    data = [[p(title, styles["TableHead"])], [p(text, styles["Callout"])]]
    table = Table(data, colWidths=[170 * mm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), color),
        ("BACKGROUND", (0, 1), (-1, -1), PALE),
        ("BOX", (0, 0), (-1, -1), 0.7, color),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return table


def table(headers, rows, widths, styles, font_size=8.2):
    data = [[p(h, styles["TableHead"]) for h in headers]]
    body_style = ParagraphStyle("TempTable", parent=styles["TableBody"], fontSize=font_size, leading=font_size + 2)
    for row in rows:
        data.append([p(str(c), body_style) for c in row])
    t = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
        ("GRID", (0, 0), (-1, -1), 0.45, LINE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, PALE2]),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return t


def section(story, number, title, styles, subtitle=None):
    story.append(p(f"{number}. {title}", styles["H1"]))
    story.append(AccentRule(45 * mm))
    story.append(Spacer(1, 4 * mm))
    if subtitle:
        story.append(p(subtitle, styles["Lead"]))


def fit_image(path: Path, max_w: float, max_h: float):
    with PILImage.open(path) as im:
        iw, ih = im.size
    scale = min(max_w / iw, max_h / ih)
    return Image(str(path), width=iw * scale, height=ih * scale)


def diagram_page(story, title, path, caption, styles, landscape_page=False, max_h=None):
    story.append(NextPageTemplate("Landscape" if landscape_page else "Portrait"))
    story.append(PageBreak())
    story.append(p(title, styles["H1"]))
    story.append(AccentRule(42 * mm))
    story.append(Spacer(1, 4 * mm))
    max_w = (landscape(A4)[0] - 34 * mm) if landscape_page else (A4[0] - 38 * mm)
    default_h = (landscape(A4)[1] - 70 * mm) if landscape_page else (A4[1] - 74 * mm)
    img = fit_image(path, max_w, max_h or default_h)
    img.hAlign = "CENTER"
    story.append(img)
    story.append(p(caption, styles["Caption"]))
    if landscape_page:
        story.append(NextPageTemplate("Portrait"))


def activity_content(story, s):
    section(story, 3, "Activity Diagram", s, "The activity model expresses the end-to-end proposal workflow, from identity validation and shopping intent through mandate verification, payment outcome, order handling and user-visible status.")
    story.append(p("The diagram is organised into six responsibility lanes: User; Shopping Agent; Merchant &amp; Cart; Secure Wallet &amp; AP2; Mock Bank &amp; Payment; and Audit &amp; Monitoring. Actions sit in the lane that owns the behaviour. Control moves horizontally only when responsibility changes and vertically through the normal purchase path.", s["Body"]))
    story.append(p("3.1 Main success path", s["H2"]))
    story.extend(bullets([
        "The user signs in with a mock identity and submits a natural-language shopping request.",
        "The Shopping Agent validates access, captures intent and constraints, and creates an intent mandate.",
        "The merchant searches the catalogue; the user selects an item and quantity; the merchant validates price and inventory.",
        "The merchant creates and signs the Checkout Mandate, represented in the model by the CheckoutMandate entity.",
        "The wallet verifies mandate integrity, signature, expiry, identity and binding before showing the exact terms.",
        "After explicit approval, the wallet creates and signs a Payment Mandate.",
        "The bank simulation validates the payment evidence, checks the account, balance and limits, then records an approved decision, ledger entry and receipt.",
        "The merchant validates the result, completes the order and updates inventory; audit information is correlated and the final status is shown to the user.",
    ], s))
    story.append(p("3.2 Decisions and alternative flows", s["H2"]))
    rows = [
        ("Identity and role", "[Authorized] continues; [Unauthorized] shows an access error and terminates that attempt."),
        ("Product availability", "[Available] permits selection; [Unavailable] informs the user, who may revise or cancel."),
        ("Price and inventory", "[Valid] permits Checkout Mandate creation; [Invalid] exposes the changed terms and allows revision or cancellation."),
        ("Checkout Mandate verification", "[Valid] permits exact-term review; [Invalid] records and displays a mandate rejection."),
        ("User approval", "[Approved] creates the Payment Mandate; [Rejected] records the user decision without attempting payment."),
        ("Payment Mandate verification", "[Valid] reaches account checks; [Invalid] produces a structured rejection."),
        ("Funds and limits", "[Sufficient] permits approval; [Insufficient] records a declined decision."),
        ("Payment result", "[Approved] completes the order; [Declined] leaves the order incomplete and returns an actionable outcome."),
    ]
    story.append(table(["Decision", "Meaning"], rows, [48 * mm, 122 * mm], s))
    story.append(p("3.3 UML interpretation", s["H2"]))
    story.append(p("The filled circle marks entry into the activity and the bullseye marks completion. Rounded rectangles are actions. Diamonds with one incoming and multiple guarded outgoing flows are decisions; blank diamonds with multiple incoming alternatives and one outgoing flow are merges. No fork or join is used because the proposal does not specify true concurrent control flows. Audit is represented as a cross-cutting responsibility without converting every business action into a sequential audit step.", s["Body"]))
    story.append(callout("Why this diagram matters", "It provides the broadest behavioural view: who acts, where validation occurs, which paths can stop safely, and how purchase approval is kept separate from payment execution.", s))


def class_content(story, s):
    section(story, 4, "Class Diagram", s, "The class model defines the stable domain concepts and service responsibilities that support the proposal workflow.")
    story.append(p("The model separates orchestration services from domain entities. Service classes perform catalogue, wallet, payment and audit operations; entities retain data and lifecycle behaviour. CheckoutMandate is the UML entity name for the proposal's Checkout Mandate concept.", s["Body"]))
    story.append(p("4.1 Service classes", s["H2"]))
    rows = [
        ("ShoppingAgent", "Interprets the request, maintains the shopping session and coordinates the user-facing purchase journey."),
        ("MerchantService", "Searches products, validates current price and stock, creates checkout evidence and completes an order after valid payment."),
        ("WalletService", "Presents exact terms, obtains approval, creates the PaymentMandate and verifies mandate evidence."),
        ("MockBankService", "Simulates verification, idempotency detection, balance/limit checks and authorization outcomes."),
        ("AuditService", "Collects events and exposes search, timeline and service-health information without performing business processing."),
    ]
    story.append(table(["Class", "Responsibility"], rows, [45 * mm, 125 * mm], s))
    story.append(p("4.2 Core entities", s["H2"]))
    rows = [
        ("User", "Mock identity and role used to initiate and approve a purchase."),
        ("ShoppingSession", "Context for one conversational shopping interaction."),
        ("Product", "Catalogue item with merchant, price and inventory information."),
        ("Checkout", "Selected items and exact commercial terms prepared for review."),
        ("Mandate", "Abstract evidence base with signature, expiry and binding validation."),
        ("CheckoutMandate", "Merchant-signed Checkout Mandate evidence binding the selected terms."),
        ("PaymentMandate", "Wallet-signed authorization evidence created after explicit user approval."),
        ("Account", "Simulated balance, status and transaction-limit context."),
        ("PaymentTransaction", "Authorization attempt and its decision, ledger and receipt lifecycle."),
        ("Order", "Merchant-side result that completes only after an approved payment result."),
        ("AuditEvent", "Traceable record of an important verification or transaction event."),
    ]
    story.append(table(["Entity", "Meaning"], rows, [55 * mm, 115 * mm], s, 7.8))
    story.append(p("4.3 Relationships and multiplicities", s["H2"]))
    story.append(p("A user may participate in shopping sessions; a session coordinates catalogue interaction and leads to a checkout. A checkout references selected products and is evidenced by one Checkout Mandate. Mandate is an abstract superclass specialised by CheckoutMandate and PaymentMandate, avoiding duplicated signature, expiry and binding behaviour. A payment transaction consumes payment evidence, checks an account through the bank simulation and produces one outcome for order handling. Audit events retain trace identifiers that connect evidence checks, payment decisions and order completion.", s["Body"]))
    story.append(p("Composition is appropriate only where a part has no meaningful lifecycle outside its owner; ordinary associations are used when concepts can be independently referenced. Generalisation is used only for the two mandate specialisations. Multiplicity labels express allowed cardinalities rather than execution order.", s["Body"]))
    story.append(callout("Terminology decision", "The proposal uses Checkout Mandate. The structural model consistently uses CheckoutMandate as the corresponding UML entity name.", s, GOLD))


def sequence_content(story, s):
    section(story, 5, "Sequence Diagram", s, "The interaction model explains how the principal participants collaborate during one purchase attempt and how mutually exclusive outcomes return to the user.")
    story.append(p("The lifelines are the User, ShoppingAgent, MerchantService, WalletService, MockBankService and AuditService. Time progresses downward. Solid messages request work; dashed messages return results. Nested alternative fragments show outcomes that cannot occur simultaneously.", s["Body"]))
    story.append(p("5.1 Interaction story", s["H2"]))
    steps = [
        ("1", "Start and interpret", "The user starts a shopping session. ShoppingAgent interprets the natural-language request and converts it into catalogue criteria."),
        ("2", "Discover and choose", "MerchantService returns matching products. ShoppingAgent presents options, and the user selects a product and quantity."),
        ("3", "Create evidence", "MerchantService creates a checkout, validates price and stock, signs the checkout evidence and records CHECKOUT_CREATED."),
        ("4", "Review terms", "WalletService reviews the checkout and verifies schema, signature, expiry, identity and binding. If valid, it displays the exact terms."),
        ("5", "Approve", "The user approves; WalletService creates the PaymentMandate and records USER_APPROVED."),
        ("6", "Authorize", "MockBankService verifies the mandate, detects duplicate idempotency keys, checks account balance and limits, and returns approved, declined or pending."),
        ("7", "Complete or stop", "On approval, the merchant completes the order and returns confirmation. On declined/pending or invalid checkout evidence, an actionable failure is shown instead."),
    ]
    story.append(table(["#", "Phase", "Explanation"], steps, [10 * mm, 37 * mm, 123 * mm], s))
    story.append(p("5.2 Alternative fragments", s["H2"]))
    story.extend(bullets([
        "[checkout mandate valid] opens the approval and payment path; [checkout mandate invalid, altered, or expired] returns a mandate rejection.",
        "[payment approved] records a ledger entry and receipt, completes the order and shows confirmation.",
        "[payment declined or pending] records the rejection-style outcome and returns a reason and retryability information; it does not complete the order.",
    ], s))
    story.append(p("5.3 Responsibilities visible in time", s["H2"]))
    story.append(p("The merchant owns commercial truth and order completion, the wallet owns trusted review and user-authorized payment evidence, and the bank simulation owns account-side authorization. AuditService receives events but does not decide business outcomes. This division prevents the ShoppingAgent from directly authorizing payment or mutating the payment ledger.", s["Body"]))
    story.append(callout("Sequence-to-state connection", "Only messages that change a domain object’s stable status become state transitions. Routine calls such as searching the catalogue remain interactions, not states.", s))


def payment_state_content(story, s):
    section(story, 6, "PaymentTransaction State Machine", s, "This state machine models one PaymentTransaction over one authorization attempt.")
    rows = [
        ("Created", "The transaction record exists with payment evidence and an idempotency key."),
        ("Verifying Mandate", "Signature, expiry, identity and checkout binding are being evaluated."),
        ("Ready for Authorization", "The payment evidence is valid and authorization may begin."),
        ("Processing", "Account status, balance and transaction limits are being evaluated."),
        ("Authorized", "The bank simulation approved the transaction and a decision can be finalized."),
        ("Completed", "Ledger entry and receipt are recorded; this is the successful terminal state."),
        ("Rejected", "Mandate evidence is invalid, altered, expired, unauthorized or unbound."),
        ("Declined", "Evidence is valid but account status, funds or limits prevent authorization."),
        ("Pending", "No conclusive decision is available for the current transaction attempt."),
    ]
    story.append(table(["State", "Interpretation"], rows, [48 * mm, 122 * mm], s))
    story.append(p("6.1 Successful lifecycle", s["H2"]))
    story.append(p("The initial pseudostate enters Created. submitForAuthorization() moves the object to Verifying Mandate. A valid verification guard leads to Ready for Authorization; authorize() enters Processing. If the account is active, balance is sufficient and limits are satisfied, the choice leads to Authorized. Ledger and receipt finalization then moves the transaction to Completed and the UML final pseudostate.", s["Body"]))
    story.append(p("6.2 Terminal alternatives", s["H2"]))
    story.extend(bullets([
        "Rejected is reached before account authorization when mandate evidence fails validation.",
        "Declined is reached after valid evidence when account, funds or limit checks fail.",
        "Pending represents an unavailable decision and terminates the current modeled attempt.",
        "No retry transition is drawn because the proposal does not define one.",
    ], s))
    story.append(p("6.3 Choice semantics", s["H2"]))
    story.append(p("The diamonds are UML choice pseudostates, not activities. Each branch is guarded and only one outcome is selected. Rejected, Declined and Pending remain distinct because they answer different questions: whether the evidence is acceptable, whether authorization is permitted, and whether a decision is currently available.", s["Body"]))


def order_state_content(story, s):
    section(story, 7, "Order State Diagram", s, "The Order diagram models the merchant-side result of one payment attempt, not the full shopping conversation.")
    story.append(p("The lifecycle begins in Awaiting Payment Result. A choice interprets the validated payment outcome. The order is not completed merely because a user approved payment; it completes only after an approved and valid result is returned to the merchant.", s["Body"]))
    rows = [
        ("Awaiting Payment Result", "The order context exists but has no accepted final payment outcome."),
        ("Completed", "[approved] / complete(payment) records successful completion; inventory update belongs to the merchant workflow."),
        ("Rejected", "[declined / invalid] / reject(reason) preserves the negative outcome and prevents completion."),
        ("Pending", "[pending] ends the current modeled payment attempt without representing a successful order."),
    ]
    story.append(table(["State", "Meaning"], rows, [48 * mm, 122 * mm], s))
    story.append(p("7.1 Terminal meaning", s["H2"]))
    story.append(p("Completed, Rejected and Pending are terminal outcomes for the scope of this diagram. Pending is deliberately terminal here because the proposal does not define a later callback, polling transition or retry that resolves the same modeled order attempt. Terminal does not mean that the wider system can never start another attempt; it means this lifecycle contains no supported outgoing transition.", s["Body"]))
    story.append(p("7.2 Relationship to payment", s["H2"]))
    story.append(p("PaymentTransaction describes authorization evidence and account-side outcomes. Order describes the merchant’s reaction to the validated result. The models therefore overlap in meaning but not ownership: payment can be Completed before the merchant marks the Order Completed, and an invalid/declined result can reject the order without creating a successful completion transition.", s["Body"]))
    story.append(callout("Important boundary", "User approval is permission to attempt payment. It is not itself payment approval and must not move the Order directly to Completed.", s, GOLD))


def checkout_state_content(story, s):
    section(story, 8, "CheckoutMandate State Diagram", s, "This diagram models the merchant-signed Checkout Mandate evidence that is reviewed before a Payment Mandate is created.")
    story.append(p("The proposal calls this evidence the Checkout Mandate. The UML class and state-machine entity name is CheckoutMandate.", s["Body"]))
    rows = [
        ("Awaiting Approval", "The merchant has created and signed the evidence; the wallet can present and verify the exact checkout terms."),
        ("Bound for Payment", "The user approved the exact valid terms and the checkout evidence is bound into the payment path."),
        ("Rejected", "The user rejected the terms or verification found the evidence invalid."),
    ]
    story.append(table(["State", "Meaning"], rows, [48 * mm, 122 * mm], s))
    story.append(p("8.1 Transitions", s["H2"]))
    story.extend(bullets([
        "create() / signByMerchant() enters Awaiting Approval.",
        "reviewAndVerify() evaluates the proposal-supported integrity and approval conditions.",
        "[approved & valid] / bind() reaches Bound for Payment.",
        "[rejected or invalid] / reject() reaches Rejected.",
    ], s))
    story.append(p("8.2 Terminal scope", s["H2"]))
    story.append(p("Bound for Payment is the validated terminal state for this diagram. The proposal explains creation, signing, review, verification and binding, but does not define a later Checkout Mandate status such as consumed, revoked or expired-after-binding. Those states are therefore not invented. Rejected is also terminal because no recovery transition is specified for the same mandate instance.", s["Body"]))
    story.append(callout("Separation from PaymentMandate", "The Checkout Mandate proves the checkout terms. The PaymentMandate records the user-authorized payment instruction. Binding the former prepares the payment path but does not itself authorize the bank transaction.", s))


def relationships_content(story, s):
    section(story, 9, "Relationships Between Diagrams", s, "Each UML type answers a different question while describing the same proposal-consistent system.")
    rows = [
        ("Activity", "What work happens, in what order, and under whose responsibility?"),
        ("Class", "What stable services and domain concepts exist, and how are they related?"),
        ("Sequence", "Which participants exchange messages during one purchase attempt?"),
        ("State machines", "How do PaymentTransaction, Order and Checkout Mandate change status over time?"),
    ]
    story.append(table(["View", "Question answered"], rows, [45 * mm, 125 * mm], s))
    story.append(p("9.1 Behaviour to structure", s["H2"]))
    story.append(p("Activity actions map to operations on service or entity classes. Search Product Catalogue maps to MerchantService.searchCatalogue(); mandate review maps to WalletService.verifyMandate(); account checks and authorization map to MockBankService; completion maps to Order.complete(payment); and trace collection maps to AuditService.collectEvent(). The class diagram supplies the owners of behaviour that the activity diagram shows in motion.", s["Body"]))
    story.append(p("9.2 Behaviour to interaction", s["H2"]))
    story.append(p("The sequence diagram expands the main activity path into calls and returns. For example, the activity action Create &amp; Sign Checkout Mandate is represented by MerchantService creating a checkout, validating price and stock and signing merchant evidence before returning it. Alternative fragments correspond to high-level decision branches without copying every merge node.", s["Body"]))
    story.append(p("9.3 Interaction to state", s["H2"]))
    story.append(p("createPaymentMandate and authorizePayment initiate the PaymentTransaction lifecycle. Bank responses determine Authorized, Declined or Pending. completeOrder(paymentResult) changes the Order only after a validated approved result. reviewAndVerify() causes the Checkout Mandate to become either Bound for Payment or Rejected. Routine messages that do not establish a stable condition remain outside state machines.", s["Body"]))
    story.append(callout("One system story", "The diagrams are complementary, not duplicate. Their terminology, responsibilities and outcome semantics line up around the same purchase attempt.", s, GREEN))


def scenario_content(story, s):
    section(story, 10, "End-to-End Success Scenario", s, "A narrative walkthrough of the primary path represented across all six diagrams.")
    paragraphs = [
        "A user enters AgentPay - Nexus with a mock identity. The Shopping Agent checks that the identity and role are acceptable, then receives a natural-language request describing the desired product and constraints. A ShoppingSession holds the context while the ShoppingAgent interprets the request and asks MerchantService for matching products.",
        "MerchantService returns current catalogue options with merchant, price and availability information. The Shopping Agent presents those options, and the user selects an item and quantity. Before forming evidence, MerchantService validates current price and stock. This prevents the system from approving stale commercial terms.",
        "The merchant creates a Checkout and signs the associated CheckoutMandate, which represents the Checkout Mandate named in the proposal. The mandate binds the chosen item, quantity, merchant, amount, expiry and related constraints. An audit event records creation with a trace identifier.",
        "WalletService receives the checkout evidence. It verifies structure, merchant signature, expiry, identity and checkout binding. Because the evidence is valid, the wallet displays the exact terms in a trusted approval surface. The user explicitly approves those terms.",
        "The wallet records approval and creates a PaymentMandate bound to the approved checkout. PaymentTransaction is created, verifies the mandate and becomes Ready for Authorization. MockBankService detects duplicate requests using the idempotency key, then checks account status, balance and transaction limits.",
        "The checks succeed. PaymentTransaction becomes Authorized, the decision is recorded, and ledger and receipt information are produced. The transaction becomes Completed. MerchantService receives the approved result, validates it, completes the Order and updates inventory. Order therefore becomes Completed only after payment success, not merely after user approval.",
        "AuditService correlates mandate checks, authorization decisions and order completion into a traceable timeline. Finally, the user sees the order identifier and receipt. The activity ends with a clear completed status while each domain object finishes in its own appropriate terminal state.",
    ]
    for i, text in enumerate(paragraphs, 1):
        story.append(KeepTogether([p(f"Stage {i}", s["H3"]), p(text, s["Body"])]))


def alternatives_content(story, s):
    section(story, 11, "Alternative and Failure Scenarios", s, "The proposal protects the payment journey by rejecting unsafe evidence and keeping non-success outcomes distinct.")
    rows = [
        ("Unauthorized identity", "Access validation fails; an error is displayed and no purchase evidence is created."),
        ("Product unavailable", "The user is informed and may revise the request or cancel the attempt."),
        ("Price/stock changed", "The stale selection is not signed; the user may revise or stop."),
        ("User rejects terms", "Approval is recorded as rejected; no PaymentMandate or bank authorization follows."),
        ("Invalid Checkout Mandate", "The wallet rejects altered, expired, incorrectly signed or unbound checkout evidence."),
        ("Invalid Payment Mandate", "PaymentTransaction ends Rejected before account authorization."),
        ("Insufficient funds or limits", "The transaction ends Declined and the order is not completed."),
        ("Duplicate request", "Idempotency detection prevents unintended repeated execution and permits a consistent existing result."),
        ("Decision unavailable", "The transaction and current order attempt end Pending; no unsupported automatic retry is shown."),
    ]
    story.append(table(["Scenario", "Modeled response"], rows, [52 * mm, 118 * mm], s, 7.9))
    story.append(p("11.1 Why Rejected, Declined and Pending differ", s["H2"]))
    story.append(p("Rejected normally means evidence or approval conditions are unacceptable. Declined means structurally valid payment evidence reached authorization but account-side policy or funds prevented approval. Pending means the current attempt has no final bank decision. Keeping them distinct improves user messages, audit interpretation and lifecycle correctness.", s["Body"]))
    story.append(p("11.2 Recovery boundaries", s["H2"]))
    story.append(p("The activity flow permits the user to revise a shopping request after catalogue or pricing problems because the proposal explicitly supports that interaction. The state diagrams do not add retry loops for PaymentTransaction, Order or Checkout Mandate because the proposal does not specify state-preserving recovery for those same instances.", s["Body"]))


def validation_content(story, s):
    section(story, 12, "Validation and Security Logic", s, "Security is expressed as evidence validation, explicit approval, controlled authorization and auditable outcomes rather than as decorative notation.")
    rows = [
        ("Identity and role", "Confirms that the mock actor is permitted to enter the requested flow."),
        ("Exact terms", "Displays item, price, merchant, expiry and constraints before approval."),
        ("Signature", "Detects evidence that was not signed by the expected merchant or wallet."),
        ("Expiry", "Rejects evidence outside its approved time window."),
        ("Binding", "Confirms that the mandate belongs to the intended checkout and payment context."),
        ("Price and stock", "Prevents payment evidence from being produced for stale commercial conditions."),
        ("Account/balance/limits", "Applies the simulated bank’s authorization rules."),
        ("Idempotency", "Prevents duplicate payment execution for a repeated logical request."),
        ("Trace correlation", "Connects checks, decisions, receipts and order outcomes for review."),
    ]
    story.append(table(["Control", "Purpose"], rows, [47 * mm, 123 * mm], s))
    story.append(p("12.1 Trust boundaries", s["H2"]))
    story.append(p("ShoppingAgent may coordinate but does not authorize payment. MerchantService owns catalogue truth and signs checkout evidence. WalletService owns trusted display and the user-approved PaymentMandate. MockBankService owns account-side authorization. These boundaries are reflected in swimlanes, message directions, class methods and state transition triggers.", s["Body"]))
    story.append(p("12.2 Failure-safe behaviour", s["H2"]))
    story.append(p("Invalid, expired, altered or unbound evidence is rejected before funds are evaluated. A decline or pending result never takes the Order to Completed. Inventory updates occur only after a valid approved payment result. These constraints prevent optimistic completion and keep the diagrams consistent with the proposal’s failure-safe goals.", s["Body"]))


def audit_content(story, s):
    section(story, 13, "Audit and Traceability", s, "Audit information provides evidence about the journey without becoming the owner of business decisions.")
    story.append(p("AuditService collects significant events such as CHECKOUT_CREATED, USER_APPROVED, PAYMENT_APPROVED, PAYMENT_REJECTED, MANDATE_REJECTED and ORDER_COMPLETED. AuditEvent stores identifiers, timestamps, event type and useful metadata so a transaction timeline can be reconstructed across service boundaries.", s["Body"]))
    story.append(p("13.1 Trace model", s["H2"]))
    rows = [
        ("Trace ID", "Correlates one purchase/payment journey across participating services."),
        ("Mandate identifiers", "Relate checkout and payment evidence to their verification outcomes."),
        ("Idempotency key", "Relates duplicate authorization requests to one logical attempt."),
        ("Decision and receipt", "Preserve the result that controls order completion."),
        ("Timeline", "Orders important events for operational review and demonstration."),
    ]
    story.append(table(["Trace element", "Use"], rows, [48 * mm, 122 * mm], s))
    story.append(p("13.2 Cross-cutting representation", s["H2"]))
    story.append(p("The activity diagram groups trace correlation near the end rather than drawing an audit detour after every action. The sequence diagram sends selected events to AuditService at meaningful milestones. The class diagram keeps AuditService and AuditEvent focused on collection and retrieval. State diagrams omit audit operations unless an event directly causes a state change. This avoids over-modeling while retaining traceability.", s["Body"]))
    story.append(callout("Audit principle", "Observability records what happened; it does not decide whether a mandate is valid, a payment is approved or an order is completed.", s))


def summary_content(story, s):
    section(story, 14, "Summary", s, "Together, the six diagrams present a coherent, proposal-based specification of AgentPay - Nexus.")
    story.append(p("The Activity Diagram gives the complete business flow and guarded alternatives. The Class Diagram defines the services and entities that own those responsibilities. The Sequence Diagram shows the messages exchanged during a purchase attempt. The three State Diagrams clarify the lifecycles of PaymentTransaction, Order and CheckoutMandate.", s["Body"]))
    story.append(p("The shared story is consistent: the merchant establishes current checkout terms; the wallet verifies and displays those terms; the user explicitly approves; payment evidence is created and verified; the bank simulation evaluates account conditions; only an approved result permits order completion; and important outcomes are traceable. Negative paths stop safely without inventing unsupported retries or later states.", s["Body"]))
    story.append(p("14.1 Final consistency checklist", s["H2"]))
    checks = [
        ("✓", "Checkout Mandate terminology is consistently represented by CheckoutMandate."),
        ("✓", "Service and entity names are consistent across behavioural and structural views."),
        ("✓", "User approval is separated from payment authorization."),
        ("✓", "Order completion requires a valid approved payment result."),
        ("✓", "Rejected, Declined and Pending outcomes remain semantically distinct."),
        ("✓", "Pending is terminal for the current modeled Order payment attempt."),
        ("✓", "Bound for Payment is terminal for the validated Checkout Mandate lifecycle."),
        ("✓", "No retry, revocation, consumption or callback lifecycle was invented."),
        ("✓", "Audit remains observational and does not own business processing."),
    ]
    story.append(table(["", "Confirmed"], checks, [12 * mm, 158 * mm], s))
    story.append(Spacer(1, 8 * mm))
    story.append(callout("Submission conclusion", "The UML set is ready to accompany the AgentOps / AgentPay - Nexus proposal as a clear university Software Engineering specification.", s, GREEN))


def build_story(styles):
    story = []
    # Cover template draws the whole page; this invisible flowable advances it.
    story.append(Spacer(1, 250 * mm))
    story.append(PageBreak())

    section(story, 1, "Document Purpose", styles, "This report explains the final UML documentation for AgentPay - Nexus, the AgentOps Group 30 project.")
    story.append(p("The project is a reference system for agent-assisted purchasing and payment. It connects conversational product discovery, merchant-controlled checkout evidence, trusted wallet approval, AP2-style mandate verification, simulated bank authorization and end-to-end auditing. The proposal is the primary source of truth; the diagrams provide complementary behavioural, structural, interaction and lifecycle views.", styles["Body"]))
    story.append(p("The report includes the final Activity Diagram, Class Diagram, Sequence Diagram and three state machines: PaymentTransaction, Order and CheckoutMandate. Each diagram appears before its detailed explanation. Enlarged detail panels are supplied for the two vertically dense diagrams so labels remain readable in A4 format.", styles["Body"]))
    story.append(callout("Terminology used throughout", "“Checkout Mandate” is the proposal term. “CheckoutMandate” is the consistent UML entity name for that concept.", styles, GOLD))
    story.append(p("1.1 Scope and modelling discipline", styles["H2"]))
    story.extend(bullets([
        "Only proposal-supported actors, services, entities, states, transitions and failure paths are explained.",
        "The system uses simulated identities, products, funds and banking responses; it is not a live banking deployment.",
        "Each UML type retains its proper purpose: activity for workflow, class for structure, sequence for interaction and state machines for object lifecycles.",
        "The explanations avoid inventing unsupported retries, callbacks, revocation or post-binding mandate states.",
    ], styles))

    story.append(PageBreak())
    section(story, 2, "Table of Contents", styles)
    toc = TableOfContents()
    toc.levelStyles = [styles["TOC0"], styles["TOC1"]]
    toc.dotsMinLevel = 0
    story.append(toc)

    # 3 Activity: overview + three detail pages before explanation.
    diagram_page(story, "3. Activity Diagram — Final Overview", FIG / "activity.png", "Figure 1. Final proposal-based UML Activity Diagram.", styles, max_h=A4[1] - 72 * mm)
    for i in range(1, 4):
        diagram_page(story, f"3. Activity Diagram — Detail {i} of 3", FIG / f"activity_detail_{i}.png", f"Figure 1.{i}. Enlarged activity-flow detail; the complete diagram appears in Figure 1.", styles, landscape_page=True)
    story.append(PageBreak())
    activity_content(story, styles)

    # 4 Class.
    diagram_page(story, "4. Class Diagram — Final", FIG / "class.png", "Figure 2. Final AgentPay - Nexus UML Class Diagram.", styles, landscape_page=True)
    story.append(PageBreak())
    class_content(story, styles)

    # 5 Sequence.
    diagram_page(story, "5. Sequence Diagram — Final Overview", FIG / "sequence.png", "Figure 3. Final AgentPay - Nexus UML Sequence Diagram.", styles, max_h=A4[1] - 72 * mm)
    for i in range(1, 4):
        diagram_page(story, f"5. Sequence Diagram — Detail {i} of 3", FIG / f"sequence_detail_{i}.png", f"Figure 3.{i}. Enlarged interaction detail; the complete diagram appears in Figure 3.", styles, landscape_page=True)
    story.append(PageBreak())
    sequence_content(story, styles)

    # 6 Payment state.
    diagram_page(story, "6. PaymentTransaction State Machine — Final", FIG / "payment.png", "Figure 4. PaymentTransaction lifecycle. Side outcomes terminate the current transaction attempt.", styles, landscape_page=True)
    story.append(PageBreak())
    payment_state_content(story, styles)

    # 7 Order state.
    diagram_page(story, "7. Order State Diagram — Final", FIG / "order.png", "Figure 5. Order lifecycle for the current payment attempt.", styles, landscape_page=True)
    story.append(PageBreak())
    order_state_content(story, styles)

    # 8 Checkout Mandate state.
    diagram_page(story, "8. CheckoutMandate State Diagram — Final", FIG / "checkout.png", "Figure 6. Checkout Mandate lifecycle: approval and validation bind the checkout evidence for payment.", styles, landscape_page=True)
    story.append(PageBreak())
    checkout_state_content(story, styles)

    story.append(PageBreak())
    relationships_content(story, styles)
    story.append(PageBreak())
    scenario_content(story, styles)
    story.append(PageBreak())
    alternatives_content(story, styles)
    story.append(PageBreak())
    validation_content(story, styles)
    story.append(PageBreak())
    audit_content(story, styles)
    story.append(PageBreak())
    summary_content(story, styles)
    return story


def verify_output() -> None:
    if not OUT.exists() or OUT.stat().st_size < 100_000:
        raise RuntimeError("Final PDF was not created or is unexpectedly small")
    import pypdf
    reader = pypdf.PdfReader(str(OUT))
    if len(reader.pages) < 20:
        raise RuntimeError(f"Unexpectedly short PDF: {len(reader.pages)} pages")
    text = "\n".join((page.extract_text() or "") for page in reader.pages)
    required = [
        "Activity Diagram", "Class Diagram", "Sequence Diagram",
        "PaymentTransaction State Machine", "Order State Diagram",
        "CheckoutMandate State Diagram", "End-to-End Success Scenario",
        "Audit and Traceability",
    ]
    missing = [item for item in required if item not in text]
    if missing:
        raise RuntimeError(f"Missing expected PDF content: {missing}")
    forbidden = "Component Diagram"
    if forbidden in text:
        raise RuntimeError(f"Forbidden phrase found in PDF: {forbidden}")


def main() -> None:
    ensure_dirs()
    font_setup()
    prepare_sources_and_figures()
    styles = build_styles()
    doc = make_document(styles)
    story = build_story(styles)
    doc.multiBuild(story)
    verify_output()
    print(OUT)


if __name__ == "__main__":
    main()
