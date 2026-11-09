# AgentPay_Nexus_Interim_Report.pdf

Source SHA-256: `05344a156fb32701a3093b14c21d6d1f593b0679395136120498dab52b698151`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

 
Interim Report 
Level 2 
AgentPay Nexus  
AP2 End to End Agentic Payment Web Application 
Reference Implementation 
AgentOps 
Group 30 
[REDACTED:student-id] Jayalath J.H.P.H.K. 
[REDACTED:student-id] Dahamsa WKMS 
[REDACTED:student-id] Seneviratne MVTP 
[REDACTED:student-id] Udeshika P S 
[REDACTED:student-id] Kamburawala K.K.D.S.V. 
 
Faculty of Information Technology 
University of Moratuwa 
2026 

## Page 2

 
Interim Report 
Level 2 
AgentPay Nexus  
AP2 End to End Agentic Payment Web Application 
Reference Implementation 
AgentOps 
Group 30 
[REDACTED:student-id] Jayalath J.H.P.H.K. 
[REDACTED:student-id] Dahamsa WKMS 
[REDACTED:student-id] Seneviratne MVTP 
[REDACTED:student-id] Udeshika P S 
[REDACTED:student-id] Kamburawala K.K.D.S.V. 
 
Supervised by Ms. Nipuni Chandamali 
Industry Mentor Organization WSO2 
 
Faculty of Information Technology 
University of Moratuwa 
2026 

## Page 3

i 
Abstract 
Agent assisted shopping introduces a gap between a shopper describing a desired 
product and authorizing an exact payment. AgentPay Nexus addresses this problem 
through a proposed purchase journey that preserves explicit approval, links payment 
evidence to agreed checkout terms and makes the resulting transaction traceable 
across services. The project uses simulated identities, products, credentials and funds. 
The system design comprises a Conversational Shopping Agent, Merchant and Cart 
service, Secure Wallet, Mock Bank, and Audit and Monitoring service. The shopper 
supplies a purchase request and constraints. The Merchant prepares checkout 
evidence, the Wallet presents the exact terms for approval, and the Bank verifies 
payment evidence before recording a decision. The Merchant completes an order only 
after a valid payment result. Repeated requests are designed to return a recorded 
outcome or a conflicting-request rejection without another debit or order completion. 
At the interim stage, the work comprises requirements specification, component 
responsibility allocation, unified modeling diagrams and eleven interface prototypes 
with supporting browser-based markup. The prototypes illustrate shopping, approval, 
verification, payment decisions, trace inspection and administrative demonstration 
controls. They use sample data and local interface simulations. Backend services, 
persistent transaction processing, inter -service integration and measured system 
evaluation remain development activities. The design establishes the intended security 
and reliability controls, while the prototype provides a concrete basis for reviewing 
the user journey before implementation. 

## Page 4

ii 
Table of Contents 
Chapter 1 Introduction to AgentPay Nexus ................................................................... 1 
1.1 Introduction .......................................................................................................... 1 
1.2 Background and motivation ................................................................................. 1 
1.3 Problem and project scope ................................................................................... 1 
1.4 Aim and objectives .............................................................................................. 2 
1.5 Proposed solution and interim position................................................................ 2 
1.6 Report structure .................................................................................................... 3 
1.7 Summary .............................................................................................................. 3 
Chapter 2 Related Approaches to Agentic Commerce .................................................. 4 
2.1 Introduction .......................................................................................................... 4 
2.2 Payment authorization and evidence ................................................................... 4 
2.3 Agent communication and tool access ................................................................. 4 
2.4 Comparison and design implications ................................................................... 5 
2.5 Identified project need ......................................................................................... 5 
2.6 Summary .............................................................................................................. 6 
Chapter 3 Technologies and Development Method ....................................................... 7 
3.1 Introduction .......................................................................................................... 7 
3.2 Frontend and user interaction............................................................................... 7 
3.3 Backend validation and storage ........................................................................... 7 
3.4 Protocol and security boundaries ......................................................................... 8 
3.5 Deployment and observability ............................................................................. 8 
3.6 Iterative development and collaboration .............................................................. 8 
3.7 Summary .............................................................................................................. 9 
Chapter 4 Proposed Agent Assisted Payment Approach ............................................. 10 
4.1 Introduction ........................................................................................................ 10 
4.2 Users inputs and outputs .................................................................................... 10 

## Page 5

iii 
4.3 Normal purchase journey ................................................................................... 10 
4.4 Failure rejection and idempotency ..................................................................... 11 
4.5 Administrative controls and audit visibility ....................................................... 11 
4.6 Summary ............................................................................................................ 12 
Chapter 5 Requirements Analysis and System Design ................................................ 13 
5.1 Introduction ........................................................................................................ 13 
5.2 Requirements and acceptance boundaries ......................................................... 13 
5.3 Top level architecture ........................................................................................ 14 
5.4 Component design responsibilities .................................................................... 14 
5.5 Behavioral and structural UML models ............................................................. 16 
5.6 Interface and data consistency ........................................................................... 16 
5.7 Summary ............................................................................................................ 16 
Chapter 6 UI Prototyping and Early Implementation .................................................. 17 
6.1 Introduction ........................................................................................................ 17 
6.2 Prototype coverage............................................................................................. 17 
6.3 Intended user interface flow............................................................................... 18 
6.4 Existing HTML behavior and implementation boundary .................................. 18 
6.5 Prototype review observations ........................................................................... 19 
6.6 Summary ............................................................................................................ 19 
Chapter 7 Discussion and Remaining Work ................................................................ 20 
7.1 Introduction ........................................................................................................ 20 
7.2 Progress against the objectives .......................................................................... 20 
7.3 Design findings and limitations ......................................................................... 21 
7.4 Planned evaluation ............................................................................................. 21 
7.5 Remaining development plan ............................................................................ 22 
7.6 Summary ............................................................................................................ 22 
References .................................................................................................................... 23 

## Page 6

iv 
Appendix A Individuals Contribution to the Project ................................................... 24 
Jayalath J.H.P.H.K. [REDACTED:student-id] .................................................................................. 24 
Dahamsa WKMS [REDACTED:student-id] ..................................................................................... 25 
Seneviratne MVTP [REDACTED:student-id] ................................................................................... 26 
Udeshika P S [REDACTED:student-id] ............................................................................................ 27 
Kamburawala K.K.D.S.V. [REDACTED:student-id] ........................................................................ 28 
Appendix B Software Requirements and User Stories ................................................ 29 
B.1 Purpose and scope ............................................................................................. 29 
B.2 Functional requirements .................................................................................... 29 
B.3 Non functional requirements ............................................................................. 31 
B.4 User stories and acceptance conditions ............................................................. 32 
B.5 Interfaces constraints and unresolved design details ......................................... 36 
Appendix C Reserved UML Diagram Spaces ............................................................. 37 
Overall use case diagram ......................................................................................... 38 
Overall entity relationship diagram ......................................................................... 39 
Overall activity diagram .......................................................................................... 40 
Overall sequence diagram ........................................................................................ 41 
Overall class diagram ............................................................................................... 42 
Conversational Shopping Agent .............................................................................. 43 
Merchant and Cart.................................................................................................... 48 
Secure Wallet and AP2 Mandates............................................................................ 53 
Audit Transaction and Monitoring........................................................................... 58 
Mock Bank and Payment ......................................................................................... 63 
Appendix D UI Prototype Screens ............................................................................... 68 
D.1 Shopper workspace ........................................................................................... 68 
D.2 Shopping activity and intent guardrails ............................................................ 69 
D.3 Merchant storefront and active cart .................................................................. 70 

## Page 7

v 
D.4 Merchant inventory and order administration ................................................... 71 
D.5 Wallet trusted purchase review ......................................................................... 72 
D.6 Wallet mandate vault and verifier ..................................................................... 73 
D.7 Mock Bank account and digital receipts ........................................................... 74 
D.8 Mock Bank authorization and ledger ................................................................ 75 
D.9 Audit trace timeline ........................................................................................... 76 
D.10 Audit health and failure rejections .................................................................. 77 
D.11 Shared administrative demo controls .............................................................. 78 
Appendix E Remaining Work and Evaluation Plan .................................................... 79 
E.1 Work allocation and remaining milestones ....................................................... 79 
E.2 Functional and failure scenarios ........................................................................ 79 
E.3 Quality targets and recording results ................................................................. 81 
 

## Page 8

vi 
List of Figures 
Figure 5.1: Top level architecture of AgentPay Nexus ................................................ 14 
Figure C.1: Overall use case diagram .......................................................................... 38 
Figure C.2: Overall entity relationship diagram .......................................................... 39 
Figure C.3: Overall activity diagram ........................................................................... 40 
Figure C.4: Overall sequence diagram......................................................................... 41 
Figure C.5: Overall class diagram ............................................................................... 42 
Figure C.6: Conversational Shopping Agent use case diagram ................................... 43 
Figure C.7: Conversational Shopping Agent entity relationship diagram ................... 44 
Figure C.8: Conversational Shopping Agent activity diagram .................................... 45 
Figure C.9: Conversational Shopping Agent sequence diagram ................................. 46 
Figure C.10: Conversational Shopping Agent class diagram ...................................... 47 
Figure C.11: Merchant and Cart use case diagram ...................................................... 48 
Figure C.12: Merchant and Cart entity relationship diagram ...................................... 49 
Figure C.13: Merchant and Cart activity diagram ....................................................... 50 
Figure C.14: Merchant and Cart sequence diagram..................................................... 51 
Figure C.15: Merchant and Cart class diagram ........................................................... 52 
Figure C.16: Secure Wallet and AP2 Mandates use case diagram .............................. 53 
Figure C.17: Secure Wallet and AP2 Mandates entity relationship diagram .............. 54 
Figure C.18: Secure Wallet and AP2 Mandates activity diagram ............................... 55 
Figure C.19: Secure Wallet and AP2 Mandates sequence diagram............................. 56 
Figure C.20: Secure Wallet and AP2 Mandates class diagram ................................... 57 
Figure C.21: Audit Transaction and Monitoring use case diagram ............................. 58 
Figure C.22: Audit Transaction and Monitoring entity relationship diagram ............. 59 
Figure C.23: Audit Transaction and Monitoring activity diagram .............................. 60 
Figure C.24: Audit Transaction and Monitoring sequence diagram............................ 61 
Figure C.25: Audit Transaction and Monitoring class diagram .................................. 62 
Figure C.26: Mock Bank and Payment use case diagram ........................................... 63 
Figure C.27: Mock Bank and Payment entity relationship diagram ............................ 64 
Figure C.28: Mock Bank and Payment activity diagram ............................................. 65 
Figure C.29: Mock Bank and Payment sequence diagram .......................................... 66 
Figure C.30: Mock Bank and Payment class diagram ................................................. 67 
Figure D.1: Shopper workspace prototype and enlarged detail ................................... 68 

