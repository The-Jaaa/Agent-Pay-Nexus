# agentpay_nexus_updated_project_proposal.pdf

Source SHA-256: `57807554a64dc433485fda861af55d21469026ace02b83bd912bfae482be393e`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

FACULTY OF INFORMATION TECHNOLOGY
 IN2901 Software Development Project
 AgentPay - Nexus
 AP2 End-to-End Agentic Payment Web Application
 Reference Implementation
Group name
AgentOps
Group number
30
Academic supervisor
Ms. Nipuni Chandamali
Industry mentor organization
WSO2
Project duration
One year
Document status
Updated Project Proposal - September 2026
Team members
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
 Industry Project Proposed by WSO2


## Page 2

AgentPay - Nexus | AgentOps | Group 30
Page 2
Updated Project Proposal
Proposal contents
1. Introduction and Background
2. Problem Statement
3. Comparison with Existing Systems
4. Technology Stack and Justification
5. Requirements
6. Functional Requirements
7. Non-Functional Requirements
8. Individual Work Distribution
9. References
10. Academic Supervisor Approval and Signature
Executive summary
AgentPay - Nexus is a secure web-based reference implementation of an agent-assisted payment journey. A user
expresses a shopping request through a conversational Shopping Agent; a Merchant service discovers products and
prepares the checkout; a Secure Wallet presents the exact purchase and payment terms for approval; a Mock Bank
authorizes or declines the payment; and an Audit, Transaction and Monitoring service records the evidence chain. The
system demonstrates how user intent, checkout approval, payment authorization, receipts and transaction states can
remain traceable across collaborating services.
The project uses simulated identities, balances, products and payments. It does not process real funds or claim
production banking, PCI or legal compliance. The primary deliverable is a reproducible human-present payment flow.
Constrained delegated purchasing remains a stretch goal after the baseline flow is secure and stable.
Core design principle: deterministic application code must validate prices, inventory, signatures, mandates, balances and
transaction-state changes. An LLM may assist with shopping intent, but it must not bypass payment controls.


## Page 3

AgentPay - Nexus | AgentOps | Group 30
Page 3
1. Introduction and Background
AI agents are increasingly able to interpret user goals, search digital catalogues and invoke external tools. Commerce
introduces a higher level of risk because a natural-language request must eventually become a precise, authorized and
auditable transaction. A user may say, for example, 'buy a suitable headset under a fixed budget,' but the final payment
requires exact evidence of the chosen item, merchant, price, constraints and consent.
The Agentic Payment Protocol (AP2) addresses this trust boundary by defining secure evidence for agent-performed
payments. Its current specification describes Checkout and Payment Mandates and corresponding receipts, with
deterministic verification responsibilities across participating roles [1]. AgentPay - Nexus will pin the AP2 version used at
implementation time and will retain a separate intent record so that the user's original request can be linked to the
merchant checkout and payment evidence.
A2A provides a standard interaction model for independent agents, while MCP provides a structured way for an
LLM-based application to use external tools and data sources [3][4]. AgentPay - Nexus applies these patterns to a
five-component academic demonstrator: Shopping Agent, Merchant and Cart, Secure Wallet, Mock Bank and Payment,
and Audit, Transaction and Monitoring.
Project objectives
- Implement a reproducible human-present agentic payment journey from shopping intent to receipt.
 
- Create a verifiable evidence chain linking intent, checkout, user approval, payment decision and audit events.
 
- Demonstrate interoperable agent-to-agent and agent-to-tool communication using A2A and MCP patterns.
 
- Reject unsafe or inconsistent transactions through deterministic failure controls.
 
- Provide observable, auditable and portable deployment with a Docker Compose fallback.
 
- Evaluate relevant WSO2 identity, gateway, agent-management and deployment capabilities.
 
