"""Edit the latest report in place within a NEW copy; retain its document structure.

No report builder is invoked. Paragraph indices refer to the frozen source copy;
each edit is logged with the complete before/after text. Checkpoints are internal.
"""
from pathlib import Path
from copy import deepcopy
import hashlib, json, re, shutil, zipfile
from collections import Counter
from docx import Document
from docx.shared import Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT/'output/AgentPay_Nexus_Interim_Report_Individual_UML'
OUT = ROOT/'output/AgentPay_Nexus_Interim_Report_Academic_Revision'
QA = ROOT/'tmp/interim_academic_revision'
NAME = 'AgentPay_Nexus_Interim_Report_Revised'
assert not OUT.exists(), 'Never overwrite an existing revision.'
QA.mkdir(parents=True, exist_ok=True)
(QA/'checkpoints').mkdir(exist_ok=True)
OUT.mkdir()
sources = list(BASE.iterdir()) + list((ROOT/'output/AgentPay_Nexus_Final_UML_Corrected').rglob('*'))
sources += [Path(r'C:/Users/USER/Desktop/Guidelines to Prepare the Interim Report.pdf'), Path(r'C:/Users/USER/Desktop/30_AgentOps_Final Proposal.pdf'), Path(r'C:/Users/USER/Downloads/UI wireframes.zip'),Path(r'C:/Users/USER/Downloads/video slides.zip'),Path(r'C:/Users/USER/Downloads/captions.txt'),Path(r'C:/Users/USER/Downloads/captions (1).txt')]
hashes = {str(p.resolve()):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources if p.is_file()}
(QA/'source_hashes.json').write_text(json.dumps(hashes,indent=2),encoding='utf-8')
src = BASE/'AgentPay_Nexus_Interim_Report.docx'
dest = OUT/(NAME+'.docx')
shutil.copy2(src,dest)
for name in ['UML_Insertion_Guide.json','UML_Insertion_Guide.md']:
    shutil.copy2(BASE/name,OUT/name)
doc = Document(dest)
original = Document(src)
paras = doc.paragraphs
assert len(paras)==587 and len(doc.tables)==36 and len(doc.inline_shapes)==22
log=[]

def replace(i,text,stage):
    p=paras[i]
    assert not p._p.xpath('.//w:fldChar | .//w:drawing'), (i,'Do not erase fields or figures')
    old=p.text
    assert old and text and old!=text,i
    # Retain paragraph and first-run formatting; remove only its text runs.
    rp=deepcopy(p.runs[0]._r.rPr) if p.runs and p.runs[0]._r.rPr is not None else None
    p.clear()
    r=p.add_run(text)
    if rp is not None:r._r.insert(0,rp)
    log.append({'stage':stage,'source_paragraph':i,'before':old,'after':text})

def verify_checkpoint(stage):
    assert len(doc.paragraphs)==len(original.paragraphs)
    assert len(doc.tables)==len(original.tables)
    assert len(doc.inline_shapes)==len(original.inline_shapes)
    for old,new in zip(original.tables,doc.tables):
        assert old._tbl.xml==new._tbl.xml, 'Tables must remain intact before citation pass'
    # All nonempty source paragraphs still have content; no section is dropped.
    assert all(not a.text or b.text for a,b in zip(original.paragraphs,doc.paragraphs))
    doc.save(dest)
    shutil.copy2(dest,QA/'checkpoints'/f'{stage}.docx')
    print(stage,'saved;',sum(x['stage']==stage for x in log),'paragraph edits')

