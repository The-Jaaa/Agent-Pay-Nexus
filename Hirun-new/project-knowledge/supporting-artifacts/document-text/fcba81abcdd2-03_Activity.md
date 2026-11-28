# 03_Activity.pdf

Source SHA-256: `fcba81abcdd22567d473f5eec462c1800e15e42f12aa6ce7d0956809902a0c63`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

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
