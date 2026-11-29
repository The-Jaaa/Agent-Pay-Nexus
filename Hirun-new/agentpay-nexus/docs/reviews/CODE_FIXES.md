# AgentPay Nexus — code aligned with the UML

Base: `agentpay-nexus/` (same in `Hirun Jayalath/` and `sathira vikasitha/`), The-Jaaa/Agent-Pay-Nexus @ 1d52d23.
Changed files: `backend/app/{main,models,schemas,security}.py`, `backend/tests/test_flow.py`, `frontend/src/{App.tsx,api.ts}`. `bugfixes.patch` holds all changes as one diff.

## Round 3 — new UI (from the Figma screens, redesigned)
The Figma file's 11 workflow screens + the demo-identity screen were rebuilt as a new React UI. The structure and information follow Figma; the visual design was cleaned up (one accent colour, labelled sidebar, consistent cards/badges, real data instead of illustrative numbers).

| Figma screen | New page | Data |
|---|---|---|
| 12 Choose demo identity | Identity screen (6 roles → their workspace) | — |
| 01 Conversational shopping | Shopping Agent → Assistant (chat, ranked offers with photos, checkout summary) | `POST /shopping/sessions`, carts, checkouts, mandate-contents |
| 02 Shopping activity | Shopping Agent → Activity (request, understood keywords, live step timeline, past requests) | sessions, progress, checkouts |
| 03 Trusted purchase review | Secure Wallet → Review & approve (request vs offer, payment method, 4 security checks, 5-step progress, approve / reject / pay) | wallet reviews, approve, checkout-mandate, `/wallet/payments` |
| 04 Mandate vault | Secure Wallet → Mandate vault (intent → checkout mandate → payment mandate → bank result chain, receiver checks, mandate table) | mandates, checkouts, transactions |
| 05 Storefront | Merchant → Storefront (catalogue with photos, stock, open checkouts with countdown) | products, checkouts |
| 06 Inventory & orders | Merchant → Inventory & orders (stats, results to validate, orders, inventory) | products, checkouts, orders, transactions |
| 07 Account & receipts | Mock Bank → Account & receipts (balance, daily-limit meter, receipt, decisions) | accounts, transactions, ledger |
| 08 Authorization & ledger | Mock Bank → Authorization & ledger (deterministic checklist, replay protection, queue, decisions, ledger) | transactions, ledger, pending mandates |
| 09 Trace timeline | Audit → Transaction trace (trace list, event timeline, event details JSON, export) | audit events (auditor token) |
| 10 Health & rejections | Audit → Health & rejections (live probes, rejection log, export) | health, audit events |
| 11 Demo controls | Administration → Demo controls (mock state, scenarios A–G, reset, recent admin actions) | admin API (admin token) |

Not built: Figma screens 13–15 (profile / wallet settings / merchant settings) — there is no backend for them yet. Figma "failure test" toggles (corrupt signature etc.) are not wired — the backend has no endpoints for them; the negative cases are covered by backend tests.

- Product photos were downloaded from the Figma file into `frontend/public/products/`.
- New dependency: `lucide-react` (icons). No CSS framework.
- Files: `src/App.tsx` (shell, identity, routing), `src/ui.tsx` (components), `src/api.ts` (data + types), `src/nav.ts`, `src/pages/*.tsx`, `src/styles.css` (design tokens).
- Backend: `checkout_view` now also returns the session `budget` (Wallet budget check).
- Verified in a real browser: happy path (search → approve → pay → order) and a declined payment (scenario B), every page, no console errors.

