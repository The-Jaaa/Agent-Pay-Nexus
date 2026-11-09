# AgentOps - Complete UML Diagrams Explanation.pdf

Source SHA-256: `0af642f0a8671c955c4592744610df3afa14211f97ed6af1416edfdff8c36d2f`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

AGENTOPS  /  GROUP 30
AgentPay - Nexus
Complete UML Diagrams
Explanation
Proposal-grounded analysis of six final UML diagrams
DOCUMENT SCOPE
Activity • Class • Sequence • PaymentTransaction • Order • Checkout Mandate
Prepared for university Software Engineering submission


## Page 2

AGENTOPS / AGENTPAY - NEXUS
PAGE 2
Software Engineering UML documentation
AgentOps | Group 30
1. Document Purpose
This report explains the final UML documentation for AgentPay - Nexus, the AgentOps Group 30
project.
The project is a reference system for agent-assisted purchasing and payment. It connects conversational product
discovery, merchant-controlled checkout evidence, trusted wallet approval, AP2-style mandate verification,
simulated bank authorization and end-to-end auditing. The proposal is the primary source of truth; the diagrams
provide complementary behavioural, structural, interaction and lifecycle views.
The report includes the final Activity Diagram, Class Diagram, Sequence Diagram and three state machines:
PaymentTransaction, Order and CheckoutMandate. Each diagram appears before its detailed explanation. Enlarged
detail panels are supplied for the two vertically dense diagrams so labels remain readable in A4 format.
Terminology used throughout
“Checkout Mandate” is the proposal term. “CheckoutMandate” is the consistent UML entity name for that
concept.
1.1 Scope and modelling discipline
•  Only proposal-supported actors, services, entities, states, transitions and failure paths are explained.
 
•  The system uses simulated identities, products, funds and banking responses; it is not a live banking deployment.
 
•  Each UML type retains its proper purpose: activity for workflow, class for structure, sequence for interaction and
 state machines for object lifecycles.
•  The explanations avoid inventing unsupported retries, callbacks, revocation or post-binding mandate states.
 

## Page 3

AGENTOPS / AGENTPAY - NEXUS
PAGE 3
Software Engineering UML documentation
AgentOps | Group 30
2. Table of Contents
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 2
1. Document Purpose
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 2
1.1 Scope and modelling discipline
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 3
2. Table of Contents
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 5
3. Activity Diagram — Final Overview
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 6
3. Activity Diagram — Detail 1 of 3
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 7
3. Activity Diagram — Detail 2 of 3
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 8
3. Activity Diagram — Detail 3 of 3
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 9
3. Activity Diagram
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 9
3.1 Main success path
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 9
3.2 Decisions and alternative flows
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 9
3.3 UML interpretation
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 11
4. Class Diagram — Final
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 12
4. Class Diagram
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 12
4.1 Service classes
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 12
4.2 Core entities
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 12
4.3 Relationships and multiplicities
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 14
5. Sequence Diagram — Final Overview
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 15
5. Sequence Diagram — Detail 1 of 3
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 16
5. Sequence Diagram — Detail 2 of 3
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 17
5. Sequence Diagram — Detail 3 of 3
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 18
5. Sequence Diagram
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 18
5.1 Interaction story
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 18
5.2 Alternative fragments
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 18
5.3 Responsibilities visible in time
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 19
6. PaymentTransaction State Machine — Final


## Page 4

