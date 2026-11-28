# 05_Class.pdf

Source SHA-256: `a9ea9111f29c36bb3768db62258bdd5024380275e19dc0616d1dabc72a88e002`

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
interpreted constraints11
queries / checkout dependency
publishes progress
1
0..*
All attributes, method signatures and helper classes are proposed design candidates; named service/domain concepts reuse the overall UML.
Solid line: association with multiplicities; dashed line: dependency. No new inheritance is assumed. Merchant owns catalogue and checkout validation. Wallet owns consent and signing; Shopping Agent only orchestrates.