## Round 4: Choreo (WSO2) deployment readiness + WSO2 orange and a light theme
See **`CHOREO_DEPLOYMENT.md`** for the click-by-click deployment guide.
- **`backend/.choreo/component.yaml`** (schema 1.2): REST endpoint `agentpay-api` at base path `/api`, port 8000, with `openapi.yaml`. A config form for `DATABASE_URL`, `ADMIN_TOKEN`, `AUDIT_TOKEN`, the signing secrets, `CORS_ORIGINS` and `APP_ENV`.
- **`backend/openapi.yaml`** plus `app/openapi_export.py`: OpenAPI **3.0.3** (converted from FastAPI's 3.1) with paths relative to `/api`. Validated, and a test fails if it gets out of date.
- **Health probes:** `GET /healthz` (liveness) and `GET /readyz` (database readiness).
- **Database:** accepts Choreo/Aiven `postgres://…?sslmode=require` URLs, and enables `pool_pre_ping`. **SQLite now enforces foreign keys**, which exposed and fixed a real bug: checkout creation failed on PostgreSQL because the approval request was inserted before its checkout.
- **Dockerfiles:** numeric non-root `USER 10014` (Choreo requires 10000–20000), read-only filesystem except `/tmp`. The web image uses `nginx-unprivileged` on port 8080, with `nginx.conf` serving `config.js` as `no-store`. Both have `.dockerignore` files.
- **Frontend runtime config:** `public/config.js` (`window.configs`: `apiUrl`, `managedAuth`, tokens), replaced on Choreo by a file mount.
- **Choreo managed sign-in:** sign-in screen, `/auth/userinfo` session check, sign-out, and a redirect to sign-in on 401. Off locally.
- **Warnings:** the API logs a warning when a demo secret is used outside `APP_ENV=local`.
- **`docker-compose.yml`:** PostgreSQL + API + web with the same read-only, non-root rules.
- **Theme:** the accent is now the exact **WSO2 orange `#FF7300`**. All colours are theme variables. There's a **light theme** with a toggle in the top bar; it's remembered, and the first visit follows the OS setting.
- **Verified in a local container runtime:** both images build, run as UID 10014 with `--read-only`, both probes pass, and the full purchase plus a declined payment work in a browser through the containers on **PostgreSQL 17**. Not verified: a real Choreo deployment (needs your account).

## Round 5: Shopping Agent (Jayalath): request understanding, follow-ups, suggestions
Details: **`docs/SHOPPING_AGENT.md`**. This round changes only the Shopping Agent; the Merchant search, carts and checkouts are used unchanged.
- **New `backend/app/intent.py`:** price words ("under $150", "above $100", "120 dollars"), cheapest/premium order, quantity ("2 headphones"), synonyms and plurals, filler words ignored.
- **Ranking:** the agent applies the limits itself and ranks the offers. An offer must match most of the request, so a "wireless" keyboard is no longer offered for "wireless noise-cancelling headphones".
- **New `POST /api/shopping/sessions/{id}/refine`:** follow-ups "cheaper", "show another one", "only Sony", "under $100", "make it 2" and "any price" refine the same session. A message naming new products returns `refined: false`. Each follow-up is recorded, shown in the timeline and audited.
- **Helpful empty results:** the closest match and the budget it needs (with a one-click retry), or examples of what the merchant sells.
- **UI:** an "I understood" line, follow-up chips, quantity in the checkout summary and the cart, and Activity tiles for the price limit, order and quantity.
- **UML:** Shopping Agent class diagram (Constraints implemented as `Intent`; `refine()` and `rankOffers()`) and the MVP note.
- **Verified:**
  - backend tests: 27 passed (3 new; 1 updated because the keyboard is no longer offered for headphones);
  - frontend: 9 tests passed (2 new), type check and build pass;
  - browser test: search, follow-ups, quantity 2 through Wallet approval and payment, and the closest-match retry. No console errors.

## Round 6: Shopping Agent live progress (Server-Sent Events)
- **New `GET /api/shopping/sessions/{id}/events`:**
  - `progress` events with ids, plus `status`, `end` and `timeout` events;
  - Last-Event-ID resume, keep-alive, and a time limit set with `?timeout=`.
- **Activity page:** steps appear as they happen, with a Live/Finished badge; it falls back to refreshing every 3 s if streaming fails.
- **UML:** `ProgressStream (SSE)` is implemented; the Activity steps "stream progress live (SSE)"; MVP notes updated.
- **Verified:**
  - backend: 29 tests pass (2 new);
  - frontend: 11 tests pass (2 new); type check and build pass;
  - browser test: with Activity open, a purchase made through the API shows each step within about 140 ms, then "Finished" and "Completed"; no console errors.

## Round 7: Shopping Agent optional AI request reading (Claude)
- **New `backend/app/llm_intent.py`:** with `AGENT_LLM=anthropic` and an API key, Claude (`claude-opus-5-5`, low effort, structured outputs, server-side refusal fallbacks) reads the request into the same `Intent` the rules produce.
- **Fallback:** any problem uses the rules, and the reason is saved (`interpreter`, `interpreter_note`).
- **Validation:** the answer is validated and clamped before use.
- **Config:** Choreo config form, Docker Compose and `.env.example`; `anthropic==2.14.0` added to `requirements.txt`.
- **UI:** "Read by AI" or "Rules · reason" in the Assistant; the reader is shown in the Activity page's "Understood as" tile.
- **UML:** the LLM adapter is implemented as an optional provider, and the leftover "proposed" streaming labels are updated.
- **Verified:**
  - backend: 33 tests pass (4 new, using a mock Anthropic API; no live call was made);
  - frontend: 12 tests pass (1 new); type check and build pass.

## Round 8: Shopping Agent payment progress (FR-03) and coverage (NFR-09)
- **Payment steps:** the timeline and the live stream now include the Mock Bank's decision on the session's checkouts ("Payment approved by the bank" or "Payment declined by the bank: insufficient funds"). They're read from the Bank's records; the Bank's code is unchanged.
- **Error-path tests (FR-16):** 404 for unknown ids; 409 for the wrong checkout state, a tampered Checkout JWT, a rejected CheckoutMandate, and a relay before approval. Mandate content is prepared only once.
- **Coverage (NFR-09):** Shopping Agent statement coverage is **95.1%**, against a 75% target. Measured with `scripts/coverage_shopping_agent.py`; `coverage` added to `requirements.txt`.
- **Verified:**
  - backend: 38 tests pass (5 new);
  - frontend: 12 tests pass;
  - browser test: with Activity open, a declined payment (scenario B) appeared live in red; no console errors.

## Round 9: Shopping Agent moved into its own module
Moved from the shared `main.py` into **`backend/app/shopping_agent/`**:
- `service.py`: the `ShoppingAgent` class from the UML;
- `router.py`: the endpoints, as an `APIRouter`;
- `intent.py`, `llm_intent.py`, `progress.py`, `stream.py`;
- `ports.py`: `Collaborators`, the UML MerchantCatalogue interface to the Merchant, Wallet and Audit.

`main.py` is about 300 lines shorter. It connects the module with `connect(Collaborators(...))` and `app.include_router(...)`.

Supporting changes:
- Shared helpers (`uid`, `as_float`, `iso`, `aware`, `money`, `SCHEMA_VERSION`) moved to `app/common.py`. `product_view` moved to the Merchant section.
- `add_progress` and `trace_for_checkout` are now imported from the module by the Merchant and Wallet code.

**No behaviour changes:** same URLs, same request and response shapes. `openapi.yaml` has identical content, only in a different order.

**Verified:**
- backend: 38 tests pass; only their import paths changed;
- Shopping Agent coverage is 95.9% over the module;
- browser tests: search and follow-ups, and a live purchase to a completed order. No errors.

## Round 10: Load test (NFR-04)
- **New `backend/scripts/load_test.py`:** 25 concurrent shoppers. Each one searches, refines, reads the timeline and the session list, and makes a full purchase every third round, while keeping a live stream open.
- **Result:** PASS. 100% of requests finished within 2 s, p95 426 ms, 0 errors, 108 requests per second. Measured on PostgreSQL 16 with one `uvicorn` process. Details are in `docs/LOAD_TEST.md`.
- **Fix found by the test:** `GET /shopping/sessions` returned every session (437 KB after one run). It now returns the newest 50 by default (`limit` 1–500). One new test; `openapi.yaml` regenerated.
- **Verified:** backend 39 tests pass.

## Round 11: Accessibility check (NFR-08)
- **New `frontend/scripts/a11y-check.cjs`:** axe-core (WCAG 2.0/2.1/2.2 A and AA, plus best practices) on the Shopping Agent screens in both themes, plus a keyboard-only purchase. `axe-core` is a devDependency.
- **Found and fixed:**
  - text contrast (theme colours in `styles.css`, new `--accent-ink`, dark text on orange buttons);
  - skipped heading levels (offers and steps are now `h3`, and the chat has a screen-reader-only `h2`);
  - unlabelled side panels;
  - the top bar now a `<header>`;
  - no focus ring in the message box;
  - no skip link;
  - chat replies not announced (now `role="log"` with `aria-live`).
- **Result:** PASS, with 0 violations in 8 states and the keyboard purchase working. Details are in `docs/ACCESSIBILITY.md`.
- The shared theme and app-shell fixes also apply to the other pages; their code and behaviour are unchanged.
- **Verified:** frontend 14 tests pass (2 new), type check and build pass.

## Verification
- **Backend:** `python -m pytest -q` → **24 passed** (4 original + 20 new).
- **Frontend:** TypeScript check passes, `vitest` passes (7), production build passes.
- **End-to-end in a real browser** (backend + frontend running), with no page errors. Steps covered:
  - request → ranked matches → Wallet review (exact item, merchant, total, expiry, signature check) → approve;
  - Merchant accepts the CheckoutMandate → Pay → Bank approves → Wallet forwards → order completed;
  - the full audit trail is shown;
  - an unclear request gets a clarification message.

---

## Round 1 — bugs (from the first code check)
| # | Module | Fix |
|---|---|---|
| 1 | Wallet | Only a **pending** review can be approved; rejected/expired → 409 + audit. |
| 2 | Bank | **One transaction per PaymentMandate**; reuse → 409; DB unique `mandate_id`. |
| 3 | Admin/Audit | Every admin action is audited, including **denied** attempts. |
| 4 | Audit | **Append-only**: resets keep history, `reset/audit` refused, code guard blocks update/delete. |

## Round 2 — remaining code vs UML mismatches
### Shopping Agent (Jayalath)
- **Interprets the request** deterministically: keywords from the text, ignoring filler words. If no usable keyword is found → **422 "Please describe the product"** (the UML "Constraints clear? → ask to clarify" path).
- **Searches the catalogue** with the keywords + budget and ranks results by matched keywords. Shows "no matches" with progress. The UI now actually uses the typed request (before, it used only the budget).
- Session stores the `original_intent` + interpreted `constraints` snapshot. Progress rows carry the `trace_id`.
- **Agent prepares the mandate content** (`POST /api/shopping/checkouts/{id}/mandate-contents`), unsigned, status `prepared`. The Wallet can only approve content the Agent prepared.
- **Agent relays the CheckoutMandate** to the Merchant (`POST /api/shopping/checkouts/{id}/checkout-mandate`) and reports the result.
- *Still proposed (as marked in the UML):* the LLM adapter and live streaming.

### Merchant (Dahamsa)
- The checkout stores a **snapshot of the exact terms**: session, product, quantity, unit price. The signed Checkout JWT includes the item list.
- **Verifies the CheckoutMandate** against its own Checkout JWT (signature, checkout hash, total, expiry) → `mandate_verified`.
- **Validates the payment result as untrusted**: approved outcome, mandate bound to this checkout hash, amount and currency match, CheckoutMandate verified. A mismatch → 409 + audit, and no order.
- Order completion is shared by the Merchant endpoint and the Wallet's forward.

### Secure Wallet (Seneviratne)
- **Verifies the merchant Checkout JWT** (signature, binding, terms, expiry) before display and approval. Tampered evidence → 409, no mandates.
- The review shows the **exact item, quantity, unit price, merchant, total, expiry, the original request and the evidence status**.
- Approval signs the Agent-prepared content. The PaymentMandate is **bound to the selected credential**, and the credential must belong to the shopper. The approval record stores what was presented (`presented_summary`, `requested_at`, `wallet_id`).
- **Wallet submits the PaymentMandate** to the Bank (`POST /api/wallet/payments`) and **forwards an approved result to the Merchant**. The Bank screen is now a read-only queue.
- Mandates store `schema_version`, `checkout_hash`, `expires_at`, `credential_id`, `issuer_id` (single-table form of the UML subtypes).

### Mock Bank (Kamburawala)
- **Evidence first, then idempotency** (UML order). It checks schema/version, user-authorized status, signature, checkout binding (id + hash), amount/currency, **expiry**, **CheckoutMandate verified by Merchant** and **credential owned by the paying account**. Any failure → 422 structured rejection, **no transaction, no debit**.
- **Per-payment limit + daily limit** (new scenario **G** = daily limit exceeded).
- Transactions store `currency`. Receipts store `total_amount`, `currency` and a receipt document.

### Audit & Monitoring (Udeshika)
- Every event has an **`actor_id`** (e.g. `shopper-demo`, `merchant`, `admin`) and a **`session_id`** (resolved from the trace).
- **Redaction is recursive** (nested objects and lists; keys containing signature/token/secret/password/jwt).
- **Audit search needs the audit-search role** (`X-Audit-Token`). Denied searches are themselves audited.
- **Health monitor** probes each component's own store and reports status, latency and check time.
- The admin demo token and audit token can be changed by environment variable (`ADMIN_TOKEN`, `AUDIT_TOKEN`; frontend `VITE_AUDIT_TOKEN`).

## UML updated to match sensible code choices (in `UML_fixed/`)
- **Merchant ER:** INVENTORY_RECORD replaced by **CART_ITEM** (stock is a PRODUCT column); CART 1 — 0..1 CHECKOUT; `checkout_jwt` added.
- **Merchant class:** Cart has `items: CartItem[1..*]`; Cart–Checkout `0..1`; `validatePaymentResult()` added.
- **Wallet ER:** the note says the mandate subtypes are stored as one table with a `mandate_type` discriminator.
- **Agent ER:** session `budget`; progress `step (status); message`.
- **All 5 "MVP comparison" notes** rewritten to describe the current code.

## Still not done (larger work, team decision)
- **Separate services:** the code is still one backend app. Hand-offs are now in-process calls that follow the UML route, not network calls between services.
- **Class diagrams vs code:** the code uses endpoint functions, not service classes like `WalletService`. Refactoring into classes is possible but a big change.
- **Real login, roles and 2FA:** demo tokens stand in for them (FR-01 is partial).
- **LLM adapter and SSE/WebSocket streaming:** proposed in the UML.
- **Safety under parallel requests:** row locking or atomic stock/balance updates, plus a database trigger for audit immutability (needs a migration tool).

## Before running
- **Delete the old local database** (`backend/agentpay.db`). The schema changed and there are no migrations.
- Backend: `pip install -r requirements.txt && python -m pytest -q`
- Frontend: `npm ci && npm test && npm run build`
