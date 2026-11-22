# AgentPay_Nexus_Unsigned_Updated.pdf

Source SHA-256: `c1bf49396af603ef3524682725b2c00b1864a14c18c3b59c3998c9140e52fc6b`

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
 Academic Supervisor Signature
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
    2.1 Background Research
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
    5.3 Development and Testing Tools
 3
    5.4 Evaluation and Feasibility
 3
6 Resource Requirements
 3
7 Work Distribution
 4
8 References
 4
Appendix A Plan of Action and Timeline
 5
Appendix B Functional Requirements
 6
Appendix C Non-Functional Requirements
 7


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
2.1 Background Research
Research reviewed AP2, A2A and MCP. AP2 separates intent from checkout and payment authorization
through linked mandates and receipts [3]; A2A covers agent task exchange [1]; and MCP provides
controlled tool and data access [4]. Payment decisions therefore remain deterministic outside the language
model.
Table 1 Similar projects and protocols
Related project
Relevant capability
Relationship to AgentPay - Nexus
Google AP2 samples [6]
AP2 SDK, scenarios and web client.
Closest baseline; Nexus adds separate Merchant,
Wallet, Mock Bank and Audit services with Choreo
delivery.
ACP / Instant Checkout [7]
Confirmed chat checkout, scoped tokens and
merchant control.
Similar human-present flow; Nexus emphasizes AP2
mandates, mock-bank verification and audit.
x402 protocol [8]
Paid-resource protocol with facilitator
verification and settlement.
Similar replay and verification controls; Nexus
models retail checkout rather than resource payment.
The comparison supports explicit approval, signed evidence, idempotency and an auditable transaction
trail. Choreo is the managed target [5], with Docker Compose as the fallback [2].
3 Problem in Brief and Scope
The project will link conversational intent, approved checkout and payment execution across five
components: Shopping Agent; Merchant and Cart; Secure Wallet and Mandates; Mock Bank and
Payment; and Audit, Transaction and Monitoring. Scope includes catalogue search, price and inventory
checks, explicit approval, signed evidence, mock authorization, receipts and searchable audit records.
All identities, products and funds are simulated. Live banking, real payments and production certification
are excluded. Purchasing without the user present is a stretch goal after baseline acceptance. Protocol
versions will be pinned before implementation. WSO2 Choreo is the primary deployment target, subject
to the tools and access provided by WSO2; Docker Compose remains the local development and fallback
option.


## Page 5

2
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
5 Proposed Solution
5.1 System Operation
The Shopping Agent records the request and constraints and queries the Merchant catalogue. The
Merchant validates price and stock and signs checkout evidence. The agent sends mandates to the Wallet
for approval. The Wallet is the trusted review surface and mock credential provider; the Mock Bank
performs simulated payment processing.
The Wallet displays the exact terms and obtains approval before producing signed evidence. The
Merchant and Bank verify signatures, expiry, identities and checkout binding. The Bank checks balance,
limits and idempotency and records one decision. The Merchant completes the order only after a valid
result. Changed terms require renewed approval; failures return a structured rejection or pending state.
Every component records actor, time, trace and transaction IDs, action and outcome. The audit dashboard
supports search and service health. Deterministic code validates price, stock, signatures, balances and state
changes; the language model cannot override these controls.
5.2 Technologies and Development Method
Table 2 summarizes the selected technologies and their roles. Development uses short sprints, Git, reviews
and automated tests. Subject to WSO2 access, Choreo is the primary CI/CD and deployment environment
[5]; Docker Compose supports local integration, demonstrations and fallback deployment [2].


## Page 6

