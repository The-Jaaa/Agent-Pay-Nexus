# 05_Mock_Bank_and_Payment_combined.pdf

Source SHA-256: `f16adce653d36f4aeb24fe4843b1fc803088d993863a3e6708ee419903c3d36e`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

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

## Page 2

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

## Page 3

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

## Page 4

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

## Page 5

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
