# AgentPay Nexus — Code vs UML check

> **Status (updated):** this is the *before* report. All 🔴 bugs and most ❌ rows are now fixed. See `CODE_FIXES.md` in `code_fixed.zip` for what changed and what is still open.

**UML:** the fixed set in `UML_fixed/`.
**Code:** `agentpay-nexus/` (identical in the `Hirun Jayalath/` and `sathira vikasitha/` folders): FastAPI `backend/app/main.py` and `models.py`, React `frontend/src/App.tsx`.
**Tests:** backend suite run → **4 passed**. Three rule checks were also run against the live API (marked 🧪).

## Overall verdict
The **main flow and main data match the UML**: shop → cart → signed checkout → Wallet approve/reject → two signed mandates → Bank checks → ledger/receipt → order completed once → audit. The code uses the same AP2 terms and the same idempotency rules.

The differences fall into 3 groups:
1. **Architecture.** The UML shows 5 services sending messages to each other. The code is **one backend app**, and the **browser drives every hand-off**: the user clicks to move from Shopper → Wallet → Bank → Merchant. Services never call each other.
2. **Verification steps that are designed but not built.** Wallet doesn't verify the Checkout JWT, Merchant doesn't verify the CheckoutMandate, Bank doesn't check expiry or binding, and there is no LLM and no streaming.
3. **Data-model differences**, plus **3 real bugs** where the code breaks a rule the UML states.

---

## 🔴 Real bugs — the code breaks a UML rule (all 3 confirmed by test)
| # | UML rule | What the code does | Fix (small) |
|---|---|---|---|
| 1 | A **rejected** review ends; it cannot authorize payment (Wallet Activity/Sequence). | 🧪 A rejected checkout **can still be approved** through `POST /wallet/reviews/{id}/approve` → 200 approved. The UI hides it, but the API allows it. | In `approve_checkout`, refuse unless the status is `pending_approval`. |
| 2 | **One transaction per PaymentMandate**; a used/declined mandate is rejected (Bank ER `FK,UQ payment_mandate_id`, `checkUnusedMandate`). | 🧪 After a **decline**, the same mandate with a new idempotency key gets **approved**. `payment_transactions.mandate_id` is not unique. | Mark the mandate used on every outcome, and make `mandate_id` unique. |
| 3 | "Every admin action is audited" (Audit Use Case note, FR-17). | 🧪 Reset, prepare and scenario actions write **no audit events**. | Call `audit(...)` in the 4 admin endpoints. |

---

## Module by module

### 1. Shopping Agent (Jayalath)
| UML | Code | Match |
|---|---|---|
| Store session, original intent, trace ID | `shopping_sessions` + `shopping_requests` (query, constraints JSON), unique `trace_id` | ✅ |
| Interpret constraints via LLM; "Constraints clear?" → clarify | No LLM and no clarification path | ⚠️ proposed (marked in UML) |
| Search catalogue | `/api/products?q&max_price`, but the **UI sends only the budget**, not the query | ⚠️ partial |
| Stream progress | Progress rows read once (no SSE/WebSocket) | ⚠️ proposed |
| `updateCart` → `createCheckout(cartId)` | `POST /merchant/carts` → `POST /merchant/checkouts/{cart_id}` | ✅ |
| **Agent prepares mandate content** | Mandates are built **inside the Wallet approve endpoint** | ❌ different owner |
| Agent `submitCheckoutMandate` to Merchant | Not implemented | ❌ |
| ER: SHOPPING_SESSION (user_id, original_intent, constraints, started_at) | `shopper_id`, `budget`, `currency`, `created_at`; intent stored in `shopping_requests` | ⚠️ names/placement differ |
| ER: INTENT_CONSTRAINT table | Constraints stored as JSON in `shopping_requests.constraints_json` | ⚠️ |
| ER: PROGRESS_UPDATE (status, trace_id) | `session_progress` (step, message) | ⚠️ |

### 2. Merchant & Cart (Dahamsa)
| UML | Code | Match |
|---|---|---|
| Validate price & stock at cart and checkout | Yes; 409 on change | ✅ |
| Expiring checkout + merchant-signed Checkout JWT | 10-minute expiry, HMAC JWT, `checkout_hash` | ✅ |
| Merchant verifies CheckoutMandate | Not implemented | ❌ |
| Payment result forwarded by Wallet; `validatePaymentResult(binding, authenticity)` | Merchant user clicks "complete" with a `transaction_id`. The code only checks `outcome == approved` in the shared DB (**no checkout-hash/amount binding check**). | ❌ |
| Already completed → return existing order | `replayed: true` | ✅ |
| Complete order + reduce stock together | One DB commit (no row locking) | ✅ (serial only) |
| ER: PRODUCT + separate INVENTORY_RECORD | Single `products.stock` column | ❌ |
| ER: single-product CART | `carts` + `cart_items` (one item used) | ⚠️ |
| ER: CART 1 — 0..* CHECKOUT | `checkouts.cart_id` **unique** → 1 — 0..1 | ❌ multiplicity |
| ER: CHECKOUT has product_id, session_id, quantity, unit_price_snapshot | Not stored (reached via cart); has `checkout_jwt` | ⚠️ |
| ER: ORDER (checkout_id UQ, transaction_id UQ) | `orders.checkout_id` UQ, `payment_transaction_id` UQ | ✅ |