AGENTOPS / AGENTPAY - NEXUS
PAGE 4
Software Engineering UML documentation
AgentOps | Group 30
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 20
6. PaymentTransaction State Machine
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 20
6.1 Successful lifecycle
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 20
6.2 Terminal alternatives
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 20
6.3 Choice semantics
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 21
7. Order State Diagram — Final
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 22
7. Order State Diagram
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 22
7.1 Terminal meaning
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 22
7.2 Relationship to payment
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 23
8. CheckoutMandate State Diagram — Final
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 24
8. CheckoutMandate State Diagram
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 24
8.1 Transitions
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 24
8.2 Terminal scope
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 25
9. Relationships Between Diagrams
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 25
9.1 Behaviour to structure
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 25
9.2 Behaviour to interaction
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 25
9.3 Interaction to state
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 26
10. End-to-End Success Scenario
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 27
11. Alternative and Failure Scenarios
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 27
11.1 Why Rejected, Declined and Pending differ
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 27
11.2 Recovery boundaries
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 28
12. Validation and Security Logic
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 28
12.1 Trust boundaries
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 28
12.2 Failure-safe behaviour
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 29
13. Audit and Traceability
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 29
13.1 Trace model
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 29
13.2 Cross-cutting representation
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 30
14. Summary
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 30
14.1 Final consistency checklist


## Page 5

AGENTOPS / AGENTPAY - NEXUS
PAGE 5
Software Engineering UML documentation
AgentOps | Group 30
3. Activity Diagram — Final Overview
 Figure 1. Final proposal-based UML Activity Diagram.


## Page 6

AGENTOPS / AGENTPAY - NEXUS
PAGE 6
Software Engineering UML documentation
AgentOps | Group 30
3. Activity Diagram — Detail 1 of 3
 Figure 1.1. Enlarged activity-flow detail; the complete diagram appears in Figure 1.


## Page 7

AGENTOPS / AGENTPAY - NEXUS
PAGE 7
Software Engineering UML documentation
AgentOps | Group 30
3. Activity Diagram — Detail 2 of 3
 Figure 1.2. Enlarged activity-flow detail; the complete diagram appears in Figure 1.


## Page 8

AGENTOPS / AGENTPAY - NEXUS
PAGE 8
Software Engineering UML documentation
AgentOps | Group 30
3. Activity Diagram — Detail 3 of 3
 Figure 1.3. Enlarged activity-flow detail; the complete diagram appears in Figure 1.


## Page 9

AGENTOPS / AGENTPAY - NEXUS
PAGE 9
Software Engineering UML documentation
AgentOps | Group 30
3. Activity Diagram
The activity model expresses the end-to-end proposal workflow, from identity validation and
shopping intent through mandate verification, payment outcome, order handling and user-visible
status.
The diagram is organised into six responsibility lanes: User; Shopping Agent; Merchant & Cart; Secure Wallet & AP2;
Mock Bank & Payment; and Audit & Monitoring. Actions sit in the lane that owns the behaviour. Control moves
horizontally only when responsibility changes and vertically through the normal purchase path.
3.1 Main success path
•  The user signs in with a mock identity and submits a natural-language shopping request.
 
•  The Shopping Agent validates access, captures intent and constraints, and creates an intent mandate.
 
•  The merchant searches the catalogue; the user selects an item and quantity; the merchant validates price and
 inventory.
•  The merchant creates and signs the Checkout Mandate, represented in the model by the CheckoutMandate
 entity.
•  The wallet verifies mandate integrity, signature, expiry, identity and binding before showing the exact terms.
 
•  After explicit approval, the wallet creates and signs a Payment Mandate.
 
•  The bank simulation validates the payment evidence, checks the account, balance and limits, then records an
 approved decision, ledger entry and receipt.
•  The merchant validates the result, completes the order and updates inventory; audit information is correlated
 and the final status is shown to the user.
3.2 Decisions and alternative flows
Decision
Meaning
Identity and role
[Authorized] continues; [Unauthorized] shows an access error and terminates that attempt.
Product availability
[Available] permits selection; [Unavailable] informs the user, who may revise or cancel.
Price and inventory
[Valid] permits Checkout Mandate creation; [Invalid] exposes the changed terms and allows revision
or cancellation.
Checkout Mandate verification
[Valid] permits exact-term review; [Invalid] records and displays a mandate rejection.
User approval
[Approved] creates the Payment Mandate; [Rejected] records the user decision without attempting
payment.
Payment Mandate verification
[Valid] reaches account checks; [Invalid] produces a structured rejection.
Funds and limits
[Sufficient] permits approval; [Insufficient] records a declined decision.
Payment result
[Approved] completes the order; [Declined] leaves the order incomplete and returns an actionable
outcome.
3.3 UML interpretation
The filled circle marks entry into the activity and the bullseye marks completion. Rounded rectangles are actions.
Diamonds with one incoming and multiple guarded outgoing flows are decisions; blank diamonds with multiple