2. Problem Statement
Existing shopping and payment systems usually assume that a human directly selects products, reviews a checkout
page and initiates payment inside a merchant-controlled application. Conversational assistants can help users discover
products, but they commonly hand the user back to a conventional checkout and do not preserve a complete, verifiable
link between the original instruction and the final payment.
An agentic purchase therefore creates several unresolved questions: Did the agent select the item the user intended?
Did the price or inventory change after approval? Was the agent authorized to use the selected payment credential?
Was the mandate valid and unexpired? Can a later reviewer reconstruct why the transaction was accepted or rejected?
Without explicit evidence, deterministic checks and shared transaction states, the system risks unauthorized payments,
altered carts, duplicate execution and weak accountability.
The project problem is to design and implement a secure reference system that converts a conversational shopping
request into a precise checkout and payment authorization while preserving user control, cross-service integrity, failure
safety and an end-to-end audit trail. The solution must be demonstrable with mock assets and deployable in a
reproducible academic environment.


## Page 4

AgentPay - Nexus | AgentOps | Group 30
Page 4
3. Comparison with Existing Systems
System category
Typical strengths
Limitations for agentic payment
AgentPay - Nexus response
Conventional
e-commerce checkout
Mature product browsing, cart
and payment flow
Assumes direct human interaction;
limited evidence connecting
natural-language intent to payment
Links intent, checkout, user
approval, payment decision and
receipt through traceable records
Digital wallet-assisted
checkout
Strong user confirmation and
credential handling
Usually operates inside a merchant
or wallet flow rather than a
multi-agent workflow
Uses a dedicated trusted approval
surface and signed mandate
evidence before mock-bank
execution
Conversational
shopping assistant
Natural-language discovery
and recommendation
Often redirects to manual checkout;
payment decisions are not tied to
verifiable agent authorization
Continues from conversational intent
to merchant checkout, wallet
approval and receipt
Vendor-specific
agent-commerce
integration
Can automate selected
commerce tasks
Proprietary message formats may
reduce portability and independent
verification
Uses open AP2 evidence with
A2A/MCP interoperability patterns
and documented JSON schemas
Standalone payment
sandbox
Safe testing of authorization
and ledger behavior
Does not represent the complete
agent-shopping context or evidence
chain
Includes product discovery,
checkout, wallet consent, mock
payment, receipt and audit timeline
Proposed contribution
AgentPay - Nexus is not intended to replace production payment networks. Its contribution is an inspectable and
reproducible reference implementation that combines conversational shopping, deterministic commerce logic, secure
approval, mock payment execution and audit evidence in one demonstrable system. The design emphasizes explicit
component boundaries so that protocol interactions, trust decisions and failures can be evaluated independently.


## Page 5

AgentPay - Nexus | AgentOps | Group 30
Page 5
4. Technology Stack and Justification
Technology area
Selected technology
Justification
Web frontend
React, TypeScript, Tailwind CSS
React supports reusable interface components [5]; TypeScript
improves contract clarity; Tailwind enables consistent responsive
styling.
Real-time updates
WebSockets; SSE where appropriate
Supports streamed agent responses and live updates for checkout,
approval, payment and audit status.
Backend services
Python 3.11+, FastAPI, Pydantic
FastAPI supports typed asynchronous APIs, validation, WebSockets
and automatic OpenAPI documentation [6].
Agent logic
Provider-neutral LLM adapter;
optional LangChain or LlamaIndex
Keeps conversational interpretation replaceable while leaving price,
signature, balance and authorization checks in deterministic code.
Database
PostgreSQL
Relational transactions support carts, inventory, balances and
ledgers; JSONB can store versioned evidence and audit metadata
[7].
Protocols
AP2, A2A, MCP, REST/JSON, JSON
Schema
AP2 provides payment evidence; A2A supports independent-agent
interoperability; MCP standardizes tool and context access [1][3][4].
Identity and security
OIDC/OAuth 2.0,
JWT/SD-JWT-compatible evidence,
digital signatures, TLS, RBAC
Authenticates participants, limits privileges and protects mandate
integrity. WSO2 Identity Server will be evaluated for standards-based
login and token validation [9].
Observability
Structured logs, trace IDs, metrics,
audit-event store; optional
OpenTelemetry
Enables reconstruction of the payment journey, component health
monitoring and evidence-based debugging.
Deployment
Docker, Docker Compose, CI pipeline
Compose defines and runs the multi-container application in a
repeatable configuration across development, testing and
demonstration environments [8].
WSO2 evaluation
Identity Server plus available AI
Gateway, Agent Manager or
OpenChoreo capabilities
Assesses enterprise identity, governance, observability and
deployment options while retaining a vendor-neutral Docker fallback.
Logical component flow
User -> Shopping Agent -> Merchant and Cart -> Secure Wallet -> Mock Bank and Payment -> Receipt
All five components -> Audit, Transaction and Monitoring Service


