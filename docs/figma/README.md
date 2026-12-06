# Figma UI designs

Design reference for the AgentPay Nexus web app. Each component owner builds their screens in `Sanduni/frontend/src/<module>/` against the screens below.

- **Figma file:** [AgentPay Nexus UI](https://www.figma.com/design/5tiK6ERwcbMDMaKj5yEwr7/) (pages: *Screens — Dark*, *Screens — Light*, *Components & tokens*)
- **Exports:** `screens/`, dark theme, 1440 px wide, exported from the Figma file on 2026-12-06.

## Screens and owners

| # | Screen | Owner | Frontend folder | Export |
|---|---|---|---|---|
| 00 | Choose demo identity | Shared (demo only) | `src/App.tsx` | [00](screens/00_choose_demo_identity.png) |
| 01 | Shopping assistant | Hirun Jayalath | `src/shopper/` | [01](screens/01_shopping_assistant.png) |
| 01b | Shopping assistant · suggestions & quantity | Hirun Jayalath | `src/shopper/` | [01b](screens/01b_shopping_assistant_suggestions.png) |
| 02 | Shopping activity | Hirun Jayalath | `src/shopper/` | [02](screens/02_shopping_activity.png) |
| 03 | Wallet · Review & approve | Thejaka Seneviratne | `src/wallet/` | [03](screens/03_wallet_review_and_approve.png) |
| 04 | Wallet · Mandate vault | Thejaka Seneviratne | `src/wallet/` | [04](screens/04_wallet_mandate_vault.png) |
| 05 | Merchant · Storefront | Dahamsa | `src/merchant/` | [05](screens/05_merchant_storefront.png) |
| 06 | Merchant · Inventory & orders | Dahamsa | `src/merchant/` | [06](screens/06_merchant_inventory_and_orders.png) |
| 07 | Bank · Account & receipts | Sathira Kamburawala | `src/bank/` | [07](screens/07_bank_account_and_receipts.png) |
| 08 | Bank · Authorization & ledger | Sathira Kamburawala | `src/bank/` | [08](screens/08_bank_authorization_and_ledger.png) |
| 09 | Audit · Transaction trace | Sanduni Udeshika | `src/audit/` | [09](screens/09_audit_transaction_trace.png) |
| 10 | Audit · Health & rejections | Sanduni Udeshika | `src/audit/` | [10](screens/10_audit_health_and_rejections.png) |
| 11 | Admin · Demo controls | Sanduni Udeshika (demo only) | `src/audit/` | [11](screens/11_admin_demo_controls.png) |

## How to use these designs

- Match the layout, wording and states of your screens. Reuse the shared colour tokens in `Sanduni/frontend/src/styles.css`.
- Use only data the API provides. If a screen shows something the API does not return, follow [`docs/API_CONTRACTS.md`](../API_CONTRACTS.md) and the UML in [`docs/uml/`](../uml/). The contract and UML take priority over the design.
- Screens 00 and 11 are demo controls, not part of the AP2 payment flow.
- Some Shopping Agent details in 01b (follow-up refinements such as "Cheaper", and suggestions when nothing matches) are proposed features that are not in the current API.
- When the Figma file changes, export the changed screen again (dark page, 1440 px wide) and replace its file in `screens/`.
