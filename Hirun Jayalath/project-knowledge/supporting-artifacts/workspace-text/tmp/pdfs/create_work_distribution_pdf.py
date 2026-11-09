from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


ROOT = Path(r"C:\Users\USER\Documents\ChatGPT\proj")
OUTPUT = ROOT / "output" / "pdf" / "balanced_full_stack_work_distribution.pdf"
OUTPUT.parent.mkdir(parents=True, exist_ok=True)

NAVY = colors.HexColor("#142B40")
BLUE = colors.HexColor("#243F63")
GOLD = colors.HexColor("#D99A20")
PALE_BLUE = colors.HexColor("#EDF3F8")
PALE_GOLD = colors.HexColor("#FFF7E6")
GRID = colors.HexColor("#C7D3DE")
TEXT = colors.HexColor("#1B2836")
MUTED = colors.HexColor("#5B6977")

styles = getSampleStyleSheet()
title_style = ParagraphStyle(
    "Title",
    parent=styles["Title"],
    fontName="Helvetica-Bold",
    fontSize=19,
    leading=23,
    textColor=NAVY,
    alignment=TA_CENTER,
    spaceAfter=2 * mm,
)
subtitle_style = ParagraphStyle(
    "Subtitle",
    parent=styles["Normal"],
    fontName="Helvetica",
    fontSize=8.5,
    leading=11,
    textColor=MUTED,
    alignment=TA_CENTER,
)
header_style = ParagraphStyle(
    "Header",
    parent=styles["Normal"],
    fontName="Helvetica-Bold",
    fontSize=7.3,
    leading=8.7,
    textColor=colors.white,
    alignment=TA_LEFT,
)
cell_style = ParagraphStyle(
    "Cell",
    parent=styles["Normal"],
    fontName="Helvetica",
    fontSize=7.0,
    leading=9.0,
    textColor=TEXT,
    alignment=TA_LEFT,
)
member_style = ParagraphStyle(
    "Member",
    parent=cell_style,
    fontName="Helvetica-Bold",
    fontSize=7.4,
    leading=9.2,
)
module_style = ParagraphStyle(
    "Module",
    parent=cell_style,
    fontName="Helvetica-Bold",
    fontSize=7.2,
    leading=9.1,
    textColor=NAVY,
)
workload_style = ParagraphStyle(
    "Workload",
    parent=cell_style,
    fontName="Helvetica-Bold",
    fontSize=8.4,
    leading=10,
    textColor=NAVY,
    alignment=TA_CENTER,
)
note_style = ParagraphStyle(
    "Note",
    parent=styles["Normal"],
    fontName="Helvetica",
    fontSize=7.5,
    leading=10,
    textColor=MUTED,
)


def p(text, style=cell_style):
    return Paragraph(text, style)


headers = [
    p("Member", header_style),
    p("Full-stack component", header_style),
    p("Frontend responsibilities", header_style),
    p("Backend responsibilities", header_style),
    p("Database responsibilities", header_style),
    p("Workload", header_style),
]

rows = [
    [
        p("Jayalath J.H.P.H.K.", member_style),
        p("Conversational Shopping Agent", module_style),
        p("Chat interface, shopping requests, streamed responses and order-progress screens"),
        p("Agent logic, WebSockets, Merchant tool calls and Intent Mandate creation"),
        p("Conversations, sessions and user-request records"),
        p("20%", workload_style),
    ],
    [
        p("Dahamsa WKMS", member_style),
        p("Merchant and Cart Service", module_style),
        p("Catalogue, product search, cart and merchant-admin screens"),
        p("Product, pricing, inventory, cart APIs and Cart Mandate creation"),
        p("Products, merchants, inventory, carts and orders"),
        p("20%", workload_style),
    ],
    [
        p("Seneviratne MVTP", member_style),
        p("Secure Wallet and AP2 Mandates", module_style),
        p("Wallet approval, spending constraints and mandate-detail screens"),
        p("Wallet APIs, Payment Mandate, signing, verification and identity controls"),
        p("Mandates, approvals, identities and signature metadata"),
        p("20%", workload_style),
    ],
    [
        p("Udeshika P S", member_style),
        p("Audit, Transaction and Monitoring Service", module_style),
        p("Audit dashboard, transaction timeline, trace viewer, search and verification-result screens"),
        p("Event collection, trace correlation, audit search, service-status monitoring and report generation"),
        p("Audit events, trace records, transaction history, verification results and system errors"),
        p("20%", workload_style),
    ],
    [
        p("Kamburawala K.K.D.S.V.", member_style),
        p("Mock Bank and Payment Service", module_style),
        p("Bank dashboard, account balance, payment-status and receipt screens"),
        p("Balance checking, authorization/decline logic, payment execution, idempotency and receipt APIs"),
        p("Accounts, balances, payment transactions, ledger entries and receipts"),
        p("20%", workload_style),
    ],
]


def footer(canvas, doc):
    canvas.saveState()
    width, _ = landscape(A4)
    canvas.setStrokeColor(GOLD)
    canvas.setLineWidth(1.2)
    canvas.line(18 * mm, 11 * mm, width - 18 * mm, 11 * mm)
    canvas.setFillColor(MUTED)
    canvas.setFont("Helvetica", 7)
    canvas.drawString(18 * mm, 7 * mm, "AgentOps Team 30 - Balanced Full-Stack Work Distribution")
    canvas.drawRightString(width - 18 * mm, 7 * mm, f"Page {doc.page}")
    canvas.restoreState()


doc = SimpleDocTemplate(
    str(OUTPUT),
    pagesize=landscape(A4),
    leftMargin=12 * mm,
    rightMargin=12 * mm,
    topMargin=12 * mm,
    bottomMargin=16 * mm,
    title="Balanced Full-Stack Work Distribution",
    author="AgentOps Team 30",
    subject="Final five-member project workload allocation",
)

table = Table(
    [headers] + rows,
    colWidths=[32 * mm, 40 * mm, 48 * mm, 54 * mm, 48 * mm, 18 * mm],
    repeatRows=1,
    hAlign="CENTER",
)
table.setStyle(
    TableStyle(
        [
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ALIGN", (-1, 0), (-1, -1), "CENTER"),
            ("TOPPADDING", (0, 0), (-1, 0), 7),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 7),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 1), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 1), (-1, -1), 8),
            ("BACKGROUND", (0, 1), (-1, 1), PALE_GOLD),
            ("BACKGROUND", (0, 2), (-1, 2), PALE_BLUE),
            ("BACKGROUND", (0, 3), (-1, 3), PALE_GOLD),
            ("BACKGROUND", (0, 4), (-1, 4), PALE_BLUE),
            ("BACKGROUND", (0, 5), (-1, 5), PALE_GOLD),
            ("GRID", (0, 0), (-1, -1), 0.45, GRID),
            ("LINEBELOW", (0, 0), (-1, 0), 1.4, GOLD),
        ]
    )
)

story = [
    Paragraph("Balanced Full-Stack Work Distribution", title_style),
    Paragraph(
        "Final allocation after exchanging Kamburawala and Udeshika's components. "
        "Each member owns frontend, backend, database, testing and documentation work.",
        subtitle_style,
    ),
    Spacer(1, 6 * mm),
    table,
    Spacer(1, 5 * mm),
    Paragraph(
        "Shared responsibility: all members implement their component integrations, containerize their own service, "
        "participate in CI/CD and deployment, and complete unit and integration testing. The 20% values are target "
        "shares and should be checked using story points during every sprint.",
        note_style,
    ),
]

doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(OUTPUT)