### 3. Secure Wallet & AP2 (Seneviratne)
| UML | Code | Match |
|---|---|---|
| Verify Checkout JWT (signature, expiry, identity) before display | Not verified | ❌ |
| Display item, merchant, amount, expiry, constraints | UI shows total and expiry; merchant shown as the text "Merchant-signed Checkout JWT"; **no item, no constraints** | ⚠️ |
| Approve → record approval bound to checkout hash, sign both mandates | Yes (payload includes `checkout_hash`, HMAC "TrustedSurface") | ✅ |
| Reject / expired → no mandates | Yes, but see **Bug 1** | ⚠️ |
| Wallet submits PaymentMandate to Bank | The **Bank screen pulls** pending mandates and the user clicks | ❌ |
| ER: MANDATE parent with CHECKOUT_MANDATE / PAYMENT_MANDATE subtypes | One `mandates` table with a `mandate_type` column and JSON payload | ⚠️ |
| ER: MANDATE schema_version, issued_at, expires_at, checkout_hash | Not stored (`payload_hash` only) | ❌ |
| ER: PAYMENT_MANDATE `FK credential_id` | Credential is checked but **not bound** to the mandate | ❌ |
| ER: SIGNATURE (key_ref, signature_value, signed_at) | `signatures` (key_id, value, created_at, signer_role) | ✅ |
| ER: APPROVAL_REQUEST (checkout_id, status, decided_at) | Yes; no `wallet_id`, `presented_summary`, `requested_at` | ⚠️ |

### 4. Mock Bank (Kamburawala)
| UML | Code | Match |
|---|---|---|
| Verify evidence **first**, then idempotency | Idempotency first (stated in the UML MVP note) | ⚠️ known |
| Same key + same request → prior result; different request → conflict | Yes, tested | ✅ |
| Signature check, mandate unused, account status, limit, balance | Yes, but see **Bug 2** | ⚠️ |
| Verify expiry, schema, identity, checkout binding | Not checked | ❌ |
| Debit once + ledger + receipt on approval | Yes, tested | ✅ |
| Decline: no debit or ledger, result recorded | Yes, tested | ✅ |
| Atomic key claim | Flushes before the integrity-error handler (known issue) | ⚠️ |
| Return result to Wallet → Merchant | Returned to the Bank screen; the Merchant reads the DB | ❌ |
| ER: BANK_ACCOUNT daily_limit + per_txn_limit | One `payment_limit` | ⚠️ known |
| ER: PAYMENT_TRANSACTION `UQ payment_mandate_id`, currency | Not unique, no currency (**Bug 2**) | ❌ |
| ER: LEDGER_ENTRY, RECEIPT | Match (receipt uses `reference`; no total or document) | ✅ |

### 5. Audit & Monitoring (Udeshika)
| UML | Code | Match |
|---|---|---|
| Validate event → append, or structured rejection | Pydantic + outcome check → 422 | ✅ |
| Append-only / immutable | **Admin reset deletes** audit rows | ❌ |
| Redact secrets | Only 3 top-level keys | ⚠️ |
| Search by trace / transaction | Yes (+ component, outcome filters) | ✅ |
| Search needs an audit role | No auth on `GET /audit/events` | ❌ |
| Health monitor reads component endpoints | Static "healthy" | ❌ |
| ER: AUDIT_EVENT actor_id, session_id | Not stored (`component` instead of actor) | ❌ |
| Administrator: reset / prepare scenario (FR-17) | Yes: `/admin/reset*`, `/admin/prepare`, `/admin/scenarios/A–F` | ✅ |
| Verify admin role (FR-01) | Static shared token (also hard-coded in the UI) | ⚠️ |
| Admin actions audited | No (**Bug 3**) | ❌ |

### Class diagrams (all modules)
The code has **no service or domain classes**. It uses FastAPI endpoint functions plus SQLAlchemy table classes. The class diagrams describe the intended design; they don't mirror the code. This is common for an MVP, but expect an examiner to ask about it.

---

## Recommendation
- **Keep the UML as the target design.** It matches your proposal and requirements. The "MVP comparison" notes already say which parts are proposed.
- **Fix the 3 bugs in code.** They are small and each comes with a test.
- **Choose per item** for the remaining ❌ rows:
  - (a) build it in code (e.g. Wallet JWT verification, Merchant result binding check, audit actor/session); or
  - (b) adjust the UML to match the code where the code's choice is reasonable: INVENTORY_RECORD → `stock` column, CART 1 — 0..1 CHECKOUT, mandates as one table with a type column.
