# AgentPay_Nexus_25_Diagram_Descriptions_and_Assumptions.pdf

Source SHA-256: `301f327c3ab7fdcb135a23dfdd78e388be06bfdc7b27d0db356007519a886c44`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

AgentPay Nexus Individual UML and ER Diagram Descriptions 
1 
AgentPay Nexus Individual UML and ER Diagram 
Descriptions  
PDF-ready explanatory section with contribution-based assumptions 
Purpose. This section explains the 25 individual diagrams in Figures C.1-C.25. For 
each figure, it states what the diagram shows, why it is included and which actors, 
classes, entities, messages, guards or relationships carry the main design meaning. 
The descriptions use the latest corrected five-page draw.io files, the final proposal and 
the current interim-report contribution statements. 
Interpretation boundary. The diagrams are proposed conceptual designs for a 
simulated AgentPay Nexus system. They define responsibilities and expected 
behavior; they do not prove that the database schema, APIs, cryptographic controls, 
service integrations or tests have been implemented. The AP2 descriptions use the 
corrected human-present role allocation: Merchant signs the Checkout JWT, 
Shopping Agent prepares mandate content, the Wallet Trusted Surface obtains user-
authorized signatures, Merchant verifies CheckoutMandate, and payment-side roles 
verify PaymentMandate. 
Contribution attribution. Each five-diagram set is attributed below to the student 
named in the diagram header and in Appendix A of the report. This supports the 
documented component assignment. If the university requires proof that one student 
alone drew or edited every line, that separate authorship claim needs confirmation 
from the team. 
Diagram descriptions by individual contribution 
Jayalath J.H.P.H.K. ([REDACTED:student-id]) - Conversational Shopping Agent 
Assigned contribution. The report assigns this member responsibility for request 
capture, intent and session records, product discovery orchestration, progress 
streaming, Merchant integration, Wallet handoff and audit-event submission. The 
corrected AP2 model also assigns the Shopping Agent responsibility for preparing 
Checkout and Payment Mandate content from the Merchant-signed Checkout JWT; 
trusted approval and user-authorized signing remain outside the Agent. 

## Page 2

AgentPay Nexus Individual UML and ER Diagram Descriptions 
2 
Figure C.1 Conversational Shopping Agent Use Case Diagram 
What it shows. The diagram places the Shopper, Merchant and Wallet around the 
Conversational Shopping Agent boundary. It shows shopping-request submission, 
retention of original intent and constraints, product discovery through the Merchant 
catalogue, progress viewing and mandate-content preparation followed by Trusted 
Surface review and signing. 
Purpose. Its purpose is to define the Shopping Agent's functional boundary and 
prevent conversational assistance from being mistaken for payment authority. The 
Agent records and interprets the request, obtains Merchant information and 
coordinates the handoff; the Wallet displays the exact terms and obtains user-
authorized signatures. 
Key components and relationships. The main include relationships connect request 
submission to storing intent, product finding to catalogue search, progress viewing to 
status streaming, and mandate-content preparation to the Trusted Surface request. The 
Merchant supplies catalogue and checkout evidence. The Wallet is an external actor, 
so approval and signing are not Agent-owned use cases. 
Figure C.2 Conversational Shopping Agent Entity Relationship Diagram 
What it shows. The diagram presents the conceptual records needed to retain a 
shopping journey: external USER and CHECKOUT entities, SHOPPING_SESSION, 
REQUEST_RECORD, INTENT_CONSTRAINT and PROGRESS_UPDATE. 
Purpose. Its purpose is to preserve the shopper's original request and constraints, 
correlate progress with a trace, and link the session to later checkout activity without 
placing Merchant or payment data under Shopping Agent ownership. 
Key components and relationships. One USER may start many 
SHOPPING_SESSION records. A session may record many requests and progress 
updates and may produce multiple external checkout references. A 
REQUEST_RECORD can be interpreted into multiple INTENT_CONSTRAINT 
rows. trace_id is unique at session level, while transaction_id appears only as an 
external correlation reference when allocated. 

