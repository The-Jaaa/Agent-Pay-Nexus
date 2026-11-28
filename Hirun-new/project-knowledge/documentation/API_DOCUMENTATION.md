# API documentation

Verified route inventory for API version 0.1.0, generated from the running application definition without opening a database or starting its lifespan. Full request schemas are in [openapi.json](../evidence/openapi.json); actual response views/errors are in `backend/app/main.py`. Most routes lack explicit response_model declarations, so OpenAPI response detail is limited.

Base: `http://localhost:8000/api`. Swagger: `/docs`. All traffic is JSON request/response; no real-time streaming, A2A or MCP endpoint exists. Admin mutations require `X-Admin-Token`; other route families have no general authentication middleware.

| Method | Route | Handler | Body schema | Success |
|---|---|---|---|---|
| GET | `/api` | api_root_api_get | — | 200 |
| GET | `/api/shopping/sessions` | list_sessions_api_shopping_sessions_get | — | 200 |
| POST | `/api/shopping/sessions` | create_session_api_shopping_sessions_post | SessionCreate | 201 |
| GET | `/api/shopping/sessions/{session_id}/progress` | session_progress_api_shopping_sessions__session_id__progress_get | — | 200 |
| GET | `/api/products` | list_products_api_products_get | — | 200 |
| POST | `/api/merchant/carts` | create_cart_api_merchant_carts_post | CartCreate | 201 |
| POST | `/api/merchant/checkouts/{cart_id}` | create_checkout_api_merchant_checkouts__cart_id__post | — | 201 |
| GET | `/api/merchant/checkouts` | list_checkouts_api_merchant_checkouts_get | — | 200 |
| GET | `/api/merchant/orders` | list_orders_api_merchant_orders_get | — | 200 |
| POST | `/api/merchant/orders/complete` | complete_order_api_merchant_orders_complete_post | OrderCompletion | 200 |
| GET | `/api/wallet/reviews` | wallet_reviews_api_wallet_reviews_get | — | 200 |
| POST | `/api/wallet/reviews/{checkout_id}/approve` | approve_checkout_api_wallet_reviews__checkout_id__approve_post | ApprovalDecision | 200 |
| POST | `/api/wallet/reviews/{checkout_id}/reject` | reject_checkout_api_wallet_reviews__checkout_id__reject_post | RejectionDecision | 200 |
| GET | `/api/wallet/mandates` | list_mandates_api_wallet_mandates_get | — | 200 |
| GET | `/api/bank/accounts` | list_accounts_api_bank_accounts_get | — | 200 |
| GET | `/api/bank/pending-mandates` | pending_payment_mandates_api_bank_pending_mandates_get | — | 200 |
| POST | `/api/bank/authorize` | authorize_payment_api_bank_authorize_post | PaymentAuthorization | 200 |
| GET | `/api/bank/transactions` | list_transactions_api_bank_transactions_get | — | 200 |
| GET | `/api/bank/ledger` | list_ledger_api_bank_ledger_get | — | 200 |
| POST | `/api/audit/events` | submit_audit_event_api_audit_events_post | AuditSubmission | 202 |
| GET | `/api/audit/events` | list_audit_events_api_audit_events_get | — | 200 |
| GET | `/api/health` | all_health_api_health_get | — | 200 |
| GET | `/api/{component}/health` | component_health_api__component__health_get | — | 200 |
| POST | `/api/admin/reset/{component}` | reset_component_api_admin_reset__component__post | — | 200 |
| POST | `/api/admin/prepare/{component}` | prepare_component_data_api_admin_prepare__component__post | — | 200 |
| POST | `/api/admin/reset-all` | reset_all_api_admin_reset_all_post | — | 200 |
| POST | `/api/admin/scenarios/{code}` | prepare_scenario_api_admin_scenarios__code__post | — | 200 |

## Request contracts

### ApprovalDecision

```json
{
  "properties": {
    "credential_id": {
      "type": "string",
      "title": "Credential Id",
      "default": "credential-demo"
    }
  },
  "type": "object",
  "title": "ApprovalDecision"
}
```

### AuditSubmission

