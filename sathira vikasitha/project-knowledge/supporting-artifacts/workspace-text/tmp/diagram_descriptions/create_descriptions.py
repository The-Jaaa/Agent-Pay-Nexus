from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

OUT = Path(r"C:\Users\USER\Documents\ChatGPT\proj\output\AgentPay_Nexus_Diagram_Descriptions")
OUT.mkdir(parents=True, exist_ok=True)
DOCX = OUT / "AgentPay_Nexus_25_Diagram_Descriptions_and_Assumptions.docx"

members = [
    {
        "name": "Jayalath J.H.P.H.K. ([REDACTED:student-id])",
        "component": "Conversational Shopping Agent",
        "scope": "The report assigns this member responsibility for request capture, intent and session records, product discovery orchestration, progress streaming, Merchant integration, Wallet handoff and audit-event submission. The corrected AP2 model also assigns the Shopping Agent responsibility for preparing Checkout and Payment Mandate content from the Merchant-signed Checkout JWT; trusted approval and user-authorized signing remain outside the Agent.",
        "diagrams": [
            ("C.1", "Use Case Diagram", 
             "The diagram places the Shopper, Merchant and Wallet around the Conversational Shopping Agent boundary. It shows shopping-request submission, retention of original intent and constraints, product discovery through the Merchant catalogue, progress viewing and mandate-content preparation followed by Trusted Surface review and signing.",
             "Its purpose is to define the Shopping Agent's functional boundary and prevent conversational assistance from being mistaken for payment authority. The Agent records and interprets the request, obtains Merchant information and coordinates the handoff; the Wallet displays the exact terms and obtains user-authorized signatures.",
             "The main include relationships connect request submission to storing intent, product finding to catalogue search, progress viewing to status streaming, and mandate-content preparation to the Trusted Surface request. The Merchant supplies catalogue and checkout evidence. The Wallet is an external actor, so approval and signing are not Agent-owned use cases."),
            ("C.2", "Entity Relationship Diagram",
             "The diagram presents the conceptual records needed to retain a shopping journey: external USER and CHECKOUT entities, SHOPPING_SESSION, REQUEST_RECORD, INTENT_CONSTRAINT and PROGRESS_UPDATE.",
             "Its purpose is to preserve the shopper's original request and constraints, correlate progress with a trace, and link the session to later checkout activity without placing Merchant or payment data under Shopping Agent ownership.",
             "One USER may start many SHOPPING_SESSION records. A session may record many requests and progress updates and may produce multiple external checkout references. A REQUEST_RECORD can be interpreted into multiple INTENT_CONSTRAINT rows. trace_id is unique at session level, while transaction_id appears only as an external correlation reference when allocated."),
            ("C.3", "Activity Diagram",
             "The activity flow starts with a natural-language request and stores the session, intent and trace identifier. It branches when constraints are unclear or no products match. When a product is selected, the Merchant creates a validated checkout and signed Checkout JWT, the Shopping Agent prepares both mandate contents, and the Wallet Trusted Surface presents them for the user's decision and signatures.",
             "Its purpose is to show the Agent's end-to-end orchestration logic, including clarification and no-match outcomes, while keeping deterministic catalogue checks and trusted approval in their responsible services.",
             "The swimlanes separate Shopper, Shopping Agent, and Merchant/Wallet responsibilities. Decision nodes cover unclear constraints and empty search results. The final Agent action streams the authoritative approval or payment outcome and emits a correlated audit event rather than declaring success on its own."),
            ("C.4", "Sequence Diagram",
             "The sequence diagram follows User, ShoppingAgent, MerchantService, WalletService and AuditService lifelines. It records and interprets the request, emits REQUEST_CAPTURED, searches the catalogue, presents products, asks the Merchant to create a checkout, receives the Merchant-signed Checkout JWT, prepares the two mandate contents and requests Trusted Surface review.",
             "Its purpose is to define message order and component handoffs for the product-found and no-match alternatives. It also shows where progress and audit messages belong in the interaction.",
             "An alt fragment separates products-found from no-matching-products behavior. The Wallet returns user-authorized mandates or a rejection/pending state. Calls are shown with solid arrows and returns with dashed arrows. Trace identifiers accompany the journey, and transaction identifiers are propagated only after allocation."),
            ("C.5", "Class Diagram",
             "The class model contains ShoppingAgent, ShoppingSession, RequestRecord, Constraints, ProgressStream and the external MerchantCatalogue interface. ShoppingAgent interprets intent, searches for products, requests checkout and prepares mandate contents from a Checkout JWT.",
             "Its purpose is to translate the Agent's responsibility into proposed software objects and service contracts without claiming that these classes or method signatures have already been implemented.",
             "ShoppingAgent manages one or more ShoppingSession instances. Sessions record RequestRecord objects; requests yield Constraints; sessions publish through ProgressStream. ShoppingAgent depends on MerchantCatalogue for catalogue search and checkout creation. The model uses associations for owned records and dashed dependencies for external contracts."),
        ],
        "assumptions": [
            ("Supported design assumption", "The Shopping Agent prepares mandate content but does not approve the purchase or hold the user's signing authority.", "Supported by the corrected C.1, C.3-C.5 models and the AP2 correction record."),
            ("Needs confirmation", "Whether REQUEST_RECORD, INTENT_CONSTRAINT and PROGRESS_UPDATE become separate tables or remain embedded/session data.", "These elements are explicitly marked proposed and the report does not confirm migrations."),
            ("Needs confirmation", "The final API shapes for MerchantCatalogue, progress streaming and mandate-content preparation.", "The diagrams describe conceptual operations rather than implemented endpoints."),
        ],
    },
    {
        "name": "Dahamsa WKMS ([REDACTED:student-id])",
        "component": "Merchant and Cart",
        "scope": "The report assigns this member responsibility for catalogue and inventory management, cart selection, price and stock validation, checkout creation, Merchant-signed Checkout JWT production, CheckoutMandate verification, payment-result validation and one-time order completion.",
        "diagrams": [
            ("C.6", "Use Case Diagram",
             "The use-case model shows the Shopping Agent discovering products and creating checkout, the Shopper managing a cart, and the Wallet and Mock Bank participating independently in payment-result handling.",
             "Its purpose is to define the Merchant's responsibility for current price, stock, checkout state and order completion while separating Wallet approval from Bank payment execution.",
             "Manage cart selection and Create checkout both include the shared Validate current price and stock use case. Complete order and update inventory extends Handle payment result only under the valid-success guard. Wallet and Mock Bank appear as separate actors because they provide different evidence and outcomes."),
            ("C.7", "Entity Relationship Diagram",
             "The diagram models PRODUCT, INVENTORY_RECORD, proposed CART, CHECKOUT, ORDER and the external PAYMENT_TRANSACTION reference.",
             "Its purpose is to retain authoritative product and inventory state, capture an immutable checkout snapshot, and ensure that an order is created only from a validated payment result.",
             "Each PRODUCT has one INVENTORY_RECORD and may appear in many cart selections or checkouts. CHECKOUT stores product, session, merchant, quantity, price snapshot, total, currency, expiry and status; cart_id is optional for a direct Agent checkout. ORDER is uniquely linked to both a checkout and payment transaction so that the same successful result cannot create a second completion."),
            ("C.8", "Activity Diagram",
             "The activity diagram traces browsing, cart update, price/stock validation, Checkout JWT creation, mandate-content preparation, trusted review, CheckoutMandate verification, payment processing and final order completion.",
             "Its purpose is to show every Merchant gate that protects the order and inventory state, including changed terms, rejected approval, invalid evidence, pending or declined payment and repeated success.",
             "The Merchant signs the Checkout JWT before approval. The Shopping Agent prepares the closed mandate contents, and the Wallet obtains user-authorized signatures. The Merchant verifies the returned CheckoutMandate against the original JWT. Only a valid bound success leads to an atomic order and stock update; an already completed order returns the existing result."),
            ("C.9", "Sequence Diagram",
             "The sequence model follows ShoppingAgent, MerchantService, WalletService, MockBankService and AuditService. It starts with checkout creation and current-term validation, continues through Merchant-signed Checkout JWT delivery and Trusted Surface review, then submits the user-authorized CheckoutMandate for Merchant verification and the PaymentMandate for payment-side processing.",
             "Its purpose is to define the timing and ownership of AP2 evidence while protecting the Merchant from completing an order on a declined, pending, unbound or replayed result.",
             "Alternative fragments cover valid terms, invalid price or stock, approval rejection, changed terms, CheckoutMandate rejection, payment decline/pending and replay. The valid-success branch performs one atomic order/inventory update and emits ORDER_COMPLETED. Other branches leave stock unchanged or return the existing order."),
            ("C.10", "Class Diagram",
             "The class diagram contains MerchantService, Product, proposed Cart, Checkout, Order and proposed PaymentResultValidator. MerchantService searches the catalogue, creates checkout, creates the signed Checkout JWT, verifies a CheckoutMandate and completes an order.",
             "Its purpose is to state the proposed Merchant-domain operations and to correct the earlier implication that the Merchant signs the user-authorized CheckoutMandate.",
             "MerchantService catalogues many Product objects, manages optional Cart instances and creates Checkout snapshots. A valid result produces at most one Order. PaymentResultValidator is a dependency that checks schema, checkout binding, success status and prior completion before MerchantService changes inventory."),
        ],
        "assumptions": [
            ("Supported design assumption", "Merchant signs the Checkout JWT and later verifies the user-authorized CheckoutMandate; it does not sign that mandate.", "Supported by corrected C.8-C.10 and the AP2 correction record."),
            ("Needs confirmation", "The baseline uses a single-product cart and allows a checkout whose cart_id is null.", "The ER note labels both choices as proposed and requiring team approval."),
            ("Needs confirmation", "CART persistence, reservation lifetime and the database constraint enforcing one order per checkout and transaction.", "The conceptual model defines the rule, but physical DDL and transaction boundaries are not confirmed."),
        ],
    },
    {
        "name": "Seneviratne MVTP ([REDACTED:student-id])",
        "component": "Secure Wallet and AP2 Mandates",
        "scope": "The report assigns this member responsibility for the trusted review interface, explicit approval records, mandate verification, access control, user-authorized signature acquisition and integration with Shopping Agent, Merchant and payment processing.",
        "diagrams": [
            ("C.11", "Use Case Diagram",
             "The use-case model places Shopping Agent, Shopper and Merchant/Shopping Agent actors around the Secure Wallet and AP2 Mandates boundary. It covers checkout review, Merchant-term verification, exact-term display, purchase decision, user-authorized signatures and verification of incoming evidence.",
             "Its purpose is to establish the Wallet as the Trusted Surface and to show that signing is conditional on explicit approval of valid, unchanged terms.",
             "Review checkout includes Verify merchant terms. Decide purchase includes Display exact terms and constraints. Obtaining user-authorized signatures for the closed Checkout and Payment Mandates extends the decision only under the approved-and-valid guard. Verification covers schema, signature, expiry, identity, binding and constraints."),
            ("C.12", "Entity Relationship Diagram",
             "The ER model includes external CHECKOUT, APPROVAL_REQUEST, the shared MANDATE parent, CheckoutMandate and PAYMENT_MANDATE subtypes, MOCK_CREDENTIAL and SIGNATURE.",
             "Its purpose is to give signatures a common mandate reference, preserve the distinction between checkout and payment mandates, and bind authorization to an exact checkout and approval decision.",
             "CHECKOUT can have multiple review attempts but at most one approved decision that binds a CheckoutMandate. PAYMENT_MANDATE references one CheckoutMandate and one selected mock credential. MANDATE specialization is disjoint and total within this projection: each parent has exactly one checkout or payment subtype. A signed mandate owns one or more SIGNATURE rows, and each signature belongs to exactly one parent mandate."),
            ("C.13", "Activity Diagram",
             "The activity flow begins with the Merchant-signed Checkout JWT and Shopping Agent-prepared mandate content. The Wallet verifies JWT signature, expiry, identity and content binding, displays the exact terms, records approval or rejection, obtains user-authorized signatures after approval, and returns both mandates for independent verification.",
             "Its purpose is to show that invalid evidence, rejection, expiry or changed terms cannot produce usable authorization and that downstream verifiers can still reject signed evidence.",
             "The Shopper and Trusted Surface lanes separate the decision from service verification. The Merchant verifies the CheckoutMandate, while a payment-side role verifies the PaymentMandate. Every successful or rejected outcome produces an audit event. The specific credential or protected provider key used for signing is deliberately left open."),
            ("C.14", "Sequence Diagram",
             "The sequence diagram follows User, WalletService, MerchantService, MockBankService and AuditService. It receives Shopping Agent-prepared contents bound to the Merchant-signed Checkout JWT, verifies and displays them, obtains the decision and user-authorized signatures, sends the CheckoutMandate through the Shopping Agent for Merchant verification, and submits the PaymentMandate for payment-side verification.",
             "Its purpose is to make the human-present authorization chain and failure alternatives explicit while avoiding an unsupported assignment of credential-provider or signing-key ownership.",
             "Alternative fragments cover valid evidence and approval, changed Merchant terms, user rejection or expiry, and invalid checkout evidence. The success path retains checkout-hash binding and independent verification. Trace and optional transaction identifiers are sent to Audit with the combined approval/payment outcome."),
            ("C.15", "Class Diagram",
             "The class model contains WalletService, proposed ApprovalRequest, CheckoutMandate, PaymentMandate, proposed MandateVerifier and proposed MockCredential. WalletService reviews prepared content, obtains a decision and obtains user-authorized signatures.",
             "Its purpose is to express trusted review and evidence verification as software responsibilities without assigning the user credential, Agent Provider key or payment-network roles to the Wallet without evidence.",
             "WalletService obtains multiple ApprovalRequest decisions. An approved decision binds at most one CheckoutMandate, which in turn binds PaymentMandate. MandateVerifier checks schema, signature, expiry, identity, binding and constraints. PaymentMandate uses a selected MockCredential. The mandate classes expose neutral authorization checks rather than Merchant-signs-mandate or Wallet-signs-mandate operations."),
        ],
        "assumptions": [
            ("Supported design assumption", "Wallet acts as the Trusted Surface and obtains user-authorized signatures after explicit review.", "Supported by corrected C.11 and C.13-C.15."),
            ("Needs confirmation", "Which user credential or protected Agent Provider key creates the signatures, and which component holds that key.", "The corrected report explicitly leaves this point for the team or WSO2."),
            ("Needs confirmation", "Whether Wallet also performs Credential Provider duties and how payment-side AP2 roles map to the Mock Bank prototype.", "The available project materials avoid equating these roles."),
            ("Needs confirmation", "The physical MANDATE subtype tables, approval_id/checkout_id foreign-key direction and signature serialization.", "C.12 is a conceptual schema and marks these choices for team ratification."),
            ("Needs confirmation", "The WalletService signingKeyRef attribute should be interpreted as a reference only until key custody is agreed.", "The class still displays the attribute, while its note leaves ownership unresolved."),
        ],
    },
    {
        "name": "Udeshika P S ([REDACTED:student-id])",
        "component": "Audit Transaction and Monitoring",
        "scope": "The report assigns this member responsibility for audit-event collection, validation, append-only storage, correlation, authorized search, transaction timelines, error inspection, health monitoring and the audit dashboard.",
        "diagrams": [
            ("C.16", "Use Case Diagram",
             "The use-case model separates source components, authorized team members and component health endpoints from the Audit boundary. It shows event submission and validation, conditional immutable append or structured rejection, timeline search, detail inspection and health monitoring.",
             "Its purpose is to make Audit responsible for validating and conditionally storing events rather than letting source services invoke storage directly.",
             "Submit audit event includes Validate required fields. Append immutable record extends submission only when the event is valid; Return structured rejection extends it when invalid. Search can be extended by detailed verification/error inspection, while Monitor component health includes reading health status from external endpoints."),
            ("C.17", "Entity Relationship Diagram",
             "The ER diagram centers on append-only AUDIT_EVENT, with optional context links to external SHOPPING_SESSION and PAYMENT_TRANSACTION. It also shows proposed EVENT_DETAILS, TIMELINE and SERVICE_STATUS read-only projections.",
             "Its purpose is to preserve a required trace key and explicit outcome while allowing events to exist before session or transaction references are available, and to distinguish stored history from derived views and operational health.",
             "A session or transaction may provide context for many events, while an individual event has zero or one link to each. EVENT_DETAILS and TIMELINE are dashed derivations rather than new many-to-many relationships. SERVICE_STATUS is a current health projection, not audit history. AUDIT_EVENT contains actor, action, time and outcome."),
            ("C.18", "Activity Diagram",
             "The flow starts when a source emits a redacted event containing trace, optional transaction, actor, action, time and outcome. Audit validates it, rejects invalid data or appends an immutable event, correlates identifiers and makes a chronological timeline searchable. A dashboard user is then authorized or denied before reading results and health.",
             "Its purpose is to describe both ingestion and inspection paths, including invalid-event and unauthorized-search outcomes.",
             "Decision nodes separate valid from invalid event data and authorized from unauthorized access. Valid events preserve trace and available session/transaction identifiers. Dashboard reads are redacted and do not modify history. Health data is read alongside, rather than inserted as, audit events."),
            ("C.19", "Sequence Diagram",
             "The sequence diagram connects a source Component, AuditService, EventStore, AuditDashboard and HealthMonitor. It validates and redacts incoming events, appends valid ones or returns a structured rejection, then handles an authorized or unauthorized timeline query and a health request.",
             "Its purpose is to define the order of validation, persistence and query authorization and to clarify that the store is called only by AuditService.",
             "An alt fragment separates valid and invalid ingestion. Another separates authorized and unauthorized search. Valid events are ordered by timestamp after findByTrace or findByTransaction. HealthMonitor returns component status and checked-at values. Trace identifiers are mandatory; transaction identifiers are propagated when available."),
            ("C.20", "Class Diagram",
             "The class model contains AuditService, AuditEvent, proposed EventStore, AuditSearch, HealthMonitor and AuditDashboard. AuditEvent explicitly includes outcome as a String alongside trace, optional transaction, actor, action and timestamp.",
             "Its purpose is to translate audit collection, append-only persistence, authorized search and health presentation into proposed service and data responsibilities.",
             "AuditService collects many AuditEvent objects and uses EventStore. AuditSearch queries the append-only store and returns chronological or error-focused results. AuditDashboard consumes redacted search results and HealthMonitor status. No update or delete operation is modeled for an appended event."),
        ],
        "assumptions": [
            ("Supported design assumption", "Source components submit events; Audit validates and conditionally appends them.", "Supported by C.16, C.18 and C.19 and by FR-14."),
            ("Supported design assumption", "Every accepted AuditEvent includes an explicit outcome.", "Shown in C.17 and as - outcome: String in C.20."),
            ("Needs confirmation", "Whether EVENT_DETAILS, TIMELINE and SERVICE_STATUS are database views, computed API projections or UI-only models.", "They are labelled proposed views and are not confirmed persistence structures."),
            ("Needs confirmation", "Retention periods, indexing, health-check intervals and the identity/role source used to authorize searches.", "These implementation decisions are not specified by the conceptual diagrams."),
        ],
    },
    {
        "name": "Kamburawala K.K.D.S.V. ([REDACTED:student-id])",
        "component": "Mock Bank and Payment",
        "scope": "The report assigns this member responsibility for simulated accounts, payment-evidence verification, deterministic account/balance/limit checks, idempotency, decision persistence, ledger entries, receipts and result delivery to Wallet and Merchant.",
        "diagrams": [
            ("C.21", "Use Case Diagram",
             "The use-case model shows Wallet requesting payment processing and Merchant receiving the decision. It requires evidence verification and idempotency validation before any new payment execution, then separates new, matching-replay and conflicting-reuse outcomes.",
             "Its purpose is to model idempotency as mandatory validation without treating alternative outcomes as simultaneously required.",
             "Process mock payment request includes Verify payment evidence. Validate idempotency key and request is the guarded base for three mutually exclusive extensions: authorize or decline a new request, return a previously recorded result for a matching replay, or reject conflicting key reuse. A success receipt extends Return payment decision only when authorized."),
            ("C.22", "Entity Relationship Diagram",
             "The ER diagram models BANK_ACCOUNT, PAYMENT_TRANSACTION, LEDGER_ENTRY, RECEIPT, external PAYMENT_MANDATE and a proposed IDEMPOTENCY_REFERENCE view.",
             "Its purpose is to preserve an authoritative decision and ensure that one accepted payment request cannot create duplicate debits, ledger entries or receipts.",
             "One account funds many transactions. A transaction has at most one approved-debit LEDGER_ENTRY and at most one success RECEIPT. payment_mandate_id and idempotency_key are unique. The idempotency projection exposes key, request hash, transaction and status, while the atomic unique-key claim remains in transactional base storage."),
            ("C.23", "Activity Diagram",
             "The activity flow verifies evidence, atomically claims the idempotency key, classifies new versus existing requests, checks account state and limits for new requests, and records success, decline, replay or conflict results.",
             "Its purpose is to show that every unsuccessful and repeated-request path returns a result and emits an audit event, while only an authorized new request debits the account and writes a ledger entry.",
             "Invalid evidence produces a structured rejection. A matching existing request returns its stored outcome; a conflicting request returns an idempotency rejection. New requests either persist a decline without a ledger entry or atomically record one debit, decision, ledger entry and receipt. Wallet receives every result and may forward the bound outcome to Merchant."),
            ("C.24", "Sequence Diagram",
             "The sequence model connects WalletService, MockBankService, PaymentStore, MerchantService and AuditService. It verifies the mandate, uses atomic claimOrGet, handles the four evidence/idempotency/account alternatives, emits PAYMENT_OUTCOME and sends a checkout-bound result to Merchant.",
             "Its purpose is to define message order and make non-duplication observable at both the Bank and Merchant boundaries.",
             "Alternative fragments cover authorized new payment, decline, same-key/same-payload replay, same-key/different-payload conflict and invalid evidence. Only the authorized new-key branch performs atomic debit, ledger, decision and receipt creation. Merchant separately verifies success and checkout binding and completes the order once."),
            ("C.25", "Class Diagram",
             "The class model contains MockBankService, Account, PaymentTransaction, proposed IdempotencyGuard, LedgerEntry and Receipt. Operations cover mandate verification, account checks, authorization or decline, key claiming, single ledger recording and receipt issuance.",
             "Its purpose is to express the Bank's deterministic controls and persistence concepts as proposed classes while keeping external mandate and Merchant responsibilities outside the Bank domain.",
             "MockBankService checks Account and creates PaymentTransaction decisions. IdempotencyGuard protects each transaction request through an atomic key/hash comparison. A transaction has zero or one approved LedgerEntry and zero or one success Receipt. Account.debit is valid only after authorization; declined or rejected transactions retain a decision reason without an approved debit."),
        ],
        "assumptions": [
            ("Supported design assumption", "A matching idempotency key and payload returns the stored pending, declined or successful result without payment re-execution.", "Supported by C.21, C.23 and C.24 and by NFR-05."),
            ("Needs confirmation", "The exact request_hash canonicalization, atomic key-claim transaction boundary and behavior during concurrent in-flight requests.", "The diagrams state the rule but do not define the implementation mechanism."),
            ("Needs confirmation", "Whether the first implementation uses the shown single-debit ledger or a fuller double-entry ledger.", "C.22 explicitly identifies the single-debit model as conceptual."),
            ("Needs confirmation", "Receipt persistence/format and the precise mapping of Mock Bank to AP2 payment-side roles.", "These choices are not conclusively assigned in the available project materials."),
        ],
    },
]

