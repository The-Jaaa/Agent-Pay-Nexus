# AgentPay_Nexus_UML_Activity_Diagram_Full_Description.pdf

Source SHA-256: `451c68e14b6181239660b60cd95e0a14ac142e01465e57ad91c99d6f94371243`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

AGENTOPS | GROUP 30
AgentPay - Nexus
UML Activity Diagram
Full Narrative Description
DOCUMENT PURPOSE
This document explains the complete proposal-based UML Activity Diagram as a 
continuous story. It describes the responsibility of every swimlane, the main purchase 
journey, all modeled decision paths, failure outcomes, audit behavior, and the UML 
notation used in the diagram.
Source of truth
The software has not yet been implemented. Therefore, the activity flow is based strictly on the 
AgentOps draft proposal and represents the intended system behavior rather than verified source-
code behavior.
Project AgentPay - Nexus
Group AgentOps - Group 30
Diagram Proposal-Based UML Activity Diagram
Editable Lucidchart diagram
https://lucid.app/lucidchart/70b9e831-da52-4265-babf-cfec9bd05142/edit
AgentOps - Group 30 | AgentPay - Nexus Page 1 of 8

## Page 2

UML ACTIVITY DIAGRAM
System Story at a Glance
The diagram follows a human-present purchase journey. A user communicates a shopping request 
through a conversational agent. The merchant discovers and validates a product, the secure wallet 
presents the exact transaction for approval, and the mock bank authorizes or declines payment. 
Intent, Cart, and Payment Mandates form a verifiable evidence chain, while audit information 
makes important decisions and transaction states traceable.
Swimlane responsibilities
User Signs in, submits the shopping request, selects an item and quantity, revises or 
cancels requests, and approves or rejects the purchase.
Shopping Agent Validates access, captures intent and constraints, creates the Intent Mandate, 
communicates problems, and presents the final result.
Merchant & Cart Searches the catalogue, checks price and inventory, creates the signed Cart 
Mandate, validates the payment result, and completes the order.
Secure Wallet & AP2 Verifies the Cart Mandate, displays the exact terms, records the user decision, 
and creates the signed Payment Mandate.
Mock Bank & Payment Verifies the Payment Mandate, checks the account, balance and limits, and 
records an approval or decline with ledger and receipt data when successful.
Audit & Monitoring Records verification and approval outcomes, correlates trace identifiers, and 
maintains the transaction timeline and observable evidence.
Important modeling choice
Audit and monitoring are cross-cutting responsibilities. Components emit traceable events during 
important decisions and mandate checks; the main business flow is not forced through the audit lane 
after every activity.
Why there are no fork or join bars
The proposal does not explicitly define parallel execution. Therefore, the diagram does not invent 
concurrency. Blank diamonds merge alternative outcomes; they do not synchronize parallel work.
AgentOps - Group 30 | AgentPay - Nexus Page 2 of 8

## Page 3

PART 1 - REQUEST AND CART
End-to-End Purchase Story
1 The journey begins
The activity starts at the UML initial node. The user signs in with a simulated identity. The 
Shopping Agent validates the identity and the user role before allowing the purchase journey to 
continue.
2 Authorization is checked
The first decision asks whether the user is authorized. An unauthorized user receives an 
access error and the activity ends. An authorized user proceeds to submit a natural-language 
shopping request.
3 The Shopping Agent understands the request
The Shopping Agent captures the requested product and relevant constraints, such as quantity, 
price expectations, and spending restrictions. It then creates the Intent Mandate, which 
provides the first piece of evidence in the AP2 mandate chain.
4 The Merchant searches the catalogue
The Merchant & Cart component searches the product catalogue. The Product Available 
decision separates the successful discovery path from the unavailable-product path.
AgentOps - Group 30 | AgentPay - Nexus Page 3 of 8

## Page 4

PART 1 - REQUEST AND CART (CONTINUED)
End-to-End Purchase Story
5 An unavailable product can be revised or cancelled
If the product is unavailable, the Shopping Agent informs the user. The user may revise the 
request, in which case the flow returns to Submit Shopping Request through a merge node. If 
the user cancels, the activity reaches a final node.
6 The selected item is validated
When a product is available, the user selects the item and quantity. The Merchant validates the 
current price and inventory. This protects the transaction from proceeding with an outdated 
price or insufficient stock.
7 Changed terms return control to the user
If price or stock validation fails, the Shopping Agent displays the changed price or inventory 
information. The user can revise the request and repeat the shopping flow or cancel the 
transaction.
8 A valid cart becomes signed evidence
When price and inventory are valid, the Merchant creates and signs the Cart Mandate. This 
mandate records the merchant-approved transaction terms and becomes the second element 
in the evidence chain.
AgentOps - Group 30 | AgentPay - Nexus Page 4 of 8

## Page 5