```json
{
  "properties": {
    "trace_id": {
      "type": "string",
      "title": "Trace Id"
    },
    "transaction_id": {
      "anyOf": [
        {
          "type": "string"
        },
        {
          "type": "null"
        }
      ],
      "title": "Transaction Id"
    },
    "component": {
      "type": "string",
      "title": "Component"
    },
    "event_type": {
      "type": "string",
      "title": "Event Type"
    },
    "outcome": {
      "type": "string",
      "title": "Outcome"
    },
    "details": {
      "additionalProperties": true,
      "type": "object",
      "title": "Details",
      "default": {}
    }
  },
  "type": "object",
  "required": [
    "trace_id",
    "component",
    "event_type",
    "outcome"
  ],
  "title": "AuditSubmission"
}
```

### CartCreate

```json
{
  "properties": {
    "session_id": {
      "type": "string",
      "title": "Session Id"
    },
    "product_id": {
      "type": "string",
      "title": "Product Id"
    },
    "quantity": {
      "type": "integer",
      "maximum": 10.0,
      "minimum": 1.0,
      "title": "Quantity",
      "default": 1
    }
  },
  "type": "object",
  "required": [
    "session_id",
    "product_id"
  ],
  "title": "CartCreate"
}
```

### OrderCompletion

```json
{
  "properties": {
    "transaction_id": {
      "type": "string",
      "title": "Transaction Id"
    }
  },
  "type": "object",
  "required": [
    "transaction_id"
  ],
  "title": "OrderCompletion"
}
```

### PaymentAuthorization

```json
{
  "properties": {
    "payment_mandate_id": {
      "type": "string",
      "title": "Payment Mandate Id"
    },
    "account_id": {
      "type": "string",
      "title": "Account Id",
      "default": "account-demo"
    },
    "idempotency_key": {
      "type": "string",
      "maxLength": 120,
      "minLength": 8,
      "title": "Idempotency Key"
    }
  },
  "type": "object",
  "required": [
    "payment_mandate_id",
    "idempotency_key"
  ],
  "title": "PaymentAuthorization"
}
```

### RejectionDecision

```json
{
  "properties": {
    "reason": {
      "type": "string",
      "maxLength": 300,
      "title": "Reason",
      "default": "User rejected the exact purchase terms"
    }
  },
  "type": "object",
  "title": "RejectionDecision"
}
```

### SessionCreate

```json
{
  "properties": {
    "shopper_id": {
      "type": "string",
      "title": "Shopper Id",
      "default": "shopper-demo"
    },
    "query": {
      "type": "string",
      "maxLength": 500,
      "minLength": 3,
      "title": "Query"
    },
    "budget": {
      "anyOf": [
        {
          "type": "number",
          "exclusiveMinimum": 0.0
        },
        {
          "type": "string"
        }
      ],
      "title": "Budget"
    },
    "constraints": {
      "additionalProperties": true,
      "type": "object",
      "title": "Constraints",
      "default": {}
    }
  },
  "type": "object",
  "required": [
    "query",
    "budget"
  ],
  "title": "SessionCreate"
}
```

## Query and path behavior

Products accepts `q` and `max_price`. Audit events accepts trace_id, transaction_id, component, outcome and limit (default 100; 1–500). Health and admin component names are restricted to shopping-agent, merchant, secure-wallet, mock-bank and audit. Scenario codes are A–F: happy path, insufficient funds, low limit, out of stock, replay and conflict. Scenarios E/F set fixtures; clients must still exercise the repeated/conflicting requests. Non-audit component reset clears the shared referential fixture chain; audit reset clears audit only.

## Errors and result semantics

Pydantic invalid input produces 422. Common lookup failures produce 404. Stock/budget/price/expiry/state or key conflicts produce 409. Invalid admin header produces 403. Bank authorization generally returns HTTP 200 with `outcome=approved|declined|rejected`; inspect outcome, reason, receipt_reference and replayed rather than interpreting HTTP 200 as payment approval. There is no implemented pending payment outcome path. Unhandled integrity errors can produce 500.

## Minimal serial demo sequence

1. POST shopping/sessions with query, positive budget and optional constraints.
2. GET products?max_price=150 and choose an in-stock product.
3. POST merchant/carts with session_id, product_id, quantity.
4. POST merchant/checkouts/{cart_id}.
5. POST wallet/reviews/{checkout_id}/approve with the mock credential ID.
6. Select the returned PaymentMandate ID; POST bank/authorize with account_id and an idempotency key of 8–120 characters.
7. For an approved result, POST merchant/orders/complete with transaction_id.
8. GET audit/events using trace_id; repeat authorization with identical data/key to verify replay.

Do not expose demo administration or treat these unauthenticated reference APIs as production endpoints. Full verification obligations remain in REQUIREMENTS and KNOWN_ISSUES.
