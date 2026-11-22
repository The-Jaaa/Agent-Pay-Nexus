from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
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
OUTPUT = ROOT / "output" / "pdf" / "agentpay_nexus_updated_project_proposal.pdf"
OUTPUT.parent.mkdir(parents=True, exist_ok=True)

NAVY = colors.HexColor("#132A3E")
BLUE = colors.HexColor("#244267")
GOLD = colors.HexColor("#D99A20")
PALE_BLUE = colors.HexColor("#EDF3F8")
PALE_GOLD = colors.HexColor("#FFF7E6")
GRID = colors.HexColor("#C7D3DE")
TEXT = colors.HexColor("#1D2A37")
MUTED = colors.HexColor("#5D6A77")
WHITE = colors.white

base = getSampleStyleSheet()

cover_kicker = ParagraphStyle(
    "CoverKicker",
    parent=base["Normal"],
    fontName="Helvetica-Bold",
    fontSize=9.5,
    leading=12,
    textColor=GOLD,
    alignment=TA_CENTER,
    spaceAfter=4 * mm,
)
cover_title = ParagraphStyle(
    "CoverTitle",
    parent=base["Title"],
    fontName="Helvetica-Bold",
    fontSize=30,
    leading=34,
    textColor=NAVY,
    alignment=TA_CENTER,
    spaceAfter=4 * mm,
)
cover_subtitle = ParagraphStyle(
    "CoverSubtitle",
    parent=base["Normal"],
    fontName="Helvetica",
    fontSize=12,
    leading=17,
    textColor=BLUE,
    alignment=TA_CENTER,
)
doc_title = ParagraphStyle(
    "DocTitle",
    parent=base["Title"],
    fontName="Helvetica-Bold",
    fontSize=19,
    leading=23,
    textColor=NAVY,
    alignment=TA_LEFT,
    spaceAfter=3 * mm,
)
h1 = ParagraphStyle(
    "H1",
    parent=base["Heading1"],
    fontName="Helvetica-Bold",
    fontSize=16,
    leading=20,
    textColor=NAVY,
    spaceBefore=1 * mm,
    spaceAfter=4 * mm,
)
h2 = ParagraphStyle(
    "H2",
    parent=base["Heading2"],
    fontName="Helvetica-Bold",
    fontSize=11.5,
    leading=14,
    textColor=BLUE,
    spaceBefore=3 * mm,
    spaceAfter=2 * mm,
)
body = ParagraphStyle(
    "Body",
    parent=base["BodyText"],
    fontName="Helvetica",
    fontSize=9.2,
    leading=13.2,
    textColor=TEXT,
    alignment=TA_JUSTIFY,
    spaceAfter=3 * mm,
)
body_left = ParagraphStyle(
    "BodyLeft",
    parent=body,
    alignment=TA_LEFT,
)
small = ParagraphStyle(
    "Small",
    parent=body,
    fontSize=7.8,
    leading=10.2,
    alignment=TA_LEFT,
    spaceAfter=0,
)
small_bold = ParagraphStyle(
    "SmallBold",
    parent=small,
    fontName="Helvetica-Bold",
    textColor=NAVY,
)
bullet = ParagraphStyle(
    "Bullet",
    parent=body_left,
    leftIndent=5 * mm,
    firstLineIndent=-3.5 * mm,
    spaceAfter=1.4 * mm,
)
req_id = ParagraphStyle(
    "ReqID",
    parent=small_bold,
    alignment=TA_CENTER,
)
table_header = ParagraphStyle(
    "TableHeader",
    parent=small,
    fontName="Helvetica-Bold",
    textColor=WHITE,
    fontSize=8,
    leading=10,
)
table_header_center = ParagraphStyle(
    "TableHeaderCenter",
    parent=table_header,
    alignment=TA_CENTER,
)
toc_heading = ParagraphStyle(
    "TOCHeading",
    parent=h2,
    fontSize=12,
    leading=15,
    textColor=NAVY,
    spaceBefore=0,
)
toc_item = ParagraphStyle(
    "TOCItem",
    parent=body_left,
    fontSize=10,
    leading=14,
    leftIndent=4 * mm,
    spaceAfter=2 * mm,
)
signature_label = ParagraphStyle(
    "SignatureLabel",
    parent=body_left,
    fontName="Helvetica-Bold",
    fontSize=9.5,
    leading=12,
    textColor=NAVY,
)
reference_style = ParagraphStyle(
    "Reference",
    parent=body_left,
    fontSize=8.3,
    leading=11.2,
    leftIndent=5 * mm,
    firstLineIndent=-5 * mm,
    spaceAfter=2.2 * mm,
)


def P(text, style=body_left):
    return Paragraph(text, style)