## Page 3

AgentPay Nexus Individual UML and ER Diagram Descriptions 
3 
Figure C.3 Conversational Shopping Agent Activity Diagram 
What it shows. The activity flow starts with a natural-language request and stores the 
session, intent and trace identifier. It branches when constraints are unclear or no 
products match. When a product is selected, the Merchant creates a validated 
checkout and signed Checkout JWT, the Shopping Agent prepares both mandate 
contents, and the Wallet Trusted Surface presents them for the user's decision and 
signatures. 
Purpose. Its purpose is to show the Agent's end-to-end orchestration logic, including 
clarification and no-match outcomes, while keeping deterministic catalogue checks 
and trusted approval in their responsible services. 
Key components and relationships. The swimlanes separate Shopper, Shopping 
Agent, and Merchant/Wallet responsibilities. Decision nodes cover unclear constraints 
and empty search results. The final Agent action streams the authoritative approval or 
payment outcome and emits a correlated audit event rather than declaring success on 
its own. 
Figure C.4 Conversational Shopping Agent Sequence Diagram 
What it shows. The sequence diagram follows User, ShoppingAgent, 
MerchantService, WalletService and AuditService lifelines. It records and interprets 
the request, emits REQUEST_CAPTURED, searches the catalogue, presents 
products, asks the Merchant to create a checkout, receives the Merchant-signed 
Checkout JWT, prepares the two mandate contents and requests Trusted Surface 
review. 
Purpose. Its purpose is to define message order and component handoffs for the 
product-found and no-match alternatives. It also shows where progress and audit 
messages belong in the interaction. 
Key components and relationships. An alt fragment separates products-found from 
no-matching-products behavior. The Wallet returns user-authorized mandates or a 
rejection/pending state. Calls are shown with solid arrows and returns with dashed 
arrows. Trace identifiers accompany the journey, and transaction identifiers are 
propagated only after allocation. 

## Page 4

AgentPay Nexus Individual UML and ER Diagram Descriptions 
4 
Figure C.5 Conversational Shopping Agent Class Diagram 
What it shows. The class model contains ShoppingAgent, ShoppingSession, 
RequestRecord, Constraints, ProgressStream and the external MerchantCatalogue 
interface. ShoppingAgent interprets intent, searches for products, requests checkout 
and prepares mandate contents from a Checkout JWT. 
Purpose. Its purpose is to translate the Agent's responsibility into proposed software 
objects and service contracts without claiming that these classes or method signatures 
have already been implemented. 
Key components and relationships. ShoppingAgent manages one or more 
ShoppingSession instances. Sessions record RequestRecord objects; requests yield 
Constraints; sessions publish through ProgressStream. ShoppingAgent depends on 
MerchantCatalogue for catalogue search and checkout creation. The model uses 
associations for owned records and dashed dependencies for external contracts. 
  

## Page 5

AgentPay Nexus Individual UML and ER Diagram Descriptions 
5 
Dahamsa WKMS ([REDACTED:student-id]) - Merchant and Cart 
Assigned contribution. The report assigns this member responsibility for catalogue 
and inventory management, cart selection, price and stock validation, checkout 
creation, Merchant-signed Checkout JWT production, CheckoutMandate verification, 
payment-result validation and one-time order completion. 
Figure C.6 Merchant and Cart Use Case Diagram 
What it shows. The use-case model shows the Shopping Agent discovering products 
and creating checkout, the Shopper managing a cart, and the Wallet and Mock Bank 
participating independently in payment-result handling. 
Purpose. Its purpose is to define the Merchant's responsibility for current price, stock, 
checkout state and order completion while separating Wallet approval from Bank 
payment execution. 
Key components and relationships. Manage cart selection and Create checkout both 
include the shared Validate current price and stock use case. Complete order and 
update inventory extends Handle payment result only under the valid-success guard. 
Wallet and Mock Bank appear as separate actors because they provide different 
evidence and outcomes. 
Figure C.7 Merchant and Cart Entity Relationship Diagram 
What it shows. The diagram models PRODUCT, INVENTORY_RECORD, 
proposed CART, CHECKOUT, ORDER and the external 
PAYMENT_TRANSACTION reference. 
Purpose. Its purpose is to retain authoritative product and inventory state, capture an 
immutable checkout snapshot, and ensure that an order is created only from a 
validated payment result. 
Key components and relationships. Each PRODUCT has one 
INVENTORY_RECORD and may appear in many cart selections or checkouts. 
CHECKOUT stores product, session, merchant, quantity, price snapshot, total, 
currency, expiry and status; cart_id is optional for a direct Agent checkout. ORDER is 
uniquely linked to both a checkout and payment transaction so that the same 
successful result cannot create a second completion. 

