# 04_Sequence.pdf

Source SHA-256: `d3a68b6a867cd34cf059689559df2203ab98bbd922cb300a230c38c791332a58`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

AgentPay - Nexus | Sequence
Seneviratne MVTP ([REDACTED:student-id]) | Secure Wallet and AP2 Mandates
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
alt
alt
alt
shopper: User wallet: WalletService merchant: MerchantService bank: MockBankService audit: AuditService
reviewCheckout(checkout, signedMerchantTerms)
verifyMandate(schema, signature, expiry, identity,
binding)
[checkout evidence valid]
displayExactTerms(item, merchant, amount, expiry,
constraints)
approve OR reject
[explicit approval; unchanged valid terms]
recordApproval(exactCheckoutHash)
bindApprovedCheckout(approval, checkoutHash)
revalidateTerms(); sign approved CheckoutMandate only
if unchanged
approved CheckoutMandate OR renewedReviewRequired
[approved CheckoutMandate verified]
createPaymentMandate(approval, credentialRef);
signByWallet()
authorizePayment(paymentMandate, idempotencyKey)
verifyMandate(schema, signature, expiry, identity,
binding, constraints)
verified payment decision OR structured rejection
collectEvent(APPROVAL_AND_PAYMENT_OUTCOME, traceId, txId?)
display payment status / receipt
[merchant terms changed or invalid]
freshReviewRequired; no PaymentMandate
[rejected / expired]
recordRejectedReview(); no approved mandates
collectEvent(USER_REJECTED, traceId)
purchase not authorized
[checkout evidence invalid]
collectEvent(MANDATE_REJECTED, traceId)
structured validation failure; no mandate creation
Pre-approval signedMerchantTerms are checkout evidence, not an approved CheckoutMandate. Merchant signing is approval-dependent.
Wallet verifies returned CheckoutMandate before PaymentMandate creation. Rejection/expiry/changed terms cannot authorize payment.
Proposed operation contracts; Merchant revalidation must return freshReviewRequired rather than signing changed terms.
verify approved CheckoutMandate: signature, expiry,
identity, binding
