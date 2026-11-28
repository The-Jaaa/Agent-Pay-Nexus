# All_25_Individual_Diagrams.pdf

Source SHA-256: `9efbbb94597b3d03841f0145f6d6ec5a1ec18970a2de2bf285c10fecb066ff50`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

AgentPay - Nexus | Use Case
Jayalath J.H.P.H.K. ([REDACTED:student-id]) | Conversational Shopping Agent
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
Conversational Shopping Agent
Shopper
Submit shopping request Store original intent
and constraints<<include>>
Shopper
Find products Search Merchant catalogue<<include>>
Merchant
Shopper
View request, checkout
and payment progress Stream status updates<<include>>
Shopper
Request Wallet handoff
for selected checkout
Forward checkout and
merchant-signed evidence<<include>>
Wallet
Shopping Agent records intent, queries Merchant, forwards checkout evidence to Wallet and streams outcomes.
Wallet independently displays exact terms and obtains explicit approval/rejection; the Agent cannot approve or sign for the shopper.
Repeated actor symbols denote the same actor. FR-02,03,04,07,14,16; NFR-02,03,08,11,12,13

## Page 2

AgentPay - Nexus | ER
Jayalath J.H.P.H.K. ([REDACTED:student-id]) | Conversational Shopping Agent
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
USER [external]
PK participant_id
display_name; status
SHOPPING_SESSION
PK session_id
FK user_id -> USER
UQ trace_id; original_intent
constraints; status; started_at
REQUEST_RECORD [proposed]
PK request_id
FK session_id -> SHOPPING_SESSION
request_text; captured_at
INTENT_CONSTRAINT [proposed]
PK constraint_id
FK request_id -> REQUEST_RECORD
constraint_name; constraint_value
PROGRESS_UPDATE [proposed]
PK progress_id
FK session_id -> SHOPPING_SESSION
status; occurred_at; trace_id
CHECKOUT [external]
PK checkout_id
FK session_id -> SHOPPING_SESSION
transaction_id (correlation ref)
status; total_amount; expires_at
starts1 0..*
records
1
0..*
interpreted as10..*
streams
1
0..*
produces
1
0..*
Proposed decomposition: REQUEST_RECORD, INTENT_CONSTRAINT and PROGRESS_UPDATE support the assigned records/UI;
original_intent and constraints remain the established session snapshot. No intent mandate or autonomous purchase is assumed.
Notation: endpoint min..max cardinalities; PK primary key, FK foreign key, UQ unique. All schema details are design candidates.

## Page 3

AgentPay - Nexus | Activity
Jayalath J.H.P.H.K. ([REDACTED:student-id]) | Conversational Shopping Agent
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
Shopper Shopping Agent Merchant / Wallet
Submit natural-language purchase
request
Store session, original intent and trace
ID
Interpret constraints through LLM
adapter
Constraints clear? Ask shopper to clarify;
await new request[no]
Merchant: search catalogue
deterministically
[yes]
Matching products? Return no matches and
actionable progress[no]
Present results; stream request
progress
[yes]
Select product and quantity
Merchant: create validated checkout
terms
Wallet: review exact terms and obtain
decision
Stream approval/payment outcome;
emit audit event
Unclear constraints request clarification; no matches returns a searchable outcome. A revised request starts another attempt.
Wallet owns review and explicit approval; Shopping Agent only hands off checkout evidence and streams returned status.
Merchant price/stock and Wallet/Bank controls remain deterministic. Critical progress/outcome events carry trace and allocated transaction IDs.

## Page 4

AgentPay - Nexus | Sequence
Jayalath J.H.P.H.K. ([REDACTED:student-id]) | Conversational Shopping Agent
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
alt
shopper: User agent: ShoppingAgent merchant: MerchantService wallet: WalletService audit: AuditService
startShoppingSession(purchaseRequest)
recordRequest(); interpretIntent(request)
collectEvent(REQUEST_CAPTURED, traceId)
searchCatalogue(criteria)
matchingProducts(merchant, price, availability)
[products found]
presentProductOptions(results); streamProgress()
selectProduct(productId, quantity)
createCheckout(selection)
validatedCheckout + signedMerchantTerms
reviewCheckout(checkout, signedMerchantTerms)
approval / rejection / pending status
streamProgress(checkout, approval, payment status)
[no matching products]
noMatches(criteria); requestRefinement()
collectEvent(PROGRESS_UPDATED, traceId, transactionId?)
Solid filled arrow: call; dashed open arrow: return. Thin rectangles: execution; alt operands are mutually exclusive.
Messages and helper APIs are proposed contracts. All requests carry trace IDs; transaction IDs are propagated when allocated. FR-02,03,04,07,14,16; NFR-02,03,08,11,12,13

