# Chapter 1 targeted revision for review

Baseline: the current 89-page academic revision. Only the five paragraphs below were changed. Ten other Chapter 1 paragraphs, including the five objectives, were checked and retained. Chapter 2 onward, preliminary pages, references, figures, tables, styles and section settings were not edited.

Each example identifies an evidence-based change in explanation, rather than a change made solely to vary the wording. Existing protocol citations are retained; added [2] citations refer to the report's existing final-proposal entry.
## 1. 1.2 Background and motivation

**Before**

A conversation can help a shopper find a product, but a request such as finding a headset within a budget leaves important transaction details undecided. The shopper still needs to check the merchant, item, quantity, price, expiry and final payment amount. The design therefore needs a clear approval step at which these exact terms are visible and the shopper can accept or reject them.

**After**

In the Shopper workspace prototype, a request for an in-stock wireless headset under $150 leads to a sample $128 offer from TechZone LK. Selecting this offer still leaves a separate decision: whether to authorize that exact purchase. AgentPay Nexus places this decision in the Secure Wallet, where the shopper reviews the merchant, item, quantity, amount, expiry and constraints before approving or rejecting it [2].

**Substantive improvement**

Replaces the hypothetical shopping example with the actual prototype request and sample offer. It connects those values to the Wallet approval requirement instead of making a general claim about conversational shopping.

**Evidence checked**

Shopper workspace HTML: request, TechZone LK, $150 budget and $128 sample offer; trusted purchase-review HTML: item, quantity and approval controls; final proposal physical pp. 5 and 9, FR-02 and FR-07. Prices are prototype data, not a completed transaction.

## 2. 1.2 Background and motivation

**Before**

The Agentic Payment Protocol (AP2) links checkout and payment authorization through verifiable evidence. Agent2Agent (A2A) and the Model Context Protocol (MCP) address communication and tool access [1, 6, 8]. These different responsibilities inform the project design: the conversation can assist with selection, while deterministic services retain control over authorization. AgentPay Nexus examines this arrangement with mock funds in a controlled academic setting.

**After**

The Agentic Payment Protocol (AP2) links checkout and payment authorization through verifiable evidence. Agent2Agent (A2A) and the Model Context Protocol (MCP) address communication and tool access [1, 6, 8]. In AgentPay Nexus, the Shopping Agent may interpret a request and obtain product information, but Merchant code must check price and stock, and Bank code must check funds and limits. The proposal requires these decisions to remain deterministic, so a model response cannot override a failed check [2].

**Substantive improvement**

Keeps the existing protocol explanation and citations. The changed portion names the exact services and checks covered by the deterministic-control requirement, giving a reason for the project boundary rather than repeating its mock setting.

**Evidence checked**

Final proposal physical pp. 4-6, 9-10: system operation, FR-05, FR-11 and NFR-02; Shopping Agent Use Case model: discovery and Wallet handoff. Existing references [1], [6] and [8] retained without new protocol claims.

## 3. 1.3 Problem and project scope

**Before**

The main problem is to keep the original request, approved checkout and payment execution consistent across components owned by different team members. Checkout terms may change, evidence may expire or be altered, an account may have insufficient funds, and requests may arrive more than once. Each case needs a defined response. The shopper should understand why a purchase stopped, and the team should be able to follow the same outcome through related audit events.

**After**

Once the shopper approves a checkout, its terms must remain bound to the payment request. A changed price requires renewed Wallet review. Expired or altered evidence, or insufficient funds, must produce a rejection or decline that the shopper can understand. A retry needs different handling: the Bank must avoid another debit or ledger entry, while the Merchant must avoid completing the order again. The design links the original shopping request, checkout and payment result through identifiers and audit events so that the team can trace where a purchase was accepted or stopped [2].

**Substantive improvement**

Preserves the original failure cases but explains the responsibility behind them. In particular, it distinguishes Bank replay protection from Merchant order-completion protection and explains what the audit trail is intended to establish.

**Evidence checked**

Final proposal physical pp. 5, 9-10: FR-10-FR-16, NFR-03, NFR-05 and NFR-13; corrected Merchant and Bank Sequence models: matching replay, conflict rejection, one execution and completeOrder once. No runtime guarantee is claimed.

## 4. 1.5 Proposed solution and interim position

**Before**

In the proposed journey, the shopper uses the Shopping Agent and Merchant catalogue to select a purchase, then moves to the Wallet to review it. The Bank checks the payment request and simulated account. The Merchant completes the order only after validating a successful result. All five components emit audit events. The proposed implementation combines a typed web frontend, Python services and transactional storage, with Choreo as the primary deployment target and Docker Compose as the fallback.

**After**

The proposed flow starts with the Shopping Agent obtaining product information from Merchant and handing the selected checkout to Wallet for review. Wallet provides the approval screen and prepares payment evidence for the approved checkout. The Mock Bank owns account and payment checks; Merchant must validate the returned result before completing the order. Every component submits its outcome to Audit. The selected stack uses React and TypeScript for the frontend, Python services and PostgreSQL for storage. Choreo remains the proposed primary deployment environment, with Docker Compose as the fallback [2].

**Substantive improvement**

Names the Audit service and the selected technologies instead of using broad labels such as typed frontend and transactional storage. It retains the important condition that Merchant validates the payment result, and presents the whole paragraph as a proposed flow.

**Evidence checked**

Final proposal physical pp. 5-6 and 9: selected stack, deployment, FR-07-FR-14; Merchant Sequence model: Wallet evidence, Bank authorization and Merchant result validation. This does not assign the unresolved CheckoutMandate signing role.

## 5. 1.5 Proposed solution and interim position

**Before**

The work completed so far consists of the requirements, design models and interface prototypes. The HTML prototypes contain sample states and some local interactions. They do not yet form an integrated application built with the selected stack. The report therefore describes design and prototype work separately from the backend, database, integration and testing work that remains.

**After**

At this interim stage, the available artefacts are the requirements, the corrected UML models and eleven HTML interface prototypes. The screens cover shopping and checkout, Wallet review, Bank decisions, audit traces and demonstration controls. They contain sample balances, receipts and verification states, with local interactions such as simulated approval or a changed checkout price. These screens allow the proposed journey to be reviewed, but they do not demonstrate persistent transactions or connected backend services. Database implementation, service integration and measured testing remain unfinished.

**Substantive improvement**

Replaces a broad progress statement with an inventory of the artefacts that actually exist and examples of their local behavior. The distinction between a displayed sample outcome and an implemented service is preserved without repeating the same qualification in every sentence.

**Evidence checked**

Latest local UML package and eleven code.html files in UI wireframes.zip; approval function simulateApproval(), verifier triggerTamperSimulation(), and admin screen text stating that its controls are UI-only. Current confirmed progress remains UML/design and UI prototypes; no new implementation or test result is inferred.

## Review boundary

No personal experience, implemented backend behavior, deployed service or testing achievement has been added. The $150 budget and $128 price are explicitly prototype data. The existing mandate-signing discrepancy is not resolved by these Chapter 1 edits. Chapter 2 has not been revised and will remain untouched until Chapter 1 is reviewed and approved.
