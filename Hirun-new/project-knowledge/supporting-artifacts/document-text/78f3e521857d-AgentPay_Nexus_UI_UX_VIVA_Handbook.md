# AgentPay_Nexus_UI_UX_VIVA_Handbook.pdf

Source SHA-256: `78f3e521857db7e6cb01a58ba9b5c7329ebaa5def7c48f7fc73f852973931a9f`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

AgentPay Nexus UI UX VIVA Handbook 
Page 1 
VIVA STUDY PACK 
AgentPay Nexus UI UX VIVA Handbook  
Team wide preparation for the Figma prototype and connected software MVP 
Prepared for the Software Engineering project VIVA 
Simple English with Sinhala memory notes for difficult concepts 
Project status used in this guide 
Area Verified position 
Figma 15 main active screens; 37 active screens including support and states; 99 top-level frames in 
total 
Implemented MVP 5 connected React workspaces backed by FastAPI and SQLAlchemy 
Demo scope Simulated identities, products, credentials, balances and payment decisions 
Important boundary No real payment, no production OIDC or 2FA, no real LLM, and no claim of complete AP2 
conformance 
 
සිංහල මතක සටහන  මෙෙ guide එමෙන් Figma design එෙ , actual software implementation එෙ  සහ තවෙ 
implement ම ොෙළ  future features මව  මව ෙ පැහැදිලි ෙරයි. 
Prepared 24 October 2026 
  

## Page 2

AgentPay Nexus UI UX VIVA Handbook 
Page 2 
How to use this handbook 
Use the first sections to understand the project, the screen guide to prepare screen-specific answers, the 
question bank for rehearsal, and the final script for the live demonstration. Do not memorize every sentence. 
Learn the responsibility, data flow, decision and failure behavior behind each screen. 
සිංහල මතක සටහන  තිරය ගැ  පිළිතුරු මෙ  විට Who uses it, What happens, Why it is designed that way, Which 
backend action follows, What can fail ය  ෙරුණු පහ කියන් . 
Contents 
• 1 Project explanation for the VIVA 
• 2 UI and UX foundations 
• 3 Users roles and information architecture 
• 4 End to end purchase flow 
• 5 Figma inventory and active screen count 
• 6 Screen by screen guide for 15 main screens 
• 7 Overlay and result state matrix 
• 8 Design system and interaction principles 
• 9 Software architecture APIs and data 
• 10 Figma and implemented MVP comparison 
• 11 Security privacy accessibility and 2FA position 
• 12 Examiner question bank 
• 13 Live demonstration script 
• 14 Glossary and final revision checklist 
  

## Page 3

AgentPay Nexus UI UX VIVA Handbook 
Page 3 
1 Project explanation for the VIVA 
30 second introduction 
AgentPay Nexus is a simulated reference system for agent-assisted shopping and user-authorized 
payments. A shopper gives a natural-language request, the Shopping Agent finds matching merchant 
products, the Merchant creates exact checkout terms, the Secure Wallet obtains explicit approval, the Mock 
Bank performs deterministic checks, and the Audit service records the complete trace. 
60 second introduction 
AgentPay Nexus demonstrates how an AI-assisted shopping flow can remain under human control. The 
agent captures shopping intent and prepares a checkout, but it cannot approve payment. The Merchant 
validates price and stock and creates signed checkout evidence. The Secure Wallet acts as the Trusted 
Surface, displays the exact item, merchant, total and expiry, and records the user's approval or rejection. The 
Mock Bank verifies the payment mandate, account, balance, limit and idempotency key before recording one 
ledger effect. The Merchant completes the order only after a valid approved result. Every important success 
and failure is correlated through the Audit service. The current application uses simulated data and demo 
signing keys, so it is a working academic MVP rather than a real banking product. 
සිංහල මතක සටහන  ප්‍රධො  අෙහස වන්මන් AI agent එෙ  shopping වැඩට උෙව් ෙළත් payment approve 
ෙරන්මන් user පෙණක් වීෙයි. 
Problem being addressed 
Agent-assisted purchasing can become unsafe if an agent can change terms, approve payments or retry 
financial operations without clear user control. The project therefore separates product discovery, merchant 
checkout, Wallet consent, bank authorization, order completion and auditing. 
Main project claim 
The system demonstrates a traceable human-present purchase baseline. It emphasizes exact-term approval, 
signed evidence, deterministic checks, replay protection and safe rejection. Autonomous purchasing is 
outside the demonstrated baseline. 
Scope boundaries to say clearly 
• All products, balances, credentials, payments and receipts are simulated.  
• The current Shopping Agent performs deterministic catalogue filtering; no live LLM provider is claimed.  
• The MVP uses HMAC demo secrets rather than production-grade credential custody. 
• The application is one FastAPI deployment with five bounded API areas, not five independently deployed 
microservices. 
• PostgreSQL and Docker Compose are configured, but Docker and Choreo deployment were not validated on 
the creator machine. 
• The prototype includes identity and 2FA-oriented ideas, but production OIDC and 2FA are not implemented.  
2 UI and UX foundations 
Concept Meaning in this project 
User interface The visible controls and information through which a person operates the software. 
User experience The full experience of reaching a goal, including effort, understanding, trust, feedback and 
recovery. 
Wireframe An early structural layout that tests information and placement before final styling. 
Prototype An interactive representation used to test flows and states. It may not have a real backend. 
User flow The path from a starting point to a goal, including decisions and exceptions. 

## Page 4

AgentPay Nexus UI UX VIVA Handbook 
Page 4 
Concept Meaning in this project 
Information architecture The grouping, naming and navigation of content and functions. 
Affordance A visual clue that suggests how an element can be used. 
Feedback A visible response that confirms an action or explains the current state. 
Consistency Using the same patterns and meanings across all screens. 
Accessibility Designing so people with different abilities can perceive and operate the interface. 
Responsive design Adapting layout to different screen sizes without losing content or actions. 
Usability How effectively, efficiently and confidently users can complete tasks. 
 
සිංහල මතක සටහන  UI කියන්මන් user ෙකි  තිර සහ controls. UX කියන්මන් task එෙ  අවසන් ෙර  සම්පූර්ණ 
අත්ෙැකීෙ. 
Human centred design decisions 
• The shopper sees products, budget, merchant, total and clear decisions before technical identifiers.  
• The Wallet repeats exact terms at the point of approval instead of relying on memory from another screen.  
• Failure states tell the user whether money was charged and what safe action is available next.  
• Technical evidence is available to authorized inspectors without being forced into the normal shopper journey.  
• Disabled options remain visible with reasons, such as insufficient funds, so the user understands the 
constraint. 
3 Users roles and information architecture 
Role Primary goal Critical boundary 
Shopper Express intent, compare products, review progress and 
receive the result 
Cannot authorize payment outside the 
Wallet 
Wallet owner Review exact terms, choose an eligible mock method, 
approve or reject 
Cannot change merchant price or bank 
ledger 
Merchant operator Manage catalogue, stock, carts, checkout and order 
completion 
Cannot approve shopper consent or bank 
authorization 
Mock bank operator Inspect mandates, run deterministic checks, record 
decisions and receipts 
Cannot invent user consent or merchant 
checkout evidence 
Auditor or 
administrator 
Search traces, inspect failures and prepare repeatable 
demo fixtures 
Read-only audit history; reset functions 
require authorization 
 