def B(text):
    return Paragraph(f"- {text}", bullet)


def stripe_table(data, widths, header=True, align_last=False, font_small=True):
    table = Table(data, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    commands = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("GRID", (0, 0), (-1, -1), 0.45, GRID),
    ]
    if header:
        commands += [
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("LINEBELOW", (0, 0), (-1, 0), 1.3, GOLD),
        ]
    start = 1 if header else 0
    for row in range(start, len(data)):
        commands.append(("BACKGROUND", (0, row), (-1, row), PALE_GOLD if row % 2 else PALE_BLUE))
    if align_last:
        commands.append(("ALIGN", (-1, 0), (-1, -1), "CENTER"))
    table.setStyle(TableStyle(commands))
    return table


def footer(canvas, doc):
    canvas.saveState()
    width, height = A4
    if doc.page > 1:
        canvas.setStrokeColor(GOLD)
        canvas.setLineWidth(1.1)
        canvas.line(17 * mm, 13 * mm, width - 17 * mm, 13 * mm)
        canvas.setFillColor(MUTED)
        canvas.setFont("Helvetica", 7)
        canvas.drawString(17 * mm, 9 * mm, "AgentPay - Nexus | AgentOps | Group 30")
        canvas.drawRightString(width - 17 * mm, 9 * mm, f"Page {doc.page}")
    canvas.restoreState()


doc = SimpleDocTemplate(
    str(OUTPUT),
    pagesize=A4,
    leftMargin=17 * mm,
    rightMargin=17 * mm,
    topMargin=16 * mm,
    bottomMargin=18 * mm,
    title="AgentPay - Nexus Updated Project Proposal",
    author="AgentOps - Group 30",
    subject="AP2 end-to-end agentic payment web application reference implementation",
)

story = []

# Cover page
story += [
    Spacer(1, 13 * mm),
    Paragraph("FACULTY OF INFORMATION TECHNOLOGY", cover_kicker),
    Paragraph("IN2901 Software Development Project", cover_subtitle),
    Spacer(1, 20 * mm),
    Table([[""]], colWidths=[45 * mm], rowHeights=[2.3 * mm], style=TableStyle([("BACKGROUND", (0, 0), (-1, -1), GOLD)]), hAlign="CENTER"),
    Spacer(1, 10 * mm),
    Paragraph("AgentPay - Nexus", cover_title),
    Paragraph("AP2 End-to-End Agentic Payment Web Application<br/>Reference Implementation", cover_subtitle),
    Spacer(1, 17 * mm),
]

cover_meta = [
    [P("Group name", small_bold), P("AgentOps", small)],
    [P("Group number", small_bold), P("30", small)],
    [P("Academic supervisor", small_bold), P("Ms. Nipuni Chandamali", small)],
    [P("Industry mentor organization", small_bold), P("WSO2", small)],
    [P("Project duration", small_bold), P("One year", small)],
    [P("Document status", small_bold), P("Updated Project Proposal - September 2026", small)],
]
meta_table = Table(cover_meta, colWidths=[48 * mm, 95 * mm], hAlign="CENTER")
meta_table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, -1), PALE_BLUE),
    ("BOX", (0, 0), (-1, -1), 0.7, GRID),
    ("INNERGRID", (0, 0), (-1, -1), 0.35, GRID),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("LEFTPADDING", (0, 0), (-1, -1), 8),
    ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ("TOPPADDING", (0, 0), (-1, -1), 7),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
]))
story += [meta_table, Spacer(1, 13 * mm), Paragraph("Team members", toc_heading)]

team_cover = [
    [P("Index number", table_header), P("Name", table_header)],
    [P("[REDACTED:student-id]", small), P("Jayalath J.H.P.H.K.", small)],
    [P("[REDACTED:student-id]", small), P("Dahamsa WKMS", small)],
    [P("[REDACTED:student-id]", small), P("Seneviratne MVTP", small)],
    [P("[REDACTED:student-id]", small), P("Udeshika P S", small)],
    [P("[REDACTED:student-id]", small), P("Kamburawala K.K.D.S.V.", small)],
]
story += [stripe_table(team_cover, [42 * mm, 101 * mm]), Spacer(1, 9 * mm)]
story.append(Paragraph("Industry Project Proposed by WSO2", cover_kicker))
story.append(PageBreak())

