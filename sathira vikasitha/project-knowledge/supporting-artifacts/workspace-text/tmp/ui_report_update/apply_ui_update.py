from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from lxml import etree
import shutil, hashlib, json

src = Path(r"C:\Users\USER\Downloads\AgentPay_Nexus_Interim_Report_Guideline_Corrected (1).docx")
out_dir = Path(r"C:\Users\USER\Documents\ChatGPT\proj\output\AgentPay_Nexus_Interim_Report_UI_Updated")
out_dir.mkdir(parents=True, exist_ok=True)
dst = out_dir / "AgentPay_Nexus_Interim_Report_UI_Updated.docx"

R = {
"The interim work consists of a requirements specification, allocated component responsibilities, Unified Modeling Language diagrams and eleven interface prototypes with supporting browser-based markup. The prototypes illustrate product discovery, approval, evidence inspection, payment decisions, audit traces and administrative demonstration controls. Their sample records and local interactions make the proposed journey available for design review. They demonstrate interface behavior rather than persistent payment processing or integrated backend services. The analysis and design identify the consent, verification and retry controls that the application is intended to preserve.":
"The interim work includes a requirements specification, allocated component responsibilities, Unified Modeling Language diagrams, eleven earlier HTML and Google Stitch prototype screens, and a newer interactive Figma design. The earlier screens provide sample records and limited local interactions. The Figma design organizes fifteen active core screens into six module-oriented flows with a shared collapsible sidebar, revised approval and payment-pending states, negative-case previews, and consolidated administration controls. Both interface generations illustrate proposed behavior; they do not demonstrate persistent payment processing or integrated backend services. The analysis and design identify the consent, verification, rejection and retry controls that implementation must preserve.",

"At this interim stage, the available artefacts are the requirements, the corrected UML models and eleven HTML interface prototypes. The screens cover shopping and checkout, Wallet review, Bank decisions, audit traces and demonstration controls. They contain sample balances, receipts and verification states, with local interactions such as simulated approval or a changed checkout price. These screens allow the proposed journey to be reviewed, but they do not demonstrate persistent transactions or connected backend services. Database implementation, service integration and measured testing remain unfinished.":
"At this interim stage, the available artefacts are the requirements, corrected UML models, eleven earlier HTML and Google Stitch interface screens, and a newer interactive Figma design. The earlier set remains evidence of the first browser-based prototype. The Figma work expands the design to fifteen active core screens arranged under six module-oriented flows, with one application shell, a collapsible sidebar, revised approval and payment-pending states, negative-case previews, and consolidated administration controls. These interfaces support design review and demonstration planning; they do not demonstrate persistent transactions or connected backend services. Database implementation, service integration and measured testing remain unfinished.",

"AgentPay Nexus needs five components to exchange information, verify evidence and update transaction state consistently. This chapter explains how the technologies selected in the proposal support those tasks. The HTML screens provide an initial reference for interface development; the selected frontend, services and database have not yet been integrated.":
"AgentPay Nexus needs five components to exchange information, verify evidence and update transaction state consistently. This chapter explains how the technologies selected in the proposal support those tasks. The earlier HTML screens provide the first interface reference, while the newer Figma design provides the current interaction structure. The selected frontend, services and database have not yet been integrated.",

"React provides reusable interface components, while TypeScript adds static typing [7, 12]. Both fit recurring elements in AgentPay Nexus, including checkout summaries, payment states and audit records. Shared components should help the five interfaces present these states consistently. Tailwind CSS is the selected styling approach, and the existing prototype layouts provide the initial visual reference.":
"React provides reusable interface components, while TypeScript adds static typing [7, 12]. Both fit recurring elements in AgentPay Nexus, including checkout summaries, payment states and audit records. The current Figma design is the main visual and interaction reference: six module-oriented flows use a consistent application shell and collapsible sidebar across fifteen active core screens. Tailwind CSS remains the selected styling approach. The eleven earlier HTML and Google Stitch screens remain useful implementation references, but they do not represent the latest Figma state.",

"Discovery, approval and payment do not necessarily finish at the same time, so the interface needs to show progress as service states change. The proposal selects WebSockets and, where appropriate, server-sent events for these updates. These mechanisms remain planned. Once integrated, a progress indicator must reflect the responsible service rather than assume success after a local button click.":
"Discovery, approval and payment do not necessarily finish at the same time, so the interface needs to show progress as service states change. The revised Figma flow separates explicit Wallet approval, payment pending, and resolved outcomes. Its exception previews cover changed terms, insufficient funds, expiry, invalid signatures and repeated requests. WebSockets and, where appropriate, server-sent events remain planned for authoritative updates. Once integrated, each status must identify the responsible service rather than assume success after a prototype interaction.",

"FR-17 permits authorized team members to reset mock data, inspect service status and prepare reproducible scenarios. The prototype places these controls within Audit Console navigation. This interface location does not make Audit responsible for every service reset. State-changing actions must be authorized and coordinated with the component that owns the affected data.":
"FR-17 permits authorized team members to reset mock data, inspect service status and prepare reproducible scenarios. The current Figma design consolidates these controls into one shared administration flow with demonstration fixtures A-F. The documented set combines a normal purchase with negative cases covering changed terms, insufficient funds, expiry, invalid signatures and duplicate requests. These fixtures are design previews rather than executed service tests. Their position in shared administration does not make Audit responsible for every reset; each state-changing action must be authorized and coordinated with the component that owns the affected data.",

"The services need consistent identifiers to connect discovery, checkout, approval, payment and audit records to the same purchase. Payment evidence must remain bound to the approved checkout terms. Payloads and interfaces must distinguish pending and rejected outcomes. Before integration, the team still needs to agree payload versions and error responses.":
"The services need consistent identifiers to connect discovery, checkout, approval, payment and audit records to the same purchase. Payment evidence must remain bound to the approved checkout terms. The current Figma design distinguishes approval, payment-pending, declined, rejected and replay outcomes across its module flows. These labels are design requirements; before integration, the team still needs to agree payload versions, error responses and the service state that drives each display.",

"The available interface work consists of eleven screens and their associated HTML, covering the five components and shared demonstration controls. The screens show navigation, role-specific information and sample outcomes, allowing the purchase journey to be reviewed before service integration. Appendix D presents monochrome screenshots with enlarged details.":
"The interface evidence has two generations. The earlier prototype consists of eleven HTML and Google Stitch screens with sample data and limited local interactions; Appendix D retains these images and identifies them as earlier mockups. The current interactive Figma design is documented as fifteen active core screens reached through six module-oriented flows. It uses a common application shell and collapsible sidebar. The supplied handoff contains only the earlier PNG exports, so fresh current Figma frames are still required before Appendix D can visually represent the latest design.",

"Table 6.1 relates the eleven screens to component responsibilities. The source archive also contains two product images and a logo; these are assets rather than additional application screens. The prototypes share a dark theme and navigation by role and component.":
"Table 6.1 distinguishes the eleven earlier HTML and Google Stitch screens from the current Figma design. The fifteen-screen total refers to active core screens in the newer design, while the older count refers to the supplied browser prototype. These counts describe different design generations and should not be combined. Both use role and component navigation, but the current Figma work adds a shared collapsible application shell and consolidated administration flow.",

"In the Shopper workspace, a sample request leads to candidate products and a checkout summary. The activity view shows intent constraints and progress. The Merchant storefront presents product availability and the active cart, while its administration view shows reserved stock and order states. A changed-price scenario illustrates why checkout terms need to be checked again before approval.":
"The current Figma design uses one application shell across role views, with a collapsible sidebar for module navigation and the active task in the main workspace. In Shopping, request capture leads to catalogue options and checkout handoff; the activity view retains intent constraints and progress. Merchant views distinguish available stock, checkout reservations and completed orders. A changed-price preview shows why revised terms must return to trusted review before approval.",

"The Wallet review presents item, merchant, amount, expiry and credential choices before approval. Its evidence view shows mandate and verification information. Bank screens illustrate balance and limit checks, a payment decision, receipt and replay protection. Audit screens show the related timeline and rejection causes. The shared administration view provides presets intended for repeatable demonstrations.":
"The revised Wallet flow presents exact terms, payment method, expiry and security checks before approval, then separates payment-pending from resolved outcomes. Bank views present authorization, account and receipt information, and replay states. Audit views present the correlated trace, service status and rejected outcomes. The consolidated administration flow uses fixture A for the normal journey and fixtures B-F for documented failure previews, allowing the demonstration to move between success and negative cases without treating those previews as executed backend tests.",

"Some early screen labels need to be read against the corrected design. Merchant-signed evidence before consent is not an approved CheckoutMandate. Labels that imply otherwise need correction when the frontend is implemented. Verification and healthy-service indicators are also illustrative until they are produced by the responsible service. The screens do not resolve the signing-role discrepancy discussed in Section 4.3.":
"The current Figma design remains interaction-design evidence. Merchant-signed evidence before consent is not an approved CheckoutMandate, and technical status badges, signatures, service health, bank balances and receipts remain illustrative until produced by integrated services. The supplied PNGs are earlier Google Stitch exports and must not be described as screenshots of the current Figma design. Fresh exports are required for the six current module entry frames and the remaining active core screens. The interfaces do not resolve the signing-role issue discussed in Section 4.3.",

"The exported HTML contains markup, styling configuration, sample records and limited browser interactions. Controls expand detail panels, show an alert when a candidate changes, simulate approval or cancellation, demonstrate tampered evidence and reset local screen state. Many navigation links remain placeholders. These interactions help explain the intended controls, but they do not form a complete application across the eleven screens.":
"The earlier exported HTML contains markup, styling configuration, sample records and limited browser interactions. Controls expand detail panels, show an alert when a candidate changes, simulate approval or cancellation, demonstrate tampered evidence and reset local screen state. The newer Figma prototype adds linked navigation and state presentations across six module-oriented flows. These interactions explain the intended controls, but neither prototype generation forms a connected application or establishes backend behavior.",

"Implementation will begin by converting the selected layouts into shared React and TypeScript components and agreeing the API contracts. The services can then establish one complete purchase path against mock data. Each component needs deterministic behavior before the flow is integrated. The explicit approval step and retry controls must remain intact as local simulations are replaced with service calls.":
"Implementation will begin by translating the current Figma application shell and approved screen states into shared React and TypeScript components while agreeing the API contracts. The services can then establish one complete purchase path against mock data. Each component needs deterministic behavior before the flow is integrated. Explicit approval, payment-pending, rejection and retry states must remain intact as prototype interactions are replaced with authoritative service responses.",

"The screens make Wallet approval visible and provide Bank decisions and Audit information for reviewing the proposed journey. They also include rejection states and administrative controls across the five component areas. This coverage supports design review, although no usability study or accessibility test has been completed.":
"The newer design improves consistency through shared navigation, a collapsible sidebar, clearer approval and payment-pending states, separate technical inspection, visible rejection outcomes, and one consolidated administration flow. These changes make the normal and negative journeys easier to review across the five component areas. This remains prototype evidence; no usability study or accessibility test has been completed.",

"Frontend work remains on navigation, keyboard operation, pending and rejected states, role restrictions and readable contrast. Interface terms also need to match the models. A reservation before payment must remain distinguishable from final stock reduction. A repeated payment request must display the stored result or a conflict, rather than appear to execute payment again.":
"Frontend work remains on exporting and checking all current Figma frames, verifying the six flow links, keyboard operation, role restrictions and readable contrast. Interface terms also need to match the models. A reservation before payment must remain distinguishable from final stock reduction, and a repeated payment request must display the stored result or a conflict rather than appear to execute again. The resulting React views must obtain these states from the responsible services.",

"The available implementation evidence is an HTML prototype using sample data and local simulations. It shows how the proposed journey and component boundaries may be presented to users. Backend processing and integration remain incomplete. Chapter 7 discusses progress and the evaluation needed once those services are runnable.":
"The interface evidence comprises eleven earlier HTML and Google Stitch screens with local simulations and a newer Figma design documented as fifteen active core screens across six module-oriented flows. Together they show how the proposed journey and component boundaries may be presented. They do not establish backend processing, persistence or integration. Chapter 7 discusses progress and the evaluation needed once the services are runnable.",

"The proposal, protocol review, requirements and component models provide evidence of work toward O1 and O2. The eleven interface screens help explain the shopper journey. O3 is currently represented by design and interface prototyping; persistent backend behavior and integrated services have not been demonstrated. O4 has an evaluation plan rather than measured results. Report preparation and contribution documentation continue under O5.":
"The proposal, protocol review, requirements and component models provide evidence of work toward O1 and O2. Eleven earlier HTML and Google Stitch screens and the newer fifteen-screen Figma design explain the shopper journey and six module-oriented flows. O3 is currently represented by design and interface prototyping; persistent backend behavior and integrated services have not been demonstrated. O4 has an evaluation plan rather than measured results. Report preparation and contribution documentation continue under O5.",

"Table 7.1 separates the artifacts currently available from the evidence still needed. This distinction matters because a displayed receipt, verification status or latency value can look like an execution result even when it is only sample content.":
"Table 7.1 separates the artefacts currently available from the evidence still needed. It treats the earlier HTML and Google Stitch screens and the current Figma design as interface evidence, not implementation evidence. This distinction matters because a displayed receipt, verification status or latency value can look like an execution result even when it is only sample content.",

"The UML describes intended behavior and does not prove runtime security. Physical schema choices, signing roles and versioned payloads need further agreement and implementation review. Local copies cannot establish consistency with online diagram revisions that were not inspected. Performance, security, accessibility and usability have not yet been measured, so no achieved result is claimed for these areas.":
"The UML and Figma prototypes describe intended behavior and do not prove runtime security or completed integration. Physical schema choices, signing roles and versioned payloads need further agreement and implementation review. Local copies cannot establish consistency with online revisions that were not inspected. Performance, security, accessibility and usability have not yet been measured, so no achieved result is claimed for these areas.",

"The immediate development task is to agree component contracts and implement a minimal approved-purchase path with shared mock data. Later iterations will add rejection, replay and key-conflict cases, correlated audit events and scenario reset. Frontend views then need authoritative service responses, automated regression checks and a reproducible deployment. These steps will make it possible to evaluate the controls rather than infer them from the prototype.":
"The immediate development task is to agree component contracts, translate the current Figma application shell into shared React components, and implement a minimal approved-purchase path with shared mock data. Later iterations will add rejection, replay and key-conflict cases, correlated audit events and authorized scenario reset. All fifteen active screen states then need authoritative service responses, automated regression checks and a reproducible deployment. Fresh Figma exports and a verified six-flow click-through are also needed for the final UI record.",

"At the interim stage, AgentPay Nexus has a requirements and design baseline supported by eleven interface prototypes. The next stage must implement and integrate the services, then evaluate them with reproducible evidence. Explicit consent, safe rejection and one-time processing remain the main behaviors that the working application must demonstrate.":
"At the interim stage, AgentPay Nexus has a requirements and design baseline supported by eleven earlier HTML and Google Stitch screens and a newer Figma design with fifteen active core screens in six module-oriented flows. The next stage must implement and integrate the services, then evaluate them with reproducible evidence. Explicit consent, safe rejection and one-time processing remain the main behaviors that the working application must demonstrate.",

"Table 6.1: Interface prototype coverage": "Table 6.1: Earlier and current interface prototype coverage",
"Prepared screens": "Earlier HTML and Google Stitch evidence",
"Design purpose": "Current Figma design coverage",
"Capture constraints, compare products and hand off checkout.": "Shopping module flow with request, product and Activity views in the shared shell.",
"Show catalogue, checkout terms, stock and completion states.": "Merchant module flow with inventory, orders and Storefront views; clearer reservation states.",
"Show exact approval terms, evidence and verification states.": "Wallet module flow with revised approval, payment-pending and evidence views.",
"Explain account checks, payment decisions and duplicate handling.": "Bank module flow with authorization, account, receipt, decline and replay previews.",
"Inspect correlated events, service status and failures.": "Audit module flow with end-to-end trace, health and rejection views.",
"Illustrate authorized reset and scenario setup.": "Consolidated administration flow with fixtures A-F and guarded reset and status controls.",

"Eleven HTML screens and sample states available.": "Eleven earlier HTML and Google Stitch screens plus a current Figma design with six module flows and fifteen active core screens.",
"Connected navigation, accessibility and user feedback.": "Fresh current Figma exports, verified prototype links, connected React views, accessibility checks and user feedback.",

"Figure D.1 presents the Shopper workspace. The workspace illustrates request capture, candidate selection and a checkout handoff. The selected offer is still awaiting trusted Wallet approval; the displayed summary is not a completed payment. Related requirements: FR-02, FR-03, FR-04, FR-07.":
"Figure D.1 is an earlier Google Stitch and HTML mockup retained from the eleven-screen prototype. It shows request capture, candidate selection and checkout handoff. The current Figma Shopping flow uses the shared collapsible application shell; a fresh current frame export is still required. Related requirements: FR-02, FR-03, FR-04, FR-07.",
"Figure D.2 presents the activity and intent view. The activity view retains sample intent constraints and shows progress through the shopping journey. Its statuses and history are illustrative records rather than persisted application events. Related requirements: FR-02, FR-03.":
"Figure D.2 is an earlier Google Stitch and HTML mockup of the activity and intent view. It retains sample constraints and journey progress. The current Figma design keeps this function within the Shopping module flow, but its statuses remain illustrative until produced by integrated services. Related requirements: FR-02, FR-03.",
"Figure D.3 presents the storefront and active cart. The storefront presents catalogue candidates, stock states and an expiring cart. A reservation is distinct from a final order or stock reduction. Related requirements: FR-04, FR-05, FR-06.":
"Figure D.3 is an earlier Google Stitch and HTML mockup of the Merchant storefront and active cart. It presents catalogue candidates, stock states and an expiring cart. The current Figma Merchant flow continues to distinguish reservation from final order completion. Related requirements: FR-04, FR-05, FR-06.",
"Figure D.4 presents Merchant administration. The administration view illustrates inventory, reserved checkout and completed-order states. Changed-price controls are demonstration simulations, not evidence of an implemented inventory API. Related requirements: FR-05, FR-06, FR-13, FR-17.":
"Figure D.4 is an earlier Google Stitch and HTML mockup of Merchant inventory and order administration. It illustrates inventory, reserved checkout and completed-order states. The current Figma design revises this module, while changed-price controls remain demonstration previews rather than evidence of an inventory API. Related requirements: FR-05, FR-06, FR-13, FR-17.",
"Figure D.5 presents trusted Wallet review. The shopper reviews exact merchant and payment terms before approval. Approval simulations must ultimately connect to records and verification that preserve the finalized mandate timing. Related requirements: FR-07, FR-08, FR-09.":
"Figure D.5 is an earlier Google Stitch and HTML mockup of trusted Wallet review. The current Figma flow clarifies exact-term approval and the later payment-pending state. Approval remains a prototype interaction until connected to authoritative records and verification. Related requirements: FR-07, FR-08, FR-09.",
"Figure D.6 presents the mandate and verification view. The evidence view illustrates linked mandates and verification states. Pre-approval merchant evidence must remain distinct from an approved CheckoutMandate; cryptographic verification is not established by a displayed status. Related requirements: FR-08, FR-09, FR-10.":
"Figure D.6 is an earlier Google Stitch and HTML mockup of the Wallet mandate and verification view. The current Figma Wallet flow retains evidence inspection, but pre-approval merchant evidence remains distinct from an approved CheckoutMandate. A displayed status does not establish cryptographic verification. Related requirements: FR-08, FR-09, FR-10.",
"Figure D.7 presents mock account and receipt information. The account view illustrates balances, limits, receipts and payment decisions using mock data. These displayed outcomes are not measured execution results. Related requirements: FR-11, FR-12.":
"Figure D.7 is an earlier Google Stitch and HTML mockup of mock accounts and digital receipts. The current Figma Bank flow retains account and receipt views using sample balances, limits and outcomes. These displays are not measured execution results. Related requirements: FR-11, FR-12.",
"Figure D.8 presents authorization and replay information. The view illustrates account checks and replay defense. The implementation must distinguish a decision record from an approved ledger mutation and must never create a second debit for a matching replay. Related requirements: FR-11, FR-12, FR-16; NFR-05.":
"Figure D.8 is an earlier Google Stitch and HTML mockup of authorization, ledger and replay information. The current Figma Bank flow adds revised decision and failure previews. Implementation must still distinguish a decision from a ledger mutation and prevent a second debit for a matching replay. Related requirements: FR-11, FR-12, FR-16; NFR-05.",
"Figure D.9 presents the audit timeline. The timeline illustrates a trace spanning shopping, approval, payment and order states. Actual audit events must carry explicit outcomes and must be validated by the Audit service. Related requirements: FR-14, FR-15.":
"Figure D.9 is an earlier Google Stitch and HTML mockup of the audit timeline. The current Figma Audit flow retains an end-to-end trace across shopping, approval, payment and order states. Actual events must carry explicit outcomes and be validated by the Audit service. Related requirements: FR-14, FR-15.",
"Figure D.10 presents health and rejection information. The view illustrates service status and rejected attempts. Displayed service timings and healthy indicators are sample telemetry, not performance or availability measurements. Related requirements: FR-14, FR-15, FR-16.":
"Figure D.10 is an earlier Google Stitch and HTML mockup of health and rejection information. The current Figma Audit flow revises negative-case previews and service-status presentation. Displayed timings and health indicators remain sample telemetry, not performance or availability measurements. Related requirements: FR-14, FR-15, FR-16.",
"Figure D.11 presents administrative demonstration controls. The scenario screen illustrates reset and failure presets for an authorized team role. Placement in Audit navigation does not give the Audit service ownership of all domain resets. Related requirements: FR-01, FR-17.":
"Figure D.11 is an earlier Google Stitch and HTML mockup of administrative demonstration controls. The current Figma design consolidates shared administration around fixtures A-F, guarded reset and status inspection. These are design previews, and their navigation location does not transfer domain-reset ownership to Audit. Related requirements: FR-01, FR-17.",

"Figure D.1: Shopper workspace prototype and enlarged detail": "Figure D.1: Earlier Shopper workspace mockup and enlarged detail",
"Figure D.2: Shopping activity and intent guardrails prototype and enlarged detail": "Figure D.2: Earlier Shopping activity and intent mockup and enlarged detail",
"Figure D.3: Merchant storefront and active cart prototype and enlarged detail": "Figure D.3: Earlier Merchant storefront and active cart mockup and enlarged detail",
"Figure D.4: Merchant inventory and order administration prototype and enlarged detail": "Figure D.4: Earlier Merchant inventory and orders mockup and enlarged detail",
"Figure D.5: Wallet trusted purchase review prototype and enlarged detail": "Figure D.5: Earlier Wallet trusted review mockup and enlarged detail",
"Figure D.6: Wallet mandate vault and verifier prototype and enlarged detail": "Figure D.6: Earlier Wallet mandate and verifier mockup and enlarged detail",
"Figure D.7: Mock Bank account and digital receipts prototype and enlarged detail": "Figure D.7: Earlier Mock Bank accounts and receipts mockup and enlarged detail",
"Figure D.8: Mock Bank authorization and ledger prototype and enlarged detail": "Figure D.8: Earlier Mock Bank authorization and ledger mockup and enlarged detail",
"Figure D.9: Audit trace timeline prototype and enlarged detail": "Figure D.9: Earlier Audit trace timeline mockup and enlarged detail",
"Figure D.10: Audit health and failure rejections prototype and enlarged detail": "Figure D.10: Earlier Audit health and rejection mockup and enlarged detail",
"Figure D.11: Shared administrative demo controls prototype and enlarged detail": "Figure D.11: Earlier shared administration controls mockup and enlarged detail",
}

