from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.colors import HexColor, white
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfgen.canvas import Canvas
from pypdf import PdfReader


ROOT = Path(r"C:\Users\USER\Documents\ChatGPT\proj")
OUT_DIR = ROOT / "output" / "pdf"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT = OUT_DIR / "AgentOps_UML_State_Diagram_Explanation.pdf"


NAVY = HexColor("#0B1F3A")
BLUE = HexColor("#2563EB")
BLUE_LIGHT = HexColor("#EAF3FF")
BLUE_PALE = HexColor("#F4F8FF")
TEAL = HexColor("#0F766E")
GREEN = HexColor("#238636")
GREEN_LIGHT = HexColor("#E8F7EE")
RED = HexColor("#B42346")
RED_LIGHT = HexColor("#FFF0F3")
AMBER = HexColor("#C47F00")
AMBER_LIGHT = HexColor("#FFF7DB")
INK = HexColor("#172033")
MUTED = HexColor("#5B667A")
LINE = HexColor("#C9D3E1")
SOFT = HexColor("#F5F7FB")
WHITE = white


def try_register_fonts():
    candidates = [
        Path(r"C:\Windows\Fonts\segoeui.ttf"),
        Path(r"C:\Windows\Fonts\segoeuib.ttf"),
    ]
    if all(p.exists() for p in candidates):
        pdfmetrics.registerFont(TTFont("UI", str(candidates[0])))
        pdfmetrics.registerFont(TTFont("UI-Bold", str(candidates[1])))
        return "UI", "UI-Bold"
    return "Helvetica", "Helvetica-Bold"


FONT, FONT_BOLD = try_register_fonts()


def rounded(c: Canvas, x, y, w, h, fill, stroke=None, radius=10, width=1):
    c.setFillColor(fill)
    c.setStrokeColor(stroke or fill)
    c.setLineWidth(width)
    c.roundRect(x, y, w, h, radius, fill=1, stroke=1)


def text(c, x, y, value, size=10, color=INK, font=None, align="left"):
    c.setFont(font or FONT, size)
    c.setFillColor(color)
    if align == "center":
        c.drawCentredString(x, y, value)
    elif align == "right":
        c.drawRightString(x, y, value)
    else:
        c.drawString(x, y, value)


def wrap_lines(value, max_width, size, font=FONT):
    words = value.split()
    lines, current = [], ""
    for word in words:
        trial = word if not current else f"{current} {word}"
        if stringWidth(trial, font, size) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def wrapped(c, x, y, value, max_width, size=10, leading=None, color=INK,
            font=FONT, max_lines=None):
    leading = leading or size * 1.35
    lines = wrap_lines(value, max_width, size, font)
    if max_lines is not None:
        lines = lines[:max_lines]
    for line in lines:
        text(c, x, y, line, size, color, font)
        y -= leading
    return y


def page_header(c, page_no, title_value, subtitle=None, landscape_mode=False):
    w, h = landscape(A4) if landscape_mode else A4
    c.setFillColor(NAVY)
    c.rect(0, h - 38, w, 38, fill=1, stroke=0)
    text(c, 34, h - 25, "AGENTOPS  /  AGENTPAY - NEXUS", 9, WHITE, FONT_BOLD)
    text(c, w - 34, h - 25, f"PAGE {page_no}", 9, HexColor("#C9D7EA"), FONT_BOLD, "right")
    if title_value:
        text(c, 34, h - 72, title_value, 23, NAVY, FONT_BOLD)
    if subtitle:
        text(c, 34, h - 92, subtitle, 10.5, MUTED, FONT)


def footer(c, page_no, landscape_mode=False):
    w, _ = landscape(A4) if landscape_mode else A4
    c.setStrokeColor(LINE)
    c.setLineWidth(0.6)
    c.line(34, 27, w - 34, 27)
    text(c, 34, 14, "Software Engineering UML documentation", 8, MUTED)
    text(c, w - 34, 14, f"AgentOps  |  {page_no}", 8, MUTED, FONT, "right")


