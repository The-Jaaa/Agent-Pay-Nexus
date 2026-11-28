# 05_Mock_Bank_and_Payment_combined.pdf

Source SHA-256: `741786938bcdfc2e6febeeb7964a94d57fc4174241bc0f61b476b8e6dd458ae1`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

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

## Page 3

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
