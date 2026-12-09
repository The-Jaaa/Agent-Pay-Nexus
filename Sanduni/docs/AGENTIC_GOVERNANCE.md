# Agentic governance in AgentPay Nexus

## 1. Purpose and scope

The Shopping Agent is the only component that uses an AI model, and model use is optional. It interprets a shopping request, searches the Merchant catalogue, and can build a cart and request a checkout after an offer is selected. Approval, payment authorization and order completion belong to the Secure Wallet, Mock Bank and Merchant. The demo uses simulated data and money. The evidence below is from `main` at `aa31e40`. Paths are relative to `Sanduni/`.

## 2. Agent boundary

| Action | Who may do it | Enforced where | Proving test |
| --- | --- | --- | --- |
| Interpret a request and search offers | Shopping Agent. Gemini supplies extraction fields only. | `backend/app/routers/shopping.py::understand`, `backend/app/routers/shopping.py::offers` | `backend/tests/shopping/test_gemini_understanding.py::test_uses_valid_gemini_terms_and_sends_only_query_and_budget`, `backend/tests/test_api_contracts.py::test_search_parses_query_budget_and_quantity` |
| Select an offer, update the cart and request a review | The shopper selects an offer in the demo flow. Shopping Agent calls Merchant and requests a Secure Wallet review. | `backend/app/routers/shopping.py::select_offer`, `backend/app/routers/merchant.py::update_cart`, `backend/app/routers/wallet.py::create_review` | `backend/tests/test_api_contracts.py::test_shopper_approval_completes_order_and_replays_once` checks that a review exists and orders and debits are empty before approval. |
| Approve or reject exact terms and sign mandates | The shopper acts through Wallet. The backend validates a demo approval credential and signs on the Trusted Surface. | `backend/app/routers/wallet.py::approve_checkout`, `backend/app/routers/wallet.py::approve_review`, `backend/app/routers/wallet.py::reject_checkout` | `backend/tests/test_api_contracts.py::test_rejected_checkout_requires_a_new_review`, `backend/tests/test_end_to_end.py::test_full_purchase_flow_is_traced_end_to_end`. These cover an explicit decision in the flow. Real shopper authentication is absent. |
| Verify the approved checkout terms | Merchant. Shopping Agent can relay an approved Wallet mandate. | `backend/app/routers/shopping.py::handle_mandates`, `backend/app/routers/merchant.py::verification` | `backend/tests/test_api_contracts.py::test_price_change_blocks_approval_and_requests_fresh_terms`, `backend/tests/test_end_to_end.py::test_full_purchase_flow_is_traced_end_to_end` |
| Authorize a debit | Mock Bank. Only Secure Wallet may call the protected Bank HTTP endpoint. | `backend/app/routers/bank.py::authorize`, `backend/app/routers/bank.py::authorize_payment` | `backend/tests/test_api_contracts.py::test_bank_authorization_replay_limits_and_bad_evidence` |
| Complete the order and adjust stock | Merchant, after Wallet forwards the bound Bank result in the current flow. | `backend/app/routers/wallet.py::forward_result`, `backend/app/routers/merchant.py::settle_payment` | `backend/tests/test_end_to_end.py::test_full_purchase_flow_is_traced_end_to_end` checks one completed order, one debit and one stock decrement. |

## 3. Implemented controls

### A. Explicit approval and rejection

In the current purchase flow, `POST /api/wallet/reviews/{id}/approve` starts the payment sequence. Wallet checks that the mock credential is active and belongs to the session's shopper, and calls Bank only after Merchant accepts the checkout mandate. Offer selection and a pending Wallet decision produce no payment. Rejection records the session decision and withdraws the Merchant snapshot when it is still pending, unexpired and bound to the same trace. Repeating the rejection leaves the audit events unchanged, and a later approval conflicts. Enforcement: `backend/app/routers/wallet.py::approve_review`, `backend/app/routers/wallet.py::approve_checkout`, `backend/app/routers/wallet.py::reject_checkout`, `backend/app/routers/merchant.py::withdraw_checkout`.

Evidence: `backend/tests/test_api_contracts.py::test_direct_service_routes_bind_jwt_and_trace`, `backend/tests/test_api_contracts.py::test_rejected_checkout_requires_a_new_review`, `backend/tests/test_wallet_rejection.py::test_wallet_rejection_withdraws_merchant_checkout_once`, `backend/tests/test_merchant_withdraw.py::test_withdraw_leaves_non_pending_and_expired_checkouts_unchanged`.

