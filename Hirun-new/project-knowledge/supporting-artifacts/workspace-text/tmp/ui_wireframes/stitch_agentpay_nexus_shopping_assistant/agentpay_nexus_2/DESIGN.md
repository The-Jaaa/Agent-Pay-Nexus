---
name: AgentPay Nexus
colors:
  surface: '#0f131d'
  surface-dim: '#0f131d'
  surface-bright: '#353944'
  surface-container-lowest: '#0a0e18'
  surface-container-low: '#171b26'
  surface-container: '#1c1f2a'
  surface-container-high: '#262a35'
  surface-container-highest: '#313540'
  on-surface: '#dfe2f1'
  on-surface-variant: '#e1c0b0'
  inverse-surface: '#dfe2f1'
  inverse-on-surface: '#2c303b'
  outline: '#a88b7c'
  outline-variant: '#594236'
  surface-tint: '#ffb68f'
  primary: '#ffb68f'
  on-primary: '#542100'
  primary-container: '#ff7300'
  on-primary-container: '#5a2400'
  inverse-primary: '#9d4400'
  secondary: '#adc6ff'
  on-secondary: '#002e6a'
  secondary-container: '#0566d9'
  on-secondary-container: '#e6ecff'
  tertiary: '#4edea3'
  on-tertiary: '#003824'
  tertiary-container: '#00b37c'
  on-tertiary-container: '#003d28'
  error: '#ffb4ab'
  on-error: '#690005'
  error-container: '#93000a'
  on-error-container: '#ffdad6'
  primary-fixed: '#ffdbca'
  primary-fixed-dim: '#ffb68f'
  on-primary-fixed: '#331100'
  on-primary-fixed-variant: '#773200'
  secondary-fixed: '#d8e2ff'
  secondary-fixed-dim: '#adc6ff'
  on-secondary-fixed: '#001a42'
  on-secondary-fixed-variant: '#004395'
  tertiary-fixed: '#6ffbbe'
  tertiary-fixed-dim: '#4edea3'
  on-tertiary-fixed: '#002113'
  on-tertiary-fixed-variant: '#005236'
  background: '#0f131d'
  on-background: '#dfe2f1'
  surface-variant: '#313540'
typography:
  display-lg:
    fontFamily: Inter
    fontSize: 40px
    fontWeight: '600'
    lineHeight: 48px
    letterSpacing: -0.03em
  headline-lg:
    fontFamily: Inter
    fontSize: 28px
    fontWeight: '600'
    lineHeight: 36px
    letterSpacing: -0.02em
  headline-lg-mobile:
    fontFamily: Inter
    fontSize: 22px
    fontWeight: '600'
    lineHeight: 28px
    letterSpacing: -0.02em
  headline-md:
    fontFamily: Inter
    fontSize: 20px
    fontWeight: '600'
    lineHeight: 28px
    letterSpacing: -0.01em
  headline-sm:
    fontFamily: Inter
    fontSize: 16px
    fontWeight: '600'
    lineHeight: 24px
  body-lg:
    fontFamily: Inter
    fontSize: 16px
    fontWeight: '400'
    lineHeight: 24px
  body-md:
    fontFamily: Inter
    fontSize: 14px
    fontWeight: '400'
    lineHeight: 20px
  body-sm:
    fontFamily: Inter
    fontSize: 13px
    fontWeight: '400'
    lineHeight: 16px
  label-lg:
    fontFamily: Inter
    fontSize: 13px
    fontWeight: '600'
    lineHeight: 18px
    letterSpacing: 0.01em
  label-md:
    fontFamily: Inter
    fontSize: 12px
    fontWeight: '600'
    lineHeight: 16px
    letterSpacing: 0.02em
  label-sm:
    fontFamily: Inter
    fontSize: 12px
    fontWeight: '500'
    lineHeight: 14px
    letterSpacing: 0.04em
rounded:
  sm: 0.25rem
  DEFAULT: 0.5rem
  md: 0.75rem
  lg: 1rem
  xl: 1.5rem
  full: 9999px
spacing:
  gutter: 1.5rem
  gutter-mobile: 1rem
  margin: 2rem
  margin-mobile: 1rem
  space-xs: 0.25rem
  space-sm: 0.5rem
  space-md: 1rem
  space-lg: 1.5rem
  space-xl: 2.5rem
