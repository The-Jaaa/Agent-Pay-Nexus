# 03_Activity.pdf

Source SHA-256: `dd9e9855dda5488014d1678f721c6f3532b9f5a80f81a64095ab010a738d5c48`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

AgentPay - Nexus | Activity
Dahamsa WKMS ([REDACTED:student-id]) | Merchant and Cart
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
Shopper / Shopping Agent Merchant and Cart Wallet / Mock Bank
Browse catalogue; choose product and
quantity
Update cart selection
Current price and stock valid? Reject checkout; return
updated terms[invalid]
Create expiring checkout snapshot;
sign terms
[valid]
Wallet: display exact terms; obtain
explicit decision
Approved and evidence
valid?
Return rejection; no
payment execution[no]
Mock Bank: verify mandate and decide
payment
[yes]
Valid successful result with
matching binding?
Keep order incomplete;
show rejection/pending[no]
Already completed for
transaction/key?
Return existing order; no
second stock change[yes]
[yes]
Atomically complete order and reduce
inventory
[no]
Emit audit event and return order
confirmation
Each failure exit ends this attempt; clarification or changed terms start a new attempt with renewed review.
Critical transitions emit redacted append-only audit events. Role checks and deterministic controls apply. Requirements: FR-04,05,06,08,10,13,14,16,17; NFR-02,05,06