Scope: Bank also supports a separate Wallet-authenticated HTTP call with the required payment evidence. In the legacy flow Wallet approval produces the stored mandates and a subsequent Bank call performs authorization. Enforcement and evidence: `backend/app/routers/wallet.py::approve_legacy`, `backend/app/routers/bank.py::authorize_payment`, `backend/tests/test_flow.py::test_connected_flow_is_idempotent_and_completes_order_once`.

### B. Merchant-signed checkout and current terms

Merchant signs a Checkout JWT containing the checkout ID, merchant ID, total, currency and expiry. Wallet verifies the JWT at review creation and verifies it again at approval, checking expiry and the stored claims hash. Merchant checks that the cart still matches the snapshot and that the products remain active, in stock and at the same prices. Merchant compares the signed checkout mandate to the expected snapshot fields before Wallet proceeds to the Bank. This blocks payment on an expired, invalid or stale checkout. Item names and the displayed budget are separate review data. Enforcement: `backend/app/routers/merchant.py::create_snapshot`, `backend/app/security.py::require_checkout_claims`, `backend/app/routers/wallet.py::create_review`, `backend/app/routers/wallet.py::approve_review`, `backend/app/routers/merchant.py::review_terms_current`, `backend/app/routers/merchant.py::verification`, `backend/app/routers/wallet.py::review_projection`.

Evidence: `backend/tests/test_api_contracts.py::test_expired_or_invalid_review_token_cannot_authorize`, `backend/tests/test_api_contracts.py::test_changed_cart_supersedes_old_checkout_without_signing`, `backend/tests/test_api_contracts.py::test_price_change_blocks_approval_and_requests_fresh_terms`, `backend/tests/test_wallet_review_details.py::test_wallet_review_shows_items_and_budget_with_original_checkout_evidence`.

### C. User-authorized mandates

On approval Wallet issues CheckoutMandate and PaymentMandate envelopes. The latter carries the checkout mandate ID, checkout hash, merchant, amount, account and expiry. The server applies HMAC-SHA256 to the canonical payload. Merchant verifies the checkout envelope and Bank verifies the payment envelope, checking the configured key identifier, payload hash, HMAC and the exact role `TrustedSurface(UserAuthorized)`. This rejects altered payloads and unexpected signer metadata. The HMAC establishes possession of the demo signing secret. Human identity still rests on the mock credential. Enforcement: `backend/app/routers/wallet.py::approve_review`, `backend/app/security.py::signed_mandate`, `backend/app/security.py::sign`, `backend/app/security.py::verify_signature`, `backend/app/security.py::verify_envelope`, `backend/app/routers/merchant.py::verification`, `backend/app/routers/bank.py::payment_reason`.

Evidence: `backend/tests/test_api_contracts.py::test_bank_authorization_replay_limits_and_bad_evidence` rejects a changed signature, and `backend/tests/test_end_to_end.py::test_full_purchase_flow_is_traced_end_to_end` covers accepted checkout evidence and a consumed payment mandate. The signer-role and key-ID checks have no dedicated negative assertion.

### D. Budget and model output

The rules choose the lowest of the submitted budget, recognized price limits in the query and an explicit maximum. Gemini can lower that cap. The response must match exactly the fields `keywords`, `max_price` and `quantity`. Local validation checks field types, normalizes and filters terms, limits model terms to three, and requires a finite positive model price when present and an inferred quantity from one to ten. Explicit shopper constraints can supply additional keywords or override the inferred quantity. Offer search divides the total cap by the requested quantity. Offer selection applies the total cap again to cart contents. Direct Merchant cart updates check the original session budget, so the tighter interpreted cap is specific to the Shopping Agent path. Enforcement: `backend/app/routers/shopping.py::interpret`, `backend/app/routers/shopping.py::validated_gemini_terms`, `backend/app/routers/shopping.py::understand`, `backend/app/routers/shopping.py::offers`, `backend/app/routers/shopping.py::select_offer`, `backend/app/shopping_gemini.py::_matches_schema`, `backend/app/routers/merchant.py::update_cart`, `backend/app/routers/merchant.py::update_cart_endpoint`.

Invalid model output or provider failure after any eligible retry falls back to the rules, with a short `fallback_reason` in the response and session-creation audit event. When Gemini is disabled or missing its credential, the rules run without a failure reason. If valid model terms yield no offers, the search can retry with rule terms under the same cap. Enforcement: `backend/app/shopping_gemini.py::gemini_interpret`, `backend/app/routers/shopping.py::understand`, `backend/app/routers/shopping.py::create_session`, `backend/app/routers/shopping.py::offers`.