## Page 5

AgentPay - Nexus | Class
Jayalath J.H.P.H.K. ([REDACTED:student-id]) | Conversational Shopping Agent
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
ShoppingAgent
- agentId: String
- principalId: String
- provider: String
+ interpretIntent(request): Constraints
+ searchProducts(criteria): Product[]
+ requestCheckout(selection): Checkout
ShoppingSession
- sessionId: String; traceId: String
- originalIntent: String
- status: SessionStatus
+ recordRequest(request): void
+ updateProgress(status): void
+ close(): void
RequestRecord [proposed]
- requestId: String
- requestText: String
- capturedAt: DateTime
+ capture(request): void
+ getConstraints(): Constraints
Constraints [proposed]
- budget: Decimal?
- criteria: Map
- quantity: Integer
+ isComplete(): Boolean
+ toSearchCriteria(): Map
<<interface>>
MerchantCatalogue
External Merchant catalogue/checkout contract
+ searchCatalogue(criteria): Product[]
+ createCheckout(selection): Checkout
ProgressStream [proposed]
- sessionId: String
- lastStatus: SessionStatus
+ publish(status): void
+ subscribe(sessionId): Stream
manages1 0..*
records
1
0..*
interpreted constraints11
queries / checkout dependency
publishes progress
1
0..*
All attributes, method signatures and helper classes are proposed design candidates; named service/domain concepts reuse the overall UML.
Solid line: association with multiplicities; dashed line: dependency. No new inheritance is assumed. Merchant owns catalogue and checkout validation. Wallet owns consent and signing; Shopping Agent only orchestrates.

## Page 6

AgentPay - Nexus | Use Case
Dahamsa WKMS ([REDACTED:student-id]) | Merchant and Cart
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
Merchant and Cart
Shopping Agent
Discover products Search catalogue<<include>>
Shopper
Manage cart selection
Validate current price and stock
<<include>>
Shopping Agent
Create checkout
<<include>>
Wallet
Handle payment result Complete order and update inventory<<extend>>
[valid success]
One shared price/stock validation use case is included by cart selection and checkout creation. Include arrows point to the shared function; valid-success extension points to result handling.
Mock Bank provides the bound payment result; Wallet can relay that result (Bank Activity). These are independent systems, shown as separate actors, not a combined role.
Repeated Shopping Agent drawings represent the same actor. Merchant validates binding/status and completes each order once; replay returns the existing order with no second stock update. FR-04,05,06,13,16; NFR-05.
Mock Bank

## Page 7

AgentPay - Nexus | ER
Dahamsa WKMS ([REDACTED:student-id]) | Merchant and Cart
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
PRODUCT
PK product_id
FK merchant_id -> MERCHANT [external]
name; unit_price; currency; active
INVENTORY_RECORD
PK,FK product_id -> PRODUCT
quantity_on_hand; updated_at
CART [proposed]
PK cart_id
FK session_id -> SHOPPING_SESSION [external]
FK product_id -> PRODUCT (nullable)
quantity; status
CHECKOUT
PK checkout_id
FK product_id -> PRODUCT
FK cart_id -> CART (nullable) [proposed]
FK session_id -> SHOPPING_SESSION [external]
FK merchant_id -> MERCHANT [external]
quantity; unit_price_snapshot; total_amount
currency; expires_at; status
ORDER
PK order_id
FK,UQ checkout_id -> CHECKOUT
FK,UQ transaction_id -> PAYMENT_TRANSACTION
status; completed_at
PAYMENT_TRANSACTION [external]
PK transaction_id
merchant_id; amount; currency
status; decision_reason
has stock1 1
selected in
0..1
0..*
snapshotted as0..1 0..*
fulfilled as
1
0..1
valid success determines1 0..1
Proposed single-product cart; CHECKOUT.cart_id is nullable for a direct Agent checkout. Attributes are a focused subset, not a full DDL schema.
CHECKOUT.product_id references PRODUCT independently of CART; order/inventory commit only after valid success, once per transaction.
PK/FK/UQ and min..max cardinalities are conceptual. Team approval is required for cart persistence, optional FK and one-item baseline.

## Page 8

