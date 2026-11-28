# AgentOps_Sequence_Diagram.pdf

Source SHA-256: `72244ce45eba5a7a2599fb11431c737c049bb3be246332a3316f96e641cf8cd9`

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
interpretIntent(request)
searchCatalogue(criteria)
matchingProducts(merchant, price, availability)
presentProductOptions(results)
selectProduct(productId, quantity)
createCheckout(selection)
validatePriceAndStock(checkout)
signByMerchant()
collectEvent(CHECKOUT_CREATED)
checkout + signedCheckoutMandate
reviewCheckout(checkout, checkoutMandate)
verifyMandate(schema, signature, expiry, identity, binding)
alt [checkout mandate valid]
displayExactTerms(item, merchant, amount, expiry)
approvePayment()
createPaymentMandate(approval, credentialRef)
collectEvent(USER_APPROVED)
authorizePayment(paymentMandate, idempotencyKey)
verifyMandate(paymentMandate)
detectDuplicate(idempotencyKey)
checkBalanceAndLimits(account, amount)
alt [payment approved]
recordLedgerEntry() + generateReceipt()
collectEvent(PAYMENT_APPROVED)
paymentApproved(receipt)
paymentConfirmed(receipt)
completeOrder(paymentResult)
collectEvent(ORDER_COMPLETED)
orderConfirmation(orderId, receipt)
showConfirmation(orderId, receipt)
[payment declined or pending]
collectEvent(PAYMENT_REJECTED)
paymentRejected(code, reason, retryable)
paymentFailedOrPending(status)
showActionableFailure(reason, retryable)
[checkout mandate invalid, altered, or expired]
collectEvent(MANDATE_REJECTED)
mandateRejected(code, reason)
showValidationFailure(reason)
Solid arrows = calls / commands | Dashed arrows = meaningful returns | alt = mutually exclusive outcomes