## Page 10

AGENTOPS / AGENTPAY - NEXUS
PAGE 10
Software Engineering UML documentation
AgentOps | Group 30
incoming alternatives and one outgoing flow are merges. No fork or join is used because the proposal does not
specify true concurrent control flows. Audit is represented as a cross-cutting responsibility without converting every
business action into a sequential audit step.
Why this diagram matters
It provides the broadest behavioural view: who acts, where validation occurs, which paths can stop safely, and
how purchase approval is kept separate from payment execution.


## Page 11

AGENTOPS / AGENTPAY - NEXUS
PAGE 11
Software Engineering UML documentation
AgentOps | Group 30
4. Class Diagram — Final
 Figure 2. Final AgentPay - Nexus UML Class Diagram.


## Page 12

AGENTOPS / AGENTPAY - NEXUS
PAGE 12
Software Engineering UML documentation
AgentOps | Group 30
4. Class Diagram
The class model defines the stable domain concepts and service responsibilities that support the
proposal workflow.
The model separates orchestration services from domain entities. Service classes perform catalogue, wallet, payment
and audit operations; entities retain data and lifecycle behaviour. CheckoutMandate is the UML entity name for the
proposal's Checkout Mandate concept.
4.1 Service classes
Class
Responsibility
ShoppingAgent
Interprets the request, maintains the shopping session and coordinates the user-facing purchase
journey.
MerchantService
Searches products, validates current price and stock, creates checkout evidence and completes an
order after valid payment.
WalletService
Presents exact terms, obtains approval, creates the PaymentMandate and verifies mandate evidence.
MockBankService
Simulates verification, idempotency detection, balance/limit checks and authorization outcomes.
AuditService
Collects events and exposes search, timeline and service-health information without performing
business processing.
4.2 Core entities
Entity
Meaning
User
Mock identity and role used to initiate and approve a purchase.
ShoppingSession
Context for one conversational shopping interaction.
Product
Catalogue item with merchant, price and inventory information.
Checkout
Selected items and exact commercial terms prepared for review.
Mandate
Abstract evidence base with signature, expiry and binding validation.
CheckoutMandate
Merchant-signed Checkout Mandate evidence binding the selected terms.
PaymentMandate
Wallet-signed authorization evidence created after explicit user approval.
Account
Simulated balance, status and transaction-limit context.
PaymentTransaction
Authorization attempt and its decision, ledger and receipt lifecycle.
Order
Merchant-side result that completes only after an approved payment result.
AuditEvent
Traceable record of an important verification or transaction event.
4.3 Relationships and multiplicities
A user may participate in shopping sessions; a session coordinates catalogue interaction and leads to a checkout. A
checkout references selected products and is evidenced by one Checkout Mandate. Mandate is an abstract superclass
specialised by CheckoutMandate and PaymentMandate, avoiding duplicated signature, expiry and binding behaviour.
A payment transaction consumes payment evidence, checks an account through the bank simulation and produces


## Page 13

AGENTOPS / AGENTPAY - NEXUS
PAGE 13
Software Engineering UML documentation
AgentOps | Group 30
one outcome for order handling. Audit events retain trace identifiers that connect evidence checks, payment
decisions and order completion.
Composition is appropriate only where a part has no meaningful lifecycle outside its owner; ordinary associations are
used when concepts can be independently referenced. Generalisation is used only for the two mandate
specialisations. Multiplicity labels express allowed cardinalities rather than execution order.
Terminology decision
The proposal uses Checkout Mandate. The structural model consistently uses CheckoutMandate as the
corresponding UML entity name.


