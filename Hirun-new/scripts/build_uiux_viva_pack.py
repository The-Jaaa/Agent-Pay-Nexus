from __future__ import annotations

from pathlib import Path
from datetime import date
from PIL import Image
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, Table, TableStyle


ROOT = Path(r"C:\Users\USER\Documents\ChatGPT\proj")
FIGMA_DIR = ROOT / "tmp" / "viva_pack" / "figma"
ARCH_IMAGE = ROOT / "output" / "AgentPay_Nexus_Interim_Report_Academic_Revision" / "Architecture" / "Component_Architecture_Report_View.png"
DOCX_OUT = ROOT / "output" / "viva" / "AgentPay_Nexus_UI_UX_VIVA_Handbook.docx"
CHEAT_OUT = ROOT / "output" / "pdf" / "AgentPay_Nexus_UI_UX_VIVA_Cheat_Sheet.pdf"

ORANGE = "FF7300"
NAVY = "142238"
BLUE = "2563EB"
GREEN = "0F766E"
AMBER = "B45309"
RED = "B91C1C"
PALE_BLUE = "EEF4FB"
PALE_GRAY = "F5F7FA"
GRID = "D9D9D9"
MUTED = "5B6573"
BLACK = "000000"


def set_cell_shading(cell, fill: str):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=95, start=110, bottom=95, end=110):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for m, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{m}"))
        if node is None:
            node = OxmlElement(f"w:{m}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_table_borders(table, color=GRID, size="6"):
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = qn(f"w:{edge}")
        element = borders.find(tag)
        if element is None:
            element = OxmlElement(f"w:{edge}")
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), size)
        element.set(qn("w:color"), color)


def repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def set_repeat_table_header(table):
    if table.rows:
        repeat_table_header(table.rows[0])


def set_run_font(run, name="Arial", size=None, bold=None, color=None, italic=None):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), name)
    run._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), name)
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), name)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color:
        run.font.color.rgb = RGBColor.from_string(color)


def set_para_spacing(paragraph, before=0, after=5, line=1.08, keep=False):
    fmt = paragraph.paragraph_format
    fmt.space_before = Pt(before)
    fmt.space_after = Pt(after)
    fmt.line_spacing = line
    fmt.keep_with_next = keep


def add_text(doc, text, style=None, bold=False, color=None, size=None, italic=False, align=None, after=5):
    p = doc.add_paragraph(style=style)
    if align is not None:
        p.alignment = align
    r = p.add_run(text)
    set_run_font(r, size=size, bold=bold, color=color, italic=italic)
    set_para_spacing(p, after=after)
    return p


def add_bullet(doc, text, level=0, bold_prefix=None):
    p = doc.add_paragraph(style="List Bullet" if level == 0 else "List Bullet 2")
    if bold_prefix and text.startswith(bold_prefix):
        r = p.add_run(bold_prefix)
        set_run_font(r, bold=True)
        r2 = p.add_run(text[len(bold_prefix):])
        set_run_font(r2)
    else:
        r = p.add_run(text)
        set_run_font(r)
    set_para_spacing(p, after=2)
    return p


def add_number(doc, text):
    p = doc.add_paragraph(style="List Number")
    set_run_font(p.add_run(text))
    set_para_spacing(p, after=3)
    return p


def add_sinhala(doc, text):
    p = doc.add_paragraph()
    lead = p.add_run("සිංහල මතක සටහන  ")
    set_run_font(lead, "Nirmala UI", 9.5, True, ORANGE)
    body = p.add_run(text)
    set_run_font(body, "Nirmala UI", 9.5, False, MUTED)
    set_para_spacing(p, before=2, after=7, line=1.15)
    return p


def add_table(doc, headers, rows, widths=None, header_fill=NAVY, font_size=8.8):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table)
    hdr = table.rows[0]
    repeat_table_header(hdr)
    for i, h in enumerate(headers):
        cell = hdr.cells[i]
        set_cell_shading(cell, header_fill)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_margins(cell)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_para_spacing(p, after=0)
        run = p.add_run(h)
        set_run_font(run, size=font_size, bold=True, color="FFFFFF")
    for ridx, row in enumerate(rows):
        added_row = table.add_row()
        cant_split = OxmlElement("w:cantSplit")
        cant_split.set(qn("w:val"), "true")
        added_row._tr.get_or_add_trPr().append(cant_split)
        cells = added_row.cells
        if ridx % 2 == 1:
            for c in cells:
                set_cell_shading(c, PALE_GRAY)
        for i, value in enumerate(row):
            cell = cells[i]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell)
            p = cell.paragraphs[0]
            set_para_spacing(p, after=0, line=1.0)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if len(str(value)) < 18 and i != len(row)-1 else WD_ALIGN_PARAGRAPH.LEFT
            run = p.add_run(str(value))
            set_run_font(run, size=font_size, color=BLACK)
    if widths:
        for row in table.rows:
            for i, width in enumerate(widths):
                row.cells[i].width = Inches(width)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return table


def add_figure(doc, path: Path, caption: str, max_w=6.9, max_h=6.4):
    with Image.open(path) as im:
        w, h = im.size
    scale = min(max_w / w, max_h / h)
    width = Inches(w * scale)
    height = Inches(h * scale)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    inline = run.add_picture(str(path), width=width, height=height)
    doc_pr = inline._inline.docPr
    doc_pr.set("descr", caption)
    set_para_spacing(p, after=3, keep=True)
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rr = cap.add_run(caption)
    set_run_font(rr, size=8.5, italic=True, color=MUTED)
    set_para_spacing(cap, after=7)


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = paragraph.add_run("Page ")
    set_run_font(run, size=8, color=MUTED)
    fld_char1 = OxmlElement("w:fldChar")
    fld_char1.set(qn("w:fldCharType"), "begin")
    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = " PAGE "
    fld_char2 = OxmlElement("w:fldChar")
    fld_char2.set(qn("w:fldCharType"), "end")
    run._r.append(fld_char1)
    run._r.append(instr_text)
    run._r.append(fld_char2)


def add_section_break(doc):
    doc.add_page_break()


def setup_styles(doc):
    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Arial"
    normal._element.rPr.rFonts.set(qn("w:ascii"), "Arial")
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Arial")
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = RGBColor.from_string(BLACK)
    normal.paragraph_format.space_after = Pt(5)
    normal.paragraph_format.line_spacing = 1.08
    title = styles["Title"]
    title.font.name = "Arial"
    title._element.rPr.rFonts.set(qn("w:ascii"), "Arial")
    title._element.rPr.rFonts.set(qn("w:hAnsi"), "Arial")
    title.font.size = Pt(29)
    title.font.bold = True
    title.font.color.rgb = RGBColor.from_string(BLACK)
    title.paragraph_format.space_after = Pt(14)
    for name, size, before, after in (("Heading 1", 18, 10, 7), ("Heading 2", 14, 8, 5), ("Heading 3", 11.5, 6, 4)):
        style = styles[name]
        style.font.name = "Arial"
        style._element.rPr.rFonts.set(qn("w:ascii"), "Arial")
        style._element.rPr.rFonts.set(qn("w:hAnsi"), "Arial")
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(BLACK)
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True
    for name in ("List Bullet", "List Bullet 2", "List Number"):
        styles[name].font.name = "Arial"
        styles[name]._element.rPr.rFonts.set(qn("w:ascii"), "Arial")
        styles[name]._element.rPr.rFonts.set(qn("w:hAnsi"), "Arial")
        styles[name].font.size = Pt(10.2)


