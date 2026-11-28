# Old UI vs new UI

The screenshots are in `screenshots/before-after/`, with the old app on the left and the new app on the right. Both show the same purchase: "wireless noise cancelling headphones", budget $150.

The old app is the original version in `Hirun Jayalath/agentpay-nexus`. Its full screenshots are in `screenshots/before-after/old-app/`. More screenshots of the new app are in `screenshots/app/`; the `light-*` screenshots show the light theme.

| Comparison | File |
|---|---|
| Shopper / Shopping assistant | `screenshots/before-after/1-shopper.png` |
| Secure Wallet review | `screenshots/before-after/2-wallet.png` |
| Mock Bank | `screenshots/before-after/3-bank.png` |
| Audit | `screenshots/before-after/4-audit.png` |
| Merchant | `screenshots/before-after/5-merchant.png` |

## Colours
- **Same:** a dark navy background and the WSO2 orange `#FF7300`, which is the official WSO2 brand colour. Choreo Labs had not published new brand colours by 2026-11-28.
- **Changed:** the old app mixed orange with blue accents. The new app uses only orange.
- **New:** a light theme, with a sun/moon switch in the top bar. The choice is remembered, and the first visit follows the OS setting.

## Usability
| Old app | New app |
|---|---|
| The typed request was ignored, so the keyboard came first for a headphones search. | The request is read and the results are ranked. The best match is marked. |
| No clear next step. The user had to find the next tab, and the bank step needed a manual "Run deterministic checks". | Each step leads to the next: Assistant → Review & pay → Approve → Pay → Order. The Wallet submits the payment to the bank. |
| The Wallet review showed "Merchant: Merchant-signed Checkout JWT", with no product name or quantity. | The exact item, quantity, unit price, merchant, total and expiry, four security checks, and a 5-step progress bar. |
| No progress indicator. | Wallet progress steps and a Shopping Agent activity timeline. |
| 5 tabs, with audit, health and admin controls on one page. | A labelled sidebar grouped by module, with 11 focused pages and a demo-identity start screen. |
| Technical terms shown everywhere. | Plain wording by default. A "Technical details" switch shows the IDs and hashes. |
| Letter placeholders ("KE", "JB") instead of product images. | Product photos. |
| No feedback after actions. | Short pop-up messages, a count of approvals waiting, and a countdown for the price hold. |

## Known limits of the new UI
- The demo-identity screen stands in for real login and roles.
- Designed for laptop screens. Not tuned for phones.
- Accessibility is partial: labels and keyboard-usable controls, but no full accessibility audit.
- Not tested with real users yet.
- All products, the merchant, the bank, the money and the signatures are mock data. Only 3 demo products are seeded.
