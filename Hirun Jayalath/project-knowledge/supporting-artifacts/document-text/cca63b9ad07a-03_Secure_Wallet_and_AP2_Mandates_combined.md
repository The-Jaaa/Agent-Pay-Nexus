# 03_Secure_Wallet_and_AP2_Mandates_combined.pdf

Source SHA-256: `cca63b9ad07ac20f5a0ebc826d97dc8f2fea67d4e868bc6d12af5b419b614117`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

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

## Page 2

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

## Page 3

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

## Page 4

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

## Page 5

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