## Page 9

vii 
Figure D.2: Shopping activity and intent guardrails prototype and enlarged detail .... 69 
Figure D.3: Merchant storefront and active cart prototype and enlarged detail .......... 70 
Figure D.4: Merchant inventory and order administration prototype and enlarged 
detail ............................................................................................................................. 71 
Figure D.5: Wallet trusted purchase review prototype and enlarged detail ................. 72 
Figure D.6: Wallet mandate vault and verifier prototype and enlarged detail ............. 73 
Figure D.7: Mock Bank account and digital receipts prototype and enlarged detail ... 74 
Figure D.8: Mock Bank authorization and ledger prototype and enlarged detail ........ 75 
Figure D.9: Audit trace timeline prototype and enlarged detail .................................. 76 
Figure D.10: Audit health and failure rejections prototype and enlarged detail .......... 77 
Figure D.11: Shared administrative demo controls prototype and enlarged detail ...... 78 
 

## Page 10

viii 
List of Tables 
Table 2.1: Related approaches and relevance to AgentPay Nexus ................................ 5 
Table 3.1: Planned development and testing tools......................................................... 9 
Table 5.1: Component responsibility and requirement traceability ............................. 13 
Table 6.1: Interface prototype coverage ...................................................................... 17 
Table 7.1: Current project status and remaining evidence ........................................... 20 
Table B.1: Functional requirement baseline ................................................................ 29 
Table B.2: Non functional requirement baseline ......................................................... 31 
Table E.1: Remaining development and reporting plan .............................................. 79 
Table E.2: Proposed evaluation scenarios and expected results .................................. 80 
 

## Page 11

1 
Chapter 1 
Introduction to AgentPay Nexus 
1.1 Introduction 
AgentPay Nexus is a Level 2 software development project undertaken by AgentOps, 
Group 30, at the Faculty of Information Technology, University of Moratuwa, with 
WSO2 as the industry mentor organization. The project proposes a reference 
application in which a shopper describes a purchase, reviews exact checkout terms 
through a trusted Wallet interface and receives a simulated payment outcome. The 
final project proposal defines the scope, objectives and component ownership [3]. 
1.2 Background and motivation 
Conversational product discovery can make shopping more convenient, but a broad 
request such as finding a headset within a budget does not authorize every later 
transaction. Price, quantity, merchant, expiry and payment amount must still be 
checked when the shopper decides to proceed. A secure design therefore needs an 
explicit point at which the shopper reviews and approves the exact purchase. 
The Agentic Payment Protocol provides linked evidence for checkout and payment 
authorization, while agent communication and tool protocols address different 
integration concerns [1, 6, 7]. These mechanisms motivate a design that separates 
conversational assistance from deterministic authorization. AgentPay Nexus applies 
that separation to a controlled academic setting with mock funds rather than a live 
financial system. 
1.3 Problem and project scope 
The problem is to preserve the relationship between the original shopping request, the 
approved checkout and a single payment execution across several independently 
owned components. Failures can arise when checkout terms change, evidence expires, 
signatures are altered, a payment exceeds available funds, or a request is submitted 
repeatedly. The system must also make these outcomes understandable to the shopper 
and traceable to the team. 
The baseline scope covers product discovery, current price and stock validation, 
checkout creation, explicit Wallet approval, signed evidence, mock authorization, 

## Page 12

2 
receipts, order completion and searchable audit records. All identities, products, 
payment credentials and funds are simulated. Live banking, real money movement 
and production payment certification are excluded. Purchases without the user present 
remain a stretch goal after the human-present baseline has been accepted. 
1.4 Aim and objectives 
The aim is to develop a secure agent assisted payment reference system using the 
Agentic Payment Protocol, web services and deterministic validation to preserve user 
control and traceable authorization from shopping intent to receipt [3]. 
O1 Study agentic commerce, related approaches, stakeholder needs and payment 
failure scenarios. 
O2 Evaluate the relevant protocols and supporting technologies, define versioned 
interfaces and complete the system design. 
O3 Implement and integrate the five components, evidence chain and automated 
build, test and deployment pipeline. 
O4 Evaluate functional correctness, security, reliability, performance and usability 
against defined acceptance criteria. 
O5 Complete the reports, contribution records, deployment guide and final 
demonstration. 
1.5 Proposed solution and interim position 
The shopper interacts with the Shopping Agent and Merchant catalogue, then moves 
to the Wallet for purchase review. The Bank performs account and payment checks, 
and the Merchant completes the order only after validating a successful result. All five 
components contribute audit events. The selected implementation approach uses a 
typed web frontend, Python services and transactional storage, with Choreo as the 
proposed deployment target and Docker Compose as the fallback. 
The current deliverables establish the requirements, design models and user interface 
prototypes. The HTML prototypes provide sample states and limited local interaction; 
they are not an integrated implementation of the selected application stack. This 
report separates completed design work from planned backend, database, integration 
and testing activities. 

## Page 13

3 
1.6 Report structure 
Chapter 2 examines related approaches. Chapter 3 explains the technology and 
development choices. Chapter 4 describes the proposed purchase journey. Chapter 5 
presents the requirements and component design, with reserved diagram locations. 
Chapter 6 describes the interface prototypes and early implementation boundary. 
Chapter 7 discusses progress, risks and further work. Appendices A to E provide 
contribution statements, requirements and user stories, diagram spaces, interface 
figures and the evaluation plan. 
1.7 Summary 
The project addresses authorization and traceability across a simulated agent assisted 
purchase. The interim work provides a design and prototype basis for implementation. 
The next chapter compares the external approaches that inform this design. 

## Page 14

4 
Chapter 2 
Related Approaches to Agentic Commerce 
2.1 Introduction 
The review focuses on the responsibilities that a purchase system must allocate: 
discovering products, communicating between participants, obtaining informed 
consent, processing payment and explaining outcomes. The approaches below inform 
the design without being treated as interchangeable solutions. 
2.2 Payment authorization and evidence 
The Agentic Payment Protocol version 0.2 describes roles, verification 
responsibilities, checkout and payment mandates, and receipts. It distinguishes a 
trusted consent surface from other participants and requires deterministic verification 
and processing [6]. Its relevance to this project is the explicit connection between 
agreed checkout terms and payment authority. The project must still implement its 
own catalogue, account simulation, persistence and monitoring. 
OpenAI describes the Agentic Commerce Protocol as a way for agents and merchants 
to exchange purchase information while the merchant handles orders and payments 
[9]. This is relevant to the boundary between conversational assistance and merchant 
responsibility. AgentPay Nexus differs in its academic emphasis on separate mock 
services and visible verification and audit behavior rather than production merchant 
checkout. 
The x402 specification describes a payment protocol for access to resources [14]. It 
offers a useful comparison for payment verification, but its resource -payment focus 
differs from the retail checkout and explicit purchase -review journey selected here. 
The project does not introduce cryptocurrency settlement or a facilitator service as 
part of its baseline. 
2.3 Agent communication and tool access 
Agent2Agent defines mechanisms for communicating messages and managing tasks 
between agents [1]. The Model Context Protocol standardizes contextual information 
and tool exposure for model -based applications [7]. In AgentPay Nexus, these 
protocols are candidate integration mechanisms for agent interactions and bounded 

## Page 15

5 
tools. Neither substitutes for explicit purchase approval, bank balance checks or 
transaction constraints. 
2.4 Comparison and design implications 
Table 2.1 compares the principal approaches and their relevance. The comparison is 
qualitative; the project has not benchmarked these external systems or established that 
their production implementations lack any particular capability. 
Table 2.1: Related approaches and relevance to AgentPay Nexus 
Approach Relevant capability Project implication 
AP2 
specification [6] 
Checkout and payment 
evidence; role-specific 
verification. 
Use linked evidence and a 
trusted approval surface. 
AP2 repository 
examples [6] 
Reference material for 
protocol use and sample 
flows. 
Adapt concepts; do not claim a 
completed SDK integration. 
Agentic 
Commerce 
Protocol [9] 
Agent and merchant 
checkout interaction. 
Keep merchant order 
responsibility explicit. 
x402 
specification [14] 
Payment verification for 
resource access. 
Compare verification concerns 
without adopting its settlement 
model. 
A2A and MCP 
[1, 7] 
Agent task exchange and 
tool/context integration. 
Use only where needed; 
preserve deterministic service 
controls. 
2.5 Identified project need 
The project contribution is a demonstrable integration of purchase review, payment 
simulation and correlated audit information in a five-component reference application. 
The design should let an evaluator follow one request from the conversation through 
approval to a receipt, or identify the exact rejection that prevented completion. This is 
a project-specific integration goal rather than a claim of a new payment protocol. 
The literature review also makes the trust boundary explicit. The Shopping Agent 
may interpret a request and recommend a product, but it cannot treat that 
recommendation as payment approval. The proposed system preserves the Wallet as 

## Page 16

6 
the review surface and keeps stock, evidence, balance and state changes within 
deterministic services. 
2.6 Summary 
The reviewed approaches inform evidence, communication and checkout integration. 
They support a design with explicit consent and service ownership. The next chapter 
explains how the selected technologies support that design. 

## Page 17

7 
Chapter 3 
Technologies and Development Method 
3.1 Introduction 
Technology choices are derived from the need to coordinate five components, validate 
evidence and preserve state consistently. The stack in this chapter is the 
implementation direction agreed in the proposal; the current screen exports are HTML 
prototypes rather than proof that this stack has already been integrated. 
3.2 Frontend and user interaction 
React supports component -based interface construction, and TypeScript adds static 
types for application development [8, 12]. These choices suit repeated project 
elements such as checkout summaries, payment states and audit records. Shared 
components are intended to reduce differences between the five member interfaces. 
Tailwind CSS is selected for presentation, while the prototype screens provide the 
initial visual reference. 
Streaming updates are needed because product discovery, approval and payment may 
finish at different times. The proposal selects WebSockets, with server -sent events 
where appropriate. These are planned delivery mechanisms. A displayed progress 
indicator must eventually correspond to an authoritative service state rather than an 
optimistic frontend transition. 
3.3 Backend validation and storage 
FastAPI provides an API-oriented Python framework with typed request handling and 
OpenAPI support [5]. Pydantic provides validation facilities for typed data [11]. 
These capabilities fit the project need for versioned request and response models, but 
structural validation alone will not establish that a signature is valid, a checkout 
remains unchanged or an account has sufficient funds. Those checks require explicit 
service logic. 
PostgreSQL is selected for transactional application data. Its transaction isolation 
facilities are relevant when several requests attempt to act on shared balances or 
inventory [10]. The project design requires atomic operations and appropriate 
uniqueness constraints; the exact database schema, key ownership and transaction 

