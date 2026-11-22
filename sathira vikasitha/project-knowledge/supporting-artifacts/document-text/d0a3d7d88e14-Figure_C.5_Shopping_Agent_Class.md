# Figure_C.5_Shopping_Agent_Class.pdf

Source SHA-256: `d0a3d7d88e148667f3861cc0fe63fe3c8c499d7811b167aaf4e8dfab4153ca1b`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

AgentPay - Nexus | Class
Jayalath J.H.P.H.K. ([REDACTED:student-id]) | Conversational Shopping Agent
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
ShoppingAgent
- agentId: String
- principalId: String
- provider: String
+ interpretIntent(request): Constraints
+ searchProducts(criteria): Product[]
+ requestCheckout(selection): Checkout
+ prepareMandateContents(checkoutJwt): Map
ShoppingSession
- sessionId: String; traceId: String
- originalIntent: String
- status: SessionStatus
+ recordRequest(request): void
+ updateProgress(status): void
+ close(): void
RequestRecord [proposed]
- requestId: String
- requestText: String
- capturedAt: DateTime
+ capture(request): void
+ getConstraints(): Constraints
Constraints [proposed]
- budget: Decimal?
- criteria: Map
- quantity: Integer
+ isComplete(): Boolean
+ toSearchCriteria(): Map
<<interface>>
MerchantCatalogue
External Merchant catalogue/checkout contract
+ searchCatalogue(criteria): Product[]
+ createCheckout(selection): Checkout
ProgressStream [proposed]
- sessionId: String
- lastStatus: SessionStatus
+ publish(status): void
+ subscribe(sessionId): Stream
manages1 0..*
records
1
0..*
interpreted constraints
11
queries / checkout dependency
publishes progress
1
0..*
All attributes, method signatures and helper classes are proposed design candidates; named service/domain concepts reuse the overall UML.
Shopping Agent prepares Checkout and Payment Mandate content from the merchant-signed Checkout JWT. Wallet obtains consent and user-authorized signatures; the signing credential/key remains unresolved.
Solid line: association with multiplicities; dashed line: dependency. Merchant owns catalogue and checkout validation.
