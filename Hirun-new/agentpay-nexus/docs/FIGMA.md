# Figma: AgentPay Nexus v2 UI

File: https://www.figma.com/design/5tiK6ERwcbMDMaKj5yEwr7

The design matches the new React UI in `frontend/`.

- **Tokens:** Dark and Light colour collections with the same variable names. The accent is the WSO2 orange `#FF7300`.
- **Components:** sidebar, top bar, buttons, badges, stat cards, checklists, key/value rows and icons.
- **Pages "Screens — Dark" and "Screens — Light":** the same 13 screens in each theme.

| # | Screen | Module |
|---|---|---|
| 00 | Choose demo identity | Shared |
| 01 | Shopping assistant: search, the "Read by AI" badge, a "Cheaper" follow-up, follow-up chips | Shopping Agent |
| 01b | Shopping assistant: suggestions and quantity ("not sold" examples, closest match with "Search again with a $198 budget", quantity 2, "Rules · AI timed out") | Shopping Agent |
| 02 | Shopping activity: live progress (Live badge), "Search refined" step, "Read by AI (Claude)", price-limit and order/quantity tiles | Shopping Agent |
| 03 | Review & approve | Secure Wallet |
| 04 | Mandate vault | Secure Wallet |
| 05 | Storefront | Merchant |
| 06 | Inventory & orders | Merchant |
| 07 | Account & receipts | Mock Bank |
| 08 | Authorization & ledger | Mock Bank |
| 09 | Transaction trace | Audit |
| 10 | Health & rejections | Audit |
| 11 | Demo controls | Administration |

The Shopping Agent screens (01, 01b, 02) were updated on 2026-11-29 to match the merged Shopping Agent work: request understanding, follow-ups, suggestions, live progress and AI reading. The light screens are copies of the dark screens with every colour bound to the matching Light token.

The original team Figma file, which was the input for this redesign, is still the reference for screens 13–15 (profile, wallet settings, merchant settings). They are not built because there is no backend for them yet.