stages = {
'01_Abstract': {
29: 'A shopping request does not by itself authorize an exact payment. AgentPay Nexus addresses this gap through a proposed purchase journey in which the shopper reviews the checkout, gives explicit approval and receives a traceable payment outcome. The project uses simulated identities, products, credentials and funds to examine how purchase intent, consent and payment evidence can remain consistent across services.',
30: 'The design divides responsibility among a Conversational Shopping Agent, Merchant and Cart service, Secure Wallet, Mock Bank, and Audit and Monitoring service. It specifies how the shopper supplies a request and constraints, how the Merchant prepares checkout evidence, and how the Wallet presents the exact terms for approval. Bank verification and order completion are defined as separate responsibilities. The retry design distinguishes a matching request, which receives its recorded outcome, from conflicting reuse, which is rejected without another payment or order completion.',
31: 'The interim work consists of a requirements specification, allocated component responsibilities, Unified Modeling Language diagrams and eleven interface prototypes with supporting browser-based markup. The prototypes illustrate product discovery, approval, evidence inspection, payment decisions, audit traces and administrative demonstration controls. Their sample records and local interactions make the proposed journey available for design review. They demonstrate interface behavior rather than persistent payment processing or integrated backend services. The analysis and design identify the consent, verification and retry controls that the application is intended to preserve.'
},
'02_Chapter_1': {
173: 'AgentOps, Group 30, is developing AgentPay Nexus as a Level 2 software project at the Faculty of Information Technology, University of Moratuwa, with WSO2 as the industry mentor organization. The proposed reference application takes a shopper from a purchase request to a simulated payment outcome. Before payment, the shopper must review the exact checkout through a trusted Wallet interface. The final proposal defines the scope, objectives and component ownership [3].',
175: 'A conversation can help a shopper find a product, but a request such as finding a headset within a budget leaves important transaction details undecided. The shopper still needs to check the merchant, item, quantity, price, expiry and final payment amount. The design therefore needs a clear approval step at which these exact terms are visible and the shopper can accept or reject them.',
176: 'The Agentic Payment Protocol (AP2) links checkout and payment authorization through verifiable evidence. Agent2Agent (A2A) and the Model Context Protocol (MCP) address communication and tool access [1, 6, 7]. These different responsibilities inform the project design: the conversation can assist with selection, while deterministic services retain control over authorization. AgentPay Nexus examines this arrangement with mock funds in a controlled academic setting.',
178: 'The main problem is to keep the original request, approved checkout and payment execution consistent across components owned by different team members. Checkout terms may change, evidence may expire or be altered, an account may have insufficient funds, and requests may arrive more than once. Each case needs a defined response. The shopper should understand why a purchase stopped, and the team should be able to follow the same outcome through related audit events.',
188: 'In the proposed journey, the shopper uses the Shopping Agent and Merchant catalogue to select a purchase, then moves to the Wallet to review it. The Bank checks the payment request and simulated account. The Merchant completes the order only after validating a successful result. All five components emit audit events. The proposed implementation combines a typed web frontend, Python services and transactional storage, with Choreo as the primary deployment target and Docker Compose as the fallback.',
189: 'The work completed so far consists of the requirements, design models and interface prototypes. The HTML prototypes contain sample states and some local interactions. They do not yet form an integrated application built with the selected stack. The report therefore describes design and prototype work separately from the backend, database, integration and testing work that remains.',
191: 'Chapter 2 reviews related approaches, and Chapter 3 explains the selected technologies and development method. Chapter 4 follows the proposed purchase journey. Chapter 5 relates the requirements to component responsibilities and the individual design models. Chapter 6 examines the interface prototypes and their implementation limits. Chapter 7 discusses progress and the remaining work. Appendices A to E contain individual contribution statements, requirements and user stories, diagram spaces, interface figures and the evaluation plan.',
193: 'AgentPay Nexus addresses approval and traceability in a simulated purchase involving several services. The interim requirements, models and prototypes describe the intended behavior, while integrated execution remains to be developed. Chapter 2 reviews the payment and communication approaches used to inform these decisions.'
},
'03_Chapter_2': {
196: 'A purchase involves several distinct tasks: finding products, exchanging information, obtaining consent, processing payment and explaining the result. This review considers how existing approaches address these tasks and where they are relevant to AgentPay Nexus. Their different purposes are important when deciding which responsibilities belong in each project component.',
198: 'Version 0.2 of the Agentic Payment Protocol defines participant roles, checkout and payment mandates, receipts and verification responsibilities [6]. It distinguishes a trusted consent surface and requires deterministic verification and processing. This is relevant to the project because payment authority must remain tied to the checkout the shopper approved. Catalogue behavior, account simulation, persistence and monitoring still need to be designed and implemented within the application.',
199: 'OpenAI describes the Agentic Commerce Protocol as a way for agents and merchants to exchange purchase information, with the merchant handling the order and payment [9]. This division helps explain why conversational assistance should not take over merchant responsibilities. AgentPay Nexus uses a separate Mock Bank and Audit service to expose payment verification and outcomes for academic review, within a simulated purchase environment.',
200: 'The x402 specification concerns payment for access to resources [14]. It is useful when considering verification and replay controls, but its resource-payment setting differs from the retail checkout selected for this project. AgentPay Nexus focuses on reviewing an exact purchase before payment. Cryptocurrency settlement and a facilitator service are outside the baseline scope.',
202: 'Agent2Agent defines communication and task-management mechanisms between agents [1]. The Model Context Protocol defines how model-based applications access contextual information and tools [7]. These are proposed integration options for AgentPay Nexus, where the Shopping Agent needs bounded access to other services. They do not replace the Wallet approval step, Bank balance checks or constraints on transaction state.',
204: 'Table 2.1 compares the purposes of these approaches and explains their relevance to the project. This is a qualitative comparison of the cited specifications and documentation. No benchmark of their production systems has been conducted, and the comparison does not establish that those systems lack a capability.',
207: 'AgentPay Nexus aims to bring purchase review, mock payment and correlated audit information into one five-component reference application. An evaluator should be able to follow a request from the conversation to approval and receipt, or identify the rejection that stopped it. The current models and prototypes describe this integration goal; the integrated application has not yet demonstrated it. The project does not propose a new payment protocol.',
208: 'The reviewed approaches also help define the boundary between assistance and authority. The Shopping Agent can interpret a request and recommend a product, but a recommendation cannot serve as payment approval. In the proposed design, the Wallet remains the trusted review surface. Deterministic services check stock, evidence, balances and permitted state changes.',
210: 'The review separates payment evidence, agent communication and merchant checkout responsibilities. These distinctions support the project decisions on explicit consent and component ownership. Chapter 3 explains the technologies selected to implement those responsibilities.'
},
'04_Chapter_3': {
213: 'The application needs to coordinate five components while checking evidence and updating shared state consistently. The technologies below are the implementation choices recorded in the proposal. The current HTML screens provide a prototype reference for this work; they do not show that the selected frontend, services and database have already been integrated.',
215: 'React provides reusable interface components, while TypeScript adds static typing [8, 12]. Both fit recurring elements in AgentPay Nexus, including checkout summaries, payment states and audit records. Shared components should help the five interfaces present these states consistently. Tailwind CSS is the selected styling approach, and the existing prototype layouts provide the initial visual reference.',
216: 'Discovery, approval and payment do not necessarily finish at the same time, so the interface needs to show progress as service states change. The proposal selects WebSockets and, where appropriate, server-sent events for these updates. These mechanisms remain planned. Once integrated, a progress indicator must reflect the responsible service rather than assume success after a local button click.',
218: 'FastAPI supports typed requests and OpenAPI documentation for Python services [5], and Pydantic supplies typed data validation [11]. These facilities suit the planned versioned request and response models. They check data structure, but service logic must still verify signatures, unchanged checkout terms and sufficient funds. A request that fits the schema is not automatically authorized.',
219: 'PostgreSQL is selected for transactional application data. Its transaction isolation facilities are relevant when requests compete to update a balance or inventory [10]. AgentPay Nexus needs atomic state changes and suitable uniqueness constraints, particularly for payment retries. The physical schema, ownership of keys and transaction boundaries still need to be agreed. The entity relationship models describe conceptual data rather than an existing database.',
221: 'AP2 provides the payment-evidence reference. A2A and MCP are proposed for agent communication and controlled tool access [1, 6, 7]. Protocol and schema versions must be pinned before implementation; a protocol name in a diagram does not identify an installed dependency. Deterministic exchanges can use REST and JSON where an agent protocol is unnecessary.',
222: 'The proposed security controls use OpenID Connect, OAuth 2.0, role restrictions and signed evidence. Mock participants still need permission checks for protected functions. Before requesting approval, the Wallet must display the merchant, item, amount, expiry and constraints. If those terms change, the shopper must review them again. Secrets and complete credentials must stay out of source control and audit logs.',
224: 'WSO2 Choreo is the proposed primary deployment environment, subject to the access and tools available through the industry mentor. Its product brief describes deployment, delivery pipelines and observability [13]. These capabilities are relevant to operating the five services and inspecting their behavior. Deployment has not been completed at this stage.',
225: 'Docker Compose defines and runs multi-container applications [4]. It is the selected mechanism for local integration and fallback operation. Each component owner is expected to provide a container definition, health endpoint and audit integration. A shared trace identifier will connect service events to the same purchase journey.',
227: 'The proposal adopts iterative development so that interfaces and trust boundaries can be reviewed as the components are connected. The Agile principles support frequent delivery and adaptation [2]. For AgentPay Nexus, the intended sequence is to establish a valid purchase path, then add rejection and retry cases. This describes the planned method; it does not establish that sprints or a Scrum process have already been completed.',
228: 'Git, issue tracking and reviews will record component ownership and changes. Owners are responsible for service logic, interfaces, data design, tests and documentation, while integration remains shared work. Approval evidence, payment results, trace identifiers and retries require particular attention during contract review. A simulated frontend interaction must remain distinguishable from a backend control that has been implemented and tested.',
232: 'The selected technologies support typed interfaces, explicit validation and transactional state changes. The development plan starts with agreed contracts and adds behavior through successive integration steps. Chapter 4 follows the purchase journey to explain how these choices fit together.'
},
'05_Chapter_4': {
235: 'The proposed purchase journey gives recommendation, approval and payment execution to different components. It also defines the outcomes of rejection and repeated requests. This chapter follows the intended behavior from the shopper request to the result; an integrated service demonstration has not yet been completed.',
237: 'The shopper supplies a natural-language request, budget and other constraints, selects a product, and accepts or rejects the exact terms in the Wallet. Merchant users manage the catalogue and inventory. Bank users inspect mock accounts and payment decisions, while Audit users inspect traces and failures. Authorized team members prepare demonstration scenarios and inspect service status within the permissions of their roles.',
240: 'The Shopping Agent records the request and constraints, queries the Merchant service and presents candidate products. Before checkout, the Merchant checks current price and stock and prepares an expiring snapshot with merchant-signed evidence. That evidence describes the offer. It does not establish that the shopper has approved the purchase.',
241: 'The Wallet displays the exact terms and records an explicit decision. Approval must remain bound to those unchanged terms before payment evidence is generated. The local models allocate creation and Merchant signing of the approved CheckoutMandate after approval, followed by Wallet verification and PaymentMandate generation. AP2 version 0.2 distinguishes merchant-signed checkout data from user-signed mandates [6]. The local signing allocation therefore needs reconciliation with the pinned protocol; this report does not treat it as confirmed protocol conformance.',
242: 'The Mock Bank verifies the payment evidence and classifies the idempotency key. A new request proceeds to account-status, balance and limit checks. Successful authorization records one decision, debit, ledger entry and receipt. The Merchant then validates the result and its checkout binding before completing the order and changing inventory. Each component emits an audit event that records its outcome.',
244: 'Rejected approval, expired evidence or changed terms must stop payment processing and return a clear result. Changed checkout terms require another Wallet review. Even valid evidence can lead to a decline if the account is restricted, has insufficient funds or exceeds a limit. These unsuccessful outcomes must be returned and audited, just as success is.',
245: 'The Bank compares both the idempotency key and request data. A repeated key with matching data returns the stored outcome without executing payment again. The same key with conflicting data is rejected. A new key follows normal account checks and authorization. These outcomes are alternatives. The Bank Use Case model therefore represents them conditionally instead of requiring every repeated request to return a prior result.',
246: 'The Merchant also needs protection against repeated delivery of a successful payment result. Once the order is complete, another delivery must return the existing completion without reducing inventory again. Bank protection against a second debit cannot by itself enforce this Merchant rule. A replayed outcome may be pending, declined or successful and must be displayed with its recorded meaning.',
248: 'FR-17 permits authorized team members to reset mock data, inspect service status and prepare reproducible scenarios. The prototype places these controls within Audit Console navigation. This interface location does not make Audit responsible for every service reset. State-changing actions must be authorized and coordinated with the component that owns the affected data.',
249: 'Source components submit structured events to Audit. Audit checks the required fields and persists valid records; components do not invoke its database directly. Events contain actor, action, time, trace, an explicit outcome and a transaction identifier where one has been allocated. The dashboard is intended to explain rejected attempts as well as successful journeys.',
251: 'The purchase design requires explicit approval, evidence bound to the checkout, one-time execution and visible rejection outcomes. Each component retains responsibility for its own state. Chapter 5 connects these rules to the requirements and the prepared models.'
},
'06_Chapter_5': {
254: 'The design assigns responsibilities to five components and identifies the interfaces between them. Requirement identifiers are retained from the proposal so that the design can be traced to its source. Appendix B contains the requirements and user stories. Appendix C preserves spaces for the 25 individual draw.io diagrams, grouped by member and component.',
256: 'The 17 functional requirements cover identity, discovery, checkout, approval, evidence, payments, orders, audit and administration. The 13 non-functional requirements cover security, deterministic controls, auditability, performance, idempotency, integrity, recovery, usability, maintainability, portability, interoperability, privacy and observability [3]. They define what the completed application must satisfy. Their inclusion in the report does not mean that the targets have already been achieved.',
260: 'The Shopping Agent coordinates the purchase request and obtains Merchant product information. The Merchant owns checkout terms and order state. The Wallet provides trusted review and prepares payment evidence, while the Bank owns simulated authorization. Audit receives events from every component, including its own operational events. Trace and transaction identifiers link these exchanges without transferring ownership of the underlying service state.',
263: 'The Shopping Agent captures the request, retains intent and constraints, obtains Merchant product information and streams progress. It hands the selected checkout and merchant evidence to the Wallet for review. It cannot approve on the shopper\'s behalf or override a deterministic rejection. Its data concerns sessions, messages, intent and orchestration state; authoritative account balances belong to the Bank.',
265: 'The Merchant manages products, prices, availability, cart selection, checkout snapshots and completed orders. It checks price and stock before creating or approving checkout and binds the approved evidence to exact terms. A received payment result must be validated before the order is completed. Repeated success must not cause another stock reduction. The Use Case model represents Wallet and Mock Bank as separate participating systems.',
267: 'The Wallet provides trusted purchase review and mock credential selection. It records an explicit approval or rejection, verifies merchant evidence and prepares payment evidence only for a valid approved checkout. Its conceptual data model displays a shared MANDATE parent, checkout and payment subtypes, and signatures that refer to the parent. The physical tables and proposed approval foreign key still require team agreement. These relationships do not establish a deployed schema.',
269: 'The Mock Bank verifies evidence and checks mock accounts before recording payment decisions. It also owns idempotency, approved ledger changes and receipts. Atomic key claiming and request comparison distinguish new requests from matching replays and conflicting reuse. The Activity and Sequence models return and audit rejection and decline outcomes as well as success. Repeated requests must not create another ledger entry, and Merchant must separately prevent another order completion.',
271: 'Audit accepts service events, checks required information and appends valid records for search and timeline reconstruction. The AuditEvent class includes an explicit outcome attribute. Health monitoring and dashboard functions do not give Audit authority to change Bank balances or Merchant inventory. Administrative resets must respect the permissions and state ownership of the affected components.',
273: 'Use Case diagrams show the responsibilities of each component and its participating actors. An include relationship points to mandatory included behavior. A guarded extend relationship points to the base use case that it conditionally extends. The Bank model separates new-key processing, matching replay and conflicting reuse. The Merchant model retains order completion after validated success. Repeating a drawing of the same named actor does not create a new identity.',
274: 'Activity diagrams show decisions and outcomes within a process, while Sequence diagrams show messages and alternative interactions between participants. Class diagrams describe proposed domain concepts and relationships. Entity relationship diagrams describe conceptual data and cardinalities. Their helper operations and schema attributes are design candidates. They should not be read as confirmed API endpoints or implemented database structures.',
277: 'Discovery, checkout, approval, payment and audit exchanges need consistent identifiers and binding to the same checkout terms. Pending and rejected outcomes must remain explicit in payloads and interfaces. The team still needs to agree versioned payloads and error contracts before integrating the services.',
278: 'The data design must prevent approval from being reused for changed terms, reject conflicting key reuse, and prevent repeated debits or order completion. Conceptual multiplicities describe the intended relationships. Runtime enforcement will require database constraints, transactions and integration tests; the diagrams alone cannot establish it.',
280: 'The requirements and component models define who owns each decision and state change. They provide a basis for implementation, with the 25 individual diagram locations retained in Appendix C. Chapter 6 describes how the interface prototypes present the same purchase journey.'
},
'07_Chapter_6': {
283: 'Eleven interface screens with associated HTML have been prepared across the five component areas and shared demonstration controls. They show navigation, the information available to each role and sample outcomes. This provides a view of the intended user journey before service integration. Appendix D contains the monochrome screenshots and enlarged details.',
285: 'Table 6.1 relates the eleven screens to component responsibilities. The source archive also contains two product images and a logo; these are assets rather than additional application screens. The prototypes share a dark theme and navigation by role and component.',
288: 'In the Shopper workspace, a sample request leads to candidate products and a checkout summary. The activity view shows intent constraints and progress. The Merchant storefront presents product availability and the active cart, while its administration view shows reserved stock and order states. A changed-price scenario illustrates why checkout terms need to be checked again before approval.',
289: 'The Wallet review presents item, merchant, amount, expiry and credential choices before approval. Its evidence view shows mandate and verification information. Bank screens illustrate balance and limit checks, a payment decision, receipt and replay protection. Audit screens show the related timeline and rejection causes. The shared administration view provides presets intended for repeatable demonstrations.',
290: 'Some early screen labels need to be read against the corrected design. Merchant-signed evidence before consent is not an approved CheckoutMandate. Labels that imply otherwise need correction when the frontend is implemented. Verification and healthy-service indicators are also illustrative until they are produced by the responsible service. The screens do not resolve the signing-role discrepancy discussed in Section 4.3.',
292: 'The exported HTML contains markup, styling configuration, sample records and limited browser interactions. Controls expand detail panels, show an alert when a candidate changes, simulate approval or cancellation, demonstrate tampered evidence and reset local screen state. Many navigation links remain placeholders. These interactions help explain the intended controls, but they do not form a complete application across the eleven screens.',
293: 'The inspected HTML contains no backend request calls. It therefore provides no evidence of persistent storage, cryptographic verification, account authorization, append-only audit storage or measured service health. Ledger entries and receipts shown on screen are sample records. They cannot be used as proof that a payment was executed. The frontend simulations still need to be connected to authoritative service responses.',
294: 'Implementation will begin by converting the selected layouts into shared React and TypeScript components and agreeing the API contracts. The services can then establish one complete purchase path against mock data. Each component needs deterministic behavior before the flow is integrated. The explicit approval step and retry controls must remain intact as local simulations are replaced with service calls.',
296: 'The screens cover the five component areas and include rejection and administrative states. They make Wallet approval visible and show the Bank and Audit information needed to explain an outcome. This is useful coverage for design review. It does not amount to a completed usability study or accessibility test.',
297: 'Frontend work remains on navigation, keyboard operation, pending and rejected states, role restrictions and readable contrast. Interface terms also need to match the models. A reservation before payment must remain distinguishable from final stock reduction. A repeated payment request must display the stored result or a conflict, rather than appear to execute payment again.',
299: 'The available implementation evidence is an HTML prototype using sample data and local simulations. It shows how the proposed journey and component boundaries may be presented to users. Backend processing and integration remain incomplete. Chapter 7 discusses progress and the evaluation needed once those services are runnable.'
},
'08_Chapter_7': {
302: 'The interim artifacts describe the intended system and provide prototypes of its interfaces. They establish a basis for development, but the controls still need to be demonstrated in an integrated application. This chapter reviews progress against the objectives, identifies unresolved design issues and sets out the remaining development and evaluation work.',
304: 'The proposal, protocol review, requirements and component models provide evidence of work toward O1 and O2. The eleven interface screens help explain the shopper journey. O3 is currently represented by design and interface prototyping; persistent backend behavior and integrated services have not been demonstrated. O4 has an evaluation plan rather than measured results. Report preparation and contribution documentation continue under O5.',
305: 'Table 7.1 separates the artifacts currently available from the evidence still needed. This distinction matters because a displayed receipt, verification status or latency value can look like an execution result even when it is only sample content.',
308: 'The design review identified several boundaries that implementation must preserve. Merchant-signed checkout evidence must remain separate from approved payment authority. The Bank must distinguish new requests, matching replays and conflicting reuse. Audit must validate submitted events before persistence. The local CheckoutMandate signing allocation also remains to be reconciled with AP2 version 0.2, as discussed in Section 4.3. Interface wording must reflect these distinctions.',
309: 'The UML describes intended behavior and does not prove runtime security. Physical schema choices, signing roles and versioned payloads need further agreement and implementation review. Local copies cannot establish consistency with online diagram revisions that were not inspected. Performance, security, accessibility and usability have not yet been measured, so no achieved result is claimed for these areas.',
311: 'Evaluation will start with deterministic unit and contract tests, followed by journeys across the services. An approved purchase must produce evidence of exact-term approval, one payment execution and one completed order. Negative cases will cover altered or expired evidence, invalid signatures, unauthorized access, insufficient funds, key conflicts and repeated result delivery. Appendix E records the initial scenarios and the evidence each execution should retain.',
312: 'The proposal sets three measurable targets: at least 95% of non-language-model API requests within two seconds at 25 concurrent demo users, at least 75% statement coverage for critical backend logic, and fallback restoration within ten minutes. These are acceptance targets, not results. Usability checks will cover understanding the purchase terms, visible consent, keyboard operation and clear errors. All measurements must identify the environment and distinguish model-response latency from deterministic API latency.',
314: 'The immediate development task is to agree component contracts and implement a minimal approved-purchase path with shared mock data. Later iterations will add rejection, replay and key-conflict cases, correlated audit events and scenario reset. Frontend views then need authoritative service responses, automated regression checks and a reproducible deployment. These steps will make it possible to evaluate the controls rather than infer them from the prototype.',
315: 'The proposal places code review in December 2026 and final-report activities in February and March 2027. These dates remain a planning baseline until checked against current Faculty notices. Appendix E records the intended work. A milestone is not treated as completed simply because its proposed date has passed.',
317: 'At the interim stage, AgentPay Nexus has a requirements and design baseline supported by eleven interface prototypes. The next stage must implement and integrate the services, then evaluate them with reproducible evidence. Explicit consent, safe rejection and one-time processing remain the main behaviors that the working application must demonstrate.'
},
'09_Appendices': {
333: "Appendix A\nIndividual's Contribution to the Project",
335: 'My assigned component is the Conversational Shopping Agent. The proposal gives this role responsibility for the chat and progress interface, intent and session records, orchestration, streaming, and integration with Merchant, Wallet and Audit. It begins the purchase journey by recording what the shopper wants. Approval of exact payment terms remains a Wallet responsibility.',
337: 'The component design distinguishes a purchase preference from approval of an exact payment. The Agent hands the checkout to the Wallet instead of carrying out trusted approval itself. This also affects progress reporting: selecting a product or recommending an offer must not be displayed as a completed order. The models keep conversational interpretation separate from the deterministic checks performed by the other services.',
338: 'My remaining responsibilities are to implement the selected frontend components, persist intent and session data, connect Merchant discovery and Wallet handoff, and emit traceable events. Planned tests cover request capture, retained constraints, rejected handoffs and consistent progress updates. These backend integrations and tests have not yet been demonstrated.',
342: 'My assigned component is Merchant and Cart. The proposal allocates catalogue, cart and administration interfaces; search, pricing, inventory and checkout APIs; and order and payment-result validation to this role. Merchant owns the purchase terms and order state. Wallet owns the approval decision, and Bank owns the simulated balance and payment execution.',
344: 'The design needs to keep a merchant offer distinguishable from an approved purchase. Merchant-signed checkout evidence cannot stand in for consent, and changed terms require another review. Repeated result delivery presents a separate risk. After a valid success has completed an order, Merchant must return that existing completion without another inventory reduction. Temporary reservation and final stock change therefore have different meanings in the models.',
345: 'My remaining responsibilities are catalogue and checkout persistence, exact-term revalidation, atomic order completion and integration with Wallet and Bank results. Planned tests cover changed price or stock, expiry, invalid checkout binding and repeated successful results. The database design remains conceptual and needs agreement before migrations are written.',
349: 'My assigned component is Secure Wallet and AP2 Mandates. The proposal allocates the approval interface and records, mandate creation, signing, verification, access control, and integration with Merchant and Bank to this role. The Wallet is the trusted surface where the shopper sees the exact purchase terms and explicitly accepts or rejects them.',
351: 'The Wallet design needs to preserve the same terms from review to payment evidence. Merchant evidence is checked before review, and approval cannot be reused after those terms change. The conceptual schema also displays MANDATE as a shared parent so that signatures and checkout/payment subtypes have meaningful references. The relationships describe the intended authority chain; the precise signing-role allocation still requires agreement with the pinned protocol.',
352: 'My remaining responsibilities are role checks, approval records, versioned evidence formats, signing, verification and Bank integration. Planned checks reject altered or expired evidence, mismatched checkout terms and unauthorized actions. Private keys, credentials and complete tokens must remain outside audit output. Physical schema choices and protocol-role details are not yet confirmed implementation decisions.',
356: 'My assigned component is Audit, Transaction and Monitoring. The proposal allocates the dashboard, event collection, correlation, search, reporting, append-only records and integration with every component to this role. The service is intended to explain successful purchases and rejected attempts through related events and component status information.',
358: 'The design separates event submission from storage. Source services submit events, and Audit checks the required information before appending valid records. AuditEvent includes an outcome attribute so that a timeline can explain success and rejection. Correlation also needs consistent identifiers and redacted details; collecting events must not expose credentials or complete tokens.',
359: 'My remaining responsibilities are event ingestion and validation, append-only persistence, trace search, timeline display and health integration. Planned tests cover missing fields, visible outcomes, cross-component correlation and rejected ingestion. Persistent records, measured service health and an operational dashboard remain implementation work; sample screens do not establish that they already exist.',
363: 'My assigned component is Mock Bank and Payment. The proposal allocates account and payment interfaces, balance and limit checks, authorization, idempotency, ledger records, receipts, and Wallet and Merchant integration. Bank owns simulated payment execution and must retain an authoritative outcome without executing an accepted request twice.',
365: 'Repeated requests need different outcomes depending on their content. A matching key and request returns its stored outcome. The same key with conflicting data is rejected, while a new key proceeds to authorization checks. The corrected Use Case model separates these conditions. Approved execution records one debit and ledger entry; Merchant independently prevents another order completion when a result is delivered again.',
366: 'My remaining responsibilities are atomic key claiming, evidence and account checks, decision persistence, receipts and result delivery. Planned tests must show that a retry cannot add another ledger entry, conflicting reuse is rejected, and unsuccessful outcomes are both returned and audited. The current models describe this behavior, but runtime handling of concurrent requests has not yet been demonstrated.',
370: 'This specification organizes the final proposal baseline [3]. Chapters 1 and 4 describe its users, scope and five-component approach. All assets and payments are simulated. The requirement identifiers keep their proposal meanings, while the acceptance conditions below translate them into criteria for later evaluation. They are not records of passed tests.',
375: 'Table B.2 retains all quality requirements and measurable thresholds from the proposal. These define acceptance expectations for the completed system; no measurement is implied by listing them here.',
378: 'The following user stories express the functional requirements from the perspective of the participant who needs each behavior. Their acceptance conditions will guide demonstrations and automated tests, including relevant rejection paths as well as successful purchases.',
386: 'As a shopper, I want to see progress during discovery, checkout, approval and payment, so that I know whether the journey is waiting, completed or rejected.',
410: 'As a bank operator, I want to validate account status, balance, limits and duplicate identifiers, so that a request is processed safely.',
428: 'As an authorized team member, I want to reset mock data, inspect health and load a known scenario, so that I can reproduce the demonstration.',
431: 'Chapters 4 and 5 define component inputs and outputs at responsibility level. Endpoint paths, migrations, protocol versions, signing algorithms and persistent constraints still need agreement before integration. Helper operations in the UML describe conceptual contracts rather than existing APIs. The baseline is a human-present purchase with explicit review; it includes neither a real bank connection nor live settlement.',
433: 'Figures C.1 to C.25 reserve space for the individual draw.io diagrams. Each member has five locations: Use Case, Entity Relationship, Activity, Sequence and Class. Every individual diagram appears once under its component. Captions and descriptions identify the intended figures. The empty frames still need to be replaced with the final exports before submission.',
434: 'Retain the editable draw.io files for live screen sharing. Exports inserted here must keep labels, guards, arrowheads and cardinalities readable. A wide diagram may need a landscape page rather than reduction to fit a portrait frame. After insertion, update the contents and figure list and export the report again.',
579: 'The final proposal assigns each member a component and an equal planned share of team effort [3]. Table E.1 sets out the remaining activities and their expected evidence. Dates are retained from the proposal baseline pending confirmation against Faculty notices. They do not establish that work has been completed.',
582: 'Table E.2 records proposed test scenarios and expected outcomes. No scenario is reported as passed. An execution should retain its input fixtures, service responses, identifiers, before-and-after state and audit outcomes. Concurrent retries also need testing once persistent processing has been implemented.',
585: 'Performance tests will use the proposal target of 25 concurrent demo users, with at least 95% of non-language-model requests completing within two seconds. Critical backend logic has a target of at least 75% statement coverage, and fallback restoration has a ten-minute target. Measurements require a runnable integrated application and records of the hardware, configuration, datasets, tool versions and observed failures.',
586: 'A usability review should check whether shoppers can identify the merchant, amount and constraints, understand the approval decision, operate keyboard controls and interpret rejection messages. Security and reliability evaluation must include negative and concurrent cases. Screenshots can illustrate an outcome, but responses, assertions and state evidence are needed to establish what the services actually did.'
}
}

