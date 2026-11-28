# AgentPay_Nexus_Final_Proposal.pdf

Source SHA-256: `09b7b2246f0ac26d3a3e5d6f4a06c6f84401679ea30a2b6e84a6197ad7123d5b`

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
AgentPay - Nexus is a proposed web-based reference implementation of an agent-assisted purchase,
developed by AgentOps, Group 30, for IN 2901 with WSO2 as the industry mentor organization. A
shopper will express a request conversationally, review an exact checkout, approve payment through a
secure wallet, and receive a mock-bank decision and receipt. The system will preserve evidence
connecting the original request to the final transaction. It will demonstrate the Agentic Payment Protocol
(AP2) using simulated products, identities and funds [3].
2 Background and Motivation
A shopping request such as "find a headset within my budget" does not itself specify an authorized
payment. Product selection, price, merchant, consent and payment authority must remain consistent as
separate services process the request. AP2 defines checkout and payment mandates, receipts and
verification responsibilities to address this trust boundary [3]. Agent2Agent (A2A) supports
communication between independent agents [1], while the Model Context Protocol (MCP) provides
structured access to external tools and data [4].
Our motivation is to apply these protocols in a demonstrable software system covering the complete
development life cycle. Five component owners will develop their interfaces, APIs, data models and tests,
with shared integration and academic and industry review. The central problem is preserving verifiable
user authorization and transaction integrity throughout an agent-assisted purchase.
3 Problem in Brief and Scope
The project will address the absence of a continuous, verifiable link between conversational shopping
intent, approved checkout and payment execution across collaborating services. The baseline covers a
Shopping Agent, Merchant and Cart, Secure Wallet and Mandates, Mock Bank and Payment, and Audit,
Transaction and Monitoring service. It includes catalogue search, inventory and price checks, explicit
approval, signed evidence, mock authorization, receipts and a searchable audit trail.
Only mock assets will be used. Real funds, live banking or card-network integration, and production
certification are outside scope. Constrained purchasing without the user present is a stretch goal after the
baseline passes testing. Protocol versions will be fixed before implementation, and Docker Compose will
provide a reproducible deployment independent of a managed WSO2 environment.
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
The shopper supplies a natural-language request and constraints such as budget and quantity. The
Shopping Agent records the intent and queries the Merchant catalogue. The Merchant validates current
price and inventory and produces signed checkout evidence containing items, merchant, total and expiry.
The agent assembles mandate contents for approval through the Wallet. The Wallet acts as the trusted
review surface and mock credential provider; the Mock Bank represents payment processing. Audit is an
application service supporting these roles.
The Wallet displays the exact checkout and payment terms and obtains explicit approval before producing
signed authorization evidence. The Merchant and Mock Bank verify the relevant signatures, expiry,
identities and checkout binding. The bank also checks mock balance, limits and idempotency before
recording one payment decision and ledger entry. The Merchant completes the order only after a valid
payment result. Outputs include checkout and payment receipts, order status and a correlated audit
timeline. A changed checkout requires renewed approval; failures produce a structured rejection or
recoverable pending state.
Every component emits events with actor, timestamp, trace ID, transaction ID, action and outcome. The
audit dashboard supports search, verification history and service health. Deterministic code controls
prices, inventory, signatures, balances and state transitions. The language model assists shopping
interpretation and cannot override these checks.
5.2 Technologies and Development Method
The planned stack is React, TypeScript and Tailwind CSS for interfaces; Python, FastAPI and Pydantic
for APIs; PostgreSQL for transactional records and audit data; and WebSockets or server-sent events for
progress updates. AP2 governs payment evidence; A2A and MCP provide agent and tool interfaces.
Authentication will use OIDC/OAuth 2.0 with role-based access, TLS and protected signing keys. WSO2
identity and available gateway or deployment capabilities will be evaluated.
We will use iterative development with short sprints, Git version control, reviewed changes and
automated unit, API and integration tests. CI/CD will build containers, run checks and deploy a
demonstration environment. Docker Compose supports the multi-service setup [2]. Requirements and
technology study precede the October system-design review; implementation and integration precede the
December code review. Appendix A, Table 2, sets out the activity schedule and deliverables.
5.3 Evaluation and Feasibility
Acceptance requires a complete approved purchase and linked evidence for every critical transition. Tests
must reject invalid signatures, expired or altered evidence, unauthorized access, insufficient funds and
duplicate execution. Repeated payment requests must create only one ledger entry. Targets are 95% of
non-LLM API requests within 2 seconds at 25 concurrent demo users, at least 75% statement coverage of
critical backend logic, and environment restoration within 10 minutes. Usability checks will cover clear
consent, keyboard access and readable errors.
The mock scope and one full-stack component per member keep implementation manageable. Version
pinning, early interface tests and a provider-neutral LLM adapter reduce integration risk. If WSO2 hosting
is unavailable, the complete baseline will run with Docker Compose. Test findings and limitations will be
recorded in the final report.
6 Resource Requirements
Required resources are development computers (8 GB RAM minimum; 16 GB recommended), Windows
or Linux, internet access, Git, the selected frameworks, PostgreSQL and Docker. The team will maintain
source code, mock datasets and container configurations. LLM access and any WSO2 or cloud
environment require availability and cost confirmation; recorded responses will support repeatable tests.
Supervisor and mentor reviews will support design and evaluation.


