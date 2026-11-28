---
name: AgentPay - Nexus
colors:
  surface: '#0d141d'
  surface-dim: '#0d141d'
  surface-bright: '#333a44'
  surface-container-lowest: '#080f17'
  surface-container-low: '#151c25'
  surface-container: '#192029'
  surface-container-high: '#232a34'
  surface-container-highest: '#2e353f'
  on-surface: '#dce3f0'
  on-surface-variant: '#e1c0b0'
  inverse-surface: '#dce3f0'
  inverse-on-surface: '#2a313b'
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
  background: '#0d141d'
  on-background: '#dce3f0'
  surface-variant: '#2e353f'
typography:
  display-lg:
    fontFamily: Inter
    fontSize: 40px
    fontWeight: '600'
    lineHeight: 48px
    letterSpacing: -0.03em
  headline-lg:
    fontFamily: Inter
    fontSize: 24px
    fontWeight: '600'
    lineHeight: 32px
    letterSpacing: -0.02em
  body-lg:
    fontFamily: Inter
    fontSize: 16px
    fontWeight: '400'
    lineHeight: 26px
    letterSpacing: 0em
  label-lg:
    fontFamily: Inter
    fontSize: 13px
    fontWeight: '600'
    lineHeight: 18px
    letterSpacing: 0.01em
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

# AgentPay - Nexus Design System (WSO2 + Google AP2 Theme)

## 1. Brand & Product Identity
- **Product Name:** AgentPay - Nexus (AP2 Reference Implementation)
- **Visual Identity:** Combines WSO2 Enterprise Orange (`#FF7300`) for primary actions and Choreo middleware controls with Google AP2 Blue (`#3B82F6`) for AI agent intelligence and protocol structure, grounded on a deep slate dark mode canvas.
- **Core UX Rule:** Clean, human-friendly consumer & enterprise interface. Strictly NO fake blockchain/crypto jargon (no "Mainnet", "Enclave", "Pre-authorized", or "Card Token Protection"). Technical AP2 JSON/JWT evidence is tucked neatly inside expandable drawers.

## 2. Color Palette
- **Background Primary:** `#0B0F19` (Deep Obsidian Slate)
- **Surface / Card Background:** `#111827` (Charcoal Slate)
- **Surface Elevated / Hover:** `#1E293B` (Muted Slate)
- **Border Token:** `1px solid #1E293B`
- **Primary Action Accent (WSO2 Orange):** `#FF7300` (Hover: `#EA580C`) — Used for primary CTA buttons ("Review & Pay in Secure Wallet", "Approve Mandate"), active top Role Switcher pill, and WSO2 Choreo indicators.
- **Secondary AI & Protocol Accent (Google Blue):** `#3B82F6` (Subtle Fill: `rgba(59, 130, 246, 0.12)`) — Used for AI agent badges, active card borders, MCP/AP2 step indicators, and links.
- **Semantic Verified / Trust:** `#10B981` (Emerald Green) — Used for verified signatures, within-budget checks, and in-stock badges.
- **Semantic Warning / Timer:** `#F59E0B` (Amber) — Used for checkout expiry timers ("Reserved 04:42").
- **Semantic Danger / Rejected:** `#EF4444` (Rose Red) — Used for tampered signature alerts, expired mandates, and declined payments.
- **Text Primary:** `#F9FAFB` | **Text Secondary:** `#9CA3AF`

## 3. Typography & Layout Rules
- **Font Family:** Strictly `Inter` (geometric sans-serif) across all headings, body, numbers, and pills. Zero serif fonts.
- **Global Top Header (56px):** Left: App Logo + "AgentPay Nexus" + Model selector. Center: Segmented Role Switcher (`Shopper` | `Secure Wallet` | `Merchant` | `Mock Bank` | `Audit Console`) with active tab in WSO2 Orange (`#FF7300`). Right: `AP2 Inspector` toggle + User Role badge.
- **Spacing:** Generous padding (`24px` inside cards, `16px` gap between cards, `12px` card border radius).
## Global UI Security and Role Guidelines
- The five-module navigation is a Demo Role / Workspace Switcher available only to authorized testers and administrators. Actual roles and access must be enforced by application permissions.
- Only display an AI model selector in the Shopping Agent workspace. Never claim that a specific model is connected unless that integration exists.
- Keep the default shopper experience simple and human-friendly. Hide raw transaction IDs, signatures, protocol payloads, and development details in authorized inspector drawers or records pages.
- Never display real credentials, secret keys, or complete sensitive tokens. Use clearly labeled simulated data and masked values.
- Preserve the ability for authorized testers to inspect AP2 evidence, verification steps, and transaction traces without exposing sensitive information in normal shopper views.