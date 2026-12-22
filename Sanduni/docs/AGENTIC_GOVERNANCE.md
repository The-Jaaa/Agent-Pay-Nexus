# Agentic governance in AgentPay Nexus

## 1. Purpose and scope

The Shopping Agent is the only component that uses an AI model, and model use is optional. It interprets a shopping request, searches the Merchant catalogue, and can build a cart and request a checkout after an offer is selected. Approval, payment authorization and order completion belong to the Secure Wallet, Mock Bank and Merchant. The WSO2 evidence in Section 6 is from `origin/main` at `94e29c6`. Sections 2–5 preserve the G1 snapshot. Paths are relative to `Sanduni/`.

## 2. Agent boundary

| Action | Who may do it | Enforced where | Proving test |
| --- | --- | --- | --- |
| Interpret a request and search offers | Shopping Agent. Gemini supplies extraction fields only. | `backend/app/routers/shopping.py::understand`, `backend/app/routers/shopping.py::offers` | `backend/tests/shopping/test_gemini_understanding.py::test_uses_valid_gemini_terms_and_sends_only_query_and_budget`, `backend/tests/test_api_contracts.py::test_search_parses_query_budget_and_quantity` |
| Select an offer, update the cart and request a review | The shopper selects an offer in the demo flow. Shopping Agent calls Merchant and requests a Secure Wallet review. | `backend/app/routers/shopping.py::select_offer`, `backend/app/services/merchant_service.py::update_cart`, `backend/app/services/wallet_service.py::create_review` | `backend/tests/test_api_contracts.py::test_shopper_approval_completes_order_and_replays_once` checks that a review exists and orders and debits are empty before approval. |
| Approve or reject exact terms and sign mandates | The shopper acts through Wallet. The backend validates a demo approval credential and signs on the Trusted Surface. | `backend/app/routers/wallet.py::approve_checkout`, `backend/app/services/wallet_service.py::approve_review`, `backend/app/routers/wallet.py::reject_checkout` | `backend/tests/test_api_contracts.py::test_rejected_checkout_requires_a_new_review`, `backend/tests/test_end_to_end.py::test_full_purchase_flow_is_traced_end_to_end`. These cover an explicit decision in the flow. Real shopper authentication is absent. |
| Verify the approved checkout terms | Merchant. Shopping Agent can relay an approved Wallet mandate. | `backend/app/routers/shopping.py::handle_mandates`, `backend/app/services/merchant_service.py::verification` | `backend/tests/test_api_contracts.py::test_price_change_blocks_approval_and_requests_fresh_terms`, `backend/tests/test_end_to_end.py::test_full_purchase_flow_is_traced_end_to_end` |
| Authorize a debit | Mock Bank. Only Secure Wallet may call the protected Bank HTTP endpoint. | `backend/app/routers/bank.py::authorize`, `backend/app/routers/bank.py::authorize_payment` | `backend/tests/test_api_contracts.py::test_bank_authorization_replay_limits_and_bad_evidence` |
| Complete the order and adjust stock | Merchant, after Wallet forwards the bound Bank result in the current flow. | `backend/app/services/wallet_service.py::forward_result`, `backend/app/services/merchant_service.py::settle_payment` | `backend/tests/test_end_to_end.py::test_full_purchase_flow_is_traced_end_to_end` checks one completed order, one debit and one stock decrement. |

## 3. Implemented controls

### A. Explicit approval and rejection

In the current purchase flow, `POST /api/wallet/reviews/{id}/approve` starts the payment sequence. Wallet checks that the mock credential is active and belongs to the session's shopper, and calls Bank only after Merchant accepts the checkout mandate. Offer selection and a pending Wallet decision produce no payment. Rejection records the session decision and withdraws the Merchant snapshot when it is still pending, unexpired and bound to the same trace. Repeating the rejection leaves the audit events unchanged, and a later approval conflicts. Enforcement: `backend/app/services/wallet_service.py::approve_review`, `backend/app/routers/wallet.py::approve_checkout`, `backend/app/routers/wallet.py::reject_checkout`, `backend/app/services/merchant_service.py::withdraw_checkout`.

Evidence: `backend/tests/test_api_contracts.py::test_direct_service_routes_bind_jwt_and_trace`, `backend/tests/test_api_contracts.py::test_rejected_checkout_requires_a_new_review`, `backend/tests/test_wallet_rejection.py::test_wallet_rejection_withdraws_merchant_checkout_once`, `backend/tests/test_merchant_withdraw.py::test_withdraw_leaves_non_pending_and_expired_checkouts_unchanged`.