PART 2 - WALLET APPROVAL
End-to-End Purchase Story
9 The wallet verifies the Cart Mandate
The Secure Wallet verifies the Cart Mandate, including its digital signature, expiry information, 
and associated identity. The Cart Mandate Valid decision determines whether the transaction 
can be shown for approval.
10 Invalid cart evidence is rejected safely
If the Cart Mandate is invalid, expired, or altered, the Shopping Agent displays a cart-mandate 
rejection. Audit & Monitoring records the verification outcome, and the activity ends without 
creating a payment instruction.
11 The exact transaction is shown to the user
If the Cart Mandate is valid, the Secure Wallet displays the exact item, price, merchant, expiry, 
and spending constraints. This makes the approval human-present and ensures that the user 
sees the terms that will be signed.
12 The user approves or rejects the purchase
The Approve Purchase decision models the user choice. A rejection is recorded by the wallet, 
the approval outcome is written to the audit trail, and the activity ends without payment 
execution.
13 Approval creates the Payment Mandate
When the user approves, the Secure Wallet creates and signs the Payment Mandate. This 
mandate represents explicit authorization to execute the payment and completes the Intent, 
Cart, and Payment Mandate chain.
Evidence-chain meaning
The Intent Mandate records what the user wants, the Cart Mandate records the merchant-approved 
terms, and the Payment Mandate records the user-authorized payment. Their signatures and 
identities make the journey verifiable and auditable.
AgentOps - Group 30 | AgentPay - Nexus Page 5 of 8

## Page 6

PART 3 - PAYMENT AND COMPLETION
End-to-End Purchase Story
14 The Mock Bank verifies payment authorization
The Mock Bank verifies the Payment Mandate, including its signature and expiry. If the 
mandate is invalid, expired, or altered, the Shopping Agent displays a payment-mandate 
rejection, Audit & Monitoring records the outcome, and the activity ends.
15 The account and limits are checked
For a valid Payment Mandate, the Mock Bank checks the simulated account, available balance, 
and transaction limits. The Funds & Limits Sufficient decision determines whether payment is 
approved or declined.
16 The Mock Bank records a decision
Insufficient funds or exceeded limits produce a declined decision. Sufficient funds and 
acceptable limits produce an approval, a mock ledger entry, and a receipt. A blank merge 
diamond combines these mutually exclusive bank outcomes before the result returns to the 
merchant.
17 The Merchant handles the payment result
The Merchant validates the returned payment result. If the payment is approved, the order is 
completed and inventory is updated. If it is declined, the order remains incomplete. A second 
merge node combines these alternative outcomes.
18 Audit information is correlated
Audit & Monitoring correlates trace identifiers, mandate-verification results, and the transaction 
timeline. This provides an observable record of the important decisions, signatures, and 
transaction states described by the proposal.
19 The final outcome is presented
The Shopping Agent displays either a purchase confirmation or a rejection status to the user. 
The control flow then reaches the UML activity final node, completing the end-to-end journey.
AgentOps - Group 30 | AgentPay - Nexus Page 6 of 8

## Page 7

UML ACTIVITY DIAGRAM
Alternative Paths and UML Meaning
Important alternative and termination paths
Unauthorized access Display the access error and terminate before shopping begins.
Product unavailable Let the user revise the request and loop back, or cancel and terminate.
Price or inventory invalid Show the changed terms, then revise and loop back or cancel.
Cart Mandate invalid Reject the cart evidence, record the verification outcome, and terminate.
User rejects approval Record the rejection, write the audit outcome, and terminate without payment.
Payment Mandate invalid Reject the payment evidence, record the outcome, and terminate.
Insufficient funds or 
limits
Record a decline, keep the order incomplete, audit the result, and show 
rejection.
How the UML notation is used
Filled black circle Initial node: the real beginning of the activity.
Rounded rectangle Action: a user or system activity written as an action-oriented phrase.
Diamond with a question Decision node: one incoming flow and guarded alternative outcomes.
Blank diamond Merge node: combines mutually exclusive alternatives into one continuing 
flow.
Solid arrow Control flow: indicates the direction and sequence of activities.
Bullseye symbol Activity final node: terminates that activity path.
AgentOps - Group 30 | AgentPay - Nexus Page 7 of 8

## Page 8

CONCLUSION
Overall Interpretation
The UML Activity Diagram presents AgentPay - Nexus as a controlled, evidence-driven payment 
journey. The user remains responsible for the final purchase approval, while the Shopping Agent 
coordinates the experience, the Merchant confirms commercial terms, the Secure Wallet protects 
the approval and mandate chain, and the Mock Bank executes a simulated authorization 
decision.
The central design idea is not merely to move money. It is to prove why the transaction occurred. 
The Intent Mandate explains what was requested, the Cart Mandate records what the merchant 
offered, and the Payment Mandate records what the user authorized. Verification, digital 
signatures, expiry checks, trace identifiers, the transaction timeline, and the audit trail make the 
proposed demonstration accountable and observable.
The failure paths are equally important. Unauthorized users, unavailable products, price or stock 
mismatches, invalid or expired mandates, user rejection, insufficient funds, and exceeded 
transaction limits all stop or redirect the journey safely. These alternatives demonstrate that 
AgentPay - Nexus is intended to reject unsafe or inconsistent transactions instead of silently 
continuing.
Scope statement
This is a proposal-level activity model for a mock demonstration. It does not claim real banking 
integration, live funds, a production card network, PCI certification, or production-grade legal and 
compliance approval.
One-sentence summary
AgentPay - Nexus transforms a conversational shopping request into a merchant-
approved cart and a user-authorized mock payment, while preserving a signed and 
traceable AP2 evidence chain from intent to final transaction outcome.
AgentOps - Group 30 | AgentPay - Nexus Page 8 of 8
