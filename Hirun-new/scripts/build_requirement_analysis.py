from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    KeepTogether,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents


ROOT = Path(r"C:\Users\USER\Documents\ChatGPT\proj")
OUT = ROOT / "output" / "pdf" / "AgentOps - Requirement Analysis.pdf"


FRS = [
    dict(id="FR-01", name="Mock identity and role access", desc="The system shall provide mock user, merchant, wallet, bank and administrator identities with role-appropriate access.", actors="Shopper/User; merchant, wallet and bank participants; authorized administrator", pre="Mock identities and role definitions are configured.", trigger="A participant attempts to access a protected function.", main=["Identify the requesting principal.", "Determine the assigned mock role.", "Authorize only operations permitted for that role.", "Allow the permitted interaction and retain the actor identity for audit."], alt="Reject unauthorized access and emit a structured, traceable failure event.", inputs="Mock identity, role and requested operation.", outputs="Access decision and identified actor context.", rules="BR-01, BR-15 and BR-16.", deps="None for initial access; it enables all protected flows.", accept=("a configured mock identity and role", "the identity requests a permitted or prohibited operation", "permitted access is allowed, prohibited access is rejected, and the actor is traceable"), test="Positive and negative role-access tests for all five role types.", notes="The proposal defines role-appropriate access but does not enumerate a complete permission matrix."),
    dict(id="FR-02", name="Conversational request capture", desc="The Shopping Agent shall accept a natural-language shopping request and store the original intent and constraints.", actors="Shopper/User; Shopping Agent", pre="The user has access to a shopping session.", trigger="The user submits a natural-language purchase request.", main=["Accept the original request.", "Interpret shopping criteria and constraints.", "Store the original intent without replacing it with the interpretation.", "Associate the request and constraints with the shopping session and trace."], alt="If interpretation is insufficient, the proposal does not define the clarification dialogue; the original request must still remain available.", inputs="Natural-language request and any stated constraints.", outputs="Stored original intent and structured constraints.", rules="BR-02 and BR-15.", deps="FR-01.", accept=("an authorized user and an active shopping session", "the user submits a natural-language shopping request", "the original request and extracted constraints are retained for subsequent product discovery"), test="Submit requests with budgets, quantities and preferences; inspect stored intent and constraints.", notes="The proposal does not define a mandatory constraint vocabulary or clarification policy."),
    dict(id="FR-03", name="Agent response streaming", desc="The Shopping Agent shall stream responses and display request, checkout and payment progress.", actors="Shopper/User; Shopping Agent", pre="A shopping session and end-to-end trace exist.", trigger="A long-running request, checkout or payment status changes.", main=["Receive a progress or result update.", "Associate it with the correct session and trace.", "Stream the update through the supported real-time channel.", "Display the request, checkout or payment status to the user."], alt="If real-time delivery fails, fallback or reconnection behavior is not specified.", inputs="Session status, progress event or final outcome.", outputs="Visible progress update.", rules="BR-15.", deps="FR-02 and the producing requirement for each status.", accept=("an active shopping session", "request, checkout or payment progress changes", "the user receives a correctly associated streamed update"), test="End-to-end test verifies ordered progress events and the displayed final state.", notes="WebSockets are selected, with SSE where appropriate; the exact channel per update is intentional design flexibility."),
    dict(id="FR-04", name="Product discovery", desc="The Merchant service shall search the catalogue and return matching products with merchant, price and availability data.", actors="Shopping Agent; Merchant service; Shopper/User", pre="A captured request supplies usable search criteria and the mock catalogue is available.", trigger="The Shopping Agent requests catalogue search.", main=["Receive search criteria.", "Search the mock catalogue.", "Filter or rank products against the criteria.", "Return matching products with merchant, price and availability."], alt="Return an empty or structured unavailable result when no product matches; detailed ranking behavior is unspecified.", inputs="Product criteria and constraints.", outputs="Matching product options with merchant, price and availability.", rules="BR-02 and BR-03.", deps="FR-02.", accept=("catalogue data and interpreted criteria", "the Shopping Agent requests matching products", "the Merchant returns only matching options with merchant, price and availability data"), test="Catalogue search tests cover matching, no-match and unavailable products.", notes="Ranking and recommendation strategy are design choices, not proposal requirements."),
    dict(id="FR-05", name="Price and inventory validation", desc="The Merchant service shall validate current price and available inventory before creating or approving checkout.", actors="Merchant service", pre="A product and requested quantity have been selected.", trigger="Checkout creation or approval is attempted.", main=["Read the current product price.", "Read available inventory for the requested quantity.", "Compare current values with the selected terms.", "Permit checkout processing only when price and stock are valid."], alt="Changed price or insufficient inventory prevents continuation and requires revised terms or selection.", inputs="Product, quantity and expected price.", outputs="Validation result and current terms.", rules="BR-03, BR-08 and BR-13.", deps="FR-04.", accept=("a selected product and quantity", "checkout creation or approval is requested", "current price and stock are validated deterministically before the checkout proceeds"), test="Positive stock tests plus changed-price, zero-stock and insufficient-quantity tests.", notes="The proposal requires renewed approval for changed terms but does not specify the exact restart screen."),
    dict(id="FR-06", name="Cart and checkout creation", desc="The Merchant service shall create a checkout containing item, quantity, price, merchant, total, expiry and status.", actors="Merchant service; Shopping Agent", pre="Price and inventory validation succeeds.", trigger="The user confirms an available item and quantity.", main=["Create a checkout identifier and transaction context.", "Record item, quantity, price and merchant.", "Calculate and record the total.", "Assign expiry and initial status.", "Return the checkout for trusted review."], alt="Do not create an approvable checkout when current terms are invalid.", inputs="Validated product, quantity, merchant and current price.", outputs="Checkout with all required fields.", rules="BR-03, BR-04 and BR-06.", deps="FR-05.", accept=("valid current price and sufficient inventory", "checkout creation is requested", "the resulting checkout contains item, quantity, price, merchant, total, expiry and status"), test="Schema and calculation tests verify every required checkout field.", notes="The proposal does not prescribe exact expiry duration or checkout-status enumeration."),
    dict(id="FR-07", name="Trusted purchase review", desc="The Wallet shall display the exact checkout, payment amount, merchant, expiry and constraints before requesting approval.", actors="Shopper/User; Wallet", pre="A valid checkout and associated evidence are available to the Wallet.", trigger="The Wallet receives a checkout for review.", main=["Verify that the review data belongs to the intended checkout.", "Display the exact item and payment amount.", "Display merchant, expiry and constraints.", "Request an explicit user approval or rejection."], alt="If terms are invalid, altered or expired, do not request approval; return a structured failure.", inputs="Checkout and associated evidence.", outputs="Explicit approval or rejection decision.", rules="BR-04, BR-05, BR-07 and BR-13.", deps="FR-01, FR-06 and FR-10 for evidence verification.", accept=("a valid checkout presented to the Wallet", "the user reviews the purchase", "all exact terms are visible before an explicit approval or rejection is captured"), test="UI and accessibility tests verify every term, keyboard operation and both decisions.", notes="The proposal defines the Wallet as the trusted review surface but leaves visual design to implementation."),
    dict(id="FR-08", name="Checkout evidence", desc="The system shall bind the approved merchant checkout to a verifiable Checkout Mandate or equivalent AP2 checkout evidence.", actors="Merchant service; Wallet; receiving components", pre="Current checkout terms are valid and a merchant-signed checkout evidence object can be created.", trigger="The checkout enters the approval flow.", main=["Create or receive AP2-compatible checkout evidence.", "Bind the evidence to the specific checkout and merchant terms.", "Sign or otherwise make the evidence verifiable.", "Present and verify it as part of approval and payment processing."], alt="Reject evidence that is altered, expired, unbound or unverifiable.", inputs="Checkout fields, merchant identity, schema version and expiry.", outputs="Verifiable Checkout Mandate or equivalent AP2 checkout evidence.", rules="BR-06, BR-07 and BR-13.", deps="FR-05, FR-06, FR-07 and FR-10.", accept=("a validated merchant checkout", "checkout evidence is produced", "the evidence is verifiably bound to the exact checkout and accepted only when valid"), test="Signature, expiry, identity, binding and alteration fixtures.", notes="The phrase 'or equivalent AP2 checkout evidence' preserves protocol flexibility; protocol version must be pinned before implementation."),
    dict(id="FR-09", name="Payment mandate", desc="The Wallet shall create and sign payment evidence bound to the approved checkout and selected mock credential.", actors="Shopper/User; Wallet", pre="The user explicitly approved the exact checkout and selected mock credential.", trigger="Approval is confirmed.", main=["Record the approval decision.", "Bind payment evidence to the approved checkout.", "Reference the selected mock credential without exposing secret material.", "Sign the Payment Mandate and send it for authorization."], alt="Do not create a Payment Mandate after rejection, expiry or changed terms.", inputs="Approval, checkout binding, mock credential reference and constraints.", outputs="Signed Payment Mandate.", rules="BR-05, BR-06, BR-07 and BR-13.", deps="FR-07, FR-08 and FR-10.", accept=("an approved, valid checkout and selected mock credential", "the Wallet creates payment evidence", "a signed Payment Mandate is bound to that checkout and credential"), test="Positive signing and negative rejection/changed-term tests.", notes="Cryptographic library and key-storage details are design decisions constrained by NFR-01 and NFR-12."),
    dict(id="FR-10", name="Mandate verification", desc="Receiving components shall verify schema version, signature, expiry, checkout binding, participant identity and applicable constraints.", actors="Merchant service; Wallet; Mock Bank; other receiving components", pre="A receiving component obtains Checkout Mandate or Payment Mandate evidence.", trigger="Evidence is received before a protected state change.", main=["Validate the schema version.", "Verify the digital signature.", "Check expiry.", "Validate checkout binding.", "Verify participant identity and applicable constraints.", "Permit the next state change only if every required check succeeds."], alt="Reject invalid, altered, expired, unauthorized or unbound evidence with a structured outcome.", inputs="Mandate/evidence, checkout, identities and constraints.", outputs="Verification result and reason when invalid.", rules="BR-07, BR-08 and BR-15.", deps="FR-01, FR-08 and FR-09.", accept=("received mandate evidence", "verification is executed", "all required checks run deterministically and any failed check prevents the protected action"), test="Parameterized positive and negative verification tests for every required check.", notes="The proposal does not define the exact error-code catalogue."),
    dict(id="FR-11", name="Payment execution", desc="The Mock Bank shall check mock account status, balance, limits and duplicate identifiers before authorizing or declining payment.", actors="Mock Bank; Wallet", pre="A valid Payment Mandate and idempotency identifier are received.", trigger="The Wallet requests payment authorization.", main=["Verify the Payment Mandate.", "Detect a duplicate identifier.", "Check mock account status.", "Check balance and transaction limits.", "Produce one authorization, decline or pending decision."], alt="Decline invalid account, insufficient funds or limit failure; return the stored result for a duplicate; return pending when a decision is unavailable.", inputs="Payment Mandate, account reference, amount and idempotency key.", outputs="Payment decision and reason/status.", rules="BR-08, BR-09 and BR-10.", deps="FR-09 and FR-10.", accept=("a valid Payment Mandate and mock account", "authorization is requested", "account status, balance, limits and duplication are checked before one decision is returned"), test="Approved, inactive-account, insufficient-funds, limit, duplicate and pending cases.", notes="The proposal does not define retry rules after pending."),
    dict(id="FR-12", name="Ledger and receipts", desc="The Mock Bank shall record the decision and ledger entry and return a receipt or structured rejection result.", actors="Mock Bank; Merchant service; Wallet", pre="Payment execution reaches a decision or recognized pending outcome.", trigger="The Mock Bank finalizes the current payment attempt.", main=["Record the decision once.", "For approval, create one ledger entry and receipt.", "For failure, create a structured rejection result.", "Return the receipt, rejection or pending status to the caller."], alt="A duplicate request returns the previously stored result without a second ledger entry.", inputs="Payment decision, transaction ID, amount and reason/status.", outputs="Ledger entry where applicable; receipt or structured rejection/pending result.", rules="BR-10, BR-14 and BR-15.", deps="FR-11 and FR-14.", accept=("a payment decision", "the attempt is finalized", "one decision is recorded and the caller receives a receipt or structured rejection result without duplicate ledger effects"), test="Ledger cardinality and response-schema tests for all decision paths.", notes="Exact rejection fields and receipt layout are not specified."),
    dict(id="FR-13", name="Order completion", desc="The Merchant shall update order and inventory state only after receiving a valid payment result.", actors="Merchant service", pre="An order/checkout exists and a payment result is received.", trigger="The Merchant receives payment outcome data.", main=["Validate the payment result and transaction association.", "If approved, complete the order.", "Reduce inventory within the confirmed transaction.", "If declined/invalid, reject or leave the order incomplete; if pending, retain pending status."], alt="Invalid, declined or pending results must not complete the order or reduce inventory.", inputs="Payment result, receipt/reason, checkout/order and transaction ID.", outputs="Completed, rejected/incomplete or pending order state; updated inventory only for valid approval.", rules="BR-11, BR-12 and BR-15.", deps="FR-10, FR-11 and FR-12.", accept=("an existing order and payment result", "the Merchant processes the result", "only a valid approved result completes the order and updates inventory"), test="Order and inventory assertions for approved, declined, invalid and pending results.", notes="Follow-on behavior after pending is not defined."),
    dict(id="FR-14", name="Audit event collection", desc="Every component shall emit structured events containing trace, transaction, actor, action, timestamp and outcome data.", actors="All five system components; Audit service", pre="A critical action or state transition occurs.", trigger="The component performs or rejects a traceable operation.", main=["Create a structured event.", "Populate trace ID, transaction ID, actor, action, timestamp and outcome.", "Send or persist it through the audit capability.", "Retain it as immutable or append-only evidence."], alt="Event-delivery failure handling is not fully specified; observability must expose the failure.", inputs="Operation context and outcome.", outputs="Structured audit event.", rules="BR-15.", deps="Cross-cutting dependency on FR-02 through FR-13, FR-16 and FR-17.", accept=("a critical transition in any component", "the transition succeeds or fails", "a complete structured event is recorded with all six required data categories"), test="Field-completeness and append-only event tests correlated across an end-to-end trace.", notes="The proposal does not define retention duration or event transport."),
    dict(id="FR-15", name="Audit and monitoring dashboard", desc="The Audit service shall provide searchable transaction timelines, verification results, errors and component health information.", actors="Authorized administrator/team member; Audit service", pre="Audit events and health signals are available.", trigger="An authorized operator opens the dashboard or performs a search.", main=["Accept trace, transaction or relevant search criteria.", "Build the correlated transaction timeline.", "Display verification results and errors.", "Display component health information."], alt="When data is unavailable, show a clear absence or diagnostic state; exact behavior is unspecified.", inputs="Search criteria, structured events and health data.", outputs="Search results, transaction timeline, verification/error details and service health.", rules="BR-01 and BR-15.", deps="FR-01 and FR-14.", accept=("authorized access and collected audit data", "an operator searches or views system status", "the dashboard returns correlated timelines, verification results, errors and component health"), test="Search-by-trace/transaction and injected-health/error scenarios.", notes="Search filters, health thresholds and retention period are design details."),
    dict(id="FR-16", name="Failure-safe rejection", desc="The system shall reject expired evidence, altered checkout data, invalid signatures, insufficient funds, duplicate execution and unauthorized access.", actors="All receiving components; Shopper/User; administrator", pre="A protected action or payment attempt is presented.", trigger="A required validation or authorization check fails, or a duplicate is detected.", main=["Detect the supported failure deterministically.", "Prevent the prohibited state change or duplicate side effect.", "Return a structured rejection or the stored duplicate result as applicable.", "Emit a traceable audit event and display an understandable status."], alt="Recovery after rejection is defined only where renewed approval is required for changed terms; other recovery is unspecified.", inputs="Identity, evidence, checkout, account, balance, limits and idempotency data.", outputs="Safe rejection, stored duplicate result or pending status; no prohibited side effect.", rules="BR-01, BR-07, BR-10, BR-13, BR-14 and BR-15.", deps="FR-01, FR-05, FR-10, FR-11, FR-12 and FR-14.", accept=("any listed failure condition", "the protected operation is attempted", "the system rejects or safely reuses the prior result, prevents invalid side effects and records the outcome"), test="Negative suite for every named failure condition.", notes="The word 'reject' for duplicate execution means preventing a second execution; FR-11/NFR-05 require reuse of the stored result."),
    dict(id="FR-17", name="Administrative demo controls", desc="Authorized team members shall be able to reset mock data, inspect service status and prepare reproducible demonstration scenarios.", actors="Authorized team member/administrator", pre="The operator has the appropriate mock administrator role.", trigger="A demonstration setup, reset or service inspection is requested.", main=["Authorize the administrative operation.", "Reset supported mock data when requested.", "Inspect service status.", "Prepare a reproducible scenario and record administrative actions."], alt="Reject non-authorized requests; behavior for partial reset failure is not specified.", inputs="Administrative command and scenario/reset parameters.", outputs="Reset confirmation, service status and reproducible scenario state.", rules="BR-01, BR-15 and BR-16.", deps="FR-01, FR-14 and FR-15.", accept=("an authorized team member", "reset, status inspection or scenario preparation is requested", "the selected demo control completes reproducibly and is not available to unauthorized identities"), test="Role-negative test plus repeatable reset and scenario execution test.", notes="The proposal does not define the exact reset scope or scenario format."),
]


