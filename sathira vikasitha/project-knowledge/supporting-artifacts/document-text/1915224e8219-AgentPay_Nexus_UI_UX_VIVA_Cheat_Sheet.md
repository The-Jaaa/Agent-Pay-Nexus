# AgentPay_Nexus_UI_UX_VIVA_Cheat_Sheet.pdf

Source SHA-256: `1915224e8219f508ebd58108a64fa5f03b4e6089bccdd9aa6466066e6e8ddc09`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

AgentPay Nexus UI UX VIVA
Cheat Sheet
Team-wide quick revision. Use the handbook for complete answers.
Project in one answer
A simulated agent-assisted shopping and payment reference flow. The
agent captures intent and prepares checkout; the Wallet obtains explicit
consent; the Mock Bank performs deterministic authorization; the
Merchant completes one order; Audit correlates every critical outcome.
Nine-step flow
1. Capture request and constraints
2. Discover merchant products
3. Validate price and stock
4. Create and sign checkout evidence
5. Wallet shows exact terms
6. User approves or rejects
7. Bank verifies and decides
8. Merchant completes once
9. Audit records the trace
Five roles
Shopper - request, compare, receive result
Wallet owner - review and consent
Merchant - catalogue, checkout, order
Mock Bank - verify, authorize, ledger
Auditor/Admin - trace, failures, scenarios
Numbers to remember
15 main Figma screens. 37 active screens with support and states. 99
total top-level frames. 5 implemented React workspaces. 17 functional
and 13 non-functional requirements.
Design system
Orange
Primary action
Blue
Agent or protocol
Green
Verified or approved
Amber
Pending or expiry
Red
Rejected or failed
Inter
Interface typeface
Six scenarios
A Normal purchase: One $128 debit, receipt RCP-99104, order ORD-5500,
final balance $722
B Changed checkout price: Old terms invalidated; user must review $145 and
give fresh consent
C Insufficient funds: Authorization declined; no ledger debit and no completed
order
D Expired checkout: Operation stops; reservation released; user starts a fresh
checkout
E Invalid signature: Rejected before banking mutation; safe shopper message
and audit evidence
F Duplicate payment retry: Original result and receipt returned; no second debit
or ledger entry
Core UX answers
 Exact terms are repeated in the Wallet for informed consent.
 The shopping agent never approves payment.
 Inspector details are hidden to protect shoppers and sensitive evidence.
 Statuses use colour plus text.
 Errors explain whether money was charged and how to recover.
 Role-specific screens reduce cognitive load and support least privilege.
Security terms
Trusted Surface - Wallet decision screen
Checkout JWT - merchant-signed exact terms
CheckoutMandate - approved checkout evidence
PaymentMandate - user-authorized payment evidence
Idempotency - retry without duplicate effect
Trace ID - links the complete journey
AuditEvent - append-only outcome record
Technology
React, TypeScript and Vite frontend. FastAPI backend. SQLAlchemy
models. SQLite local default with PostgreSQL-compatible design. Docker
Compose supplied. Choreo proposed but not validated.
Validation
4 backend integration tests passed. 1 frontend component test passed.
TypeScript build passed. Live shopper-to-audit flow passed. Replay,
conflict, decline, one debit, one order and admin access checks passed.
Never overclaim
 No real payment or settlement
 No live LLM integration
 No production keys or full AP2 conformance
 No production OIDC or implemented 2FA
 Figma cannot mutate databases
 MVP does not exactly reproduce every Figma frame
Strong closing answer
AI accelerated the prototype, but the team validated it against
requirements, UML, role boundaries, security states and working
implementation evidence. Human approval remains separate from agent
assistance.
Answer any screen using five points
Who uses it. What they do. Why it is designed this way. Which backend
operation follows. What can fail safely.