## Page 6

AgentPay Nexus Individual UML and ER Diagram Descriptions 
6 
Figure C.8 Merchant and Cart Activity Diagram 
What it shows. The activity diagram traces browsing, cart update, price/stock 
validation, Checkout JWT creation, mandate-content preparation, trusted review, 
CheckoutMandate verification, payment processing and final order completion. 
Purpose. Its purpose is to show every Merchant gate that protects the order and 
inventory state, including changed terms, rejected approval, invalid evidence, pending 
or declined payment and repeated success. 
Key components and relationships. The Merchant signs the Checkout JWT before 
approval. The Shopping Agent prepares the closed mandate contents, and the Wallet 
obtains user-authorized signatures. The Merchant verifies the returned 
CheckoutMandate against the original JWT. Only a valid bound success leads to an 
atomic order and stock update; an already completed order returns the existing result. 
Figure C.9 Merchant and Cart Sequence Diagram 
What it shows. The sequence model follows ShoppingAgent, MerchantService, 
WalletService, MockBankService and AuditService. It starts with checkout creation 
and current-term validation, continues through Merchant-signed Checkout JWT 
delivery and Trusted Surface review, then submits the user-authorized 
CheckoutMandate for Merchant verification and the PaymentMandate for payment-
side processing. 
Purpose. Its purpose is to define the timing and ownership of AP2 evidence while 
protecting the Merchant from completing an order on a declined, pending, unbound or 
replayed result. 
Key components and relationships. Alternative fragments cover valid terms, invalid 
price or stock, approval rejection, changed terms, CheckoutMandate rejection, 
payment decline/pending and replay. The valid-success branch performs one atomic 
order/inventory update and emits ORDER_COMPLETED. Other branches leave 
stock unchanged or return the existing order. 
Figure C.10 Merchant and Cart Class Diagram 
What it shows. The class diagram contains MerchantService, Product, proposed Cart, 
Checkout, Order and proposed PaymentResultValidator. MerchantService searches 

## Page 7

AgentPay Nexus Individual UML and ER Diagram Descriptions 
7 
the catalogue, creates checkout, creates the signed Checkout JWT, verifies a 
CheckoutMandate and completes an order. 
Purpose. Its purpose is to state the proposed Merchant-domain operations and to 
correct the earlier implication that the Merchant signs the user-authorized 
CheckoutMandate. 
Key components and relationships. MerchantService catalogues many Product 
objects, manages optional Cart instances and creates Checkout snapshots. A valid 
result produces at most one Order. PaymentResultValidator is a dependency that 
checks schema, checkout binding, success status and prior completion before 
MerchantService changes inventory. 
  

## Page 8

