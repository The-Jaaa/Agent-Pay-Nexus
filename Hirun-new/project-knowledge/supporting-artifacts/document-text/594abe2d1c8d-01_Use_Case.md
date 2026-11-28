# 01_Use_Case.pdf

Source SHA-256: `594abe2d1c8db7f14e1b84317f0ef540f9c2c491b73d9a214092739b75b0b40f`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

AgentPay - Nexus | Use Case
Dahamsa WKMS ([REDACTED:student-id]) | Merchant and Cart
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
Merchant and Cart
Shopping Agent
Discover products Search catalogue<<include>>
Shopper
Manage cart selection Validate current price and stock<<include>>
Shopping Agent
Create checkout Validate current price and stock<<include>>
Mock Bank / Wallet
Handle payment result Complete order and update inventory<<extend>>
[valid success]
Order completion is conditional: validate successful result, checkout/amount/merchant binding and duplicate completion first.
Catalogue/cart changes do not authorize payment. Authorized team members also maintain demo catalogue data (FR-17).
Repeated actor symbols denote the same actor. Requirements: FR-04,05,06,08,10,13,14,16,17; NFR-02,05,06