NFRS = [
    dict(id="NFR-01", quality="Security", meaning="Deployed communication uses TLS, secrets remain outside source control, and authorization follows least privilege.", why="The system exchanges identity and signed payment evidence across trust boundaries.", areas="All deployed interfaces, configuration and role access.", target="100% of deployed communication uses TLS; zero secrets in source control; permissions limited to required operations.", validation="TLS/configuration inspection, repository secret scan and role-negative tests.", failure="Any plaintext deployed channel, committed secret or excessive privilege.", fr="FR-01, FR-08 to FR-12, FR-16 and FR-17.", impl="OIDC/OAuth 2.0, signatures, TLS and RBAC are selected technologies; exact provider and secret store remain design choices."),
    dict(id="NFR-02", quality="Deterministic controls", meaning="Price, inventory, mandate, signature, expiry, balance and payment-state decisions are executed by application code rather than solely by an LLM.", why="Payment safety must not depend on probabilistic model output.", areas="Merchant validation, mandate verification, Mock Bank decisions and order state changes.", target="Every listed decision has a deterministic code path and repeatable test result.", validation="Unit/negative tests and code review proving the LLM cannot bypass decision functions.", failure="A listed decision is accepted solely because of model output.", fr="FR-05, FR-08 to FR-13 and FR-16.", impl="Keep the LLM provider-neutral and outside authorization logic."),
    dict(id="NFR-03", quality="Auditability", meaning="Each critical state transition produces immutable or append-only audit evidence linked by trace and transaction IDs.", why="The purchase and authorization chain must be reconstructable.", areas="All components and the Audit service.", target="One complete audit event for every critical transition, with immutable/append-only retention behavior.", validation="End-to-end trace reconciliation and mutation-prevention tests.", failure="A critical transition is missing, uncorrelated or mutable.", fr="FR-14, FR-15 and all critical business-flow FRs.", impl="Structured logs and an audit-event store are selected."),
    dict(id="NFR-04", quality="Performance", meaning="The non-LLM API path must meet a measurable response target under the stated demonstration load.", why="Interactive review and payment progress require predictable service responsiveness.", areas="Non-LLM APIs across all services.", target="At 25 concurrent demo users, at least 95% of non-LLM API requests complete within 2 seconds in the test environment.", validation="Locust load test with percentile report and 25 concurrent users.", failure="Fewer than 95% complete within 2 seconds under the defined test.", fr="FR-03 to FR-17 where non-LLM APIs are used.", impl="LLM latency is explicitly excluded from this target."),
    dict(id="NFR-05", quality="Reliability and idempotency", meaning="Repeating a payment request with the same idempotency key must not create a second ledger entry or duplicate order completion.", why="Retries and duplicate delivery must not charge or fulfill twice.", areas="Mock Bank, ledger, payment result and Merchant order completion.", target="Exactly one ledger effect and at most one order completion per idempotency key.", validation="Concurrent and sequential duplicate-request tests.", failure="Any repeated key creates a second ledger entry or completion.", fr="FR-11, FR-12, FR-13 and FR-16.", impl="Persist and return the prior decision/result for duplicates."),
    dict(id="NFR-06", quality="Data integrity", meaning="Transactions and constraints prevent negative balances, invalid state changes and inventory reduction without confirmed payment.", why="Financial and order records must remain mutually consistent.", areas="Account, ledger, order, inventory and transaction state.", target="Zero prohibited state or balance/inventory outcomes in transactional and negative tests.", validation="Database constraint, rollback, concurrency and state-transition tests.", failure="Negative balance, illegal transition or unconfirmed inventory reduction.", fr="FR-05, FR-11, FR-12, FR-13 and FR-16.", impl="PostgreSQL transactional constraints are selected."),
    dict(id="NFR-07", quality="Recoverability", meaning="Managed deployment is health checked and the documented local fallback can restore the complete demo environment within 10 minutes.", why="The project must remain demonstrable if managed access is delayed or unavailable.", areas="Deployment, data setup, service health and operating documentation.", target="Complete Docker Compose demo restoration within 10 minutes; health checks on managed deployment.", validation="Timed clean-environment restoration drill and health-check verification.", failure="The complete demo cannot be restored within 10 minutes or required health checks are absent.", fr="FR-15 and FR-17; indirectly all runtime FRs.", impl="WSO2 Choreo is primary; Docker Compose is the defined fallback."),
    dict(id="NFR-08", quality="Usability and accessibility", meaning="The human-present flow clearly displays purchase terms and decision status with keyboard-accessible controls and readable errors.", why="Explicit, informed user control is a central project goal.", areas="Shopping, trusted review, approval, payment result and errors.", target="Item, merchant, price, expiry, constraints and status are visible; controls are keyboard accessible; errors are readable.", validation="Task-based usability review, keyboard-only walkthrough and UI assertions.", failure="A required term/status is hidden, a core control is not keyboard accessible, or an error is unclear.", fr="FR-03, FR-07, FR-12, FR-15 and FR-16.", impl="React, TypeScript and Tailwind CSS are selected for responsive interfaces."),
    dict(id="NFR-09", quality="Maintainability", meaning="The components use documented interfaces, modular code, review and automated tests, with a coverage target for critical backend logic.", why="Five owners must integrate and evolve independent components safely.", areas="All source code, interfaces, tests and review workflow.", target="Critical backend logic targets at least 75% statement coverage; documented interfaces and code review are required.", validation="Coverage report, interface documentation check and review history.", failure="Critical coverage is below target or required interface/review/test evidence is absent.", fr="Supports all FRs.", impl="Ruff, mypy, TypeScript compiler, ESLint, Prettier, pytest, Vitest and Playwright are selected tools."),
    dict(id="NFR-10", quality="Portability", meaning="The application runs on the managed target and locally on supported Windows or Linux machines.", why="The team needs both managed delivery and reproducible local operation.", areas="Packaging, configuration and deployment.", target="Successful WSO2 Choreo deployment and successful Docker Compose startup on supported Windows or Linux development machines.", validation="Deployment smoke tests in both target modes.", failure="The application cannot run in either required mode.", fr="All runtime FRs; particularly FR-17 for reproducible demonstration.", impl="Each component supplies a Dockerfile, health check and configuration."),
    dict(id="NFR-11", quality="Interoperability", meaning="Inter-component payloads follow versioned JSON schemas and documented REST, A2A or MCP interaction patterns.", why="Independent components and protocols must exchange compatible evidence and results.", areas="Every inter-component API and message.", target="All payloads validate against pinned, versioned schemas and documented interaction contracts.", validation="Contract/schema tests and interface-document review.", failure="An exchanged payload violates its declared schema/version or lacks a documented pattern.", fr="FR-03 to FR-15.", impl="The proposal intentionally leaves the exact REST/A2A/MCP allocation to interface design; versions must be pinned."),
    dict(id="NFR-12", quality="Privacy", meaning="Only mock data is used, disclosures are minimized, and credentials, private keys and complete tokens never appear in logs.", why="Even a reference system should demonstrate safe handling of identity and credential material.", areas="Data fixtures, logs, audit events, errors and credentials.", target="100% mock data; zero credential, private-key or complete-token leakage in logs.", validation="Fixture review, log scanning and negative security tests.", failure="Real sensitive data is used or prohibited material appears in logs.", fr="FR-01, FR-09, FR-14, FR-15 and FR-17.", impl="Credential references may be stored; secret values must not be logged or committed."),
    dict(id="NFR-13", quality="Observability", meaning="Every request carries a trace ID and the system exposes structured logs, service health and transaction status sufficient for diagnosis.", why="End-to-end failures cross multiple components and require correlation.", areas="All requests, logs, health endpoints, status updates and audit views.", target="Every request has a trace ID; diagnostic data can reconstruct the failing component and transaction state.", validation="Trace-propagation tests, injected failure walkthrough and dashboard inspection.", failure="A request cannot be correlated or a failure cannot be diagnosed from exposed data.", fr="FR-03, FR-14, FR-15 and FR-16.", impl="Structured logs, metrics and trace IDs are selected."),
]


