# UML changes

| Task | File | Page | Change |
| --- | --- | --- | --- |
| A1 | 01_Jayalath_Shopping_Agent.drawio | Activity | Removed the stray Label and changed the guard to [no]. |
| A2 | 02_Dahamsa_Merchant_Cart.drawio | Activity | Removed the stray Label. |
| A3 | 02_Dahamsa_Merchant_Cart.drawio | Sequence | Routed authorized mandates Wallet → Agent, submission Agent → Merchant, and verification result Merchant → Agent. Added the Merchant verification self-message. |
| A4 | 03_Seneviratne_Wallet_AP2.drawio | Sequence | Added the Shopping Agent lifeline at far right and routed the first review message from Agent to Wallet. |
| A5 | 02_Dahamsa_Merchant_Cart.drawio | Class | Set the Cart-end multiplicity to 1 and retained 0..* at the Checkout end. |
| A6 | 01_Jayalath_Shopping_Agent.drawio | Use Case | Routed the Shopper through the new product-selection use case, which includes mandate preparation. Retained the Trusted Surface include. |
| A7 | 01_Jayalath_Shopping_Agent.drawio | Activity | Added the approval decision, approved forwarding step, and rejection or pending status and final node. |
| B1 | 02_Dahamsa_Merchant_Cart.drawio | Sequence | Routed Bank results through Wallet and sent Merchant replies back to Wallet. |
| B2 | 02_Dahamsa_Merchant_Cart.drawio | Use Case | Removed the bank association and documented Wallet forwarding. |
| B3 | 02_Dahamsa_Merchant_Cart.drawio | Activity | Documented Wallet forwarding in the payment step. |
| B4 | 03_Seneviratne_Wallet_AP2.drawio | Sequence | Routed mandates and verification results through Shopping Agent; added Wallet forwarding and Merchant order results. |
| B5 | 05_Kamburawala_Mock_Bank.drawio | Use Case | Removed the Merchant actor and receipt association. |
| B6 | 01_Jayalath_Shopping_Agent.drawio | Sequence | Added cart update before checkout creation and the approved Agent–Merchant mandate exchange. |
| B7 | 01_Jayalath_Shopping_Agent.drawio | Class | Updated cart and checkout methods and added mandate submission and verification contracts. |
| B8 | 01_Jayalath_Shopping_Agent.drawio | Activity | Combined forwarding, outcome streaming and audit in the final Agent step. |
| B9 | 01_Jayalath_Shopping_Agent.drawio | ER | Removed transaction_id from external CHECKOUT. |
| B10 | 02_Dahamsa_Merchant_Cart.drawio | ER | Added checkout_hash to CHECKOUT and removed merchant_id from external PAYMENT_TRANSACTION. |
| B11 | 03_Seneviratne_Wallet_AP2.drawio | ER | Removed the proposed marker from checkout_hash. |
| B12 | 05_Kamburawala_Mock_Bank.drawio | ER | Used credential_id and noted that signatures are verified via Wallet SIGNATURE. |
| B13 | 01_Jayalath_Shopping_Agent.drawio | ER | Aligned the USER primary key to user_id. |
| B14 | 03_Seneviratne_Wallet_AP2.drawio | ER | Renamed CHECKOUT_MANDATE and aligned its foreign-key reference. |
| B15 | 01_Jayalath_Shopping_Agent.drawio; 02_Dahamsa_Merchant_Cart.drawio; 03_Seneviratne_Wallet_AP2.drawio; 04_Udeshika_Audit.drawio | Class | Added ShoppingSession, Checkout, PaymentMandate and AuditEvent attributes and noted the Product stock source. |
| B16 | 01_Jayalath_Shopping_Agent.drawio | Class | Changed the ProgressStream end to 0..1 and documented the Constraints value object. |
| B17 | 05_Kamburawala_Mock_Bank.drawio | Class | Removed duplicate receipt generation from PaymentTransaction. |
| C1 | 04_Udeshika_Audit.drawio | Use Case | Added the Administrator, demo data management and mock-role verification; linked service-status inspection to health monitoring and added FR-01 and FR-17. |
