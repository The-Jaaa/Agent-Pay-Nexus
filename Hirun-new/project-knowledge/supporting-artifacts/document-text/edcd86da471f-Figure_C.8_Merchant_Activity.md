# Figure_C.8_Merchant_Activity.pdf

Source SHA-256: `edcd86da471fb5477f8c3a8ceebe8fcf95e5514f327509325d9571b08300e7bc`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

AgentPay - Nexus | Activity
Dahamsa WKMS ([REDACTED:student-id]) | Merchant and Cart
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
Shopper / Shopping Agent Merchant and Cart
[no]
Wallet / Mock Bank
Reject evidence; no
payment
Browse catalogue; choose product and
quantity
Update cart selection
Price and stock valid? Reject checkout; return
updated terms[invalid]
Create expiring checkout snapshot;
sign Checkout JWT
[valid]
Shopping Agent prepares mandate
content; Wallet displays exact terms
User approval obtained and
content unchanged?
Return rejection; no
payment execution[no]
Submit PaymentMandate; Bank verifies
and decides
[yes]
Bound success result valid? Keep order incomplete;
show rejection/pending
Already completed? Return existing order; no
second stock change[yes]
[yes]
Atomically complete order and reduce
inventory
[no]
Emit audit event and return order
confirmation
Merchant signs the Checkout JWT before approval; Shopping Agent prepares both mandate contents and Wallet obtains user-authorized signatures.
Merchant verifies the CheckoutMandate against the original Checkout JWT. Bank verifies the submitted PaymentMandate; its credential/key allocation remains unresolved.
Declined, pending, invalid and replay outcomes preserve one order/inventory commit and emit redacted audit events.
Merchant verifies CheckoutMandate
against signed Checkout JWT
User-authorized
CheckoutMandate received?
Request renewed review;
no payment[invalid]
[valid and approved]
User-authorized
PaymentMandate available?
[valid and approved]
Label[Invalid}
