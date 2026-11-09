# Features and implementation status

| Capability | Verified MVP | Remaining intended behavior |
|---|---|---|
| Shopping request | Stores query, budget, constraints and trace | LLM interpretation, clarification and streamed progress |
| Catalogue | Read/search/budget filter on seeded products | Merchant editing, rich constraints and inventory management |
| Cart | One product selection with quantity and budget check | Multiple items, update/remove and durable shopper session |
| Checkout | Price/stock recheck, expiry, demo JWT, one checkout/cart | Complete exact-term snapshot, reservation/release and received-evidence verification |
| Wallet | Explicit approve/reject, two signed mandate records | Verified Merchant JWT, role/credential ownership, item/constraint review, login/2FA design integration |
| Mock payment | Signature/status/account/funds/limit checks, decision records | Versioned full evidence verification, pending/recovery contract and concurrency hardening |
| Idempotency | Matching-key replay and conflicting-key 409, unique key | Concurrent claims and atomic balance/stock guarantees under parallel requests |
| Orders | Approved transaction required, repeat completion returns prior order | Full payment-result/checkout validation, reservation semantics and concurrent completion |
| Audit | Trace/transaction/component/outcome filters, events, top-level redaction | Actor field/complete coverage, immutable retention, robust privacy and real monitoring |
| Admin | Token-protected reset/prepare/scenarios | Role-based access, audit of destructive demo operations and safe recovery |
| Deployment | Dockerfiles and PostgreSQL Compose configuration | Fresh Docker/PostgreSQL/Choreo validation, TLS, CI/CD and recovery drills |
| UI | Five connected workspaces and Inspector | Remaining current Figma screens and complete accessible flows |

Historical report/diagram work is detailed in [completed tasks](../development/COMPLETED_TASKS.md). A diagram passing structural checks is not proof that its behavior is implemented.
