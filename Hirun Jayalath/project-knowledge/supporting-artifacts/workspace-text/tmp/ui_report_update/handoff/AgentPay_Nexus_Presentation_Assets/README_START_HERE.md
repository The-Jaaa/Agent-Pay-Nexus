# AgentPay Nexus — Presentation Handoff Pack

**Prepared:** 20 October 2026

## IMPORTANT: What is current and what is not

- **Live Figma** is the authoritative, current interactive UI. All screenshot PNGs in this ZIP are **earlier Google Stitch exports**. They are useful for placement and visual reference but **do not fully reflect the Phase 4–6 Figma changes** (six module flows, collapsible sidebar, revised payment-pending flow, exception overlays, consolidated Admin). Replace chosen slides with fresh Figma exports when possible.
- This pack is for an **interim evaluation**. The lecturer specifically expects usable Figma prototypes in live demonstrations, not just screenshots; this slide brief is supplementary.
- Present AP2/payment, mock bank, signed mandates, fixture resets and rejection results as **proposed backend functionality illustrated by the prototype** unless supported by independently demonstrated implementation evidence.
- WSO2 is the **industry mentor**; Choreo is the **proposed primary deployment target**, not proof that a working deployment is already available.

## What to put in the FIVE-MINUTE GROUP presentation

**Recommended: five concise slides (plus an optional sixth for the happy path).** Do not put 15 UI screens on the group slides; each member can demo their own module in the separate individual segment. Lecturer guidance: five minutes for the group overview and approximately five minutes for each member (IT degree, verify your department instructions).

| Slide | Heading | Contents | Visual / file | Time |
|---|---|---|---|---|
| 1 | AgentPay - Nexus: Problem & Aim | Natural-language shopping intent must not itself authorize payment. Aim: link intent, checked merchant checkout, human approval, mock bank decision and traceable receipt. | Project title + small logo/flow | 45s |
| 2 | Proposed Solution & User Journey | Show five components and one shopper story: $150 budget → $128 Sony offer → exact-terms Wallet approval → mock-bank check → receipt and audit. Separate AI from deterministic payment authorization. | `03_Speaker_And_Editor_Notes/AP2_User_Journey.mmd` + **two** UI thumbnails (Shopper, Wallet) | 65s |
| 3 | Architecture & Core Security Design | Component roles: Shopping Agent, Merchant, Wallet, Mock Bank, Audit. Sign/verify evidence, exact-term binding, human consent, TTL, balance/limits, idempotency, append-only trace. Show **completed UML Use Case Diagram** if available rather than pretending this high-level map is a finalized UML design. | Diagram / technical design supplied by team; `01_.../02_Secure_Wallet_Consent.png` optional | 55s |
| 4 | UI/UX & Demonstration Readiness | One consistent app; six official ACTIVE module workflows, fifteen active core screens, shared sidebar. **Two hero views**: Shopper and Secure Wallet; show Figma live for actual interactions. Mention B–F negative-test overlays, not all of them visually. | `01_Shopping_Agent.png` and `02_Secure_Wallet_Consent.png` **or fresh Figma exports** | 55s |
| 5 | Methodology, Tech, Project Progress, Team Contributions | Short sprint development with Git/reviews/tests; proposed React/TS/Tailwind, Python/FastAPI, PostgreSQL, AP2/A2A/MCP, Choreo primary/Docker Compose fallback. Five named module owners. Mark prototype design as complete/structurally linked, **do not claim backend deployed**. Link current WBS/Gantt and actual Git contributions. | Team ownership chart; verified Gantt/progress evidence | 60s |
| Optional 6 | Preview: Happy Path & Failure-Safe Design | Mini storyboard: shop → review → simulate authorization → receipt; changed-price reconsent; signature/insufficient-funds rejection; replay does not double-charge. Use only if speaker can keep within allotted time. | Figma live / image montage | optional |

## Recommended MAIN presentation UI visuals

Use **two screenshots at most** on the team overview slides: Shopper + Secure Wallet. Bank and Audit can appear as smaller secondary panels only if space permits. The full six-card screenshot set is for the appendix and individual presentations.

