# AgentPay Nexus full-stack ownership

This file maps implementation evidence to the distribution requested by the lecturer. The repository is a shared integration baseline. It does not by itself prove which student authored later commits; each student must commit and review their own work.

| Member | Frontend evidence | Backend evidence | Database/query evidence |
|---|---|---|---|
| Jayalath J.H.P.H.K. — 244082X | `frontend/src/shopper/` request, offers and progress | `/api/shopping/*` session parsing, catalogue search, checkout handoff and mandate decisions | `ShoppingSession`, `ShoppingRequest`, `SessionProgress` and trace correlation |
| Dahamsa WKMS — 244039A | `frontend/src/merchant/` inventory, checkout and order views | `/api/merchant/*` catalogue, cart, JWT, mandate verification and payment results | `Product`, `Cart`, `CartItem`, `CheckoutSnapshot`, `MerchantSettlement` and transactional stock updates |
| Seneviratne MVTP — 244195V | `frontend/src/wallet/` Trusted Surface and mandate vault | `/api/wallet/*` signed checkout verification, consent, mandate issuance, Bank authorization and result forwarding | `WalletReview` and `MockCredential` |
| Udeshika P S — 244211U | `frontend/src/audit/` event timeline, health and protected demo controls | `/api/audit/*` event allowlist, redaction and probes, plus `/api/admin/*` scenario controls | Append-only `AuditEvent` with trace, transaction, component and outcome filters |
| Kamburawala K.K.D.S.V. — 244098C | `frontend/src/bank/` accounts, transactions, ledger and receipts | `/api/bank/*` signed mandate verification, idempotency and UTC daily limit | `Account` and `BankAuthorization` with atomic debit and receipt evidence |

## Shared rule

Every new student change should include a frontend interaction, backend behavior, database/query change where relevant, validation, a test, and an identifiable commit or pull request. Audit events must be submitted for successful and unsuccessful critical outcomes.

