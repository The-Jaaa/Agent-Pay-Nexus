# 04_Sequence.pdf

Source SHA-256: `becf5a7428f94090367f0e3a0213f33ea303b1067f5e685fc69d7726c6eb299d`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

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
