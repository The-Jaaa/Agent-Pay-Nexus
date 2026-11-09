# Requirements and traceability

**Documented intention:** the exact 17 FR and 13 NFR statements below come from the existing interim-report source (`scripts/build_interim_report.py`). The detailed requirement-analysis source supplies acceptance criteria, business rules, assumptions and ambiguity notes. Neither source is silently promoted to completed code.

**Verified coverage:** based on current `main.py`, `models.py`, request schemas, frontend and existing tests. Partial does not mean production-ready.

## Functional requirements

| ID | Requirement | Owner | Current coverage |
|---|---|---|---|
| FR-01 — Mock identity and role access | The system shall provide mock user, merchant, wallet, bank and administrator identities with role-appropriate access. | All | Partial: admin-token gate only; five UI views are not role authentication. |
| FR-02 — Conversational request capture | The Shopping Agent shall accept a natural-language shopping request and store the original intent and constraints. | Agent | Partial: original query/budget/constraints stored; no LLM interpretation. |
| FR-03 — Agent response streaming | The Shopping Agent shall stream responses and display request, checkout and payment progress. | Agent | Partial: progress records and reads; no streaming transport. |
| FR-04 — Product discovery | The Merchant service shall search the catalogue and return matching products with merchant, price and availability data. | Merchant | Partial: catalogue q/max_price API; UI only applies budget. |
| FR-05 — Price and inventory validation | The Merchant service shall validate current price and available inventory before creating or approving checkout. | Merchant | Partial: cart/checkout price and stock checked; no reservation or full approval-time recheck. |
| FR-06 — Cart and checkout creation | The Merchant service shall create a checkout containing item, quantity, price, merchant, total, expiry and status. | Merchant | Partial: checkout/currency/total/expiry; evidence lacks complete item/constraint snapshot. |
| FR-07 — Trusted purchase review | The Wallet shall display the exact checkout, payment amount, merchant, expiry and constraints before requesting approval. | Wallet | Partial: explicit approve/reject; exact item/merchant/constraints review is incomplete. |
| FR-08 — Checkout evidence | The system shall bind the approved merchant checkout to a verifiable Checkout Mandate or equivalent AP2 checkout evidence. | Merchant / Wallet | Partial: local signed mandate/hash records; receiving Merchant JWT validation absent. |
| FR-09 — Payment mandate | The Wallet shall create and sign payment evidence bound to the approved checkout and selected mock credential. | Wallet | Partial: user-authorized demo HMAC evidence; selected credential not fully bound/owned. |
| FR-10 — Mandate verification | Receiving components shall verify schema version, signature, expiry, checkout binding, participant identity and applicable constraints. | Receivers | Partial: HMAC/status checks and approval expiry; full schema/version/identity/binding verification absent. |
| FR-11 — Payment execution | The Mock Bank shall check mock account status, balance, limits and duplicate identifiers before authorizing or declining payment. | Bank | Implemented for tested serial cases: status/balance/limits/key checks; concurrency unproven. |
| FR-12 — Ledger and receipts | The Mock Bank shall record the decision and ledger entry and return a receipt or structured rejection result. | Bank | Implemented for tested approved/declined cases: transaction and ledger/receipt; no pending result path. |
| FR-13 — Order completion | The Merchant shall update order and inventory state only after receiving a valid payment result. | Merchant | Partial: stored approved transaction and serial once-only guard; full external-result validation absent. |
| FR-14 — Audit event collection | Every component shall emit structured events containing trace, transaction, actor, action, timestamp and outcome data. | All / Audit | Partial: trace/transaction/component/action/outcome/timestamp; actor and full event coverage absent. |
| FR-15 — Audit and monitoring dashboard | The Audit service shall provide searchable transaction timelines, verification results, errors and component health information. | Audit | Partial: filtered events and simplified health; no real independent component monitoring. |
| FR-16 — Failure-safe rejection | The system shall reject expired evidence, altered checkout data, invalid signatures, insufficient funds, duplicate execution and unauthorized access. | All | Partial: several rejection paths; auth/state/expiry/tamper/concurrency gaps remain. |
| FR-17 — Administrative demo controls | Authorized team members shall be able to reset mock data, inspect service status and prepare reproducible demonstration scenarios. | Shared administration | Partial: protected resets/prepare/scenarios; admin audit/recovery completeness unverified. |

## Non-functional requirements