3
Table 2 Technology stack and purpose
Area
Selected technology
Purpose
Web frontend
React, TypeScript, Tailwind CSS
Reusable, typed and responsive interfaces.
Real-time updates
WebSockets; SSE where appropriate
Stream agent, checkout, approval, payment and audit status.
Backend services
Python 3.11+, FastAPI, Pydantic
Typed asynchronous APIs, validation and OpenAPI
documentation.
Data
PostgreSQL
Transactional carts, inventory, balances, ledgers and evidence
metadata.
Agent and protocols
Provider-neutral LLM adapter; AP2, A2A,
MCP, REST/JSON
Interpret shopping intent while using versioned evidence and
interoperable interfaces.
Identity and security
OIDC/OAuth 2.0,
JWT/SD-JWT-compatible evidence,
signatures, TLS, RBAC
Authenticate participants, restrict privileges and protect
mandate integrity.
Observability
Structured logs, trace IDs, metrics and
audit-event store
Reconstruct transactions and diagnose component health and
failures.
Deployment
WSO2 Choreo primary; Docker Compose
fallback
Managed CI/CD and deployment with reproducible local
operation.
5.3 Development and Testing Tools
Table 3 Development and testing tools
Area
Tools
Use in the project
Source control and
delivery
Git, GitHub, GitHub Issues; WSO2
Choreo; Docker Compose
Manage branches, reviews and tasks; automate builds and
deployment; reproduce the system locally.
Backend code quality
Ruff and mypy
Check Python style, common defects and type consistency in
FastAPI services.
Frontend code quality
TypeScript compiler, ESLint and Prettier
Check types and maintain consistent React and TypeScript
code.
Backend and API
testing
pytest, FastAPI TestClient/httpx,
Postman/Newman
Run unit, integration, contract and repeatable negative API
tests.
Frontend and end-to-end
testing
Vitest, React Testing Library and
Playwright
Test React components and the complete shopping, approval
and payment journey.
Performance testing
Locust
Measure response time and reliability at the target of 25
concurrent demo users.
Security testing
OWASP ZAP plus altered, expired and
duplicate evidence fixtures
Scan web/API surfaces and verify rejection of unauthorized
or tampered transactions.
Data and operational
diagnostics
psql/pgAdmin, structured logs and the
Choreo console
Inspect PostgreSQL state, trace transactions and diagnose
deployment or service failures.
5.4 Evaluation and Feasibility
Acceptance requires an approved purchase with evidence for every critical transition. Tests reject invalid
or altered evidence, unauthorized access, insufficient funds and duplicate execution. Targets are 95% of
non-LLM API requests within 2 seconds at 25 concurrent users, 75% coverage of critical backend logic,
and restoration within 10 minutes. Usability checks cover consent, keyboard access and clear errors.
Mock assets, pinned versions and early interface tests limit complexity. Docker Compose reduces risk if
Choreo access is delayed. Appendices B and C define the complete functional and non-functional
requirements.


## Page 7

4
6 Resource Requirements
Resources include computers with 8 GB RAM minimum (16 GB recommended), Windows or Linux,
internet, Git, PostgreSQL, Docker and the selected frameworks. WSO2 will provide Choreo tools and
platform access. The team will maintain code, mock data and container configurations for local Docker
Compose operation. LLM access requires availability and cost confirmation.
7 Work Distribution
Table 4 assigns each member 20% of team effort. Every owner develops the component UI, APIs,
database schema, tests, documentation and integrations.
Table 4 Individual component ownership and responsibilities
Member and index number
Component and assigned work
Jayalath J.H.P.H.K.
[REDACTED:student-id]
Conversational Shopping Agent
Chat and progress UI; intent and session records; orchestration and streaming;
Merchant, Wallet and Audit integration.
Dahamsa WKMS
[REDACTED:student-id]
Merchant and Cart
Catalogue, cart and admin UI; search, pricing, inventory and checkout APIs;
orders and payment-result validation.
Seneviratne MVTP
[REDACTED:student-id]
Secure Wallet and AP2 Mandates
Approval UI and records; mandates, signing, verification and access controls;
Merchant and Bank integration.
Udeshika P S
[REDACTED:student-id]
Audit, Transaction and Monitoring
Audit dashboard; event collection, correlation, search and reporting;
append-only records; integration with all components.
Kamburawala K.K.D.S.V.
[REDACTED:student-id]
Mock Bank and Payment
Account and payment UI; balance, limits, authorization and idempotency; ledger
and receipts; Wallet and Merchant integration.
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
[5] WSO2. Choreo Product Brief.
 https://wso2.com/files/Choreo-Product-Brief.pdf
[6] Google Agentic Commerce. AP2 Samples and Demos.
 https://github.com/google-agentic-commerce/AP2
[7] OpenAI. Instant Checkout and the Agentic Commerce Protocol.
 https://openai.com/index/buy-it-in-chatgpt/
[8] x402 Foundation. x402 Protocol Specification, v2.
 https://github.com/x402-foundation/x402/blob/main/specs/
x402-specification-v2.md


## Page 8

5
Appendix A: Plan of Action and Timeline
Table 5 presents the proposed work as a Gantt chart from August 2026 to March 2027. Blue cells show
active work periods. The exact Faculty deadlines are listed in Table 6 and remain tentative.
Table 5 Project Gantt chart
Activity
 Aug
 Sep
 Oct
 Nov
 Dec
 Jan
 Feb
 Mar