AgentPay Nexus Individual UML and ER Diagram Descriptions 
8 
Seneviratne MVTP ([REDACTED:student-id]) - Secure Wallet and AP2 Mandates 
Assigned contribution. The report assigns this member responsibility for the trusted 
review interface, explicit approval records, mandate verification, access control, user-
authorized signature acquisition and integration with Shopping Agent, Merchant and 
payment processing. 
Figure C.11 Secure Wallet and AP2 Mandates Use Case Diagram 
What it shows. The use-case model places Shopping Agent, Shopper and 
Merchant/Shopping Agent actors around the Secure Wallet and AP2 Mandates 
boundary. It covers checkout review, Merchant-term verification, exact-term display, 
purchase decision, user-authorized signatures and verification of incoming evidence. 
Purpose. Its purpose is to establish the Wallet as the Trusted Surface and to show that 
signing is conditional on explicit approval of valid, unchanged terms. 
Key components and relationships. Review checkout includes Verify merchant 
terms. Decide purchase includes Display exact terms and constraints. Obtaining user-
authorized signatures for the closed Checkout and Payment Mandates extends the 
decision only under the approved-and-valid guard. Verification covers schema, 
signature, expiry, identity, binding and constraints. 
Figure C.12 Secure Wallet and AP2 Mandates Entity Relationship Diagram 
What it shows. The ER model includes external CHECKOUT, 
APPROVAL_REQUEST, the shared MANDATE parent, CheckoutMandate and 
PAYMENT_MANDATE subtypes, MOCK_CREDENTIAL and SIGNATURE. 
Purpose. Its purpose is to give signatures a common mandate reference, preserve the 
distinction between checkout and payment mandates, and bind authorization to an 
exact checkout and approval decision. 
Key components and relationships. CHECKOUT can have multiple review 
attempts but at most one approved decision that binds a CheckoutMandate. 
PAYMENT_MANDATE references one CheckoutMandate and one selected mock 
credential. MANDATE specialization is disjoint and total within this projection: each 
parent has exactly one checkout or payment subtype. A signed mandate owns one or 
more SIGNATURE rows, and each signature belongs to exactly one parent mandate. 

## Page 9

AgentPay Nexus Individual UML and ER Diagram Descriptions 
9 
Figure C.13 Secure Wallet and AP2 Mandates Activity Diagram 
What it shows. The activity flow begins with the Merchant-signed Checkout JWT 
and Shopping Agent-prepared mandate content. The Wallet verifies JWT signature, 
expiry, identity and content binding, displays the exact terms, records approval or 
rejection, obtains user-authorized signatures after approval, and returns both mandates 
for independent verification. 
Purpose. Its purpose is to show that invalid evidence, rejection, expiry or changed 
terms cannot produce usable authorization and that downstream verifiers can still 
reject signed evidence. 
Key components and relationships. The Shopper and Trusted Surface lanes separate 
the decision from service verification. The Merchant verifies the CheckoutMandate, 
while a payment-side role verifies the PaymentMandate. Every successful or rejected 
outcome produces an audit event. The specific credential or protected provider key 
used for signing is deliberately left open. 
Figure C.14 Secure Wallet and AP2 Mandates Sequence Diagram 
What it shows. The sequence diagram follows User, WalletService, 
MerchantService, MockBankService and AuditService. It receives Shopping Agent-
prepared contents bound to the Merchant-signed Checkout JWT, verifies and displays 
them, obtains the decision and user-authorized signatures, sends the 
CheckoutMandate through the Shopping Agent for Merchant verification, and submits 
the PaymentMandate for payment-side verification. 
Purpose. Its purpose is to make the human-present authorization chain and failure 
alternatives explicit while avoiding an unsupported assignment of credential-provider 
or signing-key ownership. 
Key components and relationships. Alternative fragments cover valid evidence and 
approval, changed Merchant terms, user rejection or expiry, and invalid checkout 
evidence. The success path retains checkout-hash binding and independent 
verification. Trace and optional transaction identifiers are sent to Audit with the 
combined approval/payment outcome. 

## Page 10