| ID | Requirement | Current coverage |
|---|---|---|
| NFR-01 — Security | All deployed communication shall use TLS; secrets shall not be stored in source control; authorization shall follow least privilege. | Not demonstrated: local HTTP/demo keys and limited access control. |
| NFR-02 — Deterministic controls | Price, inventory, mandate, signature, expiry, balance and payment-state decisions shall be executed by deterministic application code, not solely by an LLM. | Partial: deterministic local rules; complete evidence/state controls missing. |
| NFR-03 — Auditability | Every critical state transition shall produce an immutable or append-only audit event linked by trace and transaction identifiers. | Partial: events persist, but resettable and incomplete; no immutable retention. |
| NFR-04 — Performance | At 25 concurrent demo users, at least 95% of non-LLM API requests should complete within 2 seconds in the test environment. | Unverified: no 25-user latency/load test. |
| NFR-05 — Reliability and idempotency | A repeated payment request with the same idempotency key shall not create a second ledger entry or duplicate order completion. | Partial: replay/conflict/once-only serial tests pass; parallel safety unverified. |
| NFR-06 — Data integrity | Database transactions and constraints shall prevent negative balances, invalid state transitions and inventory reduction without confirmed payment. | Partial: FKs/uniques/transactions; state/race/negative-balance guarantees incomplete. |
| NFR-07 — Recoverability | Choreo shall provide health-checked managed deployment; the documented Docker Compose fallback shall restore the complete demo environment within 10 minutes. | Unverified: no Choreo health/recovery or ten-minute fallback drill. |
| NFR-08 — Usability and accessibility | The human-present flow shall clearly show item, merchant, price, expiry, constraints and decision status, with keyboard-accessible controls and readable errors. | Partial: visible controls/errors; exact-term/keyboard/accessibility validation incomplete. |
| NFR-09 — Maintainability | Components shall use documented interfaces, modular code, code review and automated tests. Critical backend logic should target at least 75% statement coverage. | Partial: tests/interfaces exist; no coverage measurement, CI or full modular decomposition. |
| NFR-10 — Portability | The application shall deploy on WSO2 Choreo and run locally through Docker Compose on supported Windows or Linux development machines. | Configuration only: Dockerfiles/Compose; Choreo and cross-platform startup unverified. |
| NFR-11 — Interoperability | Inter-component payloads shall follow versioned JSON schemas and documented REST, A2A or MCP interaction patterns. | Partial: REST/OpenAPI; no pinned AP2 schema version or A2A/MCP implementation. |
| NFR-12 — Privacy | Only mock data shall be used; components shall minimize disclosures and shall not place credentials, private keys or complete tokens in logs. | Partial: mock fixtures; redaction is shallow and no exhaustive log-leak test. |
| NFR-13 — Observability | Every request shall carry a trace ID, and the system shall expose structured logs, service health and transaction status sufficient to diagnose end-to-end failures. | Partial: trace-linked records and simplified health; every-request trace/real probes absent. |

## Business rules

- BR-01 — Only identities with the required mock role may perform a protected operation. — FR-01, FR-15 to FR-17; NFR-01 — Preserves role-appropriate access and least privilege.
- BR-02 — The original shopping intent and its constraints remain associated with the session. — FR-02 to FR-04 — Preserves the relationship between request and later choices.
- BR-03 — Current price and sufficient inventory must be validated before checkout creation or approval. — FR-05, FR-06; NFR-02 — Prevents stale or unavailable terms.
- BR-04 — The Wallet must show exact item, merchant, amount, expiry and constraints before approval. — FR-07; NFR-08 — Enables informed consent.
- BR-05 — Explicit approval must precede creation of Payment Mandate evidence. — FR-07, FR-09 — Prevents payment authority from being inferred from shopping intent.
- BR-06 — Checkout and payment evidence must be bound to the exact approved checkout. — FR-08, FR-09 — Prevents substitution of terms.
- BR-07 — Schema, signature, expiry, identity, checkout binding and applicable constraints must verify before protected processing. — FR-08 to FR-10, FR-16 — Maintains evidence integrity.
- BR-08 — Price, stock, mandate, signature, expiry, balance and state decisions are deterministic application decisions. — FR-05, FR-10, FR-11; NFR-02 — Prevents LLM override of safety controls.
- BR-09 — The Mock Bank checks account status, balance, limits and idempotency before deciding payment. — FR-11 — Defines payment authorization conditions.
- BR-10 — One idempotency key produces no more than one ledger effect and order completion. — FR-11 to FR-13; NFR-05 — Prevents duplicate execution.
- BR-11 — An order may complete only after a valid approved payment result. — FR-13; NFR-06 — Links fulfillment to confirmed payment.
- BR-12 — Inventory must not be reduced without confirmed payment. — FR-13; NFR-06 — Protects stock integrity.
- BR-13 — Changed terms require renewed approval. — FR-05, FR-07 to FR-09, FR-16 — Maintains consent to the actual terms.
- BR-14 — Failures return a structured rejection or pending state without prohibited side effects. — FR-11, FR-12, FR-16 — Creates safe and diagnosable outcomes.
- BR-15 — Every critical transition records actor, time, trace, transaction, action and outcome. — FR-14, FR-15; NFR-03, NFR-13 — Enables reconstruction and diagnosis.
- BR-16 — Only simulated identities, products and funds are used. — Scope; FR-01, FR-17; NFR-12 — Keeps the project a safe reference implementation.

