> **Attribution:** Entries marked **Assisted work** document work performed with AI coding tools, including work generated or implemented by those tools. The historical tool and model names are preserved in Git revision `1eca5c6`.

### [2026-09-21 22:33 UTC+05:30] — Sample Entry

**User:** Example User  
**Agent:** Example Agent\
**Model:** Example Model\
**Type:** Informational  
**Status:** Informational

**Context:**  
This sample shows the metadata and structure used for entries in the shared project log.

**Entry:**  
Sample content only. Replace or remove this example when the first real project entry is added.

**Files / Components Affected:**  
- N/A

**Decisions:**  
- None.

**Action Items / Next Steps:**  
- None.

**Notes for Other Contributors:**\
- None.

### [2026-11-09 13:03 UTC+05:30] — Import Hirun Jayalath project backup

**User:** Hirun Jayalath (`hirunjayalath`)  
**Agent:** Assisted work\
**Model:** Recorded in prior revision\
**Type:** Update  
**Status:** Completed

**Context:**  
Hirun requested that his existing private AgentPay Nexus backup be placed in this shared private repository under his name. The team repository previously contained only the shared coordination files.

**Entry:**  
Copied all 930 tracked files from private backup commit `6bd06d0cb2c06adadbae3d27a6a31bc931f06454` into `Hirun Jayalath/`, preserving their bytes. The imported archive indexes 15 relevant assisted-development conversations (11 from one coding assistant and 4 from another) and documents known gaps. The existing root `AGENTS.md`, `Knowledge.md`, and `README.md` were preserved; only a link was appended to the root README and this entry was appended to the log. Copy validation compared SHA-256 for every imported file. The source backup privacy/archive scan reported zero recognized secret/contact patterns and no unreviewed binaries. No application behavior was changed or implementation tests rerun for this import.

**Files / Components Affected:**  
- `Hirun Jayalath/`  
- `README.md`  
- `Knowledge.md`

**Decisions:**  
- Keep the shared root coordination protocol and chronological log as the team entry point. The nested backup is a preserved source snapshot; its historical GitHub upload receipts refer to Hirun's personal backup repository.

**Action Items / Next Steps:**  
- [x] Copy and hash-verify the committed backup under Hirun's name.
- [ ] Recover the missing original rollouts, external chats, and design/media exports listed in `Hirun Jayalath/project-knowledge/chat-history/missing-conversations.md` when available.
- [ ] Verify the actual application state and tests before new feature work.

**Notes for Other Contributors:**\
The nested backup includes its own `AGENTS.md` and `CLAUDE.md` for that snapshot. Follow this repository's root `AGENTS.md` for shared coordination and append future team work to this root log. The current coding-assistance conversation was captured only to a fixed in-progress cutoff, so later messages need a subsequent export.


### [2026-11-22 06:34 UTC+05:30] — Recreate AgentPay Nexus conceptual diagrams

**User:** Sathira Vikasitha  
**Agent:** Assisted work\
**Model:** Recorded in prior revision\
**Type:** Implementation  
**Status:** Completed

**Context:**  
Sathira requested corrected copies of the five component diagram files in a new contributor folder.

**Entry:**  
Recreated all 25 editable Draw.io pages. Aligned the Merchant and Wallet branches so a Merchant rejection after signing blocks PaymentMandate submission and requires a fresh review. Clarified the proposed Shopping Agent, Audit, and Mock Bank behavior and added an MVP comparison note to every page.

**Files / Components Affected:**  
- `sathira vikasitha/` (five Draw.io files)
- `Knowledge.md`

**Decisions:**  
- The revised Merchant conceptual ER requires a cart for every checkout.
- The revised bank conceptual design retains one terminal transaction per payment mandate. A recorded decline requires a new mandate for fresh authorization. An eligible replay returns the stored result.

**Action Items / Next Steps:**  
- [x] Validate XML, page names, unique cell IDs, and cell references across all five files.

**Notes for Other Contributors:**\
The diagrams are proposed designs. No application code changed. Draw.io rendering and application tests were not run.

### [2026-11-22 06:43 UTC+05:30] — Copy the full project into Sathira's folder

**User:** Sathira Vikasitha  
**Agent:** Assisted work\
**Model:** Unknown / not exposed\
**Type:** Implementation  
**Status:** Completed

**Context:**  
Sathira requested the complete tracked Hirun Jayalath snapshot with the previously corrected diagrams in the same contributor folder.

**Entry:**  
Copied all 931 tracked files and installed the five corrected Draw.io files from commit `5511c50` at `agentpay-nexus/docs/uml/` in the copy. Verified each copied path, mode and Git object hash against the source tree or the corrected diagram blobs.

**Files / Components Affected:**  
- `sathira vikasitha/`
- `Knowledge.md`

**Decisions:**  
- Place the corrected files in the copied project's existing UML directory. Keep archived diagrams and application source byte-identical to the source snapshot.

**Action Items / Next Steps:**  
- [x] Verify the complete copied tree and the five replacements.

**Notes for Other Contributors:**\
The diagram corrections describe the proposed design. Application tests were not run for this copy.

### [2026-12-03 18:32 UTC+05:30] — Shorten the agent examples
**User:** Hirun Jayalath | **Agent:** Assisted work | **Model:** Recorded in prior revision | **Type:** Update | **Status:** Completed

**Update:**  
Shortened the example agent list in AGENTS.md; no rule changes.

**Next:**  
None.

### [2026-12-03 19:14 UTC+05:30] — Apply UML fixes A1–A7 and copy project to Sanduni

**User:** Hirun Jayalath  
**Agent:** Assisted work\
**Model:** Recorded in prior revision\
**Type:** Implementation  
**Status:** Completed

**Context:**  
Hirun requested the first group of UML fixes and a full project copy in `Sanduni/`, based on Sathira's tracked `agentpay-nexus` project.

**Entry:**  
Applied A1–A7 to the shared diagrams and included them in the Sanduni project copy. Parsed all five diagrams in both locations, verified diagram IDs, and checked that the other copied files match the source contents.

**Files / Components Affected:**  
- `docs/uml/`
- `Sanduni/`
- `Knowledge.md`

**Decisions:**  
- Use the shared UML folder as the source for the Sanduni diagram copies. Preserve existing IDs except for the two stray cells explicitly deleted by A1 and A2.

**Action Items / Next Steps:**  
- [x] Verify both sets of diagrams and the copied project.
- [ ] Review the diagrams in draw.io.
- [ ] Start Part B after Part A is merged.

**Notes for Other Contributors:**\
The Sanduni copy contains the tracked project subtree. Visual layout has not been verified in draw.io. Parts B–D remain pending.

### [2026-12-03 19:18 UTC+05:30] — Align UML modules with the agreed checkout and payment routes

**User:** Hirun Jayalath  
**Agent:** Assisted work\
**Model:** Recorded in prior revision\
**Type:** Implementation  
**Status:** Completed

**Context:**  
Part A is merged. Hirun requested Part B using the agreed D1–D3 routing and checkout decisions.

**Entry:**  
Applied B1–B17 to the shared UML and synchronized the UML files in the Sanduni project copy. Parsed all five diagrams in each location, verified cell ID preservation with the plan's explicit deletions, and checked checkout, mandate and payment arrow directions and order.

**Files / Components Affected:**  
- `docs/uml/`
- `Sanduni/docs/uml/`
- `Knowledge.md`

**Decisions:**  
- Apply D1–D3 as agreed and mirror the shared diagram updates in Sanduni.

**Action Items / Next Steps:**  
- [x] Apply and verify B1–B17.
- [ ] Review layout in draw.io.
- [ ] Start Part C after Part B merges.

**Notes for Other Contributors:**\
The original personal project archives and application code were outside this change.

### [2026-12-03 19:21 UTC+05:30] — Add administrator and demo-control use cases

**User:** Hirun Jayalath  
**Agent:** Assisted work\
**Model:** Recorded in prior revision\
**Type:** Implementation  
**Status:** Completed

**Context:**  
Part B is merged. Part C covers the administrator role and demo controls described in requirements FR-01 and FR-17.

**Entry:**  
Added the Administrator and use cases for demo-data management, mock identity and role verification, and service-status inspection. Linked inspection to existing health monitoring. Parsed all five diagrams in both locations and verified cell IDs.

**Files / Components Affected:**  
- `docs/uml/04_Udeshika_Audit.drawio`
- `docs/uml/CHANGES.md`
- `Sanduni/docs/uml/`
- `Knowledge.md`

**Decisions:**  
- Reuse the existing health use cases for administrator inspection.

**Action Items / Next Steps:**  
- [x] Apply and verify C1.
- [ ] Review the diagram in draw.io.
- [ ] Start Part D after Part C merges.

**Notes for Other Contributors:**\
The updated Audit UML is also in the Sanduni project copy. No application behavior changed.

### [2026-12-03 19:23 UTC+05:30] — Attach loose UML connectors

**User:** Hirun Jayalath  
**Agent:** Assisted work\
**Model:** Recorded in prior revision\
**Type:** Implementation  
**Status:** Completed

**Context:**  
Parts A–C are merged. Hirun requested Part D to attach the remaining loose arrows in the shared diagrams and keep the Sanduni copy current.

**Entry:**  
Attached the fourteen planned Use Case, ER and Activity edges and removed their detached endpoint points. Preserved all IDs and verified that Sequence and Class pages are byte-identical to their Part C versions. The automated acceptance checks passed in the shared UML and the Sanduni diagrams are synchronized.

**Files / Components Affected:**  
- `docs/uml/`
- `Sanduni/docs/uml/`
- `Knowledge.md`

**Decisions:**  
- Use exactly the source and target IDs specified for D1–D14.

**Action Items / Next Steps:**  
- [x] Attach the fourteen connectors and complete automated acceptance checks.
- [ ] Open all five diagrams in draw.io and confirm that shapes and text fit.

**Notes for Other Contributors:**\
The human visual review listed in Section 4 is pending.

### [2026-12-03 19:35 UTC+05:30] — Adjust UML layout after draw.io rendering

**User:** Hirun Jayalath  
**Agent:** Assisted work\
**Model:** Recorded in prior revision\
**Type:** Update  
**Status:** Completed

**Context:**  
Hirun asked the coding assistant to take over the visual check after Parts A–D merged.

**Entry:**  
Rendered all 25 pages locally with draw.io. Adjusted the Shopping Agent use-case and activity boundaries, moved the Constraints note clear of its connector, enclosed the added Agent lifeline within the Wallet sequence fragments, and corrected call-arrow styles. Updated the shared and Sanduni copies together.

**Files / Components Affected:**  
- `docs/uml/`
- `Sanduni/docs/uml/`
- `Knowledge.md`

**Decisions:**  
- Preserve all cell IDs, labels and connector endpoints while adjusting visual layout and call-arrow styling.

**Action Items / Next Steps:**  
- [x] Render all 25 pages and inspect the layout.
- [x] Rerender the updated pages and confirm XML, IDs and mirror parity.

**Notes for Other Contributors:**\
The coding assistant performed the draw.io review at Hirun's request. A separate human sign-off is not recorded.

### [2026-12-03 19:55 UTC+05:30] — Record formal UML human sign-off

**User:** Hirun Jayalath  
**Agent:** Assisted work\
**Model:** Recorded in prior revision\
**Type:** Update  
**Status:** Completed

**Context:**  
Hirun confirmed that he reviewed and approved the UML fix plan and instructed the coding assistant to record his message as formal human sign-off.

**Entry:**  
Recorded Hirun's approval in both UML changelogs and closed the human review item in Section 4 of the plan. The approved implementation is on `main` through `00afc2c`, covering Parts A–D and the rendered layout follow-up. Rechecked XML parsing across all 25 pages, all 185 applicable connectors, all 39 changelog items, and byte-for-byte parity between the shared and Sanduni diagrams.

**Files / Components Affected:**  
- `docs/uml/CHANGES.md`
- `Sanduni/docs/uml/CHANGES.md`
- `Knowledge.md`

**Decisions:**  
- Treat Hirun's approval in the project conversation as the formal human sign-off for the completed UML plan.

**Action Items / Next Steps:**  
- [x] Record formal human approval.
- [x] Verify the approved implementation and its Sanduni mirror on `main`.

**Notes for Other Contributors:**\
This entry supersedes earlier notes that listed human sign-off as pending.

### [2026-12-04 00:38 UTC+05:30] — Draft P0.1 API contracts for module-owner review

**User:** Hirun Jayalath  
**Agent:** Assisted work\
**Model:** Recorded in prior revision\
**Type:** Decision  
**Status:** In Progress

**Context:**  
Hirun delegated preparation of the P0.1 contract while the Build Step 1 review in issue #22 remained open. The five module owners' agreement on Sections 4 and 5 has not yet been recorded.