BR_ROWS = [
    ("BR-01", "Only identities with the required mock role may perform a protected operation.", "FR-01, FR-15 to FR-17; NFR-01", "Preserves role-appropriate access and least privilege."),
    ("BR-02", "The original shopping intent and its constraints remain associated with the session.", "FR-02 to FR-04", "Preserves the relationship between request and later choices."),
    ("BR-03", "Current price and sufficient inventory must be validated before checkout creation or approval.", "FR-05, FR-06; NFR-02", "Prevents stale or unavailable terms."),
    ("BR-04", "The Wallet must show exact item, merchant, amount, expiry and constraints before approval.", "FR-07; NFR-08", "Enables informed consent."),
    ("BR-05", "Explicit approval must precede creation of Payment Mandate evidence.", "FR-07, FR-09", "Prevents payment authority from being inferred from shopping intent."),
    ("BR-06", "Checkout and payment evidence must be bound to the exact approved checkout.", "FR-08, FR-09", "Prevents substitution of terms."),
    ("BR-07", "Schema, signature, expiry, identity, checkout binding and applicable constraints must verify before protected processing.", "FR-08 to FR-10, FR-16", "Maintains evidence integrity."),
    ("BR-08", "Price, stock, mandate, signature, expiry, balance and state decisions are deterministic application decisions.", "FR-05, FR-10, FR-11; NFR-02", "Prevents LLM override of safety controls."),
    ("BR-09", "The Mock Bank checks account status, balance, limits and idempotency before deciding payment.", "FR-11", "Defines payment authorization conditions."),
    ("BR-10", "One idempotency key produces no more than one ledger effect and order completion.", "FR-11 to FR-13; NFR-05", "Prevents duplicate execution."),
    ("BR-11", "An order may complete only after a valid approved payment result.", "FR-13; NFR-06", "Links fulfillment to confirmed payment."),
    ("BR-12", "Inventory must not be reduced without confirmed payment.", "FR-13; NFR-06", "Protects stock integrity."),
    ("BR-13", "Changed terms require renewed approval.", "FR-05, FR-07 to FR-09, FR-16", "Maintains consent to the actual terms."),
    ("BR-14", "Failures return a structured rejection or pending state without prohibited side effects.", "FR-11, FR-12, FR-16", "Creates safe and diagnosable outcomes."),
    ("BR-15", "Every critical transition records actor, time, trace, transaction, action and outcome.", "FR-14, FR-15; NFR-03, NFR-13", "Enables reconstruction and diagnosis."),
    ("BR-16", "Only simulated identities, products and funds are used.", "Scope; FR-01, FR-17; NFR-12", "Keeps the project a safe reference implementation."),
]


DATA_ROWS = [
    ("Mock Identity and Role", "Authenticate and authorize participants", "Demo setup/admin", "All components", "Principal ID, role, status", "Known role; permitted action", "Yes - configuration/account state"),
    ("Shopping Session", "Retain end-to-end conversational context", "Shopping Agent", "Shopping Agent, UI, Audit", "Session ID, original intent, constraints, status, trace ID", "Session/trace uniqueness", "Yes"),
    ("Shopping Request", "Capture the user's original intent", "Shopper/User", "Shopping Agent, Merchant search", "Original text and constraints", "Input validation and trace association", "Yes"),
    ("Product", "Represent catalogue choices", "Merchant", "Agent, checkout", "ID, merchant, price, stock, availability", "Current price and stock", "Yes"),
    ("Checkout", "State the exact purchase terms", "Merchant", "Agent, Wallet, mandates, order", "Item, quantity, price, merchant, total, expiry, status", "Totals, expiry and current terms", "Yes"),
    ("Checkout Mandate", "Provide verifiable checkout evidence", "Merchant/system", "Wallet, Merchant, Mock Bank where applicable", "Schema, signature, expiry, checkout hash, identities, constraints", "Schema, signature, expiry, binding, identity", "Yes - evidence metadata"),
    ("Payment Mandate", "Carry explicit payment authority", "Wallet", "Mock Bank, Wallet", "Credential reference, approval, amount/constraints, checkout binding, signature", "Signature, expiry, binding, identity and constraints", "Yes - evidence metadata"),
    ("Mock Account", "Support simulated authorization", "Mock Bank/demo setup", "Mock Bank", "Account status, balance and limits", "Non-negative balance and active/limit rules", "Yes"),
    ("PaymentTransaction", "Record one payment attempt and result", "Mock Bank", "Wallet, Merchant, Audit", "Transaction ID, idempotency key, amount, status, reason, receipt ID", "Valid lifecycle and idempotency", "Yes"),
    ("Ledger Entry", "Record approved mock financial effect", "Mock Bank", "Mock Bank, Audit", "Transaction, amount, decision and time", "Exactly-once effect; balance integrity", "Yes - append-only/transactional"),
    ("Receipt or Rejection Result", "Return a structured payment outcome", "Mock Bank", "Wallet, Merchant, User", "Status, transaction, receipt/reason", "Authentic association and valid status", "Yes where required for audit"),
    ("Order", "Track fulfillment outcome", "Merchant", "Merchant, User, Audit", "Order ID, checkout/transaction link, status, total", "Only valid payment can complete", "Yes"),
    ("Inventory State", "Track available quantities", "Merchant", "Search, checkout and order completion", "Product and quantity", "No unconfirmed reduction; no invalid quantity", "Yes"),
    ("Audit Event", "Provide immutable transition evidence", "Every component", "Audit service/dashboard", "Trace, transaction, actor, action, timestamp, outcome", "Required fields and append-only behavior", "Yes"),
    ("Service Health/Metric", "Support diagnosis and monitoring", "Each component/platform", "Audit dashboard/operator", "Service status and diagnostic measurements", "Freshness/availability criteria are unspecified", "Yes or queryable operational state"),
]