AgentPay - Nexus | Activity
Dahamsa WKMS ([REDACTED:student-id]) | Merchant and Cart
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
Shopper / Shopping Agent Merchant and Cart Wallet / Mock Bank
Browse catalogue; choose product and
quantity
Update cart selection
Price and stock valid? Reject checkout; return
updated terms[invalid]
Create expiring checkout snapshot;
sign terms
[valid]
Wallet: display exact terms; obtain
explicit decision
Approved and evidence
valid?
Return rejection; no
payment execution[no]
Wallet signs PaymentMandate; Bank
verifies and decides
[yes]
Bound success result valid? Keep order incomplete;
show rejection/pending[no]
Already completed? Return existing order; no
second stock change[yes]
[yes]
Atomically complete order and reduce
inventory
[no]
Emit audit event and return order
confirmation
Invalid or changed terms require renewed Wallet approval. A valid approved CheckoutMandate gates PaymentMandate generation.
Declined/pending/invalid results leave the order incomplete; duplicate success returns the existing order without a stock change.
Merchant revalidates terms before signing; downstream Wallet verification rejects changed evidence. Critical transitions emit redacted audit events.
Revalidate exact terms; bind/sign
approved CheckoutMandate
Terms unchanged and valid?
Renewed approval
required; no approved
mandate[invalid]
[valid and approved]
Approved mandate valid? Reject returned evidence;
no payment mandate[invalid]
[valid and approved]

## Page 9

AgentPay - Nexus | Sequence
Dahamsa WKMS ([REDACTED:student-id]) | Merchant and Cart
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
alt
alt
alt
agent: ShoppingAgent merchant: MerchantService wallet: WalletService bank: MockBankService audit: AuditService
createCheckout(productId, quantity)
validatePriceAndStock(checkout)
[price and stock valid]
checkout + signedMerchantTerms
reviewCheckout(checkout, signedMerchantTerms)
[explicit approval and unchanged valid terms]
bindApprovedCheckout(approval, exactCheckoutHash)
approved CheckoutMandate OR freshReviewRequired
verify success; createPaymentMandate(); signByWallet()
authorizePayment(paymentMandate, idempotencyKey)
paymentResult(transactionId, checkoutHash, amount, status)
validatePaymentResult(binding, authenticity, status)
[valid success and not previously completed]
atomic completeOrder() + inventory update
collectEvent(ORDER_COMPLETED, traceId, transactionId)
orderConfirmation(orderId, receipt)
[replay / invalid result / decline / pending]
existingOrder OR structured rejection/pending; no stock
change
[approval rejected or terms expired/changed]
rejection or freshReviewRequired; no payment
[price or stock invalid]
checkoutRejected(currentTerms)
Merchant bindApprovedCheckout revalidates price/stock, expiry and exact approved terms before creating/signing CheckoutMandate.
Wallet verifies the returned approved mandate before PaymentMandate generation; changed terms require renewed approval.
Other result/replay branches are preserved. Message names remain conceptual contracts, not confirmed internal APIs.
verify approved CheckoutMandate; reject changed terms
alt [approved CheckoutMandate verified; terms unchanged]
[changed / invalid approved checkout evidence]
freshReviewRequired; no PaymentMandate or payment

## Page 10

AgentPay - Nexus | Class
Dahamsa WKMS ([REDACTED:student-id]) | Merchant and Cart
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
MerchantService
- merchantId: String
- principalId: String
- catalogueVersion: String
+ searchCatalogue(criteria): Product[]
+ createCheckout(item, qty): Checkout
+ bindApprovedCheckout(approval): CheckoutMandate
+ completeOrder(result): Order
Product
- productId: String; name: String
- unitPrice: Decimal
- stockQuantity: Integer
+ isAvailable(qty): Boolean
Cart [proposed]
- cartId: String; sessionId: String
- selectedProduct: Product?
- quantity: Integer
+ select(product, qty): void
+ clear(): void
Checkout
- checkoutId: String; status: Status
- total: Decimal; quantity: Integer
- expiresAt: DateTime
+ calculateTotal(): Decimal
+ validateCurrentTerms(): Boolean
+ expire(): void
Order
- orderId: String; status: Status
- transactionId: String
- completedAt: DateTime?
+ complete(validSuccess): void
+ reject(reason): void
PaymentResultValidator [proposed]
- acceptedSchemaVersion: String
<<external result is untrusted>>
+ verifyBinding(result, checkout): Boolean
+ isSuccessful(result): Boolean
+ isAlreadyCompleted(txId): Boolean
catalogues1 0..*
manages
1
0..*
creates snapshots0..1 0..*
produces after valid success
1
0..1
guards completion
Proposed signatures. createCheckout returns merchant-signed checkout terms; bindApprovedCheckout requires explicit approval and unchanged valid terms.
CheckoutMandate.signByMerchant is a Merchant responsibility; Wallet signs PaymentMandate. Result validation gates a single order/inventory commit.
Solid line: association with multiplicities; dashed open arrow: dependency. Cart persistence and one-item selection require team approval.

