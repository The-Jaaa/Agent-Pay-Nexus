# Overall_Sequence_Approval_Corrected.pdf

Source SHA-256: `7e90cf42630a8bafabc725f9f005409212c7009b6bea4f18444203f091d5e241`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

AgentPay - Nexus: Agent-Assisted Purchase and Payment
Primary human-present flow with AP2 checkout evidence, wallet approval, payment authorization, and audit
User
shoppingAgent
: ShoppingAgent
merchantService
: MerchantService
walletService
: WalletService
mockBankService
: MockBankService
auditService
: AuditService
startShoppingSession(purchaseRequest)
searchCatalogue(criteria)
matchingProducts(merchant, price, availability)
presentProductOptions(results)
selectProduct(productId, quantity)
createCheckout(selection)
collectEvent(CHECKOUT_CREATED)
checkout + signedMerchantTerms
reviewCheckout(checkout, signedMerchantTerms)
alt [merchant checkout evidence valid]
displayExactTerms(item, merchant, amount, expiry, constraints)
approveOrReject(exactCheckoutHash)
collectEvent(USER_APPROVED)
authorizePayment(paymentMandate, idempotencyKey)
alt [payment approved]
collectEvent(PAYMENT_APPROVED)
paymentApproved(receipt)
paymentConfirmed(receipt)
completeOrderIfValidSuccess(paymentResult)
collectEvent(ORDER_COMPLETED)
orderConfirmation(orderId, receipt)
showConfirmation(orderId, receipt)
[payment declined or pending]
collectEvent(PAYMENT_REJECTED)
paymentRejected(code, reason, retryable)
paymentFailedOrPending(status)
showActionableFailure(reason, retryable)
[merchant checkout evidence invalid, altered, or expired]
collectEvent(MANDATE_REJECTED)
checkoutEvidenceRejected(code, reason)
showValidationFailure(reason)
Solid arrows = calls / commands | Dashed arrows = meaningful returns | alt = mutually exclusive outcomes
alt [explicit approval received for exact unchanged terms] recordApproval(exactCheckoutHash)
bindApprovedCheckout(approval,
exactCheckoutHash)
revalidate terms; sign approved CheckoutMandate only
if unchanged
approved CheckoutMandate OR
freshReviewRequired
verify approved CheckoutMandate: signature, expiry,
binding
alt [approved CheckoutMandate verified; exact terms unchanged]
[changed / invalid approved checkout evidence]
freshReviewRequired; no PaymentMandate/payment
show fresh review required
[rejected / approval expired]
collectEvent(USER_REJECTED_OR_EXPIRED, traceId)
purchase not authorized; no approved mandates
interpretIntent(request)
validatePriceAndStock(checkout)
signMerchantCheckoutEvidence(terms)
verifyCheckoutEvidence(schema, signature, expiry,
identity, binding)
createPaymentMandate(approvedCheckoutMandate,
approval, credentialRef)
verifyMandate(paymentMandate)
detectDuplicate(idempotencyKey)
checkBalanceAndLimits(account, amount)
recordLedgerEntry() + generateReceipt()
Merchant validates exact approved terms before signing; Wallet verifies returned mandate before payment.
completeOrderIfValidSuccess validates result authenticity/binding and duplicate completion before inventory mutation.
Conceptual contracts; delegated purchasing is outside baseline. Original local sequence preserved separately.