SCREEN_DATA = [
    {
        "name": "Shopper Shopping and Checkout",
        "file": "01_shopper_shopping_checkout.png",
        "role": "Shopper",
        "purpose": "Capture a natural-language request, display matching products, preserve the budget and move a selected checkout to the Secure Wallet.",
        "entry": "An authorized demo shopper starts or resumes a shopping session.",
        "actions": "Enter a request, compare matching offers, select a product and choose Review and Pay in Secure Wallet.",
        "response": "The system shows product, merchant, price, stock, reserved checkout time and a progress summary. The agent prepares terms but does not approve payment.",
        "ux": "The shopping conversation is central, while the checkout summary remains visible. Orange marks the primary next action. Budget evidence reduces uncertainty before the user leaves the shopper view.",
        "api": "POST /api/shopping/sessions; GET /api/products; POST /api/merchant/carts; POST /api/merchant/checkouts/{cart_id}. Data: ShoppingSession, ShoppingRequest, Product, Cart and Checkout.",
        "failure": "No match, out of stock, changed price or expired reservation. Explain that the agent cannot make the final payment decision.",
        "notice": ["Top navigation identifies the active workspace.", "Product cards expose price and stock before selection.", "The checkout summary repeats the exact total and expiry.", "The Wallet CTA creates a clear handoff to the trusted approval surface."],
    },
    {
        "name": "Shopper Wallet Review",
        "file": "02_shopper_wallet_review.png",
        "role": "Shopper viewing the Secure Wallet",
        "purpose": "Present the exact merchant checkout in a trusted review surface before approval or rejection.",
        "entry": "The merchant has produced checkout evidence and the shopper opens the Secure Wallet.",
        "actions": "Inspect merchant, item, amount, expiry and payment method; approve exact terms or cancel.",
        "response": "Security checks show whether merchant identity, checkout validity, budget and unchanged terms pass. Approval can then create the user-authorized mandate evidence.",
        "ux": "Terms are repeated at the decision point to support informed consent. The approval button includes the amount, while the cancel option remains visible and less prominent.",
        "api": "GET /api/wallet/reviews; POST /api/wallet/reviews/{checkout_id}/approve or /reject. Data: Checkout, ApprovalRequest, MockCredential, Mandate and Signature.",
        "failure": "Changed terms, expired checkout, unavailable credential or user rejection. No mandate should be created after rejection.",
        "notice": ["The header identifies this as a Secure Wallet task.", "Exact terms are compared with the original request.", "Security checks are visible before consent.", "Technical evidence is secondary and inspector-controlled."],
    },
    {
        "name": "Shopper Purchase Result",
        "file": "03_shopper_purchase_result.png",
        "role": "Shopper",
        "purpose": "Confirm the final outcome using understandable payment, receipt and order information.",
        "entry": "The mock bank has returned a payment decision and the merchant has processed the result.",
        "actions": "Review status and references, inspect a receipt when authorized, or start another shopping request.",
        "response": "A successful example shows one approved payment, one receipt and one completed order. Failure variants state that nothing was charged.",
        "ux": "The result page closes the user journey. It uses plain language first and keeps transaction identifiers as supporting evidence.",
        "api": "GET /api/bank/transactions; GET /api/merchant/orders; GET /api/audit/events. Data: PaymentTransaction, Receipt, Order and AuditEvent.",
        "failure": "Declined, rejected, expired or duplicate outcomes must not be shown as a fresh success.",
        "notice": ["Outcome status is the strongest visual signal.", "Receipt and order references prove completion.", "Plain language explains what happened.", "The next action helps the shopper recover or continue."],
    },
    {
        "name": "Shopper Activity and Intent",
        "file": "04_shopper_activity_intent.png",
        "role": "Shopper",
        "purpose": "Show the stored request, constraints, progress events and previous shopping sessions.",
        "entry": "A shopper has submitted one or more requests.",
        "actions": "Review the current intent, inspect progress and filter previous requests by status.",
        "response": "The timeline records catalogue search, price and stock confirmation, and Wallet handoff against one trace.",
        "ux": "Separating current preferences from activity helps users understand what the agent interpreted. Historical rows support transparency and recovery.",
        "api": "GET /api/shopping/sessions and GET /api/shopping/sessions/{session_id}/progress. Data: ShoppingSession, ShoppingRequest and SessionProgress.",
        "failure": "An incorrectly interpreted constraint or stale progress event must remain traceable to its session.",
        "notice": ["The original request remains readable.", "Constraints are displayed as structured values.", "The progress timeline gives system feedback.", "History distinguishes approved, pending and blocked requests."],
    },
    {
        "name": "Wallet Purchase Review",
        "file": "05_wallet_purchase_review.png",
        "role": "Wallet owner",
        "purpose": "Verify checkout evidence, compare exact terms and capture explicit consent on the Trusted Surface.",
        "entry": "A valid merchant checkout is waiting for Wallet review.",
        "actions": "Choose an eligible mock funding method, approve the exact amount or cancel.",
        "response": "Approval records consent, creates the CheckoutMandate and PaymentMandate evidence, and hands the payment mandate to the mock bank.",
        "ux": "Security checks are grouped separately from the payment decision. Ineligible methods are disabled with a reason instead of disappearing.",
        "api": "GET /api/wallet/reviews; POST /api/wallet/reviews/{checkout_id}/approve. Data: ApprovalRequest, Checkout, Mandate, Signature and MockCredential.",
        "failure": "Low balance on a selected credential, changed terms, expired evidence, failed signature verification or user cancellation.",
        "notice": ["The exact item, merchant, price and expiry are repeated.", "Eligibility appears beside each payment method.", "Four security checks precede consent.", "The CTA names the amount being authorized."],
    },
    {
        "name": "Wallet Settings and Payment Methods",
        "file": "06_wallet_settings_payment_methods.png",
        "role": "Wallet owner",
        "purpose": "Display mock payment methods, limits and safety controls without exposing real credentials.",
        "entry": "The Wallet owner opens settings from the Wallet navigation.",
        "actions": "Inspect primary and backup methods, open the current review, open the mandate vault or switch demo identity.",
        "response": "The screen shows masked identifiers, simulated funds, daily limits and the requirement for human approval.",
        "ux": "Masked values protect privacy. Clear labels such as mock and demo prevent the prototype from looking like real banking.",
        "api": "GET /api/bank/accounts and wallet-owned credential lookups. Data: MockCredential and Account.",
        "failure": "A method can be unavailable or insufficient, but full credentials and keys must never appear.",
        "notice": ["Primary and backup methods are separated.", "Only the last four digits are visible.", "Limits are explained in ordinary language.", "Safety controls state that human approval is mandatory."],
    },
    {
        "name": "Wallet Mandate Vault",
        "file": "07_wallet_mandate_vault.png",
        "role": "Wallet owner or authorized inspector",
        "purpose": "Show the relationship between shopping intent, checkout evidence and payment mandate evidence.",
        "entry": "At least one mandate has been created for an approved checkout.",
        "actions": "Inspect current and historical mandates, verification status and linked checkout references.",
        "response": "The vault presents the evidence chain and states whether schema, identity, signature, binding and expiry checks passed.",
        "ux": "The chain view teaches provenance without putting raw signed payloads in the normal shopper journey. Technical detail remains role-restricted.",
        "api": "GET /api/wallet/mandates. Data: Mandate, Signature, Checkout and ApprovalRequest.",
        "failure": "Invalid signature, expired mandate, wrong checkout binding or changed terms should produce rejection evidence rather than payment.",
        "notice": ["The three-step evidence chain shows provenance.", "Verification checks are individually named.", "Sensitive payloads are not displayed by default.", "Historical mandates make status differences comparable."],
    },
    {
        "name": "Merchant Inventory and Orders",
        "file": "08_merchant_inventory_orders.png",
        "role": "Merchant operator",
        "purpose": "Manage catalogue stock, active checkout reservations and orders after verified payment.",
        "entry": "The merchant operator opens the operations workspace.",
        "actions": "Review inventory, inspect checkouts, edit demo products and complete an order only after a valid payment result.",
        "response": "The UI separates reserved stock from final deduction and shows completed-order evidence.",
        "ux": "Operational metrics give a quick summary; tables support scanning many products; status labels distinguish reserved, available and out-of-stock quantities.",
        "api": "GET /api/products; GET /api/merchant/checkouts; GET /api/merchant/orders; POST /api/merchant/orders/complete. Data: Product, Cart, Checkout and Order.",
        "failure": "Changed price, expired reservation, invalid payment result or repeated completion. Stock must reduce only once.",
        "notice": ["Summary metrics show catalogue, locks and orders.", "Pre-approval and completed snapshots are separated.", "Reserved stock is not yet permanently deducted.", "Product rows expose exact on-hand and available quantities."],
    },
    {
        "name": "Merchant Storefront and Checkout",
        "file": "09_merchant_storefront_checkout.png",
        "role": "Shopper-facing merchant view and merchant operator",
        "purpose": "Expose a catalogue, active cart and exact checkout evidence while protecting payment credentials.",
        "entry": "A session searches the merchant catalogue or has an active reserved cart.",
        "actions": "Search products, add an available item, inspect the active checkout and view permitted checkout evidence.",
        "response": "Selected stock is reserved for the session, and the checkout shows item, quantity, merchant, status, amount and expiry.",
        "ux": "Product images and availability support comparison. The cart stays visible, reducing memory load and helping users verify the selected item.",
        "api": "GET /api/products; POST /api/merchant/carts; POST /api/merchant/checkouts/{cart_id}. Data: Product, Cart, CartItem and Checkout.",
        "failure": "Out of stock, insufficient quantity, price drift or reservation expiry. The merchant must not see complete card data.",
        "notice": ["Cards support visual product comparison.", "Unavailable products have disabled actions.", "The active cart repeats the exact checkout.", "The privacy note confirms that card numbers are not exposed."],
    },
    {
        "name": "Merchant Identity and Settings",
        "file": "10_merchant_identity_settings.png",
        "role": "Merchant operator",
        "purpose": "Explain the demo merchant identity, scope and boundaries of merchant control.",
        "entry": "The merchant operator opens profile or settings.",
        "actions": "Review identity and configuration, open the storefront or return to inventory and orders.",
        "response": "The screen states that the merchant controls catalogue and reservations but cannot approve shopper payments or alter the bank ledger.",
        "ux": "A compact identity card and plain permission statement prevent role confusion during the demo.",
        "api": "Backed by mock identity and merchant configuration; the current MVP does not expose a separate production identity provider.",
        "failure": "An unauthorized role must be rejected. The demo workspace switcher alone is not access control.",
        "notice": ["The active merchant identity is explicit.", "Configuration values are summarized separately.", "Role boundaries are written in plain language.", "Navigation returns to the merchant's two main tasks."],
    },
    {
        "name": "Mock Bank Authorizations and Ledger",
        "file": "11_bank_authorizations_ledger.png",
        "role": "Mock bank operator or authorized tester",
        "purpose": "Run deterministic mandate, account, balance, limit and replay checks before recording a ledger mutation.",
        "entry": "A signed PaymentMandate is waiting for authorization.",
        "actions": "Inspect verification checks, authorize the request and test an identical retry with the same idempotency key.",
        "response": "An approved request creates one payment transaction, ledger entry and receipt. An identical retry returns the original result without a second debit.",
        "ux": "The checklist makes the authorization decision explainable. The ledger provides evidence rather than a vague success message.",
        "api": "GET /api/bank/pending-mandates; POST /api/bank/authorize; GET /api/bank/transactions; GET /api/bank/ledger. Data: Account, PaymentTransaction, LedgerEntry and Receipt.",
        "failure": "Invalid signature, inactive account, low funds, exceeded limit, changed request fingerprint or duplicate replay.",
        "notice": ["Every deterministic check is visible.", "Replay protection has its own evidence area.", "The ledger shows the single financial mutation.", "A retry states that the original result was reused."],
    },
    {
        "name": "Mock Bank Accounts and Receipts",
        "file": "12_bank_accounts_receipts.png",
        "role": "Mock bank operator or authorized account view",
        "purpose": "Show the simulated account balance, daily limit, approved receipt and previous decisions.",
        "entry": "A mock account exists and one or more payment decisions have been recorded.",
        "actions": "Inspect balance and limit, review a receipt, and compare approved and declined decisions.",
        "response": "The account reflects one approved debit; declined requests show reasons and no receipt or debit.",
        "ux": "Approved and declined decisions use both colour and text. The receipt groups evidence required for verification.",
        "api": "GET /api/bank/accounts; GET /api/bank/transactions; GET /api/bank/ledger. Data: Account, PaymentTransaction, LedgerEntry and Receipt.",
        "failure": "The UI must not imply real settlement. A decline must leave balance and ledger unchanged.",
        "notice": ["Balance and daily limit appear first.", "The receipt has merchant, item, method and reference.", "Declines include a specific reason.", "The page is labelled as a simulated sandbox."],
    },
    {
        "name": "Audit End to End Trace",
        "file": "13_audit_end_to_end_trace.png",
        "role": "Auditor or authorized team member",
        "purpose": "Reconstruct one transaction across the Shopping Agent, Merchant, Wallet, Mock Bank and order completion.",
        "entry": "Critical components have emitted events carrying a common trace or transaction reference.",
        "actions": "Search by trace, filter actors, select an event and inspect a masked payload.",
        "response": "Events appear in chronological order and expose actor, action, outcome, timestamp and linked identifiers.",
        "ux": "The waterfall answers what happened and in what order. The selected-event pane provides detail without overcrowding the timeline.",
        "api": "GET /api/audit/events with trace_id, transaction_id, component or outcome filters. Data: append-only AuditEvent.",
        "failure": "Missing correlation IDs, exposed secrets, unordered events or editable audit records would weaken trust.",
        "notice": ["One trace links all services.", "The numbered waterfall shows sequence.", "The selected event provides masked evidence.", "The auditor role is explicitly read-only."],
    },
    {
        "name": "Audit Service Health and Rejections",
        "file": "14_audit_service_health_rejections.png",
        "role": "Auditor or demo administrator",
        "purpose": "Monitor service readiness and review safely rejected or deduplicated operations.",
        "entry": "The system has service-health results or failure events.",
        "actions": "Review component status, filter rejection events and inspect evidence.",
        "response": "The screen separates sample health telemetry from rejection evidence such as price alteration, invalid signature, expiry, duplicate request and unauthorized role.",
        "ux": "A status overview supports fast diagnosis, while a detailed table supports comparison of failure causes and outcomes.",
        "api": "GET /api/health; GET /api/{component}/health; GET /api/audit/events. Data: AuditEvent plus computed health responses.",
        "failure": "Illustrative latency must not be presented as a measured production SLA. Sensitive failure evidence must remain authorized.",
        "notice": ["Each component has a visible readiness status.", "The page labels telemetry as illustrative.", "Failure types and outcomes are separately searchable.", "Rejected operations explicitly state that no debit occurred."],
    },
    {
        "name": "Demo Admin Controls and Scenarios",
        "file": "15_demo_admin_controls_scenarios.png",
        "role": "Authorized demo administrator",
        "purpose": "Prepare repeatable scenarios A to F and reset simulated fixtures for demonstrations and tests.",
        "entry": "An administrator has the required demo authorization token or role.",
        "actions": "Select a scenario, review its assumptions, prepare fixtures or reset component data.",
        "response": "The current Figma screen is an illustrative UI preview; the MVP APIs can prepare scenario fixtures and reset mock data when authorized.",
        "ux": "Scenario names describe the expected branch. Reset actions require clear scope and confirmation to reduce accidental changes.",
        "api": "POST /api/admin/scenarios/{code}; POST /api/admin/reset/{component}; POST /api/admin/prepare/{component}; POST /api/admin/reset-all. Protected by X-Admin-Token in the MVP.",
        "failure": "Missing authorization returns HTTP 403. Audit history should remain append-only even when repeatable demo data is reset.",
        "notice": ["Mock baseline values are visible before action.", "Scenarios A to F are isolated test fixtures.", "The chosen scenario lists inputs and expected outcomes.", "Prototype-only labels prevent false claims about backend mutation."],
    },
]