Scope: Bank also supports a separate Wallet-authenticated HTTP call with the required payment evidence. In the legacy flow Wallet approval produces the stored mandates and a subsequent Bank call performs authorization. Enforcement and evidence: `backend/app/services/wallet_service.py::approve_legacy`, `backend/app/routers/bank.py::authorize_payment`, `backend/tests/test_flow.py::test_connected_flow_is_idempotent_and_completes_order_once`.

### B. Merchant-signed checkout and current terms

Merchant signs a Checkout JWT containing the checkout ID, merchant ID, total, currency and expiry. Wallet verifies the JWT at review creation and verifies it again at approval, checking expiry and the stored claims hash. Merchant checks that the cart still matches the snapshot and that the products remain active, in stock and at the same prices. Merchant compares the signed checkout mandate to the expected snapshot fields before Wallet proceeds to the Bank. This blocks payment on an expired, invalid or stale checkout. Item names and the displayed budget are separate review data. Enforcement: `backend/app/services/merchant_service.py::create_snapshot`, `backend/app/security.py::require_checkout_claims`, `backend/app/services/wallet_service.py::create_review`, `backend/app/services/wallet_service.py::approve_review`, `backend/app/services/merchant_service.py::review_terms_current`, `backend/app/services/merchant_service.py::verification`, `backend/app/services/wallet_service.py::review_projection`.

Evidence: `backend/tests/test_api_contracts.py::test_expired_or_invalid_review_token_cannot_authorize`, `backend/tests/test_api_contracts.py::test_changed_cart_supersedes_old_checkout_without_signing`, `backend/tests/test_api_contracts.py::test_price_change_blocks_approval_and_requests_fresh_terms`, `backend/tests/test_wallet_review_details.py::test_wallet_review_shows_items_and_budget_with_original_checkout_evidence`.

### C. User-authorized mandates

On approval Wallet issues CheckoutMandate and PaymentMandate envelopes. The latter carries the checkout mandate ID, checkout hash, merchant, amount, account and expiry. The server applies HMAC-SHA256 to the canonical payload. Merchant verifies the checkout envelope and Bank verifies the payment envelope, checking the configured key identifier, payload hash, HMAC and the exact role `TrustedSurface(UserAuthorized)`. This rejects altered payloads and unexpected signer metadata. The HMAC establishes possession of the demo signing secret. Human identity still rests on the mock credential. Enforcement: `backend/app/services/wallet_service.py::approve_review`, `backend/app/security.py::signed_mandate`, `backend/app/security.py::sign`, `backend/app/security.py::verify_signature`, `backend/app/security.py::verify_envelope`, `backend/app/services/merchant_service.py::verification`, `backend/app/services/bank_service.py::_payment_reason`.

Evidence: `backend/tests/test_api_contracts.py::test_bank_authorization_replay_limits_and_bad_evidence` rejects a changed signature, and `backend/tests/test_end_to_end.py::test_full_purchase_flow_is_traced_end_to_end` covers accepted checkout evidence and a consumed payment mandate. The signer-role and key-ID checks have no dedicated negative assertion.

### D. Budget and model output

The rules choose the lowest of the submitted budget, recognized price limits in the query and an explicit maximum. Gemini can lower that cap. The response must match exactly the fields `keywords`, `max_price` and `quantity`. Local validation checks field types, normalizes and filters terms, limits model terms to three, and requires a finite positive model price when present and an inferred quantity from one to ten. Explicit shopper constraints can supply additional keywords or override the inferred quantity. Offer search divides the total cap by the requested quantity. Offer selection applies the total cap again to cart contents. Direct Merchant cart updates check the original session budget, so the tighter interpreted cap is specific to the Shopping Agent path. Enforcement: `backend/app/routers/shopping.py::interpret`, `backend/app/services/shopping_service.py::validated_gemini_terms`, `backend/app/routers/shopping.py::understand`, `backend/app/routers/shopping.py::offers`, `backend/app/routers/shopping.py::select_offer`, `backend/app/shopping_gemini.py::_matches_schema`, `backend/app/services/merchant_service.py::update_cart`, `backend/app/routers/merchant.py::update_cart_endpoint`.

