# Architecture

## Verified local implementation

```mermaid
flowchart LR
    UI[React TypeScript SPA: five workspaces] --> API[FastAPI: one backend process]
    API --> SHOP[Shopping endpoints]
    API --> MER[Merchant endpoints]
    API --> WAL[Wallet endpoints]
    API --> BANK[Mock Bank endpoints]
    API --> AUD[Audit and demo administration]
    SHOP --> ORM[SQLAlchemy shared relational model]
    MER --> ORM
    WAL --> ORM
    BANK --> ORM
    AUD --> ORM
    ORM --> DB[(SQLite locally / PostgreSQL in Compose)]
```

The five components are logical API areas in `backend/app/main.py`, not five separately deployed services. Helpers, route handlers, seed data and business logic currently share this file. SQLAlchemy declarative models live in `models.py`, request validation in `schemas.py`, environment-based connection handling in `database.py`, and HMAC demo helpers in `security.py`.

At startup, `lifespan` calls `Base.metadata.create_all(engine)` and seeds three products, one account and one approval credential if absent. There is no migration framework or schema revision history. APIs are synchronous; sessions commit explicitly. CORS defaults to local Vite origins.

The React application switches five views with local `useState`; it does not use a URL router, global store or real identity session. It calls JSON HTTP endpoints through `api.ts`. SQLite is the local default; Compose starts PostgreSQL 17, the backend and an nginx-served frontend.

## Intended architecture and trust boundaries

The proposals model Shopping Agent, Merchant, Secure Wallet/Trusted Surface, Mock Bank and Audit as distinct responsibilities. Merchant creates signed checkout offers; user approval must authorize the exact terms; receiving components deterministically verify evidence; the Bank decides payment; Merchant validates successful payment before order completion. An LLM must not override price, stock, signature, expiry, balance, limits or state rules.

Choreo is the proposed managed deployment target, with Docker Compose as fallback. REST/A2A/MCP, real-time response transport and exact schema/protocol allocation are design work; only REST request/response is implemented here. Historical AP2-correction artifacts refer to v0.2.0 and revised role allocation. The current simplified HMAC payloads have no explicit AP2 schema version and do not establish interoperability.

Do not infer independently deployed services, protocol conformance, reservations, immutable audit storage or full authentication from the diagrams. See [known gaps](../development/KNOWN_ISSUES.md).

## Evidence precedence

For current execution, source and fresh tests govern. For intended requirements, use the proposal/requirement records and preserved user corrections. Older diagrams and assistant assurances remain historical evidence; later dated revisions can supersede them without erasing them. The archive includes multiple conceptual ER models; `models.py` is the physical MVP schema.