Information architecture 
The prototype groups tasks by role and then by goal. Shopper screens focus on request, selection and result. 
Wallet screens focus on consent, methods and evidence. Merchant screens focus on catalogue, reservation 
and order completion. Bank screens focus on authorization, account decisions and ledger evidence. Audit 
screens focus on trace reconstruction, failures and health. Demo Admin supports repeatable test scenarios. 
සිංහල මතක සටහන  එක් එක් role එෙට  අෙොළ මතොරතුරු සහ actions පෙණක් මපන්වීෙ cognitive load අඩු 
ෙරයි සහ least privilege principle එෙට  ගැළමපයි. 
4 End to end purchase flow 
1. The shopper starts a session and submits a request such as wireless headphones under $150.  
2. The Shopping Agent stores the original intent and constraints and requests matching Merchant products.  

## Page 5

AgentPay Nexus UI UX VIVA Handbook 
Page 5 
3. The Merchant validates current stock and price, reserves the selected item, creates the checkout and signs 
checkout evidence. 
4. The Secure Wallet displays the exact item, merchant, amount and expiry and asks the user to approve or 
reject. 
5. After approval, the Wallet records consent and creates signed CheckoutMandate and PaymentMandate 
evidence. 
6. The Mock Bank verifies the mandate, account, balance, payment limit and idempotency information.  
7. An approved request creates one payment decision, one ledger debit and one receipt. An identical retry 
reuses the original result. 
8. The Merchant validates the approved result, completes one order and reduces inventory once.  
9. Each critical step emits an AuditEvent correlated by trace and transaction references.  
සිංහල මතක සටහන  Flow එමක් වැෙගත්ෙ separation එෙ  Agent prepares, Wallet gets user consent, Bank 
authorizes, Merchant completes order යන් යි. 
 
Figure 1 Proposed component architecture used as the design reference 
Architecture caution 
The diagram presents logical component responsibilities. The current MVP implements these responsibilities 
in one FastAPI backend with five bounded API areas. Do not claim that every box is already an 
independently deployed microservice. 
5 Figma inventory and active screen count 
Category Count How to treat it 
Main active module screens 15 The screen-by-screen guide presents these. 
Supporting identity and profile screens 4 Demo identity selection, Shopper profile, Wallet settings and Merchant 
identity references. 
Active overlays and result states 18 Product editor, pending verification and scenario/result previews. 
Legacy scenario reference frames 45 Labelled as legacy or do not present. 


## Page 6

AgentPay Nexus UI UX VIVA Handbook 
Page 6 
Category Count How to treat it 
Reference-only support frames 3 Supporting material rather than presentation screens. 
Reusable component frames 14 Shared sidebar and Demo Admin component library. 
Total top-level frames 99 All categories combined. 
 
Recommended VIVA answer 
There are 15 main active workflow screens. If support screens and states are included, there are 37 active 
screens. The Figma page contains 99 top-level frames because it also preserves legacy references and 
reusable component frames. 
The 15 main active screens 
• 1. Shopper Shopping and Checkout 
• 2. Shopper Wallet Review 
• 3. Shopper Purchase Result 
• 4. Shopper Activity and Intent 
• 5. Wallet Purchase Review 
• 6. Wallet Settings and Payment Methods 
• 7. Wallet Mandate Vault 
• 8. Merchant Inventory and Orders 
• 9. Merchant Storefront and Checkout 
• 10. Merchant Identity and Settings 
• 11. Mock Bank Authorizations and Ledger 
• 12. Mock Bank Accounts and Receipts 
• 13. Audit End to End Trace 
• 14. Audit Service Health and Rejections 
• 15. Demo Admin Controls and Scenarios 
  

## Page 7

AgentPay Nexus UI UX VIVA Handbook 
Page 7 
6 Screen by screen guide for 15 main screens 
For each screen, explain the user, task, information, action, system response, rationale, backend connection 
and safe failure behavior. The screenshots are direct exports of the active Figma frames. 
6.1 Shopper Shopping and Checkout 
Primary user  Shopper 
 
Figure 2 Active Figma screen for Shopper Shopping and Checkout 
Reading the screen 
• Top navigation identifies the active workspace. 
• Product cards expose price and stock before selection. 
• The checkout summary repeats the exact total and expiry. 
• The Wallet CTA creates a clear handoff to the trusted approval surface. 
Question Answer 
Purpose Capture a natural-language request, display matching products, preserve the budget and move a 
selected checkout to the Secure Wallet. 
Entry condition An authorized demo shopper starts or resumes a shopping session. 
User actions Enter a request, compare matching offers, select a product and choose Review and Pay in Secure 
Wallet. 
System response The system shows product, merchant, price, stock, reserved checkout time and a progress summary. 
The agent prepares terms but does not approve payment. 
UX rationale The shopping conversation is central, while the checkout summary remains visible. Orange marks the 
primary next action. Budget evidence reduces uncertainty before the user leaves the shopper view. 
API and data 
POST /api/shopping/sessions; GET /api/products; POST /api/merchant/carts; POST 
/api/merchant/checkouts/{cart_id}. Data: ShoppingSession, ShoppingRequest, Product, Cart and 
Checkout. 
Failure and VIVA 
defence 
No match, out of stock, changed price or expired reservation. Explain that the agent cannot make the 
final payment decision. 


## Page 8

AgentPay Nexus UI UX VIVA Handbook 
Page 8 
 
6.2 Shopper Wallet Review 
Primary user  Shopper viewing the Secure Wallet 
 
Figure 3 Active Figma screen for Shopper Wallet Review 
Reading the screen 
• The header identifies this as a Secure Wallet task. 
• Exact terms are compared with the original request. 
• Security checks are visible before consent. 
• Technical evidence is secondary and inspector-controlled. 
Question Answer 
Purpose Present the exact merchant checkout in a trusted review surface before approval or rejection. 
Entry condition The merchant has produced checkout evidence and the shopper opens the Secure Wallet. 
User actions Inspect merchant, item, amount, expiry and payment method; approve exact terms or cancel. 
System response Security checks show whether merchant identity, checkout validity, budget and unchanged terms pass. 
Approval can then create the user-authorized mandate evidence. 
UX rationale Terms are repeated at the decision point to support informed consent. The approval button includes the 
amount, while the cancel option remains visible and less prominent. 
API and data GET /api/wallet/reviews; POST /api/wallet/reviews/{checkout_id}/approve or /reject. Data: Checkout, 
ApprovalRequest, MockCredential, Mandate and Signature. 
Failure and VIVA 
defence 
Changed terms, expired checkout, unavailable credential or user rejection. No mandate should be 
created after rejection. 
 


## Page 9

AgentPay Nexus UI UX VIVA Handbook 
Page 9 
6.3 Shopper Purchase Result 
Primary user  Shopper 
 
