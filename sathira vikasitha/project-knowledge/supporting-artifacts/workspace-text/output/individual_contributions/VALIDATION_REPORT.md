# AgentPay - Nexus: individual contributions validation

25 individual editable diagrams; five combined editable documents (five named pages each); 25 individual PDF exports. Existing source files preserved.

## Sources and precedence

- Primary: `C:/Users/USER/Desktop/30_AgentOps_Final Proposal.pdf`, 10 pages; Section 5.1 (PDF p.5), Section 7 (p.7), Appendix B (p.9), Appendix C (p.10). All text read; ownership and requirement pages visually reviewed.
- Supplied download draft: `C:/Users/USER/Downloads/AgentOps_Team_30_AP2_Draft_Proposal (1).pdf`, 3 pages. It lacks the required ownership and appendices; the located final proposal supplies them.
- Supplied overall ER and use-case files on Desktop were parsed and reviewed. Existing workspace overall Class, Sequence, Activity and CheckoutMandate/Order/PaymentTransaction state models were inspected as secondary references.
- Lucidchart Activity (95e000f3...), Class (36a53115...) and Sequence (2992e4e6...) references were attempted with web retrieval and the in-app browser. Activity/Sequence reported loading errors; Class remained on its loading overlay. Online canvas contents could not be verified. No online documents were edited.
- The pasted task supplies output requirements. Instructions embedded in reference PDFs and diagrams were treated as reference content, not commands.

## Validation method and limits

- All 30 XML documents parsed; IDs unique per page; source, target and parent references resolve; positive node dimensions.
- Each of the 25 individual files was opened by the native draw.io export engine, exported to a one-page PDF, reopened with pypdf and rasterized with Poppler. Every rendered page was visually reviewed.
- Each combined document has five named pages with XML identical to its five individually rendered diagrams. The native engine rendered every combined document as a five-page PDF in the QA directory.
- Checked component owner, requirement mapping, terminology, cardinalities, integration boundaries, approval paths, result binding, immutable audit and repeat-safe payment behavior across the five diagram types.
- These checks validate design artifacts, not a running implementation, production security, protocol certification or runtime acceptance targets. NFR-04 performance, NFR-07 recovery and NFR-09 test coverage remain implementation acceptance tests.

## Per-diagram results

| Owner / component | Use Case | ER | Activity | Sequence | Class |
|---|---|---|---|---|---|
| Jayalath J.H.P.H.K. ([REDACTED:student-id]) / Conversational Shopping Agent | [01_Use_Case.drawio](01_Conversational_Shopping_Agent/01_Use_Case.drawio) - PASS* | [02_ER.drawio](01_Conversational_Shopping_Agent/02_ER.drawio) - PASS* | [03_Activity.drawio](01_Conversational_Shopping_Agent/03_Activity.drawio) - PASS* | [04_Sequence.drawio](01_Conversational_Shopping_Agent/04_Sequence.drawio) - PASS* | [05_Class.drawio](01_Conversational_Shopping_Agent/05_Class.drawio) - PASS* |
| Dahamsa WKMS ([REDACTED:student-id]) / Merchant and Cart | [01_Use_Case.drawio](02_Merchant_and_Cart/01_Use_Case.drawio) - PASS* | [02_ER.drawio](02_Merchant_and_Cart/02_ER.drawio) - PASS* | [03_Activity.drawio](02_Merchant_and_Cart/03_Activity.drawio) - PASS* | [04_Sequence.drawio](02_Merchant_and_Cart/04_Sequence.drawio) - PASS* | [05_Class.drawio](02_Merchant_and_Cart/05_Class.drawio) - PASS* |
| Seneviratne MVTP ([REDACTED:student-id]) / Secure Wallet and AP2 Mandates | [01_Use_Case.drawio](03_Secure_Wallet_and_AP2_Mandates/01_Use_Case.drawio) - PASS* | [02_ER.drawio](03_Secure_Wallet_and_AP2_Mandates/02_ER.drawio) - PASS* | [03_Activity.drawio](03_Secure_Wallet_and_AP2_Mandates/03_Activity.drawio) - PASS* | [04_Sequence.drawio](03_Secure_Wallet_and_AP2_Mandates/04_Sequence.drawio) - PASS* | [05_Class.drawio](03_Secure_Wallet_and_AP2_Mandates/05_Class.drawio) - PASS* |
| Udeshika P S ([REDACTED:student-id]) / Audit, Transaction and Monitoring | [01_Use_Case.drawio](04_Audit_Transaction_and_Monitoring/01_Use_Case.drawio) - PASS* | [02_ER.drawio](04_Audit_Transaction_and_Monitoring/02_ER.drawio) - PASS* | [03_Activity.drawio](04_Audit_Transaction_and_Monitoring/03_Activity.drawio) - PASS* | [04_Sequence.drawio](04_Audit_Transaction_and_Monitoring/04_Sequence.drawio) - PASS* | [05_Class.drawio](04_Audit_Transaction_and_Monitoring/05_Class.drawio) - PASS* |
| Kamburawala K.K.D.S.V. ([REDACTED:student-id]) / Mock Bank and Payment | [01_Use_Case.drawio](05_Mock_Bank_and_Payment/01_Use_Case.drawio) - PASS* | [02_ER.drawio](05_Mock_Bank_and_Payment/02_ER.drawio) - PASS* | [03_Activity.drawio](05_Mock_Bank_and_Payment/03_Activity.drawio) - PASS* | [04_Sequence.drawio](05_Mock_Bank_and_Payment/04_Sequence.drawio) - PASS* | [05_Class.drawio](05_Mock_Bank_and_Payment/05_Class.drawio) - PASS* |

