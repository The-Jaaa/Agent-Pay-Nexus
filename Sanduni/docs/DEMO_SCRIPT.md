# WSO2 and AgentPay demo

21 December 2026 · 16 GB Windows PC

## A. Before the demo

### The day before

- Leave Docker Desktop and the PC running. In PowerShell, check that the `amp-local` k3d containers are up and that the Agent Manager pods are running or have completed successfully.

  ```powershell
  docker ps --filter name=k3d-amp-local
  kubectl --context k3d-amp-local get pods -A
  ```

  If the local `kubectl` context is unavailable, run `docker exec k3d-amp-local-server-0 kubectl get pods -A`.

- After any restart, run the four WSO2 checks before the demo.

- Open the console in a separate Chrome profile and force IPv4 for the local Agent Manager hostnames.

  ```powershell
  & "$env:ProgramFiles\Google\Chrome\Application\chrome.exe" `
    "--user-data-dir=$env:LOCALAPPDATA\AgentPayDemoChrome" `
    '--host-resolver-rules=MAP *.localhost 127.0.0.1' `
    'http://console.amp.localhost:8080'
  ```

- Off-screen, sign in and go to **Organization → LLM Service Providers → gemini**. Check that the upstream credential is configured. If it was lost, open the provider's connection settings, re-enter the upstream Gemini key privately, and save. Close the credential settings before sharing the screen.
- From the repository's `Sanduni` directory, run `docker compose up -d --wait`. Keep `WEB_PORT=8090` and open [Shopper](http://localhost:8090). Complete one warm-up purchase so the first Gemini request happens before the talk. Verify the gateway label and that the purchase has an audit trace and an Agent Manager trace.

### 30 minutes before

- Recheck the pods, console, Shopper, and gateway label. Check mock headphone stock and wallet balance for the presentation purchase. Leave the correct Agent Manager trace time filter and provider Security tab ready.
- Reset to scenario A before the warm-up purchase. Open **Audit Console**, enter the private demo administrator token off-screen, select **Open audit console → Demo controls → Reset demo data**. Equivalently, send `POST /api/admin/reset-all` with `X-Admin-Token: <admin-token>`. This clears earlier demo orders and audit events, records a new reset event, and re-seeds the full catalogue. Confirm scenario A is active with a $500 wallet balance, $250 per-payment limit, $500 daily limit and 12 Sony units. Return to Shopper and complete the warm-up purchase.
- If the internet fails before the demo, unset `AGENTPAY_LLM_PROVIDER` in the private Compose configuration. From `Sanduni`, clear any PowerShell override and recreate the API through Compose. Keep any private settings off-screen.

  ```powershell
  Remove-Item Env:AGENTPAY_LLM_PROVIDER -ErrorAction SilentlyContinue
  docker compose up -d --wait api
  ```

  Continue the purchase in rules-only mode. Use the most recent verified gateway trace for the observability walkthrough.

## B. Demo flow (about 10 minutes)

1. **Architecture, 1 minute.** Presenter: `____`\
   On one slide, trace the five components: Shopping Agent, Merchant, Secure Wallet, Mock Bank, and Audit. The Shopping Agent prepares the AP2 Checkout and Payment Mandates, the Wallet obtains shopper approval, the Merchant accepts the checkout, and the Bank handles payment authorization. The WSO2 AI Gateway sits on the outbound Gemini path. Agent Manager receives telemetry in the background.
2. **Shopper request, 1 minute.** Presenter: `____`\
   Enter “Find headphones under $150”. The offer cards now show local product photos and category labels where available, with neutral photo placeholders for the original Sony and JBL products. Select one Sony WH-CH720N at $128.00 from the seeded catalogue. Show **Read by Gemini via WSO2 AI Gateway** on the interpreted request.
3. **Purchase and audit, 3 minutes.** Presenter: `____`\
   Review the item, quantity, and total in Secure Wallet and approve. Show the Merchant order, Mock Bank debit, and the 10 events for the same purchase in the Audit Console.
4. **Agent Manager traces, 3 minutes.** Presenter: `____`\
   Open **Agents → agentpay-shopping-agent → Traces** and select the newest `create_session` trace. Expand `invoke_agent agentpay-shopping-agent` → `execute_tool interpret_request` → `chat gemini-3.5-flash-lite`. Show `agentpay.llm_route=gateway` and the input and output token counts under **Attributes**. Point out that **Input** and **Output** are empty by design to protect shopper content.
5. **Gateway protection, 2 minutes.** Presenter: `____`\
   Show **LLM Service Providers → gemini → Security** and the `X-API-Key` header. Explain that the wrong key produced HTTP 401 in testing. AgentPay records `gemini_gateway_denied` and falls back to local rules without retrying. Keep the working key in place.
6. **Optional AgentID authentication, 2 minutes.** Presenter: `____`\
   Run `scripts/agentid_demo.py` from `Sanduni/` in required mode. In PowerShell use `$env:CONNECT_HOST = '127.0.0.1'` followed by `python scripts/agentid_demo.py --env-file C:\wso2-check\amp.env`. Show the three result lines: 403 `agent_identity_required`, 403 `agent_identity_invalid` and 200 `auth=agentid`. The script displays statuses only.
7. **Optional if time allows.** Presenter: `____`\
   Show **Rate Limiting** and **Guardrails** as the next governance steps. Both are currently unconfigured in this demo.

## C. Likely questions

**Why local instead of Vercel or a cloud deployment?** WSO2 advised running this evaluation locally. Agent Manager is a Kubernetes platform, and this PC allocates about 10 GB to Docker. AgentPay keeps its service credentials and mock payment data on the PC. The local gateway uses its upstream credential for Gemini requests, which send the query and numeric budget. Docker Compose gives the team a path to a cloud VM later.

**What is the AI allowed to do?** It interprets the shopper's words into constrained search terms. The Wallet collects approval and the Merchant and Bank enforce checkout and payment. See [Agent boundary](AGENTIC_GOVERNANCE.md#2-agent-boundary).

**What if Gemini or the gateway fails?** The Shopping Agent uses deterministic rules and returns a fallback reason when a provider attempt fails. A gateway authorization refusal records `gemini_gateway_denied`. Transient provider errors can receive one retry within the shared deadline.

**What data reaches Agent Manager?** Operational metadata includes session and trace IDs, operation and model names, route, token counts, status or fallback codes, and timing. Spans omit shopper messages, model replies, credentials, and payment data.

**What remains open?** Gateway rate limits and guardrails, gateway protection for AgentPay's `/api`, and a production secret store. See [Section 6.4](AGENTIC_GOVERNANCE.md#64-not-yet-implemented).

## D. Recovery during the demo

| Symptom | Recovery |
| --- | --- |
| The provider lost its upstream key after a restart | Stop sharing the console, re-enter the upstream Gemini key in the provider connection settings, and send a fresh Shopper request. Look for the gateway label when the connection is restored. Use rules-only mode if needed. |
| Chrome hangs on `*.localhost` | Reopen the dedicated demo Chrome profile using the IPv4 command in section A. |
| Port 8080 is busy | Agent Manager uses 8080. Set `WEB_PORT=8090` for AgentPay, run `docker compose up -d --wait` from `Sanduni`, and open [Shopper](http://localhost:8090). |
| No traces appear | In the private `.env`, check that `AMP_OTEL_ENDPOINT` and `AMP_AGENT_API_KEY` are set and that `AMP_AGENT_NAME` matches the selected agent. Confirm `WSO2_GATEWAY_HOST` matches the OTLP hostname. If a setting was corrected, run `docker compose up -d --wait api` from `Sanduni`. Send another request, wait one minute, refresh **Traces**, and select **Last 1 hour**. |
| After a Docker/PC restart, `k3d-amp-local-server-0` keeps restarting (log: `failed to find interface with specified node ip`) | The server and load balancer swapped IP addresses. Run these commands in PowerShell one at a time:<br>`docker stop k3d-amp-local-server-0`<br>`docker stop k3d-amp-local-serverlb`<br>`docker network disconnect k3d-amp-local k3d-amp-local-server-0`<br>`docker network disconnect k3d-amp-local k3d-amp-local-serverlb`<br>`docker network connect --ip 172.18.0.3 k3d-amp-local k3d-amp-local-server-0`<br>`docker network connect --ip 172.18.0.2 k3d-amp-local k3d-amp-local-serverlb`<br>`docker start k3d-amp-local-server-0`<br>Wait one minute.<br>`docker start k3d-amp-local-serverlb`<br>On this PC, `172.18.0.3` is the original server address (from the server log line `Resetting endpoints for master service`). Both addresses are now pinned. |
| Traces return 503; `opentelemetry-collector` or `prometheus-operator` in `CrashLoopBackOff` | The liveness probes time out under load. Patch container 0 in both deployments in namespace `openchoreo-observability-plane`, preserving the existing probe paths and resource requests.<br>**Liveness:** `initialDelaySeconds=60`, `timeoutSeconds=5`, `periodSeconds=20`, `failureThreshold=6`.<br>**Readiness:** `initialDelaySeconds=20`, `timeoutSeconds=5`, `periodSeconds=10`, `failureThreshold=6`.<br>**Limits:** collector CPU `500m`, memory `400Mi`; operator CPU `200m`, memory `128Mi`.<br>These patches are stored in the local cluster, outside the repository, and are lost on reinstall. |

## E. Screenshots to capture

Save approved screenshots in `docs/images/wso2/` from `Sanduni`. Before sharing one, confirm it excludes credentials, client and agent IDs, and private configuration values.

| File | Capture |
| --- | --- |
| `traces-list.png` | The Shopping Agent trace list |
| `trace-tree.png` | The session span tree with agent, tool, and LLM |
| `llm-attributes.png` | The route and token attributes |
| `provider-security.png` | The provider Security tab showing the key header name |
