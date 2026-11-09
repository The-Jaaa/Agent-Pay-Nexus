# 04_Sequence.pdf

Source SHA-256: `ec36a4c1600db2d65cb23599c8722cad627fcdd54a1a246448cab874741a5e55`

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
bindApprovedCheckout(approval, checkoutHash)
signed CheckoutMandate
createPaymentMandate(); signByWallet()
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
Solid filled arrow: call; dashed open arrow: return. Thin rectangles: execution; alt operands are mutually exclusive.
Messages and helper APIs are proposed contracts. All requests carry trace IDs; transaction IDs are propagated when allocated. FR-04,05,06,08,10,13,14,16,17; NFR-02,05,06
