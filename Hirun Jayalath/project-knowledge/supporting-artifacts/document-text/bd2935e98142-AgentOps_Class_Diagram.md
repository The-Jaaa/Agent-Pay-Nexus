# AgentOps_Class_Diagram.pdf

Source SHA-256: `bd2935e981429a7b33c576069c3e0c534cdf6dfe9108e24e260aa9ab8f5aa479`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

ShoppingAgent
- agentId: String
- principalId: String
- provider: String
- protocolVersion: String
+ interpretIntent(request): Constraints
+ searchProducts(criteria): Product[]
+ requestCheckout(selection): Checkout
+ streamProgress(sessionId): void
MerchantService
- merchantId: String
- principalId: String
- catalogueVersion: String
+ searchCatalogue(criteria): Product[]
+ validatePriceAndStock(checkout): Boolean
+ createCheckout(item, quantity): Checkout
+ completeOrder(result): Order
WalletService
- walletId: String
- principalId: String
- signingKeyRef: String
+ reviewCheckout(checkout): void
+ obtainApproval(): Boolean
+ createPaymentMandate(): PaymentMandate
+ verifyMandate(mandate): Boolean
MockBankService
- bankId: String
- principalId: String
+ verifyMandate(mandate): Boolean
+ checkBalanceAndLimits(account, amount): Boolean
+ detectDuplicate(idempotencyKey): Boolean
+ authorizePayment(mandate): PaymentTransaction
AuditService
- auditStoreId: String
- retentionMode: AppendOnly
+ collectEvent(event): void
+ searchByTrace(traceId): AuditEvent[]
+ buildTimeline(transactionId): AuditEvent[]
+ getServiceHealth(): ServiceStatus[]
User
- userId: String
- displayName: String
- role: UserRole
- status: IdentityStatus
+ authenticate(): Boolean
+ hasPermission(action): Boolean
+ startShoppingSession(): ShoppingSession
ShoppingSession
- sessionId: String
- originalIntent: String
- constraints: Map
- status: SessionStatus
- traceId: String
+ recordRequest(request): void
+ updateProgress(status): void
+ close(): void
Product
- productId: String
- name: String
- unitPrice: Decimal
- stockQuantity: Integer
- availability: ProductStatus
+ isAvailable(quantity): Boolean
+ reserve(quantity): Boolean
Checkout
- checkoutId: String
- transactionId: String
- quantity: Integer
- total: Decimal
- expiresAt: DateTime
- status: CheckoutStatus
+ calculateTotal(): Decimal
+ validateCurrentTerms(): Boolean
+ expire(): void
Order
- orderId: String
- status: OrderStatus
- total: Decimal
- completedAt: DateTime
+ complete(payment): void
+ reject(reason): void
<> Mandate
# mandateId: String
# schemaVersion: String
# issuedAt: DateTime
# expiresAt: DateTime
# checkoutHash: String
# signature: String
+ verifySignature(): Boolean
+ isExpired(): Boolean
+ validateBinding(checkout): Boolean
CheckoutMandate
- merchantId: String
- itemSummary: String
- approvedPrice: Decimal
+ signByMerchant(): void
+ matchesCheckout(checkout): Boolean
PaymentMandate
- walletId: String
- credentialRef: String
- approvedAt: DateTime
- constraints: Map
+ bindToCheckout(checkout): void
+ signByWallet(): void
Account
- accountId: String
- ownerId: String
- balance: Decimal
- dailyLimit: Decimal
- status: AccountStatus
+ canAuthorize(amount): Boolean
+ debit(amount): void
PaymentTransaction
- transactionId: String
- idempotencyKey: String
- amount: Decimal
- status: PaymentStatus
- decisionReason: String
- receiptId: String
+ authorize(): void
+ decline(reason): void
+ recordLedgerEntry(): void
+ generateReceipt(): String
AuditEvent
- eventId: String
- traceId: String
- transactionId: String
- actor: String
- action: String
- timestamp: DateTime
- outcome: String
+ validateRequiredFields(): Boolean
+ markImmutable(): void
queries
submits mandates
submits payment
starts
1
0..*
manages
1
0..*
catalogues
1
0..*
creates
1
0..*
contains
0..*
1
manages
1
0..*
produces
1
0..1
evidenced by
1 1
verifies
1
0..*
1
0..*
holds
1
0..*
records
1
0..*
authorizes
1
1
settles
1
0..1
stores
1
0..*
AgentPay - Nexus (AgentOps) - UML Class Diagram
Proposal-based domain and component model | AP2 checkout evidence, wallet approval, deterministic mock payment, and append-only audit
Visibility: + public - private # protected | Solid arrow: association Dashed arrow: dependency Hollow diamond: aggregation Filled diamond: composition Hollow triangle: generalization