## Page 18

8 
boundaries must be finalized during implementation. The conceptual entity 
relationship diagrams do not constitute an implemented database. 
3.4 Protocol and security boundaries 
AP2 is the evidence reference, while A2A and MCP are proposed options for agent 
communication and controlled tools [1, 6, 7]. The implementation should pin the 
protocol and schema versions it actually uses. No current dependency version is 
implied by a diagram label. REST and JSON remain suitable for deterministic service 
exchanges where no agent protocol is necessary. 
The proposal selects identity and authorization mechanisms based on OpenID 
Connect, OAuth 2.0, role restrictions and signed evidence. Mock identities must still 
be checked against permitted functions. The Wallet must show the exact merchant, 
item, amount, expiry and constraints before approval. Changed terms require renewed 
review. Secrets and complete credentials must not appear in source control or audit 
logs. 
3.5 Deployment and observability 
WSO2 Choreo is the proposed primary delivery environment, subject to the access 
and tools made available by the industry mentor. Its product brief describes 
component deployment, delivery pipelines and observability capabilities [13]. These 
capabilities support the intended service -based application, but deployment has not 
been completed at this interim stage. 
Docker Compose supports defining and running a multi-container application [4]. It is 
the selected local integration and fallback mechanism. Each component owner will 
provide a container definition, health endpoint and audit integration. A shared trace 
identifier should connect the user journey to events emitted by the individual services. 
3.6 Iterative development and collaboration 
An iterative development approach is selected because the interfaces and trust 
boundaries need to be reviewed before and during integration. The Agile principles 
emphasize frequent delivery and adaptation [2]. For this project, short iterations will 
allow a valid-purchase path to be built first, followed by rejection and retry scenarios. 
This is an intended process, not evidence of completed sprints or an established 
Scrum implementation. 

## Page 19

9 
The team will use Git, issues and reviews to make ownership and changes visible. 
Each owner is responsible for their component interface, service logic, data design, 
tests and documentation, while integrations are shared work. Contract review is 
especially important for approval evidence, payment results, trace identifiers and retry 
behavior. A frontend simulation must not be merged as though it proves the 
corresponding backend control. 
Table 3.1 summarizes the selected test tools and intended evidence. These tools 
remain part of the implementation and evaluation plan. 
Table 3.1: Planned development and testing tools 
Area Selected tools Intended evidence 
Backend pytest, httpx, Ruff, mypy Validation, API, integration and 
type checks. 
Frontend Vitest, React Testing Library, 
TypeScript, ESLint 
Component behavior and 
consistent states. 
End to end Playwright; Postman/Newman Repeatable purchase and rejection 
journeys. 
Performance Locust 
Non-language-model request 
latency under 25 concurrent 
users. 
Security OWASP ZAP and negative 
evidence fixtures 
Unauthorized, altered, expired 
and repeated request rejection. 
Operations Docker Compose, Choreo 
tools and structured logs 
Repeatable setup, service health 
and recovery evidence. 
3.7 Summary 
The proposed stack supports typed interfaces, deterministic validation and 
transactional processing. The development method prioritizes early interface 
agreement and incremental integration. Chapter 4 describes how these choices will be 
applied to the purchase journey. 

## Page 20

10 
Chapter 4 
Proposed Agent Assisted Payment Approach 
4.1 Introduction 
The proposed approach separates recommendation, approval and execution. It also 
defines how the shopper and the team should interpret failures. The following journey 
describes intended system behavior rather than a completed integrated demonstration. 
4.2 Users inputs and outputs 
The primary user is a shopper who supplies a natural -language request, budget and 
other purchase constraints. The shopper selects a product and approves or rejects 
exact terms through the Wallet. Merchant users manage catalogue and inventory data. 
Bank users inspect simulated accounts and decisions. Audit users inspect traces and 
failures. Authorized team members manage demonstration scenarios and service 
status under role-appropriate access. 
Inputs include purchase intent, product selection, checkout evidence, explicit 
approval, mock credential selection, payment evidence and an idempotency key. 
Outputs include catalogue results, a checkout summary, an approval decision, a 
payment receipt or structured rejection, an order confirmation and correlated audit 
information. Sample account balances and products shown in the prototype are 
demonstration data. 
4.3 Normal purchase journey 
The Shopping Agent records the request and constraints, searches through the 
Merchant service and presents candidates. The Merchant validates current price and 
stock before preparing an expiring checkout snapshot and merchant -signed checkout 
evidence. This evidence describes the offer; it is not itself evidence that the shopper 
has approved payment. 
The Wallet independently displays exact checkout terms and asks for an explicit 
decision. If the shopper approves, the approved checkout must remain bound to those 
same terms. The finalized project models require approval -dependent 
CheckoutMandate creation or binding, with Merchant revalidation and signing as 
modeled, followed by Wallet verification before PaymentMandate generation. This is 

## Page 21

11 
the project design allocation; its precise cryptographic roles and wire formats still 
require implementation review against the pinned protocol. 
The Mock Bank verifies the payment evidence, checks duplicate identifiers and 
evaluates account status, balance and limits for a new request. A successful 
authorization records the decision and approved debit once, with its ledger entry and 
receipt. The Merchant verifies the result and its checkout binding before completing 
the order and changing inventory. Each component emits a structured audit event 
describing its outcome. 
4.4 Failure rejection and idempotency 
A rejected approval, expired evidence or changed terms must stop payment 
processing and return an understandable result. An altered checkout requires fresh 
Wallet review. A valid request may still be declined because of account restrictions, 
insufficient funds or limits. These outcomes must be returned and audited rather than 
disappearing at the end of an activity branch. 
Idempotency compares the key and original request. A matching repeated request 
returns the stored result without another execution. Reuse of the key with conflicting 
request data returns rejection. A new key proceeds through normal account checks 
and authorization. These are alternative outcomes; the Bank Use Case diagram 
therefore uses conditional behavior rather than including a prior -result return for 
every repeated request. 
The Merchant independently prevents a second order completion or stock reduction 
when a successful result is delivered again. This protection is necessary even when 
the Bank already prevents a second debit. A stored outcome may be pending, declined 
or successful, so the interface must not equate replay with a new successful purchase. 
4.5 Administrative controls and audit visibility 
FR-17 assigns reset, service-status inspection and reproducible scenario preparation to 
authorized team members. The existing overall use case model covers these functions. 
The prototype places a shared administration screen within the Audit Console 
navigation, but this screen location does not transfer all reset or scenario 
responsibilities to the Audit service. State-changing operations will need authorization 
and coordination with the services that own the data. 

## Page 22

12 
The Audit service accepts events, validates them and conditionally persists valid 
records. Source components submit events rather than invoking the Audit database 
directly. Each event carries actor, action, time, trace and transaction identifiers where 
applicable, and an explicit outcome. The dashboard is intended to reconstruct both 
successful journeys and rejected attempts. 
4.6 Summary 
The approach preserves explicit consent, bound evidence, one -time processing and 
visible failure outcomes across component boundaries. The next chapter relates this 
behavior to the requirements and the prepared design models. 

## Page 23

13 
Chapter 5 
Requirements Analysis and System Design 
5.1 Introduction 
The design comprises five owned components and their shared integration 
boundaries. Functional and non -functional requirements retain their proposal 
identifiers to support traceability. Appendix B contains the requirement statements 
and user stories. Appendix C reserves labelled spaces for the existing overall and 
individual diagrams, which will be inserted from draw.io without recreating the 
models. 
5.2 Requirements and acceptance boundaries 
The 17 functional requirements cover identity, shopping, checkout, approval, 
evidence, payment, orders, audit and administration. The 13 non -functional 
requirements define security, deterministic control, auditability, performance, 
idempotency, integrity, recovery, usability, maintainability, portability, 
interoperability, privacy and observability [3]. These are requirements and acceptance 
targets rather than achieved results. 
Table 5.1 links each component to its principal requirements and interface 
dependencies. Cross-cutting requirements such as identity, audit emission and failure -
safe rejection apply to every affected component. 
Table 5.1: Component responsibility and requirement traceability 
Component Principal 
requirements Main dependencies 
Shopping Agent FR-02, FR-03, FR-04, 
FR-07 
Merchant discovery; Wallet handoff; 
Audit events. 
Merchant and 
Cart 
FR-04, FR-05, FR-06, 
FR-08, FR-13 
Wallet approval evidence; Bank 
result; Audit events. 
Secure Wallet FR-07, FR-08, FR-09, 
FR-10 
Merchant checkout; Bank processing; 
Audit events. 
Mock Bank FR-10, FR-11, FR-12, 
FR-16 
Wallet evidence; stored result; 
Merchant result handling. 

## Page 24

14 
Component Principal 
requirements Main dependencies 
Audit and 
Monitoring FR-14, FR-15 Events and health information from 
all components. 
Shared 
administration FR-01, FR-17 Authorized reset, scenario setup and 
health inspection. 
5.3 Top level architecture 
Figure 5.1 is reserved for the top level component diagram. The Shopping Agent 
coordinates the shopping request, the Merchant owns checkout and order state, the 
Wallet owns trusted approval and payment evidence, and the Bank owns simulated 
authorization. Audit receives events from all five components. Service boundaries 
preserve ownership while trace and transaction identifiers connect the journey. 
Space reserved for draw.io diagram 
 
Top level architecture of AgentPay Nexus 
 
Insert the final export here 
Figure 5.1: Top level architecture of AgentPay Nexus 
5.4 Component design responsibilities 
5.4.1 Conversational Shopping Agent 
The Agent accepts the shopper request, preserves intent and constraints, obtains 
product information from the Merchant and streams progress. It hands the selected 
checkout and merchant evidence to the Wallet. It must not impersonate user approval, 
sign on behalf of the shopper or override deterministic rejection. Its data design 

## Page 25

