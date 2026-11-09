# 01_Use_Case.pdf

Source SHA-256: `bbb8393930c15aaab1fe42392c3ad16601ae1e2f38422a2ab993b76fcc847855`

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
Decide purchase Obtain approved CheckoutMandate;
create/sign PaymentMandate
<<extend>>
[approved & valid]
Merchant
Merchant /
Shopping Agent
Verify incoming checkout evidence Verify schema, signature, expiry,
identity, binding and constraints<<include>>
Wallet owns trusted review and explicit approval/rejection. Merchant revalidates and signs approved CheckoutMandate after approval.
Wallet verifies that mandate before signing PaymentMandate. Merchant/Bank independently verify evidence they receive.
Rejected, expired or changed terms create no approved mandate/payment. Repeated symbols denote the same actor. FR-07,08,09,10,16.