## Page 14

AGENTOPS / AGENTPAY - NEXUS
PAGE 14
Software Engineering UML documentation
AgentOps | Group 30
5. Sequence Diagram — Final Overview
 Figure 3. Final AgentPay - Nexus UML Sequence Diagram.


## Page 15

AGENTOPS / AGENTPAY - NEXUS
PAGE 15
Software Engineering UML documentation
AgentOps | Group 30
5. Sequence Diagram — Detail 1 of 3
 Figure 3.1. Enlarged interaction detail; the complete diagram appears in Figure 3.


## Page 16

AGENTOPS / AGENTPAY - NEXUS
PAGE 16
Software Engineering UML documentation
AgentOps | Group 30
5. Sequence Diagram — Detail 2 of 3
 Figure 3.2. Enlarged interaction detail; the complete diagram appears in Figure 3.


## Page 17

AGENTOPS / AGENTPAY - NEXUS
PAGE 17
Software Engineering UML documentation
AgentOps | Group 30
5. Sequence Diagram — Detail 3 of 3
 Figure 3.3. Enlarged interaction detail; the complete diagram appears in Figure 3.


## Page 18

AGENTOPS / AGENTPAY - NEXUS
PAGE 18
Software Engineering UML documentation
AgentOps | Group 30
5. Sequence Diagram
The interaction model explains how the principal participants collaborate during one purchase
attempt and how mutually exclusive outcomes return to the user.
The lifelines are the User, ShoppingAgent, MerchantService, WalletService, MockBankService and AuditService. Time
progresses downward. Solid messages request work; dashed messages return results. Nested alternative fragments
show outcomes that cannot occur simultaneously.
5.1 Interaction story
#
Phase
Explanation
1
Start and interpret
The user starts a shopping session. ShoppingAgent interprets the natural-language request and
converts it into catalogue criteria.
2
Discover and choose
MerchantService returns matching products. ShoppingAgent presents options, and the user selects a
product and quantity.
3
Create evidence
MerchantService creates a checkout, validates price and stock, signs the checkout evidence and
records CHECKOUT_CREATED.
4
Review terms
WalletService reviews the checkout and verifies schema, signature, expiry, identity and binding. If
valid, it displays the exact terms.
5
Approve
The user approves; WalletService creates the PaymentMandate and records USER_APPROVED.
6
Authorize
MockBankService verifies the mandate, detects duplicate idempotency keys, checks account balance
and limits, and returns approved, declined or pending.
7
Complete or stop
On approval, the merchant completes the order and returns confirmation. On declined/pending or
invalid checkout evidence, an actionable failure is shown instead.
5.2 Alternative fragments
•  [checkout mandate valid] opens the approval and payment path; [checkout mandate invalid, altered, or expired]
 returns a mandate rejection.
•  [payment approved] records a ledger entry and receipt, completes the order and shows confirmation.
 
•  [payment declined or pending] records the rejection-style outcome and returns a reason and retryability
 information; it does not complete the order.
5.3 Responsibilities visible in time
The merchant owns commercial truth and order completion, the wallet owns trusted review and user-authorized
payment evidence, and the bank simulation owns account-side authorization. AuditService receives events but does
not decide business outcomes. This division prevents the ShoppingAgent from directly authorizing payment or
mutating the payment ledger.
Sequence-to-state connection
Only messages that change a domain object’s stable status become state transitions. Routine calls such as
searching the catalogue remain interactions, not states.


## Page 19

AGENTOPS / AGENTPAY - NEXUS
PAGE 19
Software Engineering UML documentation
AgentOps | Group 30
6. PaymentTransaction State Machine — Final
 Figure 4. PaymentTransaction lifecycle. Side outcomes terminate the current transaction attempt.


