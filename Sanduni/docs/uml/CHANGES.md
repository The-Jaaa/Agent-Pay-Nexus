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
| D1 | 02_Dahamsa_Merchant_Cart.drawio | Activity | Attached `e15` from `n13` to `n14` and removed detached endpoint coordinates. |
| D2 | 02_Dahamsa_Merchant_Cart.drawio | Activity | Attached `e26` from `n24` to `n25` and removed detached endpoint coordinates. |
| D3 | 02_Dahamsa_Merchant_Cart.drawio | Activity | Attached `fix_terms_valid_bad` from `fix_terms_valid` to `fix_terms_valid_fail` and removed detached endpoint coordinates. |
| D4 | 03_Seneviratne_Wallet_AP2.drawio | ER | Attached `subtype_checkout` from `shared_mandate_fields` to `n15` and removed detached endpoint coordinates. |
| D5 | 03_Seneviratne_Wallet_AP2.drawio | Activity | Attached `e32` from `n24` to `n31` and removed detached endpoint coordinates. |
| D6 | 03_Seneviratne_Wallet_AP2.drawio | Activity | Attached `e15` from `n13` to `n14` and removed detached endpoint coordinates. |
| D7 | 03_Seneviratne_Wallet_AP2.drawio | Activity | Attached `fix_verify_approved_bad` from `fix_verify_approved` to `fix_verify_approved_fail` and removed detached endpoint coordinates. |
| D8 | 04_Udeshika_Audit.drawio | Use Case | Attached `append_if_valid` from `n13` to `n7` and removed detached endpoint coordinates. |
| D9 | 04_Udeshika_Audit.drawio | Use Case | Attached `e19` from `n16` to `n17` and removed detached endpoint coordinates. |
| D10 | 04_Udeshika_Audit.drawio | Use Case | Attached `e24` from `n21` to `n22` and removed detached endpoint coordinates. |
| D11 | 04_Udeshika_Audit.drawio | Use Case | Attached `e27` from `n23` to `n26` and removed detached endpoint coordinates. |
| D12 | 04_Udeshika_Audit.drawio | Activity | Attached `e15` from `n13` to `n14` and removed detached endpoint coordinates. |
| D13 | 05_Kamburawala_Mock_Bank.drawio | Activity | Attached `e24` from `n22` to `n23` and removed detached endpoint coordinates. |
| D14 | 05_Kamburawala_Mock_Bank.drawio | Activity | Attached `e33` from `n31` to `n32` and removed detached endpoint coordinates. |
| J10 | 01_Jayalath_Shopping_Agent.drawio | Use Case | Added the included request-interpretation use case and the optional external Gemini API actor. |
| J10 | 01_Jayalath_Shopping_Agent.drawio | Activity | Added validated Gemini and rules paths, response and audit metadata, and the same-cap catalogue retry. |
| J10 | 01_Jayalath_Shopping_Agent.drawio | Sequence | Added the optional Gemini lifeline, retry and fallback rules, and session audit metadata. Attached the repositioned messages to their endpoints. |
| J10 | 01_Jayalath_Shopping_Agent.drawio | Class | Added the optional GeminiAdapter association and documented Constraints as a value object represented by dictionaries. |
| J10 | 01_Jayalath_Shopping_Agent.drawio | ER | Documented Gemini-only interpreted_by in the linked request's constraints_json and the stored progress model. |
| W4 | 01_Jayalath_Shopping_Agent.drawio | Use Case | Added the WSO2 Agent Manager actor for optional trace export and labelled the optional WSO2 AI Gateway path to Gemini. |
| W4 | 01_Jayalath_Shopping_Agent.drawio | Sequence | Added the gateway and direct Gemini paths, the HTTP 401/403 rules fallback, and optional asynchronous OTLP export after the session response. |
| W4 | 01_Jayalath_Shopping_Agent.drawio | Class | Added GatewayRoute and llm_route to GeminiAdapter and an AgentTelemetry dependency from ShoppingAgent. |
| M7 | 02_Dahamsa_Merchant_Cart.drawio | ER | Added nullable category and image_url to PRODUCT for the demo catalogue. |
| M7 | 02_Dahamsa_Merchant_Cart.drawio | Class | Added nullable Product category and image_url attributes and the Merchant categories endpoint. |

## Rendered layout follow-up

- 01 / Use Case and Activity: Kept the checkout use case and rejection final node inside their diagram boundaries.
- 01 / Sequence and Class: Used a call arrow for mandate submission and moved the Constraints note clear of the dependency connector.
- 03 / Sequence: Extended the combined fragments and separators to enclose the Shopping Agent lifeline and used a call arrow for its Wallet notification.

## Human sign-off

Hirun Jayalath provided formal human sign-off in the project conversation on 2026-12-03 19:55 UTC+05:30. The approval closes the human review item in Section 4 of the UML fix plan.

The approved implementation covers Parts A–D and the rendered layout follow-up, through commit `00afc2c`. The five shared UML diagrams and their Sanduni copies match.