# Contents and executive summary
story += [
    Paragraph("Updated Project Proposal", doc_title),
    Paragraph("Proposal contents", toc_heading),
]
toc_items = [
    "1. Introduction and Background",
    "2. Problem Statement",
    "3. Comparison with Existing Systems",
    "4. Technology Stack and Justification",
    "5. Requirements",
    "6. Functional Requirements",
    "7. Non-Functional Requirements",
    "8. Individual Work Distribution",
    "9. References",
    "10. Academic Supervisor Approval and Signature",
]
toc_table = Table(
    [[Paragraph(item, toc_item)] for item in toc_items],
    colWidths=[176 * mm],
    hAlign="LEFT",
)
toc_table.setStyle(TableStyle([
    ("LEFTPADDING", (0, 0), (-1, -1), 0),
    ("RIGHTPADDING", (0, 0), (-1, -1), 0),
    ("TOPPADDING", (0, 0), (-1, -1), 1),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
]))
story.append(toc_table)

story += [
    Spacer(1, 5 * mm),
    Paragraph("Executive summary", h2),
    Paragraph(
        "AgentPay - Nexus is a secure web-based reference implementation of an agent-assisted payment journey. "
        "A user expresses a shopping request through a conversational Shopping Agent; a Merchant service discovers "
        "products and prepares the checkout; a Secure Wallet presents the exact purchase and payment terms for approval; "
        "a Mock Bank authorizes or declines the payment; and an Audit, Transaction and Monitoring service records the "
        "evidence chain. The system demonstrates how user intent, checkout approval, payment authorization, receipts and "
        "transaction states can remain traceable across collaborating services.",
        body,
    ),
    Paragraph(
        "The project uses simulated identities, balances, products and payments. It does not process real funds or claim "
        "production banking, PCI or legal compliance. The primary deliverable is a reproducible human-present payment flow. "
        "Constrained delegated purchasing remains a stretch goal after the baseline flow is secure and stable.",
        body,
    ),
    Table(
        [[Paragraph(
            "Core design principle: deterministic application code must validate prices, inventory, signatures, mandates, balances and transaction-state changes. An LLM may assist with shopping intent, but it must not bypass payment controls.",
            small_bold,
        )]],
        colWidths=[176 * mm],
        style=TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), PALE_GOLD),
            ("BOX", (0, 0), (-1, -1), 0.8, GOLD),
            ("LEFTPADDING", (0, 0), (-1, -1), 10),
            ("RIGHTPADDING", (0, 0), (-1, -1), 10),
            ("TOPPADDING", (0, 0), (-1, -1), 9),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
        ]),
    ),
    PageBreak(),
]

# 1 and 2
story += [
    Paragraph("1. Introduction and Background", h1),
    Paragraph(
        "AI agents are increasingly able to interpret user goals, search digital catalogues and invoke external tools. "
        "Commerce introduces a higher level of risk because a natural-language request must eventually become a precise, "
        "authorized and auditable transaction. A user may say, for example, 'buy a suitable headset under a fixed budget,' "
        "but the final payment requires exact evidence of the chosen item, merchant, price, constraints and consent.",
        body,
    ),
    Paragraph(
        "The Agentic Payment Protocol (AP2) addresses this trust boundary by defining secure evidence for agent-performed "
        "payments. Its current specification describes Checkout and Payment Mandates and corresponding receipts, with "
        "deterministic verification responsibilities across participating roles [1]. AgentPay - Nexus will pin the AP2 "
        "version used at implementation time and will retain a separate intent record so that the user's original request "
        "can be linked to the merchant checkout and payment evidence.",
        body,
    ),
    Paragraph(
        "A2A provides a standard interaction model for independent agents, while MCP provides a structured way for an "
        "LLM-based application to use external tools and data sources [3][4]. AgentPay - Nexus applies these patterns to a "
        "five-component academic demonstrator: Shopping Agent, Merchant and Cart, Secure Wallet, Mock Bank and Payment, "
        "and Audit, Transaction and Monitoring.",
        body,
    ),
    Paragraph("Project objectives", h2),
    B("Implement a reproducible human-present agentic payment journey from shopping intent to receipt."),
    B("Create a verifiable evidence chain linking intent, checkout, user approval, payment decision and audit events."),
    B("Demonstrate interoperable agent-to-agent and agent-to-tool communication using A2A and MCP patterns."),
    B("Reject unsafe or inconsistent transactions through deterministic failure controls."),
    B("Provide observable, auditable and portable deployment with a Docker Compose fallback."),
    B("Evaluate relevant WSO2 identity, gateway, agent-management and deployment capabilities."),
    Spacer(1, 4 * mm),
    Paragraph("2. Problem Statement", h1),
    Paragraph(
        "Existing shopping and payment systems usually assume that a human directly selects products, reviews a checkout "
        "page and initiates payment inside a merchant-controlled application. Conversational assistants can help users "
        "discover products, but they commonly hand the user back to a conventional checkout and do not preserve a complete, "
        "verifiable link between the original instruction and the final payment.",
        body,
    ),
    Paragraph(
        "An agentic purchase therefore creates several unresolved questions: Did the agent select the item the user intended? "
        "Did the price or inventory change after approval? Was the agent authorized to use the selected payment credential? "
        "Was the mandate valid and unexpired? Can a later reviewer reconstruct why the transaction was accepted or rejected? "
        "Without explicit evidence, deterministic checks and shared transaction states, the system risks unauthorized "
        "payments, altered carts, duplicate execution and weak accountability.",
        body,
    ),
    Paragraph(
        "The project problem is to design and implement a secure reference system that converts a conversational shopping "
        "request into a precise checkout and payment authorization while preserving user control, cross-service integrity, "
        "failure safety and an end-to-end audit trail. The solution must be demonstrable with mock assets and deployable in "
        "a reproducible academic environment.",
        body,
    ),
    PageBreak(),
]

