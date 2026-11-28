# Figma: AgentPay Nexus v2 UI

File: https://www.figma.com/design/5tiK6ERwcbMDMaKj5yEwr7

The design matches the new React UI in `frontend/`.

- **Tokens:** Dark and Light colour collections with the same variable names. The accent is the WSO2 orange `#FF7300`.
- **Components:** sidebar, top bar, buttons, badges, stat cards, checklists, key/value rows and icons.
- **Pages "Screens — Dark" and "Screens — Light":** the same 12 screens in each theme.

| # | Screen | Module |
|---|---|---|
| 00 | Choose demo identity | Shared |
| 01 | Shopping assistant | Shopping Agent |
| 02 | Shopping activity | Shopping Agent |
| 03 | Review & approve | Secure Wallet |
| 04 | Mandate vault | Secure Wallet |
| 05 | Storefront | Merchant |
| 06 | Inventory & orders | Merchant |
| 07 | Account & receipts | Mock Bank |
| 08 | Authorization & ledger | Mock Bank |
| 09 | Transaction trace | Audit |
| 10 | Health & rejections | Audit |
| 11 | Demo controls | Administration |

The light screens are copies of the dark screens with every colour bound to the matching Light token.

The original team Figma file, which was the input for this redesign, is still the reference for screens 13–15 (profile, wallet settings, merchant settings). They are not built because there is no backend for them yet.
