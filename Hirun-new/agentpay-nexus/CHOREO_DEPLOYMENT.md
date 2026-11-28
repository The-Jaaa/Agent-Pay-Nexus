# Deploying AgentPay Nexus on Choreo

AgentPay Nexus deploys to Choreo (by WSO2) as **one project with two components and a managed database**:

```
Choreo project "AgentPay Nexus"
├── agentpay-api   Service component (Dockerfile)   backend/   → port 8000, endpoint base path /api
├── agentpay-web   Web Application (Dockerfile)      frontend/  → port 8080, managed sign-in
└── PostgreSQL     Choreo-managed database (Resources → Databases)
```

The browser talks only to the web app. The web app calls the API through Choreo's same-origin
`/choreo-apis/...` path, so the user's managed-sign-in session is sent automatically and no CORS setup is needed.

> Source for every Choreo rule below: Choreo developer docs (`wso2/docs-choreo-dev`): *Manage component
> source configurations*, *Use a connection in your web application*, *Secure web applications with managed
> authentication*, *Set up health checks*, *Manage configurations and secrets*, *Choreo-managed PostgreSQL*.

---

## What is already prepared in the code

| Choreo requirement | Where it's handled |
|---|---|
| `component.yaml` (schema 1.2) declaring the endpoint and a config form | `backend/.choreo/component.yaml` |
| API definition for the managed API | `backend/openapi.yaml` (OpenAPI 3.0, paths relative to `/api`; regenerate with `python -m app.openapi_export`) |
| Numeric non-root `USER` between 10000–20000, or the build fails | both Dockerfiles use `USER 10014` |
| Read-only filesystem except `/tmp` | API writes nothing outside `/tmp`; web uses `nginx-unprivileged` (pid/temp in `/tmp`) |
| Liveness / readiness probes | `GET /healthz` (process up) and `GET /readyz` (database answers) on port 8000 |
| PostgreSQL URL as Choreo gives it (`postgres://…?sslmode=require`) | `backend/app/database.py` converts it to the right driver form |
| SPA runtime config via a file mount (`window.configs`) | `frontend/public/config.js` + `<script src="/config.js">` in `index.html` |
| Managed sign-in (`/auth/login`, `/auth/userinfo`, `/auth/logout`) | `frontend/src/api.ts` (`auth`) + sign-in screen in `App.tsx`, on when `managedAuth: true` |
| Secrets not hard-coded | API reads `DATABASE_URL`, `ADMIN_TOKEN`, `AUDIT_TOKEN`, signing secrets from the config form; logs a warning if a demo default is used when `APP_ENV` isn't `local` |

**Repository layout tip:** give Choreo a clean component directory, e.g. move the app to
`Hirun-new/agentpay-nexus/backend` and `Hirun-new/agentpay-nexus/frontend` (already done). Avoid folder names with spaces
(such as `sathira vikasitha/`) in the component path.

---

## Step 1: Create the database
1. Choreo Console → **Resources → Databases → Create → PostgreSQL**. Pick a cloud provider, a region near you and the smallest plan.
2. When it's ready, open its **Overview** and copy the connection details. Build the URL:
   `postgres://<user>:<password>@<host>:<port>/<database>?sslmode=require`
3. Keep this URL for Step 2. (Databases accept internet traffic by default; you can restrict IPs under **Advanced Settings**.)

## Step 2: Deploy the API (`agentpay-api`)
1. **Create → Service**, connect your GitHub repository and branch.
2. **Component directory:** `Hirun-new/agentpay-nexus/backend` · **Build preset:** *Dockerfile* · **Dockerfile path:** `Dockerfile` · **Docker context:** the same directory.
   Choreo reads `.choreo/component.yaml` from the Docker context, so it picks up the endpoint (`/api`, port 8000, REST, `openapi.yaml`).
3. **Build.** The Dockerfile scan (non-root user) passes because of `USER 10014`. If the Trivy scan reports a *critical* vulnerability in the base image, change `FROM python:3.12-slim` to the latest patch tag and rebuild.
4. **Deploy → Configure.** Fill in the config form. Generate each secret with
   `python -c "import secrets; print(secrets.token_urlsafe(32))"`:
   | Field | Value |
   |---|---|
   | `DATABASE_URL` | the URL from Step 1 |
   | `ADMIN_TOKEN` | a new random value |
   | `AUDIT_TOKEN` | a new random value |
   | `MERCHANT_SIGNING_SECRET` | a new random value |
   | `TRUSTED_SURFACE_SIGNING_SECRET` | a new random value |
   | `TRUSTED_SURFACE_KEY_ID` | e.g. `trusted-surface-dev-key` |
   | `APP_ENV` | `choreo-dev` |
   | `CORS_ORIGINS` | leave empty (not needed with `/choreo-apis`) |
   | `AGENT_LLM` | optional: `anthropic` to let Claude read shopping requests (leave empty for the rules) |
   | `AGENT_LLM_MODEL` | optional: default `claude-opus-5-5` |
   | `ANTHROPIC_API_KEY` | optional secret: only needed with `AGENT_LLM=anthropic` |
5. **DevOps → Health Checks → + Create.**
   - Liveness: HTTP GET, port `8000`, path `/healthz`.
   - Readiness: HTTP GET, port `8000`, path `/readyz`.
