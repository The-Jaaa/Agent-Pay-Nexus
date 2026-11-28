# AgentPay Nexus — UML Correctness & Consistency Review

**Reviewed:** `sathira vikasitha/agentpay-nexus/docs/uml/*.drawio` (latest, Codex-checked set), compared against `Hirun Jayalath/agentpay-nexus/docs/uml/*.drawio` (earlier set).
**Scope:** 5 modules × 5 diagrams (Use Case, ER, Activity, Sequence, Class) = 25 diagrams.
**Method:** every shape, arrow, label, multiplicity and alt frame was extracted from the Draw.io XML and checked (a) within each diagram, (b) across diagrams of the same module, (c) across modules, (d) against FR-01…FR-17.
**Limitation:** diagrams were not rendered visually (draw.io install was blocked), so overlapping shapes / crossing lines / font issues were not checked.

---

## What changed between your version and Sathira's

Sathira's changes are small and sensible:
- Unimplemented items are marked **(proposed)** — LLM adapter, progress streaming.
- An **"MVP comparison"** note was added to every diagram, which explains how the current code differs.
- Merchant: `CHECKOUT.cart_id` changed from *nullable* to **required** (every checkout has a cart).
- Mock Bank: **one payment transaction per mandate**. A used mandate is rejected; a new attempt needs a new mandate (`checkUnusedMandate()` added).

