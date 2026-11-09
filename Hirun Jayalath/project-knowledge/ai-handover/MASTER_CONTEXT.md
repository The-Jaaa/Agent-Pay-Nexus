# Master context for a new AI agent

**Read this first. Snapshot date: 29 October 2026 (Asia/Colombo).** Then read [current progress](../development/CURRENT_PROGRESS.md), [issues](../development/KNOWN_ISSUES.md), [requirements](../documentation/REQUIREMENTS.md) and [continuation guide](CONTINUE_DEVELOPMENT.md).

**Archive update, 9 November 2026:** The November append-only supplement brings the preserved relevant conversation count to 15 (11 Codex, 4 ChatGPT), including a preparatory backup-prompt chat, a newly found AgentPay presentation/Merchant story chat, and this new Codex chat's fixed cutoff. The October backup chat's later local visible records are preserved separately. No application implementation or test baseline changed in this update. The private GitHub backup's October verification remains valid for its original commits; see the latest handover for the November push result.

## Purpose and scope

AgentPay Nexus / AgentOps is Group 30's five-person, one-year university Software Engineering project. It demonstrates agent-assisted shopping with explicit human approval of exact purchase terms and simulated payment. Shopping intent alone never authorizes spending. Only mock products, identities, credentials, accounts and funds belong in the baseline; real banking and unattended spending are outside scope.

The intended flow is request → product discovery → price/stock validation → exact expiring Merchant checkout/offer → trusted Wallet review → user approval → bound CheckoutMandate/PaymentMandate evidence → deterministic Bank verification and payment decision → receipt/result → Merchant validation and one-time order/stock update → traceable audit of successes and failures.

## What exists

Application source is `agentpay-nexus/`. React/TypeScript/Vite frontend has five tab-like workspaces. FastAPI backend is one process with five logical API areas, not deployed microservices. SQLAlchemy uses SQLite locally and PostgreSQL in Compose configuration. Seventeen table definitions cover shopping/session/progress, products/carts/checkouts/orders, approval/mandates/signatures/mock credentials, accounts/payment transactions/ledger/receipts and audit events. Startup uses create_all and seed, with no migration framework.

`backend/app/main.py` contains routes and most business logic; `models.py` is the physical schema; `schemas.py` validates requests; `security.py` implements canonical JSON/SHA-256/HMAC demo evidence; `database.py` reads DATABASE_URL. `frontend/src/App.tsx` contains all view components and local state; `api.ts` wraps fetch; `styles.css` is handwritten responsive CSS.

The local MVP stores requests, filters catalogue, validates a one-item cart, emits a ten-minute demo checkout JWT, records explicit approval/rejection and two signed mandates, authorizes/declines/rejects mock payments, replays matching idempotency keys, rejects conflicting keys, creates a ledger/receipt on approval, completes a stored approved payment once in serial tests, and records/query audit events. Admin prepare/reset/scenarios require a demo header token.

Fresh backup verification: **4 backend integration tests passed; 1 frontend shell test passed; production TypeScript/Vite build passed**. No fresh Docker, Choreo, PostgreSQL, concurrency, load, security or AP2-conformance validation. See [test record](../evidence/test-results.md).

## Requirements versus current gaps

The requirements contain 17 FRs and 13 NFRs; [REQUIREMENTS](../documentation/REQUIREMENTS.md) preserves their full wording and code coverage. Critical quality targets include deterministic controls, trace/audit, duplicate-effect prevention, TLS/least privilege, mock-only privacy, 25-user p95 non-LLM latency ≤2s, critical backend coverage target ≥75%, and fallback restore within 10 minutes. These targets are not all demonstrated.

No real LLM, SSE/WebSocket, general login/role authentication, 2FA, stock reservation/release, product edit/restock API or complete AP2 evidence validation exists. Wallet does not verify Merchant JWT or show all exact item/constraint details. Account/credential ownership and several state transitions are not enforced. Rejected/completed checkout reapproval needs review. Expiry enforcement is partial. Concurrent payment/balance/stock/order safety is unproven; a flush may raise before the idempotency IntegrityError handler. Audit redaction is shallow; rows can be reset; actor fields and failure/admin event coverage are incomplete. Frontend admin controls use a hardcoded demo token. See the [full issue list](../development/KNOWN_ISSUES.md).