def set_cell_shading(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = tcPr.find(qn('w:shd'))
    if shd is None:
        shd = OxmlElement('w:shd')
        tcPr.append(shd)
    shd.set(qn('w:fill'), fill)

def set_cell_margins(cell, top=100, start=100, bottom=100, end=100):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcMar = tcPr.first_child_found_in('w:tcMar')
    if tcMar is None:
        tcMar = OxmlElement('w:tcMar')
        tcPr.append(tcMar)
    for m, v in [('top', top), ('start', start), ('bottom', bottom), ('end', end)]:
        node = tcMar.find(qn(f'w:{m}'))
        if node is None:
            node = OxmlElement(f'w:{m}')
            tcMar.append(node)
        node.set(qn('w:w'), str(v)); node.set(qn('w:type'), 'dxa')

def set_repeat_table_header(row):
    trPr = row._tr.get_or_add_trPr()
    tblHeader = OxmlElement('w:tblHeader')
    tblHeader.set(qn('w:val'), 'true')
    trPr.append(tblHeader)

def keep_with_next(paragraph):
    pPr = paragraph._p.get_or_add_pPr()
    if pPr.find(qn('w:keepNext')) is None:
        pPr.append(OxmlElement('w:keepNext'))

def add_field(run, instr):
    begin = OxmlElement('w:fldChar'); begin.set(qn('w:fldCharType'), 'begin')
    text = OxmlElement('w:instrText'); text.set(qn('xml:space'), 'preserve'); text.text = instr
    sep = OxmlElement('w:fldChar'); sep.set(qn('w:fldCharType'), 'separate')
    val = OxmlElement('w:t'); val.text = '1'
    end = OxmlElement('w:fldChar'); end.set(qn('w:fldCharType'), 'end')
    run._r.extend([begin, text, sep, val, end])

doc = Document()
sec = doc.sections[0]
sec.page_width = Inches(8.2677); sec.page_height = Inches(11.6929)
sec.top_margin = Inches(1); sec.bottom_margin = Inches(1)
sec.left_margin = Inches(1.5); sec.right_margin = Inches(1)

styles = doc.styles
normal = styles['Normal']
normal.font.name = 'Times New Roman'; normal.font.size = Pt(12); normal.font.color.rgb = RGBColor(0,0,0)
normal._element.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')
normal.paragraph_format.line_spacing = 1.5
normal.paragraph_format.space_after = Pt(6)

for style_name, size in [('Title',18),('Heading 1',16),('Heading 2',14),('Heading 3',12)]:
    st=styles[style_name]
    st.font.name='Times New Roman'; st._element.rPr.rFonts.set(qn('w:eastAsia'),'Times New Roman')
    st.font.size=Pt(size); st.font.bold=True; st.font.color.rgb=RGBColor(0,0,0)
    st.paragraph_format.space_before=Pt(10); st.paragraph_format.space_after=Pt(6)

title=doc.add_paragraph(style='Title')
title.alignment=WD_ALIGN_PARAGRAPH.CENTER
title.add_run('AgentPay Nexus Individual UML and ER Diagram Descriptions')
# Remove Word's built-in Title border so the academic heading remains plain.
for owner in (styles['Title']._element, title._p):
    for border in owner.xpath('./w:pPr/w:pBdr'):
        border.getparent().remove(border)
sub=doc.add_paragraph()
sub.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=sub.add_run('PDF-ready explanatory section with contribution-based assumptions')
r.bold=True; r.font.name='Times New Roman'; r.font.size=Pt(12)

p=doc.add_paragraph()
p.add_run('Purpose. ').bold=True
p.add_run('This section explains the 25 individual diagrams in Figures C.1-C.25. For each figure, it states what the diagram shows, why it is included and which actors, classes, entities, messages, guards or relationships carry the main design meaning. The descriptions use the latest corrected five-page draw.io files, the final proposal and the current interim-report contribution statements.')

p=doc.add_paragraph()
p.add_run('Interpretation boundary. ').bold=True
p.add_run('The diagrams are proposed conceptual designs for a simulated AgentPay Nexus system. They define responsibilities and expected behavior; they do not prove that the database schema, APIs, cryptographic controls, service integrations or tests have been implemented. The AP2 descriptions use the corrected human-present role allocation: Merchant signs the Checkout JWT, Shopping Agent prepares mandate content, the Wallet Trusted Surface obtains user-authorized signatures, Merchant verifies CheckoutMandate, and payment-side roles verify PaymentMandate.')

p=doc.add_paragraph()
p.add_run('Contribution attribution. ').bold=True
p.add_run('Each five-diagram set is attributed below to the student named in the diagram header and in Appendix A of the report. This supports the documented component assignment. If the university requires proof that one student alone drew or edited every line, that separate authorship claim needs confirmation from the team.')

doc.add_heading('Diagram descriptions by individual contribution', level=1)

for mi, member in enumerate(members):
    if mi:
        doc.add_page_break()
    h=doc.add_heading(f"{member['name']} - {member['component']}", level=2)
    keep_with_next(h)
    p=doc.add_paragraph()
    p.add_run('Assigned contribution. ').bold=True
    p.add_run(member['scope'])
    for fig, typ, shows, purpose, rel in member['diagrams']:
        h=doc.add_heading(f"Figure {fig} {member['component']} {typ}", level=3)
        keep_with_next(h)
        p=doc.add_paragraph(); p.add_run('What it shows. ').bold=True; p.add_run(shows)
        p=doc.add_paragraph(); p.add_run('Purpose. ').bold=True; p.add_run(purpose)
        p=doc.add_paragraph(); p.add_run('Key components and relationships. ').bold=True; p.add_run(rel)

doc.add_page_break()
doc.add_heading('Assumptions and confirmation points by individual contribution', level=1)
p=doc.add_paragraph()
p.add_run('General assumptions. ').bold=True
p.add_run('Figure numbers follow Appendix C of the current report. The diagrams are treated as conceptual models, and externally owned records or interfaces remain external unless the diagrams explicitly assign ownership. Mock identities, products, credentials and funds are assumed. The baseline is a human-present purchase. The term “supported design assumption” means the point is consistently represented in the inspected artefacts; it does not mean implementation has been completed.')

for member in members:
    h=doc.add_heading(f"{member['name']} - {member['component']}", level=2)
    keep_with_next(h)
    t=doc.add_table(rows=1, cols=3)
    t.alignment=WD_TABLE_ALIGNMENT.CENTER
    t.autofit=False
    widths=[Inches(1.35), Inches(3.35), Inches(1.95)]
    hdr=t.rows[0]; set_repeat_table_header(hdr)
    for i,(textv,w) in enumerate(zip(['Status','Assumption or open point','Evidence and implication'],widths)):
        cell=hdr.cells[i]; cell.width=w; set_cell_shading(cell,'1F4E78'); set_cell_margins(cell)
        cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
        pr=cell.paragraphs[0]; pr.alignment=WD_ALIGN_PARAGRAPH.CENTER
        rr=pr.add_run(textv); rr.bold=True; rr.font.color.rgb=RGBColor(255,255,255); rr.font.name='Times New Roman'; rr.font.size=Pt(10)
    for ri,(status,assump,basis) in enumerate(member['assumptions'],1):
        row=t.add_row()
        for ci,(textv,w) in enumerate(zip([status,assump,basis],widths)):
            cell=row.cells[ci]; cell.width=w; set_cell_margins(cell); cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if ri%2==0: set_cell_shading(cell,'EAF2F8')
            p=cell.paragraphs[0]; p.paragraph_format.line_spacing=1.15; p.paragraph_format.space_after=Pt(0)
            p.alignment=WD_ALIGN_PARAGRAPH.CENTER if ci==0 else WD_ALIGN_PARAGRAPH.LEFT
            rr=p.add_run(textv); rr.font.name='Times New Roman'; rr.font.size=Pt(10)

doc.add_heading('Items requiring team confirmation', level=1)
items=[
    'Final database migrations and whether proposed records or views become physical tables.',
    'The user credential or protected Agent Provider key used for mandate signatures, its custody, and the local mapping of AP2 credential and payment-side roles.',
    'Cart persistence, reservation behavior, the one-product baseline and atomic order-completion constraints.',
    'Audit retention, indexing, health collection and the source of role authorization for audit searches.',
    'Idempotency request-hash canonicalization, concurrency behavior, ledger model and receipt persistence.',
    'Sole authorship of individual edits, if the institution requires evidence beyond the member labels and documented component assignments.',
]
for item in items:
    p=doc.add_paragraph(style='List Bullet'); p.add_run(item)

p=doc.add_paragraph()
p.add_run('No diagram-to-contribution mapping is currently marked “needs confirmation.” ').bold=True
p.add_run('All 25 diagrams are labelled and grouped consistently: Figures C.1-C.5 Jayalath, C.6-C.10 Dahamsa, C.11-C.15 Seneviratne, C.16-C.20 Udeshika and C.21-C.25 Kamburawala. The open points above concern implementation choices and proof of sole authorship, not the documented component allocation.')

# Header and centered page number.
header=sec.header.paragraphs[0]
header.alignment=WD_ALIGN_PARAGRAPH.CENTER
run=header.add_run('AgentPay Nexus Individual UML and ER Diagram Descriptions')
run.font.name='Times New Roman'; run.font.size=Pt(9); run.font.color.rgb=RGBColor(0,0,0)
footer=sec.footer.paragraphs[0]
footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
run=footer.add_run(); run.font.name='Times New Roman'; run.font.size=Pt(10); add_field(run,' PAGE ')

# Document metadata and field-update hint.
doc.core_properties.title='AgentPay Nexus Individual UML and ER Diagram Descriptions'
doc.core_properties.subject='Descriptions and assumptions for Figures C.1 to C.25'
settings=doc.settings._element
update=OxmlElement('w:updateFields'); update.set(qn('w:val'),'true'); settings.append(update)

doc.save(DOCX)
print(DOCX)
