# UML fixes applied (based on Sathira's latest set)

Source: `sathira vikasitha/agentpay-nexus/docs/uml/` in The-Jaaa/Agent-Pay-Nexus @ 1d52d23.
All 5 files changed. Original IDs/layout kept; new elements use ids starting `b1_`, `b2_`, `c_`, `fix_`.

## Team decisions applied (my recommendations — team should confirm)
1. **Payment result route:** Mock Bank → **Wallet** → Merchant (Merchant replies to Wallet).
2. **CheckoutMandate route:** Wallet → **Shopping Agent** → Merchant → Agent → Wallet is notified.
3. **Checkout creation:** `updateCart(productId, qty)` then `createCheckout(cartId)`.

## A. Clear errors
| ID | File / Page | Change |
|---|---|---|
| A3 | 01 Agent / Activity, 02 Merchant / Activity | Removed stray "Label" text; `[NO]` → `[no]`. |
| A4 | 02 Merchant / Sequence | Mandate exchange redrawn (Wallet → Agent → Merchant verify → Agent). |
| A5 | 03 Wallet / Sequence | Added `agent: ShoppingAgent` lifeline; first message now from Agent. |
| A6 | 02 Merchant / Class | Cart–Checkout `0..1` → `1`. |
| A7 | 01 Agent / Use Case | "Select product and request checkout" `<<include>>` "Prepare mandate content and request Trusted Surface review". |
| A8 | 01 Agent / Activity | Added decision `[approved]` / `[rejected / pending]` with its own end. |

## B. Cross-module consistency
| ID | File / Page | Change |
|---|---|---|
| B1 | 02 Merchant / Sequence | Bank → **Wallet** `paymentResult`; new Wallet → Merchant `forwardPaymentResult(result)`; Merchant replies (`orderConfirmation`, `existingOrder OR rejection`) now go to Wallet. |
| B1 | 02 Merchant / Use Case | Removed Mock Bank actor; note updated ("Bank returns result to Wallet, which forwards it to Merchant"). |
| B1 | 02 Merchant / Activity | "Submit PaymentMandate; Bank decides; Wallet forwards result to Merchant". |
| B1 | 03 Wallet / Sequence | Added Wallet → Merchant `forwardPaymentResult` and Merchant → Wallet `orderConfirmation OR rejection`. |
| B1 | 05 Bank / Use Case | Removed Merchant actor and its link to "Issue success receipt". |
| B2 | 01 Agent / Sequence | Added Agent → Merchant `[approved] submitCheckoutMandate` and Merchant → Agent "accepted OR rejected". |
| B2 | 01 Agent / Class | `ShoppingAgent + submitCheckoutMandate(m)`; `MerchantCatalogue + verifyCheckoutMandate(m)`. |
| B2 | 01 Agent / Activity | "Forward CheckoutMandate to Merchant; stream outcome; emit audit event". |
| B2 | 03 Wallet / Sequence | Wallet → Agent (mandates), Agent → Merchant `submitCheckoutMandate`, Merchant → Agent result, Agent → Wallet `notifyCheckoutMandateResult`. |
| B3 | 01 Agent / Sequence, Class, Activity | `createCheckout(selection)` → `updateCart(productId, qty); createCheckout(cartId)`. |
| B4 | 01 Agent / ER | CHECKOUT [external]: removed `transaction_id` (not in Merchant's CHECKOUT). |
| B4 | 02 Merchant / ER | CHECKOUT gains `checkout_hash` (owner); PAYMENT_TRANSACTION [external]: removed `merchant_id`. |
| B4 | 03 Wallet / ER | CHECKOUT [external]: `checkout_hash` no longer "[proposed]". |
| B4 | 05 Bank / ER | PAYMENT_MANDATE [external]: `credential_ref; signature` → `credential_id`, "signatures verified via Wallet SIGNATURE". |
| B5 | 01 Agent / ER | USER `PK participant_id` → `PK user_id`. |
| B5 | 03 Wallet / ER | `CheckoutMandate` → `CHECKOUT_MANDATE` (entity + FK). |
| B6 | Class diagrams | Added: ShoppingSession `constraints, startedAt`; Checkout `currency, checkoutHash`; Product stock `{from INVENTORY_RECORD}`; PaymentMandate `amount, currency`; AuditEvent `sessionId`. |
| B7 | 01 Agent / Class | ShoppingSession–ProgressStream `0..*` → `0..1`; note: Constraints is a value object. |
| B8 | 05 Bank / Class | Removed duplicate `PaymentTransaction.generateReceipt()` (Receipt class issues it). |

## C. Requirement coverage
| ID | File / Page | Change |
|---|---|---|
| C | 04 Audit / Use Case | New **Administrator** actor → "Manage demo data (reset / prepare scenario)" `<<include>>` "Verify mock identity and admin role". Note tags now FR-01, FR-14, FR-15, FR-17. |

## D. Loose arrows
All 17 loose arrow ends in the Activity / Use Case / ER pages are now attached to their shapes (Merchant, Wallet, Audit, Bank).

## Verified
- Every file is valid XML; no loose arrow ends remain; new shapes don't overlap anything.
- Message order in all edited sequence diagrams was re-checked.

## Please check visually
The edits were made directly in the XML and not seen rendered. Open each file in draw.io (diagrams.net) and look over:
- Wallet / Sequence: the new Agent lifeline (far right) and the messages to and from it.
- Merchant / Sequence: around the mandate and payment-result messages.
- Shopping Agent / Activity: the bottom part.
- Audit / Use Case: the new Administrator row.