15 
concerns sessions, messages, intent and orchestration state rather than authoritative 
account balances. 
5.4.2 Merchant and Cart 
The Merchant owns products, prices, availability, cart selection, checkout snapshots 
and order completion. It validates price and stock before creating or approving 
checkout, binds approved evidence to exact terms and validates received payment 
results. An order is completed once only after a valid success, so duplicate result 
delivery cannot reduce inventory again. Wallet and Mock Bank are separate 
participating systems in its Use Case model. 
5.4.3 Secure Wallet and mandates 
The Wallet provides the trusted review surface and mock credential selection. It 
records an explicit approval or rejection, verifies merchant evidence and prepares 
payment evidence only after a valid approved checkout. Its conceptual entity model 
shows the shared MANDATE parent and checkout/payment subtypes, with signatures 
belonging to the parent. Physical tables and proposed approval foreign -key choices 
remain implementation decisions requiring team agreement. 
5.4.4 Mock Bank and Payment 
The Bank verifies payment evidence and owns mock account checks, payment 
decisions, idempotency, approved ledger mutation and receipts. Atomic key claiming 
and request comparison distinguish new processing, stored -result replay and 
conflicting reuse. The Activity and Sequence models return and audit unsuccessful 
outcomes as well as success. Ledger entries and completed orders must not be 
duplicated by repeated requests. 
5.4.5 Audit Transaction and Monitoring 
Audit receives structured events from the source services, checks required data and 
appends valid records for search and timeline reconstruction. AuditEvent explicitly 
includes an outcome attribute. Dashboard and health -monitoring responsibilities do 
not imply authority to modify Bank balances or Merchant inventory. Administrative 
reset must remain coordinated with the owning components and permitted roles. 

## Page 26

16 
5.5 Behavioral and structural UML models 
The Use Case diagrams define component responsibilities and participating actors. 
Included behavior is mandatory within its invoking use case, while guarded 
extensions represent conditional behavior and point toward the extended base. The 
Bank distinguishes the three key -classification outcomes, and the Merchant retains 
valid-success order completion. Repeated actor drawings labelled as the same role do 
not imply additional identities. 
Activity diagrams explain control flow, decisions and outcomes. Sequence diagrams 
explain component interactions and mutually exclusive alternatives. Class diagrams 
describe proposed domain concepts and relationships. Entity relationship diagrams 
describe conceptual data and cardinalities. Proposed helper operations and schema 
attributes are design candidates, not confirmed implementation APIs or database 
structures. 
Appendix C provides the captioned diagram spaces in member order. Insert readable 
exports with all guards, arrowheads and cardinalities intact, and retain the editable 
originals for live demonstration. 
5.6 Interface and data consistency 
Discovery, checkout, approval, payment and audit exchanges must use consistent 
identifiers and exact -term binding. Rejection and pending states remain explicit. 
Versioned payloads and error contracts will be agreed during implementation. 
The data design must prevent changed approval terms, conflicting key reuse, repeated 
debits and duplicate order completion. Conceptual multiplicities guide this work, but 
database constraints, transactions and integration tests must establish runtime 
behavior. 
5.7 Summary 
The analysis assigns requirements and state ownership to the five components. The 
design models provide the behavioral and structural basis for implementation, with 
reserved locations for their final exports. Chapter 6 describes the interface prototypes 
that make this journey concrete for review. 

## Page 27

17 
Chapter 6 
UI Prototyping and Early Implementation 
6.1 Introduction 
Eleven interface screens have been prepared with associated HTML. They cover the 
five component areas and shared demonstration controls. The screens establish 
navigation, displayed information and sample outcomes before service integration. 
Appendix D contains monochrome interface figures and enlarged details. 
6.2 Prototype coverage 
Table 6.1 maps the screens to component responsibilities. Two additional product 
images and a logo in the source archive are visual assets rather than extra application 
screens. The eleven screens use a common dark interface theme with role and 
component navigation. 
Table 6.1: Interface prototype coverage 
Area Prepared screens Design purpose 
Shopping 
Agent 
Shopper workspace; shopping 
activity and intent guardrails 
Capture constraints, compare 
products and hand off 
checkout. 
Merchant Storefront and active cart; 
inventory and order administration 
Show catalogue, checkout 
terms, stock and completion 
states. 
Wallet Trusted purchase review; mandate 
vault and verifier 
Show exact approval terms, 
evidence and verification 
states. 
Bank Account and receipts; authorization 
and ledger 
Explain account checks, 
payment decisions and 
duplicate handling. 
Audit Trace timeline; health and failure 
rejections 
Inspect correlated events, 
service status and failures. 
Shared 
administratio
n 
Demo controls and scenario 
simulator 
Illustrate authorized reset and 
scenario setup. 

## Page 28

18 
6.3 Intended user interface flow 
The intended journey begins in the Shopper workspace, where a sample request is 
converted into candidate products and a checkout summary. The activity view 
explains recorded intent and progress. The Merchant storefront shows availability and 
active-cart terms, while the Merchant administration screen illustrates reserved stock, 
order state and a changed-price scenario. 
The Wallet review shows item, merchant, amount, expiry and credential options 
before approval. The evidence view presents mandate and verification information. 
The Bank views illustrate account balance, limits, an authorization decision, a receipt 
and replay protection. Audit views then explain the transaction timeline and rejection 
causes. The administration view provides scenario presets for repeatable 
demonstrations. 
The prototype must be interpreted with the finalized model. A merchant -signed offer 
is not an approved CheckoutMandate before consent. Any early prototype label that 
uses mandate terminology for pre -approval evidence must be aligned during frontend 
implementation. Similarly, a screen label such as verified or healthy is an illustrative 
state until a service produces that result. 
6.4 Existing HTML behavior and implementation boundary 
The exported HTML provides static markup, styling configuration, sample records 
and limited browser interactions. Inspected controls include expanding detail panels, 
showing an alert when changing a candidate, simulating approval or cancellation, 
simulating tampered evidence and resetting local screen state. Many navigation links 
are placeholders. These controls explain the proposed interaction but do not establish 
a complete cross-screen application. 
No backend request calls were identified in the inspected HTML. The prototype does 
not demonstrate persistent storage, cryptographic validation, account authorization, 
append-only event storage or real service -health measurements. In particular, 
displayed ledger entries and receipts are sample content, not evidence that an actual 
payment transaction was executed. Frontend interaction simulations must be replaced 
or connected to authoritative service results. 

## Page 29

19 
The next implementation step is to turn the selected layouts into shared React and 
TypeScript components, define API contracts, and implement one integrated purchase 
path. Each component should first expose deterministic behavior against mock data, 
then participate in the complete flow. The approval and retry controls must be 
preserved when moving from prototype to working application. 
6.5 Prototype review observations 
The screen set makes the user journey visible across all five areas and includes 
rejection and administrative states. The Wallet review surface makes approval 
explicit, while Bank and Audit screens expose the outcomes that a demonstration 
should explain. This coverage supports design review, but it is not a completed 
usability study or an accessibility test. 
Further frontend work includes completing navigation, keyboard operation, consistent 
pending and rejected states, clear role restrictions and accessible text contrast. UI 
wording must agree with the diagram semantics. Any inventory reservation shown 
before payment must remain distinct from a final stock reduction, and a duplicate 
request must be shown as a returned prior result or conflict rather than a new 
execution. 
6.6 Summary 
The current implementation evidence is an HTML UI prototype with sample data and 
local simulations. It supports review of the purchase journey and component 
boundaries. Backend and integration work remains, and Chapter 7 describes how it 
will be evaluated. 

## Page 30

20 
Chapter 7 
Discussion and Remaining Work 
7.1 Introduction 
The interim deliverables establish what the proposed system should do and how its 
interfaces should explain the journey. This chapter summarizes progress, limitations 
and the remaining work required to turn the design into a tested reference application. 
7.2 Progress against the objectives 
O1 and O2 are supported by the proposal, protocol review, requirements, 
responsibility allocation and the prepared design models. The eleven interface screens 
provide a concrete basis for discussing the shopper journey. O3 remains at the design 
and UI prototype stage; persistent backend behavior and integrated services have not 
yet been demonstrated. O4 defines an evaluation direction rather than measured 
results. O5 is ongoing through report preparation and contribution documentation. 
Table 7.1 distinguishes the current artifacts from future implementation evidence. The 
distinction prevents a sample receipt, signature status or service -latency value from 
being mistaken for a test result. 
Table 7.1: Current project status and remaining evidence 
Work area Current position Remaining evidence 
Requirements 
and design 
Proposal requirements and 
corrected local UML available. 
Insert final diagram exports and 
confirm conceptual schema 
decisions. 
User interface Eleven HTML screens and 
sample states available. 
Connected navigation, 
accessibility and user feedback. 
Backend and 
data 
Service and data responsibilities 
designed. 
Runnable APIs, migrations and 
persistent state. 
Integration Journey and failure contracts 
modeled. 
Working approved purchase, 
rejection and retry scenarios. 
Evaluation Acceptance targets and 
scenarios specified. 
Recorded test outputs, 
performance measurements and 
recovery timing. 

## Page 31

21 
Work area Current position Remaining evidence 
Deployment Choreo target and Compose 
fallback selected. 
Reproducible builds, deployed 
services and health checks. 
7.3 Design findings and limitations 
The reviewed design makes three especially important boundaries explicit. First, 
merchant-signed checkout evidence and user -approved authority have different 
meanings. Second, idempotency has matching, conflicting and new-request outcomes. 
Third, Audit owns event validation and persistence while source components own 
event submission. These distinctions must survive implementation and be reflected in 
the interface wording. 
The local UML is a design artifact rather than proof of runtime security. Conceptual 
database choices, signature roles and versioned payloads still require implementation 
review. Online diagram revisions that were not inspected are outside the validation 
claim. No performance, security, accessibility or usability result is reported as 
achieved at this stage. 
7.4 Planned evaluation 
Evaluation will begin with deterministic unit and contract tests, then exercise 
complete journeys across services. A normal purchase must show exact -term 
approval, a single payment decision and one completed order. Negative cases will 
include rejection of altered or expired evidence, invalid signatures, unauthorized 
access, insufficient funds, key conflicts and repeated result delivery. Appendix E 
defines the initial scenario matrix and expected evidence. 
The proposal targets at least 95% of non -language-model API requests completing 
within two seconds under 25 concurrent demo users, at least 75% statement coverage 
for critical backend logic, and restoration of the complete fallback environment within 
ten minutes. These thresholds remain acceptance targets. Usability checks will 
examine purchase comprehension, visible consent, keyboard access and clear errors. 
Measurements must state their test environment and distinguish model -response 
latency from deterministic API latency. 

## Page 32

22 
7.5 Remaining development plan 
The immediate priority is to confirm component contracts and implement a thin 
approved-purchase path using shared mock data. Subsequent iterations will add 
rejection, replay and conflict cases, correlated audit records and scenario reset. The 
team should then integrate frontend views with authoritative responses, automate 
regression checks and exercise the proposed deployment path. 
The proposal schedules code review for December 2026 and final -report activities for 
February and March 2027. These remain the planning baseline, subject to confirmed 
Faculty dates. The remaining plan in Appendix E identifies intended activities without 
representing earlier milestones as completed simply because their scheduled dates 
have passed. 
7.6 Summary 
AgentPay Nexus has a requirements and design foundation supported by eleven 
interface prototypes. The remaining work is to implement, integrate and evaluate the 
proposed controls with reproducible evidence. The design should be considered 
successful only when its consent, failure handling and one -time processing behavior 
are demonstrated by the working system. 

