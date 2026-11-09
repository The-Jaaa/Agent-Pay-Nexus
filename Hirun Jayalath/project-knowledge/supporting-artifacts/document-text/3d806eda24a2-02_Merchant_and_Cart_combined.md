# 02_Merchant_and_Cart_combined.pdf

Source SHA-256: `3d806eda24a2e5b706673b14952673368a26ef589488433ce4687163d14f035f`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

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

## Page 2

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

## Page 3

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

## Page 4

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

## Page 5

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
