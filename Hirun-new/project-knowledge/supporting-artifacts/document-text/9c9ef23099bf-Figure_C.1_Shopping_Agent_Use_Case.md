# Figure_C.1_Shopping_Agent_Use_Case.pdf

Source SHA-256: `9c9ef23099bfec8e5793dc9a713c1e535ac229780ec20c273d0b4235c05f5ec9`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

AgentPay - Nexus | Use Case
Jayalath J.H.P.H.K. ([REDACTED:student-id]) | Conversational Shopping Agent
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
Conversational Shopping Agent
Shopper
Submit shopping request Store original intent
and constraints<<include>>
Shopper
Find products Search Merchant catalogue<<include>>
Merchant
Shopper
View request, checkout
and payment progress Stream status updates<<include>>
Shopper
Prepare Checkout and Payment
Mandate content
Request Trusted Surface
review and signing<<include>>
Wallet
Shopping Agent records intent, queries Merchant, receives the merchant-signed Checkout JWT, assembles Checkout and Payment Mandate content, and passes it to Wallet.
Wallet acts as the Trusted Surface: it displays the exact terms and obtains user-authorized signatures. The Agent does not approve the purchase or own the user signing credential.
Repeated actor symbols denote the same actor. FR-02,03,04,07,08,09,14,16; NFR-02,03,08,11,12,13