## Page 20

AGENTOPS / AGENTPAY - NEXUS
PAGE 20
Software Engineering UML documentation
AgentOps | Group 30
6. PaymentTransaction State Machine
This state machine models one PaymentTransaction over one authorization attempt.
State
Interpretation
Created
The transaction record exists with payment evidence and an idempotency key.
Verifying Mandate
Signature, expiry, identity and checkout binding are being evaluated.
Ready for Authorization
The payment evidence is valid and authorization may begin.
Processing
Account status, balance and transaction limits are being evaluated.
Authorized
The bank simulation approved the transaction and a decision can be finalized.
Completed
Ledger entry and receipt are recorded; this is the successful terminal state.
Rejected
Mandate evidence is invalid, altered, expired, unauthorized or unbound.
Declined
Evidence is valid but account status, funds or limits prevent authorization.
Pending
No conclusive decision is available for the current transaction attempt.
6.1 Successful lifecycle
The initial pseudostate enters Created. submitForAuthorization() moves the object to Verifying Mandate. A valid
verification guard leads to Ready for Authorization; authorize() enters Processing. If the account is active, balance is
sufficient and limits are satisfied, the choice leads to Authorized. Ledger and receipt finalization then moves the
transaction to Completed and the UML final pseudostate.
6.2 Terminal alternatives
•  Rejected is reached before account authorization when mandate evidence fails validation.
 
•  Declined is reached after valid evidence when account, funds or limit checks fail.
 
•  Pending represents an unavailable decision and terminates the current modeled attempt.
 
•  No retry transition is drawn because the proposal does not define one.
 
6.3 Choice semantics
The diamonds are UML choice pseudostates, not activities. Each branch is guarded and only one outcome is selected.
Rejected, Declined and Pending remain distinct because they answer different questions: whether the evidence is
acceptable, whether authorization is permitted, and whether a decision is currently available.


## Page 21

AGENTOPS / AGENTPAY - NEXUS
PAGE 21
Software Engineering UML documentation
AgentOps | Group 30
7. Order State Diagram — Final
 Figure 5. Order lifecycle for the current payment attempt.


## Page 22

AGENTOPS / AGENTPAY - NEXUS
PAGE 22
Software Engineering UML documentation
AgentOps | Group 30
7. Order State Diagram
The Order diagram models the merchant-side result of one payment attempt, not the full
shopping conversation.
The lifecycle begins in Awaiting Payment Result. A choice interprets the validated payment outcome. The order is not
completed merely because a user approved payment; it completes only after an approved and valid result is returned
to the merchant.
State
Meaning
Awaiting Payment Result
The order context exists but has no accepted final payment outcome.
Completed
[approved] / complete(payment) records successful completion; inventory update belongs to the
merchant workflow.
Rejected
[declined / invalid] / reject(reason) preserves the negative outcome and prevents completion.
Pending
[pending] ends the current modeled payment attempt without representing a successful order.
7.1 Terminal meaning
Completed, Rejected and Pending are terminal outcomes for the scope of this diagram. Pending is deliberately
terminal here because the proposal does not define a later callback, polling transition or retry that resolves the same
modeled order attempt. Terminal does not mean that the wider system can never start another attempt; it means
this lifecycle contains no supported outgoing transition.
7.2 Relationship to payment
PaymentTransaction describes authorization evidence and account-side outcomes. Order describes the merchant’s
reaction to the validated result. The models therefore overlap in meaning but not ownership: payment can be
Completed before the merchant marks the Order Completed, and an invalid/declined result can reject the order
without creating a successful completion transition.
Important boundary
User approval is permission to attempt payment. It is not itself payment approval and must not move the Order
directly to Completed.


## Page 23

AGENTOPS / AGENTPAY - NEXUS
PAGE 23
Software Engineering UML documentation
AgentOps | Group 30
8. CheckoutMandate State Diagram — Final
 Figure 6. Checkout Mandate lifecycle: approval and validation bind the checkout evidence for payment.