6. **Deploy.** Then check **DevOps → Runtime**: the container should be running. The logs should show *no* "is not set … demo value" warnings.
7. Quick test in **Test → Console**: `GET /health` should list all five components as `healthy`.

## Step 3: Deploy the web app (`agentpay-web`)
1. **Create → Web Application**, same repository.
2. **Component directory:** `Hirun-new/agentpay-nexus/frontend` · **Build preset:** *Dockerfile* · **Port:** `8080`.
   (Docker is recommended because the served path is known: `/usr/share/nginx/html`. The *React* preset also works: build command `npm run build`, output directory `dist`, Node `22`, with the same `config.js` mount at that preset's web root.)
3. Keep **Managed authentication** on (the default).
4. **Dependencies → Connections → + Create:** select the `agentpay-api` service. The inline guide shows the connection's service URL. For a web app with managed sign-in you use its **relative** form: `/choreo-apis/<org>/<project>/<component>/<version>` (copy the exact suffix shown).
5. **Deploy → Configure → File Mount → + Add a File Mount:**
   - **Mount path:** `/usr/share/nginx/html/config.js`
   - **Content:**
     ```js
     window.configs = {
       apiUrl: "/choreo-apis/<org>/<project>/agentpay-api/v1",   // from step 4
       managedAuth: true,
       auditToken: "<AUDIT_TOKEN from Step 2>",
       adminToken: "<ADMIN_TOKEN from Step 2>",
     };
     ```
   Everything in this file is visible in the browser. The two tokens are acceptable only because this is a mock-data demo; see "Limits" below.
6. **Deploy**, then open the web app URL.

## Step 4: Check it works
1. Open the web app. You should see **Sign in to AgentPay Nexus**. Sign in (Choreo's built-in identity provider, or the IdP you configured).
2. Choose **Shopper** and ask for "wireless noise-cancelling headphones". Click **Review & pay in Secure Wallet**, **Approve**, then **Pay**.
3. Open **Audit → Transaction trace**. You should see the whole purchase (about 10 events) under one trace.
4. Open **Audit → Health & rejections**. All five components should be healthy, with latency shown.
5. **Administration → Demo controls → Scenario B** then buy again. The bank should decline, and the rejection should appear in the log.

## Step 5: Promote to production
Choreo deploys to **Development** first. Use **Promote** to move the same build to **Production**. Set **separate** secrets and a separate database URL there, and a production `config.js` mount.

---

## Docker Compose fallback (NFR-07)
Same images, same rules (read-only, non-root), with PostgreSQL:
```bash
docker compose up --build
```
Then open http://localhost:5173 (the API is on http://localhost:8000, and its health checks are at `/healthz` and `/readyz`).

## Troubleshooting
| Symptom | Likely cause / fix |
|---|---|
| Build fails at the Dockerfile scan | `USER` must be a number between 10000 and 20000 (it is 10014 in both images). |
| Build fails at the Trivy scan | Critical CVE in the base image. Update the `FROM` tag and rebuild. |
| `/readyz` returns 503 | Wrong `DATABASE_URL`, missing `?sslmode=require`, or the database's IP allowlist blocks Choreo. |
| Data disappears after a restart | `DATABASE_URL` isn't set, so the API fell back to SQLite in `/tmp`. Set the PostgreSQL URL. |
| Web app shows "Sign in" again and again | Managed-auth session expired, or the API returns 401. Check the connection and that `managedAuth: true` is set. |
| Activity says "Refreshing every 3 s" instead of "Live" | The gateway buffers or doesn't allow streaming responses (`/shopping/sessions/{id}/events`). The page still works by refreshing every 3 s. |
| Browser console shows CORS errors | `apiUrl` is an absolute cross-origin URL. Use the relative `/choreo-apis/...` path, or set `CORS_ORIGINS` on the API. |
| Audit pages say "Audit-search role required" | `auditToken` in `config.js` doesn't match the API's `AUDIT_TOKEN`. |
| Admin buttons fail with 403 | `adminToken` in `config.js` doesn't match the API's `ADMIN_TOKEN`. |

## Verified vs. not verified
**Verified in a local container runtime (this session):**
- Both images build and run as UID 10014 with a read-only root filesystem and only `/tmp` writable.
- `/healthz` and `/readyz` respond.
- The full purchase and the declined-payment scenario work in a browser through the nginx web container and the API container on **PostgreSQL 17**.
- The mounted `config.js` is served with `no-store`.
- `openapi.yaml` validates as OpenAPI 3.0.
- The managed sign-in screen and the runtime-config handling are covered by frontend tests.

**Not verified (needs your Choreo account):**
- An actual Choreo build and deploy, including the Trivy result.
- Managed sign-in with real cookies.
- That the Choreo gateway forwards the custom `X-Admin-Token` / `X-Audit-Token` headers.
- The exact `/choreo-apis/...` path for your organisation.

## Limits (be ready to explain in the viva)
- The admin and audit tokens reach the browser through `config.js`. That's fine for a mock-data demo but not for production. A production design would map Choreo/IdP user roles (managed sign-in or Asgardeo groups) to permissions on the API, instead of shared tokens.
- HMAC demo signing keys stand in for real AP2 key custody (still a team/WSO2 decision).
- The API is one service with five logical modules, not five separately deployed microservices.
