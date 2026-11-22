# 02_Merchant_and_Cart_combined.pdf

Source SHA-256: `8bdc524b3e8204d57dc0c790d1b5731f75fdffde271baa13c4e342fc3e49c51c`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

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

## Page 3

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
