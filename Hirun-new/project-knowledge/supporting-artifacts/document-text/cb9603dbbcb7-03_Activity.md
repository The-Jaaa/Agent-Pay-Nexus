# 03_Activity.pdf

Source SHA-256: `cb9603dbbcb7b1d05eeb0e0cbd76d66d654decf6c52d294dafdcd346f05b3550`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

AgentPay - Nexus | Activity
Dahamsa WKMS ([REDACTED:student-id]) | Merchant and Cart
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
Shopper / Shopping Agent Merchant and Cart Wallet / Mock Bank
Browse catalogue; choose product and
quantity
Update cart selection
Price and stock valid? Reject checkout; return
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
Wallet signs PaymentMandate; Bank
verifies and decides
[yes]
Bound success result valid? Keep order incomplete;
show rejection/pending[no]
Already completed? Return existing order; no
second stock change[yes]
[yes]
Atomically complete order and reduce
inventory
[no]
Emit audit event and return order
confirmation
Invalid or changed terms require renewed Wallet approval. A valid approved CheckoutMandate gates PaymentMandate generation.
Declined/pending/invalid results leave the order incomplete; duplicate success returns the existing order without a stock change.
Merchant revalidates terms before signing; downstream Wallet verification rejects changed evidence. Critical transitions emit redacted audit events.
Revalidate exact terms; bind/sign
approved CheckoutMandate
Terms unchanged and valid?
Renewed approval
required; no approved
mandate[invalid]
[valid and approved]
Approved mandate valid? Reject returned evidence;
no payment mandate[invalid]
[valid and approved]