## Recorded requirement ambiguities

- Behavior after a Pending payment result — Genuine Ambiguity — Order remains pending for the modeled attempt, but retry, timeout and cancellation are undefined. — Define ownership, timeout and allowed next actions. — NO for baseline demonstration; YES before production-like retry design.
- Exact restart point after changed terms — Genuine Ambiguity — Renewed approval is required, but the proposal does not identify which prior state is re-entered. — Specify whether a new checkout/evidence pair is created before Wallet review. — NO, provided implementation documents a consistent safe loop.
- WebSockets versus SSE — Intentional Flexibility — Both are listed; selection affects frontend transport but not required user-visible behavior. — Record the chosen channel per event stream in interface design. — NO
- Checkout Mandate or equivalent AP2 evidence — Intentional Flexibility — The evidence representation may vary with the pinned AP2 version. — Pin the protocol version and document the schema used. — NO, but version pinning is required before interface freeze.
- User-absent purchasing — Stretch/Future Requirement — It is explicitly outside the accepted baseline until baseline completion. — Treat as a separate future requirement with additional consent and security analysis. — NO
- Protocol versions — Intentional Flexibility — AP2, A2A and MCP versions are not fixed in the proposal; selecting them is a future design decision. — Pin compatible versions before implementation and contract tests. — YES for detailed interface implementation, not for requirements analysis.
- Structured rejection and receipt fields — Genuine Ambiguity — The required outcome is clear, but the exact response schema is not. — Define codes, reason fields, retryability and correlation identifiers. — NO for architecture; YES before API contract completion.
- Audit retention duration and event transport — Out-of-Scope Detail — Append-only behavior is required, but transport and retention period are unspecified. — Choose during technical design and document operational limits. — NO
- Exact OIDC provider and key/secret store — Intentional Flexibility — This is normal design flexibility: security outcomes are specified, while provider and storage products are not. — Select managed or local tools that satisfy NFR-01 and NFR-12. — NO

## Required failure behavior

- Unauthorized access — Role/permission validation — Reject the operation with a clear status — FR-01, FR-16; NFR-01 — Record actor, action and rejection — No automatic recovery specified; use an authorized identity.
- Product unavailable or insufficient inventory — Current inventory validation — Prevent checkout/approval and show unavailable or changed terms — FR-04 to FR-06, FR-16 — Record validation outcome — User may revise selection; exact loop is not specified.
- Price or checkout terms changed — Current-term and binding validation — Prevent use of stale terms and require renewed approval — FR-05, FR-07 to FR-10, FR-16 — Record old/new validation outcome without leaking secrets — Exact restart point is not fully specified.
- Expired evidence — Expiry verification — Reject the mandate/evidence — FR-10, FR-16 — Record evidence type and rejection reason — Recovery behavior is not fully specified in the proposal.
- Altered checkout or binding failure — Hash/binding comparison — Reject and prevent payment/order state change — FR-08 to FR-10, FR-16 — Record tamper/binding failure — Recovery behavior is not fully specified in the proposal.
- Invalid signature or participant identity — Signature and identity verification — Reject and prevent protected processing — FR-10, FR-16; NFR-01 — Record verification failure without secrets — Recovery behavior is not fully specified in the proposal.
- Inactive account, insufficient funds or limit failure — Mock Bank deterministic account checks — Decline payment and return structured result — FR-11, FR-12, FR-16 — Record decision and reason — A new attempt may require changed conditions; retry rules are unspecified.
- Duplicate payment request — Idempotency-key lookup — Return the stored result and create no second ledger/order effect — FR-11 to FR-13, FR-16; NFR-05 — Record duplicate detection — Safe replay is defined; no second execution occurs.
- Pending/decision unavailable — Mock Bank cannot produce a final decision — Return pending status and keep the order pending — FR-11 to FR-13 — Record pending outcome — Recovery behavior is not fully specified in the proposal.
- Audit/health information unavailable — Event or health query failure — Expose a diagnosable unavailable state — FR-14, FR-15; NFR-13 — Record the operational failure where possible — Detailed recovery is unspecified; deployment fallback is covered by NFR-07.

## Scope and source limits

Human-present simulated purchasing is the baseline. No real-money banking, autonomous spending, KYC/card settlement model or production credential custody is established. Earlier wording and design variants remain in the archive; use the decision log to trace corrections. Detailed acceptance criteria and rationale are preserved in `supporting-artifacts/document-text/` and the original requirement-analysis script. No complete requirement satisfaction or original-document authenticity beyond recorded hashes is asserted.