Evidence: `backend/tests/shopping/test_gemini_understanding.py::test_rules_are_used_unless_both_gemini_settings_are_present`, `backend/tests/shopping/test_gemini_understanding.py::test_budget_caps_model_and_prompt_injection_requests`, `backend/tests/shopping/test_gemini_understanding.py::test_applies_explicit_constraints_and_recognized_price_caps`, `backend/tests/shopping/test_gemini_understanding.py::test_gemini_keywords_are_at_most_three_distinct_words`, `backend/tests/shopping/test_gemini_understanding.py::test_invalid_gemini_results_fall_back_to_rules`, `backend/tests/shopping/test_gemini_understanding.py::test_temporary_gemini_failure_retries_once_before_falling_back`, `backend/tests/shopping/test_gemini_understanding.py::test_empty_gemini_search_retries_rules_with_the_same_cap`, `backend/tests/test_api_contracts.py::test_search_parses_query_budget_and_quantity`. No dedicated test compares the interpreted cap with the original budget on the direct Merchant route.

### E. Bank account and spending limits

After accepting the mandate evidence, Bank declines payments from inactive accounts, payments over the per-payment limit, payments that would cross the daily limit and payments that exceed the balance. Bank counts approved authorizations and legacy ledger debits for that account in the current UTC day. An unsuccessful authorization does not debit the account. Enforcement: `backend/app/routers/bank.py::payment_reason`, `backend/app/routers/bank.py::daily_spent`, `backend/app/routers/bank.py::authorize`, `backend/app/routers/bank.py::authorize_legacy`.

Evidence: `backend/tests/test_api_contracts.py::test_daily_limit_counts_only_approved_debits_for_current_utc_day` covers an approved debit, a daily-limit decline and a later approval after moving the earlier debit outside the day. `backend/tests/test_flow.py::test_declined_payment_has_no_ledger_entry_but_has_result_and_audit` covers insufficient funds on the legacy path. Dedicated backend assertions for inactive-account and per-payment-limit declines are absent.

### F. Replay and duplicate protection

Bank replays the prior result for an identical idempotency key, evidence and trace, and rejects conflicting reuse. A new key cannot produce a second approved debit for the same checkout or payment mandate. Authorization records have unique fields for the key and approved checkout and mandate. Wallet replays its stored approval result, and Merchant checks for an existing settlement before applying stock changes. Direct Bank replay records its own audit event. A Wallet approval replay does not add purchase events. Enforcement: `backend/app/routers/bank.py::authorize`, `backend/app/routers/bank.py::payment_reason`, `backend/app/models.py::BankAuthorization`, `backend/app/routers/wallet.py::approve_review`, `backend/app/routers/merchant.py::settle_payment`.

Evidence: `backend/tests/test_api_contracts.py::test_bank_authorization_replay_limits_and_bad_evidence`, `backend/tests/test_api_contracts.py::test_concurrent_wallet_retries_share_the_same_order`, `backend/tests/test_end_to_end.py::test_full_purchase_flow_is_traced_end_to_end`.

### G. Service access and audit access

Protected HTTP routes match `X-AgentPay-Caller` to the configured token for that component, compare `X-Service-Token` and check the route's caller allowlist. A missing or empty service token setting makes calls claiming that component fail authentication. The in-process calls use Python functions directly, so these HTTP checks do not apply to them. The Bank HTTP endpoint also requires Secure Wallet for legacy authorizations. Enforcement: `backend/app/transport.py::token_matches`, `backend/app/transport.py::permitted_caller`, `backend/app/transport.py::service_access`, `backend/app/routers/bank.py::authorize_payment`.

Audit reads and aggregate audit health accept the authenticated Audit component or `X-Admin-Token`. Audit submission always requires an authenticated component matching the submitted component. Admin demo operations require the shared admin token. If the admin setting is absent when running FastAPI directly, the app uses a built-in demo value. With an empty setting, the admin-token check rejects every request. D2 Compose requires a nonempty admin value. Enforcement: `backend/app/transport.py::audit_access`, `backend/app/transport.py::admin_access`, `backend/app/routers/audit.py::list_audit_events`, `backend/app/routers/audit.py::all_health`, `backend/app/routers/audit.py::submit_audit_event`, `backend/app/routers/audit.py::reset_all`, `docker-compose.yml`.

