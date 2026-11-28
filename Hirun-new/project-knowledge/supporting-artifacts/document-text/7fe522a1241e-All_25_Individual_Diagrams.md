# All_25_Individual_Diagrams.pdf

Source SHA-256: `7fe522a1241e6158682f2ac6de5e02a3b32af0e33ada4479e463bed20fca95ab`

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
Request trusted checkout review Review exact terms and decide<<include>>
Wallet
Merchant owns catalogue and checkout validation. Wallet owns consent and signing; Shopping Agent only orchestrates.
Role access and structured audit emission apply throughout. Changed checkout terms require a fresh review.
Repeated actor symbols denote the same actor. Requirements: FR-02,03,04,07,14,16; NFR-02,03,08,11,12,13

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
Each failure exit ends this attempt; clarification or changed terms start a new attempt with renewed review.
Critical transitions emit redacted append-only audit events. Role checks and deterministic controls apply. Requirements: FR-02,03,04,07,14,16; NFR-02,03,08,11,12,13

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
MerchantCatalogue [interface]
<<external Merchant responsibility>>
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
Manage cart selection Validate current price and stock<<include>>
Shopping Agent
Create checkout Validate current price and stock<<include>>
Mock Bank / Wallet
Handle payment result Complete order and update inventory<<extend>>
[valid success]
Order completion is conditional: validate successful result, checkout/amount/merchant binding and duplicate completion first.
Catalogue/cart changes do not authorize payment. Authorized team members also maintain demo catalogue data (FR-17).
Repeated actor symbols denote the same actor. Requirements: FR-04,05,06,08,10,13,14,16,17; NFR-02,05,06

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
FK cart_id -> CART [proposed]
merchant_id; quantity; total_amount
unit_price_snapshot; currency; expires_at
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
Proposed baseline cart has at most one selected product; each checkout snapshots one product and quantity (FR-06).
Stock decreases only with valid successful payment, atomically with one order completion. Cart changes require a new checkout/review.
Notation: endpoint min..max cardinalities; PK primary key, FK foreign key, UQ unique. All schema details are design candidates.

## Page 8

AgentPay - Nexus | Activity
Dahamsa WKMS ([REDACTED:student-id]) | Merchant and Cart
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
Shopper / Shopping Agent Merchant and Cart Wallet / Mock Bank
Browse catalogue; choose product and
quantity
Update cart selection
Current price and stock valid? Reject checkout; return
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
Mock Bank: verify mandate and decide
payment
[yes]
Valid successful result with
matching binding?
Keep order incomplete;
show rejection/pending[no]
Already completed for
transaction/key?
Return existing order; no
second stock change[yes]
[yes]
Atomically complete order and reduce
inventory
[no]
Emit audit event and return order
confirmation
Each failure exit ends this attempt; clarification or changed terms start a new attempt with renewed review.
Critical transitions emit redacted append-only audit events. Role checks and deterministic controls apply. Requirements: FR-04,05,06,08,10,13,14,16,17; NFR-02,05,06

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
bindApprovedCheckout(approval, checkoutHash)
signed CheckoutMandate
createPaymentMandate(); signByWallet()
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
Solid filled arrow: call; dashed open arrow: return. Thin rectangles: execution; alt operands are mutually exclusive.
Messages and helper APIs are proposed contracts. All requests carry trace IDs; transaction IDs are propagated when allocated. FR-04,05,06,08,10,13,14,16,17; NFR-02,05,06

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
All attributes, method signatures and helper classes are proposed design candidates; named service/domain concepts reuse the overall UML.
Solid line: association with multiplicities; dashed line: dependency. No new inheritance is assumed. Order completion is conditional: validate successful result, checkout/amount/merchant binding and duplicate completion first.

## Page 11