with ZipFile(src, 'r') as zin:
    document_xml = zin.read('word/document.xml')
    root = etree.fromstring(document_xml)
    ns = {'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
    counts = {k:0 for k in R}
    for t in root.xpath('.//w:t', namespaces=ns):
        if t.text in R:
            counts[t.text] += 1
            t.text = R[t.text]
    missing = [k for k,v in counts.items() if v == 0]
    if missing:
        raise RuntimeError('Missing replacement targets: ' + json.dumps(missing, ensure_ascii=False, indent=2))

    # Preserve the established TOC/List formatting and update only cached page
    # numbers. The focused text changes add one page during Chapters 4-6 and a
    # second page from late Chapter 6 onward.
    shifted_pages = 0
    for p in root.xpath('.//w:body//w:p', namespaces=ns):
        full = ''.join(p.xpath('.//w:t/text()', namespaces=ns))
        style = p.xpath('./w:pPr/w:pStyle/@w:val', namespaces=ns)
        if style == ['Heading1'] and full.startswith('Chapter 1'):
            break
        nodes = p.xpath('.//w:t', namespaces=ns)
        if len(nodes) >= 2 and (nodes[-1].text or '').isdigit():
            old = int(nodes[-1].text)
            delta = 0 if old <= 9 else (1 if old <= 20 else 2)
            if delta:
                nodes[-1].text = str(old + delta)
                shifted_pages += 1
    new_xml = etree.tostring(root, xml_declaration=True, encoding='UTF-8', standalone='yes')
    with ZipFile(dst, 'w', ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = new_xml if item.filename == 'word/document.xml' else zin.read(item.filename)
            zout.writestr(item, data)

print('OUTPUT', dst)
print('SOURCE_SHA256', hashlib.sha256(src.read_bytes()).hexdigest())
print('OUTPUT_SHA256', hashlib.sha256(dst.read_bytes()).hexdigest())
print('REPLACEMENTS', sum(counts.values()), 'TARGETS', len(counts))
print('FRONTMATTER_PAGE_NUMBERS_SHIFTED', shifted_pages)
for k,v in counts.items():
    if v != 1:
        print('COUNT',v,k[:100])