---

## Brand & Style

AgentPay Nexus is a web-based AP2 reference implementation for agent-assisted shopping and simulated payment approval. Its interfaces serve shoppers, wallet users, merchants, mock-bank operators, and authorized auditors or demo administrators. 

The visual style is a clean, readable, professional dark interface. Use orange for primary actions, blue for agent/protocol information, green for success, amber for waiting/expiry, and red for errors. Do not add decorative blockchain or crypto terminology.

### Guiding Principles
- **Human-first views:** Shoppers see products, budgets, merchants, totals and clear approval decisions. Raw proofs, public keys, signatures and traces belong in authorized inspector or records views.
- **Clear states:** Do not show a checkout as both awaiting approval and paid. Use consistent status labels and the same transaction examples across related screens.
- **Role boundaries:** The five-workspace switcher is for authorized demo testers. It does not grant permissions; restricted data and actions require role-based authorization. The AI model selector appears only in the Shopping Agent, and only configured/available integrations may be identified by name.

## Colors

The color system operates in a dedicated dark mode architecture, utilizing dark obsidian and charcoal slates to eliminate visual fatigue during data monitoring and protocol tracing.

### Core Swatches
- **Primary (`#FF7300`):** Brand orange reserved for high-impact action triggers, primary transactional confirmations, and the active state of the module role switcher.
- **Secondary (`#3B82F6`):** Agent intelligence blue applied to runtime protocol signals, autonomous shopping threads, and system orchestration nodes.
- **Tertiary / Success (`#10B981`):** Cryptographic verification green signifying matched mandate signatures, valid security gates, and positive ledger confirmations.
- **Surface & Base Foundations:** Deep Obsidian Slate (`#0B0F19`) acts as the canvas foundation. Component containers rest on Charcoal Slate (`#111827`), elevated with border delineations of Slate (`#1E293B`).
- **Semantic Accents:** Amber (`#F59E0B`) indicates dynamic locks, reservations, and verification timeouts. Crimson (`#EF4444`) isolates failed assertions, signature tampering, and mandate violations.
- **Single source of truth:** The YAML `colors` tokens above are authoritative. Do not introduce unrelated orange, pastel-blue or alternate dark-background palettes.

## Typography

Typography is standardized entirely on **Inter**, ensuring clinical readability across dense operational grids and rapid consumer checkout states. Serif accents or conflicting stylistic typefaces are strictly prohibited.

Use at least 14px for ordinary explanatory body text where practical. Reserve 12px for supportive microcopy, and avoid 10–11px labels for important information.

### Numerical and Protocol Display
All components displaying currency balances, hash fragments, cryptographic timestamps, and telemetry values must enforce `font-feature-settings: "tnum" 1, "cv05" 1` (tabular figures and distinct glyph disambiguation). This guarantees aligned numeric baselines across tabular audit logs and running execution counters.

## Layout & Spacing

The system enforces a 12-column fluid grid system across desktop viewports, consolidating to 8 columns on tablet devices and 4 columns on mobile viewports.

### Architectural Rhythm
- **Global Header Frame:** A strict 56px sticky top bar spanning the full canvas viewport with an inner 24px horizontal padding.
- **Canvas Margins:** Section gutters maintain a rhythm of 24px (`space-lg`), downscaling to 16px (`space-md`) on mobile screens to preserve scan density.
- **Card Padding Hierarchy:** Content cards strictly enforce an internal inset between 16px (`space-md`) and 24px (`space-lg`). Cards within dense analytical consoles use 16px, while consumer-facing verification summaries deploy 24px.

## Elevation & Depth

Visual hierarchy is maintained via low-contrast structural outlines and subtle tonal layering rather than high-deflection drop shadows.