## Page 6

3
7 Work Distribution
Table 1 assigns one full-stack component to each member, targeting 20% of total team effort per member.
Each owner is responsible for the component UI, APIs, PostgreSQL schema, automated tests,
documentation and its side of every integration.
Table 1 Individual component ownership and responsibilities
Member and index number
Component and assigned work
Jayalath J.H.P.H.K.
[REDACTED:student-id]
Conversational Shopping Agent
Chat and progress UI; intent, conversation and session records; agent
orchestration and streaming; Merchant, Wallet and Audit integration.
Dahamsa WKMS
[REDACTED:student-id]
Merchant and Cart
Catalogue, search, cart and admin UI; pricing, inventory, checkout
and order APIs; product and order records; payment-result validation.
Seneviratne MVTP
[REDACTED:student-id]
Secure Wallet and AP2 Mandates
Trusted approval UI; checkout and payment evidence; signing,
verification and role controls; mandate and approval records;
Merchant and Bank integration.
Udeshika P S
[REDACTED:student-id]
Audit, Transaction and Monitoring
Audit dashboard and trace viewer; event ingestion, correlation, search
and reporting; append-only events and status records; integration with
all components.
Kamburawala K.K.D.S.V.
[REDACTED:student-id]
Mock Bank and Payment
Account, payment and receipt UI; balance, authorization, limits and
idempotency checks; ledger and receipts; Wallet and Merchant
integration.
All five members share requirements, protocol selection, design review, security review, CI/CD,
deployment, end-to-end testing and presentations. Each will supply a Dockerfile, health checks and audit
events. Within each member's effort, the planned split is 55% component development, 15% integration,
15% testing, 10% documentation and deployment, and 5% reviews and presentations. Progress and
contributions will be tracked through issues, commits, reviews and supervisor meetings.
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
Online sources accessed 17 September 2026. Implementation versions will be recorded in the project
repository.


## Page 7

4
9 Appendix A Plan of Action and Timeline
Table 2 maps objectives O1-O5 to development activities and the Faculty evaluation schedule. Faculty
deadlines are tentative; intervening activity windows are the proposed team plan. The August dates are
retained as scheduled milestones and do not indicate completion. The plan runs to the final submission
and presentation on 1 March 2027.
Table 2 Project activities and scheduled completion dates
Period or deadline
Activity and expected deliverable
3 August 2026
Draft Project Proposal submission.
Initial problem, scope and approach (O1).
4-31 August 2026
Study existing approaches and refine requirements, objectives and
responsibilities (O1-O2).
31 August: Revised Project Proposal submission.
1 September-18 October
2026
Complete architecture, data models, UI prototypes, API and protocol
contracts, threat analysis and test plan. Pin protocol versions; establish
repository and CI skeleton (O2).
19 October 2026
Interim Report submission and Presentation.
Entire system design evaluated; 10% of final marks. All five members
present their component designs (O2, O5).
20 October-15 November
2026
Develop the five components in parallel using agreed interfaces. Add mock
data, unit tests, container builds and audit events; begin integration (O3).
16 November-20
December 2026
Complete the baseline approved purchase, evidence chain, receipts and
failure handling. Integrate CI/CD and deploy the demonstration
environment (O3-O4).
21 December 2026
Submit codebase for code review.
Provide integrated code, automated checks, deployment instructions and
contribution records; 15% of final marks.
22 December 2026-24
January 2027
Address code-review findings. Run security, integration, performance,
recovery and usability tests; resolve defects and record results (O4).
25 January-15 February
2027
Consolidate evaluation, system documentation and individual contributions
(O5).
15 February: Draft Final Report submission.
16-20 February 2027
Obtain mentor feedback and update meeting records.
20 February: Submit Company feedback form and Supervisor
Meeting record book.
16-28 February 2027
Apply report feedback, complete regression checks, verify reproducible
deployment and rehearse the final demonstration (O4-O5).
1 March 2027
Final Report submission and Presentation.
Deliver the completed report, system demonstration and individual
contribution evidence (O5).
All component owners follow the same milestones. Integration, test results and documentation will be
reviewed throughout development; the final February window reserves time for corrections. Stretch
features will proceed only after baseline acceptance and without delaying Faculty deliverables.

