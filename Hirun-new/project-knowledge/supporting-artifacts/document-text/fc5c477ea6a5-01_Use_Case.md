# 01_Use_Case.pdf

Source SHA-256: `fc5c477ea6a53f171bd316b02095ab2827d2786e067d0449517328035052bc99`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

AgentPay - Nexus | Use Case
Dahamsa WKMS ([REDACTED:student-id]) | Merchant and Cart
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
Merchant and Cart
Shopping Agent
Discover products Search catalogue<<include>>
Shopper
Manage cart selection
Validate current price and stock
<<include>>
Shopping Agent
Create checkout
<<include>>
Wallet
Handle payment result Complete order and update inventory<<extend>>
[valid success]
One shared price/stock validation use case is included by cart selection and checkout creation. Include arrows point to the shared function; valid-success extension points to result handling.
Mock Bank provides the bound payment result; Wallet can relay that result (Bank Activity). These are independent systems, shown as separate actors, not a combined role.
Repeated Shopping Agent drawings represent the same actor. Merchant validates binding/status and completes each order once; replay returns the existing order with no second stock update. FR-04,05,06,13,16; NFR-05.
Mock Bank