def pill(c, x, y, label, fill, color, w=None):
    w = w or max(70, stringWidth(label, FONT_BOLD, 8.5) + 22)
    rounded(c, x, y, w, 22, fill, fill, 11, 0.5)
    text(c, x + w / 2, y + 7, label, 8.5, color, FONT_BOLD, "center")
    return w


def draw_cover(c):
    w, h = A4
    c.setFillColor(HexColor("#F8FAFD"))
    c.rect(0, 0, w, h, fill=1, stroke=0)

    c.setFillColor(NAVY)
    c.rect(0, h - 250, w, 250, fill=1, stroke=0)
    c.setFillColor(BLUE)
    c.circle(w - 72, h - 74, 86, fill=1, stroke=0)
    c.setFillColor(HexColor("#1D4ED8"))
    c.circle(w - 30, h - 165, 105, fill=1, stroke=0)

    text(c, 42, h - 58, "AGENTOPS", 12, HexColor("#AFC8F6"), FONT_BOLD)
    text(c, 42, h - 103, "UML State Machine", 31, WHITE, FONT_BOLD)
    text(c, 42, h - 140, "Diagram Explanation", 31, WHITE, FONT_BOLD)
    text(c, 42, h - 181, "AgentPay - Nexus", 17, HexColor("#D8E6FF"), FONT)

    rounded(c, 42, h - 225, 222, 32, HexColor("#17345D"), HexColor("#40658F"), 16, 0.8)
    text(c, 153, h - 214, "MODELED OBJECT: PAYMENTTRANSACTION", 9, WHITE, FONT_BOLD, "center")

    text(c, 42, h - 302, "Document purpose", 16, NAVY, FONT_BOLD)
    y = h - 330
    description = (
        "This report explains the complete lifecycle of one PaymentTransaction in "
        "AgentPay - Nexus, from creation and mandate verification through bank "
        "authorization and final completion or failure."
    )
    y = wrapped(c, 42, y, description, 500, 11.5, 17, INK)

    card_y = h - 510
    card_w, gap = 158, 16
    cards = [
        ("MODEL", "PaymentTransaction", BLUE_LIGHT, BLUE),
        ("NORMAL OUTCOME", "Completed", GREEN_LIGHT, GREEN),
        ("ALTERNATIVES", "Rejected, Declined, Pending", RED_LIGHT, RED),
    ]
    for i, (kicker, value, fill, accent) in enumerate(cards):
        x = 42 + i * (card_w + gap)
        rounded(c, x, card_y, card_w, 104, fill, HexColor("#D5DFEC"), 12, 0.8)
        c.setFillColor(accent)
        c.rect(x, card_y + 96, card_w, 8, fill=1, stroke=0)
        text(c, x + 14, card_y + 70, kicker, 8, accent, FONT_BOLD)
        wrapped(c, x + 14, card_y + 48, value, card_w - 28, 11, 14, INK, FONT_BOLD)

    text(c, 42, 210, "Lifecycle at a glance", 16, NAVY, FONT_BOLD)
    stages = ["Created", "Verifying", "Ready", "Processing", "Authorized", "Completed"]
    x, y = 42, 164
    widths = [66, 72, 58, 72, 74, 72]
    for i, stage in enumerate(stages):
        pill(c, x, y, stage, GREEN_LIGHT if i > 3 else BLUE_LIGHT,
             GREEN if i > 3 else BLUE, widths[i])
        x += widths[i]
        if i != len(stages) - 1:
            text(c, x + 8, y + 7, "->", 10, MUTED, FONT_BOLD)
            x += 27

    rounded(c, 42, 78, 500, 54, WHITE, LINE, 10, 0.8)
    text(c, 58, 110, "PROJECT", 8, MUTED, FONT_BOLD)
    text(c, 58, 92, "AgentPay - Nexus", 10.5, NAVY, FONT_BOLD)
    text(c, 222, 110, "GROUP", 8, MUTED, FONT_BOLD)
    text(c, 222, 92, "AgentOps / Group 30", 10.5, NAVY, FONT_BOLD)
    text(c, 394, 110, "ARTIFACT", 8, MUTED, FONT_BOLD)
    text(c, 394, 92, "UML State Diagram", 10.5, NAVY, FONT_BOLD)
    footer(c, 1)
    c.showPage()