SCENARIO_ROWS = [
    ("A", "Normal purchase", "Valid checkout, $128 total, sufficient $850 balance", "One $128 debit, receipt RCP-99104, order ORD-5500, final balance $722", "Success path"),
    ("B", "Changed checkout price", "$128 checkout is changed to $145 before approval", "Old terms invalidated; user must review $145 and give fresh consent", "Failure-safe consent"),
    ("C", "Insufficient funds", "Bank-time balance set below the authorized amount", "Authorization declined; no ledger debit and no completed order", "Financial control"),
    ("D", "Expired checkout", "Checkout or mandate passes its time-to-live", "Operation stops; reservation released; user starts a fresh checkout", "Freshness control"),
    ("E", "Invalid signature", "Signed payload is altered or signature does not verify", "Rejected before banking mutation; safe shopper message and audit evidence", "Integrity control"),
    ("F", "Duplicate payment retry", "Same idempotency key and identical request are resent", "Original result and receipt returned; no second debit or ledger entry", "Reliability control"),
]


STATE_ROWS = [
    ("Merchant Product Editor", "Merchant overlay", "Edit a simulated product while preserving validation and role restrictions."),
    ("Pending Bank Verification", "Wallet or bank overlay", "Communicate waiting state after approval and before a bank decision."),
    ("B1 Checkout terms changed", "Merchant or Wallet", "Stop the previous approval path when checkout values change."),
    ("B2 Price changed approval required", "Shopper", "Explain why old consent cannot authorize new terms."),
    ("B3 Review updated $145 terms", "Wallet", "Present all updated terms before a new decision."),
    ("B4 Fresh consent recorded", "Wallet", "Confirm that the updated checkout received a separate approval."),
    ("C1 Authorization declined low funds", "Mock Bank", "Show a deterministic decline and zero ledger mutation."),
    ("C2 Payment not completed", "Shopper", "Use safe language and explain that nothing was charged."),
    ("D1 Checkout expired stock released", "Merchant", "Return reserved stock and close the stale checkout."),
    ("D2 Your checkout expired", "Shopper", "Offer recovery through a fresh checkout."),
    ("E1 Signature verification failed", "Authorized inspector", "Expose technical reason only to a permitted operational role."),
    ("E2 Payment could not be verified", "Shopper", "Hide sensitive diagnostics and confirm zero charge."),
    ("F1 Duplicate request result reused", "Mock Bank", "Show the original transaction, receipt and unchanged balance."),
    ("A1 Failure evidence and audit trails", "Auditor", "Compare isolated failure fixtures without implying simultaneous states."),
    ("Confirm isolated demo reset", "Administrator", "Confirm scope before resetting simulated fixtures."),
    ("Simulated baseline status", "Administrator", "Preview reset values without claiming a real backend change in Figma."),
    ("Audit JSON sample preview", "Auditor", "Show a masked illustrative event payload."),
    ("Simulated receipt preview", "Mock Bank or Wallet", "Show a non-transacting example receipt for the approved scenario."),
]