## Page 24

AGENTOPS / AGENTPAY - NEXUS
PAGE 24
Software Engineering UML documentation
AgentOps | Group 30
8. CheckoutMandate State Diagram
This diagram models the merchant-signed Checkout Mandate evidence that is reviewed before a
Payment Mandate is created.
The proposal calls this evidence the Checkout Mandate. The UML class and state-machine entity name is
CheckoutMandate.
State
Meaning
Awaiting Approval
The merchant has created and signed the evidence; the wallet can present and verify the exact
checkout terms.
Bound for Payment
The user approved the exact valid terms and the checkout evidence is bound into the payment path.
Rejected
The user rejected the terms or verification found the evidence invalid.
8.1 Transitions
•  create() / signByMerchant() enters Awaiting Approval.
 
•  reviewAndVerify() evaluates the proposal-supported integrity and approval conditions.
 
•  [approved & valid] / bind() reaches Bound for Payment.
 
•  [rejected or invalid] / reject() reaches Rejected.
 
8.2 Terminal scope
Bound for Payment is the validated terminal state for this diagram. The proposal explains creation, signing, review,
verification and binding, but does not define a later Checkout Mandate status such as consumed, revoked or
expired-after-binding. Those states are therefore not invented. Rejected is also terminal because no recovery
transition is specified for the same mandate instance.
Separation from PaymentMandate
The Checkout Mandate proves the checkout terms. The PaymentMandate records the user-authorized payment
instruction. Binding the former prepares the payment path but does not itself authorize the bank transaction.


## Page 25

AGENTOPS / AGENTPAY - NEXUS
PAGE 25
Software Engineering UML documentation
AgentOps | Group 30
9. Relationships Between Diagrams
Each UML type answers a different question while describing the same proposal-consistent
system.
View
Question answered
Activity
What work happens, in what order, and under whose responsibility?
Class
What stable services and domain concepts exist, and how are they related?
Sequence
Which participants exchange messages during one purchase attempt?
State machines
How do PaymentTransaction, Order and Checkout Mandate change status over time?
9.1 Behaviour to structure
Activity actions map to operations on service or entity classes. Search Product Catalogue maps to
MerchantService.searchCatalogue(); mandate review maps to WalletService.verifyMandate(); account checks and
authorization map to MockBankService; completion maps to Order.complete(payment); and trace collection maps to
AuditService.collectEvent(). The class diagram supplies the owners of behaviour that the activity diagram shows in
motion.
9.2 Behaviour to interaction
The sequence diagram expands the main activity path into calls and returns. For example, the activity action Create &
Sign Checkout Mandate is represented by MerchantService creating a checkout, validating price and stock and signing
merchant evidence before returning it. Alternative fragments correspond to high-level decision branches without
copying every merge node.
9.3 Interaction to state
createPaymentMandate and authorizePayment initiate the PaymentTransaction lifecycle. Bank responses determine
Authorized, Declined or Pending. completeOrder(paymentResult) changes the Order only after a validated approved
result. reviewAndVerify() causes the Checkout Mandate to become either Bound for Payment or Rejected. Routine
messages that do not establish a stable condition remain outside state machines.
One system story
The diagrams are complementary, not duplicate. Their terminology, responsibilities and outcome semantics line
up around the same purchase attempt.


## Page 26