# 3 comparison
story += [Paragraph("3. Comparison with Existing Systems", h1)]
comparison = [
    [P("System category", table_header), P("Typical strengths", table_header), P("Limitations for agentic payment", table_header), P("AgentPay - Nexus response", table_header)],
    [P("Conventional e-commerce checkout", small_bold), P("Mature product browsing, cart and payment flow", small), P("Assumes direct human interaction; limited evidence connecting natural-language intent to payment", small), P("Links intent, checkout, user approval, payment decision and receipt through traceable records", small)],
    [P("Digital wallet-assisted checkout", small_bold), P("Strong user confirmation and credential handling", small), P("Usually operates inside a merchant or wallet flow rather than a multi-agent workflow", small), P("Uses a dedicated trusted approval surface and signed mandate evidence before mock-bank execution", small)],
    [P("Conversational shopping assistant", small_bold), P("Natural-language discovery and recommendation", small), P("Often redirects to manual checkout; payment decisions are not tied to verifiable agent authorization", small), P("Continues from conversational intent to merchant checkout, wallet approval and receipt", small)],
    [P("Vendor-specific agent-commerce integration", small_bold), P("Can automate selected commerce tasks", small), P("Proprietary message formats may reduce portability and independent verification", small), P("Uses open AP2 evidence with A2A/MCP interoperability patterns and documented JSON schemas", small)],
    [P("Standalone payment sandbox", small_bold), P("Safe testing of authorization and ledger behavior", small), P("Does not represent the complete agent-shopping context or evidence chain", small), P("Includes product discovery, checkout, wallet consent, mock payment, receipt and audit timeline", small)],
]
story += [stripe_table(comparison, [36 * mm, 42 * mm, 49 * mm, 49 * mm]), Spacer(1, 5 * mm)]
story += [
    Paragraph("Proposed contribution", h2),
    Paragraph(
        "AgentPay - Nexus is not intended to replace production payment networks. Its contribution is an inspectable and "
        "reproducible reference implementation that combines conversational shopping, deterministic commerce logic, secure "
        "approval, mock payment execution and audit evidence in one demonstrable system. The design emphasizes explicit "
        "component boundaries so that protocol interactions, trust decisions and failures can be evaluated independently.",
        body,
    ),
    PageBreak(),
]

# 4 technology
story += [Paragraph("4. Technology Stack and Justification", h1)]
tech = [
    [P("Technology area", table_header), P("Selected technology", table_header), P("Justification", table_header)],
    [P("Web frontend", small_bold), P("React, TypeScript, Tailwind CSS", small), P("React supports reusable interface components [5]; TypeScript improves contract clarity; Tailwind enables consistent responsive styling.", small)],
    [P("Real-time updates", small_bold), P("WebSockets; SSE where appropriate", small), P("Supports streamed agent responses and live updates for checkout, approval, payment and audit status.", small)],
    [P("Backend services", small_bold), P("Python 3.11+, FastAPI, Pydantic", small), P("FastAPI supports typed asynchronous APIs, validation, WebSockets and automatic OpenAPI documentation [6].", small)],
    [P("Agent logic", small_bold), P("Provider-neutral LLM adapter; optional LangChain or LlamaIndex", small), P("Keeps conversational interpretation replaceable while leaving price, signature, balance and authorization checks in deterministic code.", small)],
    [P("Database", small_bold), P("PostgreSQL", small), P("Relational transactions support carts, inventory, balances and ledgers; JSONB can store versioned evidence and audit metadata [7].", small)],
    [P("Protocols", small_bold), P("AP2, A2A, MCP, REST/JSON, JSON Schema", small), P("AP2 provides payment evidence; A2A supports independent-agent interoperability; MCP standardizes tool and context access [1][3][4].", small)],
    [P("Identity and security", small_bold), P("OIDC/OAuth 2.0, JWT/SD-JWT-compatible evidence, digital signatures, TLS, RBAC", small), P("Authenticates participants, limits privileges and protects mandate integrity. WSO2 Identity Server will be evaluated for standards-based login and token validation [9].", small)],
    [P("Observability", small_bold), P("Structured logs, trace IDs, metrics, audit-event store; optional OpenTelemetry", small), P("Enables reconstruction of the payment journey, component health monitoring and evidence-based debugging.", small)],
    [P("Deployment", small_bold), P("Docker, Docker Compose, CI pipeline", small), P("Compose defines and runs the multi-container application in a repeatable configuration across development, testing and demonstration environments [8].", small)],
    [P("WSO2 evaluation", small_bold), P("Identity Server plus available AI Gateway, Agent Manager or OpenChoreo capabilities", small), P("Assesses enterprise identity, governance, observability and deployment options while retaining a vendor-neutral Docker fallback.", small)],
]
story += [stripe_table(tech, [36 * mm, 51 * mm, 89 * mm]), Spacer(1, 4 * mm)]
story += [
    Paragraph("Logical component flow", h2),
    Table(
        [[P("User -> Shopping Agent -> Merchant and Cart -> Secure Wallet -> Mock Bank and Payment -> Receipt", small_bold)],
         [P("All five components -> Audit, Transaction and Monitoring Service", small_bold)]],
        colWidths=[176 * mm],
        style=TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), PALE_GOLD),
            ("BOX", (0, 0), (-1, -1), 0.7, GOLD),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("LEFTPADDING", (0, 0), (-1, -1), 10),
            ("RIGHTPADDING", (0, 0), (-1, -1), 10),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ]),
    ),
    PageBreak(),
]

