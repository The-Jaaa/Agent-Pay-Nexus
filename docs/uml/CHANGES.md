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