def arrow(c, x1, y1, x2, y2, color=HexColor("#334155"), width=1.4):
    c.setStrokeColor(color)
    c.setFillColor(color)
    c.setLineWidth(width)
    c.line(x1, y1, x2, y2)
    import math
    ang = math.atan2(y2 - y1, x2 - x1)
    size = 5.5
    p1 = (x2, y2)
    p2 = (x2 - size * math.cos(ang - 0.5), y2 - size * math.sin(ang - 0.5))
    p3 = (x2 - size * math.cos(ang + 0.5), y2 - size * math.sin(ang + 0.5))
    path = c.beginPath()
    path.moveTo(*p1)
    path.lineTo(*p2)
    path.lineTo(*p3)
    path.close()
    c.drawPath(path, fill=1, stroke=0)


def poly_arrow(c, points, color=HexColor("#334155")):
    c.setStrokeColor(color)
    c.setLineWidth(1.4)
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        c.line(x1, y1, x2, y2)
    arrow(c, points[-2][0], points[-2][1], points[-1][0], points[-1][1], color)


def state_box(c, x, y, label, kind="main", w=154, h=38):
    palette = {
        "main": (BLUE_LIGHT, BLUE, NAVY),
        "success": (GREEN_LIGHT, GREEN, HexColor("#14532D")),
        "failure": (RED_LIGHT, RED, HexColor("#7F1D1D")),
        "pending": (AMBER_LIGHT, AMBER, HexColor("#713F12")),
    }[kind]
    rounded(c, x, y, w, h, palette[0], palette[1], 8, 1.5)
    text(c, x + w / 2, y + 13, label, 10.5, palette[2], FONT_BOLD, "center")
    return (x, y, w, h)


def diamond(c, cx, cy, size=14):
    c.setFillColor(WHITE)
    c.setStrokeColor(HexColor("#42526B"))
    c.setLineWidth(1.5)
    p = c.beginPath()
    p.moveTo(cx, cy + size)
    p.lineTo(cx + size, cy)
    p.lineTo(cx, cy - size)
    p.lineTo(cx - size, cy)
    p.close()
    c.drawPath(p, fill=1, stroke=1)


def initial_node(c, cx, cy):
    c.setFillColor(NAVY)
    c.circle(cx, cy, 7, fill=1, stroke=0)


def final_node(c, cx, cy):
    c.setFillColor(WHITE)
    c.setStrokeColor(NAVY)
    c.setLineWidth(1.6)
    c.circle(cx, cy, 10, fill=1, stroke=1)
    c.setFillColor(NAVY)
    c.circle(cx, cy, 5.8, fill=1, stroke=0)


def label_bg(c, x, y, value, size=7.5, pad=4, align="center"):
    width = stringWidth(value, FONT, size) + pad * 2
    c.setFillColor(WHITE)
    c.rect(x - width / 2, y - 3, width, size + 5, fill=1, stroke=0)
    text(c, x, y, value, size, MUTED, FONT, align)


