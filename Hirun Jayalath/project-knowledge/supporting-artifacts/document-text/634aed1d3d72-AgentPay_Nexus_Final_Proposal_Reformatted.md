# AgentPay_Nexus_Final_Proposal_Reformatted.pdf

Source SHA-256: `634aed1d3d72ed63f15175654c844ca36553a791e664ebc93e6c3920d4024b03`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

Project Proposal
 Level 2
 AgentPay - Nexus
 AP2 End-to-End Agentic Payment Web Application
 Reference Implementation
 AgentOps
Group 30
 Faculty of Information Technology
 University of Moratuwa
 2026


## Page 2

Project Proposal
 Level 2
 AgentPay - Nexus
 AP2 End-to-End Agentic Payment Web Application
 Reference Implementation
 AgentOps
Group 30
 Index number
 Name
 [REDACTED:student-id]
 Jayalath J.H.P.H.K.
 [REDACTED:student-id]
 Dahamsa WKMS
 [REDACTED:student-id]
 Seneviratne MVTP
 [REDACTED:student-id]
 Udeshika P S
 [REDACTED:student-id]
 Kamburawala K.K.D.S.V.
 Academic Supervisor
Ms. Nipuni Chandamali
 Industry Mentor Organization
 WSO2
 Faculty of Information Technology
 University of Moratuwa
 2026


## Page 3

i
 Table of Contents
1 Introduction
 1
2 Background and Motivation
 1
3 Problem in Brief and Scope
 1
4 Aim and Objectives
 1
5 Proposed Solution
 2
    5.1 System Operation
 2
    5.2 Technologies and Development Method
 2
    5.3 Evaluation and Feasibility
 2
6 Resource Requirements
 2
7 Work Distribution
 3
8 References
 3
9 Appendix A Plan of Action and Timeline
 4


## Page 4

1
1 Introduction
AgentPay - Nexus is an agent-assisted payment reference system proposed by AgentOps, Group 30, for
IN 2901 with WSO2 as industry mentor. A shopper will describe a purchase, review the checkout,
approve payment through a secure wallet and receive a mock-bank decision and receipt. Using the
Agentic Payment Protocol (AP2), the system will link the request to the transaction through verifiable
evidence [3].
2 Background and Motivation
A request such as "find a headset within my budget" does not authorize an exact payment. Product, price,
merchant, consent and payment authority must remain consistent across services. AP2 defines checkout
and payment mandates, receipts and verification responsibilities [3]. Agent2Agent (A2A) supports agent
communication [1], while the Model Context Protocol (MCP) provides access to tools and data [4].
We aim to apply these protocols across the software development life cycle. Five component owners will
develop interfaces, APIs, data models and tests, with shared integration and supervisor and mentor review.
The central problem is preserving user authorization and transaction integrity throughout the purchase.
3 Problem in Brief and Scope
The project will link conversational intent, approved checkout and payment execution across five
components: Shopping Agent; Merchant and Cart; Secure Wallet and Mandates; Mock Bank and
Payment; and Audit, Transaction and Monitoring. Scope includes catalogue search, price and inventory
checks, explicit approval, signed evidence, mock authorization, receipts and searchable audit records.
All identities, products and funds are simulated. Live banking, real payments and production certification
are excluded. Purchasing without the user present is a stretch goal after baseline acceptance. Protocol
versions will be pinned before implementation, with Docker Compose providing deployment independent
of managed WSO2 services.
4 Aim and Objectives
Aim: To develop a secure agent-assisted payment reference system using AP2, web services and
deterministic validation to preserve user control and traceable authorization from shopping intent to
receipt.
O1. Study agentic commerce, existing approaches, stakeholder needs and payment failure scenarios.
O2. Evaluate AP2, A2A, MCP and supporting technologies; define versioned interfaces and the complete
system design.
O3. Implement and integrate the five components, evidence chain and automated build, test and
deployment pipeline.
O4. Evaluate functional correctness, security, reliability, performance and usability against defined
acceptance criteria.
O5. Complete the reports, individual contribution records, deployment guide and final demonstration.


## Page 5

2
5 Proposed Solution
5.1 System Operation
The Shopping Agent records the request and constraints, then queries the Merchant catalogue. The
Merchant checks price and stock and signs checkout evidence containing items, merchant, total and
expiry. The agent assembles mandates for Wallet approval. The Wallet provides a trusted review surface
and mock credentials; the Mock Bank handles simulated payment processing.
The Wallet displays the exact terms and obtains explicit approval before producing signed evidence. The
Merchant and Bank verify signatures, expiry, identities and checkout binding. The Bank checks balance,
limits and idempotency, recording one decision and ledger entry. The Merchant completes the order only
after a valid result. Outputs include receipts, order status and an audit timeline. Changed checkout terms
require renewed approval; failures produce rejection or a recoverable pending state.
Events record actor, timestamp, trace and transaction IDs, action and outcome. The audit dashboard
provides search, verification history and service health. Deterministic code validates prices, stock,
signatures, balances and state changes; the language model cannot override these controls.
5.2 Technologies and Development Method
The stack comprises React, TypeScript and Tailwind CSS; Python, FastAPI and Pydantic; PostgreSQL;
and WebSockets or server-sent events. AP2 handles payment evidence, with A2A and MCP for agent and
tool interfaces. Security uses OIDC/OAuth 2.0, role-based access, TLS and protected keys. WSO2
identity, gateway and deployment capabilities will be evaluated.
Short sprints, Git, reviewed changes and automated unit, API and integration tests will support
development. CI/CD will build, test and deploy containers, with Docker Compose for reproducible setup
[2]. Complete design precedes the October review; integration precedes the December code review.
Appendix A, Table 2, gives the schedule.
5.3 Evaluation and Feasibility
Acceptance requires an approved purchase with evidence for every critical transition. Tests must reject
invalid signatures, expired or altered evidence, unauthorized access, insufficient funds and duplicate
execution. Repeated requests must create one ledger entry. Targets are 95% of non-LLM API requests
within 2 seconds at 25 concurrent users, 75% coverage of critical backend logic, and restoration within 10
minutes. Usability checks cover consent, keyboard access and clear errors.
Mock assets and one component per member limit complexity. Pinned versions, early interface tests, a
provider-neutral LLM adapter and Docker fallback reduce integration risk. Evaluation findings and
limitations will be documented.
6 Resource Requirements
Resources include computers with 8 GB RAM minimum (16 GB recommended), Windows or Linux,
internet, Git, PostgreSQL, Docker and the selected frameworks. The team will maintain code, mock data
and containers. LLM and WSO2/cloud access require availability and cost confirmation; recorded
responses support repeatable tests. Supervisor and mentor reviews support evaluation.


