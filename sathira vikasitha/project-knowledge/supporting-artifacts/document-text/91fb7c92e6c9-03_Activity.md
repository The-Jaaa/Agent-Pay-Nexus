# 03_Activity.pdf

Source SHA-256: `91fb7c92e6c9c24edb86cf18e00713a224aa7d370f02c1c1e1043f09abeaa688`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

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
