# Backend

The backend is a synchronous FastAPI 0.115.6 application, API version 0.1.0, using SQLAlchemy 2.0.36. See the [API reference](API_DOCUMENTATION.md) and [schema](DATABASE.md).

## Business flow

1. `create_session` stores the original query, budget, constraints JSON and trace ID, and a catalogue-search progress record. It does not call an LLM or execute catalogue search itself.
2. Product lookup filters active products by optional case-insensitive name/description query and maximum price.
3. `create_cart` checks session, active product, quantity, stock and budget. A cart stores one selected product through one CartItem in this flow. Its session reference is unique.
4. `create_checkout` returns an existing checkout for the same cart, or rechecks price/stock and creates a ten-minute checkout plus ApprovalRequest. HMAC Checkout JWT evidence contains checkout ID, merchant, total, currency and expiry. It does not contain the complete item/constraint snapshot.
5. Approval looks up a mock credential and checks expiry, then creates CheckoutMandate and PaymentMandate records and TrustedSurface(UserAuthorized) signatures. Reject changes checkout/approval status without creating mandates. Approval only special-cases an already-approved checkout; rejected/completed state enforcement needs review.
6. Bank authorization loads a PaymentMandate, account, signature and checkout, builds a request hash and checks existing idempotency key. Matching replay returns the prior result; a different request with the same key returns 409 and an audit event. New decisions verify signature/mandate status, active account, limit and funds. Approval debits once, creates a ledger entry and receipt, and consumes the mandate. Declined/rejected results have a transaction and audit but no debit.
7. Merchant completion requires an approved transaction, returns an existing order for that transaction, checks stock, decrements quantity and persists Order plus checkout/cart/session states. It has no external payment-result validation protocol.
8. Audit helper writes events in the same shared database transaction flow. Submission validates allowed outcomes; list supports filters and a bounded result count. Administration seeds/resets fixtures and sets scenario conditions.

## Security and configuration

HMAC secrets and key reference come from environment variables with explicit demo defaults. Canonical JSON and SHA-256 support deterministic hashes/signatures. This is a local reference implementation, not a production identity or credential system. The emitted merchant JWT is not verified by a receiving Wallet verifier in current code. Approval does not establish credential ownership or account-to-shopper binding. Only admin mutation routes use `require_admin` and `X-Admin-Token`; the frontend contains its demo token.

Audit redaction removes only top-level detail keys exactly named signature/token/secret. Arbitrary nested details, other secret field names and event writers are not robustly restricted. Audit rows can be cleared by demo administration, so immutable/append-only compliance is not established.

Health checks are simplified: aggregate health performs a Product count and returns healthy for all component labels; per-component health returns a static status. These are not independent-service probes.

## Validation limits

Four existing integration tests exercise happy path/replay/order-once, key conflict, insufficient funds/no ledger and admin protection. Fresh results are in [test-results](../evidence/test-results.md). They do not establish concurrency safety, all failure branches, PostgreSQL behavior, AP2 compliance or complete authorization. `IntegrityError` handling exists around commit, but `record_payment` flushes before that try block; concurrent uniqueness failures may escape it.