## Page 33

23 
References 
[1] A2A Protocol Working Group. Agent2Agent Protocol Specification. https://a2a-
protocol.org/latest/specification/. Accessed 19 October 2026. 
[2] Agile Manifesto Authors. Principles behind the Agile Manifesto. 
https://agilemanifesto.org/principles.html. Accessed 19 October 2026. 
[3] AgentOps Group 30. AgentPay Nexus Final Project Proposal. Level 2, Faculty of 
Information Technology, University of Moratuwa, 2026. Internal project document. 
[4] Docker. Docker Compose Documentation. https://docs.docker.com/compose/. 
Accessed 19 October 2026. 
[5] FastAPI. Features. https://fastapi.tiangolo.com/features/. Accessed 19 October 
2026. 
[6] Google Agentic Commerce. Agentic Payment Protocol Specification, version 0.2, 
and AP2 repository. https://github.com/google-agentic-
commerce/AP2/blob/main/docs/ap2/specification.md. Accessed 19 October 2026. 
[7] Model Context Protocol. Specification. 
https://modelcontextprotocol.io/specification/. Accessed 19 October 2026. 
[8] Microsoft. The TypeScript Handbook. 
https://www.typescriptlang.org/docs/handbook/intro.html. Accessed 19 October 2026. 
[9] OpenAI. Buy it in ChatGPT Instant Checkout and the Agentic Commerce 
Protocol, 29 September 2025. https://openai.com/index/buy-it-in-chatgpt/. Accessed 
19 October 2026. 
[10] PostgreSQL Global Development Group. PostgreSQL Documentation 
Transaction Isolation. https://www.postgresql.org/docs/current/transaction-iso.html. 
Accessed 19 October 2026. 
[11] Pydantic. Why use Pydantic Validation. 
https://pydantic.dev/docs/validation/latest/get-started/why/. Accessed 19 October 
2026. 
[12] React. Quick Start. https://react.dev/learn. Accessed 19 October 2026. 
[13] WSO2. Choreo Product Brief. https://wso2.com/files/Choreo-Product-Brief.pdf. 
Accessed 19 October 2026. 
[14] x402 Foundation. x402 Protocol Specification version 2. 
https://github.com/x402-foundation/x402/blob/main/specs/x402-specification-v2.md. 
Accessed 19 October 2026. 

## Page 34

24 
Appendix A 
Individuals Contribution to the Project 
Jayalath J.H.P.H.K. [REDACTED:student-id] 
My assigned component is the Conversational Shopping Agent. The proposal 
allocates the chat and progress interface, intent and session records, orchestration and 
streaming, and integration with Merchant, Wallet and Audit to this role. This places 
the component at the start of the purchase journey while keeping payment authority 
outside the conversation. 
The component design covers request capture, product discovery and the handoff of 
selected checkout evidence to the Wallet. Its five diagram types describe the user 
interactions, data concepts, process flow, messages and proposed classes. The 
interface material includes the Shopper workspace and the shopping activity and 
intent guardrails screen, which illustrate budget constraints, candidate selection and 
progress states. 
A central design issue is the difference between expressing a purchase preference and 
granting approval for exact payment terms. The component therefore requests a 
Wallet handoff rather than performing trusted approval itself. This boundary also 
clarifies how progress should be explained: an agent recommendation or a selected 
product is not a completed order. The design reinforces the need to keep 
conversational interpretation separate from deterministic validation. 
The next responsibilities are to implement the selected frontend components, persist 
intent and session information, connect Merchant discovery and Wallet handoff, and 
emit traceable events. Tests must cover request capture, retained constraints, rejected 
handoffs and consistent status updates. Backend integration and these tests remain 
planned work. 
Shared responsibilities include requirements, reviews, integration, testing, 
deployment, documentation and presentations. The proposal allocates each member 
an equal share of team effort; this allocation is a plan rather than a measured 
contribution percentage [3]. 

## Page 35

25 
Appendix A continued 
Dahamsa WKMS [REDACTED:student-id] 
My assigned component is Merchant and Cart. The proposal allocates catalogue, cart 
and administration interfaces, search, pricing, inventory and checkout APIs, and order 
and payment-result validation to this role. The component owns the purchase terms 
and the order state rather than the Wallet approval decision or the Bank balance. 
The design artifacts describe discovery, cart selection, shared price and stock 
validation, checkout creation and valid -success order completion. The interface 
material includes the storefront and active cart together with inventory and order 
administration. These screens illustrate current price, reserved stock, checkout expiry, 
a completed order and a controlled changed-price scenario. 
An important design issue is preventing an offer from being treated as an approved 
purchase. Merchant -signed checkout evidence must remain distinguishable from 
approval-dependent authority, and changed terms require renewed review. A second 
issue is repeated result delivery: Merchant validates the successful result and returns 
the existing order when it has already completed the purchase. The resulting design 
separates temporary reservation from final inventory reduction. 
The next responsibilities are to implement catalogue and checkout persistence, exact -
term revalidation and atomic order completion, then integrate Wallet and Bank 
results. Planned tests will cover price or stock changes, expiry, invalid payment 
binding and duplicate successful results. Database structures remain conceptual and 
require agreement before migration code is written. 
Shared responsibilities include requirements, reviews, integration, testing, 
deployment, documentation and presentations. The proposal allocates each member 
an equal share of team effort; this allocation is a plan rather than a measured 
contribution percentage [3]. 

## Page 36

26 
Appendix A continued 
Seneviratne MVTP [REDACTED:student-id] 
My assigned component is Secure Wallet and AP2 Mandates. The proposal allocates 
the approval interface and records, mandate creation, signing, verification and access 
controls, together with Merchant and Bank integration. The Wallet is the trusted point 
at which the shopper reviews the exact purchase and makes an explicit decision. 
The design includes five component diagrams and two interface views: trusted 
purchase review and the mandate vault and verifier. The review screen displays item, 
merchant, amount, expiry and mock credential options. The evidence screen 
illustrates linked checkout and payment information, verification indicators and a 
tampered-checkout simulation. These views are prototypes and do not demonstrate an 
implemented cryptographic service. 
The main design issue is preserving the approval boundary. Merchant checkout 
evidence is verified before review, and the approved checkout must remain 
unchanged before payment evidence is created. The conceptual data model also needs 
a visible shared MANDATE parent so that signature references and 
checkout/payment subtypes are meaningful. This design work highlights how class 
structure, data cardinalities and approval timing must describe the same authority 
chain. 
The next responsibilities are to implement role restrictions, approval records, pinned 
evidence formats, signing and verification, and the Bank integration. Planned checks 
will reject altered or expired evidence, mismatched checkout terms and unauthorized 
actions. Personal keys, credentials and complete tokens must remain outside audit 
output. Exact physical schema and protocol -role details still require implementation 
review. 
Shared responsibilities include requirements, reviews, integration, testing, 
deployment, documentation and presentations. The proposal allocates each member 
an equal share of team effort; this allocation is a plan rather than a measured 
contribution percentage [3]. 

## Page 37

27 
Appendix A continued 
Udeshika P S [REDACTED:student-id] 
My assigned component is Audit, Transaction and Monitoring. The proposal allocates 
the dashboard, event collection, correlation, search, reporting, append -only records 
and integration with all components to this role. The purpose is to make successful 
and rejected journeys understandable through related events and service information. 
The design includes five component diagrams, an end -to-end trace timeline interface 
and a health and failure-rejection interface. A shared demonstration -controls screen is 
also present in the UI set. Its position in Audit navigation does not make Audit the 
owner of all reset actions. Authorized administrative operations must still respect the 
state and access rules of the services they affect. 
The main design issue is keeping source event submission separate from Audit 
storage. Source components submit structured events; Audit validates required 
information and conditionally persists valid records. AuditEvent explicitly includes an 
outcome attribute so that success, rejection and other states are represented. Another 
concern is correlating events without exposing credentials, which requires consistent 
identifiers and deliberate redaction. 
The next responsibilities are to implement event ingestion, validation, append -only 
persistence, trace search, timeline presentation and service-health integration. Planned 
tests will cover missing required fields, outcome visibility, correlation across 
components and rejected ingestion. Backend persistence, measured health and an 
operational dashboard remain implementation activities rather than completed 
prototype behavior. 
Shared responsibilities include requirements, reviews, integration, testing, 
deployment, documentation and presentations. The proposal allocates each member 
an equal share of team effort; this allocation is a plan rather than a measured 
contribution percentage [3]. 

## Page 38

28 
Appendix A continued 
Kamburawala K.K.D.S.V. [REDACTED:student-id] 
My assigned component is Mock Bank and Payment. The proposal allocates account 
and payment interfaces, balance and limit checks, authorization, idempotency, ledger 
records and receipts, and integration with Wallet and Merchant. The component owns 
simulated payment execution and must preserve a single authoritative outcome for 
each accepted request. 
The design includes five component diagrams and two interface views: account 
overview with digital receipts, and authorization with ledger and replay information. 
These screens illustrate account checks, payment decisions and duplicate -request 
handling using sample data. The existing Activity and Sequence designs also show 
rejection, decline, prior-result return and auditing. 
A central modeling issue is that repeated requests do not always return a prior result. 
A matching key and request returns the recorded outcome; a conflicting request with 
the same key is rejected; a new key continues authorization. The corrected Use Case 
diagram distinguishes these conditions rather than making the replay outcome 
universally mandatory. The design also preserves one approved debit and ledger 
entry, with Merchant separately preventing duplicate order completion. 
The next responsibilities are to implement atomic key claiming, evidence checks, 
account validation, decision persistence, receipts and result delivery. Planned tests 
must demonstrate that retrying a request cannot create another ledger entry, that 
conflicting reuse is rejected and that unsuccessful outcomes are returned and audited. 
Runtime concurrency behavior has not yet been demonstrated. 
Shared responsibilities include requirements, reviews, integration, testing, 
deployment, documentation and presentations. The proposal allocates each member 
an equal share of team effort; this allocation is a plan rather than a measured 
contribution percentage [3]. 

## Page 39