Invalid model output or provider failure after any eligible retry falls back to the rules, with a short `fallback_reason` in the response and session-creation audit event. When Gemini is disabled or missing its credential, the rules run without a failure reason. If valid model terms yield no offers, the search can retry with rule terms under the same cap. Enforcement: `backend/app/shopping_gemini.py::gemini_interpret`, `backend/app/routers/shopping.py::understand`, `backend/app/routers/shopping.py::create_session`, `backend/app/routers/shopping.py::offers`.

Evidence: `backend/tests/shopping/test_gemini_understanding.py::test_rules_are_used_unless_both_gemini_settings_are_present`, `backend/tests/shopping/test_gemini_understanding.py::test_budget_caps_model_and_prompt_injection_requests`, `backend/tests/shopping/test_gemini_understanding.py::test_applies_explicit_constraints_and_recognized_price_caps`, `backend/tests/shopping/test_gemini_understanding.py::test_gemini_keywords_are_at_most_three_distinct_words`, `backend/tests/shopping/test_gemini_understanding.py::test_invalid_gemini_results_fall_back_to_rules`, `backend/tests/shopping/test_gemini_understanding.py::test_temporary_gemini_failure_retries_once_before_falling_back`, `backend/tests/shopping/test_gemini_understanding.py::test_empty_gemini_search_retries_rules_with_the_same_cap`, `backend/tests/test_api_contracts.py::test_search_parses_query_budget_and_quantity`. No dedicated test compares the interpreted cap with the original budget on the direct Merchant route.

### E. Bank account and spending limits

After accepting the mandate evidence, Bank declines payments from inactive accounts, payments over the per-payment limit, payments that would cross the daily limit and payments that exceed the balance. Bank counts approved authorizations and legacy ledger debits for that account in the current UTC day. An unsuccessful authorization does not debit the account. Enforcement: `backend/app/services/bank_service.py::_payment_reason`, `backend/app/services/bank_service.py::daily_spent`, `backend/app/routers/bank.py::authorize`, `backend/app/routers/bank.py::authorize_legacy`.

Evidence: `backend/tests/test_api_contracts.py::test_daily_limit_counts_only_approved_debits_for_current_utc_day` covers an approved debit, a daily-limit decline and a later approval after moving the earlier debit outside the day. `backend/tests/test_flow.py::test_declined_payment_has_no_ledger_entry_but_has_result_and_audit` covers insufficient funds on the legacy path. Dedicated backend assertions for inactive-account and per-payment-limit declines are absent.

### F. Replay and duplicate protection

Bank replays the prior result for an identical idempotency key, evidence and trace, and rejects conflicting reuse. A new key cannot produce a second approved debit for the same checkout or payment mandate. Authorization records have unique fields for the key and approved checkout and mandate. Wallet replays its stored approval result, and Merchant checks for an existing settlement before applying stock changes. Direct Bank replay records its own audit event. A Wallet approval replay does not add purchase events. Enforcement: `backend/app/routers/bank.py::authorize`, `backend/app/services/bank_service.py::_payment_reason`, `backend/app/models.py::BankAuthorization`, `backend/app/services/wallet_service.py::approve_review`, `backend/app/services/merchant_service.py::settle_payment`.

Evidence: `backend/tests/test_api_contracts.py::test_bank_authorization_replay_limits_and_bad_evidence`, `backend/tests/test_api_contracts.py::test_concurrent_wallet_retries_share_the_same_order`, `backend/tests/test_end_to_end.py::test_full_purchase_flow_is_traced_end_to_end`.

### G. Service access and audit access

Protected HTTP routes match `X-AgentPay-Caller` to the configured token for that component, compare `X-Service-Token` and check the route's caller allowlist. A missing or empty service token setting makes calls claiming that component fail authentication. The in-process calls use Python functions directly, so these HTTP checks do not apply to them. The Bank HTTP endpoint also requires Secure Wallet for legacy authorizations. Enforcement: `backend/app/transport.py::token_matches`, `backend/app/transport.py::permitted_caller`, `backend/app/transport.py::service_access`, `backend/app/routers/bank.py::authorize_payment`.

Audit reads and aggregate audit health accept the authenticated Audit component or `X-Admin-Token`. Audit submission always requires an authenticated component matching the submitted component. Admin demo operations require the shared admin token. If the admin setting is absent when running FastAPI directly, the app uses a built-in demo value. With an empty setting, the admin-token check rejects every request. D2 Compose requires a nonempty admin value. Enforcement: `backend/app/transport.py::audit_access`, `backend/app/transport.py::admin_access`, `backend/app/routers/audit.py::list_audit_events`, `backend/app/routers/audit.py::all_health`, `backend/app/routers/audit.py::submit_audit_event`, `backend/app/routers/audit.py::reset_all`, `docker-compose.yml`.

