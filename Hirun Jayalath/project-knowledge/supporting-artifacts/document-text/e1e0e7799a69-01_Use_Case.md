# 01_Use_Case.pdf

Source SHA-256: `e1e0e7799a693484657defca102aa4eb746e317e0e78eea29469d1b334d17500`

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
Decide purchase Bind and sign approved mandates<<extend>>
[approved & valid]
Merchant
Merchant / Mock
Bank
Verify received mandate Verify schema, signature, expiry,
identity, binding and constraints<<include>>
A review may be rejected or expire. No approved CheckoutMandate or PaymentMandate is created on that path.
Merchant signs checkout evidence; Wallet signs payment evidence after explicit consent. Verification is deterministic.
Repeated actor symbols denote the same actor. Requirements: FR-01,07,08,09,10,14,16; NFR-01,02,03,08,12