Evidence: `backend/tests/test_api_contracts.py::test_direct_service_routes_bind_jwt_and_trace`, `backend/tests/test_api_contracts.py::test_bank_authorization_replay_limits_and_bad_evidence`, `backend/tests/test_api_contracts.py::test_audit_requires_credentials_filters_and_redacts`, `backend/tests/test_api_contracts.py::test_health_probes_have_real_readiness_and_timeout`, `backend/tests/test_flow.py::test_admin_actions_require_authorization`. These exercise authorized and denied requests. They do not explicitly unset a service token or test both authentication methods on each Audit route.

### H. Traceability and audit allowlist

HTTP middleware validates or assigns `X-Trace-Id` and returns it on the response. Workflow handlers using `bind_trace` adopt the stored trace and reject a conflicting supplied trace. The Audit submission route requires the header to match its body. The audit writer limits component, event type and outcome using the allowlists and redacts recognized sensitive details before storage. Merchant registers `checkout.withdrawn` in its event set. A trace identifies a workflow and provides no proof of caller identity. Enforcement: `backend/app/transport.py::install_transport`, `backend/app/transport.py::bind_trace`, `backend/app/routers/audit.py::submit_audit_event`, `backend/app/common.py::audit`, `backend/app/observability.py::EVENTS`, `backend/app/observability.py::OUTCOMES`, `backend/app/observability.py::redact`, `backend/app/routers/merchant.py::withdraw_checkout`.

The I1 purchase with one offer search records these ten events. The first eight are asserted in order from oldest to newest.

| Sequence | Component | Event | Outcome |
| --- | --- | --- | --- |
| 1 | Shopping Agent | `shopping.session.created` | success |
| 2 | Shopping Agent | `shopping.catalogue.searched` | success |
| 3 | Merchant | `cart.created` | success |
| 4 | Merchant | `checkout.jwt.created` | success |
| 5 | Secure Wallet | `checkout.review.requested` | pending |
| 6 | Secure Wallet | `checkout.approved` | success |
| 7 | Merchant | `checkout.mandate.verified` | success |
| 8 | Mock Bank | `payment.authorization` | approved |
| 9–10 | Merchant | `order.completed` | success |
| 9–10 | Secure Wallet | `payment.result.forwarded` | success |

Merchant records completion before Wallet records forwarding. Both events may share a timestamp, and the audit reader sorts only by creation time, so the test compares the last two as an unordered pair. All ten events share the trace ID. The final three share the Bank transaction ID. Evidence: `backend/app/routers/audit.py::list_audit_events`, `backend/app/routers/wallet.py::forward_result`, `backend/tests/test_end_to_end.py::test_full_purchase_flow_is_traced_end_to_end`, `backend/tests/test_api_contracts.py::test_audit_requires_credentials_filters_and_redacts`, `backend/tests/test_api_contracts.py::test_search_parses_query_budget_and_quantity`.

### I. Prompt handling and provider credential

Gemini receives the shopper query and numeric budget as data. The system instruction tells the model to ignore instructions inside the query. Local schema and spending checks limit the effect of model output. The application sends the provider credential in an HTTPS request header and excludes it from the URL and request body. It exposes short failure codes and does not log the raw provider response or exceptions on this path. If an enabled Gemini request contains the exact configured credential, the adapter declines the outbound call and returns `gemini_invalid`. Model keywords containing that credential are also discarded. Enforcement: `backend/app/shopping_gemini.py::_generate_content`, `backend/app/shopping_gemini.py::gemini_interpret`, `backend/app/routers/shopping.py::understand`.

Evidence and limit: `backend/tests/shopping/test_gemini_understanding.py::test_uses_valid_gemini_terms_and_sends_only_query_and_budget` checks the request body and header with mocked transport. `backend/tests/shopping/test_gemini_understanding.py::test_provider_output_cannot_put_the_key_in_session_progress_or_audit` checks a credential echoed by the provider against captured app logs, response, progress and audit details. There is no dedicated test for credentials pasted into the input. The guard stops the Gemini call only. The Shopping Agent runs the rules and still stores and echoes the original query. The general audit redactor does not include the Gemini setting in its configured-value filter. External provider logging and broader prompt-injection resistance were not verified. Review: `backend/app/routers/shopping.py::create_session`, `backend/app/observability.py::SECRET_SETTINGS`.

## 4. Mapping to governance concerns