def draw_diagram(c):
    w, h = landscape(A4)
    c.setPageSize((w, h))
    page_header(c, 2, "PaymentTransaction State Machine", "Cleaned UML lifecycle for AgentPay - Nexus", True)

    cx = 421
    sw, sh = 154, 38
    created = state_box(c, cx - sw / 2, 454, "Created")
    verifying = state_box(c, cx - sw / 2, 389, "Verifying Mandate")
    ready = state_box(c, cx - sw / 2, 299, "Ready for Authorization")
    processing = state_box(c, cx - sw / 2, 234, "Processing")
    authorized = state_box(c, cx - sw / 2, 144, "Authorized", "success")
    completed = state_box(c, cx - sw / 2, 79, "Completed", "success")
    rejected = state_box(c, 76, 334, "Rejected", "failure")
    declined = state_box(c, 76, 179, "Declined", "failure")
    pending = state_box(c, 611, 179, "Pending", "pending")

    initial_node(c, cx, 513)
    arrow(c, cx, 506, cx, created[1] + sh)
    label_bg(c, 530, 493, "create(paymentMandate, idempotencyKey)")

    arrow(c, cx, created[1], cx, verifying[1] + sh)
    label_bg(c, 505, 432, "submitForAuthorization()")

    choice1_y = 354
    arrow(c, cx, verifying[1], cx, choice1_y + 14)
    label_bg(c, 482, 374, "verifyMandate()")
    diamond(c, cx, choice1_y)

    arrow(c, cx, choice1_y - 14, cx, ready[1] + sh)
    label_bg(c, 481, 324, "[mandate valid]")

    poly_arrow(c, [(cx - 14, choice1_y), (270, choice1_y), (270, 353), (230, 353)])
    label_bg(c, 302, 369, "[mandate invalid] / recordRejection()")

    arrow(c, cx, ready[1], cx, processing[1] + sh)
    label_bg(c, 482, 277, "authorize()")

    choice2_y = 199
    arrow(c, cx, processing[1], cx, choice2_y + 14)
    label_bg(c, 505, 229, "checkAccountBalanceAndLimits()")
    diamond(c, cx, choice2_y)

    poly_arrow(c, [(cx - 14, choice2_y), (270, choice2_y), (270, 198), (230, 198)])
    label_bg(c, 300, 209, "[declined] / recordDecision(reason)")

    poly_arrow(c, [(cx + 14, choice2_y), (570, choice2_y), (570, 198), (611, 198)])
    label_bg(c, 554, 209, "[decision unavailable] / returnPending()")

    arrow(c, cx, choice2_y - 14, cx, authorized[1] + sh)
    label_bg(c, 487, 171, "[authorized] / recordDecision()")

    arrow(c, cx, authorized[1], cx, completed[1] + sh)
    label_bg(c, 531, 128, "finalize() / recordLedgerEntry(), generateReceipt()")

    arrow(c, cx, completed[1], cx, 46)
    final_node(c, cx, 35)

    arrow(c, 153, rejected[1], 153, 303)
    final_node(c, 153, 292)

    arrow(c, 153, declined[1], 153, 148)
    final_node(c, 153, 137)

    arrow(c, 688, pending[1], 688, 148)
    final_node(c, 688, 137)

    rounded(c, 620, 315, 174, 88, BLUE_PALE, LINE, 10, 0.7)
    text(c, 634, 381, "MODELED OBJECT", 8, BLUE, FONT_BOLD)
    text(c, 634, 360, "PaymentTransaction", 12, NAVY, FONT_BOLD)
    wrapped(c, 634, 342,
            "The central path is the successful lifecycle. Side states are terminal outcomes for the current transaction attempt.",
            146, 8, 11, MUTED)

    footer(c, 2, True)
    c.showPage()
    c.setPageSize(A4)


def section_card(c, x, y, w, h, num, title_value, body, fill=WHITE, accent=BLUE):
    rounded(c, x, y, w, h, fill, LINE, 11, 0.7)
    c.setFillColor(accent)
    c.circle(x + 25, y + h - 25, 13, fill=1, stroke=0)
    text(c, x + 25, y + h - 29, str(num), 10, WHITE, FONT_BOLD, "center")
    text(c, x + 48, y + h - 30, title_value, 12, NAVY, FONT_BOLD)
    wrapped(c, x + 18, y + h - 55, body, w - 36, 9.6, 13.2, INK)


def path_bar(c, x, y, w, title_value, path_value, fill, accent):
    rounded(c, x, y, w, 46, fill, fill, 9, 0.5)
    text(c, x + 14, y + 28, title_value, 8.5, accent, FONT_BOLD)
    wrapped(c, x + 14, y + 13, path_value, w - 28, 8.6, 10.5, INK, FONT)