AGENTOPS / AGENTPAY - NEXUS
PAGE 26
Software Engineering UML documentation
AgentOps | Group 30
10. End-to-End Success Scenario
A narrative walkthrough of the primary path represented across all six diagrams.
Stage 1
A user enters AgentPay - Nexus with a mock identity. The Shopping Agent checks that the identity and role are
acceptable, then receives a natural-language request describing the desired product and constraints. A
ShoppingSession holds the context while the ShoppingAgent interprets the request and asks MerchantService for
matching products.
Stage 2
MerchantService returns current catalogue options with merchant, price and availability information. The Shopping
Agent presents those options, and the user selects an item and quantity. Before forming evidence, MerchantService
validates current price and stock. This prevents the system from approving stale commercial terms.
Stage 3
The merchant creates a Checkout and signs the associated CheckoutMandate, which represents the Checkout
Mandate named in the proposal. The mandate binds the chosen item, quantity, merchant, amount, expiry and
related constraints. An audit event records creation with a trace identifier.
Stage 4
WalletService receives the checkout evidence. It verifies structure, merchant signature, expiry, identity and checkout
binding. Because the evidence is valid, the wallet displays the exact terms in a trusted approval surface. The user
explicitly approves those terms.
Stage 5
The wallet records approval and creates a PaymentMandate bound to the approved checkout. PaymentTransaction is
created, verifies the mandate and becomes Ready for Authorization. MockBankService detects duplicate requests
using the idempotency key, then checks account status, balance and transaction limits.
Stage 6
The checks succeed. PaymentTransaction becomes Authorized, the decision is recorded, and ledger and receipt
information are produced. The transaction becomes Completed. MerchantService receives the approved result,
validates it, completes the Order and updates inventory. Order therefore becomes Completed only after payment
success, not merely after user approval.
Stage 7
AuditService correlates mandate checks, authorization decisions and order completion into a traceable timeline.
Finally, the user sees the order identifier and receipt. The activity ends with a clear completed status while each
domain object finishes in its own appropriate terminal state.


## Page 27

AGENTOPS / AGENTPAY - NEXUS
PAGE 27
Software Engineering UML documentation
AgentOps | Group 30
11. Alternative and Failure Scenarios
The proposal protects the payment journey by rejecting unsafe evidence and keeping non-success
outcomes distinct.
Scenario
Modeled response
Unauthorized identity
Access validation fails; an error is displayed and no purchase evidence is created.
Product unavailable
The user is informed and may revise the request or cancel the attempt.
Price/stock changed
The stale selection is not signed; the user may revise or stop.
User rejects terms
Approval is recorded as rejected; no PaymentMandate or bank authorization follows.
Invalid Checkout Mandate
The wallet rejects altered, expired, incorrectly signed or unbound checkout evidence.
Invalid Payment Mandate
PaymentTransaction ends Rejected before account authorization.
Insufficient funds or limits
The transaction ends Declined and the order is not completed.
Duplicate request
Idempotency detection prevents unintended repeated execution and permits a consistent existing
result.
Decision unavailable
The transaction and current order attempt end Pending; no unsupported automatic retry is shown.
11.1 Why Rejected, Declined and Pending differ
Rejected normally means evidence or approval conditions are unacceptable. Declined means structurally valid
payment evidence reached authorization but account-side policy or funds prevented approval. Pending means the
current attempt has no final bank decision. Keeping them distinct improves user messages, audit interpretation and
lifecycle correctness.
11.2 Recovery boundaries
The activity flow permits the user to revise a shopping request after catalogue or pricing problems because the
proposal explicitly supports that interaction. The state diagrams do not add retry loops for PaymentTransaction,
Order or Checkout Mandate because the proposal does not specify state-preserving recovery for those same
instances.


## Page 28

