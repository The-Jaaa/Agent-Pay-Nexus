# 04_Sequence.pdf

Source SHA-256: `6698abacadb7d59f63e895ad52efffb24075de00f7db5a3d0ce3f90527f5b035`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

AgentPay - Nexus | Sequence
Dahamsa WKMS ([REDACTED:student-id]) | Merchant and Cart
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
alt
alt
alt
agent: ShoppingAgent merchant: MerchantService wallet: WalletService bank: MockBankService audit: AuditService
createCheckout(productId, quantity)
validatePriceAndStock(checkout)
[price and stock valid]
checkout + signedMerchantTerms
reviewCheckout(checkout, signedMerchantTerms)
[explicit approval and unchanged valid terms]
bindApprovedCheckout(approval, exactCheckoutHash)
approved CheckoutMandate OR freshReviewRequired
verify success; createPaymentMandate(); signByWallet()
authorizePayment(paymentMandate, idempotencyKey)
paymentResult(transactionId, checkoutHash, amount, status)
validatePaymentResult(binding, authenticity, status)
[valid success and not previously completed]
atomic completeOrder() + inventory update
collectEvent(ORDER_COMPLETED, traceId, transactionId)
orderConfirmation(orderId, receipt)
[replay / invalid result / decline / pending]
existingOrder OR structured rejection/pending; no stock
change
[approval rejected or terms expired/changed]
rejection or freshReviewRequired; no payment
[price or stock invalid]
checkoutRejected(currentTerms)
Merchant bindApprovedCheckout revalidates price/stock, expiry and exact approved terms before creating/signing CheckoutMandate.
Wallet verifies the returned approved mandate before PaymentMandate generation; changed terms require renewed approval.
Other result/replay branches are preserved. Message names remain conceptual contracts, not confirmed internal APIs.
verify approved CheckoutMandate; reject changed terms
alt [approved CheckoutMandate verified; terms unchanged]
[changed / invalid approved checkout evidence]
freshReviewRequired; no PaymentMandate or payment