## Page 6

3
7 Work Distribution
Table 1 assigns each member 20% of team effort. Every owner develops the component UI, APIs,
database schema, tests, documentation and integrations.
Table 1 Individual component ownership and responsibilities
Member and index number
Component and assigned work
Jayalath J.H.P.H.K.
[REDACTED:student-id]
Conversational Shopping Agent
Chat and progress UI; intent and session records; orchestration and
streaming; Merchant, Wallet and Audit integration.
Dahamsa WKMS
[REDACTED:student-id]
Merchant and Cart
Catalogue, cart and admin UI; search, pricing, inventory and
checkout APIs; orders and payment-result validation.
Seneviratne MVTP
[REDACTED:student-id]
Secure Wallet and AP2 Mandates
Approval UI and records; mandates, signing, verification and access
controls; Merchant and Bank integration.
Udeshika P S
[REDACTED:student-id]
Audit, Transaction and Monitoring
Audit dashboard; event collection, correlation, search and reporting;
append-only records; integration with all components.
Kamburawala K.K.D.S.V.
[REDACTED:student-id]
Mock Bank and Payment
Account and payment UI; balance, limits, authorization and
idempotency; ledger and receipts; Wallet and Merchant integration.
All members share requirements, reviews, CI/CD, deployment, end-to-end testing and presentations, and
provide component Dockerfiles, health checks and audit events. Each member allocates 55% to
development, 15% to integration, 15% to testing, 10% to documentation and deployment, and 5% to
reviews and presentations. Issues, commits and meeting records track contributions.
8 References
[1] A2A Protocol Working Group. Agent2Agent Protocol Specification.
 https://a2a-protocol.org/latest/specification/
[2] Docker. Docker Compose Documentation.
 https://docs.docker.com/compose/
[3] Google Agentic Commerce. Agentic Payment Protocol Specification, v0.2.
 https://github.com/google-agentic-commerce/AP2/
blob/main/docs/ap2/specification.md
[4] Model Context Protocol. Specification.
 https://modelcontextprotocol.io/specification/
All online references accessed 17 September 2026.


## Page 7

4
9 Appendix A Plan of Action and Timeline
Table 2 maps objectives O1-O5 to activities and tentative Faculty deadlines. Intervening windows are
proposed team activities. Aug dates are scheduled milestones, without implying completion.
Table 2 Project activities and scheduled completion dates
Period or deadline
Activity and expected deliverable
3 Aug 2026
Draft Project Proposal submission.
Initial problem, scope and approach (O1).
4-31 Aug 2026
Study existing approaches and refine requirements, objectives and
responsibilities (O1-O2).
31 Aug: Revised Project Proposal submission.
1 Sep-18 Oct 2026
Complete architecture, data models, UI prototypes, contracts, threat
analysis and test plan. Pin protocols; establish Git and CI (O2).
19 Oct 2026
Interim Report submission and Presentation.
Entire system design evaluated; 10% of final marks. All members present
component designs (O2, O5).
20 Oct-15 Nov 2026
Build five components, mock data, unit tests, containers and audit events.
Begin integration against agreed interfaces (O3).
16 Nov-20 Dec 2026
Integrate approved purchase, evidence, receipts and failure handling.
Complete CI/CD and demo deployment (O3-O4).
21 Dec 2026
Submit codebase for code review.
Integrated code, checks, deployment guide and contribution records; 15%
of final marks.
22 Dec 2026-24 Jan
2027
Resolve review findings; test security, integration, performance, recovery
and usability. Record results and fixes (O4).
25 Jan-15 Feb 2027
Document evaluation, system and contributions (O5).
15 Feb: Draft Final Report submission.
16-20 Feb 2027
Obtain mentor feedback and update meeting records.
20 Feb: Submit Company feedback form and Supervisor Meeting
record book.
16-28 Feb 2027
Revise report, run regression and deployment checks, and rehearse the
demonstration (O4-O5).
1 Mar 2027
Final Report submission and Presentation.
Deliver report, demonstration and contribution evidence (O5).
All members share these milestones. Reviews continue throughout development, with February reserved
for final corrections. Stretch features require baseline acceptance and must not delay submission.