FAIL_ROWS = [
    ("Unauthorized access", "Role/permission validation", "Reject the operation with a clear status", "FR-01, FR-16; NFR-01", "Record actor, action and rejection", "No automatic recovery specified; use an authorized identity."),
    ("Product unavailable or insufficient inventory", "Current inventory validation", "Prevent checkout/approval and show unavailable or changed terms", "FR-04 to FR-06, FR-16", "Record validation outcome", "User may revise selection; exact loop is not specified."),
    ("Price or checkout terms changed", "Current-term and binding validation", "Prevent use of stale terms and require renewed approval", "FR-05, FR-07 to FR-10, FR-16", "Record old/new validation outcome without leaking secrets", "Exact restart point is not fully specified."),
    ("Expired evidence", "Expiry verification", "Reject the mandate/evidence", "FR-10, FR-16", "Record evidence type and rejection reason", "Recovery behavior is not fully specified in the proposal."),
    ("Altered checkout or binding failure", "Hash/binding comparison", "Reject and prevent payment/order state change", "FR-08 to FR-10, FR-16", "Record tamper/binding failure", "Recovery behavior is not fully specified in the proposal."),
    ("Invalid signature or participant identity", "Signature and identity verification", "Reject and prevent protected processing", "FR-10, FR-16; NFR-01", "Record verification failure without secrets", "Recovery behavior is not fully specified in the proposal."),
    ("Inactive account, insufficient funds or limit failure", "Mock Bank deterministic account checks", "Decline payment and return structured result", "FR-11, FR-12, FR-16", "Record decision and reason", "A new attempt may require changed conditions; retry rules are unspecified."),
    ("Duplicate payment request", "Idempotency-key lookup", "Return the stored result and create no second ledger/order effect", "FR-11 to FR-13, FR-16; NFR-05", "Record duplicate detection", "Safe replay is defined; no second execution occurs."),
    ("Pending/decision unavailable", "Mock Bank cannot produce a final decision", "Return pending status and keep the order pending", "FR-11 to FR-13", "Record pending outcome", "Recovery behavior is not fully specified in the proposal."),
    ("Audit/health information unavailable", "Event or health query failure", "Expose a diagnosable unavailable state", "FR-14, FR-15; NFR-13", "Record the operational failure where possible", "Detailed recovery is unspecified; deployment fallback is covered by NFR-07."),
]


AMBIG_ROWS = [
    ("Behavior after a Pending payment result", "Genuine Ambiguity", "Order remains pending for the modeled attempt, but retry, timeout and cancellation are undefined.", "Define ownership, timeout and allowed next actions.", "NO for baseline demonstration; YES before production-like retry design."),
    ("Exact restart point after changed terms", "Genuine Ambiguity", "Renewed approval is required, but the proposal does not identify which prior state is re-entered.", "Specify whether a new checkout/evidence pair is created before Wallet review.", "NO, provided implementation documents a consistent safe loop."),
    ("WebSockets versus SSE", "Intentional Flexibility", "Both are listed; selection affects frontend transport but not required user-visible behavior.", "Record the chosen channel per event stream in interface design.", "NO"),
    ("Checkout Mandate or equivalent AP2 evidence", "Intentional Flexibility", "The evidence representation may vary with the pinned AP2 version.", "Pin the protocol version and document the schema used.", "NO, but version pinning is required before interface freeze."),
    ("User-absent purchasing", "Stretch/Future Requirement", "It is explicitly outside the accepted baseline until baseline completion.", "Treat as a separate future requirement with additional consent and security analysis.", "NO"),
    ("Protocol versions", "Intentional Flexibility", "AP2, A2A and MCP versions are not fixed in the proposal; selecting them is a future design decision.", "Pin compatible versions before implementation and contract tests.", "YES for detailed interface implementation, not for requirements analysis."),
    ("Structured rejection and receipt fields", "Genuine Ambiguity", "The required outcome is clear, but the exact response schema is not.", "Define codes, reason fields, retryability and correlation identifiers.", "NO for architecture; YES before API contract completion."),
    ("Audit retention duration and event transport", "Out-of-Scope Detail", "Append-only behavior is required, but transport and retention period are unspecified.", "Choose during technical design and document operational limits.", "NO"),
    ("Exact OIDC provider and key/secret store", "Intentional Flexibility", "This is normal design flexibility: security outcomes are specified, while provider and storage products are not.", "Select managed or local tools that satisfy NFR-01 and NFR-12.", "NO"),
]


UML_NAMES = {
    "AD": "Activity Diagram",
    "CD": "Class Diagram",
    "SD": "Sequence Diagram",
    "PT-SM": "PaymentTransaction State Diagram",
    "O-SM": "Order State Diagram",
    "CM-SM": "CheckoutMandate State Diagram",
}


TRACE = {
    "FR-01": ("Shopper/User; Administrator", "Authenticate and authorize", "AD, CD", "NFR-01, NFR-12"),
    "FR-02": ("Shopper/User", "Capture shopping request", "AD, CD, SD", "NFR-13"),
    "FR-03": ("Shopper/User", "Stream progress", "AD, CD, SD", "NFR-04, NFR-08, NFR-13"),
    "FR-04": ("Shopping Agent; Merchant", "Discover products", "AD, CD, SD", "NFR-02, NFR-11"),
    "FR-05": ("Merchant", "Validate price and inventory", "AD, CD, SD", "NFR-02, NFR-06"),
    "FR-06": ("Merchant", "Create checkout", "AD, CD, SD", "NFR-06, NFR-11"),
    "FR-07": ("Shopper/User; Wallet", "Review and approve exact terms", "AD, CD, SD, CM-SM", "NFR-08"),
    "FR-08": ("Merchant; Wallet", "Create/bind checkout evidence", "AD, CD, SD, CM-SM", "NFR-01, NFR-02, NFR-11"),
    "FR-09": ("Shopper/User; Wallet", "Create Payment Mandate", "AD, CD, SD, PT-SM", "NFR-01, NFR-12"),
    "FR-10": ("Receiving components", "Verify mandates", "AD, CD, SD, PT-SM, CM-SM", "NFR-01, NFR-02"),
    "FR-11": ("Mock Bank", "Authorize/decline/pending", "AD, CD, SD, PT-SM", "NFR-02, NFR-05, NFR-06"),
    "FR-12": ("Mock Bank", "Record and return result", "AD, CD, SD, PT-SM", "NFR-03, NFR-05, NFR-06"),
    "FR-13": ("Merchant", "Update order/inventory", "AD, CD, SD, O-SM", "NFR-05, NFR-06"),
    "FR-14": ("All components; Audit service", "Emit structured events", "AD, CD, SD", "NFR-03, NFR-12, NFR-13"),
    "FR-15": ("Administrator/team member", "Search timelines and health", "AD, CD", "NFR-03, NFR-08, NFR-13"),
    "FR-16": ("All actors/components", "Reject unsafe operations", "AD, SD, PT-SM, O-SM, CM-SM", "NFR-01, NFR-02, NFR-05, NFR-06"),
    "FR-17": ("Administrator/team member", "Reset and prepare demo", "CD (access concept only)", "NFR-01, NFR-07, NFR-10, NFR-12"),
}


VALIDATION_OVERRIDES = {
    "FR-03": ("YES", "PARTIAL", "YES", "Channel/reconnection allocation is intentionally open."),
    "FR-08": ("YES", "PARTIAL", "YES", "'Equivalent AP2 evidence' depends on the pinned version."),
    "FR-12": ("YES", "PARTIAL", "YES", "Receipt and rejection schemas require interface detail."),
    "FR-15": ("YES", "PARTIAL", "YES", "Search filters, retention and health thresholds are unspecified."),
    "FR-17": ("YES", "PARTIAL", "YES", "Reset scope and scenario format are unspecified."),
    "NFR-07": ("YES", "PARTIAL", "YES", "Restore target is measurable; exact readiness checklist must be documented."),
    "NFR-11": ("YES", "PARTIAL", "YES", "Protocol allocation is intentional flexibility; schemas must be pinned."),
    "NFR-12": ("YES", "PARTIAL", "PARTIAL", "Zero secret leakage is testable; 'minimize disclosures' needs a data policy."),
    "NFR-13": ("YES", "PARTIAL", "YES", "Diagnostic sufficiency needs a documented failure checklist."),
}


USE_CASES = [
    ("Access the Demo by Role", "Shopper/User or authorized team member", "Enter only role-permitted functions", "Mock identity exists", "Actor signs in", "Identify role; check permission; open permitted surface", "Unauthorized role is rejected", "Authorized session or rejection", "FR-01, FR-16, FR-17"),
    ("Submit Shopping Request", "Shopper/User", "Start an agent-assisted purchase", "Authorized shopping session", "User submits natural language", "Capture original request; derive/store constraints; start trace; stream acknowledgement", "Insufficient interpretation is an unspecified clarification case", "Stored intent and constraints", "FR-02, FR-03"),
    ("Discover Products", "Shopping Agent", "Return matching product options", "Request criteria exist", "Agent queries Merchant", "Search catalogue; return merchant, price and availability; display options", "No match or unavailable product", "Options or unavailable result", "FR-04"),
    ("Validate Selection and Create Checkout", "Merchant service", "Create exact current purchase terms", "Product and quantity selected", "Checkout requested", "Validate current price/stock; calculate total; set expiry/status; create checkout", "Changed price or insufficient stock prevents checkout", "Valid checkout", "FR-05, FR-06"),
    ("Review and Approve Purchase", "Shopper/User", "Give informed approval or rejection", "Valid checkout/evidence at Wallet", "Wallet presents review", "Verify evidence; show exact terms; obtain explicit decision", "Invalid/expired evidence or user rejection", "Approval or rejection", "FR-07, FR-08, FR-10, FR-16"),
    ("Create Checkout Mandate", "Merchant service/system", "Bind verifiable evidence to checkout", "Validated checkout", "Checkout enters approval flow", "Create AP2 evidence; bind exact checkout; sign; provide to Wallet", "Altered, expired or unbound evidence rejected", "Checkout Mandate", "FR-08, FR-10"),
    ("Create Payment Mandate", "Wallet", "Represent explicit payment authority", "User approved valid checkout", "Approval confirmed", "Bind checkout and mock credential; sign payment evidence; submit", "No mandate after rejection/changed terms", "Payment Mandate", "FR-09, FR-10"),
    ("Verify Mandate", "Receiving component", "Accept only valid evidence", "Evidence received", "Protected action requested", "Check schema, signature, expiry, binding, identity and constraints", "Any failed check returns structured rejection", "Valid/invalid result", "FR-10, FR-16"),
    ("Execute Mock Payment", "Mock Bank", "Produce one safe payment decision", "Valid Payment Mandate", "Authorization requested", "Check duplicate, account, balance and limits; decide approved/declined/pending", "Duplicate returns prior result; other failures decline/pending", "Payment decision", "FR-11, FR-16"),
    ("Record Ledger and Return Result", "Mock Bank", "Persist and communicate decision", "Payment decision exists", "Attempt finalizes", "Record decision; create one ledger entry/receipt on approval; return result", "Structured rejection or pending", "Receipt/rejection/pending", "FR-12"),
    ("Complete Order", "Merchant service", "Fulfill only confirmed payment", "Order and payment result exist", "Merchant receives result", "Validate result; complete/update inventory only if approved; otherwise reject/pending", "Invalid, declined or pending cannot complete", "Order status and inventory outcome", "FR-13"),
    ("Review Audit and Health", "Authorized administrator/team member", "Diagnose a transaction or service", "Events/health data exist", "Operator searches or opens dashboard", "Correlate by trace/transaction; show verification, errors and health", "Unavailable data shown clearly; exact handling unspecified", "Timeline/diagnostic view", "FR-14, FR-15"),
    ("Reset and Prepare Demo", "Authorized team member", "Create a repeatable demonstration state", "Administrator role", "Reset/scenario command", "Authorize; reset mock data; inspect health; prepare scenario; audit action", "Unauthorized or partial failure", "Reproducible demo state", "FR-17"),
]