# The audit is recorded BEFORE editing, independently of the final checklist.
(QA/'Pre_edit_audit.md').write_text('''# Audit before revision

Source: latest Individual_UML report, 86 physical PDF pages (not the approximate 81 in the request).
Read: all seven chapters, preliminary pages, references and appendices; supplied eleven-page university guidelines; ten-page final proposal; local individual/combined models and existing overall reference copies; prototype HTML and prior evaluation-context records.

Confirmed corrections: remove future work from abstract; fix Appendix A apostrophe; project title 14 pt on cover/title pages; explicitly set inherited heading fonts; alphabetize references and renumber affected citations. Improve compressed sentences and repeated transitions while preserving status and scope.

Unresolved: 25 frames contain no UML images; required top-level system diagram absent following the earlier instruction to retain individual spaces only; five contribution pages do not contain verified personal learning/challenge accounts; signing roles differ between local model allocation and cited AP2 v0.2; no integrated backend or measured tests. No inaccessible Lucidchart revision can be validated. No diagram files will be changed.
''',encoding='utf-8')

for stage,changes in stages.items():
    for i,text in changes.items():replace(i,text,stage)
    verify_checkpoint(stage)

# Project-specific explanations replace the repetitive generic descriptions of slots.
# These describe the existing local models, not embedded diagrams or implemented code.
slot_details = [
 ['request capture, discovery and Wallet handoff; trusted approval remains with Wallet',
  'sessions, messages, intent and orchestration records as conceptual data',
  'request capture, product selection and the handoff for explicit Wallet review',
  'Agent exchanges with Merchant, Wallet and Audit across the proposed purchase journey',
  'proposed Agent classes and their responsibilities for intent and orchestration'],
 ['catalogue, cart and checkout responsibilities with Wallet and Mock Bank as separate actors',
  'products, checkout and order data, with conceptual relationships and ownership',
  'price and stock checks, approval-dependent evidence and valid-result order completion',
  'checkout exchanges and validation of payment results before completing an order once',
  'proposed Merchant concepts for products, checkout, orders and payment-result checks'],
 ['trusted purchase review, explicit approval and payment-evidence responsibilities',
  'the shared MANDATE parent, checkout/payment subtypes and signature references',
  'evidence checks, explicit review and payment evidence only after approved checkout',
  'approval-dependent checkout verification and the subsequent payment-evidence exchange',
  'proposed Wallet, mandate and approval concepts without claiming implemented APIs'],
 ['source event submission, Audit validation and conditional append of valid events',
  'audit events, optional context links and proposed read-only projections',
  'event validation, rejection or append, and authorized timeline inspection',
  'event ingestion and authorized search across Audit, storage and health interfaces',
  'AuditEvent with an explicit outcome attribute and proposed service relationships'],
 ['mandatory evidence and idempotency checks with guarded new, replay and conflict outcomes',
  'accounts, transactions, optional approved ledger entries and success receipts',
  'payment checks and explicit audit and result handling for success, rejection, decline and replay',
  'atomic key classification, alternative decisions and result delivery without repeat execution',
  'proposed Bank, account, PaymentTransaction, idempotency, ledger and receipt concepts']
]
for j in range(25):
    i=436+j*3
    old=paras[i].text
    owner=old.split('. Figure C.')[0]
    text=f'{owner}. Figure C.{j+1} is reserved for the diagram showing {slot_details[j//5][j%5]}. Its concepts support the component responsibilities discussed in Chapter 5.'
    replace(i,text,'10_Diagram_descriptions')
