# 01_Use_Case.pdf

Source SHA-256: `ce8c80f329f922390befd8507b791ea32c5c18bb06f1c3ccdfbc04099d18e2b0`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

AgentPay - Nexus | Use Case
Kamburawala K.K.D.S.V. ([REDACTED:student-id]) | Mock Bank and Payment
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
Mock Bank and Payment
Wallet
Process mock payment request Verify payment evidence<<include>>
Wallet
Process verified new request Check account, balance and limits<<include>>
Wallet
Handle repeated request Return prior result without execution<<include>>
Wallet
Return payment decision Issue success receipt<<extend>>
[authorized]
Merchant
Invalid evidence is rejected. New valid requests are authorized or declined deterministically.
Repeated keys with the same payload return the existing result; key reuse with a changed payload is rejected.
Repeated actor symbols denote the same actor. Requirements: FR-10,11,12,14,16; NFR-02,03,05,06,12