AgentPay Nexus Individual UML and ER Diagram Descriptions 
10 
Figure C.15 Secure Wallet and AP2 Mandates Class Diagram 
What it shows. The class model contains WalletService, proposed ApprovalRequest, 
CheckoutMandate, PaymentMandate, proposed MandateVerifier and proposed 
MockCredential. WalletService reviews prepared content, obtains a decision and 
obtains user-authorized signatures. 
Purpose. Its purpose is to express trusted review and evidence verification as 
software responsibilities without assigning the user credential, Agent Provider key or 
payment-network roles to the Wallet without evidence. 
Key components and relationships. WalletService obtains multiple 
ApprovalRequest decisions. An approved decision binds at most one 
CheckoutMandate, which in turn binds PaymentMandate. MandateVerifier checks 
schema, signature, expiry, identity, binding and constraints. PaymentMandate uses a 
selected MockCredential. The mandate classes expose neutral authorization checks 
rather than Merchant-signs-mandate or Wallet-signs-mandate operations. 
  

## Page 11

AgentPay Nexus Individual UML and ER Diagram Descriptions 
11 
Udeshika P S ([REDACTED:student-id]) - Audit Transaction and Monitoring 
Assigned contribution. The report assigns this member responsibility for audit-event 
collection, validation, append-only storage, correlation, authorized search, transaction 
timelines, error inspection, health monitoring and the audit dashboard. 
Figure C.16 Audit Transaction and Monitoring Use Case Diagram 
What it shows. The use-case model separates source components, authorized team 
members and component health endpoints from the Audit boundary. It shows event 
submission and validation, conditional immutable append or structured rejection, 
timeline search, detail inspection and health monitoring. 
Purpose. Its purpose is to make Audit responsible for validating and conditionally 
storing events rather than letting source services invoke storage directly. 
Key components and relationships. Submit audit event includes Validate required 
fields. Append immutable record extends submission only when the event is valid; 
Return structured rejection extends it when invalid. Search can be extended by 
detailed verification/error inspection, while Monitor component health includes 
reading health status from external endpoints. 
Figure C.17 Audit Transaction and Monitoring Entity Relationship Diagram 
What it shows. The ER diagram centers on append-only AUDIT_EVENT, with 
optional context links to external SHOPPING_SESSION and 
PAYMENT_TRANSACTION. It also shows proposed EVENT_DETAILS, 
TIMELINE and SERVICE_STATUS read-only projections. 
Purpose. Its purpose is to preserve a required trace key and explicit outcome while 
allowing events to exist before session or transaction references are available, and to 
distinguish stored history from derived views and operational health. 
Key components and relationships. A session or transaction may provide context 
for many events, while an individual event has zero or one link to each. 
EVENT_DETAILS and TIMELINE are dashed derivations rather than new many-to-
many relationships. SERVICE_STATUS is a current health projection, not audit 
history. AUDIT_EVENT contains actor, action, time and outcome. 

## Page 12

AgentPay Nexus Individual UML and ER Diagram Descriptions 
12 
Figure C.18 Audit Transaction and Monitoring Activity Diagram 
What it shows. The flow starts when a source emits a redacted event containing trace, 
optional transaction, actor, action, time and outcome. Audit validates it, rejects invalid 
data or appends an immutable event, correlates identifiers and makes a chronological 
timeline searchable. A dashboard user is then authorized or denied before reading 
results and health. 
Purpose. Its purpose is to describe both ingestion and inspection paths, including 
invalid-event and unauthorized-search outcomes. 
Key components and relationships. Decision nodes separate valid from invalid 
event data and authorized from unauthorized access. Valid events preserve trace and 
available session/transaction identifiers. Dashboard reads are redacted and do not 
modify history. Health data is read alongside, rather than inserted as, audit events. 
Figure C.19 Audit Transaction and Monitoring Sequence Diagram 
What it shows. The sequence diagram connects a source Component, AuditService, 
EventStore, AuditDashboard and HealthMonitor. It validates and redacts incoming 
events, appends valid ones or returns a structured rejection, then handles an 
authorized or unauthorized timeline query and a health request. 
Purpose. Its purpose is to define the order of validation, persistence and query 
authorization and to clarify that the store is called only by AuditService. 
Key components and relationships. An alt fragment separates valid and invalid 
ingestion. Another separates authorized and unauthorized search. Valid events are 
ordered by timestamp after findByTrace or findByTransaction. HealthMonitor returns 
component status and checked-at values. Trace identifiers are mandatory; transaction 
identifiers are propagated when available. 
Figure C.20 Audit Transaction and Monitoring Class Diagram 
What it shows. The class model contains AuditService, AuditEvent, proposed 
EventStore, AuditSearch, HealthMonitor and AuditDashboard. AuditEvent explicitly 
includes outcome as a String alongside trace, optional transaction, actor, action and 
timestamp. 

