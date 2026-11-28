# Revision summary

The latest existing report was edited as a separate copy. The original Individual_UML report and its PDF were not overwritten. No report builder was used to recreate the document.

## Source and scope

Primary sources were the supplied interim-report guidelines, `30_AgentOps_Final Proposal.pdf`, the latest local individual/combined UML models and their corrections, and the eleven HTML interface prototypes. Local overall reference copies were consulted for relevant terminology and approval allocation. The older draft proposal was not substituted for the final proposal. Evaluation slides and caption transcripts provide assessment context; they do not establish implementation progress. No inaccessible Lucidchart version is claimed to have been validated.

The product name remains AgentPay Nexus; AgentOps is the team name. All five member names, index numbers and assigned components are retained from the final proposal. No responsibilities were redistributed.

## Chapter review

| Section | Editorial changes | Content retained |
|---|---|---|
| Abstract | Explained the request-to-approval problem directly; removed future work; described prototype evidence without backend claims. | One-page scope, five components, requirements/design and eleven interfaces. |
| Chapter 1 | Clarified motivation, scope and interim status; improved paragraph flow and chapter overview. | Aim, O1-O5, mock-asset scope, exclusions and stretch-goal boundary. |
| Chapter 2 | Replaced compressed comparisons with connected explanations; identified integration as a goal rather than a demonstrated achievement. | AP2, ACP, x402, A2A, MCP, citations and comparison table. |
| Chapter 3 | Related each technology to a project need; distinguished schema checks from authorization; clarified planned delivery and testing. Added verified proposal resource requirements. | Selected stack, tools, deployment alternatives and development approach. |
| Chapter 4 | Made approval timing, unsuccessful outcomes and the three idempotency cases clearer. Explicitly flagged the local mandate-signing discrepancy. | Exact-term approval, Merchant ownership, one-time execution, audit and FR-17 access boundaries. |
| Chapter 5 | Reworked responsibility explanations and design/implementation qualifications. Added the existing architecture overview after explicit user approval. | All requirements and component responsibilities; conceptual schema cautions; individual diagram references. |
| Chapter 6 | Described what the HTML actually illustrates and what it cannot prove; clarified prototype terminology and remaining UI work. | Eleven screens, their HTML interactions, sample-data status and screenshot figures. |
| Chapter 7 | Connected progress to objectives, made unresolved design choices explicit and retained targets as targets. | Development plan, evaluation matrix, proposal milestone baseline and all numeric thresholds. |
| Appendix A | Corrected the title and clarified assigned versus remaining work. | Five separate member pages and existing ownership; no invented lessons or personal experiences. |
| Appendix B | Improved introductory wording and punctuation in three stories. | All 17 functional requirements, 13 non-functional requirements, 17 stories and their acceptance conditions. |
| Appendix C | Replaced repeated generic slot explanations with short descriptions of the corresponding existing component models. | All 25 frames, figure identifiers C.1-C.25 and member order. |
| Appendix D | Varied repetitive introductory sentences without changing their factual content. | All 22 original embedded image files, byte-for-byte: eleven full screens and eleven enlarged details. |
| Appendix E | Clarified expected evidence and planned measurements. | All dates, twelve scenarios and performance/coverage/recovery thresholds. |

No main section or appendix was deleted or moved to another chapter. The source's 416 main/body-and-appendix paragraphs remain represented in the same order after edits. Five paragraphs were added for the architecture explanation, image, caption and section breaks. The final table of contents adds 22 substantive third-level entries.

## Formatting and references

- Preserved A4 pages, Times New Roman body text at 12 pt, 1.5 body/reference spacing and prescribed margins.
- Set the cover/title project name to 14 pt; retained 18 pt chapter and 12 pt section/subsection headings.
- Added a landscape A4 architecture page and kept Arabic numbering continuous.
- Updated the live contents to include third-level headings. Repeated continuation labels keep their appearance without cluttering the contents.
- Updated the contents, figure list and table list through Microsoft Word.
- Balanced the two reference pages, widened a narrow table column and kept the scenario introduction together.
- Alphabetized the existing 14 references and updated corresponding citations. Added the already-cited AP2 repository URL to its existing entry. No new paper, author, publication date or test result was fabricated.

## Architecture figure

The original component model is supplied unchanged in `Architecture/Existing_Component_Model_Unchanged.drawio`. Its separate report view changes layout, routing, typography and label length for print. All 11 participants/components and all 18 directed dependencies remain. The user and language-model provider remain outside the system boundary. Complete source labels remain in the original and as `sourceLabel` metadata in the report view. This is a condensed view of an existing proposed model, not a newly implemented architecture.

The report view is embedded as Figure 5.1 and supplied as editable draw.io and high-resolution PNG. None of the 25 individual or five combined UML models was modified; the package includes unchanged copies for screen sharing.

## Technical discrepancies and limits

The report now states that the local approved-CheckoutMandate allocation includes Merchant signing, while the cited AP2 v0.2 specification distinguishes the merchant-signed checkout from user-signed mandates. Explicit approval remains mandatory in the local models. Signing identity, protocol-role mapping and wire format still need agreement; the editorial revision does not claim AP2 conformance.

Conceptual foreign keys, helper classes, read-only projections, the single-debit ledger assumption and persistence boundaries remain proposed design choices. No integrated backend or measured evaluation is established by the available prototypes.

The 25 UML spaces remain empty by request. Source model structure and relevant semantics were reviewed; their final in-report scaling and visual notation cannot be verified before insertion. Local files do not prove consistency with uninspected online versions.

## Verification completed

The DOCX opened and exported in native Microsoft Word. Structural comparison confirmed retained original paragraphs, unchanged table contents apart from citation remapping, all original image bytes, 37 figure captions, 9 content-table captions, all requirements/stories and all 14 cited references. All 89 rendered pages were visually reviewed. After the last contents change, its four pages were reviewed again; the other 85 page images matched the inspected export pixel-for-pixel. No new body-text or table clipping was found.

Existing enlarged screenshot crops cut text at their edges, and some dark-interface labels are small at print size. The full screenshots and source images are preserved. These inherited limitations are recorded for team review rather than described as resolved.

SHA-256 checks confirmed that all 89 tracked source files remained unchanged. The archive was checked for corruption and its report files compared with the final local files. See `Validation_Record.json` for counts and explicit limitations.