Figure 4 Active Figma screen for Shopper Purchase Result 
Reading the screen 
• Outcome status is the strongest visual signal. 
• Receipt and order references prove completion. 
• Plain language explains what happened. 
• The next action helps the shopper recover or continue. 
Question Answer 
Purpose Confirm the final outcome using understandable payment, receipt and order information. 
Entry condition The mock bank has returned a payment decision and the merchant has processed the result. 
User actions Review status and references, inspect a receipt when authorized, or start another shopping request. 
System response A successful example shows one approved payment, one receipt and one completed order. Failure 
variants state that nothing was charged. 
UX rationale The result page closes the user journey. It uses plain language first and keeps transaction identifiers as 
supporting evidence. 
API and data GET /api/bank/transactions; GET /api/merchant/orders; GET /api/audit/events. Data: 
PaymentTransaction, Receipt, Order and AuditEvent. 
Failure and VIVA 
defence Declined, rejected, expired or duplicate outcomes must not be shown as a fresh success. 
 


## Page 10

AgentPay Nexus UI UX VIVA Handbook 
Page 10 
6.4 Shopper Activity and Intent 
Primary user  Shopper 
 
Figure 5 Active Figma screen for Shopper Activity and Intent 
Reading the screen 
• The original request remains readable. 
• Constraints are displayed as structured values. 
• The progress timeline gives system feedback. 
• History distinguishes approved, pending and blocked requests. 
Question Answer 
Purpose Show the stored request, constraints, progress events and previous shopping sessions. 
Entry condition A shopper has submitted one or more requests. 
User actions Review the current intent, inspect progress and filter previous requests by status. 
System response The timeline records catalogue search, price and stock confirmation, and Wallet handoff against one 
trace. 
UX rationale Separating current preferences from activity helps users understand what the agent interpreted. 
Historical rows support transparency and recovery. 
API and data GET /api/shopping/sessions and GET /api/shopping/sessions/{session_id}/progress. Data: 
ShoppingSession, ShoppingRequest and SessionProgress. 
Failure and VIVA 
defence An incorrectly interpreted constraint or stale progress event must remain traceable to its session. 
 


## Page 11

AgentPay Nexus UI UX VIVA Handbook 
Page 11 
6.5 Wallet Purchase Review 
Primary user  Wallet owner 
 
Figure 6 Active Figma screen for Wallet Purchase Review 
Reading the screen 
• The exact item, merchant, price and expiry are repeated. 
• Eligibility appears beside each payment method. 
• Four security checks precede consent. 
• The CTA names the amount being authorized. 
Question Answer 
Purpose Verify checkout evidence, compare exact terms and capture explicit consent on the Trusted Surface. 
Entry condition A valid merchant checkout is waiting for Wallet review. 
User actions Choose an eligible mock funding method, approve the exact amount or cancel. 
System response Approval records consent, creates the CheckoutMandate and PaymentMandate evidence, and hands 
the payment mandate to the mock bank. 
UX rationale Security checks are grouped separately from the payment decision. Ineligible methods are disabled 
with a reason instead of disappearing. 
API and data GET /api/wallet/reviews; POST /api/wallet/reviews/{checkout_id}/approve. Data: ApprovalRequest, 
Checkout, Mandate, Signature and MockCredential. 
Failure and VIVA 
defence 
Low balance on a selected credential, changed terms, expired evidence, failed signature verification or 
user cancellation. 
 


## Page 12

AgentPay Nexus UI UX VIVA Handbook 
Page 12 
6.6 Wallet Settings and Payment Methods 
Primary user  Wallet owner 
 
Figure 7 Active Figma screen for Wallet Settings and Payment Methods 
Reading the screen 
• Primary and backup methods are separated. 
• Only the last four digits are visible. 
• Limits are explained in ordinary language. 
• Safety controls state that human approval is mandatory. 
Question Answer 
Purpose Display mock payment methods, limits and safety controls without exposing real credentials. 
Entry condition The Wallet owner opens settings from the Wallet navigation. 
User actions Inspect primary and backup methods, open the current review, open the mandate vault or switch demo 
identity. 
System response The screen shows masked identifiers, simulated funds, daily limits and the requirement for human 
approval. 
UX rationale Masked values protect privacy. Clear labels such as mock and demo prevent the prototype from 
looking like real banking. 
API and data GET /api/bank/accounts and wallet-owned credential lookups. Data: MockCredential and Account. 
Failure and VIVA 
defence A method can be unavailable or insufficient, but full credentials and keys must never appear. 
 


## Page 13

AgentPay Nexus UI UX VIVA Handbook 
Page 13 
6.7 Wallet Mandate Vault 
Primary user  Wallet owner or authorized inspector 
 
Figure 8 Active Figma screen for Wallet Mandate Vault 
Reading the screen 
• The three-step evidence chain shows provenance. 
• Verification checks are individually named. 
• Sensitive payloads are not displayed by default. 
• Historical mandates make status differences comparable. 
Question Answer 
Purpose Show the relationship between shopping intent, checkout evidence and payment mandate evidence. 
Entry condition At least one mandate has been created for an approved checkout. 
User actions Inspect current and historical mandates, verification status and linked checkout references. 
System response The vault presents the evidence chain and states whether schema, identity, signature, binding and 
expiry checks passed. 
UX rationale The chain view teaches provenance without putting raw signed payloads in the normal shopper 
journey. Technical detail remains role-restricted. 
API and data GET /api/wallet/mandates. Data: Mandate, Signature, Checkout and ApprovalRequest. 
Failure and VIVA 
defence 
Invalid signature, expired mandate, wrong checkout binding or changed terms should produce rejection 
evidence rather than payment. 
 


## Page 14

AgentPay Nexus UI UX VIVA Handbook 
Page 14 
6.8 Merchant Inventory and Orders 
Primary user  Merchant operator 
 
Figure 9 Active Figma screen for Merchant Inventory and Orders 
Reading the screen 
• Summary metrics show catalogue, locks and orders. 
• Pre-approval and completed snapshots are separated. 
• Reserved stock is not yet permanently deducted. 
• Product rows expose exact on-hand and available quantities. 
Question Answer 
Purpose Manage catalogue stock, active checkout reservations and orders after verified payment. 
Entry condition The merchant operator opens the operations workspace. 
User actions Review inventory, inspect checkouts, edit demo products and complete an order only after a valid 
payment result. 
System response The UI separates reserved stock from final deduction and shows completed-order evidence. 
UX rationale Operational metrics give a quick summary; tables support scanning many products; status labels 
distinguish reserved, available and out-of-stock quantities. 
API and data GET /api/products; GET /api/merchant/checkouts; GET /api/merchant/orders; POST 
/api/merchant/orders/complete. Data: Product, Cart, Checkout and Order. 
Failure and VIVA 
defence 
Changed price, expired reservation, invalid payment result or repeated completion. Stock must reduce 
only once. 
 


## Page 15

AgentPay Nexus UI UX VIVA Handbook 
Page 15 
6.9 Merchant Storefront and Checkout 
Primary user  Shopper-facing merchant view and merchant operator 
 