## Ownership and historical decisions

Current recorded allocation is Jayalath: Shopping Agent; Dahamsa: Merchant/Cart; Seneviratne: Wallet/AP2; Udeshika: Audit; Kamburawala: Mock Bank. Each owns frontend/backend/database tasks; integration/testing/deployment are shared. Earlier Bank/Audit/integration allocations changed. Do not use an early workload table as current ownership or invent student authorship from generated code.

Earlier team reports described UI/UML completion before backend implementation. A common MVP was generated on 22 October 2026. Preserve both milestone statements with dates. UI prototypes, UML validation and runtime tests are distinct kinds of evidence.

Use **Checkout Mandate / CheckoutMandate**, not the superseded Cart Mandate term. Merchant offer creation does not imply user consent. Matching payment key+request must return prior result; conflicting reuse rejects; Merchant must separately prevent duplicate completion. Pending is terminal only for the historical single modeled attempt until a recovery contract is defined.

Historical AP2 correction packages refer to v0.2.0, Merchant-signed Checkout JWT and user-authorized Trusted Surface signing. The concrete production signer, key custody, credential ownership and exact interoperability remain team/WSO2 decisions. HMAC demo signatures do not resolve them.

Choreo is the intended managed deployment with Docker Compose fallback. Current runtime is a single backend. Do not claim Choreo deployment, full AP2 compliance, immutability or Figma parity.

## Design/report assets and conventions

Original `scripts/` and `tools/` generate or correct academic reports/diagrams and often reference machine-specific files. Do not run them indiscriminately; several overwrite specific outputs. Supporting artifact snapshots preserve version history, corrected UML, change reports and searchable proposal/report text. Earlier Stitch material had 11 screens; historical later Figma counts were 15 main/37 active/99 total frames. The running application has five views. Current editable design state must be exported separately.

Use Python naming/type hints and Pydantic/SQLAlchemy patterns already present, React function components/TypeScript and existing visual tokens. Protect Decimal-based business calculations; current JSON conversion to floats is a limitation to consider, not a new approved monetary contract. Favor scoped changes and meaningful behavioral tests. Preserve user-approved diagrams and proposal wording when only presentation/terminology edits are requested.

## How to continue

First verify Git status and the private remote; read agent instructions. Reproduce the current suites before new features. Choose a small issue with user/team priority; define expected transitions and failure cases, add focused tests, implement within scope, document changed API/schema/decisions and append a session handover. A useful initial hardening task is explicit approval state enforcement plus negative tests, followed by a jointly agreed full evidence/reservation/concurrency design.

## Archive completeness and privacy

The archive recovers ten project-relevant Codex sessions and two related ChatGPT conversations. Twelve Codex workspace sessions were discovered; three unrelated sessions are indexed but their bodies were excluded. One additional relevant Codex proposal session was found under the separate SE workspace. Five relevant Codex rollout files exist (including this ongoing backup); five older sessions have only stored item projections. The two ChatGPT surfaces returned all available pages but not attachment contents or tool traces. No known project child/subagent sessions were found in local relationship metadata.

Complete original message/tool text is retained where available, with recorded privacy redactions and omitted internal engine data/media. The [missing-records ledger](../chat-history/missing-conversations.md) explains recovery steps. No claim of zero loss or access to all accounts/cloud/deleted/branched conversations is made.

The user authorized a new private repository after clarifying no personal repository existed. A separate shared team repository was discovered and its accessible six-commit documentation history was preserved read-only as reference material; it is not this backup destination. Do not merge or overwrite it implicitly. Keep `hirunjayalath/agentpay-nexus` private. Never commit actual credentials, runtime databases, access-grant URLs, authentication stores or private signing material. Read [privacy record](../evidence/PRIVACY_AND_BACKUP.md) before sharing.
