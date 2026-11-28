# Frontend

Verified source: `agentpay-nexus/frontend/src/App.tsx`, `api.ts`, `styles.css`, `main.tsx` and `App.test.tsx`.

| View | Current interaction and data |
|---|---|
| Shopper | Query/budget form creates a session, retrieves products using `max_price`, shows trace/progress, creates a one-item cart and checkout, then opens Wallet. The UI does not send the query text as the product `q` filter. |
| Secure Wallet | Loads reviewable checkouts and mandate list; approve/reject calls; approval uses fixed `credential-demo`; Inspector displays signer/key references. |
| Merchant | Read-only inventory table, checkout/order metrics, retrieves transactions, offers completion after an approved payment. No product editing, restock or reservation UI/API integration. |
| Mock Bank | Displays first demo account, pending PaymentMandates, one editable idempotency key, transactions/receipt references and ledger count; approved payment opens Merchant. |
| Audit Console | Component-filtered event table and health display; scenario A–F and reset buttons use the hardcoded demo admin token. |

App, Shopper, Wallet, Merchant, Bank and Audit are function components in one file, with Status, ErrorBox, Metric and Empty helpers. Each view uses React local state and effects/callbacks to load data. Changing the active workspace unmounts the previous view, losing its local state. There is no persistent client session, auth provider, router, polling subscription, SSE or WebSocket implementation.

`API_BASE` is build-time `VITE_API_URL` or `http://localhost:8000/api`. The fetch wrapper sends JSON headers, parses JSON responses and throws `detail` or an HTTP-status error. Browser errors appear in an alert. Types cover Product, Checkout, Mandate, Payment and AuditEvent; several data loads use `any[]`. Currency formatting is hardcoded USD.

The CSS uses a dark/orange design, Inter from Google Fonts, cards, tab buttons, status chips, responsive grids and breakpoints at 1050/720px. CSS is handwritten; Tailwind is a proposal choice, not an installed dependency. Keyboard labels/buttons exist, but accessibility conformance has not been audited.

`package.json` requests `latest` versions; `package-lock.json` records resolved versions. See [dependency snapshot](../evidence/dependency-versions.json). The shell test asserts that all five workspace buttons render. It does not test the end-to-end purchase or every screen.

## Design history

Earlier Google Stitch/HTML material had 11 screens. Later historical Figma inspection described 15 main screens, 37 active screens including overlays/result states, and 99 total top-level frames including legacy/component material. These are dated source claims, not a fresh live Figma inventory. The implemented application has five workspace views. Two-factor authentication, login and many Merchant/editor/reservation interactions shown in design materials are not current backend features.

Historical Figma file: `7RBC36fH0yvrNkzyW6HbOQ` (AgentPay Nexus). The archive retains specific frame references and instructional history. Obtain a `.fig` export and current screenshots/prototype recording to preserve current editable design state independently of the service.