Evidence: `backend/tests/test_api_contracts.py::test_direct_service_routes_bind_jwt_and_trace`, `backend/tests/test_api_contracts.py::test_bank_authorization_replay_limits_and_bad_evidence`, `backend/tests/test_api_contracts.py::test_audit_requires_credentials_filters_and_redacts`, `backend/tests/test_api_contracts.py::test_health_probes_have_real_readiness_and_timeout`, `backend/tests/test_flow.py::test_admin_actions_require_authorization`. These exercise authorized and denied requests. They do not explicitly unset a service token or test both authentication methods on each Audit route.

### H. Traceability and audit allowlist

HTTP middleware validates or assigns `X-Trace-Id` and returns it on the response. Workflow handlers using `bind_trace` adopt the stored trace and reject a conflicting supplied trace. The Audit submission route requires the header to match its body. The audit writer limits component, event type and outcome using the allowlists and redacts recognized sensitive details before storage. Merchant registers `checkout.withdrawn` in its event set. A trace identifies a workflow and provides no proof of caller identity. Enforcement: `backend/app/transport.py::install_transport`, `backend/app/transport.py::bind_trace`, `backend/app/routers/audit.py::submit_audit_event`, `backend/app/common.py::audit`, `backend/app/observability.py::EVENTS`, `backend/app/observability.py::OUTCOMES`, `backend/app/observability.py::redact`, `backend/app/services/merchant_service.py::withdraw_checkout`.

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

Merchant records completion before Wallet records forwarding. Both events may share a timestamp, and the audit reader sorts only by creation time, so the test compares the last two as an unordered pair. All ten events share the trace ID. The final three share the Bank transaction ID. Evidence: `backend/app/routers/audit.py::list_audit_events`, `backend/app/services/wallet_service.py::forward_result`, `backend/tests/test_end_to_end.py::test_full_purchase_flow_is_traced_end_to_end`, `backend/tests/test_api_contracts.py::test_audit_requires_credentials_filters_and_redacts`, `backend/tests/test_api_contracts.py::test_search_parses_query_budget_and_quantity`.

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
- **Compatibility and callback trust.** The legacy cart, checkout and order-completion routes have no service-token guard. The legacy order-completion handler does check for an approved stored payment. The current Merchant callback checks Wallet caller access and checkout binding and trusts the supplied payment outcome. It does not independently fetch the Bank record or verify a Bank-signed receipt. Review: `backend/app/routers/merchant.py::create_cart`, `backend/app/routers/merchant.py::create_checkout`, `backend/app/routers/merchant.py::complete_order`, `backend/app/routers/merchant.py::settlement_endpoint`, `backend/app/services/merchant_service.py::settle_payment`.
- **Audit retention.** Audit records are database rows that the authorized demo reset can delete. The HTTP list does not resolve timestamp ties. The evidence does not establish tamper-resistant retention. Review: `backend/app/routers/audit.py::reset_component`, `backend/app/routers/audit.py::list_audit_events`.
- **Model-data handling and test coverage.** The demo persists shopper queries. The outbound provider check is narrow and the automated Gemini tests mock the network. Dedicated coverage gaps for signer metadata, inactive-account and per-payment-limit declines, absent service settings and a credential pasted into model input are noted above.

## 6. WSO2 integration

### 6.1 Implemented — AI Gateway (W1, G2)