## Page 11

AgentPay - Nexus | Use Case
Seneviratne MVTP ([REDACTED:student-id]) | Secure Wallet and AP2 Mandates
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
Secure Wallet and AP2 Mandates
Shopping Agent
Review checkout Verify merchant terms<<include>>
Shopper
Decide purchase Display exact terms and constraints<<include>>
Obtain approved CheckoutMandate;
create/sign PaymentMandate
<<extend>>
[approved & valid]
Merchant
Merchant /
Shopping Agent
Verify incoming checkout evidence Verify schema, signature, expiry,
identity, binding and constraints<<include>>
One Decide purchase use case displays exact terms (include) and obtains explicit approval/rejection.
Obtain approved CheckoutMandate/create-sign PaymentMandate extends that same decision only [approved & valid]. Merchant signs approved checkout evidence.
Wallet verifies the approved mandate before payment evidence; rejection/expiry/changed terms cannot authorize payment. FR-07,08,09,10,16.

## Page 12

AgentPay - Nexus | ER
Seneviratne MVTP ([REDACTED:student-id]) | Secure Wallet and AP2 Mandates
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
CHECKOUT [external]
PK checkout_id
merchant_id; total_amount; currency
checkout_hash [proposed]; expires_at
APPROVAL_REQUEST
PK approval_id
FK checkout_id -> CHECKOUT [proposed]
FK wallet_id -> WALLET [external]
presented_summary; status
requested_at; decided_at
CheckoutMandate
PK,FK mandate_id -> MANDATE
FK,UQ checkout_id -> CHECKOUT
FK,UQ approval_id -> APPROVAL_REQUEST [proposed]
PAYMENT_MANDATE
PK,FK mandate_id -> MANDATE
FK,UQ checkout_mandate_id -> CheckoutMandate
FK credential_id -> MOCK_CREDENTIAL
FK wallet_id -> WALLET [external]
amount; currency; approved_at
MOCK_CREDENTIAL
PK credential_id
FK wallet_id -> WALLET [external]
account_id [external ref]; credential_ref
credential_type; status
SIGNATURE
PK signature_id
FK mandate_id -> MANDATE
key_ref; algorithm; signature_value
signed_at
review attempts1 0..*
approved decision binds
1
0..1
authorizes1 0..1
selected credential
1
0..*
MANDATE specialization is disjoint and total in this Wallet projection: each parent has exactly one CHECKOUT or PAYMENT subtype; subtype PK = FK.
Each signed MANDATE has 1..* SIGNATURE records; each SIGNATURE belongs to exactly one MANDATE. No direct subtype-to-signature FK is implied.
Approval must match the same checkout/hash. Physical tables and proposed approval FK direction still require team ratification.
MANDATE
PK mandate_id
mandate_type: CHECKOUT | PAYMENT
FK issuer_id -> PARTICIPANT [external]
schema_version; issued_at; expires_at
checkout_hash; payload_hash
checkout subtype
1
0..1
payment subtype
1
0..1
has signatures
1
1..*

## Page 13

AgentPay - Nexus | Activity
Seneviratne MVTP ([REDACTED:student-id]) | Secure Wallet and AP2 Mandates
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
Shopper Secure Wallet Merchant / Mock Bank
Merchant: supply signed checkout
terms
Verify schema, signature, expiry,
identity and binding
Checkout evidence valid? Reject invalid/expired
evidence; emit audit[invalid]
Display item, amount, merchant, expiry,
constraints
[valid]
Make explicit approval or rejection
decision
Approve unchanged terms? Record rejected/expired
review; no mandates[rejected / expired]
Record approval bound to exact
checkout hash
[approved]
Merchant: revalidate; sign only
unchanged approved terms
Create/sign bound PaymentMandate
with mock credential
Receiving service: independently verify
mandate
Mandate valid? Return structured
rejection; emit audit[invalid]
Accept for deterministic processing;
emit audit
[valid]
Review rejection/expiry ends without an approved mandate. Merchant signs only after approval and exact-term revalidation.
Wallet verifies the returned CheckoutMandate; changed terms require fresh review. Only then may Wallet sign PaymentMandate.
Receiving-service verification can still reject payment evidence. Every critical outcome is audited with trace/transaction IDs when available.
Approved mandate valid?
Reject / request renewed
review; no payment
mandate[invalid]
[valid and approved]

