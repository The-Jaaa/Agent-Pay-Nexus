# Figure_C.14_Wallet_Sequence.pdf

Source SHA-256: `e25cf38d26e58f5dc6a88b485a178bffba2f560bdbb528acb82cdceaf6bb01e8`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

AgentPay - Nexus | Sequence
Seneviratne MVTP ([REDACTED:student-id]) | Secure Wallet and AP2 Mandates
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
alt
alt
alt
shopper: User wallet: WalletService merchant: MerchantService bank: MockBankService audit: AuditService
reviewMandateContents(preparedByShoppingAgent,
merchantSignedCheckoutJWT)
verifyCheckoutJWT(signature, expiry, identity,
contentBinding)
[Checkout JWT and mandate content valid]
displayExactTerms(item, merchant, amount, expiry,
constraints)
approve OR reject
[explicit approval; unchanged valid terms]
recordApproval(exactCheckoutHash);
obtainUserAuthorizedSignatures()
submit user-authorized CheckoutMandate via Shopping
Agent
verify signature and checkout_hash against Merchant
Checkout JWT
Checkout Receipt: accepted OR rejection
[CheckoutMandate accepted; user-authorized PaymentMandate available]
selectUserAuthorizedPaymentMandate(credentialRoleUnresolved)
submitPaymentMandate(paymentMandate, idempotencyKey)
verify PaymentMandate(schema, signature, expiry,
binding, constraints)
verified payment decision OR structured rejection
collectEvent(APPROVAL_AND_PAYMENT_OUTCOME, traceId, txId?)
display payment status / receipt
[merchant terms changed or invalid]
freshReviewRequired; no user-authorized mandates or
payment
[rejected / expired]
recordRejectedReview(); no user-authorized mandates
collectEvent(USER_REJECTED, traceId)
purchase not authorized
[checkout evidence invalid]
collectEvent(MANDATE_REJECTED, traceId)
structured validation failure; no user-authorized mandate
The Shopping Agent prepares both closed mandate contents from the merchant-signed Checkout JWT before Trusted Surface review.
After explicit approval, Wallet obtains user-authorized signatures and returns the mandates to the Shopping Agent. Merchant verifies CheckoutMandate; payment-side roles verify PaymentMandate.
The local user credential or Agent Provider signing key remains a team or WSO2 decision; no Wallet, Shopping Agent or Credential Provider identity is assumed.
verify approved CheckoutMandate: signature, expiry,
identity, binding
