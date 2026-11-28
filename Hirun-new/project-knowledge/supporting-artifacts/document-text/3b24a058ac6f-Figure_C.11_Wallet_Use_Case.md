# Figure_C.11_Wallet_Use_Case.pdf

Source SHA-256: `3b24a058ac6f7b84a9dc06bf9e19f5101dbc0e0b5ca1ed51ebf1732e63fa6b58`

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
Obtain user-authorized signatures for
closed Checkout and Payment Mandates
<<extend>>
[approved & valid]
Shopping Agent
Merchant /
Shopping Agent
Verify incoming checkout evidence Verify schema, signature, expiry,
identity, binding and constraints<<include>>
One Decide purchase use case displays exact terms (include) and obtains explicit approval/rejection.
Shopping Agent prepares both closed mandate contents from the merchant-signed Checkout JWT. This use case extends the decision only [approved & valid] to obtain user-authorized signatures.
Wallet is the Trusted Surface; the signing credential/key remains a team or WSO2 decision. Rejection, expiry or changed terms cannot authorize payment. FR-07,08,09,10,16.