W1 (PR #42) adds the optional gateway route. A complete `GEMINI_GATEWAY_URL`, `GEMINI_GATEWAY_API_KEY` and `GEMINI_GATEWAY_KEY_HEADER` configuration takes precedence over direct Gemini. For an HTTPS gateway, `GEMINI_GATEWAY_CA_FILE` can supply a local CA while retaining certificate and hostname verification. The gateway authenticates the client with its own key and holds the upstream Gemini credential. A gateway HTTP 401 or 403 falls back to local rules with `gemini_gateway_denied` without retrying. Where Gemini is attempted, the session response and creation audit event carry `llm_route=gateway` or `llm_route=direct`. The Shopper displays **Read by Gemini via WSO2 AI Gateway** on gateway success.

G2 (PR #45) passes the three gateway settings to the API in Compose. Its `extra_hosts` entry maps `WSO2_GATEWAY_HOST` to the Docker host and preserves the gateway hostname in the HTTP request. The local stack uses `WEB_PORT=8090` so Agent Manager keeps port 8080.

Enforcement and display paths include `backend/app/shopping_gemini.py::gemini_interpret`, `backend/app/shopping_gemini.py::_generate_content`, `backend/app/routers/shopping.py::understand`, `backend/app/routers/shopping.py::create_session`, `frontend/src/shopper/model.ts` and `docker-compose.yml`. W1 also redacts configured Gemini credentials from stored and echoed queries, and A1 includes both Gemini keys in audit redaction. This updates the G1 observations in Section 3.I. The relevant paths are `backend/app/routers/shopping.py::understand` and `backend/app/observability.py::SECRET_SETTINGS`.

Evidence includes `backend/tests/shopping/test_gemini_gateway.py::test_gateway_uses_only_gateway_credentials`, `backend/tests/shopping/test_gemini_gateway.py::test_invalid_gateway_config_does_not_try_direct`, `backend/tests/shopping/test_gemini_gateway.py::test_gateway_ca_keeps_certificate_and_hostname_verification`, `backend/tests/shopping/test_gemini_gateway.py::test_gateway_status_falls_back_to_rules` and `backend/tests/shopping/test_gemini_gateway.py::test_credentials_in_the_query_never_reach_transport_or_session`. On 18 December 2026, a wrong gateway key returned `gemini_gateway_denied` and the live purchase still completed with rules.

### 6.2 Implemented — Agent Manager observability (W2)

W2 (PR #46) enables OpenTelemetry export only when both `AMP_OTEL_ENDPOINT` and `AMP_AGENT_API_KEY` are set. `AMP_AGENT_NAME` supplies `service.name` and defaults to `agentpay-shopping-agent`. `AMP_AGENT_VERSION` supplies the optional Agent Manager version attribute. Batches go to the Agent Manager OTLP/HTTP traces endpoint in the background. Export failures leave the purchase workflow running.

| Span | Attributes and placement |
| --- | --- |
| `invoke_agent agentpay-shopping-agent` | Agent span with `traceloop.span.kind=agent`, `gen_ai.operation.name=invoke_agent`, the agent name, conversation ID from the shopping session, and the AgentPay audit trace ID and operation. |
| `execute_tool <tool_name>` | Child tool span for `interpret_request`, `search_catalogue`, `create_checkout` or `submit_mandates`. Includes the tool name and status. A checkout failure returned as an error response, such as out of stock, can appear as a successful tool span. |
| `chat <model>` | Child of `interpret_request`, one per Gemini HTTP attempt. Includes the request model, response model when available, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` and `agentpay.llm_route`. Failed attempts include an error status and fallback code. |

Telemetry excludes shopper text, prompts, Gemini response text, keys, headers and payment data. Enforcement paths include `backend/app/main.py::lifespan`, `backend/app/agent_telemetry.py::configure`, `backend/app/agent_telemetry.py::agent_span`, `backend/app/agent_telemetry.py::tool_span`, `backend/app/agent_telemetry.py::llm_span`, `backend/app/agent_telemetry.py::record_llm_usage`, `backend/app/routers/shopping.py::SessionCreationRoute` and `backend/app/shopping_gemini.py::_generate_content`.

Evidence includes `backend/tests/test_agent_telemetry.py::test_tracing_requires_both_settings`, `backend/tests/test_agent_telemetry.py::test_session_and_interpretation_share_trace_and_conversation`, `backend/tests/test_agent_telemetry.py::test_purchase_records_each_shopping_tool_including_wallet_mandates`, `backend/tests/test_agent_telemetry.py::test_gemini_attempts_record_only_safe_metadata` and `backend/tests/test_agent_telemetry.py::test_exporter_exception_does_not_escape_the_request`. The Agent Manager Traces page on 18 December 2026 showed three spans for `create_session` with a duration of 6.96 s. The Gemini span reported 149 tokens (126 input and 23 output), model `gemini-3.5-flash-lite` and `agentpay.llm_route=gateway`. The separate I1 audit trace now asserts all ten events in order following A1, updating Sections 3.H and 5. Evidence is in `backend/app/routers/audit.py::list_audit_events` and `backend/tests/test_end_to_end.py::test_full_purchase_flow_is_traced_end_to_end`.

### 6.3 Configured in the local console

The local Agent Manager v1.0.0 instance uses `ghcr.io/wso2/amp-quick-start:v1.0.0`. It holds the following settings in its console. The repository does not provision these resources.

- Agent `agentpay-shopping-agent` is registered as **Externally-Hosted** in **Default**. The agent ID is shown in the console.
- AgentID uses OAuth 2.0 client credentials with issuer `http://default-idp.amp.localhost:8080`. The client ID is shown in the console.
- LLM Service Provider `gemini` uses the Gemini template, context `/gemini`, upstream `generativelanguage.googleapis.com` and inbound header `X-API-Key`. It is deployed to the Default gateway at `http://default-default.gateway.localhost:19080/gemini`.

### 6.4 Not yet implemented

- Rate-limit and guardrail policies for the local Agent Manager provider used in this demo.
- A gateway in front of AgentPay's `/api`.
- A production secret store. The local development store can lose the upstream Gemini key on a Docker or PC restart. Re-enter the provider key in the console if that happens.

### 6.5 Implemented — AgentID authentication (W3)

AgentPay can authenticate the Shopping Agent using a WSO2 AgentID OAuth 2.0 client-credentials access token. `AGENTID_MODE=off` is the default and retains the existing service-token behavior. Optional mode accepts a valid bearer token or the existing Shopping Agent service token. Required mode accepts only a valid AgentID token for Shopping Agent callers. Other modules keep their existing service tokens. An invalid bearer never falls through to the service token in an enabled mode. Admin and audit read authorization retain their existing checks. These controls apply to module HTTP endpoints; the normal Shopper and Wallet UI purchase uses in-process module calls.

The API accepts RS256, RS384, RS512, ES256 and PS256, retrieves public signing keys through the configured JWKS URL, and verifies the signature, issuer, expiry, issued-at and not-before timestamps with 30 seconds of leeway. Audience verification is enabled when an audience is configured. The first present client binding claim in `azp`, `client_id`, `sub` order must match the registered Shopping Agent client. The local token was inspected and uses RS256 and the `client_id` claim. Missing verifier settings fail closed for bearer tokens, with a startup warning.

`GET /api/shopping/agent-identity` returns the caller, authentication method and mode. Required mode returns 403 with `agent_identity_required` for missing bearer credentials and `agent_identity_invalid` for invalid ones. Each authenticated identity check records `agent.identity.verified` with the authentication method only. The current span, when present, receives `agentpay.caller_auth`. Client credentials and access tokens are excluded from diagnostics, audit details and span attributes.

Enforcement paths include `backend/app/agent_identity.py::settings`, `backend/app/agent_identity.py::verify_agentid_token`, `backend/app/agent_identity.py::bearer_token`, `backend/app/transport.py::permitted_caller`, `backend/app/transport.py::service_access`, `backend/app/routers/shopping.py::agent_identity_status`, `backend/app/observability.py::redact` and `backend/app/main.py::lifespan`. The Docker host alias in `docker-compose.yml` preserves the issuer host for JWKS retrieval.

Evidence includes `backend/tests/test_agent_identity.py::test_off_ignores_bearer_and_preserves_service_auth`, `backend/tests/test_agent_identity.py::test_optional_accepts_agentid_and_service_token`, `backend/tests/test_agent_identity.py::test_required_refuses_shopping_service_token_but_keeps_wallet`, `backend/tests/test_agent_identity.py::test_required_rejects_invalid_tokens`, `backend/tests/test_agent_identity.py::test_optional_invalid_bearer_never_falls_through`, `backend/tests/test_agent_identity.py::test_required_missing_configuration_fails_closed`, `backend/tests/test_agent_identity.py::test_audience_and_client_claim_priority`, `backend/tests/test_agent_identity.py::test_required_mode_preserves_full_purchase`, `backend/tests/test_agent_identity.py::test_agentid_metadata_excludes_credentials` and `backend/tests/test_agent_identity.py::test_identity_endpoint_response_and_audit`.

## 7. Questions for WSO2

- **Answered.** The demo uses local WSO2 Agent Manager v1.0.0 and its AI Gateway, with AgentPay running in Docker Compose.
- **Partly answered.** The demo shows gateway routing, API-key enforcement with the tested rules fallback, and Agent Manager traces. Are there additional controls reviewers must see?
- Who should own checkout and mandate signing keys, and who handles rotation?
- **Answered for the demo.** Run on the local Windows PC. A later on-premises or cloud deployment target remains open.