## Page 14

AgentPay - Nexus | Sequence
Seneviratne MVTP ([REDACTED:student-id]) | Secure Wallet and AP2 Mandates
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
alt
alt
alt
shopper: User wallet: WalletService merchant: MerchantService bank: MockBankService audit: AuditService
reviewCheckout(checkout, signedMerchantTerms)
verifyMandate(schema, signature, expiry, identity,
binding)
[checkout evidence valid]
displayExactTerms(item, merchant, amount, expiry,
constraints)
approve OR reject
[explicit approval; unchanged valid terms]
recordApproval(exactCheckoutHash)
bindApprovedCheckout(approval, checkoutHash)
revalidateTerms(); sign approved CheckoutMandate only
if unchanged
approved CheckoutMandate OR renewedReviewRequired
[approved CheckoutMandate verified]
createPaymentMandate(approval, credentialRef);
signByWallet()
authorizePayment(paymentMandate, idempotencyKey)
verifyMandate(schema, signature, expiry, identity,
binding, constraints)
verified payment decision OR structured rejection
collectEvent(APPROVAL_AND_PAYMENT_OUTCOME, traceId, txId?)
display payment status / receipt
[merchant terms changed or invalid]
freshReviewRequired; no PaymentMandate
[rejected / expired]
recordRejectedReview(); no approved mandates
collectEvent(USER_REJECTED, traceId)
purchase not authorized
[checkout evidence invalid]
collectEvent(MANDATE_REJECTED, traceId)
structured validation failure; no mandate creation
Pre-approval signedMerchantTerms are checkout evidence, not an approved CheckoutMandate. Merchant signing is approval-dependent.
Wallet verifies returned CheckoutMandate before PaymentMandate creation. Rejection/expiry/changed terms cannot authorize payment.
Proposed operation contracts; Merchant revalidation must return freshReviewRequired rather than signing changed terms.
verify approved CheckoutMandate: signature, expiry,
identity, binding

## Page 15

AgentPay - Nexus | Class
Seneviratne MVTP ([REDACTED:student-id]) | Secure Wallet and AP2 Mandates
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
WalletService
- walletId: String
- principalId: String
- signingKeyRef: String
+ reviewCheckout(checkout): void
+ obtainApproval(): Boolean
+ createPaymentMandate(): PaymentMandate
ApprovalRequest [proposed class]
- approvalId: String; status: Status
- checkoutHash: String
- decidedAt: DateTime?
+ approve(exactTerms): void
+ reject(reason): void
CheckoutMandate
- mandateId: String; checkoutHash: String
- approvedPrice: Decimal
- expiresAt: DateTime
+ signByMerchant(): void
+ matchesCheckout(checkout): Boolean
PaymentMandate
- mandateId: String; walletId: String
- credentialRef: String
- approvedAt: DateTime
+ bindToCheckout(checkout): void
+ signByWallet(): void
MandateVerifier [proposed]
- schemaVersion: String
<<deterministic verification>>
+ verifySchemaAndSignature(m): Boolean
+ verifyExpiryIdentityBinding(m): Boolean
+ verifyConstraints(m): Boolean
MockCredential [proposed class]
- credentialRef: String
- accountId: String; status: Status
<<mock values only>>
+ isUsable(): Boolean
obtains decision1 0..*
approved decision binds
1
0..1
bound evidence10..1
uses verifier
selected credential 1
0..*
All signatures/helpers are proposed. CheckoutMandate.signByMerchant requires explicit approval and unchanged, valid checkout terms.
Wallet obtains approval, verifies the approved CheckoutMandate, then creates/signs PaymentMandate. Rejected reviews create neither.
Solid line: association with multiplicities; dashed open arrow: dependency. Approval persistence and FK direction require team review.

## Page 16