## Page 13

AgentPay Nexus Individual UML and ER Diagram Descriptions 
13 
Purpose. Its purpose is to translate audit collection, append-only persistence, 
authorized search and health presentation into proposed service and data 
responsibilities. 
Key components and relationships. AuditService collects many AuditEvent objects 
and uses EventStore. AuditSearch queries the append-only store and returns 
chronological or error-focused results. AuditDashboard consumes redacted search 
results and HealthMonitor status. No update or delete operation is modeled for an 
appended event. 
  

## Page 14

AgentPay Nexus Individual UML and ER Diagram Descriptions 
14 
Kamburawala K.K.D.S.V. ([REDACTED:student-id]) - Mock Bank and Payment 
Assigned contribution. The report assigns this member responsibility for simulated 
accounts, payment-evidence verification, deterministic account/balance/limit checks, 
idempotency, decision persistence, ledger entries, receipts and result delivery to 
Wallet and Merchant. 
Figure C.21 Mock Bank and Payment Use Case Diagram 
What it shows. The use-case model shows Wallet requesting payment processing and 
Merchant receiving the decision. It requires evidence verification and idempotency 
validation before any new payment execution, then separates new, matching-replay 
and conflicting-reuse outcomes. 
Purpose. Its purpose is to model idempotency as mandatory validation without 
treating alternative outcomes as simultaneously required. 
Key components and relationships. Process mock payment request includes Verify 
payment evidence. Validate idempotency key and request is the guarded base for 
three mutually exclusive extensions: authorize or decline a new request, return a 
previously recorded result for a matching replay, or reject conflicting key reuse. A 
success receipt extends Return payment decision only when authorized. 
Figure C.22 Mock Bank and Payment Entity Relationship Diagram 
What it shows. The ER diagram models BANK_ACCOUNT, 
PAYMENT_TRANSACTION, LEDGER_ENTRY, RECEIPT, external 
PAYMENT_MANDATE and a proposed IDEMPOTENCY_REFERENCE view. 
Purpose. Its purpose is to preserve an authoritative decision and ensure that one 
accepted payment request cannot create duplicate debits, ledger entries or receipts. 
Key components and relationships. One account funds many transactions. A 
transaction has at most one approved-debit LEDGER_ENTRY and at most one 
success RECEIPT. payment_mandate_id and idempotency_key are unique. The 
idempotency projection exposes key, request hash, transaction and status, while the 
atomic unique-key claim remains in transactional base storage. 

## Page 15

