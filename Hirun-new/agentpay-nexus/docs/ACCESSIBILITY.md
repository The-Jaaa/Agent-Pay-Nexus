# Accessibility check (NFR-08)

**Requirement (proposal, Appendix C):** the human-present flow shall clearly show item, merchant, price, expiry, constraints and decision status, with keyboard-accessible controls and readable errors.

**Result on 2026-11-29 for the Shopping Agent screens: PASS.**
- **axe-core check:** 0 violations of WCAG 2.0/2.1/2.2 A and AA, or of axe best practices. That covers 8 screen states: the Assistant in 3 states and Activity, each in the dark and light themes.
- **Keyboard-only purchase:** works from start to finish, with a visible focus indicator at every step.

## How it was checked
**The script:** `frontend/scripts/a11y-check.cjs`. It needs the API (port 8000) and the web app (port 5173) running, plus Playwright with Chromium. Run it from `frontend/` with `node scripts/a11y-check.cjs`. It prints each result and PASS or FAIL, and exits with code 1 on FAIL.

**Check 1: automated (axe-core 4.14).** It ran on:
- the Assistant, empty;
- the Assistant with results and a "cheaper" follow-up;
- the Assistant with a closest-match suggestion and an unclear request;
- Activity.

Each was checked in the dark and light themes.

**Check 2: keyboard only.** Using only the keyboard:
1. choose Shopper;
2. **Skip to main content**;
3. type a request and press Enter;
4. press the "Cheaper" chip;
5. pick an offer with Space;
6. **Review & pay**;
7. in the Wallet, **Approve**, then **Pay**;
8. open Activity.

At each step the script checks that the focused element shows a focus outline or ring.

## What the first check found, and the fixes
| Problem (axe rule) | Where | Fix |
|---|---|---|
| **Text contrast too low** (`color-contrast`, serious): 9–26 elements per screen | Small muted grey labels in both themes (4.1–4.3:1 dark, 3.2–3.8:1 light). In the light theme also the green, blue, amber and red status text, orange text, and white text on the orange button (2.7:1). | Theme colours in `styles.css`, all now at least 4.5:1. Muted grey: dark `#858da0`, light `#5d6577`. Light status colours darkened. A new `--accent-ink` (`#a34a00` in light) for orange **text**, while orange **backgrounds** stay WSO2 `#FF7300`. Dark text on orange buttons (7:1). |
| **Heading levels skipped** (`heading-order`) | Offer names and timeline steps were `h4` right after the page `h1` or a card `h2` | Offers and steps are `h3`. The chat has a heading only screen readers see: "Conversation with the shopping agent" (`h2`). |
| **Two unlabelled side panels** (`landmark-unique`) | The sidebar and the checkout summary are both `<aside>` | Labelled "Sidebar" and "Checkout summary" |
| **Content outside landmarks** (`region`) | The top bar (breadcrumb, mock-data pill, identity) | The top bar is now a `<header>` |

**Found in the keyboard and manual checks (axe can't see these):**
- **No visible focus in the message box or budget box:** both had `outline: none`. The message area now shows an orange ring while you type.
- **19 Tab presses to reach the message box** past the sidebar. A **"Skip to main content"** link now appears on the first Tab (WCAG 2.4.1); after it, it's 5 Tabs.
- **New agent replies weren't announced to screen readers.** The chat is now `role="log"` with `aria-live="polite"`, so each reply is read out. The Activity timeline was already `aria-live`.

## What already met NFR-08
- **The purchase details are clear:**
  - the Assistant shows item, merchant, price, quantity, budget and stock;
  - the Wallet review shows the exact item, merchant, total, expiry, constraints and the security checks;
  - status badges are always text ("Awaiting Wallet", "Declined"), not colour only.
- **Readable errors:**
  - an unclear request gets the agent message *"Please describe the product you want (for example: 'wireless headphones')."*;
  - when nothing fits, the reply explains why, with the closest match and the budget it needs;
  - a declined payment shows the reason ("insufficient funds") in the timeline;
  - other errors appear as pop-up messages in a live region.
- **Proper controls:** every control is a real `button`, `input` or `textarea`, with a label (`aria-label` or a `<label>`). Offers are toggle buttons with `aria-pressed`.

## Changes outside the Shopping Agent pages
The theme colours (`styles.css`) and the app shell (`App.tsx`: skip link, `<header>` top bar, sidebar label) are shared by every page. So the contrast fixes and the skip link also help the Wallet, Merchant, Bank and Audit pages. Their code and behaviour are unchanged.

## Limits
- Automated tools find about half of all accessibility problems. This check adds a keyboard run, but **not a test with a real screen reader** (NVDA, VoiceOver) or with users.
- The layout is built for laptop screens and is not optimised for phones (not part of NFR-08).
- Only the Shopping Agent screens were checked in full. The other members' pages benefit from the shared fixes but weren't audited state by state.
