# AgentPay Nexus — local full-stack MVP

The Sanduni project implements the [approved API contract](docs/API_CONTRACTS.md) in one React app and one FastAPI app with five module routers. SQLite is the default local store. Docker Compose configures PostgreSQL.

All products, accounts, credentials and funds in the demo are simulated. Production credential and key ownership remains a team and WSO2 decision. Demo signatures identify the signing party as `TrustedSurface(UserAuthorized)`.

## Quick start on Windows (one click)

1. Install [Docker Desktop](https://www.docker.com/products/docker-desktop/) and Git once.
2. Run `git clone https://github.com/The-Jaaa/Agent-Pay-Nexus.git` in your user folder, such as Documents.
3. Open the cloned `Sanduni` folder and double-click `start-agentpay.bat`. Open the printed address (usually `http://localhost:8080` or `http://localhost:8090`).
4. Double-click `stop-agentpay.bat` to stop and keep your data. Use `reset-agentpay.bat` to start fresh after confirming deletion of the local demo database.

The scripts work without Python. Gemini and WSO2 are optional; the default configuration uses local rules. The first start generates private settings in `.env`; subsequent starts use that file.

Group members: see the [team guide](docs/TEAM_GUIDE.md) for step-by-step setup, a tour of each workspace, the demo scenarios and common fixes.

## UI

Use the sun or moon button in the top bar to switch between light and dark themes. The browser remembers your choice. Turn Inspector On to see the technical explanations and verification details.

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
.venv\Scripts\python ..\scripts\generate-env.py
$env:CORS_ORIGINS = "http://localhost:5173"
.venv\Scripts\python -m uvicorn app.main:app --reload --env-file ..\.env
```

`generate-env.py` writes random secrets to the private `Sanduni\.env` file. Skip that command if the file already exists. The API does not start unless `ADMIN_TOKEN`, `MERCHANT_SIGNING_SECRET` and `TRUSTED_SURFACE_SIGNING_SECRET` are set.

In a second terminal:

```powershell
cd frontend
npm ci
npm run dev
```

Open `http://localhost:5173` and start with **Shopper**. Use the `ADMIN_TOKEN` value from `.env` to open **Audit Console** and run protected demo controls. Scenario G demonstrates the daily limit. The API exposes OpenAPI documentation at `http://localhost:8000/docs`.

### Demo catalogue

Merchant ships with 184 DummyJSON sample products in 22 categories, plus the three original demo products. Prices are in USD, and the product data and WebP thumbnails are stored locally so the catalogue works offline. Both Merchant views support search, category filters and 24-product pages.

The default `AGENTPAY_CATALOGUE=full` seeds missing catalogue rows while preserving existing stock and prices. Use `AGENTPAY_CATALOGUE=basic` to seed only the three original products on an empty or reset database. Existing product rows retain their data.

To refresh the committed snapshot from the repository root, run `python Sanduni/scripts/import_catalogue.py`. The script reuses existing thumbnails and validates the catalogue before saving it.

Product data and images: DummyJSON (dummyjson.com), fake data for testing. Not real offers.

### Optional Gemini request understanding

The Shopping Agent uses local rules by default. To enable Gemini, set `AGENTPAY_LLM_PROVIDER=gemini` and `GEMINI_API_KEY` in the backend environment. `GEMINI_MODEL` defaults to `gemini-3.5-flash-lite` and `GEMINI_TIMEOUT_SECONDS` defaults to `8` seconds.

The shopper data sent to Google consists of the query text and numeric budget. Keep `GEMINI_API_KEY` server-side and out of version control. The rules validate the extracted terms, enforce the shopper's price limit and handle requests when Gemini is disabled, unavailable or returns invalid data. The session response reports `interpreted_by` and any `fallback_reason` alongside `understood`.

If a Gemini keyword search returns no offers, the Shopping Agent retries once with the rule-based keywords under the same price cap.

#### Gemini through the WSO2 AI Gateway

Start a local WSO2 AI Gateway with a Gemini provider, an API key, and a route for Gemini's `generateContent` operation. The gateway holds the Google Gemini credential and applies its authentication and rate-limit policies. The Shopping Agent uses the separate gateway key.

Set `AGENTPAY_LLM_PROVIDER=gemini` and these variables in the backend PowerShell session before starting Uvicorn using the local steps above.

| Setting | Value |
| --- | --- |
| `GEMINI_GATEWAY_URL` | The gateway base URL including the provider context, for example `http://localhost:8080/gemini`. |
| `GEMINI_GATEWAY_API_KEY` | The gateway-issued key. Load it into the backend environment from a private local store. |
| `GEMINI_GATEWAY_KEY_HEADER` | The header the gateway's API-key policy expects, for example `x-goog-api-key`. |
| `GEMINI_GATEWAY_CA_FILE` | The optional CA certificate file for an HTTPS gateway using a local CA. TLS certificate verification stays enabled. |

Set the URL, key and header together. A complete gateway configuration takes precedence over direct Gemini, and a partial gateway configuration falls back to local rules. The session response and audit event include `llm_route`. The Shopper shows **Read by Gemini via WSO2 AI Gateway** when Gemini successfully interprets the request through the gateway.

Leave all four gateway variables empty to use the existing direct Gemini or rules setup.

The provider request retries once after a short pause on HTTP 429, 500, 502, 503 or 504, or after a timeout or connection error. Set `GEMINI_FALLBACK_MODEL` to use a different model on the retry. Both attempts and the pause share a time budget of twice the configured timeout.

Fallback reason codes are:

- `gemini_timeout` for a timeout or connection error.
- `gemini_rate_limited` for HTTP 429.
- `gemini_server_error` for an HTTP 5xx response.
- `gemini_http_error` for another HTTP or client error.
- `gemini_gateway_denied` when the gateway returns HTTP 401 or 403.
- `gemini_config_error` for an invalid model name or timeout.
- `gemini_invalid` for invalid provider data or input containing the configured credential.

##### Run with WSO2 Agent Manager in Docker

Use Docker Desktop with Compose, a running local WSO2 Agent Manager v1.0.0 installation with an active AI Gateway, and a Google Gemini credential.

1. In the organization's **LLM Service Providers**, add a provider using the **Gemini** template. Set the context path to `/gemini` and enter the Google credential in the provider configuration. [Agent Manager console](http://console.amp.localhost:8080)
2. In the provider's **Security** tab, verify inbound API-key authentication uses the `X-API-Key` header.
3. In **Overview**, select the active gateway, then use **Generate API Key**. Use the displayed invoke URL and gateway key for AgentPay. [WSO2 provider guide](https://wso2.com/agent-platform/docs/v1.0.0/guides/register-llm-service-provider/)

Generate `Sanduni/.env` as described in [Deploy with Docker](#deploy-with-docker), or retain your existing file. Set these values in that private file.

| Setting | Local Agent Manager value |
| --- | --- |
| `AGENTPAY_LLM_PROVIDER` | `gemini` |
| `GEMINI_GATEWAY_URL` | `http://default-default.gateway.localhost:19080/gemini` |
| `GEMINI_GATEWAY_API_KEY` | The gateway-issued key. |
| `GEMINI_GATEWAY_KEY_HEADER` | `X-API-Key` |
| `WSO2_GATEWAY_HOST` | `default-default.gateway.localhost` |
| `WEB_PORT` | `8090` to avoid the Agent Manager console on port 8080. |
| `GEMINI_API_KEY` | Leave empty. Agent Manager supplies the upstream credential. |

`WSO2_GATEWAY_HOST` must match the hostname in `GEMINI_GATEWAY_URL`. Compose uses `extra_hosts` to map that name and `host.docker.internal` to the Docker host. Keep the gateway hostname in the URL so the gateway receives the expected HTTP Host header. With the WSO2 settings empty, Compose uses the placeholder alias `wso2-gateway.invalid` and the existing direct Gemini or rules configuration. Compose omits `GEMINI_GATEWAY_CA_FILE` because this local gateway uses plain HTTP. [Docker Compose networking](https://docs.docker.com/compose/how-tos/networking/#custom-dns-with-extra_hosts)

From `Sanduni/`, run `docker compose config -q`, then `docker compose up -d --build --wait`. Open [Shopper](http://localhost:8090), submit a request such as “Find headphones under $150”, and look for **Read by Gemini via WSO2 AI Gateway**. The shopping session response should report `interpreted_by=gemini` and `llm_route=gateway`.

- The local Agent Manager secret store runs in development mode. A Docker or PC restart can lose the upstream provider key. Re-enter it in the provider settings in the console if that happens.
- If Chrome hangs on `*.localhost` over IPv6 on Windows, launch it with `--host-resolver-rules="MAP *.localhost 127.0.0.1"` and reopen the Agent Manager console.

###### Traces in WSO2 Agent Manager

Tracing is off by default. Set both `AMP_OTEL_ENDPOINT` and `AMP_AGENT_API_KEY` in the private `.env` file to enable it. Use the OTLP base URL, such as `http://default-default.gateway.localhost:19080/otel`. The API appends `/v1/traces` and sends OTLP/HTTP protobuf. Set `WSO2_GATEWAY_HOST` to the hostname in that URL so the API container can resolve it.

| Setting | Purpose |
| --- | --- |
| `AMP_OTEL_ENDPOINT` | OTLP base URL for the Agent Manager traces endpoint. |
| `AMP_AGENT_API_KEY` | Agent Manager key for trace ingestion. |
| `AMP_AGENT_NAME` | Optional service name. Defaults to `agentpay-shopping-agent`. |
| `AMP_AGENT_VERSION` | Optional version to associate with the exported spans. |

Open **Agents → agentpay-shopping-agent → Traces** after submitting a shopping request. Look for `invoke_agent agentpay-shopping-agent`, `chat <model>` for each Gemini attempt, and `execute_tool <tool_name>` for `interpret_request`, `search_catalogue`, `create_checkout`, and `submit_mandates`. The session ID is the conversation ID, and the spans carry the existing AgentPay audit trace ID.

The spans contain identifiers, model and route names, token counts, and status or fallback codes. Prompts, shopper queries, Gemini response text, credentials, headers, card data, and payment data are never recorded. The API sends batches in the background and continues shopping if trace export fails.

###### WSO2 AgentID authentication

AgentID is off by default. It can authenticate the Shopping Agent on module-to-module HTTP endpoints using a WSO2-signed access token. The normal Shopper and Wallet UI flow uses the existing in-process service calls.

| Setting | Purpose |
| --- | --- |
| `AGENTID_MODE` | `off` keeps the existing service-token checks, `optional` also accepts valid AgentID bearer tokens, and `required` requires AgentID for Shopping Agent callers. |
| `AGENTID_ISSUER` | Expected token issuer, e.g. `http://default-idp.amp.localhost:8080`. |
| `AGENTID_JWKS_URL` | Public signing keys, e.g. `http://default-idp.amp.localhost:8080/oauth2/jwks`. |
| `AGENTID_CLIENT_ID` | Registered Shopping Agent client ID shown in the console. |
| `AGENTID_AUDIENCE` | Optional expected audience. |
| `AGENTID_HOST` | Issuer/JWKS hostname for Compose, e.g. `default-idp.amp.localhost`. |

Configure the issuer, JWKS URL and client ID together for either enabled mode. Other module callers retain their service credentials. The API verifies access tokens using public keys and does not need the AgentID client secret. The identity check returns the caller, authentication method and mode, and records only the authentication method in its audit details.

With required mode enabled, run the following in PowerShell from `Sanduni/`. Keep the private environment file outside the repository.

```powershell
$env:CONNECT_HOST = '127.0.0.1'
python scripts/agentid_demo.py --env-file C:\wso2-check\amp.env
```

The script obtains a token using `AGENTID_TOKEN_URL`, `AGENTID_CLIENT_ID` and `AGENTID_CLIENT_SECRET` from the private environment. It expects 403 for missing credentials, 403 for a forged token and 200 for a real AgentID token. `AGENTPAY_URL` defaults to `http://localhost:8090`.

### Governance and demo

See [WSO2 integration](docs/AGENTIC_GOVERNANCE.md#6-wso2-integration) for the implemented controls and the local Agent Manager configuration. The [21 December demo script](docs/DEMO_SCRIPT.md) covers the purchase walkthrough, traces, and recovery steps.

### Module calls and compatibility

- Routers handle HTTP. Each component's rules live in its service, and services call each other directly inside the app. A Wallet approval uses a single database transaction across the Agent, Merchant, Bank and audit operations.
- For direct HTTP calls to module-only endpoints, set the corresponding server-side service token and send `X-AgentPay-Caller`, `X-Service-Token` and `X-Trace-Id`. Caller values are `shopping-agent`, `merchant`, `secure-wallet`, `mock-bank` and `audit`. When AgentID is required, Shopping Agent HTTP calls use `Authorization: Bearer <access-token>` and `X-Trace-Id`. The frontend never needs service tokens.
- UI reads and writes carry `X-Trace-Id`. Wallet reviews include their workflow trace so the UI can propagate it on approval or rejection. Responses echo the trace header, and errors use `{detail, code}`.
- The frontend uses the approved routes. Legacy cart, checkout and order routes remain available for previously created demo records. The authorization API only accepts calls authenticated as Secure Wallet, including authenticated legacy requests. New purchases use signed mandate envelopes and decimal-string money.
- See [Agentic governance](docs/AGENTIC_GOVERNANCE.md) for the controls enforced in the demo, their test evidence, and proposed WSO2 integration points.

## Deploy with Docker

Install Docker Desktop, or Docker Engine and the Compose plugin, and have Python 3 available to generate local credentials. Run these commands from `Sanduni/`.

```sh
python scripts/generate-env.py
docker compose up -d --build --wait
```

Open `http://localhost:8080`. Nginx serves the app and forwards `/api` to FastAPI on the same origin. Use `WEB_PORT` in `.env` to change the browser port. The API debug port is bound to `127.0.0.1:8000` by default and can be changed with `API_PORT`. If the default Compose subnet overlaps a local network, set `COMPOSE_SUBNET` to an unused private subnet before starting the stack.

The generated `.env` holds the database password and server-side credentials. Keep it out of version control and use its `ADMIN_TOKEN` for the Audit Console. Keep `POSTGRES_PASSWORD` URL-safe because Compose inserts it in the API's connection URL. To enable Gemini, set `AGENTPAY_LLM_PROVIDER=gemini` and `GEMINI_API_KEY` in `.env`. Set `GEMINI_MODEL`, `GEMINI_FALLBACK_MODEL` and `GEMINI_TIMEOUT_SECONDS` there as needed, then run `docker compose up -d --wait` to apply the changes.

### Verify the running stack

Use a disposable demo database for I1. The test resets demo data, completes a purchase through nginx and verifies the audit trace and replay. With the backend test dependencies installed, run from `Sanduni/` in a POSIX shell.

```sh
(
  export AGENTPAY_E2E_URL=http://localhost:8080
  export AGENTPAY_E2E_ADMIN_TOKEN="$(sed -n 's/^ADMIN_TOKEN=//p' .env)"
  cd backend && python -m pytest tests/test_end_to_end.py -v
)
docker compose exec db psql -U agentpay -d agentpay -c '\dt'
```

Use the configured web port in `AGENTPAY_E2E_URL` if it differs. The token command reads the value from the generated file without displaying it.

### Back up or reset PostgreSQL

The named volume preserves records across restarts and `docker compose down`. The API creates missing tables and seeds demo data on startup. To save a backup while the stack is running, run:

```sh
docker compose exec db pg_dump -U agentpay -d agentpay -Fc -f /tmp/agentpay-backup.dump
docker compose cp db:/tmp/agentpay-backup.dump ./agentpay-backup.dump
docker compose exec db rm /tmp/agentpay-backup.dump
```

Keep the dump outside version control. To start with a fresh demo database, back up anything you want to keep, run `docker compose down --volumes` to delete the PostgreSQL volume, then run `docker compose up -d --build --wait`. If you have a PostgreSQL volume from an earlier setup, retain its current password in `.env` until you rotate the database role password or restore a backup into a fresh database. Changing `POSTGRES_PASSWORD` alone only configures new volumes.

### Moving to Choreo

Build the backend and frontend images separately and connect FastAPI to a managed PostgreSQL instance using `DATABASE_URL`. Supply all credentials through Choreo configuration. Preserve the single origin by routing `/api` to FastAPI at ingress or adapting the nginx upstream and DNS resolver to the platform. The hosting target and deployment remain pending under D1.

## Testing

The [test plan and report](docs/TEST_REPORT.md) lists every test case, the requirements they cover and the latest results.

Use Python 3.12 and Node.js 22. From `Sanduni`, activate the backend virtual environment (or use an installed Python with the backend requirements), then run:

```powershell
cd backend
python -m pip install -r requirements.txt
python -m pytest
cd ..\frontend
npm ci
npm test
npm run build
cd ..\e2e
npm ci
npx playwright install chromium
npm test
```

The backend tests check the 30 approved routes, the complete checkout workflow, concurrent retries, changed terms, UTC daily limits, migration of existing accounts, audit redaction and health timeouts. The frontend tests exercise workspace navigation and trace propagation through Shopper and Wallet. The Shopper tests cover the Assistant (understood request, offer selection, stock and budget checks, clarification, no-match and error messages, the hand-off to the Wallet) and the Activity view (rejected, pending, completed and no-match outcomes, and past requests kept for the browser session).

The Chromium E2E suite starts its own backend and Vite server, uses a fresh temporary SQLite database with fake credentials, and resets the demo before each test. It covers purchase, rejection, scenarios, idempotency, the responsive UI and accessibility in both themes. Gemini, WSO2 and the real private configuration are unnecessary. On Linux, run `npx playwright install --with-deps chromium` if Chromium's system dependencies are missing. Use `npm run test:headed` to watch the suite and `npm run report` to review failures.

The test servers normally use ports 8000 and 5173. If another app is using those ports, set `E2E_API_PORT` and `E2E_WEB_PORT` to free ports before running the tests. For example, in PowerShell:

```powershell
$env:E2E_API_PORT = '18000'
$env:E2E_WEB_PORT = '15173'
npm test
```

On Linux, use `E2E_API_PORT=18000 E2E_WEB_PORT=15173 npm test`. Set `E2E_PYTHON` to the backend virtual environment's Python executable if it is not already on PATH. The suite only reuses servers started by its own launcher.

GitHub Actions runs the backend and frontend tests, production frontend build, Playwright suite and Docker image builds on each pull request targeting `main` and each push to `main`. The E2E job publishes failure reports and traces for seven days.

### Code quality checks

From `Sanduni/backend` with the backend Python environment active:

```sh
python -m pip install -r requirements-dev.txt
ruff check app
ruff format --check app
```

From `Sanduni/frontend`:

```sh
npm ci
npm ci --prefix linting
npm run format:check
npm run lint
```

CI runs the same checks in its `lint` job. Prettier and ESLint skip `*.test.tsx` and `test-setup.ts`.

## Current limits

- Checkout JWT and mandate signatures use HMAC demo keys.
- The target and deadline for deployment, including any Choreo requirement, remain deferred.
- Git authorship evidence must come from each member's own subsequent commits or pull requests.

See [WORK_DISTRIBUTION.md](WORK_DISTRIBUTION.md) for ownership and evidence mapping.