AgentPay - Nexus | Use Case
Udeshika P S ([REDACTED:student-id]) | Audit, Transaction and Monitoring
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
Audit, Transaction and Monitoring
Source component
Submit audit event Validate required fields<<include>>
Return structured rejection Append immutable record
Authorized team
member
Search transaction timeline Inspect verification and errors<<extend>>
[details requested]
Authorized team
member
Monitor component health Read health status<<include>>
Component health
endpoints
Source components submit events only. Audit service always validates the submitted data; append occurs only for a valid event.
Append immutable record and Return structured rejection extend submission under mutually exclusive guards. Neither is directly invoked by a source actor.
Search is read-only; trace/allocated transaction IDs are preserved; redact secrets. FR-14,15; NFR-03,12,13.
<<extend>>
[event valid]
<<extend>>
[event invalid]

## Page 17

AgentPay - Nexus | ER
Udeshika P S ([REDACTED:student-id]) | Audit, Transaction and Monitoring
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
SHOPPING_SESSION [external]
PK session_id
UQ trace_id; status
AUDIT_EVENT
PK event_id
trace_id (required correlation key)
FK session_id -> SHOPPING_SESSION (nullable)
FK transaction_id -> PAYMENT_TRANSACTION (nullable)
actor_id; action; occurred_at; outcome
PAYMENT_TRANSACTION [external]
PK transaction_id
status; amount; decided_at
EVENT_DETAILS [proposed view]
PK,FK event_id -> AUDIT_EVENT
verification / error details
Redacted JSON; stored in AUDIT_EVENT.details
SERVICE_STATUS [proposed view]
PK component_id
status; checked_at
Health endpoint projection, not audit history
TIMELINE [proposed view]
trace_id; transaction_id (nullable)
ordered event references
Derived from AUDIT_EVENT; no duplicate storage
session context0..1 0..*
transaction context0..1
0..*
details projection
derived grouping
AUDIT_EVENT is append-only; trace required, transaction/session refs nullable before allocation. FK references use only mock identities/data.
Dashed arrows denote read-only derivations, not FK relationships: EVENT_DETAILS and TIMELINE. SERVICE_STATUS is operational telemetry.
These views/storage choices and timeline query key need team approval; no extra tables or many-to-many association are confirmed.

## Page 18

AgentPay - Nexus | Activity
Udeshika P S ([REDACTED:student-id]) | Audit, Transaction and Monitoring
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
Source component Audit service / store Dashboard user
Emit redacted event: trace,
transaction?, actor, action, time,
outcome
Validate schema and required event
data
Event valid? Return structured event
rejection[invalid]
Append immutable AUDIT_EVENT;
preserve identifiers
[valid]
Correlate trace and available
transaction/session IDs
Make chronological timeline searchable
Search by trace / transaction; inspect
errors
Check role authorization? Deny access to audit
search[unauthorized]
Read timeline and current component
health
[authorized]
Display redacted results and health
status
Invalid event data is rejected before append. Valid events are immutable; correlation preserves trace and allocated transaction/session IDs.
Unauthorized search is denied; it is not a checkout rejection. Dashboard reads do not alter audit history.
Health/search data is operational; redact secrets and complete credentials. FR-14,15; NFR-03,12,13.

## Page 19

AgentPay - Nexus | Sequence
Udeshika P S ([REDACTED:student-id]) | Audit, Transaction and Monitoring
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
alt
alt
source: Component audit: AuditService store: EventStore dashboard: AuditDashboard health: HealthMonitor
collectEvent(event, traceId, transactionId?)
validateRequiredFields(); redactSensitiveDetails()
[event valid]
appendImmutable(event)
stored eventId
eventAccepted(eventId)
[event invalid]
structured event rejection
searchByTrace(traceId) / buildTimeline(transactionId)
authorizeRole(search)
[authorized]
findByTrace / findByTransaction
immutable events ordered by timestamp
getServiceHealth()
component statuses and checkedAt
timeline, verification outcomes, errors, health
[unauthorized]
accessDenied
Solid filled arrow: call; dashed open arrow: return. Thin rectangles: execution; alt operands are mutually exclusive.
Messages and helper APIs are proposed contracts. All requests carry trace IDs; transaction IDs are propagated when allocated. FR-14,15,17; NFR-01,03,07,12,13

## Page 20

