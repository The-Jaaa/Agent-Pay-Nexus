# Known issues, limits and technical debt

All items below are code-inspection findings unless identified as documented intention. They were recorded without modifying application behavior.

## Evidence and state safety

- Approval only recognizes an already-approved checkout as a replay. It does not explicitly reject all rejected/completed states, so reapproval after rejection and duplicate mandates after later states need negative tests and a defined transition policy.
- Wallet does not verify the Merchant JWT. Bank verifies the local HMAC signature and mandate status, but not the full proposed schema/version, expiry, checkout hash, identity, credential ownership or all constraints. No full exact-item evidence chain is established.
- Checkout evidence omits item-level and constraint details; Wallet UI shows amount/evidence label/expiry rather than the exact item and actual merchant identity. This is incomplete FR-06/07/08 coverage.
- Checkout expiry is checked at approval. Bank authorization and order completion do not comprehensively enforce expiry/reapproval semantics.
- No reservation entity, stock hold/release or product-edit/restock API exists. A payment can debit and later fail Merchant completion if stock is unavailable. No compensating/refund behavior is defined.
- Bank updates balances and Merchant updates stock without row-locking/atomic conditional updates; concurrent requests are not proven safe. SQL constraints alone do not establish no negative balances/overselling.
- `record_payment` flushes before the `try/except IntegrityError` around commit. A concurrent idempotency uniqueness violation can occur before the handler. Repeated cart creation for the same session can also hit a unique constraint without a friendly replay response.
- Merchant completion checks an approved stored transaction and an existing order, but is not a complete external-result validation protocol and lacks comprehensive concurrency handling.

## Access, audit and configuration

- No general role authorization or authenticated user session. Admin mutation routes have a static demo header check. Frontend includes the demo admin token, which fails if the backend token is changed without updating UI behavior.
- Audit has no dedicated actor field and does not cover every critical failure (including several early 404/409 paths). Reset/scenario actions are not consistently audited.
- Audit is mutable through demo reset; append-only/immutable retention is an intention. Redaction only removes three top-level names, not nested secrets or arbitrary sensitive details. Audit submission is not authenticated.
- Aggregate health returns labels after one shared database query; individual health is static. There is no independent component availability measurement.
- Compose has demo credentials, does not forward every documented variable, and frontend API URL is build-time and localhost by default. Remote deployment needs explicit configuration design.
- No migration system, CI workflow, load/performance evidence, coverage measurement, backup restore drill, security audit or production deployment verification.

## UI and requirements

- Shopper saves the request but retrieves products using budget only; no LLM or query interpretation is integrated. No SSE/WebSocket transport.
- Client view state is lost when switching workspaces. Bank view creates one key per mount; multiple authorizations need deliberate key lifecycle design.
- Merchant open-checkout metric includes rejected/expired checkouts; the status-color regex can label strings containing `active` positively, including a future `inactive` value.
- Five workspace UI and one shell test do not establish parity with 15 main Figma screens or 2FA/login functionality. No full accessibility audit.
- Top-level backend requirements pin direct versions, but transitive packages are not locked. Frontend uses `latest` in manifest with lockfile-resolved versions.

## Historical uncertainties

AP2 signing-party/key custody and credential ownership require team/WSO2 confirmation. Pending-result continuation and changed-term restart behavior were left ambiguous in earlier requirements analysis. Conceptual ER variants do not define a single approved physical schema. Current live Figma/Lucid state and attached media are not fully archived. See [missing-conversations](../chat-history/missing-conversations.md).
