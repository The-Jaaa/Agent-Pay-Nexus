from pathlib import Path
import json, csv, zipfile, hashlib
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/AgentPay_Nexus_Interim_Report_Academic_Revision'
QA=ROOT/'tmp/interim_academic_revision'
v=json.loads((OUT/'Validation_Record.json').read_text())

rows=[
 ('A4 paper','Pass','Preserved A4; one landscape A4 page for Figure 5.1.','None.'),
 ('Times New Roman, 12 pt body','Pass','Verified effective styles and PDF text.','Embedded screenshot text retains the source interface typography.'),
 ('18 pt bold chapter headings; 12 pt bold sections/subsections','Pass','Made the heading sizes and black typography explicit; Word preserves equivalent inherited values.','None.'),
 ('1.5 spacing in body and reference entries','Pass','Preserved body spacing and set reference paragraphs to 1.5.','Tables and navigation lists use their existing compact spacing.'),
 ('Left margin 1.5 inches; other margins 1 inch','Pass','Checked all five sections, including the landscape section.','None.'),
 ('Black-and-white presentation','Pass','Preserved monochrome screenshots and added a black-and-white architecture overview. PDF text has no coloured characters.','Small dark screenshot labels still need print review.'),
 ('Cover and title pages','Pass','Project title corrected from 16 to 14 pt; other prescribed elements preserved.','Team should confirm spelling and current institutional details before submission.'),
 ('Verified group, level, year and supervisor','Pass against proposal','Retained AgentOps Group 30, Level 2, 2026 and Ms. Nipuni Chandamali.','No later Faculty notice or identity record independently checked.'),
 ('Unnumbered title page','Pass','Both cover/title pages remain unnumbered.','None.'),
 ('Roman preliminary pages and Arabic main text','Pass','Verified i-viii, followed by 1-79; the landscape page does not restart numbering.','Recheck after inserting diagrams.'),
 ('Page numbers centered at bottom','Pass','Retained centered footer paragraphs in all sections.','None.'),
 ('Abstract at most one page','Pass','Revised abstract remains on physical page 3 only.','None.'),
 ('Abstract covers problem, approach, design and current implementation','Pass','Describes requirements, models and eleven prototypes; makes the prototype limit clear.','None.'),
 ('No citations, abbreviations or future work in abstract','Pass','Removed the future-development passage; checked citation and abbreviation patterns.','Design intentions remain described as design, not achieved execution.'),
 ('Contents includes chapters, sections and subsections','Pass','Updated the live field to three levels, including component subsections and user stories. Repeated continuation labels are excluded.','Update fields after any subsequent edit.'),
 ('Lists of figures and tables','Pass','Native Word refreshed both lists; 37 figure captions and 9 content-table captions retained/registered.','25 figure entries still identify reserved UML frames.'),
 ('Required seven academic content areas','Pass','All seven existing chapters retained with project-specific titles.','None.'),
 ('Every chapter starts with Introduction and ends with Summary','Pass','Checked all seven heading sequences.','None.'),
 ('Arabic chapter and section numbering','Pass','Preserved chapter/section numbering, including 5.4.1-5.4.5.','User-story identifiers remain US01-US17.'),
 ('Related-work comparison and citations','Pass for supplied baseline','Preserved the comparison table and cited primary technical sources. Reworded the integration goal as an intended outcome.','The review is based mainly on specifications/documentation; it is not a comparative empirical study.'),
 ('Technology choices related to project needs','Pass','Explained choices in relation to contracts, approval, state and deployment; added only resource requirements from the proposal.','Versions, provider access and costs require confirmation before implementation.'),
 ('Top-level system design figure and module interactions','Pass','Added approved Figure 5.1 in Section 5.3 from the existing component model; its 11 participants/components and 18 dependencies are preserved.','The overview is a proposed architecture, not evidence of deployment or a finalized physical schema.'),
 ('All individual UML figures inserted and readable','Incomplete by requested design','Preserved all 25 spaces, captions and member order; supplied unchanged editable models and insertion guide.','The 25 UML exports must still be inserted. Their final in-report scaling, arrowheads and labels cannot be validated while frames are empty.'),
 ('Figure/table captions, body references and numbering','Pass for current report','Checked all 37 figure identifiers and 9 table identifiers against body references and the PDF.','Recheck after diagram insertion and pagination changes.'),
 ('Design and implementation remain consistent','Partial / design review needed','Kept backend, persistence, cryptography, integration and evaluation qualified as planned or unproven.','CheckoutMandate signing allocation differs from the cited AP2 v0.2 role model; resolve before claiming conformance.'),
 ('Early implementation details with screenshots in appendix','Pass for current stage','Retained eleven full screens and eleven enlarged details; described local HTML interactions and limits.','Existing detail crops cut labels at their edges; full screenshots remain available. Small interface text needs print/zoom review.'),
 ('Evaluation findings or an evaluation plan','Pass as a plan','Preserved the scenario matrix and all performance, coverage and recovery targets without reporting them as passed tests.','No runtime, security, usability or performance result has been verified.'),
 ('Alphabetic references with square-bracket numbering','Pass','Moved AgentOps before Agile and Microsoft before Model Context Protocol; updated citations consistently.','Publication dates not supplied by web sources were not invented.'),
 ('Every listed reference cited; citations map correctly','Pass','All 14 entries are cited; proposal is now [2], Agile [3], TypeScript [7] and MCP [8].','Pin mutable specification URLs/versions when selecting implementation dependencies.'),
 ("Appendix A titled Individual's Contribution to the Project",'Pass','Corrected the missing apostrophe.','None.'),
 ('One contribution page per student','Pass for layout','Five separate pages retained: printed pages 27-31.','Content requires individual confirmation.'),
 ('Actual personal work, learning, challenges and resolutions','Partial / team confirmation','Preserved assigned ownership and design descriptions without inventing personal experience or completed code.','Each member must confirm actual work and supply truthful personal learning, difficulties and their resolution.'),
 ('Alphabetically named appendices, cited in body','Pass','Appendices A-E retained; B-E are referred to in the main text.','None.'),
 ('Original report and project artifacts preserved','Pass','Compared SHA-256 hashes for 89 source files; original embedded images retained byte-for-byte.','Only a separately named architecture report view was reformatted.'),
 ('Final editable file opens and PDF renders','Pass','Native Word opened, repaginated, updated fields, saved and exported the DOCX. ZIP/XML integrity and PDF extraction passed.','A team print check remains advisable for the supplied screenshot crops.'),
 ('Final visual review','Pass with inherited image limitation','Reviewed all 89 pages at original rendered resolution. After the final contents update, four changed pages were rechecked and the other 85 matched the reviewed images pixel-for-pixel.','No new body/table clipping found; inherited UI crops and missing UML figures prevent an unqualified submission-ready claim.'),
]
with (OUT/'University_Guideline_Compliance_Checklist.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['Guideline requirement','Status','Correction / evidence','Remaining issue']);w.writerows(rows)
lines=['# University guideline compliance checklist','','Reviewed against the supplied eleven-page University of Moratuwa interim report guidelines. Review completed across 19-20 October 2026. Status describes this revised copy, not institutional approval.','','The report is ready for team review. It is not yet cleared for submission: individual UML figures and verified personal contribution accounts are still required, and mandate signing roles need agreement.','','| Guideline requirement | Status | Correction / evidence | Remaining issue |','|---|---|---|---|']
for row in rows:lines.append('| '+' | '.join(s.replace('|','/') for s in row)+' |')
(OUT/'University_Guideline_Compliance_Checklist.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')

summary='''# Revision summary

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
'''
(OUT/'Revision_Summary.md').write_text(summary,encoding='utf-8')

comparison=f'''# Page count comparison

| Version | Physical PDF pages |
|---|---:|
| Approximate length supplied in the request | 81 |
| Actual latest source report inspected | {v['source_pdf_pages']} |
| Revised report | {v['revised_pdf_pages']} |
| Change from the actual source | +{v['revised_pdf_pages']-v['source_pdf_pages']} |

The revised report has two unnumbered cover/title pages, eight Roman-numbered preliminary pages and 79 Arabic-numbered pages. The landscape architecture figure is Arabic page 15.

The three-page increase reflects clearer explanations and wrapping, plus the approved architecture figure and its explanation. It does not result from a new report or an arbitrary page target. The 25 individual diagram spaces, eleven full interface screenshots, eleven enlarged details, five contribution pages, all tables and appendices remain.

Approximate whitespace counts are {v['source_words_approx']:,} for the source and {v['revised_words_approx']:,} for the revision. This method includes paragraph/table text and cached contents/lists, excludes headers/footers, and differs from Microsoft Word's word-count statistic. Adding the subsection entries to the contents also increases this count.

Page counts will change again when the team inserts the 25 UML exports or revises contribution statements. Update Word fields and regenerate the PDF after that work.
'''
(OUT/'Page_Count_Comparison.md').write_text(comparison,encoding='utf-8')

manual='''# Manual verification before submission

The editing and artifact checks are complete. The following matters require project evidence or a team decision and are not certified by this revision.

1. **Insert the 25 individual UML figures.** Appendix C currently contains the requested spaces, not diagram images. Use the insertion guide and unchanged editable files in `Individual_UML`. Review final arrowheads, guards, cardinalities and text at the intended print size. No overall use-case/class/sequence/ER spaces were reintroduced.
2. **Confirm all five personal contribution accounts.** Printed pages 27-31 currently describe proposal ownership and existing design topics. Each member must verify completed work, add their actual learning and challenges, explain how they addressed those challenges, and remove anything they cannot attest to. Assigned equal effort is not a measured contribution percentage. No personal experience was invented.
3. **Resolve mandate signing roles.** Section 4.3 and Section 7.3 flag the discrepancy between the local Merchant-signing allocation for approved CheckoutMandate and AP2 v0.2 user-signed mandate roles. Preserve the distinction between merchant-signed checkout evidence and approved authority, and agree the signing identity and wire format before claiming protocol compliance or implementing it. The report does not silently correct the UML.
4. **Confirm conceptual schema decisions.** Physical foreign keys, approval references, mandate subtype storage, audit projections, cross-service data ownership, request hashes, the single-debit ledger assumption and transaction boundaries are candidates. They are not confirmed database migrations or deployed structures.
5. **Retain evidence for implementation claims.** The available evidence supports UML/design and eleven HTML prototypes with local simulations. It does not establish implemented backend APIs, persistent payment execution, cryptographic verification, operational append-only audit storage, measured health, deployment or integrated journeys. Add such claims only when runnable artifacts and records support them.
6. **Do not present evaluation targets as results.** The 25-user/two-second/95% performance target, 75% critical-backend statement-coverage target and ten-minute recovery target remain unmeasured. T01-T12 are proposed scenarios. Record environment, fixtures, responses, state, assertions, concurrency and failures when tests are run.
7. **Review screenshot print quality and terminology.** Printed pages 66-76 preserve all original full screenshots and enlarged crops. Some crops cut labels at the edges; some full-screen labels are small and dark. Inspect the source images at full resolution and select cleaner details if needed before printing. The full views preserve context. Early mandate, verified, healthy, ledger and receipt labels remain sample UI states, not proof of implementation. The separate component overview can be zoomed through its editable source for screen sharing.
8. **Confirm current identity and schedule details.** Names, index numbers, Level 2, Group 30, year and supervisor follow the final proposal. Faculty deadlines remain the proposal baseline. The proposal and supplied evaluation guidance disagree on assessment weighting; the report intentionally states no weighting. No later Faculty notice was independently verified.
9. **Pin references and protocol versions.** All 14 bibliography entries are cited and their existing official source locations were checked. Mutable latest/main URLs do not pin an implementation version. No missing publication metadata was invented. Confirm any additional department-specific bibliography instruction before submission.
10. **Online and sharing limits.** Inaccessible Lucidchart revisions were not independently validated. No report or diagram has been published online. Local copies do not establish that public sharing links or permissions work.
11. **Authorship and permitted assistance.** This revision remains AI-assisted editing. A detector score would not establish compliance with your course rules or independent authorship. Apply the university's actual requirements and ensure the submitted content is work the team can truthfully own and explain. No detector evasion was attempted.
12. **Refresh the final report after team edits.** Update the contents, figure/table lists and other fields in Word, export a new PDF, check the pages and repackage the files. The supplied 89-page PDF matches the supplied DOCX at delivery; it will not automatically track later edits.
'''
(OUT/'Manual_Verification_List.md').write_text(manual,encoding='utf-8')

readme='''# AgentPay Nexus revised interim report

Open `AgentPay_Nexus_Interim_Report_Revised.docx` to edit or `AgentPay_Nexus_Interim_Report_Revised.pdf` to review. The final report is 89 pages; the inspected source was 86 pages. Original source files were preserved.

The writing has been revised across all seven chapters. The approved component architecture is embedded in Chapter 5. Appendix C retains 25 individual UML spaces.

## Read before submission

This is a complete editorial revision for team review, not unconditional submission clearance. The empty UML frames, personal contribution evidence, mandate-signing discrepancy and inherited screenshot-crop readability issues still require attention.

- [University guideline checklist](University_Guideline_Compliance_Checklist.md) and spreadsheet-readable `.csv`
- [Revision summary](Revision_Summary.md)
- [Actual page count comparison](Page_Count_Comparison.md)
- [Manual verification list](Manual_Verification_List.md)
- [Individual diagram insertion guide](UML_Insertion_Guide.md)

`Individual_UML` contains unchanged copies of 25 individual editable draw.io files, their 25 existing PDFs and five combined five-page draw.io files. `Architecture` contains the unchanged existing component model and the separately formatted report overview. `Validation_Record.json` records completed checks and limits.

No online Lucidchart version, production deployment or measured system result is certified by this package.
'''
(OUT/'START_HERE.md').write_text(readme,encoding='utf-8')

# Preserve the final source hash evidence and the revision checklist internally;
# a concise machine-readable record accompanies the deliverables.
hashes=json.loads((QA/'source_hashes.json').read_text())
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in hashes.items())
archive=ROOT/'output/AgentPay_Nexus_Interim_Report_Academic_Revision_Final.zip'
assert not archive.exists(),'Preserve any previous final package'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
 for p in sorted(OUT.rglob('*')):
  if p.is_file():z.write(p,p.relative_to(OUT).as_posix())
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 for name in ['AgentPay_Nexus_Interim_Report_Revised.docx','AgentPay_Nexus_Interim_Report_Revised.pdf']:
  assert z.read(name)==(OUT/name).read_bytes()
 assert len([n for n in z.namelist() if n.startswith('Individual_UML/') and n.endswith('.drawio')])==30
 assert len([n for n in z.namelist() if n.endswith('/00_All_Five_Diagrams.drawio')])==5
 print('ZIP files',len(z.namelist()))
print('ZIP',archive)
print('Bytes',archive.stat().st_size)
print('SHA256',hashlib.sha256(archive.read_bytes()).hexdigest())