29 
Appendix B 
Software Requirements and User Stories 
B.1 Purpose and scope 
This specification organizes the approved proposal baseline [3]. The intended users, 
operating boundary and five -component approach are described in Chapters 1 and 4. 
All assets and payments are simulated. The requirement identifiers below retain their 
proposal meanings; the acceptance conditions are derived evaluation criteria rather 
than completed test results. 
B.2 Functional requirements 
Table B.1 lists all functional requirements and their principal ownership. Cross -
component requirements retain shared responsibility rather than assigning all behavior 
to one service. 
Table B.1: Functional requirement baseline 
ID and 
requirement Required behavior Principal 
owner 
FR-01 
Mock identity and 
role access 
The system shall provide mock user, 
merchant, wallet, bank and administrator 
identities with role-appropriate access. 
All 
FR-02 
Conversational 
request capture 
The Shopping Agent shall accept a natural-
language shopping request and store the 
original intent and constraints. 
Agent 
FR-03 
Agent response 
streaming 
The Shopping Agent shall stream responses 
and display request, checkout and payment 
progress. 
Agent 
FR-04 
Product discovery 
The Merchant service shall search the 
catalogue and return matching products with 
merchant, price and availability data. 
Merchant 
FR-05 
Price and 
inventory 
validation 
The Merchant service shall validate current 
price and available inventory before creating 
or approving checkout. 
Merchant 

## Page 40

30 
ID and 
requirement Required behavior Principal 
owner 
FR-06 
Cart and checkout 
creation 
The Merchant service shall create a checkout 
containing item, quantity, price, merchant, 
total, expiry and status. 
Merchant 
FR-07 
Trusted purchase 
review 
The Wallet shall display the exact checkout, 
payment amount, merchant, expiry and 
constraints before requesting approval. 
Wallet 
FR-08 
Checkout 
evidence 
The system shall bind the approved merchant 
checkout to a verifiable Checkout Mandate or 
equivalent AP2 checkout evidence. 
Merchant / 
Wallet 
FR-09 
Payment mandate 
The Wallet shall create and sign payment 
evidence bound to the approved checkout and 
selected mock credential. 
Wallet 
FR-10 
Mandate 
verification 
Receiving components shall verify schema 
version, signature, expiry, checkout binding, 
participant identity and applicable constraints. 
Receivers 
FR-11 
Payment 
execution 
The Mock Bank shall check mock account 
status, balance, limits and duplicate 
identifiers before authorizing or declining 
payment. 
Bank 
FR-12 
Ledger and 
receipts 
The Mock Bank shall record the decision and 
ledger entry and return a receipt or structured 
rejection result. 
Bank 
FR-13 
Order completion 
The Merchant shall update order and 
inventory state only after receiving a valid 
payment result. 
Merchant 
FR-14 
Audit event 
collection 
Every component shall emit structured events 
containing trace, transaction, actor, action, 
timestamp and outcome data. 
All / Audit 
FR-15 
Audit and 
monitoring 
dashboard 
The Audit service shall provide searchable 
transaction timelines, verification results, 
errors and component health information. 
Audit 

## Page 41

31 
ID and 
requirement Required behavior Principal 
owner 
FR-16 
Failure-safe 
rejection 
The system shall reject expired evidence, 
altered checkout data, invalid signatures, 
insufficient funds, duplicate execution and 
unauthorized access. 
All 
FR-17 
Administrative 
demo controls 
Authorized team members shall be able to 
reset mock data, inspect service status and 
prepare reproducible demonstration 
scenarios. 
Shared 
administration 
B.3 Non functional requirements 
Table B.2 preserves the quality requirements and measurable thresholds. Their 
presence in this report does not indicate that the thresholds have been achieved. 
Table B.2: Non functional requirement baseline 
ID and quality Required behavior or target 
NFR-01 
Security 
All deployed communication shall use TLS; secrets shall not 
be stored in source control; authorization shall follow least 
privilege. 
NFR-02 
Deterministic 
controls 
Price, inventory, mandate, signature, expiry, balance and 
payment-state decisions shall be executed by deterministic 
application code, not solely by an LLM. 
NFR-03 
Auditability 
Every critical state transition shall produce an immutable or 
append-only audit event linked by trace and transaction 
identifiers. 
NFR-04 
Performance 
At 25 concurrent demo users, at least 95% of non-LLM API 
requests should complete within 2 seconds in the test 
environment. 
NFR-05 
Reliability and 
idempotency 
A repeated payment request with the same idempotency key 
shall not create a second ledger entry or duplicate order 
completion. 
NFR-06 
Data integrity 
Database transactions and constraints shall prevent negative 
balances, invalid state transitions and inventory reduction 
without confirmed payment. 

## Page 42

32 
ID and quality Required behavior or target 
NFR-07 
Recoverability 
Choreo shall provide health-checked managed deployment; 
the documented Docker Compose fallback shall restore the 
complete demo environment within 10 minutes. 
NFR-08 
Usability and 
accessibility 
The human-present flow shall clearly show item, merchant, 
price, expiry, constraints and decision status, with keyboard-
accessible controls and readable errors. 
NFR-09 
Maintainability 
Components shall use documented interfaces, modular code, 
code review and automated tests. Critical backend logic 
should target at least 75% statement coverage. 
NFR-10 
Portability 
The application shall deploy on WSO2 Choreo and run 
locally through Docker Compose on supported Windows or 
Linux development machines. 
NFR-11 
Interoperability 
Inter-component payloads shall follow versioned JSON 
schemas and documented REST, A2A or MCP interaction 
patterns. 
NFR-12 
Privacy 
Only mock data shall be used; components shall minimize 
disclosures and shall not place credentials, private keys or 
complete tokens in logs. 
NFR-13 
Observability 
Every request shall carry a trace ID, and the system shall 
expose structured logs, service health and transaction status 
sufficient to diagnose end-to-end failures. 
B.4 User stories and acceptance conditions 
The following stories express the functional baseline in user terms. Each acceptance 
condition is intended for later demonstration or automated testing. Tests must include 
relevant negative paths, not only the successful example. 
US01 Mock identity and role access 
As an authorized participant, I want to access only the functions allowed for my mock 
role, so that my actions remain within my responsibilities. 
Requirement: FR-01. Acceptance condition: A permitted role can access its functions 
and a disallowed role is rejected without changing protected state. 

## Page 43

33 
US02 Conversational request capture 
As a shopper, I want to record my purchase request and constraints, so that the 
selected product can be checked against my intent. 
Requirement: FR -02. Acceptance condition: The stored request retains the original 
text and relevant constraints rather than relying only on a model-generated summary. 
US03 Agent response streaming 
As a shopper, I want to see progress during discovery checkout approval and 
payment, so that I know whether the journey is waiting completed or rejected. 
Requirement: FR-03. Acceptance condition: The displayed state follows authoritative 
component outcomes and does not show a completed purchase while payment is 
pending. 
US04 Product discovery 
As a shopper, I want to view matching catalogue products, so that I can choose an 
available offer. 
Requirement: FR -04. Acceptance condition: Results include the relevant merchant, 
price and availability and remain attributable to the Merchant. 
US05 Price and inventory validation 
As a merchant, I want to recheck price and stock before checkout approval, so that I 
do not accept an invalid offer. 
Requirement: FR -05. Acceptance condition: Changed or unavailable terms are 
rejected or returned for renewed review before payment authority is used. 
US06 Cart and checkout creation 
As a shopper, I want to receive an expiring checkout summary, so that I can review 
the exact proposed purchase. 
Requirement: FR -06. Acceptance condition: The checkout contains item, quantity, 
price, merchant, total, expiry and status. 

## Page 44

34 
US07 Trusted purchase review 
As a wallet user, I want to review exact purchase terms before deciding, so that 
payment follows my explicit approval. 
Requirement: FR -07. Acceptance condition: Approval and rejection are 
distinguishable; no approval is inferred from conversation or navigation. 
US08 Checkout evidence 
As a shopper, I want to bind my approved checkout to verifiable evidence, so that 
later processing cannot silently substitute terms. 
Requirement: FR -08. Acceptance condition: An approved mandate is bound to the 
exact approved checkout and changed terms require new approval. 
US09 Payment mandate 
As a wallet user, I want to create payment evidence only for an approved checkout, so 
that the selected mock credential is used within my consent. 
Requirement: FR -09. Acceptance condition: No PaymentMandate is generated for 
rejected, invalid or changed approved-checkout evidence. 
US10 Mandate verification 
As a receiving service, I want to verify evidence and participant constraints, so that 
invalid authority does not reach execution. 
Requirement: FR -10. Acceptance condition: Schema, signature, expiry, binding, 
identity and applicable constraints are checked deterministically. 
US11 Payment execution 
As a bank operator, I want to validate account balance limits and duplicate identifiers, 
so that a request is processed safely. 
Requirement: FR -11. Acceptance condition: A new key enters account checks; a 
matching replay returns its stored outcome; conflicting reuse rejects without 
execution. 

## Page 45

35 
US12 Ledger and receipts 
As a shopper, I want to receive a receipt or a structured rejection, so that I can 
understand the bank decision. 
Requirement: FR-12. Acceptance condition: An approved debit has one ledger entry 
and decision; a decline or invalid request returns a structured outcome without an 
approved debit. 
US13 Order completion 
As a merchant, I want to complete an order only after validated success, so that 
inventory reflects confirmed payment. 
Requirement: FR -13. Acceptance condition: Invalid, declined or pending results do 
not complete an order; repeated success returns the existing completion without 
another stock change. 
US14 Audit event collection 
As an auditor, I want to collect complete events from every component, so that each 
transition has an explainable outcome. 
Requirement: FR -14. Acceptance condition: Events carry trace, transaction where 
allocated, actor, action, time and outcome; invalid events are rejected rather than 
blindly stored. 
US15 Audit and monitoring dashboard 
As an auditor, I want to search correlated traces and inspect health, so that I can 
diagnose a journey across services. 
Requirement: FR -15. Acceptance condition: A known trace can be followed across 
component events and the interface distinguishes observed health from sample data. 
US16 Failure-safe rejection 
As a shopper, I want to receive safe rejection when a control fails, so that an invalid 
attempt does not move funds or finalize an order. 
Requirement: FR -16. Acceptance condition: Expired, altered, unauthorized or 
duplicate-execution attempts reject and their outcomes are returned and audited. 

## Page 46

36 
US17 Administrative demo controls 
As an authorized team member, I want to reset mock data inspect health and load a 
known scenario, so that I can reproduce the demonstration. 
Requirement: FR -17. Acceptance condition: The authorized role can prepare 
documented sample state; unauthorized users cannot trigger reset or scenario changes. 
B.5 Interfaces constraints and unresolved design details 
Component inputs and outputs are defined at responsibility level in Chapters 4 and 5. 
Exact endpoint paths, database migrations, protocol versions, signing algorithms and 
persistent schema constraints must be confirmed before integration. Helper operations 
in UML are conceptual contracts rather than existing APIs. The baseline assumes a 
human-present purchase with explicit review and uses no real bank connection or live 
settlement. 

## Page 47

