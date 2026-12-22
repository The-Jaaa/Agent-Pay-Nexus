# AgentPay Nexus — test plan and test report

Version: main at `d85288f` (PR #55) · Report date: 21 December 2026

## 1. Purpose and scope

This document describes how AgentPay Nexus is tested and records the results. It covers the five components and the WSO2 integration:

| Component | Owner | In scope |
|---|---|---|
| Shopping Agent | Jayalath J.H.P.H.K. | Request understanding (rules and Gemini), offers, checkout hand-off, payment outcome |
| Merchant | Dahamsa WKMS | Catalogue, search, carts, signed checkouts, mandate verification, orders, withdrawal on rejection |
| Secure Wallet | Seneviratne MVTP | Review of exact terms, approval and signing, rejection, mandate vault |
| Mock Bank | Kamburawala K.K.D.S.V. | Authorization checks, limits, idempotency, ledger |
| Audit Console | Udeshika P S | Append-only audit trail, redaction, health, admin scenarios and reset |
| WSO2 integration | Team | AI Gateway route, Agent Manager telemetry, AgentID authentication |

Out of scope:
- Real payment networks, real cards and real money. All data is simulated.
- User login. The demo uses one seeded shopper and an administrator token.
- Load and performance testing.

## 2. Test strategy

| Level | Tool | What it proves | Count |
|---|---|---|---|
| Backend unit and integration | pytest, FastAPI TestClient, SQLite | Business rules, security checks, API contracts, WSO2 settings, audit | 246 |
| Frontend component | Vitest, React Testing Library, jsdom | Each workspace renders the right states and calls the right APIs | 41 |
| End-to-end (E2E) | Playwright (Chromium) | Real browser against the real backend and frontend: full purchases, rejections, scenarios, security, UI | 23 |
| Accessibility | axe-core in Playwright | 11 views × 2 themes × 2 widths = 44 scans, with 0 serious or critical findings | 4 tests |
| Build | Docker Compose | The production images still build | CI job |
| Manual WSO2 verification | Demo PC with Agent Manager | Live Gemini through the AI Gateway, Agent Manager traces, AgentID | Checklist (§7) |

Principles:
- **Deterministic.** Automated tests never call Gemini or WSO2. The Shopping Agent uses local rules, and WSO2 behavior is tested with mocks.
- **Isolated.** Each E2E test resets the demo database first, and uses fake, non-secret settings.
- **Security first.** Negative tests prove that invalid tokens, forged mandates, replayed keys and limit breaches are refused, and that nothing is paid.
- **Continuous.** GitHub Actions runs every level on each pull request and on every push to `main`.

## 3. Test environment

| Item | Value |
|---|---|
| Backend | Python 3.12, FastAPI, SQLite in tests, PostgreSQL 17 in Docker |
| Frontend | Node 22, React, Vite |
| Browser | Chromium (Playwright) |
| CI | GitHub Actions `AgentPay CI` (`.github/workflows/ci.yml`), ubuntu-latest, jobs `backend`, `frontend`, `e2e`, `docker`, `lint` |
| Local platforms checked | Windows 11 (team laptops), Linux (CI and review) |
| Demo data | Account •••• 4242, balance $500, $250 per payment, $500 per day; 187 products, including Sony WH-CH720N ($128, 12 in stock) |

How to run (from `Sanduni/`):

```bash
cd backend && python -m pytest
```

```bash
cd frontend && npm ci && npm test && npm run build
```

```bash
cd e2e && npm ci && npx playwright install chromium && npm test
```

## 4. Test cases

Result legend: **P** = passed in the run recorded in §6.

### 4.1 Shopping Agent

| ID | Test case | Expected result | Automated by | Result |
|---|---|---|---|---|
| SA-01 | Parse "headphones under $150" | Keywords, budget 150, quantity 1 | `test_interpret_request`, E2E `headphone request is understood by rules…` | P |
| SA-02 | Quantity request "2 headphones under $300" | Quantity 2; offers show price × 2 | `test_search_parses_query_budget_and_quantity`, E2E `quantity two shows…` | P |
| SA-03 | Greeting or unclear request | Asks for clarification; no search | `test_greeting_asks_for_clarification_instead_of_searching` | P |
| SA-04 | No catalogue match ("something nice") | Helpful no-results reply | E2E `a request with no matches…`, Vitest `explains when the catalogue has no match` | P |
| SA-05 | More than 12 offers | First 12 shown; "Show all" expands in order | E2E `more than twelve grocery offers…`, Vitest | P |
| SA-06 | Example chips | Fill the form without submitting | E2E and Vitest `fills an example without submitting…` | P |
| SA-07 | Gemini used only when fully configured | Rules otherwise; only the query and budget are sent | `test_rules_are_used_unless_both_gemini_settings_are_present`, `test_uses_valid_gemini_terms…` | P |
| SA-08 | Prompt injection in the request | Budget cap and keywords cannot be overridden by the model | `test_budget_caps_model_and_prompt_injection_requests` | P |
| SA-09 | Gemini error or invalid output | One retry for temporary errors, then fallback to rules | `test_temporary_gemini_failure_retries_once…`, `test_invalid_gemini_results_fall_back_to_rules` | P |
| SA-10 | Secrets in a query or model output | Never reach the session, progress, audit or transport | `test_credentials_in_the_query_never_reach_transport_or_session`, `test_provider_output_cannot_put_the_key…` | P |
| SA-11 | Payment outcome shown to the shopper | Completed, rejected (with reason) or declined, recorded once | `tests/shopping/test_payment_outcome.py` (4) | P |

### 4.2 Merchant

| ID | Test case | Expected result | Automated by | Result |
|---|---|---|---|---|
| ME-01 | Catalogue seed | 187 products; reset restores the seed; reseeding is idempotent | `test_full_seed_is_default_idempotent…`, `test_reset_restores_full_seed` | P |
| ME-02 | Search and filters | Matches name, description, brand and category; paging and counts are correct | `test_catalogue_search_matches…`, `test_category_filter_paging_and_counts` | P |
| ME-03 | Signed checkout | JWT bound to cart, payee, total, currency, expiry and trace | `test_direct_service_routes_bind_jwt_and_trace` | P |
| ME-04 | Cart changed after checkout | Old checkout superseded and never signed | `test_changed_cart_supersedes_old_checkout_without_signing` | P |
| ME-05 | Price changed before approval | Approval blocked; fresh terms required | `test_price_change_blocks_approval_and_requests_fresh_terms` | P |
| ME-06 | Wallet rejection | Pending checkout becomes "rejected" once; the same cart can check out again | `tests/test_merchant_withdraw.py` (3), `test_wallet_rejection_withdraws_merchant_checkout_once` | P |
| ME-07 | Out of stock (scenario D) | Sony shows "Not enough stock" and cannot be selected | E2E `scenario D prevents selecting…` | P |
| ME-08 | Inventory view | Stock states, open checkouts, revenue from completed orders | Vitest `tests in merchant/Merchant.test.tsx` (5) | P |

### 4.3 Secure Wallet

| ID | Test case | Expected result | Automated by | Result |
|---|---|---|---|---|
| WA-01 | Review shows exact terms | Items, payee, total, budget check, expiry and security checks | `test_wallet_review_shows_items_and_budget…`, Vitest `shows the exact terms…` | P |
| WA-02 | Approve | Signs CheckoutMandate and PaymentMandate (TrustedSurface(UserAuthorized)); order completes | `test_shopper_approval_completes_order_and_replays_once`, E2E `Sony purchase completes…` | P |
| WA-03 | Reject | Nothing signed or paid; Merchant shows "Rejected" | E2E `Wallet rejection closes the checkout…`, Vitest `rejects without signing anything` | P |
| WA-04 | Approve after reject | Refused (decision conflict); a new review is required | `test_rejected_checkout_requires_a_new_review` | P |
| WA-05 | Expired or invalid review token | Cannot authorize payment | `test_expired_or_invalid_review_token_cannot_authorize` | P |
| WA-06 | Concurrent approval retries | Share the same order; one debit | `test_concurrent_wallet_retries_share_the_same_order` | P |
| WA-07 | Mandate vault | Shows the mandate chain and filters issued mandates | Vitest `shows the mandate chain…` | P |

### 4.4 Mock Bank

| ID | Test case | Expected result | Automated by | Result |
|---|---|---|---|---|
| BA-01 | Successful authorization | Balance $500 → $372; one ledger debit | E2E `Sony purchase completes…` | P |
| BA-02 | Insufficient funds (scenario B) | Declined `insufficient_funds`; no debit; no order | E2E `scenario B declines…` | P |
| BA-03 | Per-payment limit (scenario C) | Declined `payment_limit_exceeded`; no debit | E2E `scenario C declines…` | P |
| BA-04 | Daily limit (scenario G) | Declined `daily_limit_exceeded`; counts only today's (UTC) approved debits | E2E `scenario G declines…`, `test_daily_limit_counts_only_approved_debits…` | P |
| BA-05 | Missing or forged mandate evidence | Refused before any balance check | `test_bank_authorization_replay_limits_and_bad_evidence` | P |
| BA-06 | Same idempotency key, same request | Original result replayed; no second debit | E2E `same payment idempotency key and request…`, `test_connected_flow_is_idempotent…` | P |
| BA-07 | Same key, different request | 409, audited | E2E `…different request returns 409`, `test_conflicting_request_with_same_idempotency_key…` | P |
| BA-08 | Declined payment | No ledger entry, but a result and an audit event | `test_declined_payment_has_no_ledger_entry…` | P |

### 4.5 Audit Console and administration

| ID | Test case | Expected result | Automated by | Result |
|---|---|---|---|---|
| AU-01 | Full purchase trace | Exactly 10 events, in order, under one trace ID | `test_full_purchase_flow_is_traced_end_to_end`, E2E `Sony purchase completes…` | P |
| AU-02 | Ordering when timestamps tie | Write order is preserved | `tests/test_audit_order.py` (2) | P |
| AU-03 | Redaction | Admin token and provider keys are never stored or shown | `tests/test_audit_redaction.py` (2), `test_audit_requires_credentials_filters_and_redacts` | P |
| AU-04 | Admin authorization | Wrong or missing token refused; no data shown | `test_admin_actions_require_authorization`, E2E `Audit Console rejects an incorrect token…` | P |
| AU-05 | Scenarios and reset | Loading a scenario applies its settings; reset restores scenario A | E2E `Reset demo data restores scenario A…`, Vitest `loads a scenario…` | P |
| AU-06 | Health | Real readiness probes with a timeout | `test_health_probes_have_real_readiness_and_timeout` | P |

### 4.6 WSO2 integration (automated, with mocks)

| ID | Test case | Expected result | Automated by | Result |
|---|---|---|---|---|
| WS-01 | AI Gateway route | Uses only the gateway credentials, never the direct Gemini key | `test_gateway_uses_only_gateway_credentials` | P |
| WS-02 | Gateway refusal (401/403) | Fallback to rules with `gemini_gateway_denied`; no retry | `test_gateway_status_falls_back_to_rules` | P |
| WS-03 | Gateway TLS | Certificate and hostname verification kept with a custom CA | `test_gateway_ca_keeps_certificate_and_hostname_verification` | P |
| WS-04 | Agent Manager telemetry | Spans only when fully configured; no prompts, keys or payment data; exporter errors don't break requests | `tests/test_agent_telemetry.py` (9) | P |
| WS-05 | AgentID off / optional / required | Modes behave as specified; required mode refuses the service token | `tests/test_agent_identity.py` (38) | P |
| WS-06 | AgentID invalid or missing token | 403 `agent_identity_invalid` / `agent_identity_required`; never falls through | `test_required_rejects_invalid_tokens`, `test_optional_invalid_bearer_never_falls_through` | P |
| WS-07 | AgentID configuration missing | Fails closed | `test_required_missing_configuration_fails_closed` | P |

### 4.7 User interface and accessibility

| ID | Test case | Expected result | Automated by | Result |
|---|---|---|---|---|
| UI-01 | Theme toggle | Light/dark persists after reload | E2E `light and dark theme preference persists…`, Vitest | P |
| UI-02 | Inspector | Shows explanations only when On | E2E `Inspector reveals explanations…`, Vitest | P |
| UI-03 | Keyboard only | A full purchase with Tab and Enter | E2E `a purchase is possible with Tab and Enter alone` | P |
| UI-04 | Mobile width | No page-wide horizontal scroll at 375 px in any workspace | E2E `375 px viewport has no page-wide horizontal overflow…` | P |
| UI-05 | Accessibility | 0 serious or critical axe findings on 11 views, both themes, 1440 px and 375 px | E2E `a11y.spec.ts` (4 tests, 44 scans) | P |

## 5. Requirements traceability

| Requirement | Test cases |
|---|---|
| The AI agent can find offers but can never pay | WA-02, WA-03, WA-04, BA-05 |
| Payment requires the shopper's signed approval of exact terms | WA-01, WA-02, ME-03, ME-04, ME-05 |
| The Bank enforces balance and limits | BA-01 to BA-04 |
| No double charging | BA-06, BA-07, WA-06 |
| Every step is auditable and secrets are never exposed | AU-01 to AU-03, SA-10, WS-04 |
| Only administrators can see audit data or change the demo | AU-04, AU-05 |
| WSO2 governs LLM access, observes the agent and verifies its identity | WS-01 to WS-07, §7 |
| Safe fallback when Gemini or WSO2 is unavailable | SA-09, WS-02, WS-04 |
| Usable and accessible interface | UI-01 to UI-05 |

## 6. Results

| Suite | Tests | Passed | Failed | Evidence |
|---|---|---|---|---|
| Backend (pytest) | 246 | 246 | 0 | [Linux CI `backend` job on `3ce569e`](https://github.com/The-Jaaa/Agent-Pay-Nexus/actions/runs/50990811260/job/157420713765) |
| Frontend (Vitest) | 41 | 41 | 0 | Local Vitest run and production build |
| E2E (Playwright) | 23 | 23 | 0 | Local Playwright run on Windows |
| Accessibility (axe) | 44 scans | 44 | 0 | 0 serious and 0 critical findings |
| Docker build | 1 | 1 | 0 | CI `docker` job on `d85288f` |

All four CI jobs passed on the merge commit `d85288f` (21 December 2026).

CI now also runs a `lint` job for Ruff, Prettier and ESLint.

The local Windows backend run passed 243 tests and hit three audit-order assertions for events with identical timestamps. The backend result above comes from Linux CI.

## 7. Manual verification: live WSO2 (demo PC)

WSO2 runs only on the 16 GB demo PC (Agent Manager in k3d), so these checks are manual. The most recent run was on 20 December 2026, after updating the demo PC to `8f4a5a2`.

| ID | Check | Expected | Result |
|---|---|---|---|
| MW-01 | Shopper request with the gateway configured | "Read by Gemini via WSO2 AI Gateway" | P |
| MW-02 | Warm-up purchase | Order confirmed; audit trace with 10 events | P |
| MW-03 | Agent Manager traces | `invoke_agent` → `execute_tool interpret_request` → `chat gemini-3.5-flash-lite`, `agentpay.llm_route=gateway`, token counts | P (recorded 18 December 2026) |
| MW-04 | Wrong gateway key | `gemini_gateway_denied`; purchase still completes with rules | P (18 December 2026) |
| MW-05 | AgentID script (`scripts/agentid_demo.py`) | 403 `agent_identity_required`, 403 `agent_identity_invalid`, 200 `auth=agentid` | P |
| MW-06 | Reset to scenario A | $500 balance, $250 / $500 limits, Sony stock 12, no open checkouts | P |

## 8. Defects found and fixed through testing

| Defect | Found by | Fix |
|---|---|---|
| A rejected checkout stayed "pending approval" in the Merchant until it expired | Code review and manual test | `withdraw_checkout` (Merchant) called from Wallet rejection; ME-06 |
| Selected offer button said "Selected" but announced "Select …" (screen readers) | axe (label-content-name-mismatch) | Accessible name now matches; PR #53 |
| Scrollable tables not reachable by keyboard on mobile | axe (scrollable-region-focusable) | Tables are focusable, named regions; PR #53 |
| Category chips cut off; visible scrollbars on narrow screens | Visual review | Chips wrap; hidden scrollbars with edge fade; PR #53 |
| Wide hyphens in product codes | Visual review | Tabular figures limited to numbers; PR #53 |

## 9. Limitations and risks

- **Live WSO2 is not in CI.** It depends on the demo PC, so it's covered by the mocked tests in §4.6 and the manual checklist in §7.
- **Browser coverage is Chromium only.**
- **No load or performance testing.**
- **No user login.** There is one demo shopper and an administrator token. Per-user isolation is not tested because it doesn't exist yet.
- **The live Gemini output varies.** The automated tests use rules, so the exact understanding with Gemini is checked manually.
- **A known npm audit advisory for Vite** is tracked as a follow-up dependency update.

## 10. Team acceptance testing (UAT)

Status: **planned, not yet run by members.**

Every core user flow in the [UAT checklist](UAT_CHECKLIST.md) is already verified in two other ways:

| User flow | Automated check (every CI run) | Manual check |
|---|---|---|
| Purchase and Wallet approval ("Order confirmed") | `e2e/tests/purchase.spec.ts` | Demo PC run (D1) |
| Bank balance after purchase ($372.00) | `e2e/tests/purchase.spec.ts` | Demo PC run (D1) |
| 10 audit events for the purchase | `e2e/tests/purchase.spec.ts`, `tests/test_audit_order.py` | Demo PC run (D1) |
| Rejection shown as Rejected by the Merchant | `e2e/tests/reject.spec.ts`, `tests/test_wallet_rejection.py` | |
| Scenarios B, C, D, G and reset ($500, stock 12) | `e2e/tests/scenarios.spec.ts` | Demo PC run (D1, reset) |

These are system tests run by code or by the developer, not acceptance by end users, so they are not counted as UAT. Member results from the checklist will be added to the table below when completed.

| Member | Date | Passed | Failed | Notes |
|---|---|---|---|---|
| Not yet run | | | | |
