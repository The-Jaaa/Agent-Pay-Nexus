# Decision log

Entries retain superseded interpretations. Dates are recorded source dates or periods, not invented approval timestamps. Future changes should append a dated decision referencing what they supersede.

| Period | Decision / change | Reason and current status | Evidence |
|---|---|---|---|
| 13 Aug 2026 | Explore AP2 reference demo and WSO2-assisted stack | Mentor suggested an end-to-end payment-agent demo. React and Flutter, multiple agent/identity products and protocols were suggestions. These are not all required or implemented. | `019ffc8a-5ad9-7812-b71c-1bbb77eaf7c0` |
| Aug–Sep 2026 | Early Bank/integration allocation | Udeshika initially owned Bank; Kamburawala integration/deployment. **Superseded** after workload concerns. | `01a025fb-4e78-7102-9884-ffa1070a0873` |
| Aug–Sep 2026 | Five full-stack components; integration/deployment shared | User required balanced workload and frontend/backend/database participation from everyone. Audit became its own component rather than one person owning all integration. | Same workload transcript; current WORK_DISTRIBUTION |
| Aug–Sep 2026 | Bank/Audit owners exchanged | User explicitly requested exchange. Current Audit: Udeshika; Bank: Kamburawala. Other three component owners retained. | Same workload transcript |
| Sep 2026 | Choreo proposed, Docker Compose fallback retained | WSO2 might supply deployment tooling; access/availability uncertain. **Intention**, no deployment proof. | `01a0afce-5c81-74f3-a814-9fb59b9da12a` |
| Sep–Oct 2026 | Proposal governs conceptual diagrams at pre-implementation stage | User corrected assumption that software was already implemented. Do not reverse-engineer nonexistent code into that milestone. | Workload transcript |
| Sep–Oct 2026 | Reuse existing Lucid document rather than trigger free-plan view-only restrictions | User rejected new document creation that would affect existing editability. Historical account constraint, not a permanent software requirement. | Workload/state-diagram transcript |
| Sep–Oct 2026 | Pending terminates the modeled attempt | No subsequent recovery/retry behavior specified. Preserve uncertainty; this does not define production recovery. | State audits in workload transcript; requirement-analysis ambiguities |
| Sep–Oct 2026 | CheckoutMandate formal terminology replaces Cart Mandate | Earlier assistant synonym/proposal interpretation was **superseded** by explicit user correction. Preserve both historical records. | Workload terminology-only correction requests |
| Oct 2026 | Mandate creation follows explicit approval, not checkout creation alone | Automatic include relationship misrepresented consent; corrected approved-purchase use case. | Workload transcript; `output/use_case` snapshot; correction script |
| Oct 2026 | Preserve validated diagram content and make focused corrections | Avoid draft proliferation, loss of editability and unrequested model changes. Strong recurring user constraint for diagram work. | Class/sequence/contribution conversations |
| Oct 2026 | Matching key+request replays; conflicting reuse rejects | Prevent duplicate financial effects while allowing safe retries; Merchant has a separate once-only completion responsibility. | Contribution conversation; IDEMPOTENCY_CHANGE_REPORT |
| Oct 2026 | Audit events require explicit outcome | Targeted correction adds outcome attribute; coverage claims remain design-level until tested. | FINAL_VALIDATION_REPORT and contribution conversation |
| Oct 2026 | AP2 v0.2.0 role correction materials | Merchant-signed Checkout JWT versus user-authorized evidence responsibilities were refined. Production credential/key custody remains unresolved. **Do not conflate local HMAC demo with conformance.** | AP2_Corrected_Final artifacts and contribution conversation |
| 22 Oct 2026 | One FastAPI backend, five bounded API areas | Runnable shared integration baseline; service splitting postponed until boundaries/access are finalized. | Application README/implementation report/source |
| 22 Oct 2026 | SQLite default, PostgreSQL Compose configuration | Enable local execution without a database installation while preserving PostgreSQL-compatible ORM models. | Application README/database.py/Compose |
| 22 Oct 2026 | Demo HMAC keys, configurable Trusted Surface key reference | Concrete production signer/key custody is a team/WSO2 decision. | security.py, README and validation report |
| 22 Oct 2026 | Generated baseline is not student authorship evidence | Each student must create genuine commits/PRs for their own subsequent work. | WORK_DISTRIBUTION and implementation conversation |
| Oct 2026 | Figma prototype and MVP must be reported separately | Prototype interactions do not establish backend or security behavior. | 2FA/viva and both ChatGPT conversations |
| 29 Oct 2026 | New private personal backup repository | User clarified no personal repository existed and authorized creation. Existing shared team repository remains separate and unchanged. | Current chat addendum and SESSION_HANDOVER |
| 29 Oct 2026 | Preserve original visible records with explicit coverage/redactions | Maximum recoverable project knowledge without exporting credentials, internal engine data or unreviewed private binaries. No zero-loss guarantee. | Archive manifests, missing-record ledger and privacy report |

## Decisions still needed

Production credential/signing custody; exact AP2 schema/version implementation contract; physical schema agreement versus conceptual ER variants; pending continuation and timeout; changed-price/expiry restart rules; reservation/fulfillment-failure recovery; complete role matrix; concurrent transaction strategy; managed deployment access; and current assessed individual responsibility where teaching contexts differ. These are unresolved, not implied approvals.
