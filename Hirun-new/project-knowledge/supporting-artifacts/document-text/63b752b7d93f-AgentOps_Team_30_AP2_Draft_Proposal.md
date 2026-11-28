# AgentOps_Team_30_AP2_Draft_Proposal.pdf

Source SHA-256: `63b752b7d93f91b3eb505520a30072d64bbe7d1101d0debdce9023bb04429288`

Original initial SE proposal; text-only redacted copy.

## Page 1

AP2 End-to-End Agentic Payment Web Application
 Reference Implementation
 A secure web-based platform integrating shopping, merchant,
 wallet and mock bank components
Industry Project Proposed by WSO2
 Group Number: 30 (IT)
Group Name: AgentOps Team 30
Supervisor: Ms. Nipuni Chandamali
Industry Mentor Organization: WSO2


## Page 2

PROPOSAL SUMMARY
Overview, Objectives and Scope
AgentOps Team 30
IN2901 - Software Development Project | Draft Proposal
2
PROJECT OVERVIEW
The project will deliver a working reference implementation of the Agent Payments Protocol (AP2). A user will express a shopping
request through a conversational agent; a merchant component will discover products and create a cart; a secure wallet will present
the exact transaction for approval; and a mock bank will authorize and record the payment. The implementation will demonstrate how
signed mandates and verifiable credentials establish authorization, authenticity and accountability across an agent-led payment flow.
Objectives
- Implement a reproducible AP2 end-to-end payment journey
across four collaborating components.
- Capture user intent, cart approval and payment authorization
as a verifiable evidence chain.
- Demonstrate safe agent-to-merchant and agent-to-tool
interoperability using A2A and MCP patterns.
- Provide an observable, auditable demo with traceable
decisions, signatures and transaction states.
- Evaluate relevant WSO2 products and retain a Docker-based
deployment fallback.
Project Scope
In scope
- Shopping Agent, Merchant, Secure Wallet and mock Bank services.
- Human-present purchase flow; constrained delegated purchase as a
stretch goal.
- Product catalogue, cart creation, mandate signing/verification,
payment authorization, receipt and audit trail.
- Simulated identities, balances, inventory and payment records stored
in PostgreSQL.
Out of scope / assumptions
- No real funds, live card network, production bank integration or PCI
certification.
- Demo credentials and ledgers are mock assets; production-grade
legal/compliance approval is not claimed.
Key Features / Functionalities
01
Conversational shopping
Natural-language request, streamed agent responses and order
progress.
02
Merchant discovery and cart
Product search, price/inventory checks and merchant-approved cart
creation.
03
Secure wallet approval
Clear confirmation of item, price, merchant, expiry and spending
constraints.
04
AP2 mandate chain
Intent, Cart and Payment Mandates linked to signatures and verifiable
identities.
05
Mock bank execution
Balance/limit checks, authorize or decline decision, ledger entry and
receipt.
06
Audit and observability
Trace IDs, status timeline, mandate verification results, logs and metrics.
07
Failure-safe controls
Expired mandate, price mismatch, invalid signature and insufficient-funds
rejection.
08
Portable deployment
WSO2-managed deployment where available, otherwise Docker
Compose.
WEB APPLICATION


## Page 3

IMPLEMENTATION
Suggested Technologies and Architecture
AgentOps Team 30
Recommended implementation approach
A web-first AP2 demonstration with an optional Flutter wallet and a WSO2-or-Docker deployment path.
Technology Area
Recommended Technologies
Purpose in the Proposed System
Frontend
React, TypeScript, Tailwind CSS
Agent Chat UI, shopping flow, cart review and
administrative/demo dashboard.
Wallet / Mobile UI
Flutter
Optional cross-platform Secure Wallet interface for web/mobile
approval pop-ups and mandate signing.
Real-time Communication
WebSockets
Stream AI responses token-by-token and push cart approval,
payment status and receipt events without polling.
Backend APIs
Python 3.11+ and FastAPI
Implement Shopping Agent, Merchant, Wallet and mock Bank
services using typed, asynchronous APIs.
Agent Logic and LLM
LangChain or LlamaIndex (optional)
Google Gemini or Anthropic Claude
Interpret shopping requests and coordinate tools. Price,
authorization and signature checks remain deterministic application
logic.
Database and Audit
PostgreSQL
Store merchant products/inventory, demo identities, mandate
metadata, transaction states and the append-only mock bank
ledger.
WSO2 Platform
WSO2 Agent Manager / OpenChoreo
WSO2 AI Gateway
WSO2 Identity Server
amp-instrumentation where supported
Deploy and govern agents; secure/observe LLM and MCP traffic;
manage human/agent identity, OIDC/OAuth access and verifiable
credentials.
Protocols and Standards
AP2, MCP, A2A
JSON-LD, JSON-RPC 2.0, JSON Schema, REST/JSON
Provide payment mandates and trust evidence, constrained tool
invocation, agent discovery/interoperability and validated data
exchange.
Security
OIDC/OAuth 2.x, verifiable credentials, digital signatures, TLS,
RBAC and least-privilege service identities
Authenticate participants, authorize delegated actions, protect
communication and reject expired, altered or unauthorized
mandates.
Deployment and DevOps
WSO2 deployment when the environment is supplied;
otherwise Docker / Docker Compose; CI pipeline
Provide repeatable deployment, portable local demonstration and
automated build/test checks.
Observability and Testing
WSO2 traces, metrics and logs; API/unit/integration tests; AP2
negative-path tests
Trace the end-to-end transaction and verify failure handling for
invalid signatures, price mismatch, expiry and insufficient funds.
Reference basis: Google Cloud AP2 announcement and public AP2 repository; WSO2 AI Gateway and Identity Server documentation.
IN2901 - Software Development Project | Draft Proposal
3
