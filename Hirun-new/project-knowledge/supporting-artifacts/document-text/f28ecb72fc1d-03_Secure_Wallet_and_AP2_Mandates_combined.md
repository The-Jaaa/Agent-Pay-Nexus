# 03_Secure_Wallet_and_AP2_Mandates_combined.pdf

Source SHA-256: `f28ecb72fc1d53467c12fdbb6f92a26674958b37478fdaf35018e336f50b6533`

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
Shopper
Decide purchase Obtain approved CheckoutMandate;
create/sign PaymentMandate
<<extend>>
[approved & valid]
Merchant
Merchant /
Shopping Agent
Verify incoming checkout evidence Verify schema, signature, expiry,
identity, binding and constraints<<include>>
Wallet owns trusted review and explicit approval/rejection. Merchant revalidates and signs approved CheckoutMandate after approval.
Wallet verifies that mandate before signing PaymentMandate. Merchant/Bank independently verify evidence they receive.
Rejected, expired or changed terms create no approved mandate/payment. Repeated symbols denote the same actor. FR-07,08,09,10,16.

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
PK mandate_id
FK,UQ checkout_id -> CHECKOUT
FK,UQ approval_id -> APPROVAL_REQUEST [proposed]
checkout_hash; schema_version; expires_at
PAYMENT_MANDATE
PK mandate_id
FK,UQ checkout_mandate_id -> CheckoutMandate
FK credential_id -> MOCK_CREDENTIAL
wallet_id; amount; currency; approved_at
schema_version; expires_at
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
0..1
1..*
wallet signature
0..1
1..*
XOR: every SIGNATURE belongs to exactly one shared MANDATE, either CheckoutMandate OR PAYMENT_MANDATE, never both.
An approved CheckoutMandate requires an approved APPROVAL_REQUEST for the same checkout ID/hash. Rejected reviews have no mandate.
Shared metadata and proposed approval FK direction require team review. Keys/cardinalities are conceptual; no implemented tables are claimed.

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