Figure 10 Active Figma screen for Merchant Storefront and Checkout 
Reading the screen 
• Cards support visual product comparison. 
• Unavailable products have disabled actions. 
• The active cart repeats the exact checkout. 
• The privacy note confirms that card numbers are not exposed. 
Question Answer 
Purpose Expose a catalogue, active cart and exact checkout evidence while protecting payment credentials. 
Entry condition A session searches the merchant catalogue or has an active reserved cart. 
User actions Search products, add an available item, inspect the active checkout and view permitted checkout 
evidence. 
System response Selected stock is reserved for the session, and the checkout shows item, quantity, merchant, status, 
amount and expiry. 
UX rationale Product images and availability support comparison. The cart stays visible, reducing memory load and 
helping users verify the selected item. 
API and data GET /api/products; POST /api/merchant/carts; POST /api/merchant/checkouts/{cart_id}. Data: Product, 
Cart, CartItem and Checkout. 
Failure and VIVA 
defence 
Out of stock, insufficient quantity, price drift or reservation expiry. The merchant must not see complete 
card data. 
 


## Page 16

AgentPay Nexus UI UX VIVA Handbook 
Page 16 
6.10 Merchant Identity and Settings 
Primary user  Merchant operator 
 
Figure 11 Active Figma screen for Merchant Identity and Settings 
Reading the screen 
• The active merchant identity is explicit. 
• Configuration values are summarized separately. 
• Role boundaries are written in plain language. 
• Navigation returns to the merchant's two main tasks. 
Question Answer 
Purpose Explain the demo merchant identity, scope and boundaries of merchant control. 
Entry condition The merchant operator opens profile or settings. 
User actions Review identity and configuration, open the storefront or return to inventory and orders. 
System response The screen states that the merchant controls catalogue and reservations but cannot approve shopper 
payments or alter the bank ledger. 
UX rationale A compact identity card and plain permission statement prevent role confusion during the demo. 
API and data Backed by mock identity and merchant configuration; the current MVP does not expose a separate 
production identity provider. 
Failure and VIVA 
defence An unauthorized role must be rejected. The demo workspace switcher alone is not access control. 
 


## Page 17

AgentPay Nexus UI UX VIVA Handbook 
Page 17 
6.11 Mock Bank Authorizations and Ledger 
Primary user  Mock bank operator or authorized tester 
 
Figure 12 Active Figma screen for Mock Bank Authorizations and Ledger 
Reading the screen 
• Every deterministic check is visible. 
• Replay protection has its own evidence area. 
• The ledger shows the single financial mutation. 
• A retry states that the original result was reused. 
Question Answer 
Purpose Run deterministic mandate, account, balance, limit and replay checks before recording a ledger 
mutation. 
Entry condition A signed PaymentMandate is waiting for authorization. 
User actions Inspect verification checks, authorize the request and test an identical retry with the same idempotency 
key. 
System response An approved request creates one payment transaction, ledger entry and receipt. An identical retry 
returns the original result without a second debit. 
UX rationale The checklist makes the authorization decision explainable. The ledger provides evidence rather than a 
vague success message. 
API and data GET /api/bank/pending-mandates; POST /api/bank/authorize; GET /api/bank/transactions; GET 
/api/bank/ledger. Data: Account, PaymentTransaction, LedgerEntry and Receipt. 
Failure and VIVA 
defence 
Invalid signature, inactive account, low funds, exceeded limit, changed request fingerprint or duplicate 
replay. 
 


## Page 18

AgentPay Nexus UI UX VIVA Handbook 
Page 18 
6.12 Mock Bank Accounts and Receipts 
Primary user  Mock bank operator or authorized account view 
 
Figure 13 Active Figma screen for Mock Bank Accounts and Receipts 
Reading the screen 
• Balance and daily limit appear first. 
• The receipt has merchant, item, method and reference. 
• Declines include a specific reason. 
• The page is labelled as a simulated sandbox. 
Question Answer 
Purpose Show the simulated account balance, daily limit, approved receipt and previous decisions. 
Entry condition A mock account exists and one or more payment decisions have been recorded. 
User actions Inspect balance and limit, review a receipt, and compare approved and declined decisions. 
System response The account reflects one approved debit; declined requests show reasons and no receipt or debit. 
UX rationale Approved and declined decisions use both colour and text. The receipt groups evidence required for 
verification. 
API and data GET /api/bank/accounts; GET /api/bank/transactions; GET /api/bank/ledger. Data: Account, 
PaymentTransaction, LedgerEntry and Receipt. 
Failure and VIVA 
defence The UI must not imply real settlement. A decline must leave balance and ledger unchanged. 
 


## Page 19

AgentPay Nexus UI UX VIVA Handbook 
Page 19 
6.13 Audit End to End Trace 
Primary user  Auditor or authorized team member 
 
Figure 14 Active Figma screen for Audit End to End Trace 
Reading the screen 
• One trace links all services. 
• The numbered waterfall shows sequence. 
• The selected event provides masked evidence. 
• The auditor role is explicitly read-only. 
Question Answer 
Purpose Reconstruct one transaction across the Shopping Agent, Merchant, Wallet, Mock Bank and order 
completion. 
Entry condition Critical components have emitted events carrying a common trace or transaction reference. 
User actions Search by trace, filter actors, select an event and inspect a masked payload. 
System response Events appear in chronological order and expose actor, action, outcome, timestamp and linked 
identifiers. 
UX rationale The waterfall answers what happened and in what order. The selected-event pane provides detail 
without overcrowding the timeline. 
API and data GET /api/audit/events with trace_id, transaction_id, component or outcome filters. Data: append-only 
AuditEvent. 
Failure and VIVA 
defence 
Missing correlation IDs, exposed secrets, unordered events or editable audit records would weaken 
trust. 
 


## Page 20

AgentPay Nexus UI UX VIVA Handbook 
Page 20 
6.14 Audit Service Health and Rejections 
Primary user  Auditor or demo administrator 
 
Figure 15 Active Figma screen for Audit Service Health and Rejections 
Reading the screen 
• Each component has a visible readiness status. 
• The page labels telemetry as illustrative. 
• Failure types and outcomes are separately searchable. 
• Rejected operations explicitly state that no debit occurred. 
Question Answer 
Purpose Monitor service readiness and review safely rejected or deduplicated operations. 
Entry condition The system has service-health results or failure events. 
User actions Review component status, filter rejection events and inspect evidence. 
System response The screen separates sample health telemetry from rejection evidence such as price alteration, invalid 
signature, expiry, duplicate request and unauthorized role. 
UX rationale A status overview supports fast diagnosis, while a detailed table supports comparison of failure causes 
and outcomes. 
API and data GET /api/health; GET /api/{component}/health; GET /api/audit/events. Data: AuditEvent plus computed 
health responses. 
Failure and VIVA 
defence 
Illustrative latency must not be presented as a measured production SLA. Sensitive failure evidence 
must remain authorized. 
 


## Page 21

AgentPay Nexus UI UX VIVA Handbook 
Page 21 
6.15 Demo Admin Controls and Scenarios 
Primary user  Authorized demo administrator 
 