QAS = [
    ("What is UI?", "UI is the visible and interactive part of the system: screens, buttons, forms, tables, icons, labels and navigation."),
    ("What is UX?", "UX is the complete experience of completing a task, including clarity, effort, feedback, error recovery, trust and accessibility."),
    ("What is the difference between UI and UX?", "UI describes what users see and operate. UX describes whether the full journey is understandable, efficient and safe."),
    ("What is a wireframe?", "A wireframe is an early structural layout that focuses on information and placement rather than final visual styling."),
    ("What is a prototype?", "A prototype is an interactive representation used to test navigation, states and user understanding before or alongside implementation."),
    ("What is information architecture?", "It is how content and functions are grouped, labelled and navigated so users can find what they need."),
    ("What is a user flow?", "It is the ordered path a user follows to achieve a goal, including decisions, success states and failure recovery."),
    ("What is affordance?", "Affordance is the clue that tells a user how an element can be used, such as a raised orange button looking clickable."),
    ("Why is feedback important?", "Feedback confirms that the system received an action and explains the current state, such as pending, approved, declined or expired."),
    ("What is consistency?", "Consistency means the same colours, labels, patterns and controls communicate the same meaning across screens."),
    ("What is accessibility?", "Accessibility means people with different abilities can perceive, understand and operate the interface, including keyboard use, labels and sufficient contrast."),
    ("What is responsive design?", "Responsive design adapts layout and navigation to desktop, tablet and mobile widths without losing content or actions."),
    ("Who are the main users?", "The project models a shopper, Wallet owner, merchant operator, mock bank operator and auditor or demo administrator."),
    ("Why are there separate workspaces?", "Each role sees the information and actions relevant to its responsibility, which reduces cognitive load and supports least privilege."),
    ("Does changing the workspace grant permission?", "No. The switcher supports an authorized demonstration. Real permission must be enforced by backend role checks."),
    ("Why is orange used?", "Orange is the primary action and active-navigation colour. It connects the interface to the WSO2-oriented visual identity."),
    ("Why is blue used?", "Blue marks agent, protocol and inspector information that is informative but separate from the main transactional action."),
    ("Why are green, amber and red used?", "Green indicates success or verified status, amber indicates pending or expiring state, and red indicates rejection or failure. Text labels prevent colour-only meaning."),
    ("Why use a dark interface?", "The design supports dense operational screens and monitoring. Contrast, readable type and restrained surfaces are required to avoid fatigue."),
    ("Why is Inter used?", "Inter is a readable interface typeface with clear numerals and strong performance at small UI sizes."),
    ("Why are cards used?", "Cards group related content such as a product, checkout, account or service without mixing responsibilities."),
    ("Why are tables used?", "Tables are suitable for repeated comparable records such as inventory, transactions, mandates and audit events."),
    ("Why are status badges useful?", "They make state visible during scanning, but they still include words such as Approved, Pending or Rejected."),
    ("Why is the AP2 Inspector hidden by default?", "Raw protocol evidence can confuse shoppers and may contain sensitive details. Authorized users can inspect masked evidence when needed."),
    ("Why must exact terms be repeated in the Wallet?", "The Wallet is the Trusted Surface. The user must see the exact merchant, item, amount and expiry before consent."),
    ("Can the shopping agent approve a purchase?", "No. It can capture intent, find products and prepare a checkout, but only the user can approve exact terms in the Wallet."),
    ("What is the Trusted Surface?", "It is the protected Wallet interface where verified terms are shown and explicit user approval is captured."),
    ("What is a Checkout JWT?", "It is merchant-signed checkout evidence carrying the checkout terms. The MVP uses a demo HMAC implementation rather than a production credential."),
    ("What is a CheckoutMandate?", "It is verifiable evidence that binds an approved checkout to its exact terms and context."),
    ("What is a PaymentMandate?", "It is user-authorized payment evidence created after approval and linked to the checkout and selected mock credential."),
    ("When are mandates created?", "In the implemented MVP, approval creates CheckoutMandate and PaymentMandate records. Rejection creates neither."),
    ("What does mandate verification check?", "Schema, participant identity, signature, checkout binding, amount or constraints and expiry."),
    ("What is a digital signature?", "A digital signature allows a receiver to check who signed data and whether the data changed. The MVP uses replaceable HMAC demo secrets."),
    ("Why is signature verification important?", "It prevents changed or unauthenticated evidence from reaching the payment mutation step."),
    ("What is idempotency?", "It means retrying the same payment request does not repeat the financial effect. The original result is returned."),
    ("How does the system handle a duplicate?", "A matching idempotency key and request fingerprint return the stored payment. A conflicting request with the same key is rejected."),
    ("Why is the ledger described as immutable?", "Financial decision entries should not be edited after creation. Corrections require new evidence rather than rewriting history."),
    ("What is a trace ID?", "It is a correlation identifier used to connect events from the same end-to-end shopping and payment journey."),
    ("What is an audit event?", "It is a structured record of an important action or result, including actor, component, outcome, time and correlation references."),
    ("Why is audit append-only?", "Append-only storage protects the historical sequence and makes investigation more trustworthy."),
    ("How is privacy handled?", "Cards and accounts are masked, secrets and private keys are never displayed, payloads are masked and technical evidence is role restricted."),
    ("How is usability supported?", "The interface uses clear labels, visible system states, repeated exact terms, disabled actions with reasons and recovery actions."),
    ("How is accessibility supported?", "Controls use visible labels, keyboard focus styles, readable text, sufficient contrast and text alongside colour-coded status."),
    ("What should be improved for accessibility testing?", "Run keyboard, screen-reader, zoom, contrast and responsive tests. A prototype image alone cannot prove accessibility."),
    ("What happens if the price changes?", "The old terms are invalidated. The Wallet displays the updated amount and requires fresh consent."),
    ("What happens if funds are insufficient?", "The bank declines the authorization. No ledger debit, receipt or completed order is created."),
    ("What happens when a checkout expires?", "The stale checkout cannot proceed, reserved stock is released and the shopper must create a fresh checkout."),
    ("What happens if the signature is invalid?", "The verifier rejects the request before a bank mutation, records an audit event and shows the shopper a safe message."),
    ("Why does order completion happen after payment?", "The merchant must validate an approved payment result before reducing stock and completing the order."),
    ("How is double order completion prevented?", "The backend returns the existing order when completion is repeated and reduces inventory only once."),
    ("How many main Figma screens are there?", "There are 15 main active workflow screens. There are 37 active screens when four support screens and eighteen states or overlays are included."),
    ("Why does the file contain 99 top-level frames?", "The total also contains 45 legacy scenario references, three reference-only screens and fourteen reusable component frames."),
    ("Should we present the legacy scenarios?", "No. They are labelled as legacy or reference. Present the active module workflows and use the state matrix for exceptions."),
    ("How many implemented workspaces are there?", "The MVP has five connected workspace views: Shopper, Secure Wallet, Merchant, Mock Bank and Audit Console."),
    ("Why is Demo Admin not a sixth implemented workspace?", "Its controls are integrated into the Audit Console in the current MVP, although Figma gives Demo Admin a separate main screen."),
    ("Does the MVP exactly reproduce every Figma frame?", "No. It is a connected implementation baseline that follows the module structure and tokens but does not reproduce every Figma screen exactly."),
    ("What frontend technology is used?", "React with TypeScript and Vite. App.tsx renders five workspace components and api.ts centralizes HTTP calls."),
    ("What backend technology is used?", "FastAPI with SQLAlchemy models. The current backend is one deployment divided into five bounded API areas."),
    ("What database is used?", "SQLite is the zero-setup local default. The models are PostgreSQL compatible and Docker Compose is configured for PostgreSQL."),
    ("Is the system deployed on Choreo?", "Choreo is the proposed deployment target, but deployment was not validated on the machine that created the MVP."),
    ("Is a real LLM connected?", "No. The Shopping Agent currently uses deterministic catalogue filtering. The UI must not claim a real model integration."),
    ("Does the system process real money?", "No. Products, accounts, credentials, balances and receipts are simulated."),
    ("Is this fully AP2 compliant?", "No. It is an AP2-oriented reference flow and does not claim complete production conformance."),
    ("Is OIDC implemented?", "The Figma designs use demo identity and OIDC-oriented labels, but the MVP uses mock identities rather than a production identity provider."),
    ("Is 2FA implemented?", "No. 2FA is a proposed production security enhancement. It is not an implemented feature or an explicit current project requirement."),
    ("Where would 2FA fit?", "It would sit after primary sign-in and before a protected session is established, with challenge, success, retry, recovery and lockout states."),
    ("Why must we state prototype limitations?", "A Figma interaction cannot prove backend mutation, cryptographic verification, real settlement or live telemetry. Accurate scope improves VIVA credibility."),
    ("How was the implementation validated?", "Four backend integration tests, one frontend component test, a TypeScript production build and a live end-to-end browser flow passed."),
    ("What important tests passed?", "Replay reuse, idempotency conflict, decline handling, one ledger debit, one-time order completion and administrator access control."),
    ("What evidence must each team member show?", "A frontend interaction, backend behavior, database or query work, validation, a test and identifiable Git commits or pull requests."),
    ("How should we answer why AI created the design?", "Say the team used AI to accelerate prototyping, then validated the result against requirements, role boundaries, security states, implementation behavior and usability principles."),
    ("What is the strongest design principle in this project?", "Human approval remains separate from agent assistance. The interface supports automation while preserving informed consent and traceability."),
]