AgentPay Nexus Individual UML and ER Diagram Descriptions 
15 
Figure C.23 Mock Bank and Payment Activity Diagram 
What it shows. The activity flow verifies evidence, atomically claims the 
idempotency key, classifies new versus existing requests, checks account state and 
limits for new requests, and records success, decline, replay or conflict results. 
Purpose. Its purpose is to show that every unsuccessful and repeated-request path 
returns a result and emits an audit event, while only an authorized new request debits 
the account and writes a ledger entry. 
Key components and relationships. Invalid evidence produces a structured 
rejection. A matching existing request returns its stored outcome; a conflicting request 
returns an idempotency rejection. New requests either persist a decline without a 
ledger entry or atomically record one debit, decision, ledger entry and receipt. Wallet 
receives every result and may forward the bound outcome to Merchant. 
Figure C.24 Mock Bank and Payment Sequence Diagram 
What it shows. The sequence model connects WalletService, MockBankService, 
PaymentStore, MerchantService and AuditService. It verifies the mandate, uses 
atomic claimOrGet, handles the four evidence/idempotency/account alternatives, 
emits PAYMENT_OUTCOME and sends a checkout-bound result to Merchant. 
Purpose. Its purpose is to define message order and make non-duplication observable 
at both the Bank and Merchant boundaries. 
Key components and relationships. Alternative fragments cover authorized new 
payment, decline, same-key/same-payload replay, same-key/different-payload conflict 
and invalid evidence. Only the authorized new-key branch performs atomic debit, 
ledger, decision and receipt creation. Merchant separately verifies success and 
checkout binding and completes the order once. 
Figure C.25 Mock Bank and Payment Class Diagram 
What it shows. The class model contains MockBankService, Account, 
PaymentTransaction, proposed IdempotencyGuard, LedgerEntry and Receipt. 
Operations cover mandate verification, account checks, authorization or decline, key 
claiming, single ledger recording and receipt issuance. 

## Page 16

AgentPay Nexus Individual UML and ER Diagram Descriptions 
16 
Purpose. Its purpose is to express the Bank's deterministic controls and persistence 
concepts as proposed classes while keeping external mandate and Merchant 
responsibilities outside the Bank domain. 
Key components and relationships. MockBankService checks Account and creates 
PaymentTransaction decisions. IdempotencyGuard protects each transaction request 
through an atomic key/hash comparison. A transaction has zero or one approved 
LedgerEntry and zero or one success Receipt. Account.debit is valid only after 
authorization; declined or rejected transactions retain a decision reason without an 
approved debit. 
  

## Page 17

AgentPay Nexus Individual UML and ER Diagram Descriptions 
17 
Assumptions and confirmation points by individual 
contribution 
General assumptions. Figure numbers follow Appendix C of the current report. The 
diagrams are treated as conceptual models, and externally owned records or interfaces 
remain external unless the diagrams explicitly assign ownership. Mock identities, 
products, credentials and funds are assumed. The baseline is a human-present 
purchase. The term “supported design assumption” means the point is consistently 
represented in the inspected artefacts; it does not mean implementation has been 
completed. 
Jayalath J.H.P.H.K. ([REDACTED:student-id]) - Conversational Shopping Agent 
Status Assumption or open point Evidence and implication 
Supported design 
assumption 
The Shopping Agent prepares mandate content but does 
not approve the purchase or hold the user's signing 
authority. 
Supported by the corrected C.1, 
C.3-C.5 models and the AP2 
correction record. 
Needs confirmation 
Whether REQUEST_RECORD, 
INTENT_CONSTRAINT and PROGRESS_UPDATE 
become separate tables or remain embedded/session data. 
These elements are explicitly 
marked proposed and the report 
does not confirm migrations. 
Needs confirmation The final API shapes for MerchantCatalogue, progress 
streaming and mandate-content preparation. 
The diagrams describe 
conceptual operations rather 
than implemented endpoints. 
Dahamsa WKMS ([REDACTED:student-id]) - Merchant and Cart 
Status Assumption or open point Evidence and implication 
Supported design 
assumption 
Merchant signs the Checkout JWT and later verifies the 
user-authorized CheckoutMandate; it does not sign that 
mandate. 
Supported by corrected C.8-
C.10 and the AP2 correction 
record. 
Needs confirmation The baseline uses a single-product cart and allows a 
checkout whose cart_id is null. 
The ER note labels both choices 
as proposed and requiring team 
approval. 
Needs confirmation 
CART persistence, reservation lifetime and the database 
constraint enforcing one order per checkout and 
transaction. 
The conceptual model defines 
the rule, but physical DDL and 
transaction boundaries are not 
confirmed. 

## Page 18