AGENTOPS / AGENTPAY - NEXUS
PAGE 28
Software Engineering UML documentation
AgentOps | Group 30
12. Validation and Security Logic
Security is expressed as evidence validation, explicit approval, controlled authorization and
auditable outcomes rather than as decorative notation.
Control
Purpose
Identity and role
Confirms that the mock actor is permitted to enter the requested flow.
Exact terms
Displays item, price, merchant, expiry and constraints before approval.
Signature
Detects evidence that was not signed by the expected merchant or wallet.
Expiry
Rejects evidence outside its approved time window.
Binding
Confirms that the mandate belongs to the intended checkout and payment context.
Price and stock
Prevents payment evidence from being produced for stale commercial conditions.
Account/balance/limits
Applies the simulated bank’s authorization rules.
Idempotency
Prevents duplicate payment execution for a repeated logical request.
Trace correlation
Connects checks, decisions, receipts and order outcomes for review.
12.1 Trust boundaries
ShoppingAgent may coordinate but does not authorize payment. MerchantService owns catalogue truth and signs
checkout evidence. WalletService owns trusted display and the user-approved PaymentMandate. MockBankService
owns account-side authorization. These boundaries are reflected in swimlanes, message directions, class methods
and state transition triggers.
12.2 Failure-safe behaviour
Invalid, expired, altered or unbound evidence is rejected before funds are evaluated. A decline or pending result
never takes the Order to Completed. Inventory updates occur only after a valid approved payment result. These
constraints prevent optimistic completion and keep the diagrams consistent with the proposal’s failure-safe goals.


## Page 29

AGENTOPS / AGENTPAY - NEXUS
PAGE 29
Software Engineering UML documentation
AgentOps | Group 30
13. Audit and Traceability
Audit information provides evidence about the journey without becoming the owner of business
decisions.
AuditService collects significant events such as CHECKOUT_CREATED, USER_APPROVED, PAYMENT_APPROVED,
PAYMENT_REJECTED, MANDATE_REJECTED and ORDER_COMPLETED. AuditEvent stores identifiers, timestamps,
event type and useful metadata so a transaction timeline can be reconstructed across service boundaries.
13.1 Trace model
Trace element
Use
Trace ID
Correlates one purchase/payment journey across participating services.
Mandate identifiers
Relate checkout and payment evidence to their verification outcomes.
Idempotency key
Relates duplicate authorization requests to one logical attempt.
Decision and receipt
Preserve the result that controls order completion.
Timeline
Orders important events for operational review and demonstration.
13.2 Cross-cutting representation
The activity diagram groups trace correlation near the end rather than drawing an audit detour after every action.
The sequence diagram sends selected events to AuditService at meaningful milestones. The class diagram keeps
AuditService and AuditEvent focused on collection and retrieval. State diagrams omit audit operations unless an
event directly causes a state change. This avoids over-modeling while retaining traceability.
Audit principle
Observability records what happened; it does not decide whether a mandate is valid, a payment is approved or
an order is completed.


## Page 30

AGENTOPS / AGENTPAY - NEXUS
PAGE 30
Software Engineering UML documentation
AgentOps | Group 30
14. Summary
Together, the six diagrams present a coherent, proposal-based specification of AgentPay - Nexus.
The Activity Diagram gives the complete business flow and guarded alternatives. The Class Diagram defines the
services and entities that own those responsibilities. The Sequence Diagram shows the messages exchanged during a
purchase attempt. The three State Diagrams clarify the lifecycles of PaymentTransaction, Order and
CheckoutMandate.
The shared story is consistent: the merchant establishes current checkout terms; the wallet verifies and displays
those terms; the user explicitly approves; payment evidence is created and verified; the bank simulation evaluates
account conditions; only an approved result permits order completion; and important outcomes are traceable.
Negative paths stop safely without inventing unsupported retries or later states.
14.1 Final consistency checklist
Confirmed
 
Checkout Mandate terminology is consistently represented by CheckoutMandate.
 
Service and entity names are consistent across behavioural and structural views.
 
User approval is separated from payment authorization.
 
Order completion requires a valid approved payment result.
 
Rejected, Declined and Pending outcomes remain semantically distinct.
 
Pending is terminal for the current modeled Order payment attempt.
 
Bound for Payment is terminal for the validated Checkout Mandate lifecycle.
 
No retry, revocation, consumption or callback lifecycle was invented.
 
Audit remains observational and does not own business processing.
Submission conclusion
The UML set is ready to accompany the AgentOps / AgentPay - Nexus proposal as a clear university Software
Engineering specification.