Figure 16 Active Figma screen for Demo Admin Controls and Scenarios 
Reading the screen 
• Mock baseline values are visible before action. 
• Scenarios A to F are isolated test fixtures. 
• The chosen scenario lists inputs and expected outcomes. 
• Prototype-only labels prevent false claims about backend mutation. 
Question Answer 
Purpose Prepare repeatable scenarios A to F and reset simulated fixtures for demonstrations and tests. 
Entry condition An administrator has the required demo authorization token or role. 
User actions Select a scenario, review its assumptions, prepare fixtures or reset component data. 
System response The current Figma screen is an illustrative UI preview; the MVP APIs can prepare scenario fixtures and 
reset mock data when authorized. 
UX rationale Scenario names describe the expected branch. Reset actions require clear scope and confirmation to 
reduce accidental changes. 
API and data POST /api/admin/scenarios/{code}; POST /api/admin/reset/{component}; POST 
/api/admin/prepare/{component}; POST /api/admin/reset-all. Protected by X-Admin-Token in the MVP. 
Failure and VIVA 
defence 
Missing authorization returns HTTP 403. Audit history should remain append-only even when 
repeatable demo data is reset. 
 
7 Overlay and result state matrix 
The active Figma area contains 18 additional overlays and result states. These should be explained as state-
specific views, not as eighteen independent modules. 


## Page 22

AgentPay Nexus UI UX VIVA Handbook 
Page 22 
State Audience Purpose 
Merchant Product Editor Merchant overlay Edit a simulated product while preserving validation and role restrictions. 
Pending Bank Verification Wallet or bank overlay Communicate waiting state after approval and before a bank decision. 
B1 Checkout terms changed Merchant or Wallet Stop the previous approval path when checkout values change. 
B2 Price changed approval required Shopper Explain why old consent cannot authorize new terms. 
B3 Review updated $145 terms Wallet Present all updated terms before a new decision. 
B4 Fresh consent recorded Wallet Confirm that the updated checkout received a separate approval. 
C1 Authorization declined low funds Mock Bank Show a deterministic decline and zero ledger mutation. 
C2 Payment not completed Shopper Use safe language and explain that nothing was charged. 
D1 Checkout expired stock released Merchant Return reserved stock and close the stale checkout. 
D2 Your checkout expired Shopper Offer recovery through a fresh checkout. 
E1 Signature verification failed Authorized inspector Expose technical reason only to a permitted operational role. 
E2 Payment could not be verified Shopper Hide sensitive diagnostics and confirm zero charge. 
F1 Duplicate request result reused Mock Bank Show the original transaction, receipt and unchanged balance. 
A1 Failure evidence and audit trails Auditor Compare isolated failure fixtures without implying simultaneous states. 
Confirm isolated demo reset Administrator Confirm scope before resetting simulated fixtures. 
Simulated baseline status Administrator Preview reset values without claiming a real backend change in Figma. 
Audit JSON sample preview Auditor Show a masked illustrative event payload. 
Simulated receipt preview Mock Bank or Wallet Show a non-transacting example receipt for the approved scenario. 
 
Six demonstration scenarios 
Code Scenario Setup Expected outcome Control 
A Normal purchase Valid checkout, $128 total, sufficient 
$850 balance 
One $128 debit, receipt RCP-99104, order ORD-5500, 
final balance $722 Success path 
B Changed checkout 
price 
$128 checkout is changed to $145 
before approval 
Old terms invalidated; user must review $145 and give 
fresh consent 
Failure-safe 
consent 
C Insufficient funds Bank-time balance set below the 
authorized amount 
Authorization declined; no ledger debit and no completed 
order Financial control 
D Expired checkout Checkout or mandate passes its 
time-to-live 
Operation stops; reservation released; user starts a fresh 
checkout Freshness control 
E Invalid signature Signed payload is altered or 
signature does not verify 
Rejected before banking mutation; safe shopper 
message and audit evidence Integrity control 
F Duplicate payment 
retry 
Same idempotency key and identical 
request are resent 
Original result and receipt returned; no second debit or 
ledger entry Reliability control 
 
සිංහල මතක සටහන  A සිට F ෙක්වො scenarios මව  මව ෙ independent test runs. ඒවො එෙෙ  checkout එමක් 
එෙවර  ඇති states මෙස මපන්වන්  එපො. 
8 Design system and interaction principles 
Token Specification Why it is used 

## Page 23

AgentPay Nexus UI UX VIVA Handbook 
Page 23 
Token Specification Why it is used 
Typography Inter Readable interface text and clear numerals 
Canvas Deep slate #0B0F19 Low-glare dark base for dense monitoring views 
Cards Charcoal #111827 Group related information 
Primary Orange #FF7300 Main CTA and active workspace 
Protocol Blue #3B82F6 Agent, AP2 and inspector information 
Success Green #10B981 Verified and approved states 
Warning Amber #F59E0B Pending, reserved or expiring states 
Failure Red #EF4444 Rejected, invalid or declined states 
Card radius 12 px Consistent grouping and visual hierarchy 
Button radius 8 px Clear interactive affordance 
Desktop grid 12 columns Structured wide-screen layout 
Responsive grid 8 tablet and 4 mobile Reflow rather than horizontal compression 
 
