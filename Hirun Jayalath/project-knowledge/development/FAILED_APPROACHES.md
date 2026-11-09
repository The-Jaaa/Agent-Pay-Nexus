# Failed, superseded and limited approaches

| Approach or experience | Evidence and disposition |
|---|---|
| One person owns all integration/deployment/security | Workload conversation identified a bottleneck and unfair difficulty. User requested shared integration/deployment; Audit became a separate component and Bank/Audit owners were swapped. Preserve the old allocations as historical. |
| Claim code behavior from a proposal-only stage | Earlier user explicitly said the software was not implemented. UML/report discussions were then proposal-driven. A later generated MVP is separate evidence. |
| Cart Mandate terminology | Early assistant interpretations used Cart Mandate/CheckoutMandate interchangeably. Later explicit user correction established Checkout Mandate as the proposal term. Keep older claims in history; use current term in new work. |
| Checkout always creates a Checkout Mandate | Use-case `Create Checkout <<include>> Create & Sign Checkout Mandate` incorrectly made consent evidence automatic. Corrected to approved-purchase behavior after Wallet review. |
| Repeated requests always re-execute, or replay is rejected indiscriminately | Later Bank UML corrections require matching key/request to return stored result without another ledger effect; same key/different request rejects. Merchant still needs its own once-only completion guard. |
| State-machine recovery invented from Pending | Audits treated Pending as terminal for the modeled attempt because continuation was unspecified. No unsupported retry/revocation/consumption states were to be invented for CheckoutMandate. |
| Repeated diagram recreation and image-only results | Class/sequence history records draft proliferation, imported-picture complaints, text clipping, hidden/incorrect arrows and connector routing. Later requests demanded editable diagrams and targeted corrections preserving validated content. |
| Lucid free-document limit | User refused creating another document if it made existing documents view-only; existing multi-page state document was reused. Online access and view-only status limited some later validations. |
| Early EER overmodeling | Corrected artifacts removed unsupported KYC/card/settlement/autonomous-agent concepts and renamed CART when it actually represented CHECKOUT. These conceptual changes do not automatically migrate the physical MVP schema. |
| `pdfinfo`/`pdftotext` on PATH | Stored tool output shows the commands were unavailable; bundled Python PDF tooling was used. Some old projected text has replacement characters. |
| Incremental signed-PDF writer construction | Proposal session shows `PdfWriter(clone_from=..., incremental=True)` failed with FileNotFoundError; using `fileobj` succeeded for that installed version. Earlier bytes/signature widget were preserved, but changed content required re-signing. |
| Treating Figma prototypes as completed backend work | Historical report and teaching chats distinguish clickable screens from real verification/payment/storage behavior. Earlier 11 Stitch images also differed from later Figma designs. |
| Presenting an illustrative generated Gantt chart as the report schedule | The recovered “Find SRC Page” chat says its August 2026 ending conflicted with the uploaded Interim Report's stated schedule through March 2027. Verify the original report before presenting any dates; this was an assistant correction, not a fresh source-document validation. |
| Docker/Choreo validation | Original implementation report explicitly states Docker was unavailable; deployment was not tested. The configuration files are not deployment evidence. |

These are historical findings or present limitations, not permission to redo or delete their original artifacts. Source IDs and full text are linked from the conversation index; correction scripts and change reports are preserved under supporting artifacts.
