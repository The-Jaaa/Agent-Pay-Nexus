# AgentPay Nexus API contracts

P0.1 defines the implementation baseline for the five modules. The module owners review this baseline together in the pull request. The [Build Step 1 discussion](https://github.com/The-Jaaa/Agent-Pay-Nexus/issues/22) records cross-module feedback.

## Decisions from Section 5

| Decision | Answer |
| --- | --- |
| Q1 · Backend | Keep one FastAPI app with five module routers. Each module owns its tables and accesses other modules through their service contracts. Split deployment units only if required by the lecturer. |
| Q2 · Payment result | Mock Bank returns the result synchronously to Secure Wallet. Secure Wallet forwards it to Merchant. |
| Q3 · Request understanding | Start with deterministic rules for keywords, budget and quantity. Defer the optional LLM. |
| Q4 · Frontend | Keep one React app with module-owned pages and folders for Shopping Agent, Merchant, Secure Wallet, Mock Bank, and Audit and Admin. |
| Q5 · Deployment | Defer the deployment target and deadline until the team confirms them with the lecturer or WSO2. |

## 4.1 Shopping Agent

The Shopping Agent owns every endpoint in this section.

### `GET /api/shopping/agent-identity`

**Caller** Shopping Agent service identity. **Success** `200 OK`.

The configured AgentID mode controls the accepted authentication method. In `off` mode, use the existing module service token. In `optional` mode, use either a valid AgentID bearer token or the service token. Invalid bearer credentials are refused. In `required` mode, a valid AgentID bearer token is required. Missing and invalid bearer credentials return `403` with codes `agent_identity_required` and `agent_identity_invalid` respectively. Other authorization failures use `forbidden_caller`.

Response JSON

```json
{"caller":"shopping-agent","auth":"agentid","mode":"required"}
```

The `auth` field is `agentid` or `service_token`. Each success records one `shopping-agent` / `agent.identity.verified` audit event with outcome `success` and details containing only the authentication method.

### `POST /api/shopping/sessions`

**Caller** Shopper UI. **Success** `201 Created`.

The caller may omit the trace header when starting a session. The Agent allocates a trace ID in that case. An unclear request returns `clarification_required` and includes a `clarification` string. The existing `budget` and `query` response fields remain available. Optional `constraints` in the request carries explicit shopper constraints.

Request JSON

```json
{"shopper_id":"shopper_demo","query":"One pair of headphones under 150 dollars","budget":"150.00"}
```

Response JSON

```json
{"id":"session_demo","trace_id":"trace_demo","status":"offers_ready","budget":"150.00","currency":"USD","query":"One pair of headphones under 150 dollars","understood":{"keywords":["headphones"],"max_price":"150.00","quantity":1}}
```

### `GET /api/shopping/sessions/{id}/offers`

**Caller** Shopper UI. **Success** `200 OK`.

The Agent queries Merchant with the parsed keywords and budget and records the outcome. An empty array represents no matching offers.

Request parameters as JSON

```json
{"path":{"id":"session_demo"},"query":{}}
```

Response JSON

```json
[{"product_id":"product_demo","name":"Headphones","price":"128.00","currency":"USD","stock":4,"category":"headphones","image_url":null}]
```

Offers include the Merchant's nullable category slug and local image path, such as `/catalogue/product-dj-1.webp`. Existing price ordering and filtering are unchanged.

### `POST /api/shopping/sessions/{id}/select`

**Caller** Shopper UI. **Success** `200 OK`.

The Agent validates the choice against the session, updates the Merchant cart, creates the checkout using that cart ID, then requests a Wallet review of the signed checkout. It returns success after the Wallet creates the review.

Request JSON for `id=session_demo`

```json
{"product_id":"product_demo","quantity":1}
```

Response JSON

```json
{"cart_id":"cart_demo","checkout_id":"checkout_demo","checkout_jwt":"<checkout-jwt>","expires_at":"2030-01-15T10:10:00Z"}
```

### `POST /api/shopping/sessions/{id}/mandates`

**Caller** Secure Wallet. **Success** `200 OK`.

An `approved` decision requires a signed CheckoutMandate. The Agent submits it to Merchant and returns the verification outcome to Wallet in the same response. For `rejected` or `pending`, omit the mandate and record the status without contacting Merchant or initiating payment. `accepted` is true only after Merchant accepts the mandate. `result` is `accepted`, `rejected`, or `pending`. A negative outcome may include `reason`.

Request JSON for `id=session_demo`

```json
{
  "checkout_id":"checkout_demo",
  "decision":"approved",
  "checkout_mandate":{
    "id":"mandate_checkout_demo","type":"CheckoutMandate",
    "payload":{"checkout_id":"checkout_demo","checkout_hash":"<checkout-hash>","total":"128.00","currency":"USD","decision":"approved","expires_at":"2030-01-15T10:10:00Z"},
    "payload_hash":"<payload-hash>","signature":"<signature>","key_id":"trusted-surface-demo","signer_role":"TrustedSurface(UserAuthorized)"
  }
}
```

Response JSON

```json
{"accepted":true,"result":"accepted"}
```

### `GET /api/shopping/sessions/{id}/progress`

**Caller** Shopper UI. **Success** `200 OK`.

Returns stored progress rows in chronological order.

Request parameters as JSON

```json
{"path":{"id":"session_demo"},"query":{}}
```

Response JSON

```json
[{"step":"wallet_handoff","message":"Awaiting Trusted Surface review","created_at":"2030-01-15T10:00:00Z"}]
```

## 4.2 Merchant

Merchant and Cart owns every endpoint in this section.

### `GET /api/merchant/products`

**Caller** Shopping Agent or Merchant UI. **Success** `200 OK`.

`q` and `max_price` are optional query parameters. Match normalized keywords against active product names, descriptions (including brand) and categories, and cap the unit price at `max_price` when provided. Optional `category` matches an exact category slug. Optional `limit` (1–100) and `offset` (non-negative, default 0) slice the results ordered by price and ID. Without a limit, all matching products are returned. The Agent maps Merchant's `id` to `product_id` in its own offer response.

Request parameters as JSON

```json
{"path":{},"query":{"q":"headphones","max_price":"150.00","category":"headphones","limit":24,"offset":0}}
```

Response JSON

```json
[{"id":"product_demo","name":"Headphones","description":"Over-ear headphones","price":"128.00","currency":"USD","stock":4,"category":"headphones","image_url":null}]
```

The `category` and `image_url` fields are nullable for older records. Local catalogue thumbnails use paths such as `/catalogue/product-dj-1.webp`.

### `GET /api/merchant/categories`

**Caller** Merchant UI. **Success** `200 OK`.

Returns category slugs, display labels and counts of active categorized products, ordered by label. Products with no category remain visible in the unfiltered catalogue.

Response JSON

```json
[{"slug":"headphones","label":"Headphones","count":2}]
```

### `PUT /api/merchant/carts/{session_id}/items`

**Caller** Shopping Agent. **Success** `200 OK`.

Sets the quantity of the selected product in the session's cart. A repeat sets the same quantity again. Merchant checks active product, price and stock. The Agent enforces the session budget.

Request JSON for `session_id=session_demo`

```json
{"product_id":"product_demo","quantity":1}
```

Response JSON

```json
{"cart_id":"cart_demo","items":[{"product_id":"product_demo","quantity":1,"unit_price":"128.00"}],"total":"128.00","currency":"USD"}
```

### `POST /api/merchant/checkouts`

**Caller** Shopping Agent. **Success** `201 Created` for a new snapshot and `200 OK` when returning the same current snapshot.

Checkout always belongs to a cart. Merchant checks the current terms, creates an expiring snapshot, and returns the signed evidence. A changed cart requires a new snapshot and fresh Wallet review.

Request JSON

```json
{"cart_id":"cart_demo"}
```

Response JSON

```json
{"checkout_id":"checkout_demo","total":"128.00","currency":"USD","checkout_hash":"<checkout-hash>","checkout_jwt":"<checkout-jwt>","expires_at":"2030-01-15T10:10:00Z"}
```

### `POST /api/merchant/checkout-mandates/verify`

**Caller** Shopping Agent. **Success** `200 OK` with an `accepted` or `rejected` result. A rejection includes `reason`.

Merchant verifies the signature, approval, expiry and exact checkout binding against its snapshot. Changed terms require fresh review.

Request JSON

```json
{
  "checkout_id":"checkout_demo",
  "checkout_mandate":{
    "id":"mandate_checkout_demo","type":"CheckoutMandate",
    "payload":{"checkout_id":"checkout_demo","checkout_hash":"<checkout-hash>","total":"128.00","currency":"USD","decision":"approved","expires_at":"2030-01-15T10:10:00Z"},
    "payload_hash":"<payload-hash>","signature":"<signature>","key_id":"trusted-surface-demo","signer_role":"TrustedSurface(UserAuthorized)"
  }
}
```

Response JSON

```json
{"result":"accepted"}
```

### `POST /api/merchant/payment-results`

**Caller** Secure Wallet. **Success** `200 OK` with `status` of `completed` or `rejected`.

Merchant verifies the Wallet caller and the exact checkout hash, amount and currency. An approved result can complete the order and reduce inventory once. A repeat for the same transaction and evidence returns the existing outcome with `replayed: true`. Conflicting evidence for the same transaction returns `409`. Declined or rejected payments do not create an order. Return `reason` on rejection and omit `order_id` without an order.

Request JSON

```json
{"transaction_id":"payment_demo","checkout_id":"checkout_demo","checkout_hash":"<checkout-hash>","amount":"128.00","currency":"USD","outcome":"approved","receipt_reference":"RCP-DEMO"}
```

Response JSON

```json
{"order_id":"order_demo","status":"completed","replayed":false}
```

### `GET /api/merchant/checkouts`

**Caller** Merchant UI. **Success** `200 OK`. Returns the existing checkout projection with decimal-string money. `approval_status` may be null while Wallet status is unavailable.

Request parameters as JSON

```json
{"path":{},"query":{}}
```

Response JSON

```json
[{"id":"checkout_demo","cart_id":"cart_demo","merchant_id":"merchant_demo","total":"128.00","currency":"USD","status":"pending_approval","expires_at":"2030-01-15T10:10:00Z","checkout_hash":"<checkout-hash>","merchant_evidence":"Merchant-signed Checkout JWT","approval_status":"pending"}]
```

### `GET /api/merchant/orders`

**Caller** Merchant UI. **Success** `200 OK`.

Request parameters as JSON

```json
{"path":{},"query":{}}
```

Response JSON

```json
[{"id":"order_demo","checkout_id":"checkout_demo","payment_transaction_id":"payment_demo","status":"completed","completed_at":"2030-01-15T10:05:00Z"}]
```

## 4.3 Secure Wallet

Secure Wallet owns every endpoint in this section.

### `POST /api/wallet/reviews`

**Caller** Shopping Agent. **Success** `201 Created`.

Wallet verifies the merchant JWT against the trusted merchant key before presenting terms. The JWT claims, checkout ID, expiry and supplied mandate content must agree. The supplied content is unsigned. The purchase remains pending until the Trusted Surface obtains user approval.

Request JSON

```json
{
  "checkout_id":"checkout_demo","checkout_jwt":"<checkout-jwt>","session_id":"session_demo",
  "mandate_content":{
    "checkout":{"checkout_id":"checkout_demo","checkout_hash":"<checkout-hash>","total":"128.00","currency":"USD"},
    "payment":{"checkout_id":"checkout_demo","checkout_hash":"<checkout-hash>","merchant_id":"merchant_demo","amount":"128.00","currency":"USD"}
  }
}
```

Response JSON

```json
{"review_id":"review_demo"}
```

### `GET /api/wallet/reviews`

**Caller** Wallet UI. **Success** `200 OK`.

The existing checkout projection includes a `review_id` for the decision endpoints.

Request parameters as JSON

```json
{"path":{},"query":{}}
```

Response JSON

```json
[{"id":"checkout_demo","review_id":"review_demo","cart_id":"cart_demo","merchant_id":"merchant_demo","total":"128.00","currency":"USD","status":"pending_approval","expires_at":"2030-01-15T10:10:00Z","checkout_hash":"<checkout-hash>","merchant_evidence":"Merchant-signed Checkout JWT","approval_status":"pending"}]
```

### `POST /api/wallet/reviews/{id}/approve`

**Caller** Wallet Trusted Surface UI. **Success** `200 OK`.

The Wallet rechecks expiry and unchanged terms, resolves the selected credential to its configured mock account, records explicit approval, and signs the CheckoutMandate and PaymentMandate. It sends the approval and CheckoutMandate to the Agent and submits the PaymentMandate to Mock Bank only after the Agent confirms Merchant acceptance. The Wallet handles the synchronous Bank result and forwards it to Merchant. A repeat reuses the existing signed mandates and payment idempotency key.

`status` describes the approval decision. `mandate_verification` and `payment_outcome` describe downstream results separately. A pending or rejected verification keeps `payment_outcome` at `not_submitted`. UI mandate projections expose metadata.

Request JSON for `id=review_demo`

```json
{"credential_id":"credential_demo"}
```

Response JSON

```json
{
  "checkout_id":"checkout_demo","status":"approved","replayed":false,
  "mandate_verification":"accepted","payment_outcome":"approved",
  "mandates":[
    {"id":"mandate_checkout_demo","type":"CheckoutMandate","checkout_id":"checkout_demo","status":"user_authorized","payload_hash":"<payload-hash>","signer_role":"TrustedSurface(UserAuthorized)","key_id":"trusted-surface-demo"},
    {"id":"mandate_payment_demo","type":"PaymentMandate","checkout_id":"checkout_demo","status":"consumed","payload_hash":"<payload-hash>","signer_role":"TrustedSurface(UserAuthorized)","key_id":"trusted-surface-demo"}
  ]
}
```

### `POST /api/wallet/reviews/{id}/reject`

**Caller** Wallet Trusted Surface UI. **Success** `200 OK`.

Notifies the Agent of the rejection. A repeated rejection returns the recorded decision. A conflicting decision for an already approved review returns `409`.

Request JSON for `id=review_demo`

```json
{"reason":"User declined the exact purchase terms"}
```

Response JSON

```json
{"checkout_id":"checkout_demo","status":"rejected"}
```

### `POST /api/wallet/payment-results`

**Caller** Wallet authorization workflow. **Success** `200 OK`.

This is the Wallet-owned result-ingestion contract. In the synchronous flow, the Wallet authorization workflow passes the Bank response to the same handler. Mock Bank does not make a callback. The handler forwards the bound result to Merchant and returns its disposition. A retry forwards the same transaction and evidence.

Request JSON

```json
{"transaction_id":"payment_demo","checkout_id":"checkout_demo","checkout_hash":"<checkout-hash>","amount":"128.00","currency":"USD","outcome":"approved","receipt_reference":"RCP-DEMO"}
```

Response JSON

```json
{"order_id":"order_demo","status":"completed","replayed":false}
```

### `GET /api/wallet/mandates`

**Caller** Wallet UI. **Success** `200 OK`. Returns metadata for authorized Wallet users.

Request parameters as JSON

```json
{"path":{},"query":{}}
```

Response JSON

```json
[{"id":"mandate_payment_demo","type":"PaymentMandate","checkout_id":"checkout_demo","status":"user_authorized","payload_hash":"<payload-hash>","signer_role":"TrustedSurface(UserAuthorized)","key_id":"trusted-surface-demo"}]
```

## 4.4 Mock Bank

Mock Bank owns every endpoint in this section.

### `POST /api/bank/authorize`

**Caller** Secure Wallet. **Success** `200 OK` with the synchronous payment result.

The Bank validates the supplied signed PaymentMandate, its checkout binding, expiry and the account. It checks the payment limit, available balance and the daily limit. The daily total is the sum of prior approved debits for the account in the current UTC day. A daily-limit decline uses `daily_limit_exceeded`.

The same idempotency key and equivalent authorization payload return the recorded result with `replayed: true`. A key reused for a different payload returns `409`. An approved authorization records its debit, ledger entry and receipt once. The Wallet forwards the resulting payload to Merchant.

Request JSON

```json
{
  "account_id":"account_demo","idempotency_key":"authorization_demo_001",
  "payment_mandate":{
    "id":"mandate_payment_demo","type":"PaymentMandate",
    "payload":{"checkout_id":"checkout_demo","checkout_mandate_id":"mandate_checkout_demo","checkout_hash":"<checkout-hash>","merchant_id":"merchant_demo","account_id":"account_demo","amount":"128.00","currency":"USD","expires_at":"2030-01-15T10:10:00Z"},
    "payload_hash":"<payload-hash>","signature":"<signature>","key_id":"trusted-surface-demo","signer_role":"TrustedSurface(UserAuthorized)"
  }
}
```

Response JSON

```json
{"transaction_id":"payment_demo","checkout_id":"checkout_demo","checkout_hash":"<checkout-hash>","amount":"128.00","currency":"USD","outcome":"approved","receipt_reference":"RCP-DEMO","replayed":false}
```

### `GET /api/bank/accounts`

**Caller** Mock Bank UI. **Success** `200 OK`. The response includes the new `daily_limit` field.

Request parameters as JSON

```json
{"path":{},"query":{}}
```

Response JSON

```json
[{"id":"account_demo","owner_id":"shopper_demo","masked_number":"****4242","balance":"872.00","limit":"200.00","daily_limit":"500.00","currency":"USD","status":"active"}]
```

### `GET /api/bank/transactions`

**Caller** Mock Bank UI. **Success** `200 OK`. The read projection retains `id`. The authorization response uses `transaction_id`.

Request parameters as JSON

```json
{"path":{},"query":{}}
```

Response JSON

```json
[{"id":"payment_demo","checkout_id":"checkout_demo","amount":"128.00","currency":"USD","status":"completed","outcome":"approved","reason":null,"idempotency_key":"authorization_demo_001","receipt_reference":"RCP-DEMO","replayed":false}]
```

### `GET /api/bank/ledger`

**Caller** Mock Bank UI. **Success** `200 OK`.

Request parameters as JSON

```json
{"path":{},"query":{}}
```

Response JSON

```json
[{"id":"ledger_demo","transaction_id":"payment_demo","account_id":"account_demo","amount":"128.00","currency":"USD","type":"debit","balance_after":"872.00","created_at":"2030-01-15T10:04:58Z"}]
```

## 4.5 Audit and health

### `POST /api/audit/events`

**Owner** Audit and Admin. **Caller** All five modules. **Success** `202 Accepted`.

Accepts an allowlisted event type, redacts secrets from details, and appends the event. Omit `transaction_id` before one is allocated.

Request JSON

```json
{"trace_id":"trace_demo","transaction_id":"payment_demo","component":"secure-wallet","event_type":"payment.result.forwarded","outcome":"success","details":{"checkout_id":"checkout_demo","merchant_status":"completed"}}
```

Response JSON

```json
{"accepted":true}
```

### `GET /api/audit/events`

**Owner** Audit and Admin. **Caller** Authorized Audit Console. **Success** `200 OK`.

Optional filters are `trace_id`, `transaction_id`, `component` and `outcome`. `limit` defaults to 100 and accepts 1–500. Events are returned newest first. The optional query `trace_id` filters stored events. The trace header identifies the current reading operation.

Request parameters as JSON

```json
{"path":{},"query":{"trace_id":"trace_demo","transaction_id":"payment_demo","limit":100}}
```

Response JSON

```json
[{"id":"audit_demo","trace_id":"trace_demo","transaction_id":"payment_demo","component":"secure-wallet","event_type":"payment.result.forwarded","outcome":"success","details":{"checkout_id":"checkout_demo","merchant_status":"completed"},"created_at":"2030-01-15T10:05:00Z"}]
```

### `GET /api/audit/health`

**Owner** Audit and Admin. **Caller** Audit Console or Administrator. **Success** `200 OK`.

Aggregates all five bounded module probes. Report a measured `response_time_ms` and `status` of `healthy`, `degraded` or `unavailable` for each component. Report a timed-out probe as `unavailable`.

Request parameters as JSON

```json
{"path":{},"query":{}}
```

Response JSON

```json
{
  "shopping-agent":{"status":"healthy","response_time_ms":6},
  "merchant":{"status":"healthy","response_time_ms":8},
  "secure-wallet":{"status":"healthy","response_time_ms":5},
  "mock-bank":{"status":"degraded","response_time_ms":19},
  "audit":{"status":"healthy","response_time_ms":4}
}
```

### Module health probes

**Caller** Audit and Admin health aggregator. **Success** `200 OK`. Every probe checks its owner's own readiness and returns that component's status. The Audit self-probe is separate from aggregation.

| Endpoint | Owner | Request parameters as JSON | Response JSON |
| --- | --- | --- | --- |
| `GET /api/shopping/health` | Shopping Agent | `{"path":{},"query":{}}` | `{"component":"shopping-agent","status":"healthy"}` |
| `GET /api/merchant/health` | Merchant and Cart | `{"path":{},"query":{}}` | `{"component":"merchant","status":"healthy"}` |
| `GET /api/wallet/health` | Secure Wallet | `{"path":{},"query":{}}` | `{"component":"secure-wallet","status":"healthy"}` |
| `GET /api/bank/health` | Mock Bank | `{"path":{},"query":{}}` | `{"component":"mock-bank","status":"degraded"}` |
| `GET /api/audit/health/self` | Audit and Admin | `{"path":{},"query":{}}` | `{"component":"audit","status":"healthy"}` |

## 4.6 Shared formats

### Transport and ownership

- The paths above are the target API. Migrate callers from `/api/products`, `/api/merchant/carts`, `/api/merchant/checkouts/{cart_id}`, `/api/merchant/orders/complete`, `/api/bank/pending-mandates` and the original health paths during implementation.
- Propagate the same `X-Trace-Id` header across a workflow. Return it in response headers. At session creation the Agent may generate it. For audit submissions, the body `trace_id` must match the header. The request parameter examples for GET describe the URL and carry no JSON body.
- IDs are opaque. The shared prefixes are `session_`, `trace_`, `cart_`, `checkout_`, `mandate_`, `payment_` and `order_`. Wallet issues `review_` IDs. Correlate a workflow using the trace ID and a payment using the transaction ID.
- Exchange monetary values as two-decimal strings and use USD throughout the demo. Include `currency` in payment and monetary resource representations. Monetary request fields without a currency field use USD. Encode timestamps as ISO 8601 UTC.
- Restrict service endpoints to their listed callers. Keep signing keys in approved environment configuration or a secret store. UI mandate views omit signatures and full payloads. Audit details exclude credentials, tokens, signing keys, full JWTs and full signed mandates.

### Checkout JWT

Merchant signs the checkout snapshot with HS256. The protected header identifies its key with `kid`. Wallet verifies the expected key, merchant, expiry and exact terms before review. Compute `checkout_hash` as the lowercase SHA-256 hex digest of the signed claims encoded with the project's canonical JSON serializer. It sorts object keys, uses compact separators and encodes non-ASCII characters with ASCII escapes. The example shows the header and claims before token encoding.

```json
{
  "protected_header":{"alg":"HS256","kid":"merchant-demo"},
  "claims":{"checkout_id":"checkout_demo","merchant_id":"merchant_demo","total":"128.00","currency":"USD","expires_at":"2030-01-15T10:10:00Z"}
}
```

### Signed mandate

The Trusted Surface produces both mandate types after explicit approval. The `payload_hash` binds the canonical payload, and receivers verify it and the signature using `key_id` and the expected `signer_role`. The CheckoutMandate binds the approved checkout terms. The PaymentMandate also binds the CheckoutMandate, merchant and selected mock account. Wallet submits a PaymentMandate only after Merchant accepts its CheckoutMandate.

```json
{
  "id":"mandate_checkout_demo","type":"CheckoutMandate",
  "payload":{"checkout_id":"checkout_demo","checkout_hash":"<checkout-hash>","total":"128.00","currency":"USD","decision":"approved","expires_at":"2030-01-15T10:10:00Z"},
  "payload_hash":"<payload-hash>","signature":"<signature>","key_id":"trusted-surface-demo","signer_role":"TrustedSurface(UserAuthorized)"
}
```

### Payment result

The required fields are `transaction_id`, `checkout_id`, `checkout_hash`, `amount`, `currency` and `outcome`. Outcomes are `approved`, `declined` and `rejected`. Include `reason` for a decline or rejection and `receipt_reference` for approval. The Bank's authorization response adds `replayed`. Wallet forwards the underlying result fields.

```json
{"transaction_id":"payment_demo","checkout_id":"checkout_demo","checkout_hash":"<checkout-hash>","amount":"128.00","currency":"USD","outcome":"declined","reason":"daily_limit_exceeded"}
```

### Fixed audit event types

Use only the event types listed below for this contract. Record negative outcomes and replays where applicable.

| Component | Event types |
| --- | --- |
| `shopping-agent` | `shopping.session.created`, `shopping.request.clarification_requested`, `shopping.catalogue.searched`, `agent.identity.verified` |
| `merchant` | `cart.created`, `cart.updated`, `cart.item.rejected`, `checkout.creation`, `checkout.jwt.created`, `checkout.mandate.verified`, `order.completion`, `order.completed` |
| `secure-wallet` | `checkout.review.requested`, `checkout.approval`, `checkout.approved`, `checkout.rejected`, `payment.result.forwarded` |
| `mock-bank` | `payment.authorization`, `payment.idempotency_conflict`, `payment.result.replayed` |
| `audit` | `admin.reset`, `admin.prepare`, `admin.scenario.prepared`, `demo.fixture.prepared` |

Audit outcomes are `success`, `failure`, `approved`, `declined`, `rejected` and `pending`.

### Errors

Use HTTP `404` for a missing resource, `409` for incompatible state, changed terms or an idempotency conflict, and `422` for malformed or invalid input. A normal negative business decision can use the endpoint's successful response envelope with its negative outcome. Machine-readable codes stay stable while human-facing detail can change.

```json
{"detail":"Checkout terms have changed. Request a fresh review.","code":"checkout_terms_changed"}
```