def build_handbook():
    DOCX_OUT.parent.mkdir(parents=True, exist_ok=True)
    doc = Document()
    setup_styles(doc)
    sec = doc.sections[0]
    sec.page_width = Inches(8.5)
    sec.page_height = Inches(11)
    sec.top_margin = Inches(0.65)
    sec.bottom_margin = Inches(0.62)
    sec.left_margin = Inches(0.72)
    sec.right_margin = Inches(0.72)
    sec.header_distance = Inches(0.25)
    sec.footer_distance = Inches(0.25)

    header = sec.header.paragraphs[0]
    header.alignment = WD_ALIGN_PARAGRAPH.LEFT
    rr = header.add_run("AgentPay Nexus UI UX VIVA Handbook")
    set_run_font(rr, size=8, color=MUTED)
    set_para_spacing(header, after=0)
    add_page_number(sec.footer.paragraphs[0])

    # Cover
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(72)
    r = p.add_run("VIVA STUDY PACK")
    set_run_font(r, size=11, bold=True, color=ORANGE)
    set_para_spacing(p, after=12)
    title = doc.add_paragraph(style="Title")
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.add_run("AgentPay Nexus UI UX VIVA Handbook")
    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = subtitle.add_run("Team wide preparation for the Figma prototype and connected software MVP")
    set_run_font(r, size=14, color=MUTED)
    set_para_spacing(subtitle, after=24)
    add_text(doc, "Prepared for the Software Engineering project VIVA", align=WD_ALIGN_PARAGRAPH.CENTER, size=11, after=5)
    add_text(doc, "Simple English with Sinhala memory notes for difficult concepts", align=WD_ALIGN_PARAGRAPH.CENTER, size=10, italic=True, color=MUTED, after=26)
    add_text(doc, "Project status used in this guide", style="Heading 2")
    cover_rows = [
        ("Figma", "15 main active screens; 37 active screens including support and states; 99 top-level frames in total"),
        ("Implemented MVP", "5 connected React workspaces backed by FastAPI and SQLAlchemy"),
        ("Demo scope", "Simulated identities, products, credentials, balances and payment decisions"),
        ("Important boundary", "No real payment, no production OIDC or 2FA, no real LLM, and no claim of complete AP2 conformance"),
    ]
    add_table(doc, ["Area", "Verified position"], cover_rows, widths=[1.3, 5.6], font_size=9.2)
    add_sinhala(doc, "මෙම guide එකෙන් Figma design එක, actual software implementation එක සහ තවම implement නොකළ future features වෙන වෙනම පැහැදිලි කරයි.")
    add_text(doc, f"Prepared {date.today().strftime('%d %B %Y')}", align=WD_ALIGN_PARAGRAPH.CENTER, size=8.5, color=MUTED, after=0)
    add_section_break(doc)

    # How to use and contents
    add_text(doc, "How to use this handbook", style="Heading 1")
    add_text(doc, "Use the first sections to understand the project, the screen guide to prepare screen-specific answers, the question bank for rehearsal, and the final script for the live demonstration. Do not memorize every sentence. Learn the responsibility, data flow, decision and failure behavior behind each screen.")
    add_sinhala(doc, "තිරය ගැන පිළිතුරු දෙන විට Who uses it, What happens, Why it is designed that way, Which backend action follows, What can fail යන කරුණු පහ කියන්න.")
    add_text(doc, "Contents", style="Heading 1")
    contents = [
        "1 Project explanation for the VIVA",
        "2 UI and UX foundations",
        "3 Users roles and information architecture",
        "4 End to end purchase flow",
        "5 Figma inventory and active screen count",
        "6 Screen by screen guide for 15 main screens",
        "7 Overlay and result state matrix",
        "8 Design system and interaction principles",
        "9 Software architecture APIs and data",
        "10 Figma and implemented MVP comparison",
        "11 Security privacy accessibility and 2FA position",
        "12 Examiner question bank",
        "13 Live demonstration script",
        "14 Glossary and final revision checklist",
    ]
    for item in contents:
        add_bullet(doc, item)
    add_section_break(doc)

    # 1 intro
    add_text(doc, "1 Project explanation for the VIVA", style="Heading 1")
    add_text(doc, "30 second introduction", style="Heading 2")
    add_text(doc, "AgentPay Nexus is a simulated reference system for agent-assisted shopping and user-authorized payments. A shopper gives a natural-language request, the Shopping Agent finds matching merchant products, the Merchant creates exact checkout terms, the Secure Wallet obtains explicit approval, the Mock Bank performs deterministic checks, and the Audit service records the complete trace.")
    add_text(doc, "60 second introduction", style="Heading 2")
    add_text(doc, "AgentPay Nexus demonstrates how an AI-assisted shopping flow can remain under human control. The agent captures shopping intent and prepares a checkout, but it cannot approve payment. The Merchant validates price and stock and creates signed checkout evidence. The Secure Wallet acts as the Trusted Surface, displays the exact item, merchant, total and expiry, and records the user's approval or rejection. The Mock Bank verifies the payment mandate, account, balance, limit and idempotency key before recording one ledger effect. The Merchant completes the order only after a valid approved result. Every important success and failure is correlated through the Audit service. The current application uses simulated data and demo signing keys, so it is a working academic MVP rather than a real banking product.")
    add_sinhala(doc, "ප්‍රධාන අදහස වන්නේ AI agent එක shopping වැඩට උදව් කළත් payment approve කරන්නේ user පමණක් වීමයි.")
    add_text(doc, "Problem being addressed", style="Heading 2")
    add_text(doc, "Agent-assisted purchasing can become unsafe if an agent can change terms, approve payments or retry financial operations without clear user control. The project therefore separates product discovery, merchant checkout, Wallet consent, bank authorization, order completion and auditing.")
    add_text(doc, "Main project claim", style="Heading 2")
    add_text(doc, "The system demonstrates a traceable human-present purchase baseline. It emphasizes exact-term approval, signed evidence, deterministic checks, replay protection and safe rejection. Autonomous purchasing is outside the demonstrated baseline.")
    add_text(doc, "Scope boundaries to say clearly", style="Heading 2")
    for item in [
        "All products, balances, credentials, payments and receipts are simulated.",
        "The current Shopping Agent performs deterministic catalogue filtering; no live LLM provider is claimed.",
        "The MVP uses HMAC demo secrets rather than production-grade credential custody.",
        "The application is one FastAPI deployment with five bounded API areas, not five independently deployed microservices.",
        "PostgreSQL and Docker Compose are configured, but Docker and Choreo deployment were not validated on the creator machine.",
        "The prototype includes identity and 2FA-oriented ideas, but production OIDC and 2FA are not implemented.",
    ]:
        add_bullet(doc, item)

    # 2 foundations
    add_text(doc, "2 UI and UX foundations", style="Heading 1")
    concepts = [
        ("User interface", "The visible controls and information through which a person operates the software."),
        ("User experience", "The full experience of reaching a goal, including effort, understanding, trust, feedback and recovery."),
        ("Wireframe", "An early structural layout that tests information and placement before final styling."),
        ("Prototype", "An interactive representation used to test flows and states. It may not have a real backend."),
        ("User flow", "The path from a starting point to a goal, including decisions and exceptions."),
        ("Information architecture", "The grouping, naming and navigation of content and functions."),
        ("Affordance", "A visual clue that suggests how an element can be used."),
        ("Feedback", "A visible response that confirms an action or explains the current state."),
        ("Consistency", "Using the same patterns and meanings across all screens."),
        ("Accessibility", "Designing so people with different abilities can perceive and operate the interface."),
        ("Responsive design", "Adapting layout to different screen sizes without losing content or actions."),
        ("Usability", "How effectively, efficiently and confidently users can complete tasks."),
    ]
    add_table(doc, ["Concept", "Meaning in this project"], concepts, widths=[1.55, 5.35], font_size=9.0)
    add_sinhala(doc, "UI කියන්නේ user දකින තිර සහ controls. UX කියන්නේ task එක අවසන් කරන සම්පූර්ණ අත්දැකීම.")
    add_text(doc, "Human centred design decisions", style="Heading 2")
    for item in [
        "The shopper sees products, budget, merchant, total and clear decisions before technical identifiers.",
        "The Wallet repeats exact terms at the point of approval instead of relying on memory from another screen.",
        "Failure states tell the user whether money was charged and what safe action is available next.",
        "Technical evidence is available to authorized inspectors without being forced into the normal shopper journey.",
        "Disabled options remain visible with reasons, such as insufficient funds, so the user understands the constraint.",
    ]:
        add_bullet(doc, item)

    # 3 roles
    add_text(doc, "3 Users roles and information architecture", style="Heading 1")
    role_rows = [
        ("Shopper", "Express intent, compare products, review progress and receive the result", "Cannot authorize payment outside the Wallet"),
        ("Wallet owner", "Review exact terms, choose an eligible mock method, approve or reject", "Cannot change merchant price or bank ledger"),
        ("Merchant operator", "Manage catalogue, stock, carts, checkout and order completion", "Cannot approve shopper consent or bank authorization"),
        ("Mock bank operator", "Inspect mandates, run deterministic checks, record decisions and receipts", "Cannot invent user consent or merchant checkout evidence"),
        ("Auditor or administrator", "Search traces, inspect failures and prepare repeatable demo fixtures", "Read-only audit history; reset functions require authorization"),
    ]
    add_table(doc, ["Role", "Primary goal", "Critical boundary"], role_rows, widths=[1.25, 3.25, 2.4], font_size=8.8)
    add_text(doc, "Information architecture", style="Heading 2")
    add_text(doc, "The prototype groups tasks by role and then by goal. Shopper screens focus on request, selection and result. Wallet screens focus on consent, methods and evidence. Merchant screens focus on catalogue, reservation and order completion. Bank screens focus on authorization, account decisions and ledger evidence. Audit screens focus on trace reconstruction, failures and health. Demo Admin supports repeatable test scenarios.")
    add_sinhala(doc, "එක් එක් role එකට අදාළ තොරතුරු සහ actions පමණක් පෙන්වීම cognitive load අඩු කරයි සහ least privilege principle එකට ගැළපෙයි.")

    # 4 flow
    add_text(doc, "4 End to end purchase flow", style="Heading 1")
    flow_steps = [
        "The shopper starts a session and submits a request such as wireless headphones under $150.",
        "The Shopping Agent stores the original intent and constraints and requests matching Merchant products.",
        "The Merchant validates current stock and price, reserves the selected item, creates the checkout and signs checkout evidence.",
        "The Secure Wallet displays the exact item, merchant, amount and expiry and asks the user to approve or reject.",
        "After approval, the Wallet records consent and creates signed CheckoutMandate and PaymentMandate evidence.",
        "The Mock Bank verifies the mandate, account, balance, payment limit and idempotency information.",
        "An approved request creates one payment decision, one ledger debit and one receipt. An identical retry reuses the original result.",
        "The Merchant validates the approved result, completes one order and reduces inventory once.",
        "Each critical step emits an AuditEvent correlated by trace and transaction references.",
    ]
    for step in flow_steps:
        add_number(doc, step)
    add_sinhala(doc, "Flow එකේ වැදගත්ම separation එක Agent prepares, Wallet gets user consent, Bank authorizes, Merchant completes order යන්නයි.")
    if ARCH_IMAGE.exists():
        add_figure(doc, ARCH_IMAGE, "Figure 1 Proposed component architecture used as the design reference", max_w=6.9, max_h=4.1)
    add_text(doc, "Architecture caution", style="Heading 2")
    add_text(doc, "The diagram presents logical component responsibilities. The current MVP implements these responsibilities in one FastAPI backend with five bounded API areas. Do not claim that every box is already an independently deployed microservice.")

    # 5 inventory
    add_text(doc, "5 Figma inventory and active screen count", style="Heading 1")
    count_rows = [
        ("Main active module screens", "15", "The screen-by-screen guide presents these."),
        ("Supporting identity and profile screens", "4", "Demo identity selection, Shopper profile, Wallet settings and Merchant identity references."),
        ("Active overlays and result states", "18", "Product editor, pending verification and scenario/result previews."),
        ("Legacy scenario reference frames", "45", "Labelled as legacy or do not present."),
        ("Reference-only support frames", "3", "Supporting material rather than presentation screens."),
        ("Reusable component frames", "14", "Shared sidebar and Demo Admin component library."),
        ("Total top-level frames", "99", "All categories combined."),
    ]
    add_table(doc, ["Category", "Count", "How to treat it"], count_rows, widths=[2.2, 0.7, 4.0], font_size=8.8)
    add_text(doc, "Recommended VIVA answer", style="Heading 2")
    add_text(doc, "There are 15 main active workflow screens. If support screens and states are included, there are 37 active screens. The Figma page contains 99 top-level frames because it also preserves legacy references and reusable component frames.")
    add_text(doc, "The 15 main active screens", style="Heading 2")
    for i, screen in enumerate(SCREEN_DATA, 1):
        add_bullet(doc, f"{i}. {screen['name']}")
    add_section_break(doc)

    # 6 screens
    add_text(doc, "6 Screen by screen guide for 15 main screens", style="Heading 1")
    add_text(doc, "For each screen, explain the user, task, information, action, system response, rationale, backend connection and safe failure behavior. The screenshots are direct exports of the active Figma frames.")
    for idx, screen in enumerate(SCREEN_DATA, 1):
        screen_heading = add_text(doc, f"6.{idx} {screen['name']}", style="Heading 1")
        screen_heading.paragraph_format.keep_with_next = True
        role_line = add_text(doc, f"Primary user  {screen['role']}", bold=True, color=ORANGE, size=10.5, after=5)
        role_line.paragraph_format.keep_with_next = True
        img_path = FIGMA_DIR / screen["file"]
        if img_path.exists():
            add_figure(doc, img_path, f"Figure {idx + 1} Active Figma screen for {screen['name']}", max_w=5.9, max_h=4.0)
        add_text(doc, "Reading the screen", style="Heading 2")
        for note in screen["notice"]:
            add_bullet(doc, note)
        rows = [
            ("Purpose", screen["purpose"]),
            ("Entry condition", screen["entry"]),
            ("User actions", screen["actions"]),
            ("System response", screen["response"]),
            ("UX rationale", screen["ux"]),
            ("API and data", screen["api"]),
            ("Failure and VIVA defence", screen["failure"]),
        ]
        add_table(doc, ["Question", "Answer"], rows, widths=[1.35, 5.55], font_size=8.6)
    # 7 states
    add_text(doc, "7 Overlay and result state matrix", style="Heading 1")
    add_text(doc, "The active Figma area contains 18 additional overlays and result states. These should be explained as state-specific views, not as eighteen independent modules.")
    add_table(doc, ["State", "Audience", "Purpose"], STATE_ROWS, widths=[2.35, 1.45, 3.5], font_size=7.9)
    add_text(doc, "Six demonstration scenarios", style="Heading 2")
    add_table(doc, ["Code", "Scenario", "Setup", "Expected outcome", "Control"], SCENARIO_ROWS, widths=[0.42, 1.2, 1.9, 2.8, 1.05], font_size=7.5)
    add_sinhala(doc, "A සිට F දක්වා scenarios වෙන වෙනම independent test runs. ඒවා එකම checkout එකේ එකවර ඇති states ලෙස පෙන්වන්න එපා.")

    # 8 design system
    add_text(doc, "8 Design system and interaction principles", style="Heading 1")
    token_rows = [
        ("Typography", "Inter", "Readable interface text and clear numerals"),
        ("Canvas", "Deep slate #0B0F19", "Low-glare dark base for dense monitoring views"),
        ("Cards", "Charcoal #111827", "Group related information"),
        ("Primary", "Orange #FF7300", "Main CTA and active workspace"),
        ("Protocol", "Blue #3B82F6", "Agent, AP2 and inspector information"),
        ("Success", "Green #10B981", "Verified and approved states"),
        ("Warning", "Amber #F59E0B", "Pending, reserved or expiring states"),
        ("Failure", "Red #EF4444", "Rejected, invalid or declined states"),
        ("Card radius", "12 px", "Consistent grouping and visual hierarchy"),
        ("Button radius", "8 px", "Clear interactive affordance"),
        ("Desktop grid", "12 columns", "Structured wide-screen layout"),
        ("Responsive grid", "8 tablet and 4 mobile", "Reflow rather than horizontal compression"),
    ]
    add_table(doc, ["Token", "Specification", "Why it is used"], token_rows, widths=[1.25, 1.8, 3.85], font_size=8.6)
    add_text(doc, "Interaction principles", style="Heading 2")
    for item in [
        "Visibility of system status: show pending, approved, rejected, expired and reused states.",
        "Match with the real world: use merchant, amount, balance, receipt and order language before protocol jargon.",
        "User control: keep approve and reject choices explicit and reversible before the payment decision.",
        "Error prevention: disable unavailable methods and invalid actions before submission.",
        "Recognition rather than recall: repeat exact checkout terms and keep active-cart context visible.",
        "Progressive disclosure: keep raw payloads and signatures behind authorized inspector views.",
        "Consistency: reuse buttons, status pills, cards, tables and colours across modules.",
        "Recovery: give a safe next action after price change, decline, expiry or verification failure.",
    ]:
        add_bullet(doc, item)

    # 9 software mapping
    add_text(doc, "9 Software architecture APIs and data", style="Heading 1")
    module_rows = [
        ("Shopper", "/api/shopping/* and /api/products", "ShoppingSession, ShoppingRequest, SessionProgress, Product", "Request, results and progress views"),
        ("Merchant", "/api/merchant/*", "Product, Cart, CartItem, Checkout, Order", "Catalogue, reservation, checkout and completion"),
        ("Secure Wallet", "/api/wallet/*", "ApprovalRequest, Mandate, Signature, MockCredential", "Exact-term review, approval, rejection and vault"),
        ("Mock Bank", "/api/bank/*", "Account, PaymentTransaction, LedgerEntry, Receipt", "Authorization, replay defence, ledger and receipt"),
        ("Audit", "/api/audit/* and /api/health", "AuditEvent", "Trace, filters, failures and service status"),
        ("Administration", "/api/admin/*", "Scenario fixtures across owned models", "Protected reset and preparation controls"),
    ]
    add_table(doc, ["UI area", "API", "Main data", "Visible responsibility"], module_rows, widths=[1.05, 1.55, 2.5, 2.2], font_size=7.9)
    add_text(doc, "Frontend implementation", style="Heading 2")
    add_text(doc, "The React application renders five workspaces from App.tsx. State changes move the demo from Shopper to Wallet, Wallet to Mock Bank and Mock Bank to Merchant. api.ts sends JSON requests to the FastAPI base URL and converts unsuccessful responses into visible errors. styles.css defines Inter typography, colour tokens, focus rings, cards, tables and responsive breakpoints at 1050 px and 720 px.")
    add_text(doc, "Backend implementation", style="Heading 2")
    add_text(doc, "FastAPI exposes bounded routes for shopping, merchant, Wallet, bank, audit and administration. SQLAlchemy persists project entities. Critical business rules include explicit approval before mandate creation, deterministic bank checks, one ledger entry for one successful payment, idempotent retry handling, one-time order completion and audit events for success and failure.")
    add_text(doc, "Database position", style="Heading 2")
    add_text(doc, "SQLite is the local default so the academic MVP can run without database installation. The SQLAlchemy models are designed to remain compatible with PostgreSQL, which is configured through Docker Compose for the intended deployment path.")
    add_sinhala(doc, "UI action එක backend API එකකට යනවා, database එක update හෝ query කරනවා, result එක නැවත UI එකේ state එකක් ලෙස පෙන්වනවා, සහ වැදගත් outcome එක audit event එකක් ලෙස record කරනවා.")

    # 10 gap matrix
    add_text(doc, "10 Figma and implemented MVP comparison", style="Heading 1")
    compare_rows = [
        ("Screen structure", "15 main active screens plus support and state frames", "Five connected workspace views in one React application", "Use Figma for design breadth and the MVP for working evidence"),
        ("Navigation", "Role and workspace switchers with sidebars", "Top workspace switcher", "A demo switcher is not production authorization"),
        ("Identity", "Demo identities and OIDC-oriented labels", "Mock workspace identity only", "Production OIDC is future work"),
        ("2FA", "Separate proposed flowchart only", "Not implemented", "Describe as production enhancement"),
        ("Shopping Agent", "Conversation and detailed activity history", "Deterministic request form, product filtering and progress", "No live LLM is claimed"),
        ("Wallet", "Detailed security checklist, methods and mandate vault", "Approval or rejection and mandate list", "Core consent flow works; design depth is broader"),
        ("Merchant", "Inventory, storefront, settings and editor overlay", "Inventory, checkouts and order completion", "Product editing is not fully reproduced"),
        ("Mock Bank", "Authorization, account, receipts and replay evidence", "Authorization, transaction and ledger views", "Core idempotency behavior is implemented"),
        ("Audit", "Trace inspector, health and failure previews", "Event table, filtering, health and admin controls", "Figma is richer; backend evidence is real local data"),
        ("Scenario controls", "Illustrative UI-only fixtures", "Protected admin scenario/reset endpoints", "Do not say Figma itself changes the database"),
        ("Deployment", "Choreo and Docker labels are illustrative", "Docker Compose supplied but unvalidated", "No production deployment claim"),
    ]
    add_table(doc, ["Area", "Figma prototype", "Implemented MVP", "VIVA wording"], compare_rows, widths=[1.0, 2.0, 2.1, 2.25], font_size=7.5)
    add_text(doc, "Safe answer when asked whether the Figma was generated by AI", style="Heading 2")
    add_text(doc, "We used AI-assisted tools to accelerate the prototype, but the team validated the design against the requirements, role responsibilities, UML flows, security controls and implementation behavior. We can explain every active screen, state and limitation. AI assisted the production of the artefact; it did not replace requirement validation or design responsibility.")

    # 11 security/accessibility/2fa
    add_text(doc, "11 Security privacy accessibility and 2FA position", style="Heading 1")
    security_rows = [
        ("Least privilege", "Role-specific functions and protected administration", "The workspace switcher is not enough; backend checks are required"),
        ("Explicit consent", "Wallet approval of exact terms", "Agent intent is not payment authorization"),
        ("Integrity", "Checkout and mandate signatures", "MVP uses demo HMAC secrets"),
        ("Freshness", "Expiry and reservation timers", "Expired evidence must be rejected"),
        ("Replay defence", "Idempotency key and request fingerprint", "Identical retry reuses result; conflict is rejected"),
        ("Privacy", "Masked credentials and inspector restriction", "Never show private keys or complete tokens"),
        ("Auditability", "Append-only events with trace IDs", "Failures and successes must both be visible"),
        ("Accessibility", "Labels, focus, contrast and text status", "Requires keyboard and screen-reader testing"),
    ]
    add_table(doc, ["Concern", "Design response", "Limitation or rule"], security_rows, widths=[1.2, 2.9, 3.05], font_size=8.2)
    add_text(doc, "The correct statement about 2FA", style="Heading 2")
    add_text(doc, "Two-factor authentication is not an implemented feature and is not an explicit current requirement. It is a sensible production enhancement for protected sign-in. The proposed flow places a second verification challenge after primary credentials and before the role-authorized session. It should include code verification, expiry, retry, recovery and lockout behavior without exposing account existence.")
    add_sinhala(doc, "2FA කියන්නේ password එකට අමතරව දෙවන verification method එකක්. මේ project එකේ එය future production enhancement එකක් පමණයි; current implementation එකක් ලෙස කියන්න එපා.")
    add_text(doc, "Accessibility checks the team should mention", style="Heading 2")
    for item in [
        "Keyboard-only operation and visible focus for every control.",
        "Programmatic labels for forms, tables and status messages.",
        "Contrast checks for text, borders, badges and disabled controls.",
        "Text and icons in addition to colour for status.",
        "Zoom and reflow tests at narrow widths.",
        "Screen-reader testing for headings, navigation and dynamic errors.",
    ]:
        add_bullet(doc, item)

    # 12 Q&A
    add_section_break(doc)
    add_text(doc, "12 Examiner question bank", style="Heading 1")
    add_text(doc, "Answer the first sentence directly. Add the second sentence only when the examiner asks for more detail. The answers below are intentionally concise enough for rehearsal.")
    add_text(doc, "UI UX and project defence questions", style="Heading 2")
    for idx, (q, a) in enumerate(QAS, 1):
        add_text(doc, f"Q{idx} {q}", style="Heading 3")
        add_text(doc, a, after=4)
        if idx in (2, 7, 25, 35, 38, 64):
            sinhala = {
                2: "UX කියන්නේ userට task එක පහසුවෙන්, පැහැදිලිව සහ විශ්වාසයෙන් complete කරන්න ලැබෙන සම්පූර්ණ අත්දැකීම.",
                7: "User flow කියන්නේ goal එකට යන screens සහ decisions වල අනුපිළිවෙළ.",
                25: "Wallet එකේ exact terms නැවත පෙන්වන්නේ userගේ informed consent ලබාගැනීමටයි.",
                35: "Idempotency කියන්නේ එකම request එක retry කළත් financial effect එක නැවත සිදු නොවීමයි.",
                38: "Trace ID එක එකම journey එකේ events එකට සම්බන්ධ කරන common reference එකයි.",
                64: "Current project එකේ 2FA implement කරලා නැහැ. ඒක future production security improvement එකක්.",
            }[idx]
            add_sinhala(doc, sinhala)

    # 13 demo script
    add_section_break(doc)
    add_text(doc, "13 Live demonstration script", style="Heading 1")
    demo_rows = [
        ("0:00 to 1:00", "Introduce the goal and five roles", "State that all money and identities are simulated."),
        ("1:00 to 2:30", "Shopper submits headphones under $150", "Show stored intent, product match, price and stock."),
        ("2:30 to 3:30", "Select Sony and create checkout", "Explain Merchant validation and signed Checkout JWT."),
        ("3:30 to 5:30", "Open Secure Wallet", "Show exact terms, security checks and explicit approval."),
        ("5:30 to 6:30", "Open mandate evidence", "Explain CheckoutMandate, PaymentMandate and Trusted Surface."),
        ("6:30 to 8:00", "Run Mock Bank authorization", "Show deterministic checks, balance, limit and idempotency."),
        ("8:00 to 9:00", "Complete Merchant order", "Show one-time completion and stock reduction."),
        ("9:00 to 10:30", "Open Audit trace", "Follow the common trace across all components."),
        ("10:30 to 12:00", "Show scenarios B to F", "Explain safe rejection and duplicate reuse without running every case."),
        ("12:00 to 13:00", "Close with limitations", "No real payment, LLM, production keys, OIDC or 2FA."),
    ]
    add_table(doc, ["Time", "Action", "What to explain"], demo_rows, widths=[1.0, 2.35, 3.8], font_size=8.4)
    add_text(doc, "Suggested speaking script", style="Heading 2")
    script_lines = [
        "This is the Shopper workspace. I enter a natural-language request and a budget. The request expresses intent; it does not authorize payment.",
        "The Merchant returns matching products and validates current stock and price before creating a checkout.",
        "The Secure Wallet is our Trusted Surface. It repeats the exact terms so the user can approve or reject with informed consent.",
        "After approval, the system records signed mandate evidence bound to the checkout. The production credential model is still a team and WSO2 decision.",
        "The Mock Bank performs deterministic checks. An approved request causes exactly one ledger debit and receipt.",
        "The idempotency test proves that an identical retry returns the original result without a second debit.",
        "The Merchant completes the order only after it validates the approved result, and inventory is reduced once.",
        "The Audit view correlates the entire journey using trace and transaction references.",
    ]
    for line in script_lines:
        add_bullet(doc, line)
    add_text(doc, "Fallback if the live system fails", style="Heading 2")
    for item in [
        "Do not hide the failure. State which service or dependency did not respond.",
        "Use the Figma active screens to explain the intended interaction and expected state.",
        "Use the implementation validation results and prepared screenshots as evidence of the previously tested flow.",
        "Never claim that a static Figma interaction performed a database or payment operation.",
        "Continue with the scenario matrix and explain the expected backend result for each branch.",
    ]:
        add_bullet(doc, item)
    add_text(doc, "Fast team rehearsal", style="Heading 2")
    add_text(doc, "Each member should be able to demonstrate one frontend action, name the endpoint it calls, identify the main database entity or query, explain the result shown in the UI and identify the audit evidence produced.")

    # 14 glossary
    add_text(doc, "14 Glossary and final revision checklist", style="Heading 1")
    glossary = [
        ("AP2", "Agent Payments Protocol concepts used to structure verifiable agent-assisted payment evidence."),
        ("Checkout JWT", "Merchant-signed checkout evidence containing the exact terms."),
        ("CheckoutMandate", "Evidence binding the approved checkout to its exact terms and context."),
        ("PaymentMandate", "User-authorized payment evidence linked to the checkout and funding method."),
        ("Trusted Surface", "The protected Wallet interface where exact terms are shown and consent is captured."),
        ("Digital signature", "A mechanism for checking signer authenticity and detecting changed data."),
        ("Trace ID", "A common identifier connecting events in one end-to-end journey."),
        ("Transaction ID", "The identifier for one payment decision."),
        ("AuditEvent", "A structured, append-only record of an important action or outcome."),
        ("LedgerEntry", "The recorded financial effect of an approved simulated transaction."),
        ("Idempotency key", "A client-supplied key that prevents the same payment from creating a second effect."),
        ("Request fingerprint", "A digest used to confirm that a retry contains the same request data."),
        ("Replay protection", "Controls that safely reuse or reject repeated requests."),
        ("RBAC", "Role-based access control, where permissions depend on the assigned role."),
        ("OIDC", "OpenID Connect, a possible production identity integration that is not implemented in the MVP."),
        ("2FA", "A second authentication factor after primary sign-in; proposed but not implemented."),
        ("Deterministic check", "A rule-based decision that produces the same result for the same validated inputs."),
        ("MVP", "Minimum viable product: the smallest connected implementation that demonstrates the core flow."),
    ]
    add_table(doc, ["Term", "Meaning"], glossary, widths=[1.4, 5.5], font_size=8.6)
    add_text(doc, "Final revision checklist", style="Heading 2")
    checklist = [
        "I can explain the project in 30 seconds and 60 seconds.",
        "I know the five roles and their boundaries.",
        "I can describe the nine-step end-to-end flow.",
        "I know why there are 15 main screens, 37 active screens and 99 total frames.",
        "I can explain all six scenarios A to F.",
        "I can distinguish Figma behavior from implemented MVP behavior.",
        "I can explain explicit consent, signatures, idempotency and audit traceability.",
        "I can state the technologies and current test results.",
        "I will not claim real payments, a real LLM, production OIDC, 2FA or full AP2 conformance.",
        "I can show my own frontend, backend, database, validation, test and Git evidence.",
    ]
    for item in checklist:
        add_bullet(doc, "□ " + item)
    add_sinhala(doc, "අවසානයේ මතක තබාගන්න: AI assisted the design, but the team owns the requirements, validation, explanation and implementation evidence.")

    add_text(doc, "Source basis", style="Heading 2")
    source_rows = [
        ("Figma", "AgentPay Nexus Prototypes page, active Module Workflows and state frames"),
        ("Requirements", "AgentOps Requirement Analysis with FR-01 to FR-17 and NFR-01 to NFR-13"),
        ("Proposal", "AgentPay Nexus final proposal and background research revisions"),
        ("UML", "Final use case, activity, class, sequence and state diagram decisions"),
        ("Implementation", "React/TypeScript frontend, FastAPI backend, SQLAlchemy models and tests"),
        ("Project chats", "Proposal, workload, UML and individual contribution discussions in the project"),
    ]
    add_table(doc, ["Source", "How it informed this handbook"], source_rows, widths=[1.3, 5.6], font_size=8.8)
    trailing = doc.paragraphs[-1]
    trailing_run = trailing.add_run(" ")
    set_run_font(trailing_run, size=1)
    trailing.paragraph_format.space_before = Pt(0)
    trailing.paragraph_format.space_after = Pt(0)
    trailing.paragraph_format.line_spacing = Pt(1)

    # Ensure all runs use black for headings and no stale title border.
    for paragraph in doc.paragraphs:
        if paragraph.style and paragraph.style.name in ("Title", "Heading 1", "Heading 2", "Heading 3"):
            for run in paragraph.runs:
                run.font.color.rgb = RGBColor(0, 0, 0)
    doc.save(DOCX_OUT)
    return DOCX_OUT