| Concern | Implemented control and scope |
| --- | --- |
| Agent identity | G checks a declared component and a matching static service credential on protected HTTP routes. The in-process Shopping Agent has no independent runtime identity. |
| Least privilege | A and G separate Shopping Agent capabilities from protected Wallet and Bank duties. Some demo and compatibility routes have wider access. |
| Human in the loop | A and C require a Wallet decision before the normal payment flow and bind approved terms to server-signed evidence. User identity is simulated. |
| Spending limits | D and E enforce the shopping cap and independent account limits. |
| Input and output validation | B, C, D and I validate checkout evidence, mandates and model output, and constrain which model fields can affect a request. |
| Auditability | G and H authorize audit access, correlate events and restrict the event vocabulary. |
| Replay protection | A and F cover repeated decisions, Bank authorization and Merchant settlement. |
| Secret handling | G, H and I keep configured service credentials at the backend, redact selected audit details and bound provider credential exposure. |

## 5. Known gaps

- **Identity and key custody.** One FastAPI app houses five logical modules. Shared HMAC signing secrets and an administrator token support the demo. There is no per-user login or role assignment, and the Wallet's default mock credential is neither a user-held proof nor a production consent record. Wallet decision routes and the review list do not have shopper authentication dependencies. Review: `backend/app/main.py::lifespan`, `backend/app/security.py::signed_mandate`, `backend/app/transport.py::admin_access`, `backend/app/schemas.py::ApprovalDecision`, `backend/app/routers/wallet.py::wallet_reviews`, `backend/app/routers/wallet.py::approve_checkout`.
- **Compatibility and callback trust.** The legacy cart, checkout and order-completion routes have no service-token guard. The legacy order-completion handler does check for an approved stored payment. The current Merchant callback checks Wallet caller access and checkout binding and trusts the supplied payment outcome. It does not independently fetch the Bank record or verify a Bank-signed receipt. Review: `backend/app/routers/merchant.py::create_cart`, `backend/app/routers/merchant.py::create_checkout`, `backend/app/routers/merchant.py::complete_order`, `backend/app/routers/merchant.py::settlement_endpoint`, `backend/app/routers/merchant.py::settle_payment`.
- **Audit retention.** Audit records are database rows that the authorized demo reset can delete. The HTTP list does not resolve timestamp ties. The evidence does not establish tamper-resistant retention. Review: `backend/app/routers/audit.py::reset_component`, `backend/app/routers/audit.py::list_audit_events`.
- **Model-data handling and test coverage.** The demo persists shopper queries. The outbound provider check is narrow and the automated Gemini tests mock the network. Dedicated coverage gaps for signer metadata, inactive-account and per-payment-limit declines, absent service settings and a credential pasted into model input are noted above.

## 6. Proposed WSO2 integration

WSO2 has requested agentic governance. Product selection, deployment requirements and ownership are awaiting confirmation. The following are proposals. No WSO2 integration has been configured or tested. The D2 nginx configuration already routes the browser's same-origin `/api` requests to FastAPI. That gives an on-premises deployment one HTTP insertion point. Source: `frontend/nginx.conf`, `docker-compose.yml`.

| Proposal | Changes in AgentPay Nexus | Behavior to preserve |
| --- | --- | --- |
| API gateway in front of `/api` on the on-premises Docker deployment | Route the nginx API location through the gateway. Define rate limits, per-agent API credentials or OAuth scopes, and request logging with credential and payload redaction. Preserve the trace header and restrict direct access that could bypass the gateway. Add or adapt caller validation in `backend/app/transport.py::permitted_caller` for gateway-verified identities. In-process calls would still require separate policy hooks if they must be governed independently. | Keep the same-origin browser API and existing business rules, checkout checks and audit event semantics. |
| Identity provider and managed signing-key custody | Authenticate the agent and users, map principals to shopper and module roles, and enforce shopper ownership on Wallet reads and decisions. Replace the shared HTTP access checks with verified identities. Use a designated signing service or key store with an agreed owner and rotation plan. Adapt `backend/app/transport.py::service_access`, `backend/app/transport.py::admin_access`, `backend/app/routers/wallet.py::approve_review`, `backend/app/security.py::signed_mandate` and `backend/app/security.py::verify_envelope` to the selected identity and signing scheme. | Preserve the explicit Wallet decision and binding of the exact checkout terms to payment evidence, with Merchant and Bank verification and idempotency. |
| Optional move to Choreo Cloud under D1 | Build the existing web and API images separately, configure managed PostgreSQL and deployment credentials, and map `/api` through the selected ingress or proxy. Adapt Compose-specific upstream discovery in `frontend/nginx.conf` and provide the database connection through deployment settings. | Keep the React and FastAPI components, database model, checkout decisions and audit correlation. |

## 7. Questions for WSO2

- Which governance product and setup should the team target?
- Must that integration run in the demo, and which controls must reviewers see?
- Who should own checkout and mandate signing keys, and who handles rotation?
- Is the target an on-premises Docker deployment or Choreo Cloud?