### Elevation Hierarchy
- **Base Layer (0dp):** Canvas foundation `#0B0F19` with zero elevation and flat plane rendering.
- **Surface Layer (1dp):** Structural containers `#111827` bordered with a crisp `1px solid #1E293B`. No shadow displacement.
- **Elevated Interactive Layer (2dp):** Modals, dropdown pickers, and inspector slide-out sheets `#1E293B` surrounded by `1px solid rgba(255, 255, 255, 0.08)` and supported by an ambient black tint: `0 8px 24px -4px rgba(0, 0, 0, 0.45)`.
- **Focus Rings:** Non-offset, high-contrast glow using `0 0 0 2px rgba(255, 115, 0, 0.45)` for primary interactions or `0 0 0 2px rgba(59, 130, 246, 0.45)` for autonomous AI selection flows.

## Shapes

The interface balances precision engineering with tactile modern accessibility using medium corner softening.

### Geometry Specifications
- **Cards & Primary Modules:** 12px (0.75rem) to maintain clear structural boundary integrity.
- **Interactive Inputs & Standard Buttons:** 8px (0.5rem) providing grounded interactive affordances.
- **Badges, Status Chips, & Role Switcher Tabs:** Fully rounded pill geometry (`rounded-full` / 9999px) to visually distinguish identity, telemetry, and status indicators from structural rectangles.

## Components

### Global Header & Navigation Architecture
- **Structure:** Exactly one shared header, approximately 56px high. No duplicate logo/navigation bars inside page content. On narrower desktop widths, compact the switcher before letting labels overlap.
  - **Left Section:** Application logo (28px height), wordmark, and optional contextual environment tag.
  - **Center Section:** Segmented workspace switcher containing the five demo environments: `Shopper`, `Secure Wallet`, `Merchant`, `Mock Bank`, and `Audit Console`. The active tab uses primary orange (`#FF7300`) with dark text (`#0B0F19`) for contrast. Inactive tabs use slate styling. The control is labelled **Demo Role / Workspace Switcher** for authorized testers and does not override access controls.
  - **Right Section:** Authorized inspector toggle pill (`Inspector On/Off`) followed by the authenticated identity chip.
- **AI Model Selector Placement Rule:** Show the model selector only in the Shopping Agent workspace when multiple supported models are actually available. Do not claim a specific provider/model is connected without a real integration. Remove it from Wallet, Merchant, Mock Bank, Audit and Demo Controls. Identify simulated connections and results as demonstration data.

### Buttons & CTAs
- **Primary:** Background `#FF7300`, text `#0B0F19`, hover `#EA580C`. Internal padding `8px 16px`, corner radius `8px`.
- **Secondary / Protocol:** Background `rgba(59, 130, 246, 0.12)`, text `#3B82F6`, border `1px solid rgba(59, 130, 246, 0.3)`.
- **Ghost / Tertiary:** Borderless, text `#9CA3AF`, hover background `#1E293B`, hover text `#F9FAFB`.

### Badges & Verification Pills
- **Geometry:** Compact single-line badges with `whitespace-nowrap`, vertical padding `2px` (`py-0.5`), horizontal padding `10px` (`px-2.5`), and `rounded-full`. If space is insufficient, move the badge to its own row; never overlap adjacent text.
- **States:**
  - *Verified / Active:* Background `rgba(16, 185, 129, 0.12)`, border `1px solid rgba(16, 185, 129, 0.25)`, text `#10B981`.
  - *Pending / Timed Lock:* Background `rgba(245, 158, 11, 0.12)`, border `1px solid rgba(245, 158, 11, 0.25)`, text `#F59E0B`.
  - *Critical / Rejected:* Background `rgba(239, 68, 68, 0.12)`, border `1px solid rgba(239, 68, 68, 0.25)`, text `#EF4444`.

### Form Inputs & Controls
- **Fields:** Background `#0B0F19`, border `1px solid #1E293B`, active focus border `#FF7300`. Placeholder text `#9CA3AF`.
- **Card Containers:** Fill `#111827`, outer stroke `1px solid #1E293B`, internal padding `16px` to `24px`.

### Security Redaction
- Raw private keys, complete payment card PANs, and sensitive unmasked secrets are never rendered in standard UI views.
- Mock card/account credentials should show only a masked ending, e.g. `•••• 4242`. Do not apply card-number masking to ordinary transaction or checkout references: these may appear in authorized operational/audit views. Deep signatures, tokens, hashes and payloads belong in role-restricted inspector drawers; redact complete tokens and secrets even there.