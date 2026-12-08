# AgentPay Nexus — local full-stack MVP

The Sanduni project implements the [approved API contract](docs/API_CONTRACTS.md) in one React app and one FastAPI app with five module routers. SQLite is the default local store. Docker Compose configures PostgreSQL.

All products, accounts, credentials and funds in the demo are simulated. Production credential and key ownership remains a team and WSO2 decision. Demo signatures identify the signing party as `TrustedSurface(UserAuthorized)`.

## Implemented connected flow

1. The Shopper submits a request. The Agent parses keywords, budget and quantity, then searches Merchant. An unclear request returns a clarification.
2. Selecting an offer updates the cart, creates a signed checkout snapshot and opens the Secure Wallet review. Wallet verifies the Checkout JWT and displays the exact terms.
3. The user approves or rejects in Wallet. On approval, Wallet sends the CheckoutMandate to the Agent, which obtains Merchant verification. Expired or changed terms require a fresh review.
4. After Merchant accepts, Wallet submits the PaymentMandate to Mock Bank. Bank checks the signature, binding, balance, per-payment limit and UTC daily limit. Approval records one debit and receipt. A replay returns the previous result.
5. Bank responds synchronously. Wallet forwards the result to Merchant, which completes an order and reduces stock once for a bound approved payment. Wallet displays the order result without a separate Bank or Merchant button.
6. Audit records the workflow with one trace ID. The Audit Console displays redacted events and measured component health.

## Run locally

Use Python 3.12 or 3.13 and a Node.js version supported by the frontend lockfile, such as Node.js 24 LTS.

```powershell
cd backend
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
$env:ADMIN_TOKEN = "<your local demo admin token>"
.venv\Scripts\python -m uvicorn app.main:app --reload
```

In a second terminal:

```powershell
cd frontend
npm ci
npm run dev
```

Open `http://localhost:5173` and start with **Shopper**. Use the token you configured in the backend to open **Audit Console** and run protected demo controls. Scenario G demonstrates the daily limit. The API exposes OpenAPI documentation at `http://localhost:8000/docs`.

For PostgreSQL, copy `.env.example` to `.env`, set the demo keys and admin token, and run `docker compose up --build` on a machine with Docker. Startup creates the contract tables and adds the daily-limit field to existing account tables while retaining prior rows.

### Optional Gemini request understanding

The Shopping Agent uses local rules by default. To enable Gemini, set `AGENTPAY_LLM_PROVIDER=gemini` and `GEMINI_API_KEY` in the backend environment. `GEMINI_MODEL` defaults to `gemini-3.5-flash-lite` and `GEMINI_TIMEOUT_SECONDS` defaults to `8` seconds.

The shopper data sent to Google consists of the query text and numeric budget. Keep `GEMINI_API_KEY` server-side and out of version control. The rules validate the extracted terms, enforce the shopper's price limit and handle requests when Gemini is disabled, unavailable or returns invalid data. The session response reports `interpreted_by` and any `fallback_reason` alongside `understood`.

If a Gemini keyword search returns no offers, the Shopping Agent retries once with the rule-based keywords under the same price cap.

The provider request retries once after a short pause on HTTP 429, 500, 502, 503 or 504, or after a timeout or connection error. Set `GEMINI_FALLBACK_MODEL` to use a different model on the retry. Both attempts and the pause share a time budget of twice the configured timeout.

Fallback reason codes are:

- `gemini_timeout` for a timeout or connection error.
- `gemini_rate_limited` for HTTP 429.
- `gemini_server_error` for an HTTP 5xx response.
- `gemini_http_error` for another HTTP or client error.
- `gemini_config_error` for an invalid model name or timeout.
- `gemini_invalid` for invalid provider data or input containing the configured credential.

### Module calls and compatibility

- The five routers share typed service functions inside the app. A Wallet approval uses a single database transaction across the Agent, Merchant, Bank and audit operations.
- For direct HTTP calls to module-only endpoints, set the corresponding server-side service token and send `X-AgentPay-Caller`, `X-Service-Token` and `X-Trace-Id`. Caller values are `shopping-agent`, `merchant`, `secure-wallet`, `mock-bank` and `audit`. The frontend never needs service tokens.
- UI reads and writes carry `X-Trace-Id`. Wallet reviews include their workflow trace so the UI can propagate it on approval or rejection. Responses echo the trace header, and errors use `{detail, code}`.
- The frontend uses the approved routes. Legacy cart, checkout and order routes remain available for previously created demo records. The authorization API only accepts calls authenticated as Secure Wallet, including authenticated legacy requests. New purchases use signed mandate envelopes and decimal-string money.

## Validate

```powershell
cd backend
.venv\Scripts\python -m pytest -q
cd ..\frontend
npm test
npm run build
```

The backend tests check the 30 approved routes, the complete checkout workflow, concurrent retries, changed terms, UTC daily limits, migration of existing accounts, audit redaction and health timeouts. The frontend tests exercise workspace navigation and trace propagation through Shopper and Wallet. The Shopper tests cover the Assistant (understood request, offer selection, stock and budget checks, clarification, no-match and error messages, the hand-off to the Wallet) and the Activity view (rejected, pending, completed and no-match outcomes, and past requests kept for the browser session).

## Current limits

- Checkout JWT and mandate signatures use HMAC demo keys.
- The target and deadline for deployment, including any Choreo requirement, remain deferred.
- Git authorship evidence must come from each member's own subsequent commits or pull requests.

See [WORK_DISTRIBUTION.md](WORK_DISTRIBUTION.md) for ownership and evidence mapping.