AgentPay Nexus Individual UML and ER Diagram Descriptions 
18 
Seneviratne MVTP ([REDACTED:student-id]) - Secure Wallet and AP2 Mandates 
Status Assumption or open point Evidence and implication 
Supported design 
assumption 
Wallet acts as the Trusted Surface and obtains user-
authorized signatures after explicit review. 
Supported by corrected C.11 
and C.13-C.15. 
Needs confirmation 
Which user credential or protected Agent Provider key 
creates the signatures, and which component holds that 
key. 
The corrected report explicitly 
leaves this point for the team or 
WSO2. 
Needs confirmation 
Whether Wallet also performs Credential Provider duties 
and how payment-side AP2 roles map to the Mock Bank 
prototype. 
The available project materials 
avoid equating these roles. 
Needs confirmation 
The physical MANDATE subtype tables, 
approval_id/checkout_id foreign-key direction and 
signature serialization. 
C.12 is a conceptual schema 
and marks these choices for 
team ratification. 
Needs confirmation 
The WalletService signingKeyRef attribute should be 
interpreted as a reference only until key custody is 
agreed. 
The class still displays the 
attribute, while its note leaves 
ownership unresolved. 
Udeshika P S ([REDACTED:student-id]) - Audit Transaction and Monitoring 
Status Assumption or open point Evidence and implication 
Supported design 
assumption 
Source components submit events; Audit validates and 
conditionally appends them. 
Supported by C.16, C.18 and 
C.19 and by FR-14. 
Supported design 
assumption Every accepted AuditEvent includes an explicit outcome. Shown in C.17 and as - 
outcome: String in C.20. 
Needs confirmation 
Whether EVENT_DETAILS, TIMELINE and 
SERVICE_STATUS are database views, computed API 
projections or UI-only models. 
They are labelled proposed 
views and are not confirmed 
persistence structures. 
Needs confirmation Retention periods, indexing, health-check intervals and 
the identity/role source used to authorize searches. 
These implementation decisions 
are not specified by the 
conceptual diagrams. 
Kamburawala K.K.D.S.V. ([REDACTED:student-id]) - Mock Bank and Payment 
Status Assumption or open point Evidence and implication 
Supported design 
assumption 
A matching idempotency key and payload returns the 
stored pending, declined or successful result without 
payment re-execution. 
Supported by C.21, C.23 and 
C.24 and by NFR-05. 
Needs confirmation The exact request_hash canonicalization, atomic key- The diagrams state the rule but 

## Page 19

AgentPay Nexus Individual UML and ER Diagram Descriptions 
19 
Status Assumption or open point Evidence and implication 
claim transaction boundary and behavior during 
concurrent in-flight requests. 
do not define the 
implementation mechanism. 
Needs confirmation Whether the first implementation uses the shown single-
debit ledger or a fuller double-entry ledger. 
C.22 explicitly identifies the 
single-debit model as 
conceptual. 
Needs confirmation Receipt persistence/format and the precise mapping of 
Mock Bank to AP2 payment-side roles. 
These choices are not 
conclusively assigned in the 
available project materials. 
Items requiring team confirmation 
• Final database migrations and whether proposed records or views become 
physical tables. 
• The user credential or protected Agent Provider key used for mandate signatures, 
its custody, and the local mapping of AP2 credential and payment-side roles. 
• Cart persistence, reservation behavior, the one-product baseline and atomic order-
completion constraints. 
• Audit retention, indexing, health collection and the source of role authorization for 
audit searches. 
• Idempotency request-hash canonicalization, concurrency behavior, ledger model 
and receipt persistence. 
• Sole authorship of individual edits, if the institution requires evidence beyond the 
member labels and documented component assignments. 
No diagram-to-contribution mapping is currently marked “needs confirmation.” 
All 25 diagrams are labelled and grouped consistently: Figures C.1-C.5 Jayalath, C.6-
C.10 Dahamsa, C.11-C.15 Seneviratne, C.16-C.20 Udeshika and C.21-C.25 
Kamburawala. The open points above concern implementation choices and proof of 
sole authorship, not the documented component allocation. 