def draw_narrative(c):
    page_header(c, 3, "Lifecycle narrative", "How one PaymentTransaction moves through AgentPay - Nexus")
    w, h = A4
    margin = 34
    gap = 14
    card_w = (w - 2 * margin - gap) / 2
    section_card(
        c, margin, 560, card_w, 142, 1, "Creation and mandate validation",
        "The lifecycle starts when create(paymentMandate, idempotencyKey) produces a Created transaction. "
        "submitForAuthorization() moves it to Verifying Mandate. verifyMandate() evaluates the signed evidence. "
        "A valid mandate continues; an invalid mandate is recorded and rejected.",
        WHITE, BLUE,
    )
    section_card(
        c, margin + card_w + gap, 560, card_w, 142, 2, "Authorization decision",
        "A valid transaction reaches Ready for Authorization. authorize() starts Processing, where the Mock Bank "
        "checks account status, balance and transaction limits. The choice produces authorized, declined or pending.",
        WHITE, TEAL,
    )
    section_card(
        c, margin, 400, card_w, 142, 3, "Successful completion",
        "When the bank result is authorized, recordDecision() places the transaction in Authorized. finalize() then "
        "records the ledger entry and generates the receipt. The transaction reaches Completed and terminates successfully.",
        WHITE, GREEN,
    )
    section_card(
        c, margin + card_w + gap, 400, card_w, 142, 4, "Terminal alternatives",
        "Rejected represents mandate failure. Declined represents a definite unsuccessful bank decision. Pending represents "
        "a result that is unavailable for the current attempt. Each ends at a UML final pseudostate.",
        WHITE, RED,
    )

    text(c, margin, 366, "Complete lifecycle paths", 16, NAVY, FONT_BOLD)
    path_bar(c, margin, 300, w - 2 * margin, "SUCCESS",
             "Initial -> Created -> Verifying Mandate -> Ready for Authorization -> Processing -> Authorized -> Completed -> Final",
             GREEN_LIGHT, GREEN)
    path_bar(c, margin, 242, w - 2 * margin, "INVALID MANDATE",
             "Verifying Mandate -> [mandate invalid] -> Rejected -> Final",
             RED_LIGHT, RED)
    path_bar(c, margin, 184, w - 2 * margin, "BANK DECLINE",
             "Processing -> [declined] -> Declined -> Final",
             RED_LIGHT, RED)
    path_bar(c, margin, 126, w - 2 * margin, "PENDING RESULT",
             "Processing -> [decision unavailable] -> Pending -> Final",
             AMBER_LIGHT, AMBER)

    rounded(c, margin, 60, w - 2 * margin, 48, BLUE_PALE, HexColor("#C6D7F5"), 9, 0.7)
    text(c, margin + 14, 90, "WHY PENDING TERMINATES HERE", 8.5, BLUE, FONT_BOLD)
    wrapped(c, margin + 14, 74,
            "The proposal does not define polling, retry or recovery transitions for a pending result. The diagram therefore terminates the current transaction attempt without inventing unsupported behavior.",
            w - 2 * margin - 28, 8.8, 11, INK)
    footer(c, 3)
    c.showPage()


def draw_table(c, x, y_top, widths, headers, rows, row_h=35, header_h=28):
    total_w = sum(widths)
    c.setFillColor(NAVY)
    c.rect(x, y_top - header_h, total_w, header_h, fill=1, stroke=0)
    xx = x
    for head, width in zip(headers, widths):
        text(c, xx + 8, y_top - 18, head, 8.4, WHITE, FONT_BOLD)
        xx += width
    y = y_top - header_h
    for i, row in enumerate(rows):
        fill = WHITE if i % 2 == 0 else SOFT
        c.setFillColor(fill)
        c.setStrokeColor(LINE)
        c.setLineWidth(0.5)
        c.rect(x, y - row_h, total_w, row_h, fill=1, stroke=1)
        xx = x
        for j, (value, width) in enumerate(zip(row, widths)):
            c.setStrokeColor(LINE)
            if j:
                c.line(xx, y, xx, y - row_h)
            font = FONT_BOLD if j == 0 else FONT
            color = NAVY if j == 0 else INK
            lines = wrap_lines(value, width - 14, 8.2, font)
            ty = y - 12
            for line in lines[:3]:
                text(c, xx + 7, ty, line, 8.2, color, font)
                ty -= 10.2
            xx += width
        y -= row_h
    return y