# 5 requirements
story += [Paragraph("5. Requirements", h1)]
story += [
    Paragraph("5.1 Stakeholders", h2),
]
stakeholders = [
    [P("Stakeholder", table_header), P("Interest or responsibility", table_header)],
    [P("User / shopper", small_bold), P("Expresses shopping intent, reviews the exact checkout and approves or rejects payment.", small)],
    [P("Merchant", small_bold), P("Publishes catalogue and inventory, validates checkout evidence and completes the order.", small)],
    [P("Wallet / credential provider", small_bold), P("Presents trusted approval information and verifies authorization to use a mock credential.", small)],
    [P("Mock bank / payment processor", small_bold), P("Validates payment evidence and records an authorize or decline decision.", small)],
    [P("Academic supervisor and industry mentor", small_bold), P("Review scope, technical quality, progress, evidence and final demonstration.", small)],
    [P("Development team", small_bold), P("Designs, implements, integrates, tests, documents and deploys the reference system.", small)],
]
story += [stripe_table(stakeholders, [52 * mm, 124 * mm]), Spacer(1, 3 * mm)]

story += [Paragraph("5.2 In-scope requirements", h2)]
for item in [
    "Five full-stack components: Shopping Agent, Merchant and Cart, Secure Wallet and Mandates, Mock Bank and Payment, and Audit, Transaction and Monitoring.",
    "Human-present purchase flow with explicit review and approval before payment.",
    "Product catalogue, search, pricing, inventory validation, checkout/cart creation and order-state updates.",
    "Intent evidence, merchant checkout evidence, Checkout Mandate, Payment Mandate, verification results and receipts.",
    "Mock identities, accounts, balances, products, inventory, mandates, transactions and audit records in PostgreSQL.",
    "Failure handling for expired evidence, price or inventory mismatch, invalid signature, insufficient funds, duplicate execution and service failure.",
    "A2A/MCP interoperability patterns, REST/JSON schemas, trace IDs, logs, metrics and audit timeline.",
    "Docker-based reproducible deployment and evaluation of relevant WSO2 capabilities.",
]:
    story.append(B(item))

story += [PageBreak(), Paragraph("5.3 Assumptions and out-of-scope items", h1)]
for item in [
    "No real funds, live card network, production bank integration, PCI certification or production legal/compliance approval.",
    "All identities, credentials, products, balances and payment records are mock assets used only for demonstration.",
    "The project will pin exact AP2, A2A and MCP versions before implementation to avoid protocol drift during the one-year development period.",
    "The first release will prioritize the human-present flow. Human-not-present or constrained delegated purchasing is a stretch goal.",
    "If a WSO2 execution environment is unavailable, the complete system must remain demonstrable through Docker Compose.",
]:
    story.append(B(item))
