# 01_Conversational_Shopping_Agent_combined.pdf

Source SHA-256: `e4063149909cff6cf9453f0e0faa35042be70493c4cb7739644df4a67b51e81e`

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