Interaction principles 
• Visibility of system status: show pending, approved, rejected, expired and reused states.  
• Match with the real world: use merchant, amount, balance, receipt and order language before protocol jargon.  
• User control: keep approve and reject choices explicit and reversible before the payment decision.  
• Error prevention: disable unavailable methods and invalid actions before submission.  
• Recognition rather than recall: repeat exact checkout terms and keep active-cart context visible. 
• Progressive disclosure: keep raw payloads and signatures behind authorized inspector views.  
• Consistency: reuse buttons, status pills, cards, tables and colours across modules.  
• Recovery: give a safe next action after price change, decline, expiry or verification failure.  
9 Software architecture APIs and data 
UI area API Main data Visible responsibility 
Shopper /api/shopping/* and 
/api/products 
ShoppingSession, ShoppingRequest, 
SessionProgress, Product Request, results and progress views 
Merchant /api/merchant/* Product, Cart, CartItem, Checkout, Order Catalogue, reservation, checkout and 
completion 
Secure Wallet /api/wallet/* ApprovalRequest, Mandate, Signature, 
MockCredential 
Exact-term review, approval, rejection and 
vault 
Mock Bank /api/bank/* Account, PaymentTransaction, LedgerEntry, 
Receipt 
Authorization, replay defence, ledger and 
receipt 
Audit /api/audit/* and /api/health AuditEvent Trace, filters, failures and service status 
Administration /api/admin/* Scenario fixtures across owned models Protected reset and preparation controls 
 
Frontend implementation 
The React application renders five workspaces from App.tsx. State changes move the demo from Shopper to 
Wallet, Wallet to Mock Bank and Mock Bank to Merchant. api.ts sends JSON requests to the FastAPI base 
URL and converts unsuccessful responses into visible errors. styles.css defines Inter typography, colour 
tokens, focus rings, cards, tables and responsive breakpoints at 1050 px and 720 px. 

## Page 24

AgentPay Nexus UI UX VIVA Handbook 
Page 24 
Backend implementation 
FastAPI exposes bounded routes for shopping, merchant, Wallet, bank, audit and administration. 
SQLAlchemy persists project entities. Critical business rules include explicit approval before mandate 
creation, deterministic bank checks, one ledger entry for one successful payment, idempotent retry handling, 
one-time order completion and audit events for success and failure. 
Database position 
SQLite is the local default so the academic MVP can run without database installation. The SQLAlchemy 
models are designed to remain compatible with PostgreSQL, which is configured through Docker Compose 
for the intended deployment path. 
සිංහල මතක සටහන  UI action එෙ  backend API එෙෙට  ය වො, database එෙ  update මහෝ query ෙර වො , result 
එෙ   ැවත UI එමක් state එෙක් මෙස මපන්ව වො, සහ වැෙගත් outcome එෙ  audit event එෙක් මෙස record 
ෙර වො . 
10 Figma and implemented MVP comparison 
Area Figma prototype Implemented MVP VIVA wording 
Screen structure 15 main active screens plus support 
and state frames 
Five connected workspace views in one 
React application 
Use Figma for design breadth and the MVP 
for working evidence 
Navigation Role and workspace switchers with 
sidebars Top workspace switcher A demo switcher is not production 
authorization 
Identity Demo identities and OIDC-oriented 
labels Mock workspace identity only Production OIDC is future work 
2FA Separate proposed flowchart only Not implemented Describe as production enhancement 
Shopping Agent Conversation and detailed activity 
history 
Deterministic request form, product 
filtering and progress No live LLM is claimed 
Wallet Detailed security checklist, methods 
and mandate vault Approval or rejection and mandate list Core consent flow works; design depth is 
broader 
Merchant Inventory, storefront, settings and editor 
overlay 
Inventory, checkouts and order 
completion Product editing is not fully reproduced 
Mock Bank Authorization, account, receipts and 
replay evidence 
Authorization, transaction and ledger 
views Core idempotency behavior is implemented 
Audit Trace inspector, health and failure 
previews 
Event table, filtering, health and admin 
controls 
Figma is richer; backend evidence is real 
local data 
Scenario controls Illustrative UI-only fixtures Protected admin scenario/reset endpoints Do not say Figma itself changes the 
database 
Deployment Choreo and Docker labels are 
illustrative 
Docker Compose supplied but 
unvalidated No production deployment claim 
 
Safe answer when asked whether the Figma was generated by AI 
We used AI-assisted tools to accelerate the prototype, but the team validated the design against the 
requirements, role responsibilities, UML flows, security controls and implementation behavior. We can 
explain every active screen, state and limitation. AI assisted the production of the artefact; it did not replace 
requirement validation or design responsibility. 
11 Security privacy accessibility and 2FA position 
Concern Design response Limitation or rule 

## Page 25

AgentPay Nexus UI UX VIVA Handbook 
Page 25 
Concern Design response Limitation or rule 
Least privilege Role-specific functions and protected administration The workspace switcher is not enough; backend checks 
are required 
Explicit consent Wallet approval of exact terms Agent intent is not payment authorization 
Integrity Checkout and mandate signatures MVP uses demo HMAC secrets 
Freshness Expiry and reservation timers Expired evidence must be rejected 
Replay defence Idempotency key and request fingerprint Identical retry reuses result; conflict is rejected 
Privacy Masked credentials and inspector restriction Never show private keys or complete tokens 
Auditability Append-only events with trace IDs Failures and successes must both be visible 
Accessibility Labels, focus, contrast and text status Requires keyboard and screen-reader testing 
 
The correct statement about 2FA 
Two-factor authentication is not an implemented feature and is not an explicit current requirement. It is a 
sensible production enhancement for protected sign-in. The proposed flow places a second verification 
challenge after primary credentials and before the role-authorized session. It should include code verification, 
expiry, retry, recovery and lockout behavior without exposing account existence. 
සිංහල මතක සටහන  2FA කියන්මන් password එෙට  අෙතරව මෙව  verification method එෙක්. මම්ප project එමක් 
එය future production enhancement එෙක් පෙණයි; current implementation එෙක් මෙස කියන්  එපො. 
Accessibility checks the team should mention 
• Keyboard-only operation and visible focus for every control. 
• Programmatic labels for forms, tables and status messages. 
• Contrast checks for text, borders, badges and disabled controls. 
• Text and icons in addition to colour for status. 
• Zoom and reflow tests at narrow widths. 
• Screen-reader testing for headings, navigation and dynamic errors. 
  

## Page 26

AgentPay Nexus UI UX VIVA Handbook 
Page 26 
12 Examiner question bank 
Answer the first sentence directly. Add the second sentence only when the examiner asks for more detail. 
The answers below are intentionally concise enough for rehearsal. 
UI UX and project defence questions 
Q1 What is UI? 
UI is the visible and interactive part of the system: screens, buttons, forms, tables, icons, labels and 
navigation. 
Q2 What is UX? 
UX is the complete experience of completing a task, including clarity, effort, feedback, error recovery, trust 
and accessibility. 
සිංහල මතක සටහන  UX කියන්මන් userට task එෙ  පහසුමවන්, පැහැදිලිව සහ විශ්වොසමයන් complete ෙරන්  
ෙැමෙ  සම්පූර්ණ අත්ෙැකීෙ. 
Q3 What is the difference between UI and UX? 
UI describes what users see and operate. UX describes whether the full journey is understandable, efficient 
and safe. 
Q4 What is a wireframe? 
A wireframe is an early structural layout that focuses on information and placement rather than final visual 
styling. 
Q5 What is a prototype? 
A prototype is an interactive representation used to test navigation, states and user understanding before or 
alongside implementation. 
Q6 What is information architecture? 
It is how content and functions are grouped, labelled and navigated so users can find what they need. 
Q7 What is a user flow? 
It is the ordered path a user follows to achieve a goal, including decisions, success states and failure 
recovery. 
සිංහල මතක සටහන  User flow කියන්මන් goal එෙට  ය  screens සහ decisions වෙ අනුපිළිමවළ. 
Q8 What is affordance? 
Affordance is the clue that tells a user how an element can be used, such as a raised orange button looking 
clickable. 
Q9 Why is feedback important? 
Feedback confirms that the system received an action and explains the current state, such as pending, 
approved, declined or expired. 
Q10 What is consistency? 
Consistency means the same colours, labels, patterns and controls communicate the same meaning across 
screens. 
Q11 What is accessibility? 
Accessibility means people with different abilities can perceive, understand and operate the interface, 
including keyboard use, labels and sufficient contrast. 
Q12 What is responsive design? 

## Page 27

AgentPay Nexus UI UX VIVA Handbook 
Page 27 
Responsive design adapts layout and navigation to desktop, tablet and mobile widths without losing content 
or actions. 
Q13 Who are the main users? 
The project models a shopper, Wallet owner, merchant operator, mock bank operator and auditor or demo 
administrator. 
Q14 Why are there separate workspaces? 
Each role sees the information and actions relevant to its responsibility, which reduces cognitive load and 
supports least privilege. 
Q15 Does changing the workspace grant permission? 
No. The switcher supports an authorized demonstration. Real permission must be enforced by backend role 
checks. 
Q16 Why is orange used? 
Orange is the primary action and active-navigation colour. It connects the interface to the WSO2-oriented 
visual identity. 
Q17 Why is blue used? 
Blue marks agent, protocol and inspector information that is informative but separate from the main 
transactional action. 
Q18 Why are green, amber and red used? 
Green indicates success or verified status, amber indicates pending or expiring state, and red indicates 
rejection or failure. Text labels prevent colour-only meaning. 
Q19 Why use a dark interface? 
The design supports dense operational screens and monitoring. Contrast, readable type and restrained 
surfaces are required to avoid fatigue. 
Q20 Why is Inter used? 
Inter is a readable interface typeface with clear numerals and strong performance at small UI sizes. 
Q21 Why are cards used? 
Cards group related content such as a product, checkout, account or service without mixing responsibilities. 
Q22 Why are tables used? 
Tables are suitable for repeated comparable records such as inventory, transactions, mandates and audit 
events. 
Q23 Why are status badges useful? 
They make state visible during scanning, but they still include words such as Approved, Pending or Rejected. 
Q24 Why is the AP2 Inspector hidden by default? 
Raw protocol evidence can confuse shoppers and may contain sensitive details. Authorized users can 
inspect masked evidence when needed. 
Q25 Why must exact terms be repeated in the Wallet? 
The Wallet is the Trusted Surface. The user must see the exact merchant, item, amount and expiry before 
consent. 
සිංහල මතක සටහන  Wallet එමක් exact terms  ැවත මපන්වන්මන් userමේ informed consent ෙෙොගැනීෙටයි. 
Q26 Can the shopping agent approve a purchase? 
No. It can capture intent, find products and prepare a checkout, but only the user can approve exact terms in 
the Wallet. 

## Page 28

AgentPay Nexus UI UX VIVA Handbook 
Page 28 
Q27 What is the Trusted Surface? 
It is the protected Wallet interface where verified terms are shown and explicit user approval is captured. 
Q28 What is a Checkout JWT? 
It is merchant-signed checkout evidence carrying the checkout terms. The MVP uses a demo HMAC 
implementation rather than a production credential. 
Q29 What is a CheckoutMandate? 
It is verifiable evidence that binds an approved checkout to its exact terms and context. 
Q30 What is a PaymentMandate? 
It is user-authorized payment evidence created after approval and linked to the checkout and selected mock 
credential. 
Q31 When are mandates created? 
In the implemented MVP, approval creates CheckoutMandate and PaymentMandate records. Rejection 
creates neither. 
Q32 What does mandate verification check? 
Schema, participant identity, signature, checkout binding, amount or constraints and expiry. 
Q33 What is a digital signature? 
A digital signature allows a receiver to check who signed data and whether the data changed. The MVP uses 
replaceable HMAC demo secrets. 
Q34 Why is signature verification important? 
It prevents changed or unauthenticated evidence from reaching the payment mutation step. 
Q35 What is idempotency? 
It means retrying the same payment request does not repeat the financial effect. The original result is 
returned. 
සිංහල මතක සටහන  Idempotency කියන්මන් එෙෙ  request එෙ  retry ෙළත් financial effect එෙ   ැවත සිදු 
ම ොවීෙයි. 
Q36 How does the system handle a duplicate? 
A matching idempotency key and request fingerprint return the stored payment. A conflicting request with the 
same key is rejected. 
Q37 Why is the ledger described as immutable? 
Financial decision entries should not be edited after creation. Corrections require new evidence rather than 
rewriting history. 
Q38 What is a trace ID? 
It is a correlation identifier used to connect events from the same end-to-end shopping and payment journey. 
සිංහල මතක සටහන  Trace ID එෙ  එෙෙ  journey එමක් events එෙට  සම්පෙන්ධ ෙර  common reference එෙයි. 
Q39 What is an audit event? 
It is a structured record of an important action or result, including actor, component, outcome, time and 
correlation references. 
Q40 Why is audit append-only? 
Append-only storage protects the historical sequence and makes investigation more trustworthy. 
Q41 How is privacy handled? 

## Page 29

AgentPay Nexus UI UX VIVA Handbook 
Page 29 
Cards and accounts are masked, secrets and private keys are never displayed, payloads are masked and 
technical evidence is role restricted. 
Q42 How is usability supported? 
The interface uses clear labels, visible system states, repeated exact terms, disabled actions with reasons 
and recovery actions. 
Q43 How is accessibility supported? 
Controls use visible labels, keyboard focus styles, readable text, sufficient contrast and text alongside colour-
coded status. 
Q44 What should be improved for accessibility testing? 
Run keyboard, screen-reader, zoom, contrast and responsive tests. A prototype image alone cannot prove 
accessibility. 
Q45 What happens if the price changes? 
The old terms are invalidated. The Wallet displays the updated amount and requires fresh consent. 
Q46 What happens if funds are insufficient? 
The bank declines the authorization. No ledger debit, receipt or completed order is created. 
Q47 What happens when a checkout expires? 
The stale checkout cannot proceed, reserved stock is released and the shopper must create a fresh 
checkout. 
Q48 What happens if the signature is invalid? 
The verifier rejects the request before a bank mutation, records an audit event and shows the shopper a safe 
message. 
Q49 Why does order completion happen after payment? 
The merchant must validate an approved payment result before reducing stock and completing the order. 
Q50 How is double order completion prevented? 
The backend returns the existing order when completion is repeated and reduces inventory only once. 
Q51 How many main Figma screens are there? 
There are 15 main active workflow screens. There are 37 active screens when four support screens and 
eighteen states or overlays are included. 
Q52 Why does the file contain 99 top-level frames? 
The total also contains 45 legacy scenario references, three reference-only screens and fourteen reusable 
component frames. 
Q53 Should we present the legacy scenarios? 
No. They are labelled as legacy or reference. Present the active module workflows and use the state matrix 
for exceptions. 
Q54 How many implemented workspaces are there? 
The MVP has five connected workspace views: Shopper, Secure Wallet, Merchant, Mock Bank and Audit 
Console. 
Q55 Why is Demo Admin not a sixth implemented workspace? 
Its controls are integrated into the Audit Console in the current MVP, although Figma gives Demo Admin a 
separate main screen. 
Q56 Does the MVP exactly reproduce every Figma frame? 

## Page 30

AgentPay Nexus UI UX VIVA Handbook 
Page 30 
No. It is a connected implementation baseline that follows the module structure and tokens but does not 
reproduce every Figma screen exactly. 
Q57 What frontend technology is used? 
React with TypeScript and Vite. App.tsx renders five workspace components and api.ts centralizes HTTP 
calls. 
Q58 What backend technology is used? 
FastAPI with SQLAlchemy models. The current backend is one deployment divided into five bounded API 
areas. 
Q59 What database is used? 
SQLite is the zero-setup local default. The models are PostgreSQL compatible and Docker Compose is 
configured for PostgreSQL. 
Q60 Is the system deployed on Choreo? 
Choreo is the proposed deployment target, but deployment was not validated on the machine that created 
the MVP. 
Q61 Is a real LLM connected? 
No. The Shopping Agent currently uses deterministic catalogue filtering. The UI must not claim a real model 
integration. 
Q62 Does the system process real money? 
No. Products, accounts, credentials, balances and receipts are simulated. 
Q63 Is this fully AP2 compliant? 
No. It is an AP2-oriented reference flow and does not claim complete production conformance. 
Q64 Is OIDC implemented? 
The Figma designs use demo identity and OIDC-oriented labels, but the MVP uses mock identities rather 
than a production identity provider. 
සිංහල මතක සටහන  Current project එමක් 2FA implement ෙරෙො   ැහැ. ඒෙ  future production security 
improvement එෙක්. 
Q65 Is 2FA implemented? 
No. 2FA is a proposed production security enhancement. It is not an implemented feature or an explicit 
current project requirement. 
Q66 Where would 2FA fit? 
It would sit after primary sign-in and before a protected session is established, with challenge, success, retry, 
recovery and lockout states. 
Q67 Why must we state prototype limitations? 
A Figma interaction cannot prove backend mutation, cryptographic verification, real settlement or live 
telemetry. Accurate scope improves VIVA credibility. 
Q68 How was the implementation validated? 
Four backend integration tests, one frontend component test, a TypeScript production build and a live end-to-
end browser flow passed. 
Q69 What important tests passed? 
Replay reuse, idempotency conflict, decline handling, one ledger debit, one-time order completion and 
administrator access control. 
Q70 What evidence must each team member show? 

## Page 31

AgentPay Nexus UI UX VIVA Handbook 
Page 31 
A frontend interaction, backend behavior, database or query work, validation, a test and identifiable Git 
commits or pull requests. 
Q71 How should we answer why AI created the design? 
Say the team used AI to accelerate prototyping, then validated the result against requirements, role 
boundaries, security states, implementation behavior and usability principles. 
Q72 What is the strongest design principle in this project? 
Human approval remains separate from agent assistance. The interface supports automation while 
preserving informed consent and traceability. 
  

## Page 32

AgentPay Nexus UI UX VIVA Handbook 
Page 32 
13 Live demonstration script 
Time Action What to explain 
0:00 to 1:00 Introduce the goal and five roles State that all money and identities are simulated. 
1:00 to 2:30 Shopper submits headphones under $150 Show stored intent, product match, price and stock. 
2:30 to 3:30 Select Sony and create checkout Explain Merchant validation and signed Checkout JWT. 
3:30 to 5:30 Open Secure Wallet Show exact terms, security checks and explicit approval. 
5:30 to 6:30 Open mandate evidence Explain CheckoutMandate, PaymentMandate and Trusted Surface. 
6:30 to 8:00 Run Mock Bank authorization Show deterministic checks, balance, limit and idempotency. 
8:00 to 9:00 Complete Merchant order Show one-time completion and stock reduction. 
9:00 to 10:30 Open Audit trace Follow the common trace across all components. 
10:30 to 12:00 Show scenarios B to F Explain safe rejection and duplicate reuse without running every case. 
12:00 to 13:00 Close with limitations No real payment, LLM, production keys, OIDC or 2FA. 
 
Suggested speaking script 
• This is the Shopper workspace. I enter a natural-language request and a budget. The request expresses 
intent; it does not authorize payment. 
• The Merchant returns matching products and validates current stock and price before creating a checkout.  
• The Secure Wallet is our Trusted Surface. It repeats the exact terms so the user can approve or reject with 
informed consent. 
• After approval, the system records signed mandate evidence bound to the checkout. The production credential 
model is still a team and WSO2 decision. 
• The Mock Bank performs deterministic checks. An approved request causes exactly one ledger debit and 
receipt. 
• The idempotency test proves that an identical retry returns the original result without a second debit.  
• The Merchant completes the order only after it validates the approved result, and inventory is reduced once.  
• The Audit view correlates the entire journey using trace and transaction references.  
Fallback if the live system fails 
• Do not hide the failure. State which service or dependency did not respond.  
• Use the Figma active screens to explain the intended interaction and expected state.  
• Use the implementation validation results and prepared screenshots as evidence of the previously tested flow.  
• Never claim that a static Figma interaction performed a database or payment operation.  
• Continue with the scenario matrix and explain the expected backend result for each branch.  
Fast team rehearsal 
Each member should be able to demonstrate one frontend action, name the endpoint it calls, identify the 
main database entity or query, explain the result shown in the UI and identify the audit evidence produced. 
14 Glossary and final revision checklist 
Term Meaning 
AP2 Agent Payments Protocol concepts used to structure verifiable agent-assisted payment evidence. 
Checkout JWT Merchant-signed checkout evidence containing the exact terms. 
CheckoutMandate Evidence binding the approved checkout to its exact terms and context. 

## Page 33

AgentPay Nexus UI UX VIVA Handbook 
Page 33 
Term Meaning 
PaymentMandate User-authorized payment evidence linked to the checkout and funding method. 
Trusted Surface The protected Wallet interface where exact terms are shown and consent is captured. 
Digital signature A mechanism for checking signer authenticity and detecting changed data. 
Trace ID A common identifier connecting events in one end-to-end journey. 
Transaction ID The identifier for one payment decision. 
AuditEvent A structured, append-only record of an important action or outcome. 
LedgerEntry The recorded financial effect of an approved simulated transaction. 
Idempotency key A client-supplied key that prevents the same payment from creating a second effect. 
Request fingerprint A digest used to confirm that a retry contains the same request data. 
Replay protection Controls that safely reuse or reject repeated requests. 
RBAC Role-based access control, where permissions depend on the assigned role. 
OIDC OpenID Connect, a possible production identity integration that is not implemented in the MVP. 
2FA A second authentication factor after primary sign-in; proposed but not implemented. 
Deterministic check A rule-based decision that produces the same result for the same validated inputs. 
MVP Minimum viable product: the smallest connected implementation that demonstrates the core flow. 
 
Final revision checklist 
• □ I can explain the project in 30 seconds and 60 seconds. 
• □ I know the five roles and their boundaries. 
• □ I can describe the nine-step end-to-end flow. 
• □ I know why there are 15 main screens, 37 active screens and 99 total frames.  
• □ I can explain all six scenarios A to F. 
• □ I can distinguish Figma behavior from implemented MVP behavior. 
• □ I can explain explicit consent, signatures, idempotency and audit traceability.  
• □ I can state the technologies and current test results. 
• □ I will not claim real payments, a real LLM, production OIDC, 2FA or full AP2 conformance.  
• □ I can show my own frontend, backend, database, validation, test and Git evidence.  
සිංහල මතක සටහන  අවසො මේ ෙතෙ  තෙොගන් : AI assisted the design, but the team owns the requirements, 
validation, explanation and implementation evidence. 
Source basis 
Source How it informed this handbook 
Figma AgentPay Nexus Prototypes page, active Module Workflows and state frames 
Requirements AgentOps Requirement Analysis with FR-01 to FR-17 and NFR-01 to NFR-13 
Proposal AgentPay Nexus final proposal and background research revisions 
UML Final use case, activity, class, sequence and state diagram decisions 
Implementation React/TypeScript frontend, FastAPI backend, SQLAlchemy models and tests 
Project chats Proposal, workload, UML and individual contribution discussions in the project 
  