37 
Appendix C 
Reserved UML Diagram Spaces 
This appendix provides insertion space for the final draw.io exports. Figures C.1 to 
C.5 cover the overall system models. Figures C.6 to C.30 cover the five individual 
diagrams of each member. The diagram captions and descriptions refer to intended 
content; the reserved frames must be replaced with the final figures before academic 
submission. 
Keep the editable draw.io originals alongside the report for live screen sharing. Use a 
readable export, retain arrowheads and cardinalities, and use a landscape page when a 
wide diagram needs it. Do not reduce a dense diagram to unreadable text simply to fit 
the reserved portrait frame. 

## Page 48

38 
Overall use case diagram 
Figure C.1 is reserved for the overall use case diagram. It supports the system 
responsibilities and interactions discussed in Chapter 5. 
Space reserved for draw.io diagram 
 
Overall use case diagram 
 
Insert the final export here 
Figure C.1: Overall use case diagram 

## Page 49

39 
Overall entity relationship diagram 
Figure C.2 is reserved for the overall entity relationship diagram. It supports the 
system responsibilities and interactions discussed in Chapter 5. 
Space reserved for draw.io diagram 
 
Overall entity relationship diagram 
 
Insert the final export here 
Figure C.2: Overall entity relationship diagram 

## Page 50

40 
Overall activity diagram 
Figure C.3 is reserved for the overall activity diagram. It supports the system 
responsibilities and interactions discussed in Chapter 5. 
Space reserved for draw.io diagram 
 
Overall activity diagram 
 
Insert the final export here 
Figure C.3: Overall activity diagram 

## Page 51

41 
Overall sequence diagram 
Figure C.4 is reserved for the overall sequence diagram. It supports the system 
responsibilities and interactions discussed in Chapter 5. 
Space reserved for draw.io diagram 
 
Overall sequence diagram 
 
Insert the final export here 
Figure C.4: Overall sequence diagram 

## Page 52

42 
Overall class diagram 
Figure C.5 is reserved for the overall class diagram. It supports the system 
responsibilities and interactions discussed in Chapter 5. 
Space reserved for draw.io diagram 
 
Overall class diagram 
 
Insert the final export here 
Figure C.5: Overall class diagram 

## Page 53

43 
Conversational Shopping Agent 
Jayalath J.H.P.H.K. ([REDACTED:student-id]). Figure C.6 is reserved for this component's use case 
diagram, supporting the responsibility allocation in Chapter 5. 
Space reserved for draw.io diagram 
 
Conversational Shopping Agent use case diagram 
 
Insert the final export here 
Figure C.6: Conversational Shopping Agent use case diagram 

## Page 54

44 
Conversational Shopping Agent 
Jayalath J.H.P.H.K. ([REDACTED:student-id]). Figure C.7 is reserved for this component's entity 
relationship diagram, supporting the responsibility allocation in Chapter 5. 
Space reserved for draw.io diagram 
 
Conversational Shopping Agent entity relationship diagram 
 
Insert the final export here 
Figure C.7: Conversational Shopping Agent entity relationship diagram 

## Page 55

45 
Conversational Shopping Agent 
Jayalath J.H.P.H.K. ([REDACTED:student-id]). Figure C.8 is reserved for this component's activity 
diagram, supporting the responsibility allocation in Chapter 5. 
Space reserved for draw.io diagram 
 
Conversational Shopping Agent activity diagram 
 
Insert the final export here 
Figure C.8: Conversational Shopping Agent activity diagram 

## Page 56

46 
Conversational Shopping Agent 
Jayalath J.H.P.H.K. ([REDACTED:student-id]). Figure C.9 is reserved for this component's sequence 
diagram, supporting the responsibility allocation in Chapter 5. 
Space reserved for draw.io diagram 
 
Conversational Shopping Agent sequence diagram 
 
Insert the final export here 
Figure C.9: Conversational Shopping Agent sequence diagram 

## Page 57

47 
Conversational Shopping Agent 
Jayalath J.H.P.H.K. ([REDACTED:student-id]). Figure C.10 is reserved for this component's class 
diagram, supporting the responsibility allocation in Chapter 5. 
Space reserved for draw.io diagram 
 
Conversational Shopping Agent class diagram 
 
Insert the final export here 
Figure C.10: Conversational Shopping Agent class diagram 

## Page 58

48 
Merchant and Cart 
Dahamsa WKMS ([REDACTED:student-id]). Figure C.11 is reserved for this component's use case 
diagram, supporting the responsibility allocation in Chapter 5. 
Space reserved for draw.io diagram 
 
Merchant and Cart use case diagram 
 
Insert the final export here 
Figure C.11: Merchant and Cart use case diagram 

## Page 59

49 
Merchant and Cart 
Dahamsa WKMS ([REDACTED:student-id]). Figure C.12 is reserved for this component's entity 
relationship diagram, supporting the responsibility allocation in Chapter 5. 
Space reserved for draw.io diagram 
 
Merchant and Cart entity relationship diagram 
 
Insert the final export here 
Figure C.12: Merchant and Cart entity relationship diagram 

## Page 60

50 
Merchant and Cart 
Dahamsa WKMS ([REDACTED:student-id]). Figure C.13 is reserved for this component's activity 
diagram, supporting the responsibility allocation in Chapter 5. 
Space reserved for draw.io diagram 
 
Merchant and Cart activity diagram 
 
Insert the final export here 
Figure C.13: Merchant and Cart activity diagram 

## Page 61

51 
Merchant and Cart 
Dahamsa WKMS ([REDACTED:student-id]). Figure C.14 is reserved for this component's sequence 
diagram, supporting the responsibility allocation in Chapter 5. 
Space reserved for draw.io diagram 
 
Merchant and Cart sequence diagram 
 
Insert the final export here 
Figure C.14: Merchant and Cart sequence diagram 

## Page 62

52 
Merchant and Cart 
Dahamsa WKMS ([REDACTED:student-id]). Figure C.15 is reserved for this component's class 
diagram, supporting the responsibility allocation in Chapter 5. 
Space reserved for draw.io diagram 
 
Merchant and Cart class diagram 
 
Insert the final export here 
Figure C.15: Merchant and Cart class diagram 

## Page 63

53 
Secure Wallet and AP2 Mandates 
Seneviratne MVTP ([REDACTED:student-id]). Figure C.16 is reserved for this component's use case 
diagram, supporting the responsibility allocation in Chapter 5. 
Space reserved for draw.io diagram 
 
Secure Wallet and AP2 Mandates use case diagram 
 
Insert the final export here 
Figure C.16: Secure Wallet and AP2 Mandates use case diagram 

## Page 64

54 
Secure Wallet and AP2 Mandates 
Seneviratne MVTP ([REDACTED:student-id]). Figure C.17 is reserved for this component's entity 
relationship diagram, supporting the responsibility allocation in Chapter 5. 
Space reserved for draw.io diagram 
 
Secure Wallet and AP2 Mandates entity relationship diagram 
 
Insert the final export here 
Figure C.17: Secure Wallet and AP2 Mandates entity relationship diagram 

## Page 65

55 
Secure Wallet and AP2 Mandates 
Seneviratne MVTP ([REDACTED:student-id]). Figure C.18 is reserved for this component's activity 
diagram, supporting the responsibility allocation in Chapter 5. 
Space reserved for draw.io diagram 
 
Secure Wallet and AP2 Mandates activity diagram 
 
Insert the final export here 
Figure C.18: Secure Wallet and AP2 Mandates activity diagram 

## Page 66

56 
Secure Wallet and AP2 Mandates 
Seneviratne MVTP ([REDACTED:student-id]). Figure C.19 is reserved for this component's sequence 
diagram, supporting the responsibility allocation in Chapter 5. 
Space reserved for draw.io diagram 
 
Secure Wallet and AP2 Mandates sequence diagram 
 
Insert the final export here 
Figure C.19: Secure Wallet and AP2 Mandates sequence diagram 

## Page 67

57 
Secure Wallet and AP2 Mandates 
Seneviratne MVTP ([REDACTED:student-id]). Figure C.20 is reserved for this component's class 
diagram, supporting the responsibility allocation in Chapter 5. 
Space reserved for draw.io diagram 
 
Secure Wallet and AP2 Mandates class diagram 
 
Insert the final export here 
Figure C.20: Secure Wallet and AP2 Mandates class diagram 

## Page 68

58 
Audit Transaction and Monitoring 
Udeshika P S ([REDACTED:student-id]). Figure C.21 is reserved for this component's use case 
diagram, supporting the responsibility allocation in Chapter 5. 
Space reserved for draw.io diagram 
 
Audit Transaction and Monitoring use case diagram 
 
Insert the final export here 
Figure C.21: Audit Transaction and Monitoring use case diagram 

## Page 69

59 
Audit Transaction and Monitoring 
Udeshika P S ([REDACTED:student-id]). Figure C.22 is reserved for this component's entity 
relationship diagram, supporting the responsibility allocation in Chapter 5. 
Space reserved for draw.io diagram 
 
Audit Transaction and Monitoring entity relationship diagram 
 
Insert the final export here 
Figure C.22: Audit Transaction and Monitoring entity relationship diagram 

## Page 70

60 
Audit Transaction and Monitoring 
Udeshika P S ([REDACTED:student-id]). Figure C.23 is reserved for this component's activity 
diagram, supporting the responsibility allocation in Chapter 5. 
Space reserved for draw.io diagram 
 
Audit Transaction and Monitoring activity diagram 
 
Insert the final export here 
Figure C.23: Audit Transaction and Monitoring activity diagram 

## Page 71

61 
Audit Transaction and Monitoring 
Udeshika P S ([REDACTED:student-id]). Figure C.24 is reserved for this component's sequence 
diagram, supporting the responsibility allocation in Chapter 5. 
Space reserved for draw.io diagram 
 
Audit Transaction and Monitoring sequence diagram 
 
Insert the final export here 
Figure C.24: Audit Transaction and Monitoring sequence diagram 

## Page 72

62 
Audit Transaction and Monitoring 
Udeshika P S ([REDACTED:student-id]). Figure C.25 is reserved for this component's class diagram, 
supporting the responsibility allocation in Chapter 5. 
Space reserved for draw.io diagram 
 
Audit Transaction and Monitoring class diagram 
 
Insert the final export here 
Figure C.25: Audit Transaction and Monitoring class diagram 

## Page 73

63 
Mock Bank and Payment 
Kamburawala K.K.D.S.V. ([REDACTED:student-id]). Figure C.26 is reserved for this component's 
use case diagram, supporting the responsibility allocation in Chapter 5. 
Space reserved for draw.io diagram 
 
Mock Bank and Payment use case diagram 
 
Insert the final export here 
Figure C.26: Mock Bank and Payment use case diagram 

## Page 74

