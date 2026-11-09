# Chapter 1 paragraph evidence audit

Reviewed 20 October 2026. PDF references below use physical file pages, not the proposal's printed page labels. Each non-heading paragraph in Chapter 1 is covered; O1-O5 are separate paragraphs.

| Section / paragraph | Main factual claim | Evidence checked | Decision |
|---|---|---|---|
| 1.1 Introduction | Project identity, mentor context and approval-based purpose. | Proposal physical pp. 1-5; FR-07 on p. 9. | Keep: already specific and appropriately qualified. |
| 1.2 Background and motivation | The prototype offer does not itself constitute approval of an exact purchase. | Shopper and Wallet HTML; FR-02 and FR-07. | Edit: replace the generic example with the actual sample request and offer. |
| 1.2 Background and motivation | Protocols have distinct roles; business checks remain deterministic. | Proposal physical pp. 4-6; NFR-02 on p. 10; Agent Use Case. | Edit only the project-application explanation; preserve protocol sentences and citations. |
| 1.3 Problem and project scope | Failures and retries must preserve bound terms, one execution and traceable outcomes. | FR-10-FR-16; NFR-03/05/13; Merchant and Bank Sequence models. | Edit: connect the failure cases to concrete component responsibilities. |
| 1.3 Scope | Baseline scope uses mock assets, excludes live payments and treats unattended purchasing as stretch work. | Proposal Section 3, physical p. 4. | Keep: precise scope and exclusions; no stylistic change needed. |
| 1.4 Aim | Project aim is user-controlled, traceable agent-assisted payment. | Proposal Aim, physical p. 5. | Keep: source-aligned statement with existing [2] citation. |
| Objective O1 | O1 covers research, needs and payment failure cases. | Proposal O1, physical p. 5. | Keep: an objective, not a claim of completion. |
| Objective O2 | O2 covers protocol/technology evaluation, interfaces and design. | Proposal O2, physical p. 5. | Keep: retained scope; no completed evaluation result inferred. |
| Objective O3 | O3 covers implementation, integration and delivery pipeline. | Proposal O3, physical p. 5. | Keep: intended objective, not achieved implementation. |
| Objective O4 | O4 covers functional and quality evaluation. | Proposal O4, physical p. 5. | Keep: no new test or study result. |
| Objective O5 | O5 covers reports, contributions, deployment guide and demonstration. | Proposal O5, physical p. 5. | Keep: work objective, not evidence of completion. |
| 1.5 Proposed solution and interim position | Five-component purchase flow and selected implementation stack. | Proposal operation and stack, physical pp. 5-6; Merchant Sequence. | Edit: identify specific technologies and Audit ownership; retain proposed status. |
| 1.5 Proposed solution and interim position | Current artefacts are design/UML and eleven locally simulated HTML screens. | Local UML files and all eleven HTML files; sampled approval/tamper/admin scripts; confirmed interim status. | Edit: describe actual evidence and its limits rather than a broad progress statement. |
| 1.6 Report structure | Report structure describes Chapters 2-7 and Appendices A-E. | Actual unchanged headings and appendix contents in the baseline DOCX. | Keep: accurate navigation text; no unnecessary rewrite. |
| 1.7 Summary | The interim design/prototypes address approval and traceability; integration remains incomplete. | Proposal scope; local models and HTML; current implementation boundary. | Keep: proportionate chapter summary and required transition to the next chapter. |

## Claims and limits

The protocol descriptions in paragraph 1.2 are retained from the current report and checked for consistency with the proposal; this targeted edit is not a new independent conformance audit of the external protocols. The selected technology stack is a proposal choice, not proof that the eleven HTML screens were built as an integrated React/Python/PostgreSQL application. UI figures and labels are not treated as execution or test evidence.

No contradiction was silently resolved. The current report's unresolved CheckoutMandate signing-role issue remains in its existing sections. No UML source file was edited.

## File and layout checks

Only five paragraph texts changed. All other DOCX package parts are byte-identical, and all non-target paragraph XML is unchanged. The changed paragraphs retain their original formatting. The review copy remains 89 pages and Chapter 1 remains three pages. All 76 rendered pages from Chapter 2 onward match the baseline pixel-for-pixel; no contents or page-number update was needed. The source report and project files retain their recorded hashes. All three Chapter 1 pages were visually inspected and have no clipped or overlapping text. Two preliminary figure-list pages have identical text and unchanged XML, with minor export rendering differences; both were inspected. The delivered PDF contains Chapter 1 only.