All issues below exist in **both** versions unless marked *(new in Sathira's version)*.

---

## What is already good ✅

- Every module has all 5 diagrams with consistent headers, notes and requirement tags.
- Include/extend directions are correct (include → included case; extend → base case, with guards).
- Sequence `alt` frames are correctly nested in all 5 modules; guards are mutually exclusive.
- Terminology is consistent: **CheckoutMandate / PaymentMandate**, no outdated "Cart Mandate".
- Mock Bank idempotency rules (new key / same key + same request / same key + different request) agree across all 5 Bank diagrams.
- "Merchant completes each order once" is consistent across Merchant and Bank diagrams.

---

## A. Errors inside a diagram — ✅ all FIXED in `UML_fixed/`

> Correction: an earlier draft listed two Audit errors (A1, A2). On re-check those arrows *do* touch the right shapes — they are only not "snapped" on, so they moved to section D.

| # | Module / Diagram | Problem | Fix |
|---|---|---|---|
| A3 | **Shopping Agent / Activity** and **Merchant / Activity** | A leftover placeholder text **"Label"** is visible next to the `[NO]` / `[invalid]` guard. | Delete the "Label" text. |
| A4 | **Merchant / Sequence** (y≈880) | "Shopping Agent receives user-authorized mandates from Trusted Surface" is drawn as a **self-message on the Wallet lifeline**. It is also placed *after* Wallet already sent the CheckoutMandate to Merchant (y≈745). | Draw it as a return arrow Wallet → Agent, placed **before** the CheckoutMandate goes to Merchant. |
| A5 | **Wallet / Sequence** (first message) | `reviewMandateContents(preparedByShoppingAgent, …)` arrives **from the Merchant lifeline**. Shopping Agent is not a lifeline in this diagram, but every note says the Agent prepares and sends the content. | Add an `agent: ShoppingAgent` lifeline and send the first message from it. |
| A6 | **Merchant / Class** *(new in Sathira's version)* | The ER now says every CHECKOUT needs a CART (`1 : 0..*`), but the Class diagram still shows `Cart 0..1 — 0..* Checkout`. | Change the Cart end to `1`. |
| A7 | **Shopping Agent / Use Case** | **Shopper** is the actor of "Prepare Checkout and Payment Mandate content", but the shopper never prepares mandates; the Agent does. There is also no use case for **"Select product and quantity"**, which appears in both the Activity and Sequence diagrams. | Shopper → **"Select product and request checkout"** `<<include>>` "Prepare mandate content" `<<include>>` "Request Trusted Surface review" — Wallet. |
| A8 | **Shopping Agent / Activity** | After the Wallet step there is a single path, but the Sequence diagram returns "mandates **OR** rejection / pending". | Add a decision node: `[approved]` → continue; `[rejected / pending]` → show outcome and end. |

---

## B. Inconsistencies between modules — ✅ FIXED with the recommended choices (team should confirm)

### B1. Who receives the payment result? There are **3 different answers** ⚠️ (most important)
| Diagram | Flow shown |
|---|---|
| Merchant / Sequence | Bank → **Merchant** directly |
| Mock Bank / Activity + Sequence | Bank → **Wallet** → Merchant |
| Wallet / Sequence | Bank → Wallet → Shopper (Merchant never receives it) |
| Mock Bank / Use Case | Merchant actor linked to "Issue success receipt" |

**Recommendation:** use **Bank → Wallet → Merchant** (already in the Bank module and the Merchant use-case note says "Wallet can relay"). Then fix the Merchant Sequence, and add the forward to Merchant in the Wallet Sequence.

### B2. Who delivers the CheckoutMandate to the Merchant?
- Wallet diagrams: Wallet returns mandates to the **Shopping Agent**, which then sends them to the Merchant ("via Shopping Agent").
- Merchant Sequence: **Wallet → Merchant directly**.
- Shopping Agent's own diagrams never show the Agent sending the CheckoutMandate to the Merchant, and the `ShoppingAgent` class has no method for it.

**Fix:** choose one. If the Agent relays it, add `submitCheckoutMandate()` to the Agent Sequence and Class diagrams.

### B3. `createCheckout` has two signatures
- `createCheckout(selection)` appears in the Agent Sequence and the `MerchantCatalogue` interface.
- `createCheckout(cartId)` appears in the Merchant Sequence and the `MerchantService` class.

Since a cart is now required, use `cartId` everywhere and add a "create/update cart" step to the Agent flow.

### B4. External entity copies don't match the owner's entity (ER)
| Copy (in module) | Extra field | Owner's entity |
|---|---|---|
| CHECKOUT [external] in **Agent** ER | `transaction_id` | Merchant CHECKOUT has no such field |
| CHECKOUT [external] in **Wallet** ER | `checkout_hash` | Merchant CHECKOUT has no such field |
| PAYMENT_TRANSACTION [external] in **Merchant** ER | `merchant_id` | Bank PAYMENT_TRANSACTION has no such field |
| PAYMENT_MANDATE [external] in **Bank** ER | `credential_ref`, `signature` | Wallet uses `credential_id` FK + a separate SIGNATURE table |

**Fix:** add the fields to the owner's entity (e.g. `checkout_hash` on Merchant CHECKOUT — it is needed for AP2 binding anyway), or remove them from the copies.

### B5. Naming
- `USER` has primary key `participant_id`, while Wallet uses `PARTICIPANT`, and SHOPPING_SESSION / BANK_ACCOUNT use `user_id -> USER`. Pick **one** name.
- The Wallet ER entity **`CheckoutMandate`** is CamelCase while every other entity is UPPER_SNAKE. Rename it to `CHECKOUT_MANDATE`.

### B6. Class vs ER attribute gaps (minor; explain them as "focused subsets" if asked)
- `PaymentMandate` class has no amount/currency (the ER has them).
- `Checkout` class has no currency, merchant, product or checkoutHash.
- `ShoppingSession` class has no constraints or startedAt.
- `AuditEvent` class has no sessionId.
- `Product` class holds `stockQuantity`, while the ER uses a separate INVENTORY_RECORD.

### B7. Multiplicities to review
- `ShoppingSession 1 — 0..* ProgressStream`: a stream has one `sessionId`, so this should be `1 — 0..1`.
- `RequestRecord 1 — 1 Constraints` (class) vs `REQUEST_RECORD 1 — 0..* INTENT_CONSTRAINT` (ER). This is fine if `Constraints` is a value object holding many rows; add a one-line note.

### B8. Duplicate responsibility (Mock Bank / Class)
`PaymentTransaction.generateReceipt()` and `Receipt.issueForAuthorized()` do the same job. Keep only one.

---

## C. Requirement coverage gaps — ✅ FIXED (Administrator use cases added in Audit)
| Requirement | Status in diagrams |
|---|---|
| **FR-01** Mock identity & role access | Not modelled in any module (only an audit-search role check). |
| **FR-17** Administrative demo controls (reset, prepare scenarios) | Not modelled in any module, even though the code has it. |
| FR-02 … FR-16 | Covered by at least one module. |

**Fix:** add a small shared "Administration / Identity" use case (an Admin actor with *Reset mock data*, *Prepare demo scenario*, *Inspect service status*), or assign these FRs to a module owner.

---

## D. Arrows not attached to shapes — ✅ FIXED (all attached)
- **Merchant / Activity:** `[invalid]` → Reject checkout; `[no]` → Return rejection; `[invalid]` → Block payment submission
- **Wallet / Activity:** `[approved]` (source end); `[invalid]` → Reject invalid JWT; `[invalid]` → Reject / request renewed review
- **Wallet / ER:** "checkout subtype" (both ends)
- **Audit / Use Case:** `<<extend>> [event valid]` (source end); Team member → Search timeline; Team member → Monitor health; Read health → Component health endpoints
- **Audit / Activity:** `[invalid]` Event valid? → Return structured event rejection (both ends)
- **Mock Bank / Activity:** `[existing]` → Same hash…; `[invalid]` → Reject used mandate…

**Fix:** in draw.io, drag each loose arrow end onto its shape until it is outlined in blue.

---

## Status
All items in A–D are applied in `UML_fixed/`. See `CHANGES.md` for the exact list. Remaining step: open the files in draw.io for a visual check, and have the team confirm the three flow decisions (B1–B3).