| Priority | Screen from CURRENT Figma | Link | Why it matters | Provided image |
|---|---|---|---|---|
| 1 | 01 Shopping Agent | [Open Figma](https://www.figma.com/design/7RBC36fH0yvrNkzyW6HbOQ/AgentPay-Nexus?node-id=164-1590) | Shopper interface: intent, matched products, checkout handoff | `01_Recommended_Slide_Images/01_Shopping_Agent.png` (older Stitch) |
| 2 | 02 Secure Wallet Consent | [Open Figma](https://www.figma.com/design/7RBC36fH0yvrNkzyW6HbOQ/AgentPay-Nexus?node-id=164-2896) | Trusted, human approval: exact terms, $128 total and wallet card | `01_Recommended_Slide_Images/02_Secure_Wallet_Consent.png` (older Stitch) |
| 3 | 03 Merchant Inventory Orders | [Open Figma](https://www.figma.com/design/7RBC36fH0yvrNkzyW6HbOQ/AgentPay-Nexus?node-id=164-4042) | Merchant stock, reserved checkouts and valid order completion | `01_Recommended_Slide_Images/03_Merchant_Inventory_Orders.png` (older Stitch) |
| 4 | 04 Mock Bank Authorization | [Open Figma](https://www.figma.com/design/7RBC36fH0yvrNkzyW6HbOQ/AgentPay-Nexus?node-id=164-5265) | Bank mandate verification, idempotency and single ledger debit | `01_Recommended_Slide_Images/04_Mock_Bank_Authorization.png` (older Stitch) |
| 5 | 05 End To End Audit | [Open Figma](https://www.figma.com/design/7RBC36fH0yvrNkzyW6HbOQ/AgentPay-Nexus?node-id=164-5956) | End-to-end trace across the five components | `01_Recommended_Slide_Images/05_End_To_End_Audit.png` (older Stitch) |
| 6 | 06 Demo Admin Controls | [Open Figma](https://www.figma.com/design/7RBC36fH0yvrNkzyW6HbOQ/AgentPay-Nexus?node-id=164-6761) | Authorized demo fixture controls; latest Figma is consolidated A–F | `01_Recommended_Slide_Images/06_Demo_Admin_Controls.png` (older Stitch) |

## Individual member demos / appendix suggestions

| Member from proposal | Component | Figma screens to show live | Key talking point |
|---|---|---|---|
| Jayalath J.H.P.H.K. | Shopping Agent | Shopping `164:1590`, Activity `164:2546` | Natural-language intent to verified catalogue offer and Wallet handoff |
| Seneviratne MVTP | Secure Wallet & AP2 Mandates | Review `164:2896`, Vault `164:3639` | Explicit exact-terms approval, credential choice, why revised price requires renewed consent |
| Dahamsa WKMS | Merchant & Cart | Inventory `164:4042`, Storefront `164:4448` | Stock reservation, price checks, correct order-completion gate |
| Kamburawala K.K.D.S.V. | Mock Bank & Payment | Authorization `164:5265`, Accounts/Receipt `164:5642` | Deterministic checks, idempotency and one-debit invariant |
| Udeshika P S | Audit/Monitoring | Trace `164:5956`, Health `164:6323` | End-to-end trace and rejected-evidence events |
| Shared/authorized testers | Demo Administration | Admin `164:6761` | Selected fixture A–F, illustrative preview, guarded reset, sample records—not a real backend reset |

## Evidence and incomplete materials

The interim evaluation rubric calls for Use Case, Activity, Class, Sequence, and ER diagrams; SRS/user stories; software process and technology justifications; project plan/WBS/Gantt; collaborative implementation; and individual contributions. **This ZIP does not invent any missing final diagrams, SRS, implementation evidence, or progress records.** Obtain those separately from each responsible team member.

### Do not overclaim

- Figma prototypes show **designed UI behavior**. They do not prove signature algorithms, payments, authentication permissions, data persistence, or service integrations run.
- The demo fixture A–F buttons are preview-only in Figma. Present them as designed negative-test cases, not executed live bank tests.
- The model selector on Shopping must not identify a connected AI model unless integration telemetry confirms it.
- Technical IDs/cryptographic signatures belong in authorized inspectors, not default consumer slides.
- Lecturer said Figma prototype should be demonstrated interactively; slides are not substitutes.

## Sources consulted

- `04_Reference_Documents/AgentOps_Proposal.pdf`: original project scope, five owners, technologies, and targets.
- `04_Reference_Documents/IN2901_Interim_Evaluation_Criteria.pdf`: university evaluation requirements.
- `04_Reference_Documents/Guidelines_Interim_Report.pdf`: report-specific requirements (not a request to reproduce report chapters on slides).
- Interim preparation session transcript supplied to the project: five-minute project overview, individual demo, diagrams, live UI, ownership, and evidence. The short `Presenter_Checklist.md` summarizes its implications.
- Current Figma IDs and Phase 4–6 work were taken from our recent project work. Links open up-to-date designs.

## Quick handoff

1. Friend uses the supplied **presentation outline** and the two recommended UI PNG references.
2. For accurate current visuals: open the matching Figma frame link and **export the CURRENT frame as PNG**; replace the older Stitch image.
3. Team supplies finalized UML/ER diagrams, current WBS/Gantt and genuine Git/progress evidence.
4. Prepare Figma Present-mode tab in advance and demo real click navigation at the individual evaluation.
5. Do not put slide-dense technical payloads or raw token material into the group overview.