verify_checkpoint('10_Diagram_descriptions')

# Preserve all figures and screenshot descriptions; vary repetitive openings only.
openings = {
512:'Figure D.1 presents the Shopper workspace.',518:'Figure D.2 presents the activity and intent view.',
524:'Figure D.3 presents the storefront and active cart.',530:'Figure D.4 presents Merchant administration.',
536:'Figure D.5 presents trusted Wallet review.',542:'Figure D.6 presents the mandate and verification view.',
548:'Figure D.7 presents mock account and receipt information.',554:'Figure D.8 presents authorization and replay information.',
560:'Figure D.9 presents the audit timeline.',566:'Figure D.10 presents health and rejection information.',
572:'Figure D.11 presents administrative demonstration controls.'}
for i,start in openings.items():
    replace(i,paras[i].text.replace(f'Figure D.{list(openings).index(i)+1} shows the interface prototype.',start),'11_Interface_descriptions')
verify_checkpoint('11_Interface_descriptions')

# Alphabetical order is by the author labels already present in the report.
# First reorder existing entries (no references are discarded), then remap only citations.
ref_original=[p.text for p in paras[319:333]]
order=[1,3,2,4,5,6,8,7,9,10,11,12,13,14]
mapping={old:new for new,old in enumerate(order,1)}
for new,old in enumerate(order,1):
    text=re.sub(r'^\[\d+\]',f'[{new}]',ref_original[old-1])
    if old==6:
        text=text.replace('Accessed 19 October 2026.', 'Repository: https://github.com/google-agentic-commerce/AP2. Accessed 19 October 2026.')
    p=paras[318+new]
    if p.text!=text:replace(318+new,text,'12_References')