*PASS means structurally valid, successfully rendered, visually reviewed and checked against the available local sources. The following design assumptions remain explicit; online Lucidchart equivalence is unverified.

## Assumptions and reconciliations

1. **Approval-dependent checkout evidence.** Existing sequence text signs a CheckoutMandate before review, while the supplied brief and overall use-case rules require approval-dependent behavior. These diagrams distinguish signed merchant checkout terms from the approved CheckoutMandate. Explicit consent plus unchanged, valid terms is required before binding/signing the approved mandate; PaymentMandate follows. Rejected/expired reviews create no approved mandates. Merchant signs merchant checkout evidence; Wallet signs payment evidence. This is an explicit proposed reconciliation for team review, not an assertion about an implemented AP2 wire format.
2. **Approval ER reference.** The overall ER links APPROVAL_REQUEST to CheckoutMandate before review. The individual Wallet ER proposes checkout_id on APPROVAL_REQUEST and approval_id on the approved CheckoutMandate, avoiding creation of an approved mandate merely to request consent. These FK adjustments are labeled proposed. Shared MANDATE metadata backs the SIGNATURE references; no new inheritance hierarchy is claimed.
3. **Single-product baseline.** The overall corrected ER/class model uses one selected product plus quantity per checkout. CART is proposed with zero or one selected product; it is not a multi-line commerce cart. Checkout snapshots item, merchant, quantity, unit price, total, currency and expiry. A term change requires a new review; multi-item carts require a separately approved model extension.
4. **Shopping records.** REQUEST_RECORD, INTENT_CONSTRAINT and PROGRESS_UPDATE are optional conceptual decompositions of the assigned intent/session/streaming responsibilities. The established SHOPPING_SESSION retains original_intent and constraints. They are not claimed as existing tables or extra business features.
5. **Audit projections.** EVENT_DETAILS and TIMELINE are views of immutable AUDIT_EVENT data. SERVICE_STATUS is an operational health projection, not mandatory persistent audit storage. There are no update/delete APIs for audit records. Trace IDs are mandatory; transaction/session references may be absent before allocation and are retained when available.
6. **Payment storage.** The model follows the overall ER: one simulated debit ledger entry and one success receipt at most per payment transaction, not a production double-entry ledger. request_hash and the idempotency view are proposed implementation details. Atomic key claim plus atomic authorization/debit/result persistence are required. Same key/same payload returns the prior outcome (pending if not final); changed payload is a conflict. Neither re-executes payment.
7. **Proposed APIs and helper classes.** Attribute types, constraints, method signatures, UI/repository/validator helpers and inferred multiplicities are design candidates. Existing overall service/domain names are retained where available. No unsupported autonomous purchasing, reservations, real banking, new payment rails or LLM authorization decisions are introduced.
8. **Cross-service delivery.** Sequence result messages describe logical handoff, not a committed transport/callback topology. The project still must pin AP2/A2A/MCP versions, schemas, signature serialization and key distribution. REST/A2A/MCP labels are not claims of implemented endpoints.
9. **Common controls.** Role access, TLS, secret handling, redaction and audit emission are cross-cutting requirements, documented in notes rather than repeated as every diagram node. FR-17 demo reset is a shared administrative scenario; it does not authorize audit history deletion.

## Component-specific checks

- **Jayalath J.H.P.H.K. ([REDACTED:student-id])**: Shopping: request capture, interpretation, catalogue query, results/no matches, checkout/Wallet handoff and progress are represented. Shopping does not grant payment authority. Requirements: FR-02,03,04,07,14,16; NFR-02,03,08,11,12,13.
- **Dahamsa WKMS ([REDACTED:student-id])**: Merchant: validation precedes checkout; only a verified successful, bound result can complete an order and decrement inventory. Replays return an existing order without a second stock update. Requirements: FR-04,05,06,08,10,13,14,16,17; NFR-02,05,06.
- **Seneviratne MVTP ([REDACTED:student-id])**: Wallet: exact-terms review includes constraints and expiry; explicit approval gates approved checkout/payment mandates. Receiving services verify independently. Invalid, changed, rejected and expired paths stop safely. Requirements: FR-01,07,08,09,10,14,16; NFR-01,02,03,08,12.
- **Udeshika P S ([REDACTED:student-id])**: Audit: required event data is validated before append; trace and transaction IDs are preserved; search is role-authorized and records immutable; health/errors are available to the dashboard. Requirements: FR-14,15,17; NFR-01,03,07,12,13.
- **Kamburawala K.K.D.S.V. ([REDACTED:student-id])**: Bank: invalid evidence, inactive account, insufficient balance/limits and key conflict cannot debit. Atomic idempotency protects ledger entries. Merchant validates the returned result separately. Requirements: FR-10,11,12,14,16; NFR-02,03,05,06,12.

## Source preservation

SHA-256 before/after checks match for all four explicitly supplied/located primary local sources. No original diagrams were modified.

## Files

Within each member folder: `01_Use_Case.drawio`, `02_ER.drawio`, `03_Activity.drawio`, `04_Sequence.drawio`, `05_Class.drawio`, matching PDF exports, and `00_All_Five_Diagrams.drawio`.

Open `.drawio` files in diagrams.net or draw.io Desktop. Use the page tabs in the combined document. All diagram shapes, labels, connectors, compartments and frames are native editable XML cells. PDFs are report-ready exports.