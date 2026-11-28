from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(r"C:\Users\USER\Documents\ChatGPT\proj")
OUTPUT = ROOT / "output" / "pdf" / "common_responsibilities_all_members.pdf"
OUTPUT.parent.mkdir(parents=True, exist_ok=True)

NAVY = colors.HexColor("#142B40")
BLUE = colors.HexColor("#243F63")
GOLD = colors.HexColor("#D99A20")
PALE_BLUE = colors.HexColor("#EDF3F8")
PALE_GOLD = colors.HexColor("#FFF7E6")
GRID = colors.HexColor("#C7D3DE")
TEXT = colors.HexColor("#1B2836")
MUTED = colors.HexColor("#5B6977")

base = getSampleStyleSheet()
title_style = ParagraphStyle(
    "Title",
    parent=base["Title"],
    fontName="Helvetica-Bold",
    fontSize=20,
    leading=24,
    textColor=NAVY,
    alignment=TA_CENTER,
    spaceAfter=2 * mm,
)
subtitle_style = ParagraphStyle(
    "Subtitle",
    parent=base["Normal"],
    fontName="Helvetica",
    fontSize=9,
    leading=12,
    textColor=MUTED,
    alignment=TA_CENTER,
)
section_style = ParagraphStyle(
    "Section",
    parent=base["Heading2"],
    fontName="Helvetica-Bold",
    fontSize=11,
    leading=13,
    textColor=NAVY,
    spaceAfter=2 * mm,
)
bullet_style = ParagraphStyle(
    "Bullet",
    parent=base["Normal"],
    fontName="Helvetica",
    fontSize=8.4,
    leading=11,
    leftIndent=5 * mm,
    firstLineIndent=-3.5 * mm,
    textColor=TEXT,
    spaceAfter=0.9 * mm,
)
callout_style = ParagraphStyle(
    "Callout",
    parent=base["Normal"],
    fontName="Helvetica-Bold",
    fontSize=9,
    leading=12,
    textColor=NAVY,
)
header_style = ParagraphStyle(
    "TableHeader",
    parent=base["Normal"],
    fontName="Helvetica-Bold",
    fontSize=8.5,
    leading=10,
    textColor=colors.white,
)
cell_style = ParagraphStyle(
    "Cell",
    parent=base["Normal"],
    fontName="Helvetica",
    fontSize=8.5,
    leading=11,
    textColor=TEXT,
)
percent_style = ParagraphStyle(
    "Percent",
    parent=cell_style,
    fontName="Helvetica-Bold",
    alignment=TA_CENTER,
    textColor=NAVY,
)


def p(text, style=cell_style):
    return Paragraph(text, style)


def bullet(text):
    return Paragraph(f"- {text}", bullet_style)


def section(title, items):
    content = [Paragraph(title, section_style)]
    content.extend(bullet(item) for item in items)
    box = Table([[content]], colWidths=[174 * mm])
    box.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), PALE_BLUE),
                ("BOX", (0, 0), (-1, -1), 0.6, GRID),
                ("LEFTPADDING", (0, 0), (-1, -1), 6 * mm),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6 * mm),
                ("TOPPADDING", (0, 0), (-1, -1), 3 * mm),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5 * mm),
            ]
        )
    )
    return KeepTogether([box, Spacer(1, 2.4 * mm)])


def footer(canvas, doc):
    canvas.saveState()
    width, _ = A4
    canvas.setStrokeColor(GOLD)
    canvas.setLineWidth(1.2)
    canvas.line(18 * mm, 12 * mm, width - 18 * mm, 12 * mm)
    canvas.setFillColor(MUTED)
    canvas.setFont("Helvetica", 7)
    canvas.drawString(18 * mm, 8 * mm, "AgentOps Team 30 - Common Responsibilities")
    canvas.drawRightString(width - 18 * mm, 8 * mm, f"Page {doc.page}")
    canvas.restoreState()


doc = SimpleDocTemplate(
    str(OUTPUT),
    pagesize=A4,
    leftMargin=18 * mm,
    rightMargin=18 * mm,
    topMargin=16 * mm,
    bottomMargin=18 * mm,
    title="Common Responsibilities for All Five Members",
    author="AgentOps Team 30",
    subject="Shared responsibilities and workload structure",
)