## Page 6

AgentPay - Nexus | AgentOps | Group 30
Page 6
5. Requirements
5.1 Stakeholders
Stakeholder
Interest or responsibility
User / shopper
Expresses shopping intent, reviews the exact checkout and approves or rejects payment.
Merchant
Publishes catalogue and inventory, validates checkout evidence and completes the order.
Wallet / credential provider
Presents trusted approval information and verifies authorization to use a mock credential.
Mock bank / payment processor
Validates payment evidence and records an authorize or decline decision.
Academic supervisor and industry
mentor
Review scope, technical quality, progress, evidence and final demonstration.
Development team
Designs, implements, integrates, tests, documents and deploys the reference system.
5.2 In-scope requirements
- Five full-stack components: Shopping Agent, Merchant and Cart, Secure Wallet and Mandates, Mock Bank and
 Payment, and Audit, Transaction and Monitoring.
- Human-present purchase flow with explicit review and approval before payment.
 
- Product catalogue, search, pricing, inventory validation, checkout/cart creation and order-state updates.
 
- Intent evidence, merchant checkout evidence, Checkout Mandate, Payment Mandate, verification results and
 receipts.
- Mock identities, accounts, balances, products, inventory, mandates, transactions and audit records in PostgreSQL.
 
- Failure handling for expired evidence, price or inventory mismatch, invalid signature, insufficient funds, duplicate
 execution and service failure.
- A2A/MCP interoperability patterns, REST/JSON schemas, trace IDs, logs, metrics and audit timeline.
 
- Docker-based reproducible deployment and evaluation of relevant WSO2 capabilities.
 

## Page 7

AgentPay - Nexus | AgentOps | Group 30
Page 7
5.3 Assumptions and out-of-scope items
- No real funds, live card network, production bank integration, PCI certification or production legal/compliance
 approval.
- All identities, credentials, products, balances and payment records are mock assets used only for demonstration.
 
- The project will pin exact AP2, A2A and MCP versions before implementation to avoid protocol drift during the
 one-year development period.
- The first release will prioritize the human-present flow. Human-not-present or constrained delegated purchasing is a
 stretch goal.
- If a WSO2 execution environment is unavailable, the complete system must remain demonstrable through Docker
 Compose.
5.4 Project success criteria
Criterion
Acceptance evidence
End-to-end journey
A user can complete the human-present flow from conversational request to merchant checkout,
wallet approval, mock-bank decision and receipt.
Evidence chain
Intent, checkout, mandate, verification, decision, receipt and audit records are linked by trace and
transaction identifiers.
Failure safety
Automated scenarios demonstrate rejection of expired or altered evidence, invalid signatures,
insufficient funds and duplicate payment attempts.
Reproducible deployment
The complete system starts from documented Docker Compose steps and can be demonstrated
without a managed WSO2 environment.
Quality evidence
Unit, API, integration, security and usability results are recorded, with defects tracked to closure
before the final demonstration.
Academic delivery
Architecture, APIs, database design, tests, individual contributions, final report and presentation are
complete and reviewable.


## Page 8

AgentPay - Nexus | AgentOps | Group 30
Page 8
6. Functional Requirements
 ID
Requirement
Description
 FR-01
Mock identity and role access
The system shall provide mock user, merchant, wallet, bank and administrator
identities with role-appropriate access.
 FR-02
Conversational request capture
The Shopping Agent shall accept a natural-language shopping request and store the
original intent and constraints.
 FR-03
Agent response streaming
The Shopping Agent shall stream responses and display request, checkout and
payment progress.
 FR-04
Product discovery
The Merchant service shall search the catalogue and return matching products with
merchant, price and availability data.
 FR-05
Price and inventory validation
The Merchant service shall validate current price and available inventory before
creating or approving checkout.
 FR-06
Cart and checkout creation
The Merchant service shall create a checkout containing item, quantity, price,
merchant, total, expiry and status.
 FR-07