story += [Spacer(1, 4 * mm), Paragraph("5.4 Project success criteria", h2)]
success_criteria = [
    [P("Criterion", table_header), P("Acceptance evidence", table_header)],
    [P("End-to-end journey", small_bold), P("A user can complete the human-present flow from conversational request to merchant checkout, wallet approval, mock-bank decision and receipt.", small)],
    [P("Evidence chain", small_bold), P("Intent, checkout, mandate, verification, decision, receipt and audit records are linked by trace and transaction identifiers.", small)],
    [P("Failure safety", small_bold), P("Automated scenarios demonstrate rejection of expired or altered evidence, invalid signatures, insufficient funds and duplicate payment attempts.", small)],
    [P("Reproducible deployment", small_bold), P("The complete system starts from documented Docker Compose steps and can be demonstrated without a managed WSO2 environment.", small)],
    [P("Quality evidence", small_bold), P("Unit, API, integration, security and usability results are recorded, with defects tracked to closure before the final demonstration.", small)],
    [P("Academic delivery", small_bold), P("Architecture, APIs, database design, tests, individual contributions, final report and presentation are complete and reviewable.", small)],
]
story += [stripe_table(success_criteria, [48 * mm, 128 * mm]), PageBreak()]

# 6 functional requirements
story += [Paragraph("6. Functional Requirements", h1)]
functional = [
    ("FR-01", "Mock identity and role access", "The system shall provide mock user, merchant, wallet, bank and administrator identities with role-appropriate access."),
    ("FR-02", "Conversational request capture", "The Shopping Agent shall accept a natural-language shopping request and store the original intent and constraints."),
    ("FR-03", "Agent response streaming", "The Shopping Agent shall stream responses and display request, checkout and payment progress."),
    ("FR-04", "Product discovery", "The Merchant service shall search the catalogue and return matching products with merchant, price and availability data."),
    ("FR-05", "Price and inventory validation", "The Merchant service shall validate current price and available inventory before creating or approving checkout."),
    ("FR-06", "Cart and checkout creation", "The Merchant service shall create a checkout containing item, quantity, price, merchant, total, expiry and status."),
    ("FR-07", "Trusted purchase review", "The Wallet shall display the exact checkout, payment amount, merchant, expiry and constraints before requesting approval."),
    ("FR-08", "Checkout evidence", "The system shall bind the approved merchant checkout to a verifiable Checkout Mandate or equivalent AP2 checkout evidence."),
    ("FR-09", "Payment mandate", "The Wallet shall create and sign payment evidence bound to the approved checkout and selected mock credential."),
    ("FR-10", "Mandate verification", "The receiving components shall verify schema version, signature, expiry, checkout binding, participant identity and applicable constraints."),
    ("FR-11", "Payment execution", "The Mock Bank shall check mock account status, balance, limits and duplicate identifiers before authorizing or declining payment."),
    ("FR-12", "Ledger and receipts", "The Mock Bank shall record the decision and ledger entry and return a receipt or structured rejection result."),
    ("FR-13", "Order completion", "The Merchant shall update order and inventory state only after receiving a valid payment result."),
    ("FR-14", "Audit event collection", "Every component shall emit structured events containing trace, transaction, actor, action, timestamp and outcome data."),
    ("FR-15", "Audit and monitoring dashboard", "The Audit service shall provide searchable transaction timelines, verification results, errors and component health information."),
    ("FR-16", "Failure-safe rejection", "The system shall reject expired evidence, altered checkout data, invalid signatures, insufficient funds, duplicate execution and unauthorized access."),
    ("FR-17", "Administrative demo controls", "Authorized team members shall be able to reset mock data, inspect service status and prepare reproducible demonstration scenarios."),
]

fr_data = [[P("ID", table_header_center), P("Requirement", table_header), P("Description", table_header)]]
for rid, name, desc in functional:
    fr_data.append([P(rid, req_id), P(name, small_bold), P(desc, small)])
story += [stripe_table(fr_data, [20 * mm, 49 * mm, 107 * mm]), PageBreak()]

