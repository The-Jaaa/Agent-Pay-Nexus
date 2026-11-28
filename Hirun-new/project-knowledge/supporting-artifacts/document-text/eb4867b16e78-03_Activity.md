# 03_Activity.pdf

Source SHA-256: `eb4867b16e785d0ee2d2ac6058b098261a50e00c334a6b7be121e4a0cc62f4f1`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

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