AgentPay - Nexus | Class
Udeshika P S ([REDACTED:student-id]) | Audit, Transaction and Monitoring
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
AuditService
- auditStoreId: String
- retentionMode: AppendOnly
+ collectEvent(event): void
+ searchByTrace(traceId): AuditEvent[]
+ buildTimeline(txId): AuditEvent[]
AuditEvent
- eventId: String; traceId: String
- transactionId: String?; actor: String
- action: String; timestamp: DateTime
- outcome: String
+ validateRequiredFields(): Boolean
+ outcome(): String
<<immutable after append>>
EventStore [proposed]
<<append-only repository>>
- storageRef: String
+ append(event): void
+ findByTrace(traceId): AuditEvent[]
+ findByTransaction(txId): AuditEvent[]
AuditSearch [proposed]
- filters: SearchCriteria
<<read-only / role-authorized>>
+ chronological(events): AuditEvent[]
+ inspectErrors(events): AuditEvent[]
HealthMonitor [proposed]
- componentEndpoints: Map
- checkedAt: DateTime
+ getServiceHealth(): ServiceStatus[]
AuditDashboard [proposed]
- selectedTraceId: String?
- selectedTransactionId: String?
+ displayTimeline(events): void
+ displayHealth(statuses): void
collects1 0..*
uses append-only store
1
1
queried by1 1
uses health interface
returns redacted results
All attributes, method signatures and helper classes are proposed design candidates; named service/domain concepts reuse the overall UML.
Solid line: association with multiplicities; dashed line: dependency. No new inheritance is assumed. Search results are read-only. There is no audit update/delete use case. Invalid events return a structured rejection.

## Page 21

AgentPay - Nexus | Use Case
Kamburawala K.K.D.S.V. ([REDACTED:student-id]) | Mock Bank and Payment
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
Mock Bank and Payment
Wallet
Process mock payment request Verify payment evidence<<include>>
Authorize or decline
verified new request Check account, balance and limits<<include>>
Validate idempotency
key and request
Return previously recorded result
without payment re-execution
<<extend>>
[same key; matching request]
Return payment decision Issue success receipt<<extend>>
[authorized]
Merchant
Evidence validation is mandatory; invalid evidence terminates with a structured rejection. After valid evidence, idempotency validation is mandatory (atomic key claim + request comparison).
Extension point: key classification. Exactly one guard holds: new key; same key/matching request; same key/conflicting request. Extensions point to this base use case.
Only a new key continues account/balance/limit checks. Replay returns the stored pending/declined/success outcome; conflict returns rejection. Neither re-executes payment or creates a ledger entry.
Authorized execution records decision/debit/ledger/receipt once; Merchant independently validates success and completes each order once. All outcomes emit audit events. One Wallet actor represents all Wallet interactions.
FR-10,11,12,14,16; NFR-02,03,05,06,12. Use cases specify responsibilities, not execution order; see the unchanged Activity and Sequence diagrams.
<<include>>
<<extend>>
[new key]
Reject conflicting
idempotency-key reuse
<<extend>>
[same key; conflicting request]

## Page 22

AgentPay - Nexus | ER
Kamburawala K.K.D.S.V. ([REDACTED:student-id]) | Mock Bank and Payment
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
BANK_ACCOUNT
PK account_id
FK user_id -> USER [external]
balance; daily_limit; per_txn_limit
currency; status
PAYMENT_TRANSACTION
PK transaction_id
FK account_id -> BANK_ACCOUNT
FK,UQ payment_mandate_id [external]
UQ idempotency_key; request_hash [proposed]
amount; currency; status; decision_reason
LEDGER_ENTRY
PK entry_id
FK account_id -> BANK_ACCOUNT
FK,UQ transaction_id -> PAYMENT_TRANSACTION
amount; balance_after; entry_type
RECEIPT
PK receipt_id
FK,UQ transaction_id -> PAYMENT_TRANSACTION
UQ receipt_no; total_amount
issued_at; receipt_document
PAYMENT_MANDATE [external]
PK mandate_id
checkout_mandate_id; amount; currency
credential_ref; signature; expires_at
IDEMPOTENCY_REFERENCE [proposed view]
UQ idempotency_key
transaction_id; request_hash; status
Read-only PAYMENT_TRANSACTION view
Atomic key claim occurs in base storage
funds1 0..*
approved debit
1
0..1
success receipt
1
0..1
authorizes
1
0..1
key/result projection
1
1
Conceptual single-debit ledger. Ledger.account_id must equal its transaction account; amounts/currency and receipt must match the decision.
Idempotency reference is a read-only view: atomic unique-key claim and request-hash comparison occur in transactional base storage.
Team review: one-debit ledger, optional success receipt, request_hash and view persistence. Replays never create another ledger/order.

## Page 23