# 7 NFR
story += [Paragraph("7. Non-Functional Requirements", h1)]
nonfunctional = [
    ("NFR-01", "Security", "All network communication shall use TLS in deployed environments; secrets shall not be stored in source control; authorization shall follow least privilege."),
    ("NFR-02", "Deterministic controls", "Price, inventory, mandate, signature, expiry, balance and payment-state decisions shall be executed by deterministic application code, not solely by an LLM."),
    ("NFR-03", "Auditability", "Every critical state transition shall produce an immutable or append-only audit event linked by trace and transaction identifiers."),
    ("NFR-04", "Performance", "Under a target load of 25 concurrent demo users, non-LLM API requests should complete within 2 seconds for at least 95% of requests in the test environment."),
    ("NFR-05", "Reliability and idempotency", "A repeated payment request with the same idempotency key shall not create a second ledger entry or duplicate order completion."),
    ("NFR-06", "Data integrity", "Database transactions and constraints shall prevent negative balances, invalid state transitions and inventory reduction without confirmed payment."),
    ("NFR-07", "Recoverability", "The Docker Compose deployment shall restart failed services and allow the complete demo environment to be restored from documented steps within 10 minutes."),
    ("NFR-08", "Usability and accessibility", "The human-present flow shall clearly show item, merchant, price, expiry, constraints and decision status, with keyboard-accessible controls and readable error messages."),
    ("NFR-09", "Maintainability", "Components shall use documented interfaces, modular code, code review and automated tests. Critical backend business logic should target at least 75% statement coverage."),
    ("NFR-10", "Portability", "The application shall run through Docker Compose on supported Windows or Linux development machines without vendor-specific deployment dependencies."),
    ("NFR-11", "Interoperability", "Inter-component payloads shall follow versioned JSON schemas and documented REST, A2A or MCP interaction patterns."),
    ("NFR-12", "Privacy", "Only mock data shall be used; components shall minimize disclosures and shall not place credentials, private keys or complete tokens in logs."),
    ("NFR-13", "Observability", "Every request shall carry a trace ID, and the system shall expose structured logs, service health and transaction status sufficient to diagnose end-to-end failures."),
]
nfr_data = [[P("ID", table_header_center), P("Quality", table_header), P("Measurable requirement", table_header)]]
for rid, name, desc in nonfunctional:
    nfr_data.append([P(rid, req_id), P(name, small_bold), P(desc, small)])
nfr_first = nfr_data[:8]
nfr_second = [nfr_data[0]] + nfr_data[8:]
story += [stripe_table(nfr_first, [22 * mm, 43 * mm, 111 * mm]), PageBreak()]
story += [
    Paragraph("7. Non-Functional Requirements - Continued", h1),
    stripe_table(nfr_second, [22 * mm, 43 * mm, 111 * mm]),
    PageBreak(),
]

# 8 work distribution
story += [
    Paragraph("8. Individual Work Distribution", h1),
    Paragraph(
        "Each member owns one complete full-stack component, including its frontend, backend APIs, PostgreSQL data model, "
        "tests and documentation. Each member is targeted at 20% of total team effort. Integration and deployment are shared "
        "responsibilities rather than a separate member-owned component.",
        body,
    ),
]

distribution = [
    [P("Member and component", table_header), P("Individual full-stack ownership", table_header), P("Primary integrations", table_header), P("Effort", table_header_center)],
    [P("Jayalath J.H.P.H.K.<br/><b>Conversational Shopping Agent</b>", small), P("Chat and progress UI; agent and WebSocket APIs; intent capture; conversations, sessions and request records; agent-flow tests.", small), P("Shopping Agent - Merchant; Agent/UI - Wallet; Agent/UI - payment result; Agent - Audit.", small), P("20%", req_id)],
    [P("Dahamsa WKMS<br/><b>Merchant and Cart Service</b>", small), P("Catalogue, search, cart and admin UI; product, pricing, inventory and checkout APIs; product, cart, inventory and order tables; merchant tests.", small), P("Merchant - Agent; Merchant - Wallet; Merchant - Bank result; Merchant - Audit.", small), P("20%", req_id)],
    [P("Seneviratne MVTP<br/><b>Secure Wallet and AP2 Mandates</b>", small), P("Wallet approval UI; checkout/payment evidence; signing, verification and identity controls; mandate, approval and signature tables; security tests.", small), P("Wallet - Agent/UI; Wallet - Merchant; Wallet - Mock Bank; Wallet - Audit.", small), P("20%", req_id)],
    [P("Udeshika P S<br/><b>Audit, Transaction and Monitoring Service</b>", small), P("Audit dashboard, timeline and trace viewer; event collection, correlation, search and reporting APIs; append-only event, trace, status and error tables; observability tests.", small), P("Audit ingestion from all four components; trace and transaction-state validation.", small), P("20%", req_id)],
    [P("Kamburawala K.K.D.S.V.<br/><b>Mock Bank and Payment Service</b>", small), P("Bank, payment and receipt UI; balance, authorization, idempotency, ledger and receipt APIs; account, balance, transaction, ledger and receipt tables; payment tests.", small), P("Bank - Wallet; Bank result - Merchant; Bank result - Agent/UI; Bank - Audit.", small), P("20%", req_id)],
]
story += [stripe_table(distribution, [43 * mm, 68 * mm, 48 * mm, 17 * mm], align_last=True), Spacer(1, 5 * mm)]

story += [Paragraph("Shared responsibilities for all five members", h2)]
shared = [
    "Agree requirements, user stories, acceptance criteria, interface contracts and protocol versions.",
    "Implement and test their side of every connection and fix defects originating in their component.",
    "Create a Dockerfile, environment configuration, health check and audit events for their component.",
    "Participate in Docker Compose, CI/CD, WSO2 evaluation, end-to-end testing and deployment.",
    "Perform code reviews, security reviews, documentation, sprint demonstrations and final presentation work.",
]
for item in shared:
    story.append(B(item))