Proposal and requirements
Architecture and system design
Component development
Integration, CI/CD and Choreo deployment
Testing, review fixes and evaluation
Reports, feedback and documentation
Final checks and presentation
Table 6 Faculty milestones
Date
Deliverable
3 Aug 2026
Draft Project Proposal submission
31 Aug 2026
Revised Project Proposal submission
19 Oct 2026
Interim Report submission and Presentation; entire system design evaluated; 10% of final
marks
21 Dec 2026
Codebase submission for code review; 15% of final marks
15 Feb 2027
Draft Final Report submission
20 Feb 2027
Company feedback form and Supervisor Meeting record book submission
1 Mar 2027
Final Report submission and Presentation
All members share these milestones. Reviews continue throughout development, with February reserved
for final corrections. Stretch features require baseline acceptance and must not delay submission.


## Page 9

6
Functional Requirements (Appendix B)
Table 7 Functional requirements
ID
Requirement
Description
FR-01
Mock identity and role access
The system shall provide mock user, merchant, wallet, bank and
administrator identities with role-appropriate access.
FR-02
Conversational request capture
The Shopping Agent shall accept a natural-language shopping request
and store the original intent and constraints.
FR-03
Agent response streaming
The Shopping Agent shall stream responses and display request,
checkout and payment progress.
FR-04
Product discovery
The Merchant service shall search the catalogue and return matching
products with merchant, price and availability data.
FR-05
Price and inventory validation
The Merchant service shall validate current price and available
inventory before creating or approving checkout.
FR-06
Cart and checkout creation
The Merchant service shall create a checkout containing item, quantity,
price, merchant, total, expiry and status.
FR-07
Trusted purchase review
The Wallet shall display the exact checkout, payment amount,
merchant, expiry and constraints before requesting approval.
FR-08
Checkout evidence
The system shall bind the approved merchant checkout to a verifiable
Checkout Mandate or equivalent AP2 checkout evidence.
FR-09
Payment mandate
The Wallet shall create and sign payment evidence bound to the
approved checkout and selected mock credential.
FR-10
Mandate verification
Receiving components shall verify schema version, signature, expiry,
checkout binding, participant identity and applicable constraints.
FR-11
Payment execution
The Mock Bank shall check mock account status, balance, limits and
duplicate identifiers before authorizing or declining payment.
FR-12
Ledger and receipts
The Mock Bank shall record the decision and ledger entry and return a
receipt or structured rejection result.
FR-13
Order completion
The Merchant shall update order and inventory state only after
receiving a valid payment result.
FR-14
Audit event collection
Every component shall emit structured events containing trace,
transaction, actor, action, timestamp and outcome data.
FR-15
Audit and monitoring dashboard
The Audit service shall provide searchable transaction timelines,
verification results, errors and component health information.
FR-16
Failure-safe rejection
The system shall reject expired evidence, altered checkout data, invalid
signatures, insufficient funds, duplicate execution and unauthorized
access.
FR-17
Administrative demo controls
Authorized team members shall be able to reset mock data, inspect
service status and prepare reproducible demonstration scenarios.


## Page 10

7
Non-Functional Requirements (Appendix C)
Table 8 Non-functional requirements
ID
Quality
Measurable requirement
NFR-01
Security
All deployed communication shall use TLS; secrets shall not be stored in
source control; authorization shall follow least privilege.
NFR-02
Deterministic controls
Price, inventory, mandate, signature, expiry, balance and payment-state
decisions shall be executed by deterministic application code, not solely
by an LLM.
NFR-03
Auditability
Every critical state transition shall produce an immutable or append-only
audit event linked by trace and transaction identifiers.
NFR-04
Performance
At 25 concurrent demo users, at least 95% of non-LLM API requests
should complete within 2 seconds in the test environment.
NFR-05
Reliability and idempotency
A repeated payment request with the same idempotency key shall not
create a second ledger entry or duplicate order completion.
NFR-06
Data integrity
Database transactions and constraints shall prevent negative balances,
invalid state transitions and inventory reduction without confirmed
payment.
NFR-07
Recoverability
Choreo shall provide health-checked managed deployment; the
documented Docker Compose fallback shall restore the complete demo
environment within 10 minutes.
NFR-08
Usability and accessibility
The human-present flow shall clearly show item, merchant, price, expiry,
constraints and decision status, with keyboard-accessible controls and
readable errors.
NFR-09
Maintainability
Components shall use documented interfaces, modular code, code review
and automated tests. Critical backend logic should target at least 75%
statement coverage.
NFR-10
Portability
The application shall deploy on WSO2 Choreo and run locally through
Docker Compose on supported Windows or Linux development
machines.
NFR-11
Interoperability
Inter-component payloads shall follow versioned JSON schemas and
documented REST, A2A or MCP interaction patterns.
NFR-12
Privacy
Only mock data shall be used; components shall minimize disclosures
and shall not place credentials, private keys or complete tokens in logs.
NFR-13
Observability
Every request shall carry a trace ID, and the system shall expose
structured logs, service health and transaction status sufficient to
diagnose end-to-end failures.