for i,p in enumerate(paras):
    if 319<=i<=332:continue
    for r in p.runs:
        if r.text:
            r.text=re.sub(r'\[(\d+(?:,\s*\d+)*)\]',lambda m:'['+', '.join(str(mapping[int(n)]) for n in re.findall(r'\d+',m[1]))+']',r.text)
for t in doc.tables:
    for row in t.rows:
        for c in row.cells:
            for p in c.paragraphs:
                for r in p.runs:
                    r.text=re.sub(r'\[(\d+(?:,\s*\d+)*)\]',lambda m:'['+', '.join(str(mapping[int(n)]) for n in re.findall(r'\d+',m[1]))+']',r.text)

# Keep the existing university template. Explicit values remove reliance on
# heading-style inheritance without altering paragraph spacing or page breaks.
for name,size in [('Normal',12),('Heading 1',18),('Heading 2',12),('Heading 3',12),('Title',14)]:
    s=doc.styles[name];s.font.name='Times New Roman';s.font.size=Pt(size);s.font.color.rgb=RGBColor(0,0,0)
    if name.startswith('Heading') or name=='Title':s.font.bold=True
    rp=s.element.get_or_add_rPr()
    fonts=rp.find(qn('w:rFonts'))
    if fonts is None:fonts=OxmlElement('w:rFonts');rp.insert(0,fonts)
    for attr in ['ascii','hAnsi','eastAsia','cs']:fonts.set(qn('w:'+attr),'Times New Roman')
    for attr in ['asciiTheme','hAnsiTheme','eastAsiaTheme','cstheme']:fonts.attrib.pop(qn('w:'+attr),None)
