# Figure_C.15_Wallet_Class.pdf

Source SHA-256: `de5df11179a1fc2f428b097a78277f6d361bc5f46e86e9b06a43e469fedeab0e`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

AgentPay - Nexus | Class
Seneviratne MVTP ([REDACTED:student-id]) | Secure Wallet and AP2 Mandates
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
WalletService
- walletId: String
- principalId: String
- signingKeyRef: String
+ reviewMandateContents(contents): void
+ obtainApproval(): Boolean
+ obtainUserAuthorizedSignatures(): void
ApprovalRequest [proposed class]
- approvalId: String; status: Status
- checkoutHash: String
- decidedAt: DateTime?
+ approve(exactTerms): void
+ reject(reason): void
CheckoutMandate
- mandateId: String; checkoutHash: String
- approvedPrice: Decimal
- expiresAt: DateTime
+ verifyUserAuthorization(): Boolean
+ matchesCheckout(checkoutJwt): Boolean
PaymentMandate
- mandateId: String; walletId: String
- credentialRef: String
- approvedAt: DateTime
+ bindToCheckout(checkout): void
+ isUserAuthorized(): Boolean
MandateVerifier [proposed]
- schemaVersion: String
<<deterministic verification>>
+ verifySchemaAndSignature(m): Boolean
+ verifyExpiryIdentityBinding(m): Boolean
+ verifyConstraints(m): Boolean
MockCredential [proposed class]
- credentialRef: String
- accountId: String; status: Status
<<mock values only>>
+ isUsable(): Boolean
obtains decision1 0..*
approved decision binds
1
0..1
bound evidence10..1
uses verifier
selected credential
1
0..*
All signatures/helpers are proposed. Merchant signs the Checkout JWT; Shopping Agent prepares both mandate contents; Wallet Trusted Surface obtains user-authorized signatures.
CheckoutMandate and PaymentMandate represent user authorization. The user credential or protected Agent Provider key remains a team or WSO2 decision.
Solid line: association with multiplicities; dashed open arrow: dependency. Approval persistence and FK direction require team review.
