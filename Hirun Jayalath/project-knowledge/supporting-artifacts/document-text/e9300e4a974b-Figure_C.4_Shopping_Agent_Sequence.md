# Figure_C.4_Shopping_Agent_Sequence.pdf

Source SHA-256: `e9300e4a974bd55928c35008e7bc8aea7f39b571ad7701dff8c8fcea18426848`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

AgentPay - Nexus | Sequence
Jayalath J.H.P.H.K. ([REDACTED:student-id]) | Conversational Shopping Agent
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
alt
shopper: User agent: ShoppingAgent merchant: MerchantService wallet: WalletService audit: AuditService
startShoppingSession(purchaseRequest)
recordRequest(); interpretIntent(request)
collectEvent(REQUEST_CAPTURED, traceId)
searchCatalogue(criteria)
matchingProducts(merchant, price, availability)
[products found]
presentProductOptions(results); streamProgress()
selectProduct(productId, quantity)
createCheckout(selection)
validatedCheckout + merchantSignedCheckoutJWT
prepare Checkout and Payment Mandate content; request Trusted Surface review
user-authorized mandates OR rejection / pending
streamProgress(checkout, approval, payment status)
[no matching products]
noMatches(criteria); requestRefinement()
collectEvent(PROGRESS_UPDATED, traceId, transactionId?)
Solid filled arrow: call; dashed open arrow: return. Thin rectangles: execution; alt operands are mutually exclusive.
Shopping Agent assembles both mandate contents from the merchant-signed Checkout JWT. Wallet is the Trusted Surface that obtains user authorization; the credential/key mechanism remains unresolved.
All requests carry trace IDs; transaction IDs are propagated when allocated. FR-02,03,04,07,08,09,14,16; NFR-02,03,08,11,12,13
