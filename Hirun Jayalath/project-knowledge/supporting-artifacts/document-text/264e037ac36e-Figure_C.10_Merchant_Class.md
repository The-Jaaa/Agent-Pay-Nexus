# Figure_C.10_Merchant_Class.pdf

Source SHA-256: `264e037ac36e65576933f26c78b97b544ac14eb07d7d1cf227465ff49bfccb1e`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

AgentPay - Nexus | Class
Dahamsa WKMS ([REDACTED:student-id]) | Merchant and Cart
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
MerchantService
- merchantId: String
- principalId: String
- catalogueVersion: String
+ searchCatalogue(criteria): Product[]
+ createCheckout(item, qty): Checkout
+ createSignedCheckoutJWT(checkout): String
+ verifyCheckoutMandate(mandate): Boolean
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
Proposed signatures. MerchantService creates and signs the Checkout JWT and verifies the user-authorized CheckoutMandate against the original JWT.
Shopping Agent prepares mandate content; Wallet Trusted Surface obtains user-authorized signatures. Payment signing credential ownership remains unresolved.
Result validation gates a single order/inventory commit. Solid line: association with multiplicities; dashed open arrow: dependency.