doc.styles['Normal'].paragraph_format.line_spacing=1.5
for i in [3,15]:
    for r in paras[i].runs:r.font.size=Pt(14)
for i in range(319,333):paras[i].paragraph_format.line_spacing=1.5
doc.save(dest)

def media(path):
    with zipfile.ZipFile(path) as z:return {n:hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if n.startswith('word/media/')}
assert media(src)==media(dest),'Embedded images must remain byte-identical'
check=Document(dest)
assert len(check.inline_shapes)==22 and len(check.tables)==36
assert all(not a.text or b.text for a,b in zip(original.paragraphs,check.paragraphs))
assert sum('Space reserved for draw.io diagram' in ' '.join(c.text for r in t.rows for c in r.cells) for t in check.tables)==25
assert [p._p.xml for p in original.paragraphs if p.style.name=='Caption']==[p._p.xml for p in check.paragraphs if p.style.name=='Caption']
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in hashes.items())
(QA/'paragraph_revisions.json').write_text(json.dumps(log,ensure_ascii=False,indent=2),encoding='utf-8')
(QA/'citation_mapping.json').write_text(json.dumps(mapping,indent=2),encoding='utf-8')
print('Saved new editable copy:',dest)
print('Source PDF pages:',len(PdfReader(BASE/'AgentPay_Nexus_Interim_Report.pdf').pages))
print('Paragraph revisions:',len(log),'images:',len(check.inline_shapes),'tables:',len(check.tables))