AgentPay - Nexus | Activity
Kamburawala K.K.D.S.V. ([REDACTED:student-id]) | Mock Bank and Payment
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
Wallet Mock Bank Ledger / result store
Submit payment evidence, trace ID and
idempotency key
Verify schema, signature, expiry,
identity, checkout binding and
constraints
Evidence valid?
Prepare evidence
rejection; no debit or
ledger[invalid]
Atomically claim key; compare request
hash
[valid]
New key?
Same hash: select prior
outcome; different hash:
key conflict[existing]
Check account status, balance and
spending limits
[new]
All checks valid? Persist decline and
reason; no debit or ledger[invalid]
Atomically authorize, debit once and
write ledger entry
[valid]
Store one decision and receipt linked to
transaction
Emit success audit; return approved
result to Wallet
Receive result; forward bound result to
Merchant
Every shown outcome emits a redacted audit event with trace and any allocated transaction ID, then returns a result to Wallet.
Replay uses the stored result (including pending/declined/success); changed payload with the same key returns conflict. Neither creates another ledger entry.
Invalid evidence/declines never debit. Final nodes end this invocation; they do not suppress auditing or result delivery. Merchant still validates success separately.
Emit rejection audit
Return structured
evidence rejection to
Wallet
Emit replay / key-conflict
audit
Return prior outcome OR
key-conflict rejection
Emit decline audit
Return structured decline
to Wallet

## Page 24

AgentPay - Nexus | Sequence
Kamburawala K.K.D.S.V. ([REDACTED:student-id]) | Mock Bank and Payment
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
alt
alt
alt
wallet: WalletService bank: MockBankService store: PaymentStore merchant: MerchantService audit: AuditService
authorizePayment(paymentMandate, idempotencyKey)
verifyMandate(schema, signature, expiry, identity,
binding)
[evidence valid]
atomic claimOrGet(key, requestHash)
new claim OR previous result OR key conflict
[new key]
checkAccountStatus(); checkBalanceAndLimits()
[account, balance and limits valid]
atomic debit + one ledger entry + decision + receipt
paymentApproved(transactionId, receipt)
[insufficient funds / limits / account invalid]
recordDecline(transactionId, reason); no ledger
paymentDeclined(reason)
[same key and same payload]
return prior result; no second execution
[same key and different payload]
rejectIdempotencyConflict(); no debit
[evidence invalid / altered / expired]
rejectEvidence(); no debit
collectEvent(PAYMENT_OUTCOME, traceId, transactionId?)
receipt OR structured rejection/pending
paymentResult(bound to checkout)
verify success and binding; complete once only
Solid filled arrow: call; dashed open arrow: return. Thin rectangles: execution; alt operands are mutually exclusive.
Messages and helper APIs are proposed contracts. All requests carry trace IDs; transaction IDs are propagated when allocated. FR-10,11,12,14,16; NFR-02,03,05,06,12

## Page 25

AgentPay - Nexus | Class
Kamburawala K.K.D.S.V. ([REDACTED:student-id]) | Mock Bank and Payment
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
MockBankService
- bankId: String
- principalId: String
+ verifyMandate(m): Boolean
+ checkBalanceAndLimits(a, amount): Boolean
+ authorizePayment(m): PaymentTransaction
Account
- accountId: String; balance: Decimal
- dailyLimit: Decimal; status: Status
- perTxnLimit: Decimal
+ canAuthorize(amount): Boolean
+ debit(amount): void
PaymentTransaction
- transactionId: String; status: Status
- idempotencyKey: String
- amount: Decimal; decisionReason: String
+ authorize(): void
+ decline(reason): void
+ generateReceipt(): String
IdempotencyGuard [proposed]
- requestHash: String
<<atomic unique key claim>>
+ claimOrGet(key, hash): Result
+ rejectConflictingReuse(): void
LedgerEntry [proposed class]
- entryId: String; transactionId: String
- amount: Decimal
- balanceAfter: Decimal
+ recordOnce(transaction): void
Receipt [proposed class]
- receiptId: String; transactionId: String
- totalAmount: Decimal
- issuedAt: DateTime
+ issueForAuthorized(transaction): void
checks account1 0..*
records decision
1
0..*
guarded by 11
records approved debit
1
0..1 issues success receipt
1
0..1
All attributes, method signatures and helper classes are proposed design candidates; named service/domain concepts reuse the overall UML.
Solid line: association with multiplicities; dashed line: dependency. No new inheritance is assumed. Invalid evidence is rejected. New valid requests are authorized or declined deterministically.
