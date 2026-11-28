# 01_Use_Case.pdf

Source SHA-256: `6606d272efe5d5bfbb82e20b7f37bdbcfe1b5015e08ea65f7cfaa48a478f6154`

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
Obtain approved CheckoutMandate;
create/sign PaymentMandate
<<extend>>
[approved & valid]
Merchant
Merchant /
Shopping Agent
Verify incoming checkout evidence Verify schema, signature, expiry,
identity, binding and constraints<<include>>
One Decide purchase use case displays exact terms (include) and obtains explicit approval/rejection.
Obtain approved CheckoutMandate/create-sign PaymentMandate extends that same decision only [approved & valid]. Merchant signs approved checkout evidence.
Wallet verifies the approved mandate before payment evidence; rejection/expiry/changed terms cannot authorize payment. FR-07,08,09,10,16.
