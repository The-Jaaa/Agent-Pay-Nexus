# AgentPay Nexus full-stack ownership

This file maps implementation evidence to the distribution requested by the lecturer. The repository is a shared integration baseline. It does not by itself prove which student authored later commits; each student must commit and review their own work.

| Member | Frontend evidence | Backend evidence | Database/query evidence |
|---|---|---|---|
| Jayalath J.H.P.H.K. — 244082X | Shopper request, results and progress views in `frontend/src/App.tsx` | `/api/shopping/*` session, constraint and progress endpoints | `ShoppingSession`, `ShoppingRequest`, `SessionProgress` and trace/session queries |
| Dahamsa WKMS — 244039A | Merchant inventory, checkout and order views | `/api/merchant/*` catalogue, cart, Checkout JWT and one-time completion logic | `Product`, `Cart`, `CartItem`, `Checkout`, `Order`; transactional stock update |
| Seneviratne MVTP — 244195V | Trusted review, approve/reject and mandate vault views | `/api/wallet/*` approval and Trusted Surface signing flow | `ApprovalRequest`, `Mandate`, `Signature`, `MockCredential`; checkout/mandate lookups |
| Udeshika P S — 244211U | Audit timeline, health and protected administration views | `/api/audit/*`, health aggregation, redaction and scenario/reset controls | Append-only `AuditEvent`; trace, transaction, component and outcome filters |
| Kamburawala K.K.D.S.V. — 244098C | Account, authorization, transaction, ledger and receipt views | `/api/bank/*` deterministic verification, decline and idempotency logic | `Account`, `PaymentTransaction`, `LedgerEntry`, `Receipt`; unique idempotency key and one-ledger-entry constraints |

## Shared rule

Every new student change should include a frontend interaction, backend behavior, database/query change where relevant, validation, a test, and an identifiable commit or pull request. Audit events must be submitted for successful and unsuccessful critical outcomes.