64 
Mock Bank and Payment 
Kamburawala K.K.D.S.V. ([REDACTED:student-id]). Figure C.27 is reserved for this component's 
entity relationship diagram, supporting the responsibility allocation in Chapter 5. 
Space reserved for draw.io diagram 
 
Mock Bank and Payment entity relationship diagram 
 
Insert the final export here 
Figure C.27: Mock Bank and Payment entity relationship diagram 

## Page 75

65 
Mock Bank and Payment 
Kamburawala K.K.D.S.V. ([REDACTED:student-id]). Figure C.28 is reserved for this component's 
activity diagram, supporting the responsibility allocation in Chapter 5. 
Space reserved for draw.io diagram 
 
Mock Bank and Payment activity diagram 
 
Insert the final export here 
Figure C.28: Mock Bank and Payment activity diagram 

## Page 76

66 
Mock Bank and Payment 
Kamburawala K.K.D.S.V. ([REDACTED:student-id]). Figure C.29 is reserved for this component's 
sequence diagram, supporting the responsibility allocation in Chapter 5. 
Space reserved for draw.io diagram 
 
Mock Bank and Payment sequence diagram 
 
Insert the final export here 
Figure C.29: Mock Bank and Payment sequence diagram 

## Page 77

67 
Mock Bank and Payment 
Kamburawala K.K.D.S.V. ([REDACTED:student-id]). Figure C.30 is reserved for this component's 
class diagram, supporting the responsibility allocation in Chapter 5. 
Space reserved for draw.io diagram 
 
Mock Bank and Payment class diagram 
 
Insert the final export here 
Figure C.30: Mock Bank and Payment class diagram 

## Page 78

68 
Appendix D 
UI Prototype Screens 
D.1 Shopper workspace 
Figure D.1 shows the interface prototype. The workspace illustrates request capture, 
candidate selection and a checkout handoff. The selected offer is still awaiting trusted 
Wallet approval; the displayed summary is not a completed payment. Related 
requirements: FR-02, FR-03, FR-04, FR-07. 
 
Enlarged detail 
 
Figure D.1: Shopper workspace prototype and enlarged detail 


## Page 79

69 
D.2 Shopping activity and intent guardrails 
Figure D.2 shows the interface prototype. The activity view retains sample intent 
constraints and shows progress through the shopping journey. Its statuses and history 
are illustrative records rather than persisted application events. Related requirements: 
FR-02, FR-03. 
 
Enlarged detail 
 
Figure D.2: Shopping activity and intent guardrails prototype and enlarged 
detail 


## Page 80

70 
D.3 Merchant storefront and active cart 
Figure D.3 shows the interface prototype. The storefront presents catalogue 
candidates, stock states and an expiring cart. A reservation is distinct from a final 
order or stock reduction. Related requirements: FR-04, FR-05, FR-06. 
 
Enlarged detail 
 
Figure D.3: Merchant storefront and active cart prototype and enlarged detail 


## Page 81

71 
D.4 Merchant inventory and order administration 
Figure D.4 shows the interface prototype. The administration view illustrates 
inventory, reserved checkout and completed -order states. Changed -price controls are 
demonstration simulations, not evidence of an implemented inventory API. Related 
requirements: FR-05, FR-06, FR-13, FR-17. 
 
Enlarged detail 
 
Figure D.4: Merchant inventory and order administration prototype and 
enlarged detail 


## Page 82

72 
D.5 Wallet trusted purchase review 
Figure D.5 shows the interface prototype. The shopper reviews exact merchant and 
payment terms before approval. Approval simulations must ultimately connect to 
records and verification that preserve the finalized mandate timing. Related 
requirements: FR-07, FR-08, FR-09. 
 
Enlarged detail 
 
Figure D.5: Wallet trusted purchase review prototype and enlarged detail 


## Page 83

73 
D.6 Wallet mandate vault and verifier 
Figure D.6 shows the interface prototype. The evidence view illustrates linked 
mandates and verification states. Pre -approval merchant evidence must remain 
distinct from an approved CheckoutMandate; cryptographic verification is not 
established by a displayed status. Related requirements: FR-08, FR-09, FR-10. 
 
Enlarged detail 
 
Figure D.6: Wallet mandate vault and verifier prototype and enlarged detail 


## Page 84

74 
D.7 Mock Bank account and digital receipts 
Figure D.7 shows the interface prototype. The account view illustrates balances, 
limits, receipts and payment decisions using mock data. These displayed outcomes are 
not measured execution results. Related requirements: FR-11, FR-12. 
 
Enlarged detail 
 
Figure D.7: Mock Bank account and digital receipts prototype and enlarged 
detail 


## Page 85

75 
D.8 Mock Bank authorization and ledger 
Figure D.8 shows the interface prototype. The view illustrates account checks and 
replay defense. The implementation must distinguish a decision record from an 
approved ledger mutation and must never create a second debit for a matching replay. 
Related requirements: FR-11, FR-12, FR-16; NFR-05. 
 
Enlarged detail 
 
Figure D.8: Mock Bank authorization and ledger prototype and enlarged detail 


## Page 86

76 
D.9 Audit trace timeline 
Figure D.9 shows the interface prototype. The timeline illustrates a trace spanning 
shopping, approval, payment and order states. Actual audit events must carry explicit 
outcomes and must be validated by the Audit service. Related requirements: FR -14, 
FR-15. 
 
Enlarged detail 
 
Figure D.9: Audit trace timeline prototype and enlarged detail 


## Page 87

77 
D.10 Audit health and failure rejections 
Figure D.10 shows the interface prototype. The view illustrates service status and 
rejected attempts. Displayed service timings and healthy indicators are sample 
telemetry, not performance or availability measurements. Related requirements: FR -
14, FR-15, FR-16. 
 
Enlarged detail 
 
Figure D.10: Audit health and failure rejections prototype and enlarged detail 


## Page 88

78 
D.11 Shared administrative demo controls 
Figure D.11 shows the interface prototype. The scenario screen illustrates reset and 
failure presets for an authorized team role. Placement in Audit navigation does not 
give the Audit service ownership of all domain resets. Related requirements: FR -01, 
FR-17. 
 
Enlarged detail 
 
Figure D.11: Shared administrative demo controls prototype and enlarged detail 


## Page 89

79 
Appendix E 
Remaining Work and Evaluation Plan 
E.1 Work allocation and remaining milestones 
The final proposal assigns each member ownership of their component and an equal 
planned share of team effort [3]. Table E.1 records the remaining plan. The dates are 
the proposal baseline and should be checked against confirmed Faculty notices; they 
are not a completion record. 
Table E.1: Remaining development and reporting plan 
Period or 
milestone Intended work Evidence to retain 
After interim 
design review 
Confirm contracts, protocol 
versions and schema decisions; 
begin the integrated baseline. 
Reviewed contracts, issues 
and runnable component 
increments. 
October to 
December 2026 
Develop services and frontend; 
integrate approval, payment and 
audit; automate checks. 
Commits, reviews, fixtures, 
integration outputs and 
deployment records. 
21 December 
2026 
Proposal baseline codebase 
submission for code review. 
Submitted version and 
reviewer feedback. 
January to 
February 2027 
Exercise negative cases, 
performance, usability and 
recovery; address feedback. 
Reproducible results with 
environment and test 
versions. 
15 February 2027 Proposal baseline draft final-
report submission. 
Reviewed draft and 
remaining issues. 
20 February 2027 
Proposal baseline company 
feedback and supervisor 
records. 
Completed records and 
feedback. 
1 March 2027 Proposal baseline final report 
and presentation. 
Final artifacts and repeatable 
demonstration. 
E.2 Functional and failure scenarios 
Table E.2 defines proposed scenarios, not passed tests. Each execution should retain 
input fixtures, component responses, identifiers, relevant before -and-after state and 

## Page 90

80 
audit outcomes. Concurrent retries must also be tested when the persistent 
implementation exists. 
Table E.2: Proposed evaluation scenarios and expected results 
Scenario Input or action Expected result Trace 
T01 Approved 
purchase 
Valid checkout, 
explicit approval 
and sufficient 
funds. 
One approved 
decision/debit/ledger entry and 
receipt; one order completion. 
FR-07 to 
FR-14 
T02 Approval 
rejected 
Shopper rejects 
the exact terms. 
No payment execution or 
completed order; rejection is 
visible. 
FR-07, FR-
16 
T03 Changed 
checkout 
Alter price or 
other bound 
terms. 
Rejection or renewed 
approval; no use of stale 
authority. 
FR-05, FR-
08, FR-10 
T04 Expired 
evidence 
Use expired 
checkout or 
payment 
evidence. 
Structured rejection, no debit 
and an audit outcome. 
FR-10, FR-
16 
T05 Invalid 
signature 
Alter signed 
content or 
signature. 
Deterministic rejection 
without financial state change. 
FR-10, FR-
16 
T06 
Insufficient 
funds or limits 
Use valid 
evidence but an 
ineligible account. 
Recorded decline/rejection; no 
approved debit or ledger 
mutation. 
FR-11, FR-
12 
T07 Matching 
replay 
Submit the same 
key and request 
again, including 
concurrently. 
Stored outcome returned; no 
second ledger entry or order 
completion. 
FR-11; 
NFR-05 
T08 
Conflicting 
key reuse 
Reuse the key 
with changed 
request data. 
Conflict rejection without 
payment execution. 
FR-11, FR-
16 
T09 Repeated 
result delivery 
Deliver a valid 
success to 
Merchant again. 
Existing order returned; 
inventory unchanged by the 
replay. 
FR-13; 
NFR-05 

## Page 91

81 
Scenario Input or action Expected result Trace 
T10 
Unauthorized 
action 
Use a role without 
permission for a 
protected 
function. 
Access denied; protected state 
remains unchanged. 
FR-01, FR-
16 
T11 Audit 
validation 
Submit valid and 
incomplete 
events. 
Valid complete events append; 
invalid events reject; outcomes 
remain visible. 
FR-14, FR-
15 
T12 
Administrative 
scenario 
Use authorized 
and unauthorized 
reset/scenario 
requests. 
Only authorized team role can 
prepare documented mock 
state. 
FR-17 
E.3 Quality targets and recording results 
Performance evaluation will use the proposal target of 25 concurrent demo users and 
at least 95% of non -language-model requests within two seconds. Critical backend 
logic should reach at least 75% statement coverage. The fallback environment should 
be restored within ten minutes. These measurements require a runnable integrated 
system and must identify hardware, configuration, datasets, tool versions and 
observed failures. 
A separate usability review should ask whether shoppers can identify the merchant, 
amount, constraints and approval decision, use keyboard controls and understand 
rejection states. Security and reliability results should include negative and concurrent 
scenarios. Screenshots may illustrate a result, but service responses, assertions and 
state evidence must establish what happened. 
