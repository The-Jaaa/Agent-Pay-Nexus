# AgentPay - Nexus: focused UML review

**Five individual diagrams corrected; the other 20 are byte-for-byte unchanged from the previous corrected package. Original files and all overall copies are preserved.**

| Confirmed finding | Source verification | Correction |
|---|---|---|
| Wallet ER references an undisplayed MANDATE | Local overall ER has MANDATE 1 to 1..* SIGNATURE and MANDATE 1 to 0..1 of each subtype; local overall Class has abstract Mandate with CheckoutMandate/PaymentMandate specialization. | Added the established shared parent. Both subtype mandate_id fields are PK/FK; each subtype row belongs to exactly one parent. Parent specialization is disjoint/total for this Wallet projection. Each signed parent owns 1..* signatures; each signature has exactly one parent. Removed direct subtype-to-signature associations and moved common fields to MANDATE. |
| Bank unsuccessful/repeated branches end before visible audit/result actions | Proposal Section 5.1, FR-11/12/14/16 and NFR-03/05 require structured results, traceable outcomes and no duplicate execution. Existing overall sequence includes failed/pending-result and audit messages; Bank Class exposes duplicate detection and decline. | Invalid evidence, decline and repeated-key paths each explicitly emit their redacted audit event, return the proper result to Wallet, then terminate. Same hash returns prior outcome (including pending); different hash returns conflict. No unsuccessful/replay path debits or writes a second ledger. Routes to local final nodes remain within the branch column and clear of the success path. |
| Audit source actor directly invokes Store valid audit event | FR-14 says components emit events; FR-15 and local AuditService.collectEvent/append-only storage assign collection and persistence to Audit. | A source component submits an event. Validation is an include. Immutable append extends submission only [event valid]; structured rejection extends it [event invalid]. Removed the source-to-storage association. Search/health functions unchanged. |
| Merchant repeats Validate current price and stock; Wallet repeats Decide purchase | FR-05/06 and overall Use Case contain one price/inventory validator; FR-07 and the overall review/decision use case identify one shopper decision. | Merchant cart/checkout includes share one validator oval. Wallet terms-display include and approved-mandate extension both attach to the same Decide purchase oval. Include points to the reused function; extend points to its base. Distinct review, verification and detail subfunctions were retained. |

## Affected files

- `02_Merchant_and_Cart/01_Use_Case.drawio`
- `03_Secure_Wallet_and_AP2_Mandates/01_Use_Case.drawio`
- `03_Secure_Wallet_and_AP2_Mandates/02_ER.drawio`
- `04_Audit_Transaction_and_Monitoring/01_Use_Case.drawio`
- `05_Mock_Bank_and_Payment/03_Activity.drawio`

Their five PDFs were re-exported through native draw.io and visually checked. Only the four affected five-page combined files changed; their pages match the corresponding individual XML, and each rendered as five pages. The Shopping combined file is unchanged. The 25-page PDF compilation is updated.

## Checks and limits

- All 25 individual files parse; cell IDs/references resolve. Native draw.io exported all five changed files, and every resulting PDF reopened and rendered. Branch-reachability checks confirm audit then result-return before each unsuccessful/repeated local final node. Include/extend targets and duplicate removal were checked directly.
- SHA-256 comparison verifies the original corrected package and inspected primary source files are untouched; all 20 unrelated individual diagrams/PDFs and every overall reference/corrected copy retain their previous bytes. See `FOCUSED_REVIEW_MANIFEST.json` and `FOCUSED_CHANGE_LOG.json`.
- Source proposal: `C:/Users/USER/Desktop/30_AgentOps_Final Proposal.pdf`, Section 5.1 and Appendices B/C. Existing models inspected: `overall_review/Overall_ER_Approval_Reference_Candidate.drawio`, `Overall_Class_Approval_Corrected.drawio`, `Overall_Sequence_Approval_Corrected.drawio`, and `Overall_Use_Case_Reference_Unchanged.drawio` in the prior corrected package.
- This is a conceptual schema correction, not implemented DDL. Disjoint/total specialization is scoped to CHECKOUT/PAYMENT mandates displayed here. Physical subtype tables, approval FK direction and evidence serialization still require team ratification; no additional mandate types are asserted.
- Online Lucidchart canvas contents were not available as verified sources. **Full consistency with current online documents is not claimed.** Older reports retained in the package describe prior correction passes; this report is the current five-file change scope.