story = [
    Paragraph("Common Responsibilities for All Five Members", title_style),
    Paragraph(
        "Every member owns a complete full-stack component and contributes to shared integration, quality, deployment and project delivery.",
        subtitle_style,
    ),
    Spacer(1, 6 * mm),
    section(
        "1. Requirements and planning",
        [
            "Research their component and relevant AP2 concepts.",
            "Write user stories, acceptance criteria and technical tasks.",
            "Estimate work using story points and update the project board.",
            "Participate in sprint planning, reviews and retrospectives.",
        ],
    ),
    section(
        "2. Full-stack development",
        [
            "Build a frontend interface for their component.",
            "Implement backend APIs, business logic and validation.",
            "Design and maintain the component's PostgreSQL tables and queries.",
            "Implement safe error handling and connected component workflows.",
        ],
    ),
    section(
        "3. API integration",
        [
            "Document APIs using OpenAPI and follow agreed JSON schemas.",
            "Implement and test their side of every component connection.",
            "Propagate transaction and trace IDs through requests.",
            "Send relevant component events to the Audit and Monitoring Service.",
            "Fix integration defects originating in their component.",
        ],
    ),
    section(
        "4. Testing",
        [
            "Write unit, API, database, frontend and integration tests.",
            "Cover positive, negative and failure scenarios.",
            "Review and test at least one other member's component.",
            "Record test results and correct assigned defects.",
        ],
    ),
    PageBreak(),
    Paragraph("Common Responsibilities - Continued", title_style),
    Spacer(1, 4 * mm),
    section(
        "5. Security",
        [
            "Apply authentication, authorization and role restrictions where required.",
            "Validate all inputs and protect credentials, keys and secrets.",
            "Return safe error messages without exposing sensitive information.",
            "Generate audit events for important and security-sensitive actions.",
        ],
    ),
    section(
        "6. Deployment",
        [
            "Create and maintain a Dockerfile for their component.",
            "Configure environment variables and add the service to Docker Compose.",
            "Participate in CI/CD, shared-environment testing and final deployment.",
            "Support recovery testing and fix component-specific deployment failures.",
        ],
    ),
    section(
        "7. Documentation",
        [
            "Maintain component architecture, API and database documentation.",
            "Provide setup instructions, test evidence and known limitations.",
            "Maintain an accurate individual contribution record.",
        ],
    ),
    section(
        "8. Team responsibilities",
        [
            "Attend weekly team, supervisor and industry-mentor meetings.",
            "Participate in code reviews, sprint demonstrations and knowledge sharing.",
            "Contribute to the final report, presentation and demonstration rehearsals.",
        ],
    ),
    Spacer(1, 1 * mm),
    Paragraph("Suggested workload structure per member", section_style),
]

workload_data = [
    [p("Work category", header_style), p("Suggested share", header_style)],
    [p("Primary component development"), p("55%", percent_style)],
    [p("Integration"), p("15%", percent_style)],
    [p("Testing and defect correction"), p("15%", percent_style)],
    [p("Documentation and deployment"), p("10%", percent_style)],
    [p("Reviews and presentations"), p("5%", percent_style)],
]
workload_table = Table(workload_data, colWidths=[132 * mm, 42 * mm], repeatRows=1)
workload_table.setStyle(
    TableStyle(
        [
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ALIGN", (1, 0), (1, -1), "CENTER"),
            ("LEFTPADDING", (0, 0), (-1, -1), 7),
            ("RIGHTPADDING", (0, 0), (-1, -1), 7),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("BACKGROUND", (0, 1), (-1, 1), PALE_GOLD),
            ("BACKGROUND", (0, 2), (-1, 2), PALE_BLUE),
            ("BACKGROUND", (0, 3), (-1, 3), PALE_GOLD),
            ("BACKGROUND", (0, 4), (-1, 4), PALE_BLUE),
            ("BACKGROUND", (0, 5), (-1, 5), PALE_GOLD),
            ("GRID", (0, 0), (-1, -1), 0.45, GRID),
            ("LINEBELOW", (0, 0), (-1, 0), 1.3, GOLD),
        ]
    )
)
story.extend(
    [
        workload_table,
        Spacer(1, 5 * mm),
        Table(
            [[Paragraph(
                "Expected result: every member delivers a complete, tested, documented and containerized full-stack component while sharing integration and deployment responsibilities.",
                callout_style,
            )]],
            colWidths=[174 * mm],
            style=TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), PALE_GOLD),
                    ("BOX", (0, 0), (-1, -1), 0.7, GOLD),
                    ("LEFTPADDING", (0, 0), (-1, -1), 6 * mm),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 6 * mm),
                    ("TOPPADDING", (0, 0), (-1, -1), 3 * mm),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 3 * mm),
                ]
            ),
        ),
    ]
)

doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(OUTPUT)