**Entry:**  
Documented the proposed implementation baseline for Sections 4.1–4.6 and the five Section 5 decisions. Cross-checked the existing route shapes against the Sanduni baseline. Verified that all 30 target endpoints have request and response examples and that all 64 JSON examples parse. This is a documentation-only change.

**Files / Components Affected:**  
- `docs/API_CONTRACTS.md`
- `Knowledge.md`

**Decisions:**  
- Use one FastAPI app with five module routers and one React app with module-owned pages. Start request understanding with deterministic rules.
- Use synchronous Bank-to-Wallet payment results and Wallet-to-Merchant forwarding. Propagate trace IDs in `X-Trace-Id`.
- Propose the fixed Audit event list, normalized module health probes and a UTC day for the Mock Bank daily limit.
- Defer the deployment target and deadline pending confirmation with the lecturer or WSO2.

**Action Items / Next Steps:**  
- [x] Prepare the P0.1 contract and validate its examples.
- [ ] Obtain review from all five module owners and resolve any amendments before merging.

**Notes for Other Contributors:**\
The contract defines target behavior for subsequent implementation. Use issue #22 and the review PR to confirm team decisions. Backend and frontend tests were outside this documentation change.

### [2026-12-04 01:08 UTC+05:30] — Sync API contracts into Sanduni
**User:** Hirun Jayalath | **Agent:** Assisted work | **Model:** Recorded in prior revision | **Type:** Update | **Status:** Completed

**Update:**  
Copied the merged P0.1 contract from `docs/API_CONTRACTS.md` to `Sanduni/docs/API_CONTRACTS.md` byte for byte. Verified that Sanduni's project files and UML already match their sources. PR #23 merged at Hirun's direction before the five team reviews were recorded, superseding the merge prerequisite noted in the preceding entry.

**Next:**  
Use the shared contract as the source for any later Sanduni sync. Deployment target and deadline remain deferred.

### [2026-12-04 01:20 UTC+05:30] — Split the Sanduni app into module-owned files

**User:** Hirun Jayalath  
**Agent:** Assisted work\
**Model:** Recorded in prior revision\
**Type:** Implementation  
**Status:** Completed

**Context:**  
Build Step 2 calls for a shared structural refactor before implementing new API behavior. The Sanduni project is the working copy.

**Entry:**  
Moved existing FastAPI handlers into five module routers and retained `app.main:app` as the entry point. Moved the five React panels into module folders and kept navigation in the app shell. Compared the 41 backend function definitions and five frontend panel bodies with the baseline. OpenAPI matched exactly across all 27 current operations. Four backend tests and one frontend test passed before and after, and both frontend builds succeeded.

**Files / Components Affected:**  
- `Sanduni/backend/app/`
- `Sanduni/frontend/src/`
- `Knowledge.md`

**Decisions:**  
- Keep existing routes, requests, responses, database models and the current demo flow during the split.
- Keep shared projections and startup fixtures reusable by the new routers.

**Action Items / Next Steps:**  
- [x] Split module files and verify runtime and API parity.
- [ ] Review this structural change before implementing the target API contracts.

**Notes for Other Contributors:**\
The installed Node version produced engine warnings for some existing frontend dependencies. The frontend checks still passed. The backend test client emitted the same dependency deprecation warning before and after the refactor.

### [2026-12-04 02:53 UTC+05:30] — Implement approved API contracts in Sanduni

**User:** Hirun Jayalath  
**Agent:** Assisted work\
**Model:** Recorded in prior revision\
**Type:** Implementation  
**Status:** Completed

**Context:**  
Hirun confirmed all five module owners approved the P0.1 contract on PR #23 and requested implementation in the Sanduni project.

**Entry:**  
Implemented the 30 contract operations and connected the Shopper and Wallet UI. The Agent parses shopping intent and creates a Merchant cart and signed checkout. Wallet verifies the evidence, gets Merchant verification through the Agent, authorizes with Mock Bank and forwards the result for one-time order completion. Added UTC daily limits, trace correlation, authorized and redacted audit events, measured health probes and scenario G.

**Files / Components Affected:**  
- `Sanduni/backend/`
- `Sanduni/frontend/src/`
- `Sanduni/.env.example`
- `Sanduni/docker-compose.yml`
- `Sanduni/README.md`, `Sanduni/WORK_DISTRIBUTION.md`, and `Sanduni/IMPLEMENTATION_VALIDATION.md`
- `Knowledge.md`

**Decisions:**  
- Keep module calls in one FastAPI process and complete the new approval flow in one database transaction.
- Maintain existing demo records and authenticated compatibility paths while the workflow uses checkout snapshots and typed contracts.
- Configure credentials for external module HTTP calls on the server. The Audit Console uses the configured administrator token.

**Action Items / Next Steps:**  
- [x] Implement and verify the approved behavior across all five Sanduni modules.
- [x] Run the 20 backend tests, two frontend tests, production build and live SQLite HTTP smoke check.
- [ ] Confirm the deployment target and validate the PostgreSQL Compose runtime when deployment is scheduled.

**Notes for Other Contributors:**\
The backend retained its existing test-client dependency warning. Docker was unavailable on the validation host. The deployment decision remains deferred.

### [2026-12-05 20:11 UTC+05:30] — J1 request understanding

**User:** Hirun Jayalath  
**Agent:** Assisted work\
**Model:** Recorded in prior revision\
**Type:** Implementation  
**Status:** Completed

**Context:**  
The Build Step 2 template left the task ID blank. The coding assistant selected J1 as the single task based on the earlier recommendation and the existing Shopping Agent implementation.

**Entry:**  
Extended the deterministic parser to recognize common quantity introductions, decimal and grouped budgets, multiple caps and alphanumeric product terms. Verified that the session stores the same parsed constraints it returns. Logged request validation and session creation failures through the shared audit helper using the existing event allowlist and trace ID.

**Files / Components Affected:**  
- `Sanduni/backend/app/routers/shopping.py`
- `Sanduni/backend/tests/shopping/test_request_understanding.py`
- `Knowledge.md`

**Decisions:**  
- Use the lowest stated budget and preserve explicit shopper constraints within the approved response shape.
- Audit failed session requests with the error code and trace while omitting the request body.

**Action Items / Next Steps:**  
- [x] Verify eight sentence examples and session persistence and audit behavior.
- [x] Compare the generated OpenAPI and run all backend and frontend tests.
- [ ] Obtain a module-owner review before merging.

**Notes for Other Contributors:**\
OpenAPI matched the baseline exactly. Pytest reported 32 passes and the existing test-client deprecation warning. Vitest reported two passes. The connected GitHub account will open the PR for review.

### [2026-12-06 21:29 UTC+05:30] — J6 Shopping Agent workspace (Assistant and Activity)

**User:** Hirun Jayalath  
**Agent:** Assisted work\
**Model:** Unknown / not exposed\
**Type:** Implementation  
**Status:** Completed

**Context:**  
Build Step 2 task J6 replaces the basic Shopper form with the Assistant and Activity views from Figma screens 01 and 02, and shows the rejected, pending and completed outcomes required by UML fix A7. Tasks J1 to J5 and J7 were already merged.

**Entry:**  
Rebuilt the Shopper workspace as two views. The Assistant shows each request as a conversation turn with the agent's understood keywords, price limit and quantity, the matching offers with stock checks, and a checkout summary that totals the selected offer against the limit before calling `select` and opening the Secure Wallet. Clarification, no-match and API error messages are shown in place. The Activity view shows the current request, the progress timeline with friendly step labels, an outcome banner for completed, approved, pending, rejected, payment-rejected, clarification and no-match states, and a table of past requests from this browser session. Activity refreshes every four seconds while a decision is pending. Request history is kept in `sessionStorage` and saved synchronously, because opening the Wallet unmounts the Shopper workspace. The views use only the approved API contract, so no backend or contract change was needed.

**Files / Components Affected:**  
- `Sanduni/frontend/src/shopper/Shopper.tsx`
- `Sanduni/frontend/src/shopper/Assistant.tsx`
- `Sanduni/frontend/src/shopper/Activity.tsx`
- `Sanduni/frontend/src/shopper/StatusChip.tsx`
- `Sanduni/frontend/src/shopper/model.ts`
- `Sanduni/frontend/src/shopper/shopper.css`
- `Sanduni/frontend/src/shopper/Shopper.test.tsx`
- `Sanduni/frontend/src/App.test.tsx`
- `Sanduni/README.md`
- `Knowledge.md`

**Decisions:**  
- Session status in the UI is derived from the latest recognised progress step, so the Shopper does not need a new endpoint.
- A search that returns no offers is shown as "No match" rather than "Offers ready".
- Follow-up refinements ("cheaper", "show another one") from the earlier Figma screens remain out of scope, as recorded in `FIGMA_vs_UML.md` F6.

**Action Items / Next Steps:**  
- [x] Add Shopper tests and update the shared App test for the select-then-review flow.
- [x] Run Vitest (10 passed), the TypeScript build and the production build.
- [x] Run the live app (SQLite) in a browser: completed purchase, clarification, no match, rejection, and a daily-limit decline; no console errors.
- [ ] Module-owner review before merging.

**Notes for Other Contributors:**\
The request parser treats unknown words such as "hello there" as product keywords, so such a request returns no offers instead of a clarification. That is parser behaviour from J1 and was left unchanged. Progress rows do not carry the bank's decline reason, so the Activity view reports a payment rejection without the reason.

### [2026-12-06 21:36 UTC+05:30] — Shopping Agent ignores greetings and conversational filler
**User:** Hirun Jayalath (Shopping Agent owner) | **Agent:** Assisted work | **Model:** Unknown / not exposed | **Type:** Bug | **Status:** Completed

**Update:**  
A request such as "hello there" was read as the product keywords `hello`, `there`, so the agent searched the catalogue and reported "No match" instead of asking for clarification. Because every keyword must match a product, filler such as "can you get me headphones" also made real searches fail. `interpret()` in `Sanduni/backend/app/routers/shopping.py` now drops a `CONVERSATIONAL` word set (greetings, polite filler, contraction leftovers such as the `m` in "I'm"), so greeting-only requests have no keywords and return `clarification_required`, while product words such as "garden hose" are kept. Added four parser cases and an API test in `Sanduni/backend/tests/shopping/test_request_understanding.py`. Validation: backend pytest 37 passed; frontend vitest 10 passed. No API or contract change.

**Next:**  
None.

### [2026-12-06 22:13 UTC+05:30] — Component ownership in the Sanduni implementation

**User:** `Hirun Jayalath (Shopping Agent owner)`  
**Agent:** Assisted work\
**Model:** `Unknown / not exposed`\
**Type:** `Decision`  
**Status:** `Informational`

