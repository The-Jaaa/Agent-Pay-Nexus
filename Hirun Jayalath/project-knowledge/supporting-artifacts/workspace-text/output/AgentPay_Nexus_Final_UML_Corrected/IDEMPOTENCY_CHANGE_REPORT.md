# Final individual UML correction - change report

## Scope and sources

Baseline: AgentPay_Nexus_Academic_Submission (the latest previous final ZIP contents). Primary proposal: C:\Users\USER\Desktop\30_AgentOps_Final Proposal.pdf, PDF pages 9-10, FR-11, FR-12, FR-16 and NFR-05. Relevant existing Bank Activity, Sequence and Class diagrams and Merchant Activity/Sequence were inspected. Exactly two individual Use Case diagrams change; all 25 individual diagrams remain editable. No classes, entities or runtime workflows are added.

## Mock Bank and Payment Use Case

- Replaced `Handle repeated request <<include>> Return prior result without execution`. The base is now `Validate idempotency key and request`, included by `Process mock payment request` as the mandatory gate after evidence succeeds. Invalid evidence exits with rejection before that gate, consistent with the existing Activity and Sequence. Includes point from the invoking use case to included behavior.
- Added three mutually exclusive guarded extensions to the validation use case, at its documented key-classification extension point: `[new key]` authorizes or declines the verified new request; `[same key; matching request]` returns the previously recorded result without execution; `[same key; conflicting request]` rejects conflicting reuse. Each dashed open arrow points from the conditional behavior toward the base validation use case. No unconditional include requires a replay result on a conflict or new request.
- Retained evidence verification, account/balance/limit checks, payment decision and authorized-success receipt use cases. Existing ledger responsibilities remain in the unchanged Activity/Sequence/Class: atomic debit plus one ledger entry, stored decision/receipt, IdempotencyGuard claimOrGet/rejectConflictingReuse and LedgerEntry.recordOnce. No new ledger use case or structure was invented.
- Consolidated four repeated Wallet actor drawings into one with ordinary associations to payment processing and decision return. Internal account and idempotency responsibilities remain included/extended behaviors; they are not new Wallet entry points.
- Clarified guards and effects in the existing note: matching replay returns the stored pending/declined/success result, conflicts reject, neither re-executes or adds a ledger entry, and all outcomes are audited. Merchant completion remains separately validated and once only. The layout was expanded only in this diagram to keep these relationships legible.

## Merchant and Cart Use Case

- Split the ambiguous `Mock Bank / Wallet` actor into Wallet and Mock Bank, independently associated with `Handle payment result`. Bank produces the bound result (Merchant Sequence); Wallet can relay it to Merchant (Bank Activity). These are alternative supported interactions, not simultaneous delivery requirements or a new callback protocol.
- Preserved all existing use cases and include/extend directions. Existing repeated Shopping Agent drawings remain explicitly identified as the same actor to avoid unnecessary connector changes. The note reinforces valid-success validation and one-time order/inventory completion.

## Consistency checks

FR-11 is reflected by account/balance/limit checks and duplicate-key classification before authorization. FR-12 retains decision, ledger and receipt/rejection responsibilities. FR-16 is reflected by evidence/conflict rejection and prevention of repeated execution. NFR-05 is reflected by returning stored results without a second ledger entry and Merchant's existing complete-once guards.

The Bank Activity already has atomic claim/hash comparison, separate existing/new-key branches, prior outcome OR key conflict, result return and audit handling. Bank Sequence already has separate same-key/same-payload and same-key/different-payload operands, atomic persistence and Merchant complete-once validation. Bank Class already has IdempotencyGuard and LedgerEntry.recordOnce. Merchant Activity and Sequence preserve existing-order return without a second inventory change. These files were inspected and preserved byte-for-byte. This is model alignment, not a runtime/concurrency test or implementation guarantee.

## Validation and preservation

Both modified diagrams were exported natively and visually inspected for legible labels, connectors and actor/use-case notation. Their dependency arrows were checked for dashed lines, open arrowheads and correct source/target direction; actor associations have no arrowheads. No overlapping ovals or text overflow remain in the modified diagrams.

All 25 individual and five combined editable files passed XML checks for unique IDs and resolved source/target/parent references. Every combined file has exactly five pages in Use Case, ER, Activity, Sequence, Class order, with page models equal to their individual counterparts. The affected two combined files were opened through native PDF export (five pages each); the other three remain byte-identical. The two affected individual PDFs and the 25-page compilation were regenerated. The other 23 draw.io/PDF pairs and every other combined page are unchanged. The original baseline and primary proposal hashes remain unchanged; see IDEMPOTENCY_PRESERVATION_MANIFEST.json. ZIP integrity and five-combined-file count were checked.

## Limits and submission use

No inaccessible Lucidchart canvas was verified. The remaining 23 individual diagrams were preserved and checked structurally, not independently re-reviewed in full for semantic or visual correctness. Earlier conceptual schema/team-approval uncertainties remain unchanged. Earlier reports/manifests describe prior revisions; this report and IDEMPOTENCY_VALIDATION_MATRIX.csv govern this revision.

For live screen sharing, open any numbered member folder's 00_All_Five_Diagrams.drawio. Five editable member files and all 25 individual editable files are included alongside their PDFs and the updated compilation. Original files remain in the previous package, untouched.
