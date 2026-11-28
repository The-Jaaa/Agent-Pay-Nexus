# balanced_full_stack_work_distribution.pdf

Source SHA-256: `a5c9f5d7732bef42f29034293f1958d18982d5a2d2b46cf71ec0da3a1eb41824`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

AgentOps Team 30 - Balanced Full-Stack Work Distribution
Page 1
 Balanced Full-Stack Work Distribution
 Final allocation after exchanging Kamburawala and Udeshika's components. Each member owns frontend, backend, database, testing and documentation work.
Member
Full-stack component
Frontend responsibilities
Backend responsibilities
Database responsibilities
Workload
Jayalath J.H.P.H.K.
Conversational Shopping
Agent
Chat interface, shopping requests,
streamed responses and
order-progress screens
Agent logic, WebSockets, Merchant tool calls
and Intent Mandate creation
Conversations, sessions and
user-request records
 20%
Dahamsa WKMS
Merchant and Cart Service
Catalogue, product search, cart and
merchant-admin screens
Product, pricing, inventory, cart APIs and
Cart Mandate creation
Products, merchants, inventory, carts
and orders
 20%
Seneviratne MVTP
Secure Wallet and AP2
Mandates
Wallet approval, spending constraints
and mandate-detail screens
Wallet APIs, Payment Mandate, signing,
verification and identity controls
Mandates, approvals, identities and
signature metadata
 20%
Udeshika P S
Audit, Transaction and
Monitoring Service
Audit dashboard, transaction timeline,
trace viewer, search and
verification-result screens
Event collection, trace correlation, audit
search, service-status monitoring and report
generation
Audit events, trace records, transaction
history, verification results and system
errors
 20%
Kamburawala
K.K.D.S.V.
Mock Bank and Payment
Service
Bank dashboard, account balance,
payment-status and receipt screens
Balance checking, authorization/decline logic,
payment execution, idempotency and receipt
APIs
Accounts, balances, payment
transactions, ledger entries and receipts
 20%
Shared responsibility: all members implement their component integrations, containerize their own service, participate in CI/CD and deployment, and complete unit and integration testing. The 20% values are target shares and
should be checked using story points during every sprint.