class FormalDocTemplate(BaseDocTemplate):
    def __init__(self, filename, styles):
        super().__init__(filename, pagesize=A4, leftMargin=22*mm, rightMargin=22*mm, topMargin=22*mm, bottomMargin=20*mm, title="AgentOps - Requirement Analysis", author="AgentOps - Group 30")
        self.styles_ref = styles
        frame = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="body")
        self.addPageTemplates(PageTemplate(id="formal", frames=frame, onPage=self.draw_header_footer))

    def draw_header_footer(self, canv, doc):
        canv.saveState()
        canv.setFillColor(colors.white)
        canv.rect(0, 0, A4[0], A4[1], fill=1, stroke=0)
        if doc.page > 1:
            canv.setFont("Times-Roman", 8)
            canv.setFillColor(colors.black)
            canv.drawString(self.leftMargin, A4[1] - 12*mm, "AgentOps / AgentPay - Nexus - Requirement Analysis")
            canv.drawRightString(A4[0] - self.rightMargin, 11*mm, f"Page {doc.page}")
            canv.setStrokeColor(colors.HexColor("#888888"))
            canv.setLineWidth(0.4)
            canv.line(self.leftMargin, 15*mm, A4[0]-self.rightMargin, 15*mm)
        canv.restoreState()

    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph):
            name = flowable.style.name
            if name in ("Heading1", "Heading2"):
                level = 0 if name == "Heading1" else 1
                text = flowable.getPlainText()
                key = f"h{level}-{self.seq.nextf('heading')}"
                self.canv.bookmarkPage(key)
                self.canv.addOutlineEntry(text, key, level=level, closed=False)
                self.notify("TOCEntry", (level, text, self.page, key))


def make_styles():
    s = getSampleStyleSheet()
    body = ParagraphStyle("Body", parent=s["BodyText"], fontName="Times-Roman", fontSize=11, leading=14, textColor=colors.black, alignment=TA_JUSTIFY, spaceAfter=6)
    styles = {
        "Body": body,
        "Small": ParagraphStyle("Small", parent=body, fontSize=9, leading=11, alignment=TA_LEFT, spaceAfter=3),
        "Table": ParagraphStyle("Table", parent=body, fontSize=7.6, leading=9.2, alignment=TA_LEFT, spaceAfter=0),
        "TableSmall": ParagraphStyle("TableSmall", parent=body, fontSize=6.9, leading=8.1, alignment=TA_LEFT, spaceAfter=0),
        "CoverTitle": ParagraphStyle("CoverTitle", fontName="Times-Bold", fontSize=24, leading=30, alignment=TA_CENTER, textColor=colors.black, spaceAfter=12),
        "CoverSub": ParagraphStyle("CoverSub", fontName="Times-Bold", fontSize=18, leading=23, alignment=TA_CENTER, textColor=colors.black, spaceAfter=10),
        "CoverMeta": ParagraphStyle("CoverMeta", fontName="Times-Roman", fontSize=12, leading=18, alignment=TA_CENTER, textColor=colors.black),
        "Heading1": ParagraphStyle("Heading1", fontName="Times-Bold", fontSize=16, leading=19, textColor=colors.black, spaceBefore=10, spaceAfter=8, keepWithNext=1),
        "Heading2": ParagraphStyle("Heading2", fontName="Times-Bold", fontSize=13, leading=16, textColor=colors.black, spaceBefore=9, spaceAfter=5, keepWithNext=1),
        "Heading3": ParagraphStyle("Heading3", fontName="Times-Bold", fontSize=11.5, leading=14, textColor=colors.black, spaceBefore=7, spaceAfter=4, keepWithNext=1),
        "Field": ParagraphStyle("Field", parent=body, leftIndent=8, firstLineIndent=-8, spaceAfter=4),
        "Bullet": ParagraphStyle("Bullet", parent=body, leftIndent=16, firstLineIndent=-8, bulletIndent=6, spaceAfter=2),
        "TOCHeading": ParagraphStyle("TOCHeading", fontName="Times-Bold", fontSize=18, leading=22, alignment=TA_CENTER, spaceAfter=14, textColor=colors.black),
    }
    return styles


STYLES = make_styles()


def P(text, style="Body"):
    return Paragraph(escape(str(text)).replace("\n", "<br/>"), STYLES[style])


def PR(text, style="Body"):
    return Paragraph(text, STYLES[style])


def H1(text):
    return Paragraph(escape(text), STYLES["Heading1"])


def H2(text):
    return Paragraph(escape(text), STYLES["Heading2"])


def H3(text):
    return Paragraph(escape(text), STYLES["Heading3"])


def bullet(text):
    return Paragraph("- " + escape(text), STYLES["Bullet"])


def field(label, value):
    return Paragraph(f"<b>{escape(label)}:</b> {escape(str(value))}", STYLES["Field"])


def table(headers, rows, widths=None, small=False):
    style = STYLES["TableSmall" if small else "Table"]
    data = [[Paragraph(f"<b>{escape(str(h))}</b>", style) for h in headers]]
    for row in rows:
        data.append([Paragraph(escape(str(v)).replace("\n", "<br/>"), style) for v in row])
    t = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT", splitByRow=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), colors.white),
        ("TEXTCOLOR", (0,0), (-1,-1), colors.black),
        ("GRID", (0,0), (-1,-1), 0.45, colors.HexColor("#777777")),
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING", (0,0), (-1,-1), 3),
        ("RIGHTPADDING", (0,0), (-1,-1), 3),
        ("TOPPADDING", (0,0), (-1,-1), 3),
        ("BOTTOMPADDING", (0,0), (-1,-1), 3),
        ("LINEBELOW", (0,0), (-1,0), 0.8, colors.black),
    ]))
    return t


def add_fr_analysis(story, fr):
    story.append(H2(f"6.{int(fr['id'][-2:])} {fr['id']} - {fr['name']}"))
    story += [field("Requirement ID", fr["id"]), field("Requirement Name", fr["name"]), field("Original Requirement", fr["desc"])]
    story.append(field("Requirement Meaning", fr["desc"].replace("shall", "requires the system to")))
    story.append(field("Purpose", f"This requirement establishes the {fr['name'].lower()} capability needed by the end-to-end purchase and payment chain."))
    story += [field("Primary Actor(s)", fr["actors"]), field("Preconditions", fr["pre"]), field("Trigger", fr["trigger"]), H3("Main Flow")]
    for i, step in enumerate(fr["main"], 1):
        story.append(Paragraph(f"{i}. {escape(step)}", STYLES["Bullet"]))
    story += [field("Alternative / Failure Flow", fr["alt"]), field("Inputs", fr["inputs"]), field("Outputs", fr["outputs"]), field("Related Business Rules", fr["rules"]), field("Dependencies", fr["deps"]), field("Acceptance Criteria", f"Given {fr['accept'][0]}; when {fr['accept'][1]}; then {fr['accept'][2]}."), field("Testability", fr["test"]), field("Ambiguities / Notes", fr["notes"]), field("Priority", "Priority is not explicitly specified in the proposal.")]


def add_nfr_analysis(story, nfr, number):
    story.append(H2(f"9.{number} {nfr['id']} - {nfr['quality']}"))
    story += [field("NFR ID", nfr["id"]), field("Quality Attribute", nfr["quality"]), field("Original Measurable Requirement", next(x["desc"] for x in NFR_ORIGINAL if x["id"] == nfr["id"])), field("Requirement Meaning", nfr["meaning"]), field("Why It Matters", nfr["why"]), field("Affected Areas", nfr["areas"]), field("Measurement / Target", nfr["target"]), field("Validation Method", nfr["validation"]), field("Failure Condition", nfr["failure"]), field("Related Functional Requirements", nfr["fr"]), field("Implementation Consideration", nfr["impl"])]


NFR_ORIGINAL = [
    dict(id="NFR-01", desc="All deployed communication shall use TLS; secrets shall not be stored in source control; authorization shall follow least privilege."),
    dict(id="NFR-02", desc="Price, inventory, mandate, signature, expiry, balance and payment-state decisions shall be executed by deterministic application code, not solely by an LLM."),
    dict(id="NFR-03", desc="Every critical state transition shall produce an immutable or append-only audit event linked by trace and transaction identifiers."),
    dict(id="NFR-04", desc="At 25 concurrent demo users, at least 95% of non-LLM API requests should complete within 2 seconds in the test environment."),
    dict(id="NFR-05", desc="A repeated payment request with the same idempotency key shall not create a second ledger entry or duplicate order completion."),
    dict(id="NFR-06", desc="Database transactions and constraints shall prevent negative balances, invalid state transitions and inventory reduction without confirmed payment."),
    dict(id="NFR-07", desc="Choreo shall provide health-checked managed deployment; the documented Docker Compose fallback shall restore the complete demo environment within 10 minutes."),
    dict(id="NFR-08", desc="The human-present flow shall clearly show item, merchant, price, expiry, constraints and decision status, with keyboard-accessible controls and readable errors."),
    dict(id="NFR-09", desc="Components shall use documented interfaces, modular code, code review and automated tests. Critical backend logic should target at least 75% statement coverage."),
    dict(id="NFR-10", desc="The application shall deploy on WSO2 Choreo and run locally through Docker Compose on supported Windows or Linux development machines."),
    dict(id="NFR-11", desc="Inter-component payloads shall follow versioned JSON schemas and documented REST, A2A or MCP interaction patterns."),
    dict(id="NFR-12", desc="Only mock data shall be used; components shall minimize disclosures and shall not place credentials, private keys or complete tokens in logs."),
    dict(id="NFR-13", desc="Every request shall carry a trace ID, and the system shall expose structured logs, service health and transaction status sufficient to diagnose end-to-end failures."),
]


