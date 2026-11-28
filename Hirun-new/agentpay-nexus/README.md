# AgentPay Nexus — local full-stack MVP

> **Latest (2026-11-28, Hirun Jayalath):** new UI built from the Figma screens, code aligned with the corrected UML, and the app made ready for **Choreo** (WSO2).
> - Deploy: [CHOREO_DEPLOYMENT.md](CHOREO_DEPLOYMENT.md) (Choreo) or `docker compose up --build` (fallback, PostgreSQL)
> - What changed and why: [docs/reviews/CODE_FIXES.md](docs/reviews/CODE_FIXES.md)
> - UML review and fixes: [docs/reviews/UML_REVIEW.md](docs/reviews/UML_REVIEW.md), [docs/reviews/UML_CHANGES.md](docs/reviews/UML_CHANGES.md); diagrams in [docs/uml/](docs/uml/)
> - Code vs UML check (before the fixes): [docs/reviews/CODE_VS_UML.md](docs/reviews/CODE_VS_UML.md)
> - Screenshots: [docs/screenshots/](docs/screenshots/)
> - Shopping Agent: request understanding, follow-ups and suggestions: [docs/SHOPPING_AGENT.md](docs/SHOPPING_AGENT.md)
>
> Some details below (e.g. the five-tab UI) describe the earlier baseline; CODE_FIXES.md is current.

This repository turns the approved work distribution into a runnable integration baseline. It uses the proposed React/TypeScript frontend, FastAPI backend and PostgreSQL-compatible SQLAlchemy model. SQLite is the default local store so the project can run without a database installation; Docker Compose switches it to PostgreSQL.

The application uses simulated products, accounts, credentials and funds. It is not a real payment system and does not claim full AP2 conformance. The concrete production credential and signing-key ownership remains a team/WSO2 decision. The current implementation labels the signing party `TrustedSurface(UserAuthorized)` and makes the key reference configurable.

## Implemented connected flow

1. The Shopper creates a session and searches seeded Merchant products within a budget.
2. Merchant validates stock and price, creates a cart, and produces a Merchant-signed Checkout JWT.
3. Secure Wallet displays the exact checkout terms. Approval creates user-authorized CheckoutMandate and PaymentMandate records; rejection creates neither.
4. Mock Bank verifies the PaymentMandate, account, balance and limit. It records approved, declined and rejected outcomes.
5. A successful authorization creates exactly one ledger debit and receipt. The same idempotency key and matching request returns the prior result; a conflicting request is rejected.
6. Merchant completes an order once for a validated approved transaction and reduces stock once.
7. Every critical success and failure produces an Audit event with an outcome.

## Run locally

Use Python 3.12 and Node.js 22 or newer.

```powershell
cd backend
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m uvicorn app.main:app --reload
```

In a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. API documentation is available at `http://localhost:8000/docs`.

For the PostgreSQL configuration, copy `.env.example` to `.env`, replace the demo secrets, and run `docker compose up --build` on a machine with Docker (web app on http://localhost:5173, API on http://localhost:8000).

## Validate

```powershell
cd backend
python -m pytest -q
cd ..\frontend
npm test
npm run build
```

The backend tests cover the complete connected flow, same-request replay, conflicting idempotency keys, declined-payment audit handling, one ledger debit, one order completion and protected administration.

## Current limits

- Checkout JWT and mandate signatures use HMAC demo keys. They establish deterministic local behavior but are not production credentials.
- The Shopping Agent uses deterministic catalogue filtering; no LLM provider is claimed as connected.
- The app is one deployable backend with five bounded component APIs. It can be split into separately deployed services after the team finalizes service boundaries and Choreo access.
- Docker/Choreo deployment was not validated on the machine that created this baseline because Docker was unavailable.
- Git authorship evidence must come from each member's own subsequent commits or pull requests.

See [WORK_DISTRIBUTION.md](WORK_DISTRIBUTION.md) for ownership and evidence mapping.