Trusted purchase review
The Wallet shall display the exact checkout, payment amount, merchant, expiry and
constraints before requesting approval.
 FR-08
Checkout evidence
The system shall bind the approved merchant checkout to a verifiable Checkout
Mandate or equivalent AP2 checkout evidence.
 FR-09
Payment mandate
The Wallet shall create and sign payment evidence bound to the approved checkout
and selected mock credential.
 FR-10
Mandate verification
The receiving components shall verify schema version, signature, expiry, checkout
binding, participant identity and applicable constraints.
 FR-11
Payment execution
The Mock Bank shall check mock account status, balance, limits and duplicate
identifiers before authorizing or declining payment.
 FR-12
Ledger and receipts
The Mock Bank shall record the decision and ledger entry and return a receipt or
structured rejection result.
 FR-13
Order completion
The Merchant shall update order and inventory state only after receiving a valid
payment result.
 FR-14
Audit event collection
Every component shall emit structured events containing trace, transaction, actor,
action, timestamp and outcome data.
 FR-15
Audit and monitoring dashboard
The Audit service shall provide searchable transaction timelines, verification results,
errors and component health information.
 FR-16
Failure-safe rejection
The system shall reject expired evidence, altered checkout data, invalid signatures,
insufficient funds, duplicate execution and unauthorized access.
 FR-17
Administrative demo controls
Authorized team members shall be able to reset mock data, inspect service status
and prepare reproducible demonstration scenarios.


## Page 9

AgentPay - Nexus | AgentOps | Group 30
Page 9
7. Non-Functional Requirements
 ID
Quality
Measurable requirement
 NFR-01
Security
All network communication shall use TLS in deployed environments; secrets shall not
be stored in source control; authorization shall follow least privilege.
 NFR-02
Deterministic controls
Price, inventory, mandate, signature, expiry, balance and payment-state decisions shall
be executed by deterministic application code, not solely by an LLM.
 NFR-03
Auditability
Every critical state transition shall produce an immutable or append-only audit event
linked by trace and transaction identifiers.
 NFR-04
Performance
Under a target load of 25 concurrent demo users, non-LLM API requests should
complete within 2 seconds for at least 95% of requests in the test environment.
 NFR-05
Reliability and idempotency
A repeated payment request with the same idempotency key shall not create a second
ledger entry or duplicate order completion.
 NFR-06
Data integrity
Database transactions and constraints shall prevent negative balances, invalid state
transitions and inventory reduction without confirmed payment.
 NFR-07
Recoverability
The Docker Compose deployment shall restart failed services and allow the complete
demo environment to be restored from documented steps within 10 minutes.


## Page 10

AgentPay - Nexus | AgentOps | Group 30
Page 10
7. Non-Functional Requirements - Continued
 ID
Quality
Measurable requirement
 NFR-08
Usability and accessibility
The human-present flow shall clearly show item, merchant, price, expiry, constraints
and decision status, with keyboard-accessible controls and readable error messages.
 NFR-09
Maintainability
Components shall use documented interfaces, modular code, code review and
automated tests. Critical backend business logic should target at least 75% statement
coverage.
 NFR-10
Portability
The application shall run through Docker Compose on supported Windows or Linux
development machines without vendor-specific deployment dependencies.
 NFR-11
Interoperability
Inter-component payloads shall follow versioned JSON schemas and documented
REST, A2A or MCP interaction patterns.
 NFR-12
Privacy
Only mock data shall be used; components shall minimize disclosures and shall not
place credentials, private keys or complete tokens in logs.
 NFR-13
Observability
Every request shall carry a trace ID, and the system shall expose structured logs,
service health and transaction status sufficient to diagnose end-to-end failures.


## Page 11

AgentPay - Nexus | AgentOps | Group 30
Page 11
8. Individual Work Distribution
Each member owns one complete full-stack component, including its frontend, backend APIs, PostgreSQL data model,
tests and documentation. Each member is targeted at 20% of total team effort. Integration and deployment are shared
responsibilities rather than a separate member-owned component.
Member and component
Individual full-stack ownership
Primary integrations
 Effort