def build_story():
    story = []
    story += [Spacer(1, 34*mm), P("AgentOps / AgentPay - Nexus", "CoverTitle"), P("Requirement Analysis", "CoverSub"), Spacer(1, 16*mm), P("Software Engineering Project", "CoverMeta"), Spacer(1, 24*mm), P("AgentOps - Group 30", "CoverMeta"), P("Faculty of Information Technology", "CoverMeta"), P("University of Moratuwa", "CoverMeta"), Spacer(1, 28*mm), P("Primary source: 30_AgentOps_Final Proposal.pdf", "CoverMeta"), P("2026", "CoverMeta"), PageBreak()]

    story.append(Paragraph("Table of Contents", STYLES["TOCHeading"]))
    toc = TableOfContents()
    toc.levelStyles = [ParagraphStyle(name="TOC1", fontName="Times-Roman", fontSize=10.5, leading=14, leftIndent=0, firstLineIndent=0, textColor=colors.black), ParagraphStyle(name="TOC2", fontName="Times-Roman", fontSize=9.5, leading=12, leftIndent=14, firstLineIndent=0, textColor=colors.black)]
    story += [toc, PageBreak()]

    story += [H1("1. Introduction"), P("AgentPay - Nexus is AgentOps Group 30's agent-assisted payment reference system. A shopper describes a purchase, reviews an exact checkout, explicitly approves payment through a secure Wallet, and receives a simulated Mock Bank decision and receipt. The proposal uses AP2 evidence to preserve the relationship between conversational intent, merchant checkout, payment authority and transaction outcome."), P("The system combines a Shopping Agent, Merchant and Cart capability, Secure Wallet and Mandates, Mock Bank and Payment, and Audit, Transaction and Monitoring. Price, stock, evidence, balance and state decisions remain deterministic. Audit events correlate actor, time, trace ID, transaction ID, action and outcome so the complete transaction can be reconstructed.")]

    story += [H1("2. Purpose of Requirement Analysis"), P("Requirement analysis identifies what stakeholders expect the system to do, the constraints under which it must operate, the measurable quality targets it must meet, and the evidence needed to accept the result. It reduces implementation risk by identifying dependencies, ambiguous wording, failure behavior and traceability before code and tests are finalized."), P("For AgentPay - Nexus, this analysis preserves the original Appendix B and Appendix C identifiers. It explains behavior and test implications without silently adding features. When the proposal leaves a detail open, the document classifies it as ambiguity, intentional flexibility, out-of-scope detail or future decision."), field("Source Priority", "1) 30_AgentOps_Final Proposal.pdf; 2) Appendix B; 3) Appendix C; 4) the six finalized UML diagrams as consistency references only.")]

    story += [H1("3. Project Scope"), H2("3.1 In Scope")]
    for x in ["Natural-language shopping request capture and constraint retention.", "Mock catalogue search with merchant, price and availability data.", "Current price and inventory checks, cart/checkout creation and exact-term review.", "Explicit human-present approval through a trusted Wallet.", "Checkout Mandate or equivalent AP2 checkout evidence and signed Payment Mandate.", "Signature, expiry, participant identity, constraint and checkout-binding verification.", "Simulated account, balance, limit, idempotency and payment decisions.", "Ledger entry, receipt or structured rejection/pending result.", "Order and inventory update only after a valid payment result.", "Structured audit events, searchable timelines, errors and component health.", "WSO2 Choreo deployment subject to access, with Docker Compose local/fallback operation."]:
        story.append(bullet(x))
    story += [H2("3.2 Out of Scope")]
    for x in ["Live banking and connection to real financial institutions.", "Real-money payment execution.", "Production payment certification.", "Use of real identities, products, funds or sensitive production data."]:
        story.append(bullet(x))
    story += [H2("3.3 Stretch / Optional Scope"), P("Purchasing without the user present is a stretch goal only after baseline acceptance. The proposal states that stretch features must not delay the required delivery. No baseline requirement in Appendix B authorizes autonomous user-absent payment.")]

    stakeholder_rows = [
        ("Shopper / User", "Human system actor", "Submits request, selects product, reviews and approves/rejects", "Control, clarity, safe outcomes", "FR-01 to FR-03, FR-07, FR-12, FR-16"),
        ("Authorized Team Member / Administrator", "Human system actor and project stakeholder", "Resets mock data, inspects status, prepares demos", "Reproducibility and diagnosis", "FR-01, FR-15, FR-17"),
        ("Merchant participant", "Logical service participant", "Catalogue, validation, checkout, order and inventory", "Correct terms and valid fulfillment", "FR-04 to FR-06, FR-08, FR-13"),
        ("Wallet participant", "Logical service participant", "Trusted review, approval and Payment Mandate", "User control and evidence integrity", "FR-07, FR-09, FR-10"),
        ("Mock Bank participant", "Simulated external/service participant", "Account checks, idempotency, decision, ledger and receipt", "Deterministic safe execution", "FR-10 to FR-12, FR-16"),
        ("Development Team - AgentOps", "Project stakeholder", "Designs, implements, tests, deploys and documents", "Feasible delivery and balanced contribution", "All FRs and NFRs"),
        ("Academic Supervisor", "Project stakeholder", "Academic guidance and review", "Software Engineering quality and evidence", "Project objectives and deliverables"),
        ("WSO2 / Industry Mentor", "Project stakeholder and platform provider", "Mentorship and Choreo access/tools", "Feasible managed deployment", "NFR-07, NFR-10"),
    ]
    story += [H1("4. Stakeholder Analysis"), P("System actors directly participate in the operational use of AgentPay - Nexus. Project stakeholders guide, build, evaluate or enable the project. Internal software components are not human stakeholders, although several operate as logical service participants."), table(["Stakeholder", "Type", "Role", "Main Interest", "Related Requirements"], stakeholder_rows, [72,70,112,96,126], small=True)]

    actor_rows = [
        ("Shopper / User", "Primary human actor", "Find a suitable product; understand exact terms; approve or reject; receive status", "Request, selection, Wallet review, decision and result", "FR-01 to FR-03, FR-07, FR-12, FR-16"),
        ("Authorized Team Member / Administrator", "Human operational actor", "Prepare a reproducible demo and diagnose services", "Reset mock data, inspect status and use audit dashboard", "FR-01, FR-15, FR-17"),
        ("Merchant participant", "Logical service actor", "Provide valid products/checkouts and complete valid orders", "Catalogue, validation, checkout, order and inventory", "FR-04 to FR-06, FR-08, FR-13"),
        ("Wallet participant", "Logical trusted actor", "Protect informed user authorization", "Review, approval, evidence creation and verification", "FR-07, FR-09, FR-10"),
        ("Mock Bank participant", "Simulated payment actor", "Produce one deterministic payment outcome", "Mandate verification, account checks, ledger and receipt", "FR-10 to FR-12, FR-16"),
    ]
    story += [H1("5. System Actors"), P("The five actors below are justified by direct interaction. The Shopping Agent and Audit service are internal system responsibilities rather than additional human actors."), table(["Actor Name", "Description", "Goals", "Main Interactions", "Related Requirements"], actor_rows, [74,75,105,118,104], small=True)]

    story += [PageBreak(), H1("6. Functional Requirement Analysis"), P("This section analyzes every functional requirement from Appendix B. The wording and identifiers are preserved. Analytical explanations do not replace the original requirements.")]
    for fr in FRS:
        add_fr_analysis(story, fr)

    groups = [
        ("Identity and Access", "FR-01", "Mock identities and role-appropriate access."),
        ("Shopping Agent and Progress", "FR-02, FR-03", "Capture intent/constraints and stream user-visible progress."),
        ("Product Discovery and Validation", "FR-04, FR-05", "Find products and confirm current terms."),
        ("Cart / Checkout", "FR-06", "Create the exact expiring checkout."),
        ("Trusted Review and Approval", "FR-07", "Present exact terms and obtain explicit decision."),
        ("Checkout Mandate and Payment Mandate", "FR-08, FR-09", "Create verifiable checkout and payment authority evidence."),
        ("Mandate Verification", "FR-10", "Verify every required evidence property."),
        ("Mock Bank / Payment", "FR-11, FR-12", "Authorize safely, record once and return the result."),
        ("Order Processing", "FR-13", "Complete and reduce inventory only after valid payment."),
        ("Audit and Monitoring", "FR-14, FR-15", "Collect events, search timelines and inspect health."),
        ("Failure Handling", "FR-16", "Reject unsafe conditions without invalid side effects."),
        ("Administrative Controls", "FR-17", "Reset and prepare reproducible demonstrations."),
    ]
    story += [PageBreak(), H1("7. Functional Requirement Grouping"), table(["Functional Area", "Related FR IDs", "Purpose"], groups, [120,88,268])]

    dep_rows = [(fr["id"], fr["deps"], "The dependency supplies a required precondition, trusted input or cross-cutting evidence.") for fr in FRS]
    story += [H1("8. Functional Requirement Dependencies"), P("The dependencies form a controlled chain from identity and intent through checkout, evidence, payment, order and audit. Cross-cutting access, failure and audit requirements constrain multiple stages."), table(["Requirement", "Depends On", "Reason"], dep_rows, [60,190,226])]

    story += [PageBreak(), H1("9. Non-Functional Requirement Analysis"), P("Every non-functional requirement from Appendix C is analyzed below. Measurable targets remain unchanged.")]
    for i, nfr in enumerate(NFRS, 1):
        add_nfr_analysis(story, nfr, i)

    story += [PageBreak(), H1("10. Functional vs Non-Functional Requirements"), P("A functional requirement states what behavior the system must provide. A non-functional requirement states how well that behavior must work or the constraint under which it operates."), table(["Dimension", "Functional Requirement", "Non-Functional Requirement"], [("Question", "What must the system do?", "How well or under what constraint must it operate?"), ("AgentOps example", "FR-11 requires balance, limit and duplicate checks before payment decision.", "NFR-05 requires the same idempotency key to create no duplicate ledger/order effect."), ("Verification", "Behavioral scenario and expected output.", "Measurement, inspection, load, security or quality test.")], [92,192,192])]

    story += [H1("11. Business Rules"), P("The following BR identifiers are created for requirements-analysis documentation and are not original proposal requirement IDs."), table(["BR ID", "Business Rule", "Related FR/NFR", "Reason"], BR_ROWS, [43,228,100,105], small=True)]

    story += [PageBreak(), H1("12. Data Requirement Analysis"), P("This is requirement-level data analysis. It identifies information the system needs without defining a database schema."), table(["Data Object", "Purpose", "Created By", "Used By", "Important Information", "Validation", "Persistence Need"], DATA_ROWS, [62,69,58,72,92,70,53], small=True)]

    interface_rows = [
        ("User - Shopping Agent", "Natural-language request and streamed progress", "React/TypeScript UI; WebSockets, SSE where appropriate", "FR-02, FR-03; NFR-08"),
        ("Shopping Agent - Merchant", "Search criteria, product options and checkout request", "Versioned JSON over documented REST, A2A or MCP pattern", "FR-04 to FR-06; NFR-11"),
        ("Merchant - Wallet", "Checkout and Checkout Mandate/evidence for trusted review", "Versioned signed evidence; exact transport allocated during design", "FR-07, FR-08, FR-10"),
        ("Wallet - Mock Bank", "Signed Payment Mandate and idempotency context", "Versioned JSON/evidence over documented secure API", "FR-09 to FR-12; NFR-01, NFR-11"),
        ("Mock Bank - Merchant/Wallet", "Approved, declined or pending result; receipt/rejection", "Structured, correlated result payload", "FR-12, FR-13"),
        ("All Components - Audit", "Structured events, trace and health information", "Structured logs/event store/health interfaces", "FR-14, FR-15; NFR-03, NFR-13"),
        ("Identity/Authorization Interface", "Participant authentication and role context", "OIDC/OAuth 2.0 and RBAC are selected technologies", "FR-01; NFR-01"),
    ]
    story += [H1("13. External Interface Requirements"), P("The proposal states required interactions and selected technologies, but technology names do not automatically become separate functional requirements. REST/JSON, A2A and MCP are documented interaction options; WebSockets and SSE are real-time transport alternatives. Exact allocation is preserved as design flexibility."), table(["Interaction", "Required Information/Behavior", "Stated Technology or Flexibility", "Requirements"], interface_rows, [95,145,145,91], small=True)]

    security_rows = [
        ("Authentication and role authorization", "FR-01, FR-16; NFR-01", "Identify participants and enforce role-appropriate, least-privilege access."),
        ("Transport protection", "NFR-01", "Use TLS for all deployed communication."),
        ("Secret handling", "NFR-01, NFR-12", "Keep secrets out of source control and prohibited material out of logs."),
        ("Checkout and payment evidence integrity", "FR-08 to FR-10; NFR-02", "Verify schema, signature, expiry, binding, identity and constraints deterministically."),
        ("Duplicate-payment protection", "FR-11, FR-16; NFR-05", "Use idempotency so retries create no second financial/order effect."),
        ("Tamper and unauthorized rejection", "FR-10, FR-16", "Reject altered data, invalid signatures and unauthorized access."),
        ("Privacy and disclosure minimization", "NFR-12", "Use only mock data and avoid credentials, private keys and complete tokens in logs."),
        ("Security testing", "Evaluation plan", "Use OWASP ZAP and altered, expired and duplicate evidence fixtures."),
    ]
    story += [PageBreak(), H1("14. Security Requirement Analysis"), P("Security centers on informed authorization, verifiable evidence, deterministic checks, least privilege, protected transport, idempotency and safe logging. The proposal does not prescribe an exact identity provider, key-management product or cryptographic library."), table(["Security Area", "Mapped Requirements", "Required Outcome"], security_rows, [132,112,232])]

    story += [H1("15. Failure and Exception Requirements"), table(["Failure Condition", "Detection", "Expected System Response", "Related FR/NFR", "Required Audit Behavior", "Recovery Behavior"], FAIL_ROWS, [74,74,105,77,78,68], small=True)]

    story += [PageBreak(), H1("16. Assumptions"), H2("16.1 Explicit Assumptions")]
    for x in ["All identities, products and funds are simulated.", "The accepted baseline is a human-present purchase flow.", "Live banking, real payments and production certification are excluded.", "Protocol versions will be pinned before implementation.", "WSO2 Choreo access and tools are subject to WSO2 provision.", "Docker Compose is the local development and fallback deployment option.", "LLM access is subject to availability and cost confirmation."]:
        story.append(bullet(x))
    story += [H2("16.2 Analytical Assumptions"), P("Each statement below is an interpretation for requirements analysis and is not explicitly defined as a requirement in the proposal.")]
    for x in ["Merchant, Wallet and Mock Bank are treated as separate logical trust boundaries because each verifies or decides different evidence.", "Pending terminates the current modeled payment attempt until a separately defined continuation rule exists.", "A selected equivalent AP2 checkout-evidence form must satisfy the same binding and verification outcomes as Checkout Mandate.", "Administrative reset actions should themselves be audited because they alter demo state."]:
        story.append(bullet(x))

    constraint_rows = [
        ("Only simulated identities, products and funds", "Data/Security", "Prevents production use and real financial exposure."),
        ("No live banking, real payment or production certification", "Operational/Scope", "The result remains a reference implementation."),
        ("Deterministic safety decisions", "Security/Technical", "LLM output cannot authorize payment or bypass validation."),
        ("Pinned protocol versions before implementation", "Technical", "Interfaces and schemas must freeze against compatible versions."),
        ("WSO2 Choreo primary, subject to access", "Deployment", "Managed delivery depends on external access."),
        ("Docker Compose fallback within 10 minutes", "Deployment/Operational", "Local reproducibility must be maintained."),
        ("Windows or Linux development machines; 8 GB minimum", "Resource", "Constrains supported development environment."),
        ("August 2026 to March 2027 faculty milestones", "Academic/Schedule", "Baseline and documentation must fit the fixed project calendar."),
        ("Stretch work cannot delay baseline", "Project", "User-absent purchasing is deferred until acceptance."),
    ]
    story += [H1("17. Constraints"), table(["Constraint", "Category", "Impact"], constraint_rows, [205,92,179])]

    dependency_rows = [
        ("WSO2 Choreo access", "Primary CI/CD and managed deployment", "Managed target may be delayed", "Docker Compose fallback"),
        ("Docker and Docker Compose", "Local integration, demo and recovery", "No reproducible local environment", "No alternate fallback is defined"),
        ("AP2 protocol/version", "Checkout/payment evidence semantics", "Schema or interoperability mismatch", "Pin before implementation"),
        ("A2A and MCP versions", "Agent/service interaction patterns", "Contract incompatibility", "Pin versions and use documented REST/JSON where designed"),
        ("Provider-neutral LLM access", "Intent interpretation", "Conversational interpretation unavailable or costly", "Exact fallback is not defined"),
        ("PostgreSQL", "Transactional state and evidence metadata", "Runtime/data integrity affected", "No alternative datastore is defined"),
        ("GitHub and automated test tools", "Collaboration and evidence", "Reduced review/reproducibility", "Local Git/tests remain possible; full fallback unspecified"),
    ]
    story += [H1("18. External / Project Dependencies"), table(["Dependency", "Purpose", "Risk if Unavailable", "Fallback if Defined"], dependency_rows, [120,136,112,108])]

    story += [PageBreak(), H1("19. Requirement Ambiguity Analysis"), P("Not every open implementation choice is a requirement defect. The table distinguishes genuine ambiguity from intentional flexibility, out-of-scope detail and future work."), table(["Issue", "Classification", "Impact", "Recommended Clarification", "Blocks Implementation?"], AMBIG_ROWS, [93,82,116,139,46], small=True)]

    conflict_rows = [
        ("LLM flexibility vs deterministic control", "Resolved constraint, not conflict", "The LLM interprets intent; deterministic code owns price, evidence, balance and state decisions."),
        ("Auditability vs performance", "Engineering tension, not contradiction", "Both are required and independently measurable; asynchronous implementation may be considered without losing events."),
        ("Security vs usability", "Engineering tension, not contradiction", "Exact review and readable errors provide usability while verification and least privilege provide security."),
        ("Idempotency vs repeated requests", "Resolved behavior", "Repeated keys return the prior result without duplicate effects."),
        ("Checkout expiry vs approval", "Resolved sequencing", "Expired evidence is rejected and changed terms require renewed approval."),
        ("Choreo primary vs Docker fallback", "Intentional deployment alternatives", "Both modes are required for different operational conditions."),
    ]
    story += [H1("20. Requirement Conflict Analysis"), P("No direct requirement conflict was identified. The following items are compatible design tensions or explicitly resolved rules."), table(["Potential Tension", "Assessment", "Resolution in Proposal"], conflict_rows, [135,105,236])]

    validation_rows = []
    for req in FRS + NFRS:
        rid = req["id"]
        clear, complete, testable, note = VALIDATION_OVERRIDES.get(rid, ("YES", "YES", "YES", "Measurable or behaviorally verifiable at the stated level."))
        validation_rows.append((rid, clear, complete, "YES", testable, note))
    story += [PageBreak(), H1("21. Requirement Validation"), P("Completeness is judged at requirements level. A requirement is not marked incomplete merely because low-level design is intentionally open."), table(["Requirement ID", "Clear", "Complete", "Consistent", "Testable", "Notes"], validation_rows, [58,42,52,54,50,220], small=True)]

    story += [PageBreak(), H1("22. Acceptance Criteria"), P("Each criterion is derived from its corresponding Appendix B requirement and does not add new functionality.")]
    for i, fr in enumerate(FRS, 1):
        story += [H2(f"22.{i} {fr['id']} - {fr['name']}"), field("Given", fr["accept"][0]), field("When", fr["accept"][1]), field("Then", fr["accept"][2])]

    trace_rows = []
    for fr in FRS:
        actor, flow, uml, nfr = TRACE[fr["id"]]
        trace_rows.append((fr["id"], fr["name"], actor, flow, uml, nfr, f"AT-{fr['id'][3:]}: {fr['test']}"))
    for nfr in NFRS:
        uml = {"NFR-02":"AD, CD, SD, PT-SM, O-SM, CM-SM", "NFR-03":"AD, CD, SD", "NFR-05":"AD, CD, SD, PT-SM, O-SM", "NFR-01":"AD/CD (partial)", "NFR-06":"AD, CD, state diagrams (partial)", "NFR-08":"AD, SD (partial)", "NFR-11":"CD, SD (partial)", "NFR-13":"AD, CD, SD (partial)"}.get(nfr["id"], "Not expected directly")
        trace_rows.append((nfr["id"], nfr["quality"], "Project team / affected actors", nfr["areas"], uml, "Related FRs: " + nfr["fr"], "AT-" + nfr["id"][4:] + ": " + nfr["validation"]))
    story += [PageBreak(), H1("23. Requirement Traceability Matrix"), P("UML abbreviations: AD - Activity Diagram; CD - Class Diagram; SD - Sequence Diagram; PT-SM - PaymentTransaction State Diagram; O-SM - Order State Diagram; CM-SM - CheckoutMandate State Diagram. The matrix is intentionally limited to the six finalized diagrams specified for this analysis."), table(["ID", "Summary", "Actor / Stakeholder", "Related Flow", "Related UML", "Related NFR / FR", "Acceptance Test"], trace_rows, [34,71,62,78,66,72,93], small=True)]

    consistency_rows = [
        ("Identity and request", "Sign-in, authorization decision, request and progress flow.", "User, ShoppingSession and ShoppingAgent responsibilities.", "Request and search messages.", "Not lifecycle-specific."),
        ("Product, price and checkout", "Discovery, selection, validation and checkout activities.", "Product, Checkout and MerchantService structure.", "Search, createCheckout and validatePriceAndStock order.", "CheckoutMandate begins after checkout creation."),
        ("Trusted approval and Checkout Mandate", "Exact-term display, approval/rejection and verification branches.", "Mandate hierarchy, CheckoutMandate and WalletService.", "reviewCheckout, verifyMandate and approval alternatives.", "Awaiting Approval, Bound for Payment and Rejected."),
        ("Payment Mandate and execution", "Mandate creation, verification, account/idempotency checks and results.", "PaymentMandate, Account, PaymentTransaction and MockBankService.", "Authorization, duplicate, balance/limit and outcome messages.", "Created through Completed/Rejected/Declined/Pending."),
        ("Order and inventory", "Valid result processing and completion/pending/rejection outcomes.", "Order, Product and MerchantService operations.", "completeOrder after payment confirmation.", "Awaiting Payment Result to Completed/Rejected/Pending."),
        ("Audit and monitoring", "Audit-event paths and final correlation/health activity.", "AuditService and AuditEvent fields/operations.", "collectEvent messages at critical points.", "State diagrams provide transition sources for audit, not audit storage."),
        ("Administrative controls", "Not central to the end-to-end Activity Diagram.", "User role and service-health concepts offer partial support.", "Not shown in the primary purchase sequence.", "Not lifecycle-specific."),
    ]
    story += [H1("24. Requirements <-> UML Consistency"), P("The UML set is compatible with the proposal at its intended abstraction levels. Absence from a diagram is not treated as a defect when the requirement is operational, deployment-related or otherwise outside that diagram's purpose."), table(["Requirement Group", "Activity Diagram", "Class Diagram", "Sequence Diagram", "Relevant State Diagram"], consistency_rows, [82,102,104,100,88], small=True)]

    coverage_rows = [
        ("Fully represented in UML", "18", "15 functional requirements plus NFR-02, NFR-03 and NFR-05 have direct structural/behavioral/lifecycle evidence."),
        ("Partially represented in UML", "6", "FR-15 and NFR-01, NFR-06, NFR-08, NFR-11 and NFR-13 have some UML evidence but also operational/configuration aspects."),
        ("Not expected directly in UML", "6", "FR-17 and NFR-04, NFR-07, NFR-09, NFR-10 and NFR-12 depend mainly on tests, configuration, deployment or process evidence."),
    ]
    story += [H1("25. Requirement Coverage Analysis"), P("Method: each of the 30 Appendix B/C requirements is classified from the traceability matrix according to whether the six finalized UML diagrams directly show its required structure, behavior or lifecycle. This is not a claim that UML alone proves implementation."), table(["Coverage Category", "Count of 30", "Evidence-based Interpretation"], coverage_rows, [145,70,261]), P("Calculated distribution: 18/30 = 60% fully represented, 6/30 = 20% partially represented, and 6/30 = 20% not expected to be represented directly. The final category is not a UML design failure; it requires testing, configuration, deployment and process evidence.")]

    priority_rows = [
        ("Baseline / Core", "FR-01, FR-02, FR-04 to FR-14, FR-16 and all NFRs", "Required to demonstrate the accepted human-present, secure and traceable purchase flow."),
        ("Supporting Baseline", "FR-03, FR-15, FR-17", "Required progress, diagnostics and reproducible demonstration support."),
        ("Stretch / Future", "User-absent purchasing (no Appendix B FR ID)", "Explicit stretch goal only after baseline acceptance."),
    ]
    story += [H1("26. Requirement Prioritization"), P("The proposal does not explicitly assign priorities to individual requirements."), P("The following is analytical implementation prioritization, not original proposal priority."), table(["Analytical Category", "Requirements / Scope", "Rationale"], priority_rows, [108,180,188])]

    story += [PageBreak(), H1("27. Use-Case Level Requirement Analysis"), P("These are text-level use-case analyses derived from Appendix B. No new use-case diagram is created.")]
    for i, uc in enumerate(USE_CASES, 1):
        name, actor, goal, pre, trigger, main, alt, post, rel = uc
        story += [H2(f"27.{i} {name}"), field("Primary Actor", actor), field("Goal", goal), field("Preconditions", pre), field("Trigger", trigger), field("Main Flow", main), field("Alternative / Failure Flows", alt), field("Postconditions", post), field("Related FR IDs", rel)]

    story += [PageBreak(), H1("28. Overall Requirement Flow")]
    flow_steps = [
        ("1. Shopping Request", "FR-01 and FR-02 establish authorized request capture and preserve original intent/constraints."),
        ("2. Product Discovery", "FR-04 obtains matching merchant, price and availability data."),
        ("3. Price / Inventory Validation", "FR-05 deterministically checks current terms."),
        ("4. Checkout", "FR-06 creates the exact item, quantity, price, merchant, total, expiry and status."),
        ("5. Trusted Review", "FR-07 displays exact terms through the Wallet."),
        ("6. Explicit Approval", "The user approves or rejects; changed terms require renewed approval."),
        ("7. Checkout Mandate", "FR-08 binds verifiable AP2 checkout evidence to the approved merchant checkout."),
        ("8. Payment Mandate", "FR-09 creates signed payment evidence bound to the checkout and selected mock credential."),
        ("9. Verification", "FR-10 verifies schema, signature, expiry, binding, identity and constraints."),
        ("10. Payment Execution", "FR-11 checks duplicate, account, balance and limits before authorization/decline/pending."),
        ("11. Receipt / Result", "FR-12 records one decision/ledger effect and returns receipt or structured rejection/pending."),
        ("12. Order Update", "FR-13 completes and reduces inventory only after a valid approved result."),
        ("13. Audit", "FR-14 and FR-15 correlate every critical transition and expose timelines, errors and health."),
    ]
    for title, explanation in flow_steps:
        story += [H2(title), P(explanation)]
    story.append(P("FR-03 streams progress across this chain, FR-16 constrains every unsafe branch, and FR-17 supports reproducible administration. NFRs define the required security, determinism, auditability, performance, reliability, integrity, recovery, usability, maintainability, portability, interoperability, privacy and observability of the same flow."))

    viva = [
        ("What is Requirement Analysis?", "The systematic examination of stakeholder needs, required behavior, constraints, quality targets, dependencies, risks and acceptance evidence."),
        ("What is a Functional Requirement?", "A statement of what the system must do, such as searching products or authorizing mock payment."),
        ("What is a Non-Functional Requirement?", "A measurable quality or constraint, such as TLS, response time, idempotency or portability."),
        ("What is the difference between FR and NFR?", "FR describes behavior; NFR describes how well or under what rule that behavior operates."),
        ("What is the scope of AgentPay - Nexus?", "A simulated human-present agent-assisted shopping and AP2 payment reference flow with audit; no real banking or real money."),
        ("Who are the main actors?", "Shopper/User, authorized team administrator, Merchant participant, Wallet participant and Mock Bank participant."),
        ("Why is explicit user approval important?", "Shopping intent alone does not authorize the exact merchant, item, amount, expiry and constraints."),
        ("Why is Checkout Mandate needed?", "It provides verifiable evidence binding the merchant checkout to exact terms used for approval and later payment."),
        ("Why is mandate verification required?", "To detect invalid schema, signature, expiry, identity, constraints or altered checkout binding before a protected action."),
        ("What is deterministic validation?", "Repeatable application code, not an LLM alone, decides price, stock, evidence, balance and state changes."),
        ("Why can the LLM not control payment decisions?", "Model output is probabilistic; payment safety requires testable deterministic controls."),
        ("What is idempotency?", "The same payment request key returns the prior result and creates no second ledger or order effect."),
        ("Why must order completion wait for valid payment?", "To prevent fulfillment or inventory reduction without confirmed authorization."),
        ("What is requirement traceability?", "The mapping from each requirement to actors, flow, design evidence, quality constraints and acceptance tests."),
        ("What are the major constraints?", "Mock data only, no real payment, deterministic controls, pinned protocols, fixed deployment options and academic milestones."),
        ("What ambiguities remain?", "Pending continuation, renewed-approval restart point, response schemas and some operational details remain unspecified."),
        ("What happens when evidence is invalid?", "The receiving component rejects the protected operation, returns a structured failure and records an audit outcome."),
        ("Why are audit events important?", "They reconstruct the authorization chain and support diagnosis, accountability and testing."),
        ("What is ambiguity versus design flexibility?", "Ambiguity prevents one clear interpretation; design flexibility leaves multiple safe implementations that satisfy the same outcome."),
        ("How are requirements linked to UML diagrams?", "Workflow maps to Activity, structure to Class, runtime messages to Sequence, and object lifecycles to the three State Diagrams."),
    ]
    story += [PageBreak(), H1("29. Viva / Exam Revision Guide")]
    for i, (q, a) in enumerate(viva, 1):
        story += [H2(f"29.{i} {q}"), P(a)]

    story += [PageBreak(), H1("30. Final Requirement Analysis Summary"), P("AgentPay - Nexus is a feasible pre-implementation Software Engineering project for a simulated, human-present, agent-assisted purchase and payment journey. Its scope covers intent capture, product discovery, validation, checkout, explicit Wallet approval, Checkout Mandate and Payment Mandate evidence, deterministic Mock Bank payment, receipt/result handling, order completion and auditable monitoring."), P("The 17 functional requirements form a coherent dependency chain. The 13 non-functional requirements add measurable security, deterministic control, auditability, performance, idempotency, data integrity, recoverability, usability/accessibility, maintainability, portability, interoperability, privacy and observability expectations. Critical business rules require exact-term approval, verifiable binding, deterministic verification, exactly-once payment effects, payment-before-order completion and append-only trace evidence."), P("Major data concepts include mock identities, sessions, requests, products, checkout, Checkout Mandate, Payment Mandate, mock accounts, PaymentTransaction, ledger entry, receipt/rejection, order, inventory and audit event. Failures are explicitly safe for unauthorized access, invalid or altered evidence, insufficient funds and duplicates. Pending continuation, the exact renewed-approval restart point and some response/operational schemas remain genuine small ambiguities. These do not invalidate the baseline, but should be clarified before detailed API and retry implementation."), P("No direct requirement contradiction was identified. The primary source distinguishes actual requirement issues from normal implementation flexibility: WebSockets versus SSE, protocol allocation, specific providers and storage tools may vary, provided measurable outcomes remain satisfied. The six finalized UML diagrams collectively provide strong workflow, structure, interaction and lifecycle traceability. Deployment, process and quality requirements still require test, configuration and operational evidence beyond UML."), field("Overall Readiness", "The requirements are sufficiently defined for baseline architecture, implementation planning and test design, subject to protocol version pinning and clarification of the identified interface/recovery details.")]
    return story


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc = FormalDocTemplate(str(OUT), STYLES)
    doc.multiBuild(build_story())
    print(OUT)


if __name__ == "__main__":
    main()
