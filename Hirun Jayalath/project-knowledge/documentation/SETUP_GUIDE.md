# Setup, testing and deployment

Use Python 3.12 and Node.js 22 or newer as specified by the existing application README. Commands below start from the repository root. Production credentials are not included.

## Backend (PowerShell)

```powershell
cd agentpay-nexus/backend
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
.venv/Scripts/python -m uvicorn app.main:app --reload
```

The default SQLite database is `agentpay.db` relative to the backend process working directory. Startup creates tables and seeds mock products/account/credential. API schema UI is at `http://localhost:8000/docs`, OpenAPI JSON at `/openapi.json`, and API metadata at `/api`.

## Frontend (second terminal)

```powershell
cd agentpay-nexus/frontend
npm ci
npm run dev
```

Open `http://localhost:5173`. `npm ci` uses the preserved lockfile; do not refresh `latest` dependencies incidentally during migration. `VITE_API_URL` is a build-time variable, defaulting to `http://localhost:8000/api`. Vite variables must be configured before building. The browser, not nginx, calls that URL.

## Tests

```powershell
cd agentpay-nexus/backend
.venv/Scripts/python -m pytest -q
cd ../frontend
npm test
npm run build
```

The backend suite uses `tests/test_agentpay.db`, deletes it at import if present, and sets its own environment before importing the app. Keep test data separate from working/demo data. During this backup the backend source/tests were copied to an ignored temporary verification directory so existing runtime databases were untouched.

## Configuration

| Variable | Purpose |
|---|---|
| DATABASE_URL | SQLite default or PostgreSQL SQLAlchemy URL |
| ADMIN_TOKEN | Demo administration header token |
| MERCHANT_SIGNING_SECRET | Checkout JWT HMAC demo key |
| TRUSTED_SURFACE_SIGNING_SECRET | User-authorized mandate HMAC demo key |
| TRUSTED_SURFACE_KEY_ID | Signature key reference |
| CORS_ORIGINS | Comma-separated permitted frontend origins |
| VITE_API_URL | Frontend build-time API base including `/api` |

`security.py`, `main.py`, Compose and `.env.example` have demo/example values. Keep real overrides local or in deployment secret management. The backend reads process environment; it does not explicitly load a `.env` file. Compose interpolation loads `.env`, but only values listed under service `environment` are passed through. `CORS_ORIGINS` and `VITE_API_URL` are not currently forwarded by Compose/build arguments. PostgreSQL's Compose password is a hardcoded demo value; `.env` does not override it.

## Docker / PostgreSQL

From `agentpay-nexus`, copy `.env.example` to `.env`, replace demo secrets for any non-demo environment, then use `docker compose up --build`. Compose starts PostgreSQL 17-alpine, API port 8000 and web port 5173 with a persistent database volume. Demo PostgreSQL credentials are intentionally static in the current Compose file. Do not use this setup as a production deployment.

Docker/Choreo were not validated during the original implementation or this archival task. Choreo was selected as a proposed managed target with Docker Compose fallback; there are no verified Choreo deployment instructions or credentials. No database migrations or automated production deployment pipeline are present.