def build_cheat_sheet():
    CHEAT_OUT.parent.mkdir(parents=True, exist_ok=True)
    page_w, page_h = landscape(letter)
    margin = 0.28 * inch
    gutter = 0.15 * inch
    col_w = (page_w - 2 * margin - 2 * gutter) / 3
    doc = BaseDocTemplate(str(CHEAT_OUT), pagesize=(page_w, page_h), leftMargin=margin, rightMargin=margin, topMargin=0.35 * inch, bottomMargin=0.25 * inch)
    frames = [Frame(margin + i * (col_w + gutter), margin, col_w, page_h - 0.74 * inch, id=f"c{i}", leftPadding=4, rightPadding=4, topPadding=4, bottomPadding=4) for i in range(3)]
    doc.addPageTemplates(PageTemplate(id="three-columns", frames=frames))
    styles = {
        "h1": ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=15, leading=17, textColor=colors.black, spaceAfter=6),
        "h2": ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=9.2, leading=10.5, textColor=colors.black, spaceBefore=4, spaceAfter=2),
        "body": ParagraphStyle("body", fontName="Helvetica", fontSize=7.25, leading=8.7, textColor=colors.HexColor("#111827"), spaceAfter=2),
        "small": ParagraphStyle("small", fontName="Helvetica", fontSize=6.7, leading=8.0, textColor=colors.HexColor("#374151"), spaceAfter=1.5),
    }
    story = [Paragraph("AgentPay Nexus UI UX VIVA Cheat Sheet", styles["h1"]), Paragraph("Team-wide quick revision. Use the handbook for complete answers.", styles["body"])]
    story += [Paragraph("Project in one answer", styles["h2"]), Paragraph("A simulated agent-assisted shopping and payment reference flow. The agent captures intent and prepares checkout; the Wallet obtains explicit consent; the Mock Bank performs deterministic authorization; the Merchant completes one order; Audit correlates every critical outcome.", styles["body"])]
    story += [Paragraph("Nine-step flow", styles["h2"])]
    for i, x in enumerate(["Capture request and constraints", "Discover merchant products", "Validate price and stock", "Create and sign checkout evidence", "Wallet shows exact terms", "User approves or rejects", "Bank verifies and decides", "Merchant completes once", "Audit records the trace"], 1):
        story.append(Paragraph(f"{i}. {x}", styles["small"]))
    story += [Paragraph("Five roles", styles["h2"])]
    for role, goal in [("Shopper", "request, compare, receive result"), ("Wallet owner", "review and consent"), ("Merchant", "catalogue, checkout, order"), ("Mock Bank", "verify, authorize, ledger"), ("Auditor/Admin", "trace, failures, scenarios")]:
        story.append(Paragraph(f"<b>{role}</b> - {goal}", styles["small"]))
    story += [Paragraph("Numbers to remember", styles["h2"]), Paragraph("15 main Figma screens. 37 active screens with support and states. 99 total top-level frames. 5 implemented React workspaces. 17 functional and 13 non-functional requirements.", styles["body"])]

    story += [Paragraph("Design system", styles["h2"])]
    ds_rows = [["Orange", "Primary action"], ["Blue", "Agent or protocol"], ["Green", "Verified or approved"], ["Amber", "Pending or expiry"], ["Red", "Rejected or failed"], ["Inter", "Interface typeface"]]
    t = Table(ds_rows, colWidths=[0.65 * inch, 1.55 * inch])
    t.setStyle(TableStyle([("FONTNAME", (0, 0), (-1, -1), "Helvetica"), ("FONTSIZE", (0, 0), (-1, -1), 6.8), ("LEADING", (0, 0), (-1, -1), 8), ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#D9D9D9")), ("BACKGROUND", (0, 0), (-1, -1), colors.white), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4), ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
    story += [t]
    story += [Paragraph("Six scenarios", styles["h2"])]
    for code, name, _, outcome, _ in SCENARIO_ROWS:
        story.append(Paragraph(f"<b>{code}</b> {name}: {outcome}", styles["small"]))
    story += [Paragraph("Core UX answers", styles["h2"])]
    for x in ["Exact terms are repeated in the Wallet for informed consent.", "The shopping agent never approves payment.", "Inspector details are hidden to protect shoppers and sensitive evidence.", "Statuses use colour plus text.", "Errors explain whether money was charged and how to recover.", "Role-specific screens reduce cognitive load and support least privilege."]:
        story.append(Paragraph("• " + x, styles["small"]))

    story += [Paragraph("Security terms", styles["h2"])]
    for term, meaning in [("Trusted Surface", "Wallet decision screen"), ("Checkout JWT", "merchant-signed exact terms"), ("CheckoutMandate", "approved checkout evidence"), ("PaymentMandate", "user-authorized payment evidence"), ("Idempotency", "retry without duplicate effect"), ("Trace ID", "links the complete journey"), ("AuditEvent", "append-only outcome record")]:
        story.append(Paragraph(f"<b>{term}</b> - {meaning}", styles["small"]))
    story += [Paragraph("Technology", styles["h2"]), Paragraph("React, TypeScript and Vite frontend. FastAPI backend. SQLAlchemy models. SQLite local default with PostgreSQL-compatible design. Docker Compose supplied. Choreo proposed but not validated.", styles["body"])]
    story += [Paragraph("Validation", styles["h2"]), Paragraph("4 backend integration tests passed. 1 frontend component test passed. TypeScript build passed. Live shopper-to-audit flow passed. Replay, conflict, decline, one debit, one order and admin access checks passed.", styles["body"])]
    story += [Paragraph("Never overclaim", styles["h2"])]
    for x in ["No real payment or settlement", "No live LLM integration", "No production keys or full AP2 conformance", "No production OIDC or implemented 2FA", "Figma cannot mutate databases", "MVP does not exactly reproduce every Figma frame"]:
        story.append(Paragraph("• " + x, styles["small"]))
    story += [Paragraph("Strong closing answer", styles["h2"]), Paragraph("AI accelerated the prototype, but the team validated it against requirements, UML, role boundaries, security states and working implementation evidence. Human approval remains separate from agent assistance.", styles["body"])]
    story += [Paragraph("Answer any screen using five points", styles["h2"]), Paragraph("Who uses it. What they do. Why it is designed this way. Which backend operation follows. What can fail safely.", styles["body"])]
    doc.build(story)
    return CHEAT_OUT


if __name__ == "__main__":
    print(build_handbook())
    print(build_cheat_sheet())