**Context:**  
The team agreed that each member pushes and merges their own component from their own GitHub account, so contributions are visible per member. The Git history does not yet show this: commits `8b67037` ("Split Sanduni backend and frontend by module") and `bcdf208` ("Implement the approved AgentPay Nexus API contracts in Sanduni") created all five modules under one account, and J1 (`eaf9d93`, PR #27) was committed under that account although it is a Shopping Agent task.

**Entry:**  
Component ownership, matching the approved proposal allocation and the UML folders:

| Component | Owner | Backend | Frontend | UML |
|---|---|---|---|---|
| Conversational Shopping Agent | Hirun Jayalath (Jayalath J.H.P.H.K.) | `Sanduni/backend/app/routers/shopping.py`, `Sanduni/backend/tests/shopping/` | `Sanduni/frontend/src/shopper/` | `01_Conversational_Shopping_Agent` |
| Merchant and Cart | Dahamsa (Dahamsa WKMS) | `Sanduni/backend/app/routers/merchant.py` | `Sanduni/frontend/src/merchant/` | `02_Merchant_and_Cart` |
| Secure Wallet and AP2 | Thejaka Seneviratne | `Sanduni/backend/app/routers/wallet.py` | `Sanduni/frontend/src/wallet/` | `03_Secure_Wallet_and_AP2_Mandates` |
| Audit, Transaction and Monitoring | Sanduni Udeshika | `Sanduni/backend/app/routers/audit.py` | `Sanduni/frontend/src/audit/` | `04_Audit_Transaction_and_Monitoring` |
| Mock Bank and Payment | Sathira Kamburawala (Kamburawala K.K.D.S.V.) | `Sanduni/backend/app/routers/bank.py` | `Sanduni/frontend/src/bank/` | `05_Mock_Bank_and_Payment` |

Commits `8b67037` and `bcdf208` are a shared starting implementation of the agreed API contracts. They do not change the ownership above. Shopping Agent task J1 (`eaf9d93`) belongs to the Shopping Agent owner; J6 (`ea40403`) and the conversational-word fix (`02690dc`) were authored by the Shopping Agent owner.

**Files / Components Affected:**  
- `Knowledge.md`

**Decisions:**  
- Each owner makes changes to their own component on their own branch, and pushes, opens and merges the pull request from their own GitHub account.
- Changes to another member's component are made by, or agreed with, that component's owner.
- Shared files (`main.py`, `contracts.py`, `models.py`, `transport.py`, `App.tsx`, `api.ts`, `components.tsx`) are changed with the agreement of the affected owners.

**Action Items / Next Steps:**  
- [ ] Each owner links their commit email to their GitHub account so their commits are credited.
- [ ] Merchant, Wallet, Bank and Audit owners make their next module changes from their own accounts.

**Notes for Other Contributors:**\
Work only on the component owned by the user you are helping. Commit with that owner's identity. Do not open or merge pull requests for other members' components.
### [2026-12-06 22:22 UTC+05:30] — Shopping Agent shows why a payment was declined
**User:** Hirun Jayalath (Shopping Agent owner) | **Agent:** Assisted work | **Model:** Unknown / not exposed | **Type:** Implementation | **Status:** Completed

**Update:**  
When a payment failed, the Shopping Agent recorded only "Payment or order rejected", although the Merchant settlement result passed to `payment_outcome()` already carries the Bank or Merchant reason code. `payment_outcome()` in `Sanduni/backend/app/routers/shopping.py` now records a plain-language message for each known code (`insufficient_funds`, `daily_limit_exceeded`, `payment_limit_exceeded`, `account_inactive`, `invalid_mandate`, `mandate_expired`, `mandate_already_used`, `checkout_not_payable`, `checkout_terms_changed`), and falls back to the code itself for unknown reasons. The Activity view (`Sanduni/frontend/src/shopper/Activity.tsx`) shows that message in the payment-rejected banner. Only Shopping Agent files changed; no API, contract, Wallet, Merchant or Bank change. Tests: new `Sanduni/backend/tests/shopping/test_payment_outcome.py` and one Activity test. Validation: backend pytest 44 passed; frontend vitest 11 passed; build OK; scripted end-to-end run through Shopping → Wallet approve → Bank for admin scenarios A, B, C and G recorded "Order completed" and the three expected decline messages.

**Next:**  
None.

### [2026-12-06 22:46 UTC+05:30] — Figma screens built for Wallet, Merchant, Bank and Audit
**User:** Hirun Jayalath (Shopping Agent owner) | **Agent:** Assisted work | **Model:** Unknown / not exposed | **Type:** Implementation | **Status:** Completed

**Update:**  
At the Shopping Agent owner's request, built the remaining Figma screens in the other components' frontend folders, one commit per component: Secure Wallet 03–04 (`Sanduni/frontend/src/wallet/`), Merchant 05–06 (`src/merchant/`), Mock Bank 07–08 (`src/bank/`) and Audit Console 09–11 (`src/audit/`). Each folder has its own components, stylesheet and tests; no shared file (`App.tsx`, `api.ts`, `components.tsx`, `styles.css`) and no backend code changed, and the screens use only data the existing API returns. This does not change component ownership recorded in "[2026-12-06 22:13 UTC+05:30] — Component ownership in the Sanduni implementation"; each owner should review the screens in their folder and continue them. Validation: frontend vitest 23 passed (12 new), build OK, backend pytest 44 passed; every screen was checked in a browser against the real backend with a completed order, a Wallet rejection, a bank decline, an unclear request and an open checkout, with no console errors.

**Next:**  
- Backend gap found while testing: the Merchant is not told about Wallet rejections, so `/api/merchant/checkouts` reports a rejected checkout as `pending_approval` until it expires (Wallet and Merchant owners).
- `/api/wallet/reviews` does not return the product name or the shopper's budget, so the Wallet review cannot show them.

### [2026-12-07 21:06 UTC+05:30] — Handle Merchant checkout withdrawal

**User:** Dahamsa\
**Agent:** Assisted work\
**Model:** Recorded in prior revision\
**Type:** Implementation\
**Status:** Completed

**Context:**
A Wallet rejection leaves the Merchant checkout pending until the Wallet rejection flow invokes Merchant withdrawal.

**Entry:**
Added `withdraw_checkout` to reject an unexpired pending snapshot with a matching trace. It uses the existing cart and snapshot locks, records one `checkout.withdrawn` event in the same transaction, and preserves stock. The Merchant registers the event with the shared audit allowlist. `python -m pytest` passed all 47 backend tests with the existing Starlette deprecation warning. The new tests cover repeat calls, trace mismatch, terminal and expired snapshots, and a replacement checkout on the same cart.

**Files / Components Affected:**
- `Sanduni/backend/app/routers/merchant.py`
- `Sanduni/backend/tests/test_merchant_withdraw.py`
- `Knowledge.md`

**Decisions:**
- Keep the withdrawal and its audit event in the caller's transaction. An absent, expired, non-pending or mismatched snapshot returns `False`.

**Action Items / Next Steps:**
- [x] Implement and validate Merchant withdrawal.
- [ ] Connect the Wallet rejection flow to `withdraw_checkout` in a separate change with the Wallet owner.

**Notes for Other Contributors:**
The Merchant checkout list reflects the rejection once the helper has run. The Wallet rejection path still needs the call.

### [2026-12-07 21:19 UTC+05:30] — Complete Wallet rejection hand-off to Merchant

**User:** Thejaka Seneviratne\
**Agent:** Assisted work\
**Model:** Recorded in prior revision\
**Type:** Implementation\
**Status:** Completed

**Context:**
This completes the rejection hand-off started in PR #33. The Secure Wallet now calls the Merchant withdrawal helper after recording the Shopping Agent decision.

**Entry:**
The Wallet forwards the checkout ID, trace and rejection reason on the first rejection. The integration test reproduced the stale Merchant status on `main` before the change. It now verifies the Merchant and Shopping Agent statuses, one audit event per component, a replay with no additional audit events, and the approval conflict after rejection.

**Files / Components Affected:**
- `Sanduni/backend/app/routers/wallet.py`
- `Sanduni/backend/tests/test_wallet_rejection.py`
- `Knowledge.md`

**Decisions:**
- Keep the Merchant withdrawal inside the existing first-rejection transaction. Existing rejected reviews continue to use the replay path.

**Action Items / Next Steps:**
- [x] Run `python -m pytest` with 48 tests passed and the existing Starlette deprecation warning.
- [x] Run `npm test` with 23 tests passed and `npm run build` with a successful build.
- [ ] Thejaka publishes the branch and opens the pull request.

**Notes for Other Contributors:**
The regression test uses the current Shopping Agent selection and Wallet review endpoints.

### [2026-12-07 21:31 UTC+05:30] — Show items and budget in Wallet review

**User:** Thejaka Seneviratne\
**Agent:** Assisted work\
**Model:** Recorded in prior revision\
**Type:** Implementation\
**Status:** Completed

**Context:**
Shoppers can now see the items and budget while reviewing the Merchant offer in the Secure Wallet.

**Entry:**
The review list reads item quantities and unit prices from the Merchant checkout snapshot and resolves the item names from the catalogue. It reads the budget from the Shopping session. The Wallet shows the budget comparison and uses the first item name in the other-checkouts list when available. Reviews with missing details still render with the existing approval controls.

**Files / Components Affected:**
- `Sanduni/backend/app/routers/wallet.py`
- `Sanduni/backend/tests/test_wallet_review_details.py`
- `Sanduni/frontend/src/wallet/`
- `Knowledge.md`

**Decisions:**
- Item names from the Merchant checkout and catalogue are display data. The signed terms cover only the checkout ID, merchant ID, total, currency and expiry. The terms-binding check still uses the checkout hash.
- Treat the budget comparison as information for the shopper. The review reads without row locks and retains the existing approval and rejection paths.

**Action Items / Next Steps:**
- [x] Run `python -m pytest` with 49 tests passed and the existing Starlette deprecation warning.
- [x] Run `npm test` with 25 tests passed and `npm run build` with a successful build.

**Notes for Other Contributors:**
The new API test compares the returned total and checkout hash with the original signed checkout. The frontend tests cover within-budget, over-budget and missing details, and the shared App test still passes.

### [2026-12-07 21:49 UTC+05:30] — Verify the I1 purchase and audit trace over HTTP

**User:** Hirun Jayalath\
**Agent:** Assisted work\
**Model:** Recorded in prior revision\
**Type:** Discovery\
**Status:** Completed

**Context:**
Task I1, shared with Sanduni Udeshika, verifies checkout through payment and order completion using only HTTP endpoints. The test also verifies that replaying approval preserves the original order, debit and audit events.

**Entry:**
`GET /api/audit/events` sorts only by `created_at`. The Merchant completion and Wallet forwarding events share a transaction and can appear in either order when their timestamps tie. The test checks exactly ten events. The first eight, oldest first, are:

1. `shopping-agent` · `shopping.session.created` · `success`
2. `shopping-agent` · `shopping.catalogue.searched` · `success`
3. `merchant` · `cart.created` · `success`
4. `merchant` · `checkout.jwt.created` · `success`
5. `secure-wallet` · `checkout.review.requested` · `pending`
6. `secure-wallet` · `checkout.approved` · `success`
7. `merchant` · `checkout.mandate.verified` · `success`
8. `mock-bank` · `payment.authorization` · `approved`

The final two can appear in either order:

- `merchant` · `order.completed` · `success`
- `secure-wallet` · `payment.result.forwarded` · `success`

**Files / Components Affected:**
- `Sanduni/backend/tests/test_end_to_end.py`
- `Knowledge.md`

**Decisions:**
- Validate the final two events as a set. All ten must share the purchase trace and the final three must share the Bank transaction ID.

**Action Items / Next Steps:**
- [x] Full backend suite passed with 50 tests and the existing Starlette deprecation warning.
- [x] The focused I1 test passed in both TestClient and live HTTP modes. The live run used an isolated SQLite database and a local API on port 18080.
- [ ] Sanduni Udeshika can evaluate adding a stable tiebreaker, such as a sequence column, as a separate Audit change.

**Notes for Other Contributors:**
The `AGENTPAY_E2E_URL` and `AGENTPAY_E2E_ADMIN_TOKEN` environment variables select the live HTTP mode for D3.

### [2026-12-07 22:16 UTC+05:30] — Add optional Gemini request understanding for J8

**User:** Hirun Jayalath\
**Agent:** Assisted work\
**Model:** Recorded in prior revision\
**Type:** Implementation\
**Status:** Completed

**Context:**
Task J8 adds optional Gemini extraction to the Shopping Agent. The rules remain the validator and fallback for all requests.

**Entry:**
The provider receives the shopper's query and numeric budget. The Shopping Agent validates model suggestions, applies explicit constraints and retains the lowest applicable price limit. Gemini is off by default. The Shopper shows which method read the request and the existing session-created audit event records the method and any short fallback code.

**Files / Components Affected:**
- `Sanduni/backend/app/shopping_gemini.py`
- `Sanduni/backend/app/routers/shopping.py`
- `Sanduni/backend/tests/shopping/test_gemini_understanding.py`
- `Sanduni/frontend/src/shopper/`
- `Sanduni/README.md`
- `Knowledge.md`

**Decisions:**
- Keep the three existing `understood` fields in the response and persisted constraints. Put `interpreted_by` and any `fallback_reason` alongside `understood` in the session response so the existing API and persistence assertions still pass.
- Resolve extraction before opening the session write transaction. Document optional settings in `Sanduni/README.md` within the approved file scope.

**Action Items / Next Steps:**
- [x] Run all 69 backend tests and rerun the unchanged I1 end-to-end test. Existing Starlette warning remains.
- [x] Run all 27 frontend tests and the production frontend build.
- [x] Compare the generated OpenAPI schema with `main`. Both schemas match.

**Notes for Other Contributors:**
The Gemini transport was mocked in all tests. A live provider check requires a configured backend key.

### [2026-12-07 22:41 UTC+05:30] — Keep J8 catalogue keywords short and retry empty searches
**User:** Hirun Jayalath | **Agent:** Assisted work | **Model:** Recorded in prior revision | **Type:** Update | **Status:** Completed

**Update:**
The Shopping Agent splits Gemini terms into single words, removes filler and number words, and keeps the first three distinct keywords. New Gemini sessions store their source beside `understood`. An empty Gemini search retries once with usable rule keywords and the same price cap. Gemini searches record the result source in the existing catalogue audit event. Rules-only sessions retain their existing stored fields and audit details. Updated the provider prompt, Shopping Agent router, tests and README. The 76 backend tests, unchanged I1 end-to-end test, 27 frontend tests and production build passed.

**Next:**
None.

### [2026-12-08 11:21 UTC+05:30] — J9 limits Gemini retries and cleans rule keywords

**User:** Hirun Jayalath\
**Agent:** Assisted work\
**Model:** Recorded in prior revision\
**Type:** Implementation\
**Status:** Completed

**Context:**
Task J9 addresses temporary Gemini failures and instruction or ranking words that can prevent a rules-based catalogue search from finding relevant items.

**Entry:**
Gemini retries eligible failures once under a shared deadline and can use `GEMINI_FALLBACK_MODEL` on the second attempt. It reports a specific fallback code. The Shopping Agent drops instruction and price-ranking filler from both rule and Gemini keywords. The existing budget cap, numeric price parsing and audit event sequence are preserved.

**Files / Components Affected:**
- `Sanduni/backend/app/shopping_gemini.py`
- `Sanduni/backend/app/routers/shopping.py`
- `Sanduni/backend/tests/shopping/test_gemini_understanding.py`
- `Sanduni/README.md`
- `Knowledge.md`

**Decisions:**
- Use one deadline for both requests and the retry pause. The default per-attempt timeout is eight seconds.
- The requested pull needed renewed GitHub authorization. This local commit uses the previously fetched J8 tip `20cee9b` as its base. Check the base against current `main` once access is restored.

**Action Items / Next Steps:**
- [x] Run all 96 backend tests and the unchanged I1 end-to-end test. Existing Starlette warning remains.
- [x] Run all 27 frontend tests and the production frontend build.

**Notes for Other Contributors:**
The Gemini tests use a mocked transport. Existing keyword expectations remain the same. The former generic failure test now checks the specified codes and retry behavior.

### [2026-12-09 17:10 UTC+05:30] — D2/D3 shared Docker deployment

**User:** Hirun Jayalath\
**Agent:** Assisted work\
**Model:** Unknown / not exposed\
**Type:** Implementation\
**Status:** In Progress

**Context:**\
D2 prepares the shared Sanduni Docker deployment. D3 verifies the I1 purchase and persistence with PostgreSQL. The branch starts at `main` commit `473a91e`. The D1 hosting target remains pending.

**Entry:**\
Nginx serves the SPA and forwards same-origin `/api` requests to FastAPI. Compose requires the database password, admin token and signing secrets. An exclusive-create helper generates private local credentials. Compose keeps PostgreSQL on a named volume, publishes the API only on loopback, and starts the API as a non-root user. The existing `.gitignore` already covers `.env`.

**Files / Components Affected:**
- `Sanduni/docker-compose.yml`, `Sanduni/.env.example`, `Sanduni/scripts/generate-env.py`
- `Sanduni/backend/Dockerfile`, `Sanduni/backend/.dockerignore`
- `Sanduni/frontend/Dockerfile`, `Sanduni/frontend/.dockerignore`, `Sanduni/frontend/nginx.conf`
- `Sanduni/README.md`, `Knowledge.md`

**Decisions:**
- Use a relative `/api` URL in the browser and the Compose network CIDR for trusted proxy headers. The web port and subnet are configurable.
- Use a URL-safe password for both PostgreSQL initialization and the API connection URL. Generate credentials in an untracked `.env`.

**Action Items / Next Steps:**
- [x] (a) Run the SQLite backend suite. 96 passed with the existing Starlette deprecation warning.
- [x] (b) Run `npm test` and `npm run build`. 27 passed. The production build and the `/api` build succeeded.
- [x] (c) Validate `docker compose config --quiet`. Each of the four required variables failed with its own message when empty. The helper generated nine distinct credentials, set mode `0600` on Linux, and refused to overwrite the existing file.
- [x] Run I1 through host nginx and PostgreSQL 17.12. The test passed, PostgreSQL had 21 tables, and the completed order survived restarts of PostgreSQL, FastAPI and nginx. The nginx smoke test used loopback upstream and alternate ports on the host.
- [ ] (d) Repeat the full Compose startup, health, I1, table and named-volume restart checks on a host with more Docker storage. `docker compose up -d --build` was attempted and stopped while extracting `postgres:17-alpine` with `no space left on device`. No Compose services started, so the Compose shutdown and volume checks did not run.

**Notes for Other Contributors:**\
The host smoke test verifies the PostgreSQL application flow and persistence. The container build, Compose DNS, service health and named volume still need an end-to-end Docker check. No application source or test changed.

### [2026-12-09 18:49 UTC+05:30] — G1 agentic governance evidence and WSO2 proposals

**User:** Hirun Jayalath\
**Agent:** Assisted work\
**Model:** Unknown / not exposed\
**Type:** Implementation\
**Status:** Completed

**Context:**\
Task G1 documents the Shopping Agent controls at `main` commit `aa31e40` for the WSO2 agentic governance discussion. The task covers documentation only.

**Entry:**\
Recorded the Shopping Agent capability boundary, Wallet approval and rejection, signed checkout and mandate checks, shopping and bank limits, replay protection, caller access, the I1 audit trace and Gemini input and output handling. Added proposed gateway, identity and signing-key integration points and the unresolved hosting questions. Checked all 87 Python symbol citations, including 28 test references, the ten-event audit sequence, deployment paths and README link. `python -m pytest` passed all 96 backend tests with the existing Starlette deprecation warning.

**Files / Components Affected:**
- `Sanduni/docs/AGENTIC_GOVERNANCE.md`
- `Sanduni/README.md`
- `Knowledge.md`

**Decisions:**
- The normal purchase flow starts payment at Wallet approval. A Wallet-authenticated Bank endpoint and a legacy authorization path also exist, so the approval route is not the exclusive payment entry point.
- The demo has a mock shopper credential, shared access settings and shared HMAC secrets. Real shopper authentication, independent signing-key custody, tamper-resistant retention and any configured WSO2 integration could not be confirmed in source. The Gemini provider guard stops a call containing the exact configured credential while the Shopping Agent still stores and echoes the query. Broader prompt-injection resistance and external logging were not verified.
- The code handles signer metadata, inactive accounts, per-payment limits and absent configured service credentials. Dedicated tests for those branches, the direct Merchant cap distinction and a pasted provider credential were not found.

**Action Items / Next Steps:**
- [x] Validate governance evidence and run the complete backend suite.
- [ ] Confirm the WSO2 product, demo expectations, signing-key owner and hosting target with WSO2.

**Notes for Other Contributors:**\
The gateway, identity and Choreo sections are proposals. No application, test, infrastructure or UML files changed.

### [2026-12-09 19:09 UTC+05:30] — J10 Shopping Agent UML for optional Gemini

**User:** Hirun Jayalath\
**Agent:** Assisted work\
**Model:** Unknown / not exposed\
**Type:** Implementation\
**Status:** Completed

**Context:**\
Task J10 aligns the Shopping Agent UML with the implemented J8 and J9 request understanding flow on `main` at `3a45dc2`.

**Entry:**\
Updated the Use Case, Activity, Sequence, Class and ER pages with Gemini enablement, validation, price cap, retry and fallback behavior, catalogue retry, audit metadata and persistence. The diagrams preserve the Wallet approval and Bank payment boundary. All five pages explain that the UI polls stored progress and streaming remains proposed.

**Files / Components Affected:**
- `Sanduni/docs/uml/01_Jayalath_Shopping_Agent.drawio`, `docs/uml/01_Jayalath_Shopping_Agent.drawio`
- `Sanduni/docs/uml/CHANGES.md`, `docs/uml/CHANGES.md`
- `Knowledge.md`

**Decisions:**
- Keep Constraints as a conceptual value object represented by dictionaries. The ER page shows `interpreted_by` as a logical session constraint stored in the linked request's `constraints_json` for Gemini sessions. `fallback_reason` remains response and audit metadata.
- Show the default eight-second attempt timeout, shared deadline, exact retryable HTTP statuses, timeout and network errors, and the optional fallback model.

**Action Items / Next Steps:**
- [x] Validate XML, original page and cell IDs, page bounds and all 63 new or changed edges. Check that both diagram and changelog pairs match byte for byte.
- [x] Export and visually inspect all five PNG pages with draw.io CLI 32.8.0. Adjust actor and association label spacing and review the final exports.

**Notes for Other Contributors:**\
This is a UML-only change. The rendered PNGs and scripts used for verification were temporary. Application tests were outside this change.

### [2026-12-17 18:18 UTC+05:30] — W1 routes Shopping Agent Gemini requests through WSO2

**User:** Sathira Vikasitha Kamburawala\
**Agent:** Assisted work\
**Model:** Recorded in prior revision\
**Type:** Implementation\
**Status:** Completed

**Context:**\
W1 adds the standalone WSO2 AI Gateway as an optional Gemini route for the local Shopping Agent. Sathira confirmed that Shopping Agent owner Hirun Jayalath approved the changes before implementation began. The feature branch `sathira/W1-wso2-ai-gateway` is based on fetched `main` at `8c24084`.

**Entry:**\
After the gateway checker returned HTTP 200 with `gateway ok` and HTTP 401 without a key, W1 added the four gateway environment settings, separate credentials for each route, validated URL and header settings, optional CA trust, and the `gemini_gateway_denied` fallback. New sessions and creation audit events report `llm_route` when Gemini is attempted. The Shopper displays **Read by Gemini via WSO2 AI Gateway** for successful gateway results. The Shopping Agent removes a configured provider credential from the stored and echoed query while preserving the rule-based price cap. This updates the credential-handling observation in the [2026-12-09 18:49 UTC+05:30] G1 governance entry.

**Files / Components Affected:**
- `Sanduni/backend/app/shopping_gemini.py`, `Sanduni/backend/app/routers/shopping.py`
- `Sanduni/backend/tests/shopping/test_gemini_gateway.py`, `Sanduni/backend/tests/shopping/test_gemini_understanding.py`
- `Sanduni/frontend/src/shopper/model.ts`, `Sanduni/frontend/src/shopper/Shopper.test.tsx`
- `Sanduni/README.md`, `Sanduni/.env.example`, `Knowledge.md`

**Decisions:**
- A complete gateway configuration takes precedence over direct Gemini. Incomplete gateway configuration uses rules and reports `gemini_config_error`. Provider denial and rate limiting also use rules and report their specific failure codes.
- Tested the actual 20-request-per-minute policy. The management GET timed out twice and the temporary 2-request test was skipped.
- Updated one existing exact audit assertion to account for the required `llm_route=direct` field.

**Action Items / Next Steps:**
- [x] Pass all 118 backend tests in a disposable Linux Python 3.12 container, including the unchanged I1 purchase test. The existing Starlette warning remains.
- [x] Pass all 29 frontend tests and the production build on Windows.
- [x] Submit a live Shopping Agent request without a Google key in the backend, observe `interpreted_by=gemini` and `llm_route=gateway`, and verify the label in the running Shopper.
- [x] Observe `gemini_gateway_denied` with an invalid gateway key. With the valid key at the configured limit, observe two gateway 429 responses in the probe burst and `gemini_rate_limited` in the app response.
- [x] Stop the temporary AgentPay servers and verify the WSO2 controller and router still respond with HTTP 200.
- [ ] Review the local W1 commits. Docker Compose wiring for the application is deferred to G2.

**Notes for Other Contributors:**\
Windows Python 3.12.1 reported 116 passes and two failures in the provider deadline test and I1 audit-event ordering. Both failures reproduced on an unchanged export of `main` and both passed in the complete Linux run. A concurrent recheck hit the deadline assertion on Linux and several frontend timeouts. The frontend passed again with two Vitest workers. Backend commit `6182a76` and Shopper commit `b4401be` use Sathira's verified GitHub identity. The feature branch stays local for review.

### [2026-12-17 20:01 UTC+05:30] — A1 hardens Audit redaction and event ordering

**User:** Hirun Jayalath\
**Agent:** Assisted work\
**Model:** Recorded in prior revision\
**Type:** Implementation\
**Status:** Completed

**Context:**\
Sanduni Udeshika owns the Audit component. With the team's agreement, this change was made from Hirun Jayalath's account on `hirun/A1-audit-hardening`, based on `main` at `e16d7a3`.

**Entry:**\
Audit details now redact both Gemini credential values case-insensitively, drop keys whose normalized names contain `apikey`, and skip configured values shorter than eight characters. Reviewed all 40 `audit()` call sites, including assembled Shopping details, and scanned 455 literal key occurrences in `Sanduni/backend/app`. No existing literal key normalized to a name containing `apikey`.

Audit writes now advance the UTC timestamp by at least one microsecond when the session clock would repeat or go backward. The list endpoint sorts by timestamp descending and then by ID descending. The Trace View orders whole and fractional UTC seconds correctly. The I1 test verifies Merchant `order.completed` before Wallet `payment.result.forwarded`, refining the tie noted in the 2026-12-07 I1 entry.

**Files / Components Affected:**
- `Sanduni/backend/app/observability.py`, `Sanduni/backend/app/common.py`, `Sanduni/backend/app/routers/audit.py`
- `Sanduni/backend/tests/test_audit_redaction.py`, `Sanduni/backend/tests/test_audit_order.py`, `Sanduni/backend/tests/test_end_to_end.py`
- `Sanduni/frontend/src/audit/TraceView.tsx`, `Sanduni/frontend/src/audit/Audit.test.tsx`
- `Knowledge.md`

**Decisions:**
- Keep the last audit timestamp in the SQLAlchemy session and use the event ID for ties between sessions. The schema and API response shape stay the same.

**Action Items / Next Steps:**
- [x] Pass 122 backend tests before the redaction commit and 124 after the ordering fix on Windows with Python 3.13.
- [x] Run `tests/test_end_to_end.py` ten times on Windows with Python 3.13. All ten passed.
- [x] Pass all 29 frontend tests and the production frontend build.

**Notes for Other Contributors:**\
An earlier Windows Python 3.12 run before the ordering fix reproduced the Shopping deadline and I1 timing failures recorded in W1. After the ordering fix, a Windows Python 3.13 run passed every test except the same Shopping deadline test. The sequential rerun passed all 124 tests with the existing Starlette deprecation warning. Verification used SQLite and skipped Docker. Both commits stay local.

### [2026-12-17 20:17 UTC+05:30] — T1 keeps the Gemini deadline test reliable on Windows

**User:** Hirun Jayalath\
**Agent:** Assisted work\
**Model:** Recorded in prior revision\
**Type:** Implementation\
**Status:** Completed

**Context:**\
On Windows with Python 3.13, the slow-response test on `main` at `e16d7a3` passed 0 of 5 runs. Each run made one mocked Gemini call instead of two.

**Entry:**\
An isolated benchmark of 20 `httpx.AsyncClient()` constructions without network requests measured 149.89 ms for the first construction, with a 12.99 ms median and an 11.90–149.89 ms range. The first construction exceeded the 50 ms available for setup before the original test needed to start its second attempt. Local client setup, including TLS context loading, ran inside the 200 ms shared deadline.

`_generate_content` now opens the client before entering the shared deadline. The deadline still covers both attempts, the retry pause, and response body reads. The per-attempt timeout, retry rules, and failure codes remain the same. The slow-response test uses a 0.3-second per-attempt timeout and retains its call-count, fallback, and under-one-second assertions.

**Files / Components Affected:**
- `Sanduni/backend/app/shopping_gemini.py`
- `Sanduni/backend/tests/shopping/test_gemini_understanding.py`
- `Knowledge.md`

**Decisions:**
- Keep T1 on its own branch from `main`.

**Action Items / Next Steps:**
- [x] Pass the focused test 20 of 20 consecutive times on Windows.
- [x] Pass all 118 backend tests and all 29 frontend tests.

**Notes for Other Contributors:**\
The benchmark used HTTPX 0.28.1 and did not send requests. The backend suite still emits the existing Starlette deprecation warning.

### [2026-12-18 01:28 UTC+05:30] — G2 connects Docker Compose to the Agent Manager AI Gateway

**User:** Sathira Vikasitha Kamburawala\
**Agent:** Assisted work\
**Model:** Recorded in prior revision\
**Type:** Implementation\
**Status:** Completed

**Context:**\
G2 enables the W1 Gemini route for the Sanduni Docker Compose stack on Windows with WSO2 Agent Manager v1.0.0.

**Entry:**\
The API receives the three optional gateway settings. The Docker host aliases include the configured gateway hostname so the HTTP Host header matches the route. With the gateway settings empty, the direct Gemini and rules paths retain their existing behavior. The README covers the local setup, provider-key recovery after a restart, and the Chrome IPv6 issue with `*.localhost`.

**Files / Components Affected:**
- `Sanduni/docker-compose.yml` and `Sanduni/.env.example`
- `Sanduni/README.md` and `Knowledge.md`

**Decisions:**
- Run the web service on port 8090 locally to avoid the Agent Manager console on port 8080. Keep the Compose default unchanged.
- The local gateway uses HTTP, so Compose omits `GEMINI_GATEWAY_CA_FILE`.

**Action Items / Next Steps:**
- [x] Pass 124 backend tests and 29 frontend tests, and build the frontend.
- [x] Validate Compose with both empty and populated gateway settings. Confirm all three services are healthy.
- [x] Resolve and invoke the gateway from the API container. Observe HTTP 200, the live gateway route, and the Shopper label. Check that API logs contain no gateway key.
- [x] Pass the live I1 purchase with the correct key and again with the gateway denied. Restore the correct key and leave AgentPay running in gateway mode.

**Notes for Other Contributors:**\
The live API container had no direct Gemini key. The wrong-key check used a process-scoped Compose override and left the saved local configuration intact. Agent Manager remained running throughout. The frontend recheck passed with one Vitest worker after parallel workers ran out of memory.

### [2026-12-18 01:54 UTC+05:30] — W2 sends Shopping Agent traces to Agent Manager

**User:** Hirun Jayalath\
**Agent:** Assisted work\
**Model:** Recorded in prior revision\
**Type:** Implementation\
**Status:** Completed

**Context:**\
W2 adds Shopping Agent tracing to the local WSO2 Agent Manager v1.0.0 setup on top of G2.

**Entry:**\
Shopping Agent requests carry the shopping session ID and existing audit trace ID. Request interpretation, catalogue search, checkout creation, and mandate submission appear as tool spans. Each Gemini attempt has its own LLM span with the model, route, token counts, and fallback code when applicable.

**Files / Components Affected:**
- `Sanduni/backend/app/agent_telemetry.py`, `main.py`, `observability.py`, `shopping_gemini.py`, and `routers/shopping.py`
- `Sanduni/backend/requirements.txt` and `Sanduni/backend/tests/test_agent_telemetry.py`
- `Sanduni/docker-compose.yml`, `Sanduni/.env.example`, `Sanduni/README.md`, and `Knowledge.md`

**Decisions:**
- Enable export only when both ingestion settings are present. A private tracer provider exports batches over OTLP/HTTP without changing the app's audit or response contracts.
- Record only trace metadata. Keep queries, prompts, response text, credentials, and payment details out of spans.

**Action Items / Next Steps:**
- [x] Install the OpenTelemetry 1.46.2 pins on Python 3.12 and 3.13. Pass 133 backend tests and all 29 frontend tests, and build the frontend.
- [x] Back up the local configuration, validate and rebuild Compose, and confirm all three services are healthy.
- [x] Receive HTTP 200 for an empty OTLP request from the API container and complete a purchase with the Gemini gateway active.
- [x] Check the API logs for exporter errors and credential values. Leave AgentPay running with the gateway and tracing enabled.

**Notes for Other Contributors:**\
The live smoke check used the existing demo database and left Agent Manager running. The Agent Manager trace list was outside that check.

### [2026-12-18 02:22 UTC+05:30] — W4 documents WSO2 governance and prepares the demo

**User:** Hirun Jayalath\
**Agent:** Assisted work\
**Model:** Recorded in prior revision\
**Type:** Documentation\
**Status:** Completed

**Context:**\
W4 documents the WSO2 integration on `origin/main` at `94e29c6` and prepares the 21 December 2026 demo on the 16 GB Windows PC.

**Entry:**\
The governance brief records the AI Gateway and Agent Manager controls, their source and test evidence, the local console setup, and the remaining governance work. The Shopping Agent UML shows the optional gateway and telemetry paths. The demo script covers the purchase, traces, and recovery, with presenter slots left blank.

**Files / Components Affected:**
- `Sanduni/docs/AGENTIC_GOVERNANCE.md`, `Sanduni/docs/DEMO_SCRIPT.md`, and `Sanduni/README.md`
- Both requested copies of `01_Jayalath_Shopping_Agent.drawio` and `Sanduni/docs/uml/CHANGES.md`

**Decisions:**
- Keep `llm_route` in the UML response and audit flow. It is carried separately from the stored `constraints_json`.
- Use the seeded Sony WH-CH720N at $128.00 for the USD catalogue walkthrough.

**Action Items / Next Steps:**
- [x] Verify the governance references and new relative documentation links.
- [x] Pass 133 backend tests and 29 frontend tests.
- [x] Parse both UML files, verify the committed copies match, and render the Use Case, Sequence, and Class pages locally. Preserve all 89 existing edges and attach both endpoints on all 14 new edges.
- [ ] Capture the four demo screenshots listed in the runbook. The screenshot directory was absent.

**Notes for Other Contributors:**\
The Agent Manager trace and gateway-denial evidence in the governance brief is from 18 December 2026. This documentation update did not rerun the live demo.

### [2026-12-18 02:31 UTC+05:30] — W4 correction to the shared UML copy

**User:** Hirun Jayalath | **Agent:** Assisted work | **Model:** Recorded in prior revision | **Type:** Correction | **Status:** Completed

**Update:**\
In the 02:22 W4 entry, the shared copy is `docs/uml/01_Jayalath_Shopping_Agent.drawio`. It matches `Sanduni/docs/uml/01_Jayalath_Shopping_Agent.drawio` byte for byte. The archive was restored to its `origin/main` version. Both shared files parsed as XML, and the backend and frontend suites passed 133 and 29 tests respectively.

**Next:** None.

### [2026-12-18 12:45 UTC+05:30] — W3 verifies AgentID authentication for Shopping Agent HTTP calls

**User:** Hirun Jayalath\
**Agent:** Assisted work\
**Model:** Recorded in prior revision\
**Type:** Implementation\
**Status:** Completed

**Context:**\
W3 extends the service-token boundary on `origin/main` at `fe25e47` with optional WSO2 AgentID verification. A real local token used RS256, included a signing key ID and an audience claim, matched the configured issuer, and identified the registered OAuth client through the `client_id` claim.

**Entry:**\
The verifier uses PyJWT 2.15.1, cached JWKS signing keys, an asymmetric algorithm allowlist, time and issuer verification, optional audience verification, and client binding. Required mode rejects missing or invalid Shopping Agent bearer credentials with distinct 403 codes. Optional mode preserves the service-token path when a bearer was not supplied. Admin and audit read authorization and other module service callers retain their existing checks.

**Files / Components Affected:**
- `Sanduni/backend/app/agent_identity.py`, `transport.py`, `main.py`, `observability.py`, `routers/shopping.py` and `requirements.txt`
- `Sanduni/backend/tests/test_agent_identity.py` and `test_api_contracts.py`
- `Sanduni/docker-compose.yml`, `Sanduni/.env.example`, `Sanduni/scripts/agentid_demo.py` and the API contract, governance, demo and README documentation

**Decisions:**
- Keep AgentID verification off by default. Refuse invalid supplied bearer credentials without falling through to the shared service token.
- The API uses the public keys and registered client binding. The private OAuth credential remains with the token-requesting demo script. The identity response, audit event and span attribute expose only the authentication method and the documented response fields.

**Action Items / Next Steps:**
- [x] Verified PyJWT with the crypto extra on Python 3.12 and 3.13. Passed 171 backend tests and 29 frontend tests, and built the frontend.
- [x] Backed up the private Compose environment, enabled required mode, preserved gateway and tracing settings, and completed the Compose rebuild. The API retrieved the JWKS with HTTP 200 and two keys.
- [x] The identity demo returned 403 for missing credentials, 403 for a forged token and 200 for a real AgentID token. A complete browser purchase passed through the gateway, including Wallet approval, Bank approval and Merchant completion.
- [x] Checked API logs without exposing credentials. The issued token, client secret and client ID were absent.
- [ ] Recheck live trace ingestion once the observability pods recover. The trace endpoint previously returned 503 and the user requested skipping live trace-delivery verification for W3.

**Notes for Other Contributors:**\
AgentPay remains running in required mode with gateway and tracing configured. The local observability cluster was left untouched. Read-only diagnostics showed failing liveness and readiness probes for the OpenTelemetry collector and Prometheus operator. No live trace-delivery check was performed for W3.

### [2026-12-18 13:04 UTC+05:30] — W3 update on Agent Manager restart recovery

**User:** Hirun Jayalath | **Agent:** Assisted work | **Model:** Recorded in prior revision | **Type:** Update | **Status:** Completed

**Update:**\
Following the earlier W3 entry, both observability deployments recovered after the local probe and resource-limit patches. All four WSO2 checks passed, and a subsequent browser purchase produced a matching Agent Manager trace with agent, tool and LLM spans. The demo script now records the user-supplied k3d address recovery sequence, the local deployment patch settings, and the requirement to run the four checks after restarts. The backend and frontend suites passed 171 and 29 tests; the frontend build passed.

**Next:** Reapply the local deployment patches if Agent Manager is reinstalled.

### [2026-12-18 13:31 UTC+05:30] — M7 expands the Merchant demo catalogue

**User:** Dahamsa Wickramasinghe\
**Agent:** Assisted work\
**Model:** Recorded in prior revision\
**Type:** Implementation\
**Status:** Completed

**Context:**\
M7 builds on `origin/main` at `4fa91ea` to exercise Merchant search and browsing against a larger offline catalogue. Product data and thumbnails come from DummyJSON, with vehicle and motorcycle categories excluded.

**Entry:**\
The committed snapshot contains 184 products in 22 categories and 184 WebP thumbnails totalling 1,611,784 bytes. Together with the three existing products the full seed contains 187 products. The model and guarded database migration add nullable category and image fields. Default full mode inserts missing products without overwriting existing rows. Basic mode seeds the original three products on an empty or reset database.

**Files / Components Affected:**
- `Sanduni/scripts/import_catalogue.py`, `Sanduni/backend/app/data/catalogue.json`, and `Sanduni/frontend/public/catalogue/`
- Product model, database initialization, demo seed, Merchant router, API contracts, Compose settings and backend tests
- Merchant storefront, inventory, category/search controls, thumbnail styling, tests and nginx static caching
- `Sanduni/README.md`, the two shared Merchant UML copies, and `Sanduni/docs/uml/CHANGES.md`

**Decisions:**
- Keep the existing price/ID ordering and unlimited Shopping Agent catalogue search. Merchant HTTP callers can add a category and pagination; the two Merchant views page the available results in groups of 24.
- Preserve the existing local PostgreSQL data and the G2, W2 and W3 configurations. Verify the Sony offer separately and complete the live purchase using an affordable imported item, as agreed with the user.

**Action Items / Next Steps:**
- [x] Pass 182 backend tests (11 new) and 31 frontend tests (2 new), and build the frontend.
- [x] Validate both shared UML files as identical XML, preserve all existing edges, and render the updated ER and Class pages locally.
- [x] Rebuild Compose with the existing database. Verify HTTP 200 for 187 products, 22 categorized groups, and a local WebP thumbnail served with a 30-day cache header. Older original products retain their nullable metadata.
- [x] Verify the Merchant storefront and inventory thumbnails, category filters and paging in a browser.
- [x] Verify the Sony WH-CH720N offer at $128.00, five offers for the smartphone request under $250, and a complete affordable purchase with accepted mandates, Bank approval and Merchant completion.

**Notes for Other Contributors:**\
The local catalogue is in full mode with the Gemini gateway, tracing and required AgentID settings preserved. The existing PostgreSQL database was retained. A fresh full seed also categorizes the three original products, producing 24 distinct category slugs.

### [2026-12-18 17:33 UTC+05:30] — J7 shows catalogue photos in Shopper offers

**User:** Hirun Jayalath\
**Agent:** Assisted work\
**Model:** Recorded in prior revision\
**Type:** Implementation\
**Status:** Completed

**Context:**\
J7 builds on `origin/main` at `849ab0b`, where the full Merchant catalogue already has local product thumbnails and category metadata. The Shopping Agent's offer response did not expose the two fields.

**Entry:**\
The offers response now includes nullable `category` and `image_url` fields. Existing filtering, price ordering and offer fields are preserved. The Shopper displays 72 px lazy-loaded local photos with product-name alt text, category labels, and initials when a photo is unavailable or its loading fails. Only same-origin catalogue paths are accepted. The first 12 offers are shown initially, with a control to expand the entire ordered list.

The demo script now describes how to restore scenario A through Audit Console's Reset demo data action (the reset-all endpoint), which clears earlier demo orders and audit events, re-seeds the catalogue and restores the starting balance, limits and stock. It also describes how the offer cards display photos and placeholders.

**Files / Components Affected:**
- `Sanduni/backend/app/routers/shopping.py`, `Sanduni/backend/tests/test_api_contracts.py` and `Sanduni/docs/API_CONTRACTS.md`
- `Sanduni/frontend/src/shopper/Assistant.tsx`, `model.ts`, `shopper.css` and `Shopper.test.tsx`
- `Sanduni/docs/DEMO_SCRIPT.md`

**Decisions:**
- Preserve the existing catalogue, service configurations and search/ranking behavior.
- Use the full reset only as a documented demo-day preparation action. During the live check, preserve the existing scenario and database and complete a purchase of an affordable catalogue item.

**Action Items / Next Steps:**
- [x] Pass 184 backend tests and 38 frontend tests, with the production build succeeding.
- [x] Start the previously stopped Docker Desktop with user approval. Verify both k3d containers are Up, all 54 pods are Running and ready or Completed, and the four WSO2 checks pass (HTTP 200, 401, 200, 200).
- [x] Rebuild the AgentPay Compose stack with existing gateway, tracing, required AgentID and full-catalogue settings.
- [x] Verify five smartphone offers under $250, with every photo loaded and category labels visible, and two headphone offers under $150, with Sony and JBL placeholders.
- [x] Check that the live offer cards fit at 400 px and complete an affordable catalogue purchase (mandate accepted, payment approved and order completed).

**Notes for Other Contributors:**\
The local live check retained the existing demo state and used a single purchase. The reset action was documented without executing it. The J7 commits remain local for review.

### [2026-12-18 23:40 UTC+05:30] — One-click Windows start, stop and reset

**User:** Hirun Jayalath\
**Agent:** Assisted work\
**Model:** Recorded in prior revision\
**Type:** Implementation\
**Status:** Completed

**Context:**\
Team members need a Windows launcher for the Sanduni Docker Compose application. This work starts from `origin/main` at `632c452`, with the existing full catalogue and local WSO2 setup.

**Entry:**\
Three batch launchers call Windows PowerShell 5.1 scripts from the Sanduni directory, pause after printing the result, and propagate the exit code. Startup checks Docker Desktop, creates private settings only when absent using nine cryptographically random URL-safe values, validates the required settings, and checks both host ports. The API host binding now uses `API_PORT` (8000 by default). Nginx and the API health check continue to use the internal port 8000. A conflicting port may be replaced by a free alternative, with all other existing settings preserved. The stop script keeps the database volume. Reset requires an explicit lowercase y before deleting the demo volume and restarting.

The first real launch correctly detected a database password mismatch. After the user explicitly approved synchronizing only the PostgreSQL role password to the existing private settings, network authentication succeeded. Product, order, audit, account, payment and ledger row counts were identical before and after the role update. The real settings file remained byte-identical throughout, and the live stop/restart retained the existing volume. The gateway, tracing and AgentID configurations were retained and both k3d server containers stayed Up.

**Files / Components Affected:**
- `Sanduni/start-agentpay.bat`, `stop-agentpay.bat`, `reset-agentpay.bat` and the three corresponding PowerShell scripts under `Sanduni/scripts/`
- `.gitattributes`, `Sanduni/docker-compose.yml`, `Sanduni/.env.example` and `Sanduni/README.md`

**Decisions:**
- Use the existing Compose project and private settings. The API host port is configurable while the container port stays fixed.
- Preserve every existing setting except the applicable port line on a collision. Generate a new settings file only if absent.
- The localhost port 8080 test used the actual WSO2 listener because that port was already occupied. A separate test held alternate web and API ports with exclusive TCP listeners.
- Interactive progress uses Write-Host intentionally. First-time settings creation uses an exclusive create operation.

**Action Items / Next Steps:**
- [x] Run the settings-generation and idempotence fixtures: all nine generated values had the required length and alphabet, all non-secret template lines were preserved with free ports, LF encoding had no BOM, and no private values appeared in output. Missing required settings stopped with exit 1.
- [x] Verify the 8080 collision selects 8090 while the real app is stopped, test separate web and API listeners including missing API_PORT, and delete the temporary test directories.
- [x] Start the actual app with the existing port, stop while preserving the volume, restart from outside Sanduni, and verify Shopper HTTP 200. The cancellation test returned 0 with all three original containers still running.
- [x] Pass Windows PowerShell 5.1 syntax checks and PSScriptAnalyzer (zero errors; remaining warnings concern intentional interactive output and exclusive settings-file creation).
- [x] Pass 184 backend and 38 frontend tests and the production frontend build. No application code changed.

**Notes for Other Contributors:**\
AgentPay is running at http://localhost:8090 with the existing private configuration. The real demo scenario was retained. No reset was performed, no volume was deleted and no Docker or PC restart was required.

### [2026-12-19 00:31 UTC+05:30] — Refresh the AgentPay Nexus user interface

**User:** Hirun Jayalath\
**Agent:** Assisted work\
**Model:** Recorded in prior revision\
**Type:** Implementation\
**Status:** Completed

**Context:**\
The UI refresh began from main at `70d3376`, including the S1 Windows launchers. The goal was a shared product identity and distinct workspace layouts while preserving the application flow and existing accessible control names.

**Entry:**\
Phase 1 removed member names and decorative page labels, moved technical explanations into Inspector, added persistent light and dark themes, a shield wordmark and favicon, local Inter fonts, consistent surfaces, icons, product category illustrations, loading skeletons and purchase feedback. Phase 2 refined the Shopper conversation and activity, the Wallet payment sheet and mandate view, the Merchant storefront and inventory, the Mock Bank balance and checks, and the Audit Console's trace and operations views. The README describes the theme and Inspector. The implementation validation document records that the Figma file is being updated.

**Files / Components Affected:**
- `Sanduni/frontend/` shared application shell, styles, workspace markup, icons, font dependencies and tests
- `Sanduni/README.md`, `Sanduni/IMPLEMENTATION_VALIDATION.md`

**Decisions:**
- Persist the theme using `agentpay.theme` and apply it before first paint. Loading flags and chat scrolling are presentation-only. Example chips fill the form without submitting.
- Keep all existing test assertions. The placeholder initials remain as a visually hidden fallback and the rendered category illustration is checked by a new test.
- Capture the original main dark theme, both themes at the Phase 1 checkpoint, and both themes for all final sub-views, plus selected-offer and pending-review screenshots. Main had no light theme. All 59 screenshots are 1440 by 900 and are stored outside the repository in the sibling `ui-refresh-shots` directory.
- Keep the baseline Vite version; dependency audit reported an existing critical Vite advisory. The requested font and icon dependencies were added without a Vite upgrade.

**Commits (in order):**
- `559c214` Remove member names from workspace headings and health cards
- `5a4a7c6` Move explanatory copy into Inspector and simplify headings
- `c449f7e` Add persistent light and dark themes with shared colour tokens
- `0603720` Add AgentPay logo, wordmark, favicon and offline Inter font
- `e461aab` Simplify shared surfaces, controls and responsive spacing
- `7b33609` Add illustrations, meaningful icons, skeletons and purchase feedback
- `364ecef` Design the Shopper as a conversational purchase workspace
- `8ad36bb` Style the Secure Wallet as a verified payment sheet
- `9fa3fea` Refresh the Merchant storefront and inventory tables
- `25cfa8c` Present Mock Bank balances, receipts and checks as banking views
- `d58ea41` Refine Audit Console into a compact trace and operations tool

**Action Items / Next Steps:**
- [x] Both phases passed 184 backend tests, 41 frontend tests (38 existing and 3 new) and production builds. The backend diff against main is empty.
- [x] Both phases completed the Sony purchase, Merchant order, Bank debit and exactly 10 audit events; the JBL rejection and scenarios B, C, G and D behaved as expected. Keyboard-only approval passed and the demo data was reset through the requested controls.
- [x] Both phases passed theme persistence, Inspector visibility and 22 axe scans across the 11 sub-views in both themes with zero serious or critical violations. The final run also checked all 22 views at 375 px with no horizontal overflow and confirmed reduced-motion success feedback.
- [x] Verify the final app through the one-click launcher at http://localhost:8090; the existing private settings were byte-identical on each rebuild.

**Notes for Other Contributors:**\
The work remains local on `hirun/ui-refresh`. Final verification ended with demo scenario A restored and the refreshed AgentPay application running. The existing WSO2 configuration was retained. No backend, database schema, API contract, payment state, mandate or audit implementation changed.

### [2026-12-20 16:30 UTC+05:30] — Polish workspace scrolling and numeric figures
**User:** Hirun Jayalath | **Agent:** Assisted work | **Model:** Recorded in prior revision | **Type:** Implementation | **Status:** Completed

**Update:**\
Based on PR #52 (main at c9184e0), the shared and workspace CSS now wraps navigation and category chips at widths of 720 px and above, hides mobile scrollbar tracks with a theme-independent edge fade, and preserves keyboard selection with scroll padding and category snapping. App.tsx scrolls the active workspace into view on selection and resize, respecting reduced motion. Tabular figures are scoped to numerical readouts, so product names and identifiers use proportional figures. The backend (184 tests), frontend (41 tests) and production build passed. Both themes at 1440, 1024, 768 and 375 px passed the layout and active-control checks, and a live Sony purchase with a 150 USD budget completed with Wallet approval, Bank debit and Merchant order. The 88 axe scans reported 14 serious rule occurrences and zero critical findings: the selected-offer label mismatch and existing non-focusable scrollable tables on mobile. Both findings were reproduced against the original main build; the requested CSS and accessible-name scope was preserved. Saved 40 before, 40 after and 6 final mobile screenshots outside the repository in ui-polish-shots. Rebuilt only web; private configuration and API/database containers were unchanged.

**Next:**\
Address the existing selected-offer label and table keyboard-accessibility findings in a separate authorized change.

### [2026-12-20 16:44 UTC+05:30] — Fix selected-offer and table accessibility

**User:** Hirun Jayalath | **Agent:** Assisted work | **Model:** Recorded in prior revision | **Type:** Implementation | **Status:** Completed

**Update:**\
Follow-up to the UI polish at 879027c: the Shopper offer button now names its selected state consistently with its visible text. Seven table wrappers in Shopper, Merchant, Mock Bank, Audit and Wallet are keyboard-focusable, named regions using their visible headings, with the shared focus outline. Backend 184 tests and frontend 41 tests passed; production build passed. All 88 live axe scans (11 views, four widths, both themes) returned zero serious and zero critical findings. Six live table regions were verified, including 12 mobile keyboard-scroll checks; the conditional Rejection log was checked with a browser-only sample event in eight additional axe scans, also with zero serious or critical findings. One live Sony WH-CH720N purchase completed at 128 USD with a 150 USD budget. Web rebuilt; no backend, existing test, dependency or private configuration changes.

**Next:**\
None.

### [2026-12-20 16:52 UTC+05:30] — Add the team setup and usage guide
**User:** Hirun Jayalath | **Agent:** Assisted work | **Model:** Unknown / not exposed | **Type:** Documentation | **Status:** Completed

**Update:**\
Added `Sanduni/docs/TEAM_GUIDE.md` for group members: one-time Windows setup (Git, Docker Desktop, clone into the user folder), the one-click start, stop and reset scripts, finding the private Audit Console token in `Sanduni\.env` without sharing it, a tour of the five workspaces with the refreshed UI (theme toggle, Inspector), demo scenarios A to G, and common problems with their fixes. The README links to it. Labels and messages were checked against the current frontend and the start and reset scripts on main (579f17b). Documentation only; no code changed.

**Next:**\
Update the guide when the start scripts or demo scenarios change.

### [2026-12-21 11:24 UTC+05:30] — Add Playwright E2E tests and CI

**User:** Hirun Jayalath\
**Agent:** Assisted work\
**Model:** Recorded in prior revision\
**Type:** Implementation\
**Status:** Completed

**Context:**\
Starting from main at 8f4a5a2, add repeatable offline E2E coverage and automated pull request checks for the five workspaces.

**Entry:**\
Added 23 Playwright tests across seven component files: Shopper requests, purchase, Wallet rejection, scenarios, security, responsive UI and accessibility. Each test resets a temporary SQLite database through the real API; the launcher uses fake credentials, disables external provider settings and dotenv loading, and guards against reusing the live demo servers. Chromium requests are limited to the test servers. Added CI jobs for backend, frontend, E2E and Docker image builds plus the testing instructions in the README and team guide.

**Files / Components Affected:**
- Sanduni/e2e/ (separate dependencies, launcher, configuration, helpers and tests)
- .github/workflows/ci.yml
- Sanduni/README.md, Sanduni/docs/TEAM_GUIDE.md, Knowledge.md

**Decisions:**
- Default local ports are 8000 and 5173. Local verification used 18000 and 15173 to leave the live demo operational. Tests run sequentially and may only reset a test-owned server.
- Keep application code and existing test assertions unchanged. No test hooks were needed.
- Use the existing environment generator in the fresh CI Docker checkout to create random throwaway credentials.

**Action Items / Next Steps:**
- [x] Python 3.12.16: installed backend requirements and passed 184 tests.
- [x] Node 22.24.0: frontend npm ci, 41 tests and production build passed; E2E npm ci and Chromium installation passed.
- [x] All 23 E2E tests passed on three consecutive runs without retries (106.1 s, 48.0 s, 45.1 s), with 44 axe scans per run and zero serious or critical findings. CI=true passed a fourth run in 47.2 s without retry.
- [x] Workflow YAML parsed and its four jobs, triggers, permissions and dependency order checked. Isolated Docker Compose build of both images passed with fake configuration and a separate project name.

**Notes for Other Contributors:**\
Changes remain local on hirun/e2e-ci. GitHub-hosted execution and Linux-specific browser system dependency installation await the first CI run. The live demo and WSO2 cluster were excluded from testing. No private configuration was accessed and no backend or frontend application files were changed.

### [2026-12-21 11:37 UTC+05:30] — Add the test plan and test report
**User:** Hirun Jayalath | **Agent:** Assisted work | **Model:** Unknown / not exposed | **Type:** Documentation | **Status:** Completed

**Update:**\
Added `Sanduni/docs/TEST_REPORT.md`: scope, strategy, environment, 52 test cases by component (Shopping Agent, Merchant, Secure Wallet, Mock Bank, Audit, WSO2 and UI) mapped to the actual pytest, Vitest and Playwright tests, a requirements traceability table, results (184 backend, 41 frontend, 23 E2E, 44 axe scans, Docker build; all four CI jobs passed on d85288f), the manual live-WSO2 checklist from the demo PC, defects found through testing and known limitations. Test names and counts were collected from main at d85288f. The README Testing section links to it. Documentation only.

**Next:**\
Add the team acceptance (UAT) results when members run their checklist.

### [2026-12-21 11:44 UTC+05:30] — Add the team UAT checklist
**User:** Hirun Jayalath | **Agent:** Assisted work | **Model:** Unknown / not exposed | **Type:** Documentation | **Status:** Completed

**Update:**\
Added `Sanduni/docs/UAT_CHECKLIST.md`: a 22-step user acceptance checklist for each member's PC (setup, purchase, rejection, request types, scenarios B, C, G and D, reset, admin token refusal, Inspector, narrow window, restart) plus four opinion scores and a results summary table. Added section 10 to `Sanduni/docs/TEST_REPORT.md` for the UAT results. Steps and expected values were checked against the E2E tests and the demo data on main (32dcf97). Documentation only.

**Next:**\
Collect each member's results and record them in section 10 of the test report.

### [2026-12-21 12:50 UTC+05:30] — CR0 shared code-quality foundations

**User:** Hirun Jayalath\
**Agent:** Assisted work\
**Model:** Recorded in prior revision\
**Type:** Implementation\
**Status:** Completed

**Context:**\
Prepare the shared backend and frontend for the IN2901 code review, based on main at 992907c.

**Entry:**\
Added Ruff, Prettier and ESLint configuration and shared backend StrEnums and limits based on the existing workflow values. Updated only the shared backend and frontend source files, added public docstrings/JSDoc, centralized the existing HTTP error body, and limited database error handling to SQLAlchemy exceptions with logs that contain only exception types. Added six check constraints covering catalogue stock and prices, cart unit prices, and account balance and limits. Created the shared UI constants and switched the API base to VITE_API_BASE, updating the Docker build and isolated E2E launcher to supply the same URLs.

**Files / Components Affected:**
- Sanduni/backend/app/ shared modules and constants.py; pyproject.toml and requirements-dev.txt
- Sanduni/frontend/ formatter and linter configuration, separate linting dependencies, shared source and Docker configuration
- Sanduni/e2e/start-server.mjs (API base variable only)
- Sanduni/docs/CODE_STANDARDS.md, Knowledge.md

**Decisions:**\
Keep status columns as strings, retain explicit literal types in the HTTP contract, and leave component routers and member-owned source files for their respective reviews. The linter has a separate lockfile and compatible compiler because the existing application uses TypeScript 7.0.2. No existing app dependency version or lock entry changed. New check constraints apply when tables are created; the existing database migration still only adds the supported missing columns.

**Action Items / Next Steps:**
- [x] Scoped Ruff, Prettier and ESLint checks passed.
- [x] SQLite and isolated PostgreSQL 17 both seeded all 187 products and rejected the six invalid field updates; zero stock and balance remain valid.
- [x] Compared old and new database column metadata and OpenAPI: columns/defaults unchanged, only docstring descriptions added to the API schema.
- [x] Backend 184, frontend 41, production build and E2E 23 passed; 44 axe scans reported zero serious/critical findings. Two audit-order assertions failed during the initial concurrent local test run; all 184 passed on a serial rerun with the existing ordering logic preserved.

**Notes for Other Contributors:**\
Component owners can migrate their own status literals and format their own files using CODE_STANDARDS.md. No existing tests, routers, application API paths, JSON fields, error codes or UI text were changed. Local E2E used alternate ports and the PostgreSQL verification used a disposable container, preserving the live demo.

### [2026-12-21 13:15 UTC+05:30] — CR1 Shopping Agent cleanup

**User:** Hirun Jayalath\
**Agent:** Assisted work\
**Model:** Recorded in prior revision\
**Type:** Implementation\
**Status:** Completed

**Context:**\
Prepare the Shopping Agent for the IN2901 code review after PR #58 established the shared standards.

**Entry:**\
Moved request interpretation, offer retrieval, checkout handoff and mandate decisions into the Shopping service. The router handles HTTP and preserves existing Merchant and Wallet imports. Reused existing workflow constants and error codes. Scoped Gemini, AgentID and telemetry error handling to their integration boundaries. The Shopper now shows validation messages for invalid input and retains existing request error messages.

**Files / Components Affected:**
- Sanduni/backend/app/routers/shopping.py and app/services/
- Sanduni/backend/app/shopping_gemini.py, agent_identity.py and agent_telemetry.py
- Sanduni/frontend/src/shopper/ implementation
- Sanduni/backend/tests/test_shopping_service.py and Knowledge.md

**Decisions:**\
Keep Merchant and Wallet interfaces intact. Return audited checkout rejections after the savepoint rolls back so their audit entries still commit. Keep deterministic rules available when Gemini fails and prevent optional telemetry from interrupting purchases.

**Action Items / Next Steps:**
- [x] Scoped Ruff, ESLint and Prettier passed.
- [x] Backend 194 passed, including 10 new service cases. Frontend 41 passed and the production build succeeded.
- [x] Playwright 23 passed. Browser form checks confirmed invalid requests stay local and failed submissions show an error.
- [x] Compared Shopping OpenAPI with the baseline. Only endpoint documentation descriptions changed.

**Notes for Other Contributors:**\
Existing test files and database schemas were preserved. Direct service tests use disposable SQLite. Playwright used isolated ports and test data.

### [2026-12-21 13:53 UTC+05:30] — CR3 Secure Wallet cleanup

**User:** Thejaka Seneviratne\
**Agent:** Assisted work\
**Model:** Recorded in prior revision\
**Type:** Implementation\
**Status:** Completed

**Context:**\
Prepare the Secure Wallet for the IN2901 code review, based on main at d9f0bb5.

**Entry:**\
Moved review validation, approval, rejection, mandate issuance and payment forwarding into the Wallet service. The router retains HTTP responsibilities and the helper interfaces used by Shopping. The Wallet UI uses named workflow values and shows missing validation and request errors while retaining existing messages.

**Files / Components Affected:**
- Sanduni/backend/app/routers/wallet.py and app/services/wallet_service.py
- Sanduni/backend/tests/test_wallet_service.py
- Sanduni/frontend/src/wallet/ implementation and Knowledge.md

**Decisions:**\
Keep the existing signing implementation, signed terms, lookup and write order, and HTTP error responses. The approval route still commits an expiry or changed-terms decision while returning its conflict. Repeated rejection returns the recorded decision without repeating Merchant withdrawal or audit writes.

**Action Items / Next Steps:**
- [x] Serial backend run passed 204 tests, including 10 new direct service cases on disposable SQLite.
- [x] Frontend 41 passed, build succeeded, and Playwright 23 passed.
- [x] Scoped Ruff, Prettier and ESLint passed. Compared Wallet OpenAPI with main and found only endpoint description changes.
- [x] Browser checks confirmed a missing review ID blocks submission, the server conflict message stays visible, and an error lacking text gets a fallback message.

**Notes for Other Contributors:**\
The existing expiry test still controls the approval clock from the router. Existing test files, the shared signing module and the database models were preserved.

### [2026-12-21 14:41 UTC+05:30] — CR2 Merchant cleanup

**User:** Dahamsa Wickramasinghe\
**Agent:** Assisted work\
**Model:** Recorded in prior revision\
**Type:** Implementation\
**Status:** Completed

**Context:**\
Prepare the Merchant component for the IN2901 code review, based on main at `f7a2a89`.

**Entry:**\
Extracted catalogue, cart, checkout, mandate verification, withdrawal, and settlement rules into the Merchant service. The router translates domain errors and preserves the helper signatures used by Shopping and Wallet. The Merchant views use named limits and workflow values, reject overlong searches locally, and display request errors. Malformed input follows the existing error format. A duplicate legacy cart now returns a clear conflict.

**Files / Components Affected:**

- `Sanduni/backend/app/routers/merchant.py`
- `Sanduni/backend/app/services/merchant_service.py`
- `Sanduni/backend/tests/test_merchant_service.py`
- `Sanduni/frontend/src/merchant/` application files and stylesheet
- `Knowledge.md`

**Decisions:**

- Preserve signing, lock order, settlement replay, and audited rejections. Normalize validated payment evidence so omitted optional fields and explicit nulls replay the same way.
- Keep the existing catalogue text, routes, response fields, status values, and database definitions. Leave existing test files byte-identical.

**Action Items / Next Steps:**

- [x] Baseline main passed 204 backend tests, 41 frontend tests, the production build, and 23 Playwright tests.
- [x] The cleanup passed 215 backend tests serially, including 11 direct Merchant service cases with disposable SQLite. All 41 frontend tests, the production build, and all 23 Playwright tests passed.
- [x] Ruff, ESLint, and Prettier passed for the changed source files. The existing Merchant test file has a pre-existing Prettier discrepancy and was kept byte-identical.
- [x] Compared OpenAPI to main and verified that only eight Merchant endpoint descriptions were added. Checked invalid catalogue filters, cart quantity validation, duplicate legacy cart handling, and visible search and load errors in Chromium.

**Notes for Other Contributors:**\
Shopping and Wallet can continue importing the existing adapters from the Merchant router. The service operates directly on a SQLAlchemy session and plain request values. The new tests use disposable SQLite and require no HTTP server.

### [2026-12-22 01:15 UTC+05:30] — CR4 Mock Bank cleanup

**User:** Sathira-Vikasitha\
**Agent:** Assisted work\
**Model:** Recorded in prior revision\
**Type:** Implementation\
**Status:** Completed

**Context:**
Prepare the Mock Bank for the IN2901 code review from main at `236b16e`.

**Entry:**
Moved bank reads and current and legacy authorization rules into the Bank service. The HTTP router retains Wallet authentication, the existing error response format, and the helper interfaces used by existing callers. The authorization keeps the evidence, single use, account status, per-payment limit, UTC daily limit, and balance check order. The read-only Bank workspace uses named values and reports a request failure when no message is available.

**Files / Components Affected:**

- `Sanduni/backend/app/routers/bank.py`
- `Sanduni/backend/app/services/bank_service.py`
- `Sanduni/backend/tests/test_bank_service.py`
- `Sanduni/frontend/src/bank/`
- `Knowledge.md`

**Decisions:**

- Preserve account and debit persistence, public routes, successful response shapes, payment outcomes, and audit behavior. Translate malformed stored legacy evidence and missing checkout references into clear 4xx responses.
- Keep the Wallet adapter signature and both replay paths. Current callers still own their transaction, and the legacy path keeps its existing commit points.
- Keep Bank.test.tsx assertions intact. Verified that the file exactly matches Prettier output for the main version.

**Action Items / Next Steps:**

- [x] Baseline main passed 215 backend tests, 41 frontend tests, the production build, and 23 Playwright tests.
- [x] The cleanup passed 228 backend tests serially, including 13 direct SQLite cases. The 41 frontend tests, the production build, and all 23 Playwright tests passed.
- [x] Scoped Ruff, Prettier, and ESLint passed. OpenAPI matches main after removing four added Bank endpoint descriptions.
- [ ] Wait for GitHub checks and merge through the CR4 pull request if they pass.

**Notes for Other Contributors:**
The Bank views contain no forms. Database models and other components' files were preserved. The direct tests cover first-failure ordering, expired and reused evidence, UTC rollover, single-debit replay, and key conflicts.


### [2026-12-22 11:56 UTC+05:30] — CR5 Audit Console cleanup

**User:** Sanduni Udeshika\
**Agent:** Assisted work\
**Model:** Recorded in prior revision\
**Type:** Implementation\
**Status:** Completed

**Context:**
Prepare the Audit Console for the IN2901 code review from main at `f00d9a2`.

**Entry:**
Moved event recording and filtering, trace timeline retrieval, component health, scenario setup, and reset into the Audit service. The router keeps request parsing, authorization, and HTTP error mapping. Demo data holds the shared seed values and the A–G presets. The console validates the token form, holds the credential in page memory, and displays missing request errors.

**Files / Components Affected:**

- `Sanduni/backend/app/routers/audit.py`
- `Sanduni/backend/app/services/audit_service.py`
- `Sanduni/backend/app/demo_data.py`
- `Sanduni/backend/tests/test_audit_service.py`
- `Sanduni/frontend/src/audit/`
- `Knowledge.md`

**Decisions:**

- Reuse the shared Audit writer for redaction and session timestamp ordering. Event queries retain the timestamp and ID ordering that the trace view relies on.
- Preserve the public routes, successful responses, existing error codes, database schema, event names, and existing UI copy. Unsupported event filters use the shared `invalid_input` error.
- Keep the existing reset behavior. Reset-all clears prior demo rows, including earlier audit entries, then seeds scenario A and records the reset.

**Action Items / Next Steps:**

- [x] Baseline main passed 228 backend tests, 41 frontend tests, the production build, and 23 Playwright tests.
- [x] Cleanup passed 246 backend tests serially, including 18 direct SQLite cases. All 41 frontend tests, the build, and all 23 Playwright tests passed.
- [x] Scoped Ruff, Prettier, and ESLint passed. The existing frontend test file exactly matches Prettier output for main.
- [x] Compared the Audit OpenAPI schema and registered routes with main. Only endpoint descriptions were added. Checked HTTP errors and verified token validation, visible request errors, and in-memory credentials in Chromium.
- [ ] Wait for GitHub checks and merge the CR5 pull request if they pass.

**Notes for Other Contributors:**
The existing health integration test supplies its probe and timeout through the router. The service receives these values explicitly. No shared helper or database model changes were required.

### [2026-12-22 12:26 UTC+05:30] — CR6 application lint and format checks in CI

**User:** Hirun Jayalath\
**Agent:** Assisted work\
**Model:** Recorded in prior revision\
**Type:** Implementation\
**Status:** In Progress

**Context:**\
Enforce the shared code standards on application code during pull request and main branch CI runs.

**Entry:**\
Added a lint job using Python 3.12 and Ruff 0.17.8, plus Node 22 with the frontend and ESLint lockfiles. Prettier and ESLint check frontend source with the same test exclusions. The frontend documentation lists the commands, and the test report records 246 backend, 41 frontend and 23 E2E tests.

**Files / Components Affected:**

- `.github/workflows/ci.yml`
- `Sanduni/backend/app/__init__.py`
- Frontend lint and format configuration, npm scripts, `index.html`, `src/styles.css` and `src/shopper/Shopper.test.tsx`
- `Sanduni/README.md`, `Sanduni/docs/CODE_STANDARDS.md`, `Sanduni/docs/TEST_REPORT.md` and `Knowledge.md`

**Decisions:**

- Retain the separate ESLint install and dependency versions.
- Skip `*.test.tsx` and `test-setup.ts` in both frontend checks. Detect existing line endings so CRLF and LF checkouts pass.
- Use the Linux backend check for the merge decision because the local Windows run hit three audit-order assertions for events with identical timestamps.

**Action Items / Next Steps:**

- [x] Verify Ruff, Prettier and ESLint locally after clean npm installs.
- [x] Verify 41 frontend tests, the production build and 23 Playwright tests locally.
- [x] Verify 246 backend tests passed in Linux CI on baseline `3ce569e`. Windows pytest passed 243 tests.
- [ ] Merge `hirun/cr6-lint-ci` after all five PR checks pass.

**Notes for Other Contributors:**\
The three requested frontend files match formatter output from main. The shared backend package initializer had one trailing blank line removed. Audit source and other members' tests were preserved.

### [2026-12-22 12:37 UTC+05:30] — Preserve SQLite audit event insertion order

**User:** Sanduni Udeshika\
**Agent:** Assisted work\
**Model:** Recorded in prior revision\
**Type:** Bug\
**Status:** Completed

**Context:**\
Correct the Windows audit-order failures recorded in the CR6 entry on 22 December 2026. The timestamp-and-ID order preserved by CR5 could misorder events from separate sessions when their timestamps overlapped.

**Entry:**\
The Audit service queries SQLite by descending row ID so results and limits follow newest-first insertion order. The regression inserts three events at the same timestamp with IDs out of insertion order and an earlier row with a slightly later timestamp. It also checks repeated reads and the result limit.

**Files / Components Affected:**

- `Sanduni/backend/app/services/audit_service.py`
- `Sanduni/backend/tests/test_audit_service.py`
- `Knowledge.md`

**Decisions:**

- Use SQLite's existing row IDs. Per-session timestamp offsets can also make a later insertion's timestamp smaller than an earlier insertion's.
- Retain PostgreSQL's existing timestamp-and-ID order. Its historical ties have no durable insertion key.
- Keep the schema, event writer and API response fields as they are.

**Action Items / Next Steps:**

- [x] Reproduce the new regression on the old query and verify 247 backend tests pass serially on Windows with the fix.
- [x] Verify 41 frontend tests, 23 Playwright tests, Ruff, Prettier and ESLint locally.
- [x] Compile the PostgreSQL query and verify its existing sort.
- [ ] Merge after all five PR checks pass.

**Notes for Other Contributors:**\
The SQLite query uses the table's built-in row ID, including for existing demo databases. No migration is required.

### [2026-12-22 13:05 UTC+05:30] — Record the UAT status in the test report
**User:** Hirun Jayalath | **Agent:** Assisted work | **Model:** Unknown / not exposed | **Type:** Documentation | **Status:** Completed

**Update:**\
Updated section 10 of `Sanduni/docs/TEST_REPORT.md`: member UAT is marked as planned and not yet run. Added a table mapping each core checklist flow (purchase, bank balance, 10 audit events, rejection, scenarios and reset) to the E2E and backend tests that already verify it and to the demo PC run (D1), and stated that these are system tests, not counted as UAT. Documentation only.

**Next:**\
Add member rows to section 10 when anyone completes the UAT checklist.

### [2026-12-22 15:20 UTC+05:30] — Standardize coordination terminology

**User:** Hirun Jayalath | **Agent:** Assisted work | **Model:** Not listed in this entry | **Type:** Update | **Status:** Completed

**Update:**
Standardized the tool-specific wording in the shared coordination protocol and project log. The dated entries, requesting team members, technical decisions, file references, validations, and outcomes are preserved. The attribution note at the start of this log explains the shared metadata label and links to the historical platform and model details. References to the application's Gemini integration remain technical project information.

**Next:**
None.

### [2026-12-22 15:31 UTC+05:30] — Require real secrets and separate services from routers

**User:** Hirun Jayalath\
**Agent:** Claude Code\
**Model:** Unknown / not exposed\
**Type:** Refactor\
**Status:** Completed

**Context:**\
Two code-formatting gaps remained before the code review: fallback secrets in the source, and services importing helpers from routers.

**Entry:**\
The API reads `ADMIN_TOKEN`, `MERCHANT_SIGNING_SECRET` and `TRUSTED_SURFACE_SIGNING_SECRET` without fallbacks and does not start when one is missing or blank. The Shopping and Wallet services call the Merchant, Bank and Wallet services directly. Component errors share the `ServiceError` base, so services no longer handle HTTP exceptions. Unused router adapters were removed. Routes, responses and database tables are the same.

**Files / Components Affected:**

- `Sanduni/backend/app/config.py`, `errors.py`, `main.py`, `security.py`, `transport.py`
- `Sanduni/backend/app/routers/` and `Sanduni/backend/app/services/`
- `Sanduni/backend/tests/`
- `Sanduni/README.md`, `Sanduni/docs/AGENTIC_GOVERNANCE.md`
- `Knowledge.md`

**Decisions:**

- Keep the older cart, checkout and payment routes because stored demo records and the backend and E2E tests use them.
- Import the Wallet service inside `select_offer` because Wallet and Shopping call each other.

**Action Items / Next Steps:**

- [x] Verify 258 backend tests, 23 Playwright tests and Ruff on Linux.
- [ ] Merge after the PR checks pass.