story += [Spacer(1, 3 * mm), Paragraph("Suggested effort structure per member", h2)]
effort = [
    [P("Work category", table_header), P("Share", table_header_center)],
    [P("Primary full-stack component development", small), P("55%", req_id)],
    [P("Integration", small), P("15%", req_id)],
    [P("Testing and defect correction", small), P("15%", req_id)],
    [P("Documentation and deployment", small), P("10%", req_id)],
    [P("Reviews and presentations", small), P("5%", req_id)],
]
story += [stripe_table(effort, [144 * mm, 32 * mm], align_last=True), PageBreak()]

# 9 references
story += [Paragraph("9. References", h1)]
references = [
    "[1] Google Agentic Commerce. Agentic Payment Protocol (AP2) v0.2 Specification. https://github.com/google-agentic-commerce/AP2/blob/main/docs/ap2/specification.md",
    "[2] Google Agentic Commerce. AP2 source repository, schemas, samples and reference documentation. https://github.com/google-agentic-commerce/AP2",
    "[3] A2A Protocol Working Group. Agent2Agent Protocol Specification. https://a2a-protocol.org/latest/specification/",
    "[4] Model Context Protocol. Official specification. https://modelcontextprotocol.io/specification/",
    "[5] React. Official documentation and learning guide. https://react.dev/learn",
    "[6] FastAPI. Official documentation. https://fastapi.tiangolo.com/",
    "[7] PostgreSQL Global Development Group. PostgreSQL documentation. https://www.postgresql.org/docs/",
    "[8] Docker. Docker Compose documentation. https://docs.docker.com/compose/",
    "[9] WSO2. Identity Server OIDC flow documentation. https://is.docs.wso2.com/en/latest/guides/authentication/oidc/",
    "[10] AgentOps Team 30. AP2 End-to-End Agentic Payment Web Application Reference Implementation - Draft Proposal, August 2026.",
]
for ref in references:
    story.append(Paragraph(ref, reference_style))

story += [
    Spacer(1, 6 * mm),
    Table(
        [[P("Reference note", table_header)], [P(
            "AP2, A2A, MCP and WSO2 capabilities may evolve during the one-year project. The team will record and pin the exact versions used in the implementation and final report.",
            small,
        )]],
        colWidths=[176 * mm],
        style=TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("BACKGROUND", (0, 1), (-1, 1), PALE_BLUE),
            ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
            ("BOX", (0, 0), (-1, -1), 0.6, GRID),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ]),
    ),
    PageBreak(),
]

# 10 signature - last section/page
story += [
    Spacer(1, 8 * mm),
    Paragraph("10. Academic Supervisor Approval and Signature", h1),
    Paragraph(
        "I confirm that I have reviewed this updated project proposal for AgentPay - Nexus, submitted by AgentOps, "
        "Group 30, and acknowledge the proposed scope, requirements and individual work distribution for academic review.",
        body,
    ),
    Spacer(1, 13 * mm),
]

approval = Table(
    [
        [P("Project name", signature_label), P("AgentPay - Nexus", body_left)],
        [P("Group name", signature_label), P("AgentOps", body_left)],
        [P("Group number", signature_label), P("30", body_left)],
        [P("Academic supervisor", signature_label), P("Ms. Nipuni Chandamali", body_left)],
    ],
    colWidths=[50 * mm, 126 * mm],
)
approval.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, -1), PALE_BLUE),
    ("BOX", (0, 0), (-1, -1), 0.7, GRID),
    ("INNERGRID", (0, 0), (-1, -1), 0.35, GRID),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("LEFTPADDING", (0, 0), (-1, -1), 9),
    ("RIGHTPADDING", (0, 0), (-1, -1), 9),
    ("TOPPADDING", (0, 0), (-1, -1), 9),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
]))
story += [approval, Spacer(1, 32 * mm)]

signature_grid = Table(
    [
        [P("________________________________________", body_left), P("________________________", body_left)],
        [P("Academic Supervisor Signature", signature_label), P("Date", signature_label)],
    ],
    colWidths=[105 * mm, 71 * mm],
    rowHeights=[8 * mm, 9 * mm],
)
signature_grid.setStyle(TableStyle([
    ("VALIGN", (0, 0), (-1, -1), "BOTTOM"),
    ("LEFTPADDING", (0, 0), (-1, -1), 0),
    ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ("TOPPADDING", (0, 0), (-1, -1), 0),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
]))
story.append(signature_grid)

doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(OUTPUT)