AgentPay - Nexus | Use Case
Seneviratne MVTP ([REDACTED:student-id]) | Secure Wallet and AP2 Mandates
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
Secure Wallet and AP2 Mandates
Shopping Agent
Review checkout Verify merchant terms<<include>>
Shopper
Decide purchase Display exact terms and constraints<<include>>
Shopper
Decide purchase Bind and sign approved mandates<<extend>>
[approved & valid]
Merchant
Merchant / Mock
Bank
Verify received mandate Verify schema, signature, expiry,
identity, binding and constraints<<include>>
A review may be rejected or expire. No approved CheckoutMandate or PaymentMandate is created on that path.
Merchant signs checkout evidence; Wallet signs payment evidence after explicit consent. Verification is deterministic.
Repeated actor symbols denote the same actor. Requirements: FR-01,07,08,09,10,14,16; NFR-01,02,03,08,12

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
PK mandate_id
FK,UQ checkout_id -> CHECKOUT
FK,UQ approval_id -> APPROVAL_REQUEST [proposed]
checkout_hash; signature_ref; expires_at
PAYMENT_MANDATE
PK mandate_id
FK,UQ checkout_mandate_id -> CheckoutMandate
FK credential_id -> MOCK_CREDENTIAL
wallet_id; amount; approved_at
signature_ref; schema_version; expires_at
MOCK_CREDENTIAL
PK credential_id
FK wallet_id -> WALLET [external]
account_id [external ref]; credential_ref
credential_type; status
SIGNATURE
PK signature_id
FK mandate_id -> MANDATE [shared metadata]
key_ref; algorithm; signature_value
signed_at
review attempts1 0..*
approved decision binds
1
0..1
authorizes 10..1
selected credential
1
0..*
merchant signature
1
1..*
wallet signature
1
1..*
Mandate/signature attributes include shared MANDATE metadata (schema, issuer, issued/expiry times, binding).
SIGNATURE is linked to either mandate through its shared MANDATE key, not to both at once. Only approved valid reviews bind CheckoutMandate.
Notation: endpoint min..max cardinalities; PK primary key, FK foreign key, UQ unique. All schema details are design candidates.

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
Approved and exact terms
still valid?
Record rejected/expired
review; no mandates[rejected / expired]
Record approval bound to exact
checkout hash
[approved]
Merchant: bind/sign approved
CheckoutMandate
Create/sign bound PaymentMandate
with mock credential
Receiving service: independently verify
mandate
Mandate valid? Return structured
rejection; emit audit[invalid]
Accept for deterministic processing;
emit audit
[valid]
Each failure exit ends this attempt; clarification or changed terms start a new attempt with renewed review.
Critical transitions emit redacted append-only audit events. Role checks and deterministic controls apply. Requirements: FR-01,07,08,09,10,14,16; NFR-01,02,03,08,12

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
revalidateTerms(); signByMerchant()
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
Solid filled arrow: call; dashed open arrow: return. Thin rectangles: execution; alt operands are mutually exclusive.
Messages and helper APIs are proposed contracts. All requests carry trace IDs; transaction IDs are propagated when allocated. FR-01,07,08,09,10,14,16; NFR-01,02,03,08,12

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
All attributes, method signatures and helper classes are proposed design candidates; named service/domain concepts reuse the overall UML.
Solid line: association with multiplicities; dashed line: dependency. No new inheritance is assumed. A review may be rejected or expire. No approved CheckoutMandate or PaymentMandate is created on that path.

## Page 16

AgentPay - Nexus | Use Case
Udeshika P S ([REDACTED:student-id]) | Audit, Transaction and Monitoring
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
Audit, Transaction and Monitoring
All source
components
Receive audit event Validate required fields<<include>>
All source
components
Store valid audit event Append immutable record<<include>>
Authorized team
member
Search transaction timeline Inspect verification and errors<<extend>>
[details requested]
Authorized team
member
Monitor component health Read health status<<include>>
Component health
endpoints
Search results are read-only. There is no audit update/delete use case. Invalid events return a structured rejection.
Trace IDs are required; transaction IDs are preserved whenever allocated. Never log secrets or complete credentials.
Repeated actor symbols denote the same actor. Requirements: FR-14,15,17; NFR-01,03,07,12,13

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
1
0..1
derived grouping
0..*
0..*
AUDIT_EVENT is append-only. Trace IDs are required; pre-payment and health events may have null transaction/session references.
Views are conceptual query projections, not new mandatory tables. Health data is operational; no audit update/delete is modeled.
Notation: endpoint min..max cardinalities; PK primary key, FK foreign key, UQ unique. All schema details are design candidates.

## Page 18

AgentPay - Nexus | Activity
Udeshika P S ([REDACTED:student-id]) | Audit, Transaction and Monitoring
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
Source component Audit service / store Authorized dashboard user
Emit redacted event with trace, actor,
action and outcome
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
Each failure exit ends this attempt; clarification or changed terms start a new attempt with renewed review.
Critical transitions emit redacted append-only audit events. Role checks and deterministic controls apply. Requirements: FR-14,15,17; NFR-01,03,07,12,13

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
Wallet
Process verified new request Check account, balance and limits<<include>>
Wallet
Handle repeated request Return prior result without execution<<include>>
Wallet
Return payment decision Issue success receipt<<extend>>
[authorized]
Merchant
Invalid evidence is rejected. New valid requests are authorized or declined deterministically.
Repeated keys with the same payload return the existing result; key reuse with a changed payload is rejected.
Repeated actor symbols denote the same actor. Requirements: FR-10,11,12,14,16; NFR-02,03,05,06,12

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
Projection of PAYMENT_TRANSACTION
Atomic key claim, no second transaction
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
Single simulated debit-entry model follows the overall ER. Ledger and receipt are optional until authorization succeeds.
Atomic unique key + request hash prevent races/replay; same key and same payload returns prior result; changed payload is rejected.
Notation: endpoint min..max cardinalities; PK primary key, FK foreign key, UQ unique. All schema details are design candidates.

## Page 23

AgentPay - Nexus | Activity
Kamburawala K.K.D.S.V. ([REDACTED:student-id]) | Mock Bank and Payment
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
Wallet Mock Bank Ledger / result store
Submit payment evidence, trace ID and
idempotency key
Verify schema, signature, expiry,
identity and binding
Evidence valid? Reject invalid evidence
without debit[invalid]
Atomically claim key; compare request
hash
[valid]
New key? Same payload: prior
result; changed: conflict[existing]
Check account status, balance and
spending limits
[new]
Account, balance and limits
valid?
Record decline and
structured reason; no
ledger[invalid]
Atomically authorize, debit once and
write ledger entry
[valid]
Store one decision and receipt linked to
transaction
Emit redacted audit event with
trace/transaction IDs
Receive result; Merchant validates
before completion
Each failure exit ends this attempt; clarification or changed terms start a new attempt with renewed review.
Critical transitions emit redacted append-only audit events. Role checks and deterministic controls apply. Requirements: FR-10,11,12,14,16; NFR-02,03,05,06,12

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
