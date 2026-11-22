# Chapter_1_Review.pdf

Source SHA-256: `7c6816bddd0cdd53fe2d268ec91beab6bd4cdde69c3932ed4bb509a930a027ee`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

1 
Chapter 1 
Introduction to AgentPay Nexus 
1.1 Introduction 
AgentOps, Group 30, is developing AgentPay Nexus as a Level 2 software project at 
the Faculty of Information Technology, University of Moratuwa, with WSO2 as the 
industry mentor organization. The proposed reference application takes a shopper 
from a purchase request to a simulated payment outcome. Before payment, the 
shopper must review the exact checkout through a trusted Wallet interface. The final 
proposal defines the scope, objectives and component ownership [2]. 
1.2 Background and motivation 
In the Shopper workspace prototype, a request for an in -stock wireless headset under 
$150 leads to a sample $128 offer from TechZone LK. Selecting this offer still leaves 
a separate decision: whether to authorize that exact purchase. AgentPay Nexus places 
this decision in the Secure Wallet, where the shopper reviews the merchant, item, 
quantity, amount, expiry and constraints before approving or rejecting it [2]. 
The Agentic Payment Protocol (AP2) links checkout and payment authorization 
through verifiable evidence. Agent2Agent (A2A) and the Model Context Protocol 
(MCP) address communication and tool access [1, 6, 8]. In AgentPay Nexus, the 
Shopping Agent may interpret a request and obtain product information, but Merchant 
code must check price and stock, and Bank code must check funds and limits. The 
proposal requires these decisions to remain deterministic, so a model response cannot 
override a failed check [2]. 
1.3 Problem and project scope 
Once the shopper approves a checkout, its terms must remain bound to the payment 
request. A changed price requires renewed Wallet review. Expired or altered 
evidence, or insufficient funds, must produce a rejection or decline that the shopper 
can understand. A retry needs different handling: the Bank must avoid another debit 
or ledger entry, while the Merchant must avoid completing the order again. The 
design links the original shopping request, checkout and payment result through 

## Page 2

2 
identifiers and audit events so that the team can trace where a purchase was accepted 
or stopped [2]. 
The baseline scope covers product discovery, current price and stock validation, 
checkout creation, explicit Wallet approval, signed evidence, mock authorization, 
receipts, order completion and searchable audit records. All identities, products, 
payment credentials and funds are simulated. Live banking, real money movement 
and production payment certification are excluded. Purchases without the user present 
remain a stretch goal after the human-present baseline has been accepted. 
1.4 Aim and objectives 
The aim is to develop a secure agent assisted payment reference system using the 
Agentic Payment Protocol, web services and deterministic validation to preserve user 
control and traceable authorization from shopping intent to receipt [2]. 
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
The proposed flow starts with the Shopping Agent obtaining product information 
from Merchant and handing the selected checkout to Wallet for review. Wallet 
provides the approval screen and prepares payment evidence for the approved 
checkout. The Mock Bank owns account and payment checks; Merchant must 
validate the returned result before completing the order. Every component submits its 
outcome to Audit. The selected stack uses React and TypeScript for the frontend, 

## Page 3

3 
Python services and PostgreSQL for storage. Choreo remains the proposed primary 
deployment environment, with Docker Compose as the fallback [2]. 
At this interim stage, the available artefacts are the requirements, the corrected UML 
models and eleven HTML interface prototypes. The screens cover shopping and 
checkout, Wallet review, Bank decisions, audit traces and demonstration controls. 
They contain sample balances, receipts and verification states, with local interactions 
such as simulated approval or a changed checkout price. These screens allow the 
proposed journey to be reviewed, but they do not demonstrate persistent transactions 
or connected backend services. Database implementation, service integration and 
measured testing remain unfinished. 
1.6 Report structure 
Chapter 2 reviews related approaches, and Chapter 3 explains the selected 
technologies and development method. Chapter 4 follows the proposed purchase 
journey. Chapter 5 relates the requirements to component responsibilities and the 
individual design models. Chapter 6 examines the interface prototypes and their 
implementation limits. Chapter 7 discusses progress and the remaining work. 
Appendices A to E contain individual contribution statements, requirements and user 
stories, diagram spaces, interface figures and the evaluation plan. 
1.7 Summary 
AgentPay Nexus addresses approval and traceability in a simulated purchase 
involving several services. The interim requirements, models and prototypes describe 
the intended behavior, while integrated execution remains to be developed. Chapter 2 
reviews the payment and communication approaches used to inform these decisions. 