def draw_reference(c):
    page_header(c, 4, "State and transition reference", "A concise interpretation for report readers and examiners")
    w, h = A4
    rows = [
        ("Created", "The PaymentTransaction exists with its mandate and idempotency key.", "submitForAuthorization()"),
        ("Verifying Mandate", "Signature, expiry, identity and checkout binding are evaluated.", "Valid or invalid mandate"),
        ("Ready for Authorization", "The verified transaction is eligible for bank authorization.", "authorize()"),
        ("Processing", "The bank checks account status, balance and transaction limits.", "Authorized, declined or unavailable"),
        ("Authorized", "A successful bank decision has been recorded.", "finalize()"),
        ("Completed", "Ledger entry and receipt are complete.", "Lifecycle terminates successfully"),
        ("Rejected", "Mandate verification failed.", "Lifecycle terminates"),
        ("Declined", "The bank produced a definite unsuccessful decision.", "Lifecycle terminates"),
        ("Pending", "A final bank decision was unavailable for this attempt.", "Lifecycle terminates for this attempt"),
    ]
    y = draw_table(c, 34, 718, [120, 255, 152], ["STATE", "MEANING", "LEAVES WHEN"], rows, 40, 28)

    text(c, 34, y - 28, "UML notation used", 15, NAVY, FONT_BOLD)
    card_y = y - 112
    card_w = 124
    items = [
        ("Initial", "Filled circle", BLUE),
        ("State", "Rounded rectangle", BLUE),
        ("Choice", "Diamond with guards", TEAL),
        ("Final", "Bullseye", NAVY),
    ]
    for i, (name, detail, accent) in enumerate(items):
        x = 34 + i * (card_w + 10)
        rounded(c, x, card_y, card_w, 68, WHITE, LINE, 9, 0.7)
        c.setFillColor(accent)
        c.circle(x + 18, card_y + 47, 6, fill=1, stroke=0)
        text(c, x + 32, card_y + 43, name, 9.5, NAVY, FONT_BOLD)
        wrapped(c, x + 12, card_y + 22, detail, card_w - 24, 8.2, 10, MUTED)

    note_y = card_y - 82
    rounded(c, 34, note_y, w - 68, 62, GREEN_LIGHT, HexColor("#B9DFC5"), 10, 0.7)
    text(c, 48, note_y + 41, "PROJECT CONSISTENCY", 8.5, GREEN, FONT_BOLD)
    wrapped(c, 48, note_y + 24,
            "The state names and transition order are consistent with the AgentOps proposal, the PaymentTransaction.status concept in the class design, and the authorization sequence used by the Mock Bank flow.",
            w - 96, 9, 11.4, INK)

    footer(c, 4)
    c.showPage()


def build():
    c = canvas.Canvas(str(OUT), pagesize=A4, pageCompression=1)
    c.setTitle("AgentOps - UML State Diagram Explanation")
    c.setAuthor("AgentOps / Group 30")
    c.setSubject("AgentPay - Nexus PaymentTransaction state-machine explanation")
    draw_cover(c)
    draw_diagram(c)
    draw_narrative(c)
    draw_reference(c)
    c.save()

    reader = PdfReader(str(OUT))
    assert len(reader.pages) == 4, f"Expected 4 pages, found {len(reader.pages)}"
    extracted = "\n".join(page.extract_text() or "" for page in reader.pages)
    required = [
        "PaymentTransaction State Machine",
        "Lifecycle narrative",
        "Complete lifecycle paths",
        "State and transition reference",
        "Pending",
        "Completed",
    ]
    missing = [item for item in required if item not in extracted]
    if missing:
        raise RuntimeError(f"Missing expected PDF text: {missing}")
    print(OUT)


if __name__ == "__main__":
    build()