Jayalath J.H.P.H.K.
Conversational Shopping
Agent
Chat and progress UI; agent and WebSocket APIs;
intent capture; conversations, sessions and request
records; agent-flow tests.
Shopping Agent - Merchant;
Agent/UI - Wallet; Agent/UI -
payment result; Agent - Audit.
 20%
Dahamsa WKMS
Merchant and Cart Service
Catalogue, search, cart and admin UI; product,
pricing, inventory and checkout APIs; product, cart,
inventory and order tables; merchant tests.
Merchant - Agent; Merchant -
Wallet; Merchant - Bank result;
Merchant - Audit.
 20%
Seneviratne MVTP
Secure Wallet and AP2
Mandates
Wallet approval UI; checkout/payment evidence;
signing, verification and identity controls; mandate,
approval and signature tables; security tests.
Wallet - Agent/UI; Wallet -
Merchant; Wallet - Mock Bank;
Wallet - Audit.
 20%
Udeshika P S
Audit, Transaction and
Monitoring Service
Audit dashboard, timeline and trace viewer; event
collection, correlation, search and reporting APIs;
append-only event, trace, status and error tables;
observability tests.
Audit ingestion from all four
components; trace and
transaction-state validation.
 20%
Kamburawala K.K.D.S.V.
Mock Bank and Payment
Service
Bank, payment and receipt UI; balance,
authorization, idempotency, ledger and receipt APIs;
account, balance, transaction, ledger and receipt
tables; payment tests.
Bank - Wallet; Bank result -
Merchant; Bank result - Agent/UI;
Bank - Audit.
 20%
Shared responsibilities for all five members
- Agree requirements, user stories, acceptance criteria, interface contracts and protocol versions.
 
- Implement and test their side of every connection and fix defects originating in their component.
 
- Create a Dockerfile, environment configuration, health check and audit events for their component.
 
- Participate in Docker Compose, CI/CD, WSO2 evaluation, end-to-end testing and deployment.
 
- Perform code reviews, security reviews, documentation, sprint demonstrations and final presentation work.
 
Suggested effort structure per member
Work category
 Share
Primary full-stack component development
 55%
Integration
 15%
Testing and defect correction
 15%
Documentation and deployment
 10%
Reviews and presentations
 5%


## Page 12

AgentPay - Nexus | AgentOps | Group 30
Page 12
9. References
[1] Google Agentic Commerce. Agentic Payment Protocol (AP2) v0.2 Specification.
 https://github.com/google-agentic-commerce/AP2/blob/main/docs/ap2/specification.md
[2] Google Agentic Commerce. AP2 source repository, schemas, samples and reference documentation.
 https://github.com/google-agentic-commerce/AP2
[3] A2A Protocol Working Group. Agent2Agent Protocol Specification. https://a2a-protocol.org/latest/specification/
 
[4] Model Context Protocol. Official specification. https://modelcontextprotocol.io/specification/
 
[5] React. Official documentation and learning guide. https://react.dev/learn
 
[6] FastAPI. Official documentation. https://fastapi.tiangolo.com/
 
[7] PostgreSQL Global Development Group. PostgreSQL documentation. https://www.postgresql.org/docs/
 
[8] Docker. Docker Compose documentation. https://docs.docker.com/compose/
 
[9] WSO2. Identity Server OIDC flow documentation. https://is.docs.wso2.com/en/latest/guides/authentication/oidc/
 
[10] AgentOps Team 30. AP2 End-to-End Agentic Payment Web Application Reference Implementation - Draft Proposal, August
 2026.
Reference note
AP2, A2A, MCP and WSO2 capabilities may evolve during the one-year project. The team will record and pin the exact versions used in the
implementation and final report.


## Page 13

AgentPay - Nexus | AgentOps | Group 30
Page 13
10. Academic Supervisor Approval and Signature
I confirm that I have reviewed this updated project proposal for AgentPay - Nexus, submitted by AgentOps, Group 30,
and acknowledge the proposed scope, requirements and individual work distribution for academic review.
Project name
AgentPay - Nexus
Group name
AgentOps
Group number
30
Academic supervisor
Ms. Nipuni Chandamali
________________________________________
________________________
Academic Supervisor Signature
Date

