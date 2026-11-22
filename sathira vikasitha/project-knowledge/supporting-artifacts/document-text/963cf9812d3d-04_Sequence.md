# 04_Sequence.pdf

Source SHA-256: `963cf9812d3d974de25d7936e740b1312d44476f621cdc921119da2ccfeb0264`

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
revalidateTerms(); signByMerchant()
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
Solid filled arrow: call; dashed open arrow: return. Thin rectangles: execution; alt operands are mutually exclusive.
Messages and helper APIs are proposed contracts. All requests carry trace IDs; transaction IDs are propagated when allocated. FR-01,07,08,09,10,14,16; NFR-01,02,03,08,12
