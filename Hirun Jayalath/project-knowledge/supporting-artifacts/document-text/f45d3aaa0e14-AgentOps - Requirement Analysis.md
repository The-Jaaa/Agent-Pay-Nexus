# AgentOps - Requirement Analysis.pdf

Source SHA-256: `f45d3aaa0e148a2a77ad2f66958b8da53ce37ff1c550060480cc7a8dc71f0aeb`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

AgentOps / AgentPay - Nexus
 Requirement Analysis
 Software Engineering Project
 AgentOps - Group 30
 Faculty of Information Technology
 University of Moratuwa
 Primary source: 30_AgentOps_Final Proposal.pdf
 2026


## Page 2

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 2
 Table of Contents
6
1. Introduction
6
2. Purpose of Requirement Analysis
6
3. Project Scope
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 6
3.1 In Scope
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 6
3.2 Out of Scope
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 7
3.3 Stretch / Optional Scope
7
4. Stakeholder Analysis
7
5. System Actors
8
6. Functional Requirement Analysis
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 8
6.1 FR-01 - Mock identity and role access
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 8
6.2 FR-02 - Conversational request capture
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 9
6.3 FR-03 - Agent response streaming
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 10
6.4 FR-04 - Product discovery
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 11
6.5 FR-05 - Price and inventory validation
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 12
6.6 FR-06 - Cart and checkout creation
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 12
6.7 FR-07 - Trusted purchase review
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 13
6.8 FR-08 - Checkout evidence
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 14
6.9 FR-09 - Payment mandate
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 15
6.10 FR-10 - Mandate verification
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 16
6.11 FR-11 - Payment execution
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 16
6.12 FR-12 - Ledger and receipts
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 17
6.13 FR-13 - Order completion
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 18
6.14 FR-14 - Audit event collection
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 19
6.15 FR-15 - Audit and monitoring dashboard
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 19
6.16 FR-16 - Failure-safe rejection
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 20
6.17 FR-17 - Administrative demo controls
22
7. Functional Requirement Grouping
22
8. Functional Requirement Dependencies
24
9. Non-Functional Requirement Analysis
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 24
9.1 NFR-01 - Security
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 24
9.2 NFR-02 - Deterministic controls
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 24
9.3 NFR-03 - Auditability
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 25
9.4 NFR-04 - Performance
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 25
9.5 NFR-05 - Reliability and idempotency
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 26
9.6 NFR-06 - Data integrity
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 26
9.7 NFR-07 - Recoverability


## Page 3

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 3
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 27
9.8 NFR-08 - Usability and accessibility
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 27
9.9 NFR-09 - Maintainability
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 27
9.10 NFR-10 - Portability
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 28
9.11 NFR-11 - Interoperability
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 28
9.12 NFR-12 - Privacy
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 29
9.13 NFR-13 - Observability
30
10. Functional vs Non-Functional Requirements
30
11. Business Rules
31
12. Data Requirement Analysis
31
13. External Interface Requirements
33
14. Security Requirement Analysis
33
15. Failure and Exception Requirements
34
16. Assumptions
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 34
16.1 Explicit Assumptions
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 34
16.2 Analytical Assumptions
34
17. Constraints
35
18. External / Project Dependencies
36
19. Requirement Ambiguity Analysis
36
20. Requirement Conflict Analysis
37
21. Requirement Validation
38
22. Acceptance Criteria
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 38
22.1 FR-01 - Mock identity and role access
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 38
22.2 FR-02 - Conversational request capture
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 38
22.3 FR-03 - Agent response streaming
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 38
22.4 FR-04 - Product discovery
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 38
22.5 FR-05 - Price and inventory validation
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 38
22.6 FR-06 - Cart and checkout creation
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 38
22.7 FR-07 - Trusted purchase review
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 38
22.8 FR-08 - Checkout evidence
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 39
22.9 FR-09 - Payment mandate
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 39
22.10 FR-10 - Mandate verification
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 39
22.11 FR-11 - Payment execution
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 39
22.12 FR-12 - Ledger and receipts
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 39
22.13 FR-13 - Order completion
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 39
22.14 FR-14 - Audit event collection
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 39
22.15 FR-15 - Audit and monitoring dashboard
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 39
22.16 FR-16 - Failure-safe rejection
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 40
22.17 FR-17 - Administrative demo controls


## Page 4

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 4
41
23. Requirement Traceability Matrix
42
24. Requirements <-> UML Consistency
43
25. Requirement Coverage Analysis
43
26. Requirement Prioritization
44
27. Use-Case Level Requirement Analysis
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 44
27.1 Access the Demo by Role
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 44
27.2 Submit Shopping Request
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 44
27.3 Discover Products
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 44
27.4 Validate Selection and Create Checkout
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 45
27.5 Review and Approve Purchase
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 45
27.6 Create Checkout Mandate
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 45
27.7 Create Payment Mandate
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 45
27.8 Verify Mandate
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 46
27.9 Execute Mock Payment
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 46
27.10 Record Ledger and Return Result
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 46
27.11 Complete Order
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 47
27.12 Review Audit and Health
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 47
27.13 Reset and Prepare Demo
48
28. Overall Requirement Flow
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 48
1. Shopping Request
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 48
2. Product Discovery
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 48
3. Price / Inventory Validation
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 48
4. Checkout
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 48
5. Trusted Review
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 48
6. Explicit Approval
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 48
7. Checkout Mandate
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 48
8. Payment Mandate
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 48
9. Verification
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 48
10. Payment Execution
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 48
11. Receipt / Result
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 48
12. Order Update
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 48
13. Audit
49
29. Viva / Exam Revision Guide
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 49
29.1 What is Requirement Analysis?
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 49
29.2 What is a Functional Requirement?
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 49
29.3 What is a Non-Functional Requirement?
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 49
29.4 What is the difference between FR and NFR?
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 49
29.5 What is the scope of AgentPay - Nexus?


## Page 5

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 5
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 49
29.6 Who are the main actors?
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 49
29.7 Why is explicit user approval important?
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 49
29.8 Why is Checkout Mandate needed?
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 49
29.9 Why is mandate verification required?
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 49
29.10 What is deterministic validation?
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 49
29.11 Why can the LLM not control payment decisions?
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 49
29.12 What is idempotency?
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 49
29.13 Why must order completion wait for valid payment?
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 50
29.14 What is requirement traceability?
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 50
29.15 What are the major constraints?
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 50
29.16 What ambiguities remain?
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 50
29.17 What happens when evidence is invalid?
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 50
29.18 Why are audit events important?
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 50
29.19 What is ambiguity versus design flexibility?
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 50
29.20 How are requirements linked to UML diagrams?
51
30. Final Requirement Analysis Summary


## Page 6

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 6
1. Introduction
AgentPay - Nexus is AgentOps Group 30's agent-assisted payment reference system. A shopper
describes a purchase, reviews an exact checkout, explicitly approves payment through a secure Wallet,
and receives a simulated Mock Bank decision and receipt. The proposal uses AP2 evidence to preserve
the relationship between conversational intent, merchant checkout, payment authority and transaction
outcome.
The system combines a Shopping Agent, Merchant and Cart capability, Secure Wallet and Mandates,
Mock Bank and Payment, and Audit, Transaction and Monitoring. Price, stock, evidence, balance and
state decisions remain deterministic. Audit events correlate actor, time, trace ID, transaction ID, action
and outcome so the complete transaction can be reconstructed.
2. Purpose of Requirement Analysis
Requirement analysis identifies what stakeholders expect the system to do, the constraints under which
it must operate, the measurable quality targets it must meet, and the evidence needed to accept the
result. It reduces implementation risk by identifying dependencies, ambiguous wording, failure behavior
and traceability before code and tests are finalized.
For AgentPay - Nexus, this analysis preserves the original Appendix B and Appendix C identifiers. It
explains behavior and test implications without silently adding features. When the proposal leaves a
detail open, the document classifies it as ambiguity, intentional flexibility, out-of-scope detail or future
decision.
Source Priority: 1) 30_AgentOps_Final Proposal.pdf; 2) Appendix B; 3) Appendix C; 4) the six
 finalized UML diagrams as consistency references only.
3. Project Scope
3.1 In Scope
- Natural-language shopping request capture and constraint retention.
 
- Mock catalogue search with merchant, price and availability data.
 
- Current price and inventory checks, cart/checkout creation and exact-term review.
 
- Explicit human-present approval through a trusted Wallet.
 
- Checkout Mandate or equivalent AP2 checkout evidence and signed Payment Mandate.
 
- Signature, expiry, participant identity, constraint and checkout-binding verification.
 
- Simulated account, balance, limit, idempotency and payment decisions.
 
- Ledger entry, receipt or structured rejection/pending result.
 
- Order and inventory update only after a valid payment result.
 
- Structured audit events, searchable timelines, errors and component health.
 
- WSO2 Choreo deployment subject to access, with Docker Compose local/fallback operation.
 
3.2 Out of Scope
- Live banking and connection to real financial institutions.
 
- Real-money payment execution.
 
- Production payment certification.
 

## Page 7

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 7
- Use of real identities, products, funds or sensitive production data.
 
3.3 Stretch / Optional Scope
Purchasing without the user present is a stretch goal only after baseline acceptance. The proposal states
that stretch features must not delay the required delivery. No baseline requirement in Appendix B
authorizes autonomous user-absent payment.
4. Stakeholder Analysis
System actors directly participate in the operational use of AgentPay - Nexus. Project stakeholders
guide, build, evaluate or enable the project. Internal software components are not human stakeholders,
although several operate as logical service participants.
Stakeholder
Type
Role
Main Interest
Related Requirements
Shopper / User
Human system actor
Submits request, selects product,
reviews and approves/rejects
Control, clarity, safe outcomes
FR-01 to FR-03, FR-07, FR-12, FR-16
Authorized Team
Member /
Administrator
Human system actor
and project
stakeholder
Resets mock data, inspects status,
prepares demos
Reproducibility and diagnosis
FR-01, FR-15, FR-17
Merchant participant
Logical service
participant
Catalogue, validation, checkout, order
and inventory
Correct terms and valid
fulfillment
FR-04 to FR-06, FR-08, FR-13
Wallet participant
Logical service
participant
Trusted review, approval and
Payment Mandate
User control and evidence
integrity
FR-07, FR-09, FR-10
Mock Bank participant
Simulated
external/service
participant
Account checks, idempotency,
decision, ledger and receipt
Deterministic safe execution
FR-10 to FR-12, FR-16
Development Team -
AgentOps
Project stakeholder
Designs, implements, tests, deploys
and documents
Feasible delivery and balanced
contribution
All FRs and NFRs
Academic Supervisor
Project stakeholder
Academic guidance and review
Software Engineering quality
and evidence
Project objectives and deliverables
WSO2 / Industry
Mentor
Project stakeholder
and platform provider
Mentorship and Choreo access/tools
Feasible managed deployment
NFR-07, NFR-10
5. System Actors
The five actors below are justified by direct interaction. The Shopping Agent and Audit service are
internal system responsibilities rather than additional human actors.
Actor Name
Description
Goals
Main Interactions
Related Requirements
Shopper / User
Primary human actor
Find a suitable product; understand
exact terms; approve or reject;
receive status
Request, selection, Wallet review,
decision and result
FR-01 to FR-03, FR-07, FR-12,
FR-16
Authorized Team
Member / Administrator
Human operational actor
Prepare a reproducible demo and
diagnose services
Reset mock data, inspect status and use
audit dashboard
FR-01, FR-15, FR-17
Merchant participant
Logical service actor
Provide valid products/checkouts
and complete valid orders
Catalogue, validation, checkout, order
and inventory
FR-04 to FR-06, FR-08, FR-13
Wallet participant
Logical trusted actor
Protect informed user authorization
Review, approval, evidence creation and
verification
FR-07, FR-09, FR-10
Mock Bank participant
Simulated payment actor
Produce one deterministic payment
outcome
Mandate verification, account checks,
ledger and receipt
FR-10 to FR-12, FR-16


## Page 8

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 8
6. Functional Requirement Analysis
This section analyzes every functional requirement from Appendix B. The wording and identifiers are
preserved. Analytical explanations do not replace the original requirements.
6.1 FR-01 - Mock identity and role access
Requirement ID: FR-01
 
Requirement Name: Mock identity and role access
 
Original Requirement: The system shall provide mock user, merchant, wallet, bank and administrator
 identities with role-appropriate access.
Requirement Meaning: The system requires the system to provide mock user, merchant, wallet, bank
 and administrator identities with role-appropriate access.
Purpose: This requirement establishes the mock identity and role access capability needed by the
 end-to-end purchase and payment chain.
Primary Actor(s): Shopper/User; merchant, wallet and bank participants; authorized administrator
 
Preconditions: Mock identities and role definitions are configured.
 
Trigger: A participant attempts to access a protected function.
 
Main Flow
1. Identify the requesting principal.
 
2. Determine the assigned mock role.
 
3. Authorize only operations permitted for that role.
 
4. Allow the permitted interaction and retain the actor identity for audit.
 
Alternative / Failure Flow: Reject unauthorized access and emit a structured, traceable failure event.
 
Inputs: Mock identity, role and requested operation.
 
Outputs: Access decision and identified actor context.
 
Related Business Rules: BR-01, BR-15 and BR-16.
 
Dependencies: None for initial access; it enables all protected flows.
 
Acceptance Criteria: Given a configured mock identity and role; when the identity requests a
 permitted or prohibited operation; then permitted access is allowed, prohibited access is rejected, and
the actor is traceable.
Testability: Positive and negative role-access tests for all five role types.
 
Ambiguities / Notes: The proposal defines role-appropriate access but does not enumerate a complete
 permission matrix.
Priority: Priority is not explicitly specified in the proposal.
 
6.2 FR-02 - Conversational request capture
Requirement ID: FR-02
 
Requirement Name: Conversational request capture
 
Original Requirement: The Shopping Agent shall accept a natural-language shopping request and
 store the original intent and constraints.


## Page 9

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 9
Requirement Meaning: The Shopping Agent requires the system to accept a natural-language
 shopping request and store the original intent and constraints.
Purpose: This requirement establishes the conversational request capture capability needed by the
 end-to-end purchase and payment chain.
Primary Actor(s): Shopper/User; Shopping Agent
 
Preconditions: The user has access to a shopping session.
 
Trigger: The user submits a natural-language purchase request.
 
Main Flow
1. Accept the original request.
 
2. Interpret shopping criteria and constraints.
 
3. Store the original intent without replacing it with the interpretation.
 
4. Associate the request and constraints with the shopping session and trace.
 
Alternative / Failure Flow: If interpretation is insufficient, the proposal does not define the
 clarification dialogue; the original request must still remain available.
Inputs: Natural-language request and any stated constraints.
 
Outputs: Stored original intent and structured constraints.
 
Related Business Rules: BR-02 and BR-15.
 
Dependencies: FR-01.
 
Acceptance Criteria: Given an authorized user and an active shopping session; when the user submits
 a natural-language shopping request; then the original request and extracted constraints are retained
for subsequent product discovery.
Testability: Submit requests with budgets, quantities and preferences; inspect stored intent and
 constraints.
Ambiguities / Notes: The proposal does not define a mandatory constraint vocabulary or clarification
 policy.
Priority: Priority is not explicitly specified in the proposal.
 
6.3 FR-03 - Agent response streaming
Requirement ID: FR-03
 
Requirement Name: Agent response streaming
 
Original Requirement: The Shopping Agent shall stream responses and display request, checkout and
 payment progress.
Requirement Meaning: The Shopping Agent requires the system to stream responses and display
 request, checkout and payment progress.
Purpose: This requirement establishes the agent response streaming capability needed by the
 end-to-end purchase and payment chain.
Primary Actor(s): Shopper/User; Shopping Agent
 
Preconditions: A shopping session and end-to-end trace exist.
 
Trigger: A long-running request, checkout or payment status changes.
 

## Page 10

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 10
Main Flow
1. Receive a progress or result update.
 
2. Associate it with the correct session and trace.
 
3. Stream the update through the supported real-time channel.
 
4. Display the request, checkout or payment status to the user.
 
Alternative / Failure Flow: If real-time delivery fails, fallback or reconnection behavior is not
 specified.
Inputs: Session status, progress event or final outcome.
 
Outputs: Visible progress update.
 
Related Business Rules: BR-15.
 
Dependencies: FR-02 and the producing requirement for each status.
 
Acceptance Criteria: Given an active shopping session; when request, checkout or payment progress
 changes; then the user receives a correctly associated streamed update.
Testability: End-to-end test verifies ordered progress events and the displayed final state.
 
Ambiguities / Notes: WebSockets are selected, with SSE where appropriate; the exact channel per
 update is intentional design flexibility.
Priority: Priority is not explicitly specified in the proposal.
 
6.4 FR-04 - Product discovery
Requirement ID: FR-04
 
Requirement Name: Product discovery
 
Original Requirement: The Merchant service shall search the catalogue and return matching products
 with merchant, price and availability data.
Requirement Meaning: The Merchant service requires the system to search the catalogue and return
 matching products with merchant, price and availability data.
Purpose: This requirement establishes the product discovery capability needed by the end-to-end
 purchase and payment chain.
Primary Actor(s): Shopping Agent; Merchant service; Shopper/User
 
Preconditions: A captured request supplies usable search criteria and the mock catalogue is available.
 
Trigger: The Shopping Agent requests catalogue search.
 
Main Flow
1. Receive search criteria.
 
2. Search the mock catalogue.
 
3. Filter or rank products against the criteria.
 
4. Return matching products with merchant, price and availability.
 
Alternative / Failure Flow: Return an empty or structured unavailable result when no product matches;
 detailed ranking behavior is unspecified.
Inputs: Product criteria and constraints.
 

## Page 11

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 11
Outputs: Matching product options with merchant, price and availability.
 
Related Business Rules: BR-02 and BR-03.
 
Dependencies: FR-02.
 
Acceptance Criteria: Given catalogue data and interpreted criteria; when the Shopping Agent requests
 matching products; then the Merchant returns only matching options with merchant, price and
availability data.
Testability: Catalogue search tests cover matching, no-match and unavailable products.
 
Ambiguities / Notes: Ranking and recommendation strategy are design choices, not proposal
 requirements.
Priority: Priority is not explicitly specified in the proposal.
 
6.5 FR-05 - Price and inventory validation
Requirement ID: FR-05
 
Requirement Name: Price and inventory validation
 
Original Requirement: The Merchant service shall validate current price and available inventory
 before creating or approving checkout.
Requirement Meaning: The Merchant service requires the system to validate current price and
 available inventory before creating or approving checkout.
Purpose: This requirement establishes the price and inventory validation capability needed by the
 end-to-end purchase and payment chain.
Primary Actor(s): Merchant service
 
Preconditions: A product and requested quantity have been selected.
 
Trigger: Checkout creation or approval is attempted.
 
Main Flow
1. Read the current product price.
 
2. Read available inventory for the requested quantity.
 
3. Compare current values with the selected terms.
 
4. Permit checkout processing only when price and stock are valid.
 
Alternative / Failure Flow: Changed price or insufficient inventory prevents continuation and requires
 revised terms or selection.
Inputs: Product, quantity and expected price.
 
Outputs: Validation result and current terms.
 
Related Business Rules: BR-03, BR-08 and BR-13.
 
Dependencies: FR-04.
 
Acceptance Criteria: Given a selected product and quantity; when checkout creation or approval is
 requested; then current price and stock are validated deterministically before the checkout proceeds.
Testability: Positive stock tests plus changed-price, zero-stock and insufficient-quantity tests.
 
Ambiguities / Notes: The proposal requires renewed approval for changed terms but does not specify
 the exact restart screen.


## Page 12

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 12
Priority: Priority is not explicitly specified in the proposal.
 
6.6 FR-06 - Cart and checkout creation
Requirement ID: FR-06
 
Requirement Name: Cart and checkout creation
 
Original Requirement: The Merchant service shall create a checkout containing item, quantity, price,
 merchant, total, expiry and status.
Requirement Meaning: The Merchant service requires the system to create a checkout containing
 item, quantity, price, merchant, total, expiry and status.
Purpose: This requirement establishes the cart and checkout creation capability needed by the
 end-to-end purchase and payment chain.
Primary Actor(s): Merchant service; Shopping Agent
 
Preconditions: Price and inventory validation succeeds.
 
Trigger: The user confirms an available item and quantity.
 
Main Flow
1. Create a checkout identifier and transaction context.
 
2. Record item, quantity, price and merchant.
 
3. Calculate and record the total.
 
4. Assign expiry and initial status.
 
5. Return the checkout for trusted review.
 
Alternative / Failure Flow: Do not create an approvable checkout when current terms are invalid.
 
Inputs: Validated product, quantity, merchant and current price.
 
Outputs: Checkout with all required fields.
 
Related Business Rules: BR-03, BR-04 and BR-06.
 
Dependencies: FR-05.
 
Acceptance Criteria: Given valid current price and sufficient inventory; when checkout creation is
 requested; then the resulting checkout contains item, quantity, price, merchant, total, expiry and status.
Testability: Schema and calculation tests verify every required checkout field.
 
Ambiguities / Notes: The proposal does not prescribe exact expiry duration or checkout-status
 enumeration.
Priority: Priority is not explicitly specified in the proposal.
 
6.7 FR-07 - Trusted purchase review
Requirement ID: FR-07
 
Requirement Name: Trusted purchase review
 
Original Requirement: The Wallet shall display the exact checkout, payment amount, merchant,
 expiry and constraints before requesting approval.
Requirement Meaning: The Wallet requires the system to display the exact checkout, payment
 amount, merchant, expiry and constraints before requesting approval.


## Page 13

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 13
Purpose: This requirement establishes the trusted purchase review capability needed by the end-to-end
 purchase and payment chain.
Primary Actor(s): Shopper/User; Wallet
 
Preconditions: A valid checkout and associated evidence are available to the Wallet.
 
Trigger: The Wallet receives a checkout for review.
 
Main Flow
1. Verify that the review data belongs to the intended checkout.
 
2. Display the exact item and payment amount.
 
3. Display merchant, expiry and constraints.
 
4. Request an explicit user approval or rejection.
 
Alternative / Failure Flow: If terms are invalid, altered or expired, do not request approval; return a
 structured failure.
Inputs: Checkout and associated evidence.
 
Outputs: Explicit approval or rejection decision.
 
Related Business Rules: BR-04, BR-05, BR-07 and BR-13.
 
Dependencies: FR-01, FR-06 and FR-10 for evidence verification.
 
Acceptance Criteria: Given a valid checkout presented to the Wallet; when the user reviews the
 purchase; then all exact terms are visible before an explicit approval or rejection is captured.
Testability: UI and accessibility tests verify every term, keyboard operation and both decisions.
 
Ambiguities / Notes: The proposal defines the Wallet as the trusted review surface but leaves visual
 design to implementation.
Priority: Priority is not explicitly specified in the proposal.
 
6.8 FR-08 - Checkout evidence
Requirement ID: FR-08
 
Requirement Name: Checkout evidence
 
Original Requirement: The system shall bind the approved merchant checkout to a verifiable
 Checkout Mandate or equivalent AP2 checkout evidence.
Requirement Meaning: The system requires the system to bind the approved merchant checkout to a
 verifiable Checkout Mandate or equivalent AP2 checkout evidence.
Purpose: This requirement establishes the checkout evidence capability needed by the end-to-end
 purchase and payment chain.
Primary Actor(s): Merchant service; Wallet; receiving components
 
Preconditions: Current checkout terms are valid and a merchant-signed checkout evidence object can
 be created.
Trigger: The checkout enters the approval flow.
 
Main Flow
1. Create or receive AP2-compatible checkout evidence.
 

## Page 14

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 14
2. Bind the evidence to the specific checkout and merchant terms.
 
3. Sign or otherwise make the evidence verifiable.
 
4. Present and verify it as part of approval and payment processing.
 
Alternative / Failure Flow: Reject evidence that is altered, expired, unbound or unverifiable.
 
Inputs: Checkout fields, merchant identity, schema version and expiry.
 
Outputs: Verifiable Checkout Mandate or equivalent AP2 checkout evidence.
 
Related Business Rules: BR-06, BR-07 and BR-13.
 
Dependencies: FR-05, FR-06, FR-07 and FR-10.
 
Acceptance Criteria: Given a validated merchant checkout; when checkout evidence is produced; then
 the evidence is verifiably bound to the exact checkout and accepted only when valid.
Testability: Signature, expiry, identity, binding and alteration fixtures.
 
Ambiguities / Notes: The phrase 'or equivalent AP2 checkout evidence' preserves protocol flexibility;
 protocol version must be pinned before implementation.
Priority: Priority is not explicitly specified in the proposal.
 
6.9 FR-09 - Payment mandate
Requirement ID: FR-09
 
Requirement Name: Payment mandate
 
Original Requirement: The Wallet shall create and sign payment evidence bound to the approved
 checkout and selected mock credential.
Requirement Meaning: The Wallet requires the system to create and sign payment evidence bound to
 the approved checkout and selected mock credential.
Purpose: This requirement establishes the payment mandate capability needed by the end-to-end
 purchase and payment chain.
Primary Actor(s): Shopper/User; Wallet
 
Preconditions: The user explicitly approved the exact checkout and selected mock credential.
 
Trigger: Approval is confirmed.
 
Main Flow
1. Record the approval decision.
 
2. Bind payment evidence to the approved checkout.
 
3. Reference the selected mock credential without exposing secret material.
 
4. Sign the Payment Mandate and send it for authorization.
 
Alternative / Failure Flow: Do not create a Payment Mandate after rejection, expiry or changed terms.
 
Inputs: Approval, checkout binding, mock credential reference and constraints.
 
Outputs: Signed Payment Mandate.
 
Related Business Rules: BR-05, BR-06, BR-07 and BR-13.
 
Dependencies: FR-07, FR-08 and FR-10.
 

## Page 15

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 15
Acceptance Criteria: Given an approved, valid checkout and selected mock credential; when the
 Wallet creates payment evidence; then a signed Payment Mandate is bound to that checkout and
credential.
Testability: Positive signing and negative rejection/changed-term tests.
 
Ambiguities / Notes: Cryptographic library and key-storage details are design decisions constrained by
 NFR-01 and NFR-12.
Priority: Priority is not explicitly specified in the proposal.
 
6.10 FR-10 - Mandate verification
Requirement ID: FR-10
 
Requirement Name: Mandate verification
 
Original Requirement: Receiving components shall verify schema version, signature, expiry, checkout
 binding, participant identity and applicable constraints.
Requirement Meaning: Receiving components requires the system to verify schema version,
 signature, expiry, checkout binding, participant identity and applicable constraints.
Purpose: This requirement establishes the mandate verification capability needed by the end-to-end
 purchase and payment chain.
Primary Actor(s): Merchant service; Wallet; Mock Bank; other receiving components
 
Preconditions: A receiving component obtains Checkout Mandate or Payment Mandate evidence.
 
Trigger: Evidence is received before a protected state change.
 
Main Flow
1. Validate the schema version.
 
2. Verify the digital signature.
 
3. Check expiry.
 
4. Validate checkout binding.
 
5. Verify participant identity and applicable constraints.
 
6. Permit the next state change only if every required check succeeds.
 
Alternative / Failure Flow: Reject invalid, altered, expired, unauthorized or unbound evidence with a
 structured outcome.
Inputs: Mandate/evidence, checkout, identities and constraints.
 
Outputs: Verification result and reason when invalid.
 
Related Business Rules: BR-07, BR-08 and BR-15.
 
Dependencies: FR-01, FR-08 and FR-09.
 
Acceptance Criteria: Given received mandate evidence; when verification is executed; then all
 required checks run deterministically and any failed check prevents the protected action.
Testability: Parameterized positive and negative verification tests for every required check.
 
Ambiguities / Notes: The proposal does not define the exact error-code catalogue.
 
Priority: Priority is not explicitly specified in the proposal.
 

## Page 16

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 16
6.11 FR-11 - Payment execution
Requirement ID: FR-11
 
Requirement Name: Payment execution
 
Original Requirement: The Mock Bank shall check mock account status, balance, limits and duplicate
 identifiers before authorizing or declining payment.
Requirement Meaning: The Mock Bank requires the system to check mock account status, balance,
 limits and duplicate identifiers before authorizing or declining payment.
Purpose: This requirement establishes the payment execution capability needed by the end-to-end
 purchase and payment chain.
Primary Actor(s): Mock Bank; Wallet
 
Preconditions: A valid Payment Mandate and idempotency identifier are received.
 
Trigger: The Wallet requests payment authorization.
 
Main Flow
1. Verify the Payment Mandate.
 
2. Detect a duplicate identifier.
 
3. Check mock account status.
 
4. Check balance and transaction limits.
 
5. Produce one authorization, decline or pending decision.
 
Alternative / Failure Flow: Decline invalid account, insufficient funds or limit failure; return the stored
 result for a duplicate; return pending when a decision is unavailable.
Inputs: Payment Mandate, account reference, amount and idempotency key.
 
Outputs: Payment decision and reason/status.
 
Related Business Rules: BR-08, BR-09 and BR-10.
 
Dependencies: FR-09 and FR-10.
 
Acceptance Criteria: Given a valid Payment Mandate and mock account; when authorization is
 requested; then account status, balance, limits and duplication are checked before one decision is
returned.
Testability: Approved, inactive-account, insufficient-funds, limit, duplicate and pending cases.
 
Ambiguities / Notes: The proposal does not define retry rules after pending.
 
Priority: Priority is not explicitly specified in the proposal.
 
6.12 FR-12 - Ledger and receipts
Requirement ID: FR-12
 
Requirement Name: Ledger and receipts
 
Original Requirement: The Mock Bank shall record the decision and ledger entry and return a receipt
 or structured rejection result.
Requirement Meaning: The Mock Bank requires the system to record the decision and ledger entry
 and return a receipt or structured rejection result.


## Page 17

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 17
Purpose: This requirement establishes the ledger and receipts capability needed by the end-to-end
 purchase and payment chain.
Primary Actor(s): Mock Bank; Merchant service; Wallet
 
Preconditions: Payment execution reaches a decision or recognized pending outcome.
 
Trigger: The Mock Bank finalizes the current payment attempt.
 
Main Flow
1. Record the decision once.
 
2. For approval, create one ledger entry and receipt.
 
3. For failure, create a structured rejection result.
 
4. Return the receipt, rejection or pending status to the caller.
 
Alternative / Failure Flow: A duplicate request returns the previously stored result without a second
 ledger entry.
Inputs: Payment decision, transaction ID, amount and reason/status.
 
Outputs: Ledger entry where applicable; receipt or structured rejection/pending result.
 
Related Business Rules: BR-10, BR-14 and BR-15.
 
Dependencies: FR-11 and FR-14.
 
Acceptance Criteria: Given a payment decision; when the attempt is finalized; then one decision is
 recorded and the caller receives a receipt or structured rejection result without duplicate ledger effects.
Testability: Ledger cardinality and response-schema tests for all decision paths.
 
Ambiguities / Notes: Exact rejection fields and receipt layout are not specified.
 
Priority: Priority is not explicitly specified in the proposal.
 
6.13 FR-13 - Order completion
Requirement ID: FR-13
 
Requirement Name: Order completion
 
Original Requirement: The Merchant shall update order and inventory state only after receiving a
 valid payment result.
Requirement Meaning: The Merchant requires the system to update order and inventory state only
 after receiving a valid payment result.
Purpose: This requirement establishes the order completion capability needed by the end-to-end
 purchase and payment chain.
Primary Actor(s): Merchant service
 
Preconditions: An order/checkout exists and a payment result is received.
 
Trigger: The Merchant receives payment outcome data.
 
Main Flow
1. Validate the payment result and transaction association.
 
2. If approved, complete the order.
 
3. Reduce inventory within the confirmed transaction.
 

## Page 18

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 18
4. If declined/invalid, reject or leave the order incomplete; if pending, retain pending status.
 
Alternative / Failure Flow: Invalid, declined or pending results must not complete the order or reduce
 inventory.
Inputs: Payment result, receipt/reason, checkout/order and transaction ID.
 
Outputs: Completed, rejected/incomplete or pending order state; updated inventory only for valid
 approval.
Related Business Rules: BR-11, BR-12 and BR-15.
 
Dependencies: FR-10, FR-11 and FR-12.
 
Acceptance Criteria: Given an existing order and payment result; when the Merchant processes the
 result; then only a valid approved result completes the order and updates inventory.
Testability: Order and inventory assertions for approved, declined, invalid and pending results.
 
Ambiguities / Notes: Follow-on behavior after pending is not defined.
 
Priority: Priority is not explicitly specified in the proposal.
 
6.14 FR-14 - Audit event collection
Requirement ID: FR-14
 
Requirement Name: Audit event collection
 
Original Requirement: Every component shall emit structured events containing trace, transaction,
 actor, action, timestamp and outcome data.
Requirement Meaning: Every component requires the system to emit structured events containing
 trace, transaction, actor, action, timestamp and outcome data.
Purpose: This requirement establishes the audit event collection capability needed by the end-to-end
 purchase and payment chain.
Primary Actor(s): All five system components; Audit service
 
Preconditions: A critical action or state transition occurs.
 
Trigger: The component performs or rejects a traceable operation.
 
Main Flow
1. Create a structured event.
 
2. Populate trace ID, transaction ID, actor, action, timestamp and outcome.
 
3. Send or persist it through the audit capability.
 
4. Retain it as immutable or append-only evidence.
 
Alternative / Failure Flow: Event-delivery failure handling is not fully specified; observability must
 expose the failure.
Inputs: Operation context and outcome.
 
Outputs: Structured audit event.
 
Related Business Rules: BR-15.
 
Dependencies: Cross-cutting dependency on FR-02 through FR-13, FR-16 and FR-17.
 

## Page 19

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 19
Acceptance Criteria: Given a critical transition in any component; when the transition succeeds or
 fails; then a complete structured event is recorded with all six required data categories.
Testability: Field-completeness and append-only event tests correlated across an end-to-end trace.
 
Ambiguities / Notes: The proposal does not define retention duration or event transport.
 
Priority: Priority is not explicitly specified in the proposal.
 
6.15 FR-15 - Audit and monitoring dashboard
Requirement ID: FR-15
 
Requirement Name: Audit and monitoring dashboard
 
Original Requirement: The Audit service shall provide searchable transaction timelines, verification
 results, errors and component health information.
Requirement Meaning: The Audit service requires the system to provide searchable transaction
 timelines, verification results, errors and component health information.
Purpose: This requirement establishes the audit and monitoring dashboard capability needed by the
 end-to-end purchase and payment chain.
Primary Actor(s): Authorized administrator/team member; Audit service
 
Preconditions: Audit events and health signals are available.
 
Trigger: An authorized operator opens the dashboard or performs a search.
 
Main Flow
1. Accept trace, transaction or relevant search criteria.
 
2. Build the correlated transaction timeline.
 
3. Display verification results and errors.
 
4. Display component health information.
 
Alternative / Failure Flow: When data is unavailable, show a clear absence or diagnostic state; exact
 behavior is unspecified.
Inputs: Search criteria, structured events and health data.
 
Outputs: Search results, transaction timeline, verification/error details and service health.
 
Related Business Rules: BR-01 and BR-15.
 
Dependencies: FR-01 and FR-14.
 
Acceptance Criteria: Given authorized access and collected audit data; when an operator searches or
 views system status; then the dashboard returns correlated timelines, verification results, errors and
component health.
Testability: Search-by-trace/transaction and injected-health/error scenarios.
 
Ambiguities / Notes: Search filters, health thresholds and retention period are design details.
 
Priority: Priority is not explicitly specified in the proposal.
 
6.16 FR-16 - Failure-safe rejection
Requirement ID: FR-16
 
Requirement Name: Failure-safe rejection
 

## Page 20

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 20
Original Requirement: The system shall reject expired evidence, altered checkout data, invalid
 signatures, insufficient funds, duplicate execution and unauthorized access.
Requirement Meaning: The system requires the system to reject expired evidence, altered checkout
 data, invalid signatures, insufficient funds, duplicate execution and unauthorized access.
Purpose: This requirement establishes the failure-safe rejection capability needed by the end-to-end
 purchase and payment chain.
Primary Actor(s): All receiving components; Shopper/User; administrator
 
Preconditions: A protected action or payment attempt is presented.
 
Trigger: A required validation or authorization check fails, or a duplicate is detected.
 
Main Flow
1. Detect the supported failure deterministically.
 
2. Prevent the prohibited state change or duplicate side effect.
 
3. Return a structured rejection or the stored duplicate result as applicable.
 
4. Emit a traceable audit event and display an understandable status.
 
Alternative / Failure Flow: Recovery after rejection is defined only where renewed approval is
 required for changed terms; other recovery is unspecified.
Inputs: Identity, evidence, checkout, account, balance, limits and idempotency data.
 
Outputs: Safe rejection, stored duplicate result or pending status; no prohibited side effect.
 
Related Business Rules: BR-01, BR-07, BR-10, BR-13, BR-14 and BR-15.
 
Dependencies: FR-01, FR-05, FR-10, FR-11, FR-12 and FR-14.
 
Acceptance Criteria: Given any listed failure condition; when the protected operation is attempted;
 then the system rejects or safely reuses the prior result, prevents invalid side effects and records the
outcome.
Testability: Negative suite for every named failure condition.
 
Ambiguities / Notes: The word 'reject' for duplicate execution means preventing a second execution;
 FR-11/NFR-05 require reuse of the stored result.
Priority: Priority is not explicitly specified in the proposal.
 
6.17 FR-17 - Administrative demo controls
Requirement ID: FR-17
 
Requirement Name: Administrative demo controls
 
Original Requirement: Authorized team members shall be able to reset mock data, inspect service
 status and prepare reproducible demonstration scenarios.
Requirement Meaning: Authorized team members requires the system to be able to reset mock data,
 inspect service status and prepare reproducible demonstration scenarios.
Purpose: This requirement establishes the administrative demo controls capability needed by the
 end-to-end purchase and payment chain.
Primary Actor(s): Authorized team member/administrator
 
Preconditions: The operator has the appropriate mock administrator role.
 

## Page 21

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 21
Trigger: A demonstration setup, reset or service inspection is requested.
 
Main Flow
1. Authorize the administrative operation.
 
2. Reset supported mock data when requested.
 
3. Inspect service status.
 
4. Prepare a reproducible scenario and record administrative actions.
 
Alternative / Failure Flow: Reject non-authorized requests; behavior for partial reset failure is not
 specified.
Inputs: Administrative command and scenario/reset parameters.
 
Outputs: Reset confirmation, service status and reproducible scenario state.
 
Related Business Rules: BR-01, BR-15 and BR-16.
 
Dependencies: FR-01, FR-14 and FR-15.
 
Acceptance Criteria: Given an authorized team member; when reset, status inspection or scenario
 preparation is requested; then the selected demo control completes reproducibly and is not available to
unauthorized identities.
Testability: Role-negative test plus repeatable reset and scenario execution test.
 
Ambiguities / Notes: The proposal does not define the exact reset scope or scenario format.
 
Priority: Priority is not explicitly specified in the proposal.
 

## Page 22

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 22
7. Functional Requirement Grouping
Functional Area
Related FR IDs
Purpose
Identity and Access
FR-01
Mock identities and role-appropriate access.
Shopping Agent and Progress
FR-02, FR-03
Capture intent/constraints and stream user-visible progress.
Product Discovery and Validation
FR-04, FR-05
Find products and confirm current terms.
Cart / Checkout
FR-06
Create the exact expiring checkout.
Trusted Review and Approval
FR-07
Present exact terms and obtain explicit decision.
Checkout Mandate and Payment
Mandate
FR-08, FR-09
Create verifiable checkout and payment authority evidence.
Mandate Verification
FR-10
Verify every required evidence property.
Mock Bank / Payment
FR-11, FR-12
Authorize safely, record once and return the result.
Order Processing
FR-13
Complete and reduce inventory only after valid payment.
Audit and Monitoring
FR-14, FR-15
Collect events, search timelines and inspect health.
Failure Handling
FR-16
Reject unsafe conditions without invalid side effects.
Administrative Controls
FR-17
Reset and prepare reproducible demonstrations.
8. Functional Requirement Dependencies
The dependencies form a controlled chain from identity and intent through checkout, evidence,
payment, order and audit. Cross-cutting access, failure and audit requirements constrain multiple stages.
Requirement
Depends On
Reason
FR-01
None for initial access; it enables all protected flows.
The dependency supplies a required precondition, trusted input or
cross-cutting evidence.
FR-02
FR-01.
The dependency supplies a required precondition, trusted input or
cross-cutting evidence.
FR-03
FR-02 and the producing requirement for each status.
The dependency supplies a required precondition, trusted input or
cross-cutting evidence.
FR-04
FR-02.
The dependency supplies a required precondition, trusted input or
cross-cutting evidence.
FR-05
FR-04.
The dependency supplies a required precondition, trusted input or
cross-cutting evidence.
FR-06
FR-05.
The dependency supplies a required precondition, trusted input or
cross-cutting evidence.
FR-07
FR-01, FR-06 and FR-10 for evidence verification.
The dependency supplies a required precondition, trusted input or
cross-cutting evidence.
FR-08
FR-05, FR-06, FR-07 and FR-10.
The dependency supplies a required precondition, trusted input or
cross-cutting evidence.
FR-09
FR-07, FR-08 and FR-10.
The dependency supplies a required precondition, trusted input or
cross-cutting evidence.
FR-10
FR-01, FR-08 and FR-09.
The dependency supplies a required precondition, trusted input or
cross-cutting evidence.
FR-11
FR-09 and FR-10.
The dependency supplies a required precondition, trusted input or
cross-cutting evidence.
FR-12
FR-11 and FR-14.
The dependency supplies a required precondition, trusted input or
cross-cutting evidence.
FR-13
FR-10, FR-11 and FR-12.
The dependency supplies a required precondition, trusted input or
cross-cutting evidence.
FR-14
Cross-cutting dependency on FR-02 through FR-13, FR-16
and FR-17.
The dependency supplies a required precondition, trusted input or
cross-cutting evidence.
FR-15
FR-01 and FR-14.
The dependency supplies a required precondition, trusted input or
cross-cutting evidence.
FR-16
FR-01, FR-05, FR-10, FR-11, FR-12 and FR-14.
The dependency supplies a required precondition, trusted input or
cross-cutting evidence.


## Page 23

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 23
Requirement
Depends On
Reason
FR-17
FR-01, FR-14 and FR-15.
The dependency supplies a required precondition, trusted input or
cross-cutting evidence.


## Page 24

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 24
9. Non-Functional Requirement Analysis
Every non-functional requirement from Appendix C is analyzed below. Measurable targets remain
unchanged.
9.1 NFR-01 - Security
NFR ID: NFR-01
 
Quality Attribute: Security
 
Original Measurable Requirement: All deployed communication shall use TLS; secrets shall not be
 stored in source control; authorization shall follow least privilege.
Requirement Meaning: Deployed communication uses TLS, secrets remain outside source control,
 and authorization follows least privilege.
Why It Matters: The system exchanges identity and signed payment evidence across trust boundaries.
 
Affected Areas: All deployed interfaces, configuration and role access.
 
Measurement / Target: 100% of deployed communication uses TLS; zero secrets in source control;
 permissions limited to required operations.
Validation Method: TLS/configuration inspection, repository secret scan and role-negative tests.
 
Failure Condition: Any plaintext deployed channel, committed secret or excessive privilege.
 
Related Functional Requirements: FR-01, FR-08 to FR-12, FR-16 and FR-17.
 
Implementation Consideration: OIDC/OAuth 2.0, signatures, TLS and RBAC are selected
 technologies; exact provider and secret store remain design choices.
9.2 NFR-02 - Deterministic controls
NFR ID: NFR-02
 
Quality Attribute: Deterministic controls
 
Original Measurable Requirement: Price, inventory, mandate, signature, expiry, balance and
 payment-state decisions shall be executed by deterministic application code, not solely by an LLM.
Requirement Meaning: Price, inventory, mandate, signature, expiry, balance and payment-state
 decisions are executed by application code rather than solely by an LLM.
Why It Matters: Payment safety must not depend on probabilistic model output.
 
Affected Areas: Merchant validation, mandate verification, Mock Bank decisions and order state
 changes.
Measurement / Target: Every listed decision has a deterministic code path and repeatable test result.
 
Validation Method: Unit/negative tests and code review proving the LLM cannot bypass decision
 functions.
Failure Condition: A listed decision is accepted solely because of model output.
 
Related Functional Requirements: FR-05, FR-08 to FR-13 and FR-16.
 
Implementation Consideration: Keep the LLM provider-neutral and outside authorization logic.
 
9.3 NFR-03 - Auditability
NFR ID: NFR-03
 

## Page 25

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 25
Quality Attribute: Auditability
 
Original Measurable Requirement: Every critical state transition shall produce an immutable or
 append-only audit event linked by trace and transaction identifiers.
Requirement Meaning: Each critical state transition produces immutable or append-only audit
 evidence linked by trace and transaction IDs.
Why It Matters: The purchase and authorization chain must be reconstructable.
 
Affected Areas: All components and the Audit service.
 
Measurement / Target: One complete audit event for every critical transition, with
 immutable/append-only retention behavior.
Validation Method: End-to-end trace reconciliation and mutation-prevention tests.
 
Failure Condition: A critical transition is missing, uncorrelated or mutable.
 
Related Functional Requirements: FR-14, FR-15 and all critical business-flow FRs.
 
Implementation Consideration: Structured logs and an audit-event store are selected.
 
9.4 NFR-04 - Performance
NFR ID: NFR-04
 
Quality Attribute: Performance
 
Original Measurable Requirement: At 25 concurrent demo users, at least 95% of non-LLM API
 requests should complete within 2 seconds in the test environment.
Requirement Meaning: The non-LLM API path must meet a measurable response target under the
 stated demonstration load.
Why It Matters: Interactive review and payment progress require predictable service responsiveness.
 
Affected Areas: Non-LLM APIs across all services.
 
Measurement / Target: At 25 concurrent demo users, at least 95% of non-LLM API requests complete
 within 2 seconds in the test environment.
Validation Method: Locust load test with percentile report and 25 concurrent users.
 
Failure Condition: Fewer than 95% complete within 2 seconds under the defined test.
 
Related Functional Requirements: FR-03 to FR-17 where non-LLM APIs are used.
 
Implementation Consideration: LLM latency is explicitly excluded from this target.
 
9.5 NFR-05 - Reliability and idempotency
NFR ID: NFR-05
 
Quality Attribute: Reliability and idempotency
 
Original Measurable Requirement: A repeated payment request with the same idempotency key shall
 not create a second ledger entry or duplicate order completion.
Requirement Meaning: Repeating a payment request with the same idempotency key must not create a
 second ledger entry or duplicate order completion.
Why It Matters: Retries and duplicate delivery must not charge or fulfill twice.
 
Affected Areas: Mock Bank, ledger, payment result and Merchant order completion.
 

## Page 26

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 26
Measurement / Target: Exactly one ledger effect and at most one order completion per idempotency
 key.
Validation Method: Concurrent and sequential duplicate-request tests.
 
Failure Condition: Any repeated key creates a second ledger entry or completion.
 
Related Functional Requirements: FR-11, FR-12, FR-13 and FR-16.
 
Implementation Consideration: Persist and return the prior decision/result for duplicates.
 
9.6 NFR-06 - Data integrity
NFR ID: NFR-06
 
Quality Attribute: Data integrity
 
Original Measurable Requirement: Database transactions and constraints shall prevent negative
 balances, invalid state transitions and inventory reduction without confirmed payment.
Requirement Meaning: Transactions and constraints prevent negative balances, invalid state changes
 and inventory reduction without confirmed payment.
Why It Matters: Financial and order records must remain mutually consistent.
 
Affected Areas: Account, ledger, order, inventory and transaction state.
 
Measurement / Target: Zero prohibited state or balance/inventory outcomes in transactional and
 negative tests.
Validation Method: Database constraint, rollback, concurrency and state-transition tests.
 
Failure Condition: Negative balance, illegal transition or unconfirmed inventory reduction.
 
Related Functional Requirements: FR-05, FR-11, FR-12, FR-13 and FR-16.
 
Implementation Consideration: PostgreSQL transactional constraints are selected.
 
9.7 NFR-07 - Recoverability
NFR ID: NFR-07
 
Quality Attribute: Recoverability
 
Original Measurable Requirement: Choreo shall provide health-checked managed deployment; the
 documented Docker Compose fallback shall restore the complete demo environment within 10
minutes.
Requirement Meaning: Managed deployment is health checked and the documented local fallback can
 restore the complete demo environment within 10 minutes.
Why It Matters: The project must remain demonstrable if managed access is delayed or unavailable.
 
Affected Areas: Deployment, data setup, service health and operating documentation.
 
Measurement / Target: Complete Docker Compose demo restoration within 10 minutes; health checks
 on managed deployment.
Validation Method: Timed clean-environment restoration drill and health-check verification.
 
Failure Condition: The complete demo cannot be restored within 10 minutes or required health checks
 are absent.
Related Functional Requirements: FR-15 and FR-17; indirectly all runtime FRs.
 
Implementation Consideration: WSO2 Choreo is primary; Docker Compose is the defined fallback.
 

## Page 27

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 27
9.8 NFR-08 - Usability and accessibility
NFR ID: NFR-08
 
Quality Attribute: Usability and accessibility
 
Original Measurable Requirement: The human-present flow shall clearly show item, merchant, price,
 expiry, constraints and decision status, with keyboard-accessible controls and readable errors.
Requirement Meaning: The human-present flow clearly displays purchase terms and decision status
 with keyboard-accessible controls and readable errors.
Why It Matters: Explicit, informed user control is a central project goal.
 
Affected Areas: Shopping, trusted review, approval, payment result and errors.
 
Measurement / Target: Item, merchant, price, expiry, constraints and status are visible; controls are
 keyboard accessible; errors are readable.
Validation Method: Task-based usability review, keyboard-only walkthrough and UI assertions.
 
Failure Condition: A required term/status is hidden, a core control is not keyboard accessible, or an
 error is unclear.
Related Functional Requirements: FR-03, FR-07, FR-12, FR-15 and FR-16.
 
Implementation Consideration: React, TypeScript and Tailwind CSS are selected for responsive
 interfaces.
9.9 NFR-09 - Maintainability
NFR ID: NFR-09
 
Quality Attribute: Maintainability
 
Original Measurable Requirement: Components shall use documented interfaces, modular code, code
 review and automated tests. Critical backend logic should target at least 75% statement coverage.
Requirement Meaning: The components use documented interfaces, modular code, review and
 automated tests, with a coverage target for critical backend logic.
Why It Matters: Five owners must integrate and evolve independent components safely.
 
Affected Areas: All source code, interfaces, tests and review workflow.
 
Measurement / Target: Critical backend logic targets at least 75% statement coverage; documented
 interfaces and code review are required.
Validation Method: Coverage report, interface documentation check and review history.
 
Failure Condition: Critical coverage is below target or required interface/review/test evidence is
 absent.
Related Functional Requirements: Supports all FRs.
 
Implementation Consideration: Ruff, mypy, TypeScript compiler, ESLint, Prettier, pytest, Vitest and
 Playwright are selected tools.
9.10 NFR-10 - Portability
NFR ID: NFR-10
 
Quality Attribute: Portability
 

## Page 28

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 28
Original Measurable Requirement: The application shall deploy on WSO2 Choreo and run locally
 through Docker Compose on supported Windows or Linux development machines.
Requirement Meaning: The application runs on the managed target and locally on supported Windows
 or Linux machines.
Why It Matters: The team needs both managed delivery and reproducible local operation.
 
Affected Areas: Packaging, configuration and deployment.
 
Measurement / Target: Successful WSO2 Choreo deployment and successful Docker Compose startup
 on supported Windows or Linux development machines.
Validation Method: Deployment smoke tests in both target modes.
 
Failure Condition: The application cannot run in either required mode.
 
Related Functional Requirements: All runtime FRs; particularly FR-17 for reproducible
 demonstration.
Implementation Consideration: Each component supplies a Dockerfile, health check and
 configuration.
9.11 NFR-11 - Interoperability
NFR ID: NFR-11
 
Quality Attribute: Interoperability
 
Original Measurable Requirement: Inter-component payloads shall follow versioned JSON schemas
 and documented REST, A2A or MCP interaction patterns.
Requirement Meaning: Inter-component payloads follow versioned JSON schemas and documented
 REST, A2A or MCP interaction patterns.
Why It Matters: Independent components and protocols must exchange compatible evidence and
 results.
Affected Areas: Every inter-component API and message.
 
Measurement / Target: All payloads validate against pinned, versioned schemas and documented
 interaction contracts.
Validation Method: Contract/schema tests and interface-document review.
 
Failure Condition: An exchanged payload violates its declared schema/version or lacks a documented
 pattern.
Related Functional Requirements: FR-03 to FR-15.
 
Implementation Consideration: The proposal intentionally leaves the exact REST/A2A/MCP
 allocation to interface design; versions must be pinned.
9.12 NFR-12 - Privacy
NFR ID: NFR-12
 
Quality Attribute: Privacy
 
Original Measurable Requirement: Only mock data shall be used; components shall minimize
 disclosures and shall not place credentials, private keys or complete tokens in logs.
Requirement Meaning: Only mock data is used, disclosures are minimized, and credentials, private
 keys and complete tokens never appear in logs.


## Page 29

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 29
Why It Matters: Even a reference system should demonstrate safe handling of identity and credential
 material.
Affected Areas: Data fixtures, logs, audit events, errors and credentials.
 
Measurement / Target: 100% mock data; zero credential, private-key or complete-token leakage in
 logs.
Validation Method: Fixture review, log scanning and negative security tests.
 
Failure Condition: Real sensitive data is used or prohibited material appears in logs.
 
Related Functional Requirements: FR-01, FR-09, FR-14, FR-15 and FR-17.
 
Implementation Consideration: Credential references may be stored; secret values must not be logged
 or committed.
9.13 NFR-13 - Observability
NFR ID: NFR-13
 
Quality Attribute: Observability
 
Original Measurable Requirement: Every request shall carry a trace ID, and the system shall expose
 structured logs, service health and transaction status sufficient to diagnose end-to-end failures.
Requirement Meaning: Every request carries a trace ID and the system exposes structured logs,
 service health and transaction status sufficient for diagnosis.
Why It Matters: End-to-end failures cross multiple components and require correlation.
 
Affected Areas: All requests, logs, health endpoints, status updates and audit views.
 
Measurement / Target: Every request has a trace ID; diagnostic data can reconstruct the failing
 component and transaction state.
Validation Method: Trace-propagation tests, injected failure walkthrough and dashboard inspection.
 
Failure Condition: A request cannot be correlated or a failure cannot be diagnosed from exposed data.
 
Related Functional Requirements: FR-03, FR-14, FR-15 and FR-16.
 
Implementation Consideration: Structured logs, metrics and trace IDs are selected.
 

## Page 30

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 30
10. Functional vs Non-Functional Requirements
A functional requirement states what behavior the system must provide. A non-functional requirement
states how well that behavior must work or the constraint under which it operates.
Dimension
Functional Requirement
Non-Functional Requirement
Question
What must the system do?
How well or under what constraint must it operate?
AgentOps example
FR-11 requires balance, limit and duplicate checks before
payment decision.
NFR-05 requires the same idempotency key to create no
duplicate ledger/order effect.
Verification
Behavioral scenario and expected output.
Measurement, inspection, load, security or quality test.
11. Business Rules
The following BR identifiers are created for requirements-analysis documentation and are not original
proposal requirement IDs.
BR ID
Business Rule
Related FR/NFR
Reason
BR-01
Only identities with the required mock role may perform a protected operation.
FR-01, FR-15 to FR-17; NFR-01
Preserves role-appropriate access
and least privilege.
BR-02
The original shopping intent and its constraints remain associated with the
session.
FR-02 to FR-04
Preserves the relationship between
request and later choices.
BR-03
Current price and sufficient inventory must be validated before checkout
creation or approval.
FR-05, FR-06; NFR-02
Prevents stale or unavailable terms.
BR-04
The Wallet must show exact item, merchant, amount, expiry and constraints
before approval.
FR-07; NFR-08
Enables informed consent.
BR-05
Explicit approval must precede creation of Payment Mandate evidence.
FR-07, FR-09
Prevents payment authority from
being inferred from shopping
intent.
BR-06
Checkout and payment evidence must be bound to the exact approved checkout.
FR-08, FR-09
Prevents substitution of terms.
BR-07
Schema, signature, expiry, identity, checkout binding and applicable constraints
must verify before protected processing.
FR-08 to FR-10, FR-16
Maintains evidence integrity.
BR-08
Price, stock, mandate, signature, expiry, balance and state decisions are
deterministic application decisions.
FR-05, FR-10, FR-11; NFR-02
Prevents LLM override of safety
controls.
BR-09
The Mock Bank checks account status, balance, limits and idempotency before
deciding payment.
FR-11
Defines payment authorization
conditions.
BR-10
One idempotency key produces no more than one ledger effect and order
completion.
FR-11 to FR-13; NFR-05
Prevents duplicate execution.
BR-11
An order may complete only after a valid approved payment result.
FR-13; NFR-06
Links fulfillment to confirmed
payment.
BR-12
Inventory must not be reduced without confirmed payment.
FR-13; NFR-06
Protects stock integrity.
BR-13
Changed terms require renewed approval.
FR-05, FR-07 to FR-09, FR-16
Maintains consent to the actual
terms.
BR-14
Failures return a structured rejection or pending state without prohibited side
effects.
FR-11, FR-12, FR-16
Creates safe and diagnosable
outcomes.
BR-15
Every critical transition records actor, time, trace, transaction, action and
outcome.
FR-14, FR-15; NFR-03, NFR-13
Enables reconstruction and
diagnosis.
BR-16
Only simulated identities, products and funds are used.
Scope; FR-01, FR-17; NFR-12
Keeps the project a safe reference
implementation.


## Page 31

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 31
12. Data Requirement Analysis
This is requirement-level data analysis. It identifies information the system needs without defining a
database schema.
Data Object
Purpose
Created By
Used By
Important Information
Validation
Persistence
Need
Mock Identity and
Role
Authenticate and
authorize participants
Demo
setup/admin
All components
Principal ID, role, status
Known role; permitted
action
Yes - configurati
on/account state
Shopping Session
Retain end-to-end
conversational context
Shopping Agent
Shopping Agent, UI,
Audit
Session ID, original intent,
constraints, status, trace ID
Session/trace
uniqueness
Yes
Shopping Request
Capture the user's
original intent
Shopper/User
Shopping Agent,
Merchant search
Original text and constraints
Input validation and
trace association
Yes
Product
Represent catalogue
choices
Merchant
Agent, checkout
ID, merchant, price, stock,
availability
Current price and
stock
Yes
Checkout
State the exact
purchase terms
Merchant
Agent, Wallet,
mandates, order
Item, quantity, price,
merchant, total, expiry, status
Totals, expiry and
current terms
Yes
Checkout Mandate
Provide verifiable
checkout evidence
Merchant/system
Wallet, Merchant,
Mock Bank where
applicable
Schema, signature, expiry,
checkout hash, identities,
constraints
Schema, signature,
expiry, binding,
identity
Yes - evidence
metadata
Payment Mandate
Carry explicit
payment authority
Wallet
Mock Bank, Wallet
Credential reference, approval,
amount/constraints, checkout
binding, signature
Signature, expiry,
binding, identity and
constraints
Yes - evidence
metadata
Mock Account
Support simulated
authorization
Mock Bank/demo
setup
Mock Bank
Account status, balance and
limits
Non-negative balance
and active/limit rules
Yes
PaymentTransactio
n
Record one payment
attempt and result
Mock Bank
Wallet, Merchant,
Audit
Transaction ID, idempotency
key, amount, status, reason,
receipt ID
Valid lifecycle and
idempotency
Yes
Ledger Entry
Record approved
mock financial effect
Mock Bank
Mock Bank, Audit
Transaction, amount, decision
and time
Exactly-once effect;
balance integrity
Yes - append-on
ly/transactional
Receipt or
Rejection Result
Return a structured
payment outcome
Mock Bank
Wallet, Merchant, User
Status, transaction,
receipt/reason
Authentic association
and valid status
Yes where
required for
audit
Order
Track fulfillment
outcome
Merchant
Merchant, User, Audit
Order ID, checkout/transaction
link, status, total
Only valid payment
can complete
Yes
Inventory State
Track available
quantities
Merchant
Search, checkout and
order completion
Product and quantity
No unconfirmed
reduction; no invalid
quantity
Yes
Audit Event
Provide immutable
transition evidence
Every component
Audit
service/dashboard
Trace, transaction, actor,
action, timestamp, outcome
Required fields and
append-only behavior
Yes
Service
Health/Metric
Support diagnosis and
monitoring
Each component/p
latform
Audit
dashboard/operator
Service status and diagnostic
measurements
Freshness/availability
criteria are unspecified
Yes or queryable
operational state
13. External Interface Requirements
The proposal states required interactions and selected technologies, but technology names do not
automatically become separate functional requirements. REST/JSON, A2A and MCP are documented
interaction options; WebSockets and SSE are real-time transport alternatives. Exact allocation is
preserved as design flexibility.
Interaction
Required Information/Behavior
Stated Technology or Flexibility
Requirements
User - Shopping Agent
Natural-language request and streamed progress
React/TypeScript UI; WebSockets, SSE where
appropriate
FR-02, FR-03; NFR-08
Shopping Agent - Merchant
Search criteria, product options and checkout
request
Versioned JSON over documented REST, A2A or
MCP pattern
FR-04 to FR-06; NFR-11
Merchant - Wallet
Checkout and Checkout Mandate/evidence for
trusted review
Versioned signed evidence; exact transport
allocated during design
FR-07, FR-08, FR-10
Wallet - Mock Bank
Signed Payment Mandate and idempotency
context
Versioned JSON/evidence over documented
secure API
FR-09 to FR-12; NFR-01,
NFR-11
Mock Bank - Merchant/Wallet
Approved, declined or pending result;
receipt/rejection
Structured, correlated result payload
FR-12, FR-13
All Components - Audit
Structured events, trace and health information
Structured logs/event store/health interfaces
FR-14, FR-15; NFR-03,
NFR-13


## Page 32

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 32
Interaction
Required Information/Behavior
Stated Technology or Flexibility
Requirements
Identity/Authorization Interface
Participant authentication and role context
OIDC/OAuth 2.0 and RBAC are selected
technologies
FR-01; NFR-01


## Page 33

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 33
14. Security Requirement Analysis
Security centers on informed authorization, verifiable evidence, deterministic checks, least privilege,
protected transport, idempotency and safe logging. The proposal does not prescribe an exact identity
provider, key-management product or cryptographic library.
Security Area
Mapped Requirements
Required Outcome
Authentication and role authorization
FR-01, FR-16; NFR-01
Identify participants and enforce role-appropriate, least-privilege access.
Transport protection
NFR-01
Use TLS for all deployed communication.
Secret handling
NFR-01, NFR-12
Keep secrets out of source control and prohibited material out of logs.
Checkout and payment evidence
integrity
FR-08 to FR-10; NFR-02
Verify schema, signature, expiry, binding, identity and constraints
deterministically.
Duplicate-payment protection
FR-11, FR-16; NFR-05
Use idempotency so retries create no second financial/order effect.
Tamper and unauthorized rejection
FR-10, FR-16
Reject altered data, invalid signatures and unauthorized access.
Privacy and disclosure minimization
NFR-12
Use only mock data and avoid credentials, private keys and complete
tokens in logs.
Security testing
Evaluation plan
Use OWASP ZAP and altered, expired and duplicate evidence fixtures.
15. Failure and Exception Requirements
Failure Condition
Detection
Expected System Response
Related FR/NFR
Required Audit
Behavior
Recovery Behavior
Unauthorized access
Role/permission
validation
Reject the operation with a clear
status
FR-01, FR-16; NFR-01
Record actor, action and
rejection
No automatic
recovery specified;
use an authorized
identity.
Product unavailable or
insufficient inventory
Current inventory
validation
Prevent checkout/approval and
show unavailable or changed terms
FR-04 to FR-06, FR-16
Record validation
outcome
User may revise
selection; exact loop
is not specified.
Price or checkout terms
changed
Current-term and
binding validation
Prevent use of stale terms and
require renewed approval
FR-05, FR-07 to FR-10,
FR-16
Record old/new
validation outcome
without leaking secrets
Exact restart point is
not fully specified.
Expired evidence
Expiry verification
Reject the mandate/evidence
FR-10, FR-16
Record evidence type and
rejection reason
Recovery behavior is
not fully specified in
the proposal.
Altered checkout or
binding failure
Hash/binding
comparison
Reject and prevent payment/order
state change
FR-08 to FR-10, FR-16
Record tamper/binding
failure
Recovery behavior is
not fully specified in
the proposal.
Invalid signature or
participant identity
Signature and identity
verification
Reject and prevent protected
processing
FR-10, FR-16; NFR-01
Record verification
failure without secrets
Recovery behavior is
not fully specified in
the proposal.
Inactive account,
insufficient funds or
limit failure
Mock Bank
deterministic account
checks
Decline payment and return
structured result
FR-11, FR-12, FR-16
Record decision and
reason
A new attempt may
require changed
conditions; retry rules
are unspecified.
Duplicate payment
request
Idempotency-key
lookup
Return the stored result and create
no second ledger/order effect
FR-11 to FR-13, FR-16;
NFR-05
Record duplicate
detection
Safe replay is defined;
no second execution
occurs.
Pending/decision
unavailable
Mock Bank cannot
produce a final decision
Return pending status and keep the
order pending
FR-11 to FR-13
Record pending outcome
Recovery behavior is
not fully specified in
the proposal.
Audit/health
information unavailable
Event or health query
failure
Expose a diagnosable unavailable
state
FR-14, FR-15; NFR-13
Record the operational
failure where possible
Detailed recovery is
unspecified;
deployment fallback
is covered by
NFR-07.


## Page 34

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 34
16. Assumptions
16.1 Explicit Assumptions
- All identities, products and funds are simulated.
 
- The accepted baseline is a human-present purchase flow.
 
- Live banking, real payments and production certification are excluded.
 
- Protocol versions will be pinned before implementation.
 
- WSO2 Choreo access and tools are subject to WSO2 provision.
 
- Docker Compose is the local development and fallback deployment option.
 
- LLM access is subject to availability and cost confirmation.
 
16.2 Analytical Assumptions
Each statement below is an interpretation for requirements analysis and is not explicitly defined as a
requirement in the proposal.
- Merchant, Wallet and Mock Bank are treated as separate logical trust boundaries because each
 verifies or decides different evidence.
- Pending terminates the current modeled payment attempt until a separately defined continuation rule
 exists.
- A selected equivalent AP2 checkout-evidence form must satisfy the same binding and verification
 outcomes as Checkout Mandate.
- Administrative reset actions should themselves be audited because they alter demo state.
 
17. Constraints
Constraint
Category
Impact
Only simulated identities, products and funds
Data/Security
Prevents production use and real financial exposure.
No live banking, real payment or production certification
Operational/Scope
The result remains a reference implementation.
Deterministic safety decisions
Security/Technical
LLM output cannot authorize payment or bypass
validation.
Pinned protocol versions before implementation
Technical
Interfaces and schemas must freeze against compatible
versions.
WSO2 Choreo primary, subject to access
Deployment
Managed delivery depends on external access.
Docker Compose fallback within 10 minutes
Deployment/Operational
Local reproducibility must be maintained.
Windows or Linux development machines; 8 GB minimum
Resource
Constrains supported development environment.
August 2026 to March 2027 faculty milestones
Academic/Schedule
Baseline and documentation must fit the fixed project
calendar.
Stretch work cannot delay baseline
Project
User-absent purchasing is deferred until acceptance.


## Page 35

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 35
18. External / Project Dependencies
Dependency
Purpose
Risk if Unavailable
Fallback if Defined
WSO2 Choreo access
Primary CI/CD and managed deployment
Managed target may be delayed
Docker Compose fallback
Docker and Docker Compose
Local integration, demo and recovery
No reproducible local
environment
No alternate fallback is defined
AP2 protocol/version
Checkout/payment evidence semantics
Schema or interoperability
mismatch
Pin before implementation
A2A and MCP versions
Agent/service interaction patterns
Contract incompatibility
Pin versions and use documented
REST/JSON where designed
Provider-neutral LLM access
Intent interpretation
Conversational interpretation
unavailable or costly
Exact fallback is not defined
PostgreSQL
Transactional state and evidence metadata
Runtime/data integrity affected
No alternative datastore is
defined
GitHub and automated test tools
Collaboration and evidence
Reduced review/reproducibility
Local Git/tests remain possible;
full fallback unspecified


## Page 36

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 36
19. Requirement Ambiguity Analysis
Not every open implementation choice is a requirement defect. The table distinguishes genuine
ambiguity from intentional flexibility, out-of-scope detail and future work.
Issue
Classification
Impact
Recommended Clarification
Blocks Imple
mentation?
Behavior after a Pending
payment result
Genuine Ambiguity
Order remains pending for the modeled
attempt, but retry, timeout and
cancellation are undefined.
Define ownership, timeout and allowed next
actions.
NO for
baseline demo
nstration;
YES before pr
oduction-like
retry design.
Exact restart point after
changed terms
Genuine Ambiguity
Renewed approval is required, but the
proposal does not identify which prior
state is re-entered.
Specify whether a new checkout/evidence pair
is created before Wallet review.
NO, provided
implementatio
n documents a
consistent
safe loop.
WebSockets versus SSE
Intentional Flexibility
Both are listed; selection affects
frontend transport but not required
user-visible behavior.
Record the chosen channel per event stream in
interface design.
NO
Checkout Mandate or
equivalent AP2 evidence
Intentional Flexibility
The evidence representation may vary
with the pinned AP2 version.
Pin the protocol version and document the
schema used.
NO, but
version
pinning is
required
before
interface
freeze.
User-absent purchasing
Stretch/Future
Requirement
It is explicitly outside the accepted
baseline until baseline completion.
Treat as a separate future requirement with
additional consent and security analysis.
NO
Protocol versions
Intentional Flexibility
AP2, A2A and MCP versions are not
fixed in the proposal; selecting them is
a future design decision.
Pin compatible versions before implementation
and contract tests.
YES for
detailed
interface impl
ementation,
not for
requirements
analysis.
Structured rejection and receipt
fields
Genuine Ambiguity
The required outcome is clear, but the
exact response schema is not.
Define codes, reason fields, retryability and
correlation identifiers.
NO for
architecture;
YES before
API contract
completion.
Audit retention duration and
event transport
Out-of-Scope Detail
Append-only behavior is required, but
transport and retention period are
unspecified.
Choose during technical design and document
operational limits.
NO
Exact OIDC provider and
key/secret store
Intentional Flexibility
This is normal design flexibility:
security outcomes are specified, while
provider and storage products are not.
Select managed or local tools that satisfy
NFR-01 and NFR-12.
NO
20. Requirement Conflict Analysis
No direct requirement conflict was identified. The following items are compatible design tensions or
explicitly resolved rules.
Potential Tension
Assessment
Resolution in Proposal
LLM flexibility vs deterministic control
Resolved constraint, not conflict
The LLM interprets intent; deterministic code owns price, evidence,
balance and state decisions.
Auditability vs performance
Engineering tension, not
contradiction
Both are required and independently measurable; asynchronous
implementation may be considered without losing events.
Security vs usability
Engineering tension, not
contradiction
Exact review and readable errors provide usability while verification and
least privilege provide security.
Idempotency vs repeated requests
Resolved behavior
Repeated keys return the prior result without duplicate effects.
Checkout expiry vs approval
Resolved sequencing
Expired evidence is rejected and changed terms require renewed approval.
Choreo primary vs Docker fallback
Intentional deployment
alternatives
Both modes are required for different operational conditions.


## Page 37

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 37
21. Requirement Validation
Completeness is judged at requirements level. A requirement is not marked incomplete merely because
low-level design is intentionally open.
Requirement ID
Clear
Complete
Consistent
Testable
Notes
FR-01
YES
YES
YES
YES
Measurable or behaviorally verifiable at the stated level.
FR-02
YES
YES
YES
YES
Measurable or behaviorally verifiable at the stated level.
FR-03
YES
PARTIAL
YES
YES
Channel/reconnection allocation is intentionally open.
FR-04
YES
YES
YES
YES
Measurable or behaviorally verifiable at the stated level.
FR-05
YES
YES
YES
YES
Measurable or behaviorally verifiable at the stated level.
FR-06
YES
YES
YES
YES
Measurable or behaviorally verifiable at the stated level.
FR-07
YES
YES
YES
YES
Measurable or behaviorally verifiable at the stated level.
FR-08
YES
PARTIAL
YES
YES
'Equivalent AP2 evidence' depends on the pinned version.
FR-09
YES
YES
YES
YES
Measurable or behaviorally verifiable at the stated level.
FR-10
YES
YES
YES
YES
Measurable or behaviorally verifiable at the stated level.
FR-11
YES
YES
YES
YES
Measurable or behaviorally verifiable at the stated level.
FR-12
YES
PARTIAL
YES
YES
Receipt and rejection schemas require interface detail.
FR-13
YES
YES
YES
YES
Measurable or behaviorally verifiable at the stated level.
FR-14
YES
YES
YES
YES
Measurable or behaviorally verifiable at the stated level.
FR-15
YES
PARTIAL
YES
YES
Search filters, retention and health thresholds are unspecified.
FR-16
YES
YES
YES
YES
Measurable or behaviorally verifiable at the stated level.
FR-17
YES
PARTIAL
YES
YES
Reset scope and scenario format are unspecified.
NFR-01
YES
YES
YES
YES
Measurable or behaviorally verifiable at the stated level.
NFR-02
YES
YES
YES
YES
Measurable or behaviorally verifiable at the stated level.
NFR-03
YES
YES
YES
YES
Measurable or behaviorally verifiable at the stated level.
NFR-04
YES
YES
YES
YES
Measurable or behaviorally verifiable at the stated level.
NFR-05
YES
YES
YES
YES
Measurable or behaviorally verifiable at the stated level.
NFR-06
YES
YES
YES
YES
Measurable or behaviorally verifiable at the stated level.
NFR-07
YES
PARTIAL
YES
YES
Restore target is measurable; exact readiness checklist must be documented.
NFR-08
YES
YES
YES
YES
Measurable or behaviorally verifiable at the stated level.
NFR-09
YES
YES
YES
YES
Measurable or behaviorally verifiable at the stated level.
NFR-10
YES
YES
YES
YES
Measurable or behaviorally verifiable at the stated level.
NFR-11
YES
PARTIAL
YES
YES
Protocol allocation is intentional flexibility; schemas must be pinned.
NFR-12
YES
PARTIAL
YES
PARTIAL
Zero secret leakage is testable; 'minimize disclosures' needs a data policy.
NFR-13
YES
PARTIAL
YES
YES
Diagnostic sufficiency needs a documented failure checklist.


## Page 38

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 38
22. Acceptance Criteria
Each criterion is derived from its corresponding Appendix B requirement and does not add new
functionality.
22.1 FR-01 - Mock identity and role access
Given: a configured mock identity and role
 
When: the identity requests a permitted or prohibited operation
 
Then: permitted access is allowed, prohibited access is rejected, and the actor is traceable
 
22.2 FR-02 - Conversational request capture
Given: an authorized user and an active shopping session
 
When: the user submits a natural-language shopping request
 
Then: the original request and extracted constraints are retained for subsequent product discovery
 
22.3 FR-03 - Agent response streaming
Given: an active shopping session
 
When: request, checkout or payment progress changes
 
Then: the user receives a correctly associated streamed update
 
22.4 FR-04 - Product discovery
Given: catalogue data and interpreted criteria
 
When: the Shopping Agent requests matching products
 
Then: the Merchant returns only matching options with merchant, price and availability data
 
22.5 FR-05 - Price and inventory validation
Given: a selected product and quantity
 
When: checkout creation or approval is requested
 
Then: current price and stock are validated deterministically before the checkout proceeds
 
22.6 FR-06 - Cart and checkout creation
Given: valid current price and sufficient inventory
 
When: checkout creation is requested
 
Then: the resulting checkout contains item, quantity, price, merchant, total, expiry and status
 
22.7 FR-07 - Trusted purchase review
Given: a valid checkout presented to the Wallet
 
When: the user reviews the purchase
 
Then: all exact terms are visible before an explicit approval or rejection is captured
 
22.8 FR-08 - Checkout evidence
Given: a validated merchant checkout
 

## Page 39

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 39
When: checkout evidence is produced
 
Then: the evidence is verifiably bound to the exact checkout and accepted only when valid
 
22.9 FR-09 - Payment mandate
Given: an approved, valid checkout and selected mock credential
 
When: the Wallet creates payment evidence
 
Then: a signed Payment Mandate is bound to that checkout and credential
 
22.10 FR-10 - Mandate verification
Given: received mandate evidence
 
When: verification is executed
 
Then: all required checks run deterministically and any failed check prevents the protected action
 
22.11 FR-11 - Payment execution
Given: a valid Payment Mandate and mock account
 
When: authorization is requested
 
Then: account status, balance, limits and duplication are checked before one decision is returned
 
22.12 FR-12 - Ledger and receipts
Given: a payment decision
 
When: the attempt is finalized
 
Then: one decision is recorded and the caller receives a receipt or structured rejection result without
 duplicate ledger effects
22.13 FR-13 - Order completion
Given: an existing order and payment result
 
When: the Merchant processes the result
 
Then: only a valid approved result completes the order and updates inventory
 
22.14 FR-14 - Audit event collection
Given: a critical transition in any component
 
When: the transition succeeds or fails
 
Then: a complete structured event is recorded with all six required data categories
 
22.15 FR-15 - Audit and monitoring dashboard
Given: authorized access and collected audit data
 
When: an operator searches or views system status
 
Then: the dashboard returns correlated timelines, verification results, errors and component health
 
22.16 FR-16 - Failure-safe rejection
Given: any listed failure condition
 
When: the protected operation is attempted
 

## Page 40

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 40
Then: the system rejects or safely reuses the prior result, prevents invalid side effects and records the
 outcome
22.17 FR-17 - Administrative demo controls
Given: an authorized team member
 
When: reset, status inspection or scenario preparation is requested
 
Then: the selected demo control completes reproducibly and is not available to unauthorized identities
 

## Page 41

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 41
23. Requirement Traceability Matrix
UML abbreviations: AD - Activity Diagram; CD - Class Diagram; SD - Sequence Diagram; PT-SM -
PaymentTransaction State Diagram; O-SM - Order State Diagram; CM-SM - CheckoutMandate State
Diagram. The matrix is intentionally limited to the six finalized diagrams specified for this analysis.
ID
Summary
Actor /
Stakeholder
Related Flow
Related UML
Related NFR / FR
Acceptance Test
FR-01
Mock identity and role
access
Shopper/User;
Administrator
Authenticate and
authorize
AD, CD
NFR-01, NFR-12
AT-01: Positive and negative
role-access tests for all five
role types.
FR-02
Conversational request
capture
Shopper/User
Capture shopping request
AD, CD, SD
NFR-13
AT-02: Submit requests with
budgets, quantities and
preferences; inspect stored
intent and constraints.
FR-03
Agent response
streaming
Shopper/User
Stream progress
AD, CD, SD
NFR-04, NFR-08,
NFR-13
AT-03: End-to-end test verifies
ordered progress events and
the displayed final state.
FR-04
Product discovery
Shopping Agent;
Merchant
Discover products
AD, CD, SD
NFR-02, NFR-11
AT-04: Catalogue search tests
cover matching, no-match and
unavailable products.
FR-05
Price and inventory
validation
Merchant
Validate price and
inventory
AD, CD, SD
NFR-02, NFR-06
AT-05: Positive stock tests
plus changed-price, zero-stock
and insufficient-quantity tests.
FR-06
Cart and checkout
creation
Merchant
Create checkout
AD, CD, SD
NFR-06, NFR-11
AT-06: Schema and
calculation tests verify every
required checkout field.
FR-07
Trusted purchase
review
Shopper/User;
Wallet
Review and approve
exact terms
AD, CD, SD,
CM-SM
NFR-08
AT-07: UI and accessibility
tests verify every term,
keyboard operation and both
decisions.
FR-08
Checkout evidence
Merchant; Wallet
Create/bind checkout
evidence
AD, CD, SD,
CM-SM
NFR-01, NFR-02,
NFR-11
AT-08: Signature, expiry,
identity, binding and alteration
fixtures.
FR-09
Payment mandate
Shopper/User;
Wallet
Create Payment Mandate
AD, CD, SD, PT-SM
NFR-01, NFR-12
AT-09: Positive signing and
negative
rejection/changed-term tests.
FR-10
Mandate verification
Receiving
components
Verify mandates
AD, CD, SD,
PT-SM, CM-SM
NFR-01, NFR-02
AT-10: Parameterized positive
and negative verification tests
for every required check.
FR-11
Payment execution
Mock Bank
Authorize/decline/pendin
g
AD, CD, SD, PT-SM
NFR-02, NFR-05,
NFR-06
AT-11: Approved,
inactive-account,
insufficient-funds, limit,
duplicate and pending cases.
FR-12
Ledger and receipts
Mock Bank
Record and return result
AD, CD, SD, PT-SM
NFR-03, NFR-05,
NFR-06
AT-12: Ledger cardinality and
response-schema tests for all
decision paths.
FR-13
Order completion
Merchant
Update order/inventory
AD, CD, SD, O-SM
NFR-05, NFR-06
AT-13: Order and inventory
assertions for approved,
declined, invalid and pending
results.
FR-14
Audit event collection
All components;
Audit service
Emit structured events
AD, CD, SD
NFR-03, NFR-12,
NFR-13
AT-14: Field-completeness
and append-only event tests
correlated across an end-to-end
trace.
FR-15
Audit and monitoring
dashboard
Administrator/team
member
Search timelines and
health
AD, CD
NFR-03, NFR-08,
NFR-13
AT-15:
Search-by-trace/transaction
and injected-health/error
scenarios.
FR-16
Failure-safe rejection
All
actors/components
Reject unsafe operations
AD, SD, PT-SM,
O-SM, CM-SM
NFR-01, NFR-02,
NFR-05, NFR-06
AT-16: Negative suite for
every named failure condition.
FR-17
Administrative demo
controls
Administrator/team
member
Reset and prepare demo
CD (access concept
only)
NFR-01, NFR-07,
NFR-10, NFR-12
AT-17: Role-negative test plus
repeatable reset and scenario
execution test.
NFR-01
Security
Project team /
affected actors
All deployed interfaces,
configuration and role
access.
AD/CD (partial)
Related FRs: FR-01,
FR-08 to FR-12, FR-16
and FR-17.
AT-01: TLS/configuration
inspection, repository secret
scan and role-negative tests.


## Page 42

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 42
ID
Summary
Actor /
Stakeholder
Related Flow
Related UML
Related NFR / FR
Acceptance Test
NFR-02
Deterministic controls
Project team /
affected actors
Merchant validation,
mandate verification,
Mock Bank decisions and
order state changes.
AD, CD, SD,
PT-SM, O-SM,
CM-SM
Related FRs: FR-05,
FR-08 to FR-13 and
FR-16.
AT-02: Unit/negative tests and
code review proving the LLM
cannot bypass decision
functions.
NFR-03
Auditability
Project team /
affected actors
All components and the
Audit service.
AD, CD, SD
Related FRs: FR-14,
FR-15 and all critical
business-flow FRs.
AT-03: End-to-end trace
reconciliation and
mutation-prevention tests.
NFR-04
Performance
Project team /
affected actors
Non-LLM APIs across all
services.
Not expected directly
Related FRs: FR-03 to
FR-17 where non-LLM
APIs are used.
AT-04: Locust load test with
percentile report and 25
concurrent users.
NFR-05
Reliability and
idempotency
Project team /
affected actors
Mock Bank, ledger,
payment result and
Merchant order
completion.
AD, CD, SD,
PT-SM, O-SM
Related FRs: FR-11,
FR-12, FR-13 and
FR-16.
AT-05: Concurrent and
sequential duplicate-request
tests.
NFR-06
Data integrity
Project team /
affected actors
Account, ledger, order,
inventory and transaction
state.
AD, CD, state
diagrams (partial)
Related FRs: FR-05,
FR-11, FR-12, FR-13
and FR-16.
AT-06: Database constraint,
rollback, concurrency and
state-transition tests.
NFR-07
Recoverability
Project team /
affected actors
Deployment, data setup,
service health and
operating documentation.
Not expected directly
Related FRs: FR-15
and FR-17; indirectly
all runtime FRs.
AT-07: Timed
clean-environment restoration
drill and health-check
verification.
NFR-08
Usability and
accessibility
Project team /
affected actors
Shopping, trusted review,
approval, payment result
and errors.
AD, SD (partial)
Related FRs: FR-03,
FR-07, FR-12, FR-15
and FR-16.
AT-08: Task-based usability
review, keyboard-only
walkthrough and UI assertions.
NFR-09
Maintainability
Project team /
affected actors
All source code,
interfaces, tests and
review workflow.
Not expected directly
Related FRs: Supports
all FRs.
AT-09: Coverage report,
interface documentation check
and review history.
NFR-10
Portability
Project team /
affected actors
Packaging, configuration
and deployment.
Not expected directly
Related FRs: All
runtime FRs;
particularly FR-17 for
reproducible
demonstration.
AT-10: Deployment smoke
tests in both target modes.
NFR-11
Interoperability
Project team /
affected actors
Every inter-component
API and message.
CD, SD (partial)
Related FRs: FR-03 to
FR-15.
AT-11: Contract/schema tests
and interface-document
review.
NFR-12
Privacy
Project team /
affected actors
Data fixtures, logs, audit
events, errors and
credentials.
Not expected directly
Related FRs: FR-01,
FR-09, FR-14, FR-15
and FR-17.
AT-12: Fixture review, log
scanning and negative security
tests.
NFR-13
Observability
Project team /
affected actors
All requests, logs, health
endpoints, status updates
and audit views.
AD, CD, SD (partial)
Related FRs: FR-03,
FR-14, FR-15 and
FR-16.
AT-13: Trace-propagation
tests, injected failure
walkthrough and dashboard
inspection.
24. Requirements <-> UML Consistency
The UML set is compatible with the proposal at its intended abstraction levels. Absence from a diagram
is not treated as a defect when the requirement is operational, deployment-related or otherwise outside
that diagram's purpose.
Requirement Group
Activity Diagram
Class Diagram
Sequence Diagram
Relevant State Diagram
Identity and request
Sign-in, authorization decision,
request and progress flow.
User, ShoppingSession and
ShoppingAgent responsibilities.
Request and search messages.
Not lifecycle-specific.
Product, price and
checkout
Discovery, selection, validation
and checkout activities.
Product, Checkout and
MerchantService structure.
Search, createCheckout and
validatePriceAndStock order.
CheckoutMandate begins
after checkout creation.
Trusted approval and
Checkout Mandate
Exact-term display,
approval/rejection and verification
branches.
Mandate hierarchy,
CheckoutMandate and
WalletService.
reviewCheckout, verifyMandate
and approval alternatives.
Awaiting Approval, Bound
for Payment and Rejected.
Payment Mandate and
execution
Mandate creation, verification,
account/idempotency checks and
results.
PaymentMandate, Account,
PaymentTransaction and
MockBankService.
Authorization, duplicate,
balance/limit and outcome
messages.
Created through Completed/
Rejected/Declined/Pending.
Order and inventory
Valid result processing and
completion/pending/rejection
outcomes.
Order, Product and
MerchantService operations.
completeOrder after payment
confirmation.
Awaiting Payment Result to
Completed/Rejected/Pending
.
Audit and monitoring
Audit-event paths and final
correlation/health activity.
AuditService and AuditEvent
fields/operations.
collectEvent messages at critical
points.
State diagrams provide
transition sources for audit,
not audit storage.


## Page 43

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 43
Requirement Group
Activity Diagram
Class Diagram
Sequence Diagram
Relevant State Diagram
Administrative controls
Not central to the end-to-end
Activity Diagram.
User role and service-health
concepts offer partial support.
Not shown in the primary
purchase sequence.
Not lifecycle-specific.
25. Requirement Coverage Analysis
Method: each of the 30 Appendix B/C requirements is classified from the traceability matrix according
to whether the six finalized UML diagrams directly show its required structure, behavior or lifecycle.
This is not a claim that UML alone proves implementation.
Coverage Category
Count of 30
Evidence-based Interpretation
Fully represented in UML
18
15 functional requirements plus NFR-02, NFR-03 and NFR-05 have direct
structural/behavioral/lifecycle evidence.
Partially represented in UML
6
FR-15 and NFR-01, NFR-06, NFR-08, NFR-11 and NFR-13 have some UML
evidence but also operational/configuration aspects.
Not expected directly in UML
6
FR-17 and NFR-04, NFR-07, NFR-09, NFR-10 and NFR-12 depend mainly on
tests, configuration, deployment or process evidence.
Calculated distribution: 18/30 = 60% fully represented, 6/30 = 20% partially represented, and 6/30 =
20% not expected to be represented directly. The final category is not a UML design failure; it requires
testing, configuration, deployment and process evidence.
26. Requirement Prioritization
The proposal does not explicitly assign priorities to individual requirements.
The following is analytical implementation prioritization, not original proposal priority.
Analytical Category
Requirements / Scope
Rationale
Baseline / Core
FR-01, FR-02, FR-04 to FR-14, FR-16 and all NFRs
Required to demonstrate the accepted human-present,
secure and traceable purchase flow.
Supporting Baseline
FR-03, FR-15, FR-17
Required progress, diagnostics and reproducible
demonstration support.
Stretch / Future
User-absent purchasing (no Appendix B FR ID)
Explicit stretch goal only after baseline acceptance.


## Page 44

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 44
27. Use-Case Level Requirement Analysis
These are text-level use-case analyses derived from Appendix B. No new use-case diagram is created.
27.1 Access the Demo by Role
Primary Actor: Shopper/User or authorized team member
 
Goal: Enter only role-permitted functions
 
Preconditions: Mock identity exists
 
Trigger: Actor signs in
 
Main Flow: Identify role; check permission; open permitted surface
 
Alternative / Failure Flows: Unauthorized role is rejected
 
Postconditions: Authorized session or rejection
 
Related FR IDs: FR-01, FR-16, FR-17
 
27.2 Submit Shopping Request
Primary Actor: Shopper/User
 
Goal: Start an agent-assisted purchase
 
Preconditions: Authorized shopping session
 
Trigger: User submits natural language
 
Main Flow: Capture original request; derive/store constraints; start trace; stream acknowledgement
 
Alternative / Failure Flows: Insufficient interpretation is an unspecified clarification case
 
Postconditions: Stored intent and constraints
 
Related FR IDs: FR-02, FR-03
 
27.3 Discover Products
Primary Actor: Shopping Agent
 
Goal: Return matching product options
 
Preconditions: Request criteria exist
 
Trigger: Agent queries Merchant
 
Main Flow: Search catalogue; return merchant, price and availability; display options
 
Alternative / Failure Flows: No match or unavailable product
 
Postconditions: Options or unavailable result
 
Related FR IDs: FR-04
 
27.4 Validate Selection and Create Checkout
Primary Actor: Merchant service
 
Goal: Create exact current purchase terms
 
Preconditions: Product and quantity selected
 
Trigger: Checkout requested
 

## Page 45

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 45
Main Flow: Validate current price/stock; calculate total; set expiry/status; create checkout
 
Alternative / Failure Flows: Changed price or insufficient stock prevents checkout
 
Postconditions: Valid checkout
 
Related FR IDs: FR-05, FR-06
 
27.5 Review and Approve Purchase
Primary Actor: Shopper/User
 
Goal: Give informed approval or rejection
 
Preconditions: Valid checkout/evidence at Wallet
 
Trigger: Wallet presents review
 
Main Flow: Verify evidence; show exact terms; obtain explicit decision
 
Alternative / Failure Flows: Invalid/expired evidence or user rejection
 
Postconditions: Approval or rejection
 
Related FR IDs: FR-07, FR-08, FR-10, FR-16
 
27.6 Create Checkout Mandate
Primary Actor: Merchant service/system
 
Goal: Bind verifiable evidence to checkout
 
Preconditions: Validated checkout
 
Trigger: Checkout enters approval flow
 
Main Flow: Create AP2 evidence; bind exact checkout; sign; provide to Wallet
 
Alternative / Failure Flows: Altered, expired or unbound evidence rejected
 
Postconditions: Checkout Mandate
 
Related FR IDs: FR-08, FR-10
 
27.7 Create Payment Mandate
Primary Actor: Wallet
 
Goal: Represent explicit payment authority
 
Preconditions: User approved valid checkout
 
Trigger: Approval confirmed
 
Main Flow: Bind checkout and mock credential; sign payment evidence; submit
 
Alternative / Failure Flows: No mandate after rejection/changed terms
 
Postconditions: Payment Mandate
 
Related FR IDs: FR-09, FR-10
 
27.8 Verify Mandate
Primary Actor: Receiving component
 
Goal: Accept only valid evidence
 

## Page 46

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 46
Preconditions: Evidence received
 
Trigger: Protected action requested
 
Main Flow: Check schema, signature, expiry, binding, identity and constraints
 
Alternative / Failure Flows: Any failed check returns structured rejection
 
Postconditions: Valid/invalid result
 
Related FR IDs: FR-10, FR-16
 
27.9 Execute Mock Payment
Primary Actor: Mock Bank
 
Goal: Produce one safe payment decision
 
Preconditions: Valid Payment Mandate
 
Trigger: Authorization requested
 
Main Flow: Check duplicate, account, balance and limits; decide approved/declined/pending
 
Alternative / Failure Flows: Duplicate returns prior result; other failures decline/pending
 
Postconditions: Payment decision
 
Related FR IDs: FR-11, FR-16
 
27.10 Record Ledger and Return Result
Primary Actor: Mock Bank
 
Goal: Persist and communicate decision
 
Preconditions: Payment decision exists
 
Trigger: Attempt finalizes
 
Main Flow: Record decision; create one ledger entry/receipt on approval; return result
 
Alternative / Failure Flows: Structured rejection or pending
 
Postconditions: Receipt/rejection/pending
 
Related FR IDs: FR-12
 
27.11 Complete Order
Primary Actor: Merchant service
 
Goal: Fulfill only confirmed payment
 
Preconditions: Order and payment result exist
 
Trigger: Merchant receives result
 
Main Flow: Validate result; complete/update inventory only if approved; otherwise reject/pending
 
Alternative / Failure Flows: Invalid, declined or pending cannot complete
 
Postconditions: Order status and inventory outcome
 
Related FR IDs: FR-13
 

## Page 47

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 47
27.12 Review Audit and Health
Primary Actor: Authorized administrator/team member
 
Goal: Diagnose a transaction or service
 
Preconditions: Events/health data exist
 
Trigger: Operator searches or opens dashboard
 
Main Flow: Correlate by trace/transaction; show verification, errors and health
 
Alternative / Failure Flows: Unavailable data shown clearly; exact handling unspecified
 
Postconditions: Timeline/diagnostic view
 
Related FR IDs: FR-14, FR-15
 
27.13 Reset and Prepare Demo
Primary Actor: Authorized team member
 
Goal: Create a repeatable demonstration state
 
Preconditions: Administrator role
 
Trigger: Reset/scenario command
 
Main Flow: Authorize; reset mock data; inspect health; prepare scenario; audit action
 
Alternative / Failure Flows: Unauthorized or partial failure
 
Postconditions: Reproducible demo state
 
Related FR IDs: FR-17
 

## Page 48

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 48
28. Overall Requirement Flow
1. Shopping Request
FR-01 and FR-02 establish authorized request capture and preserve original intent/constraints.
2. Product Discovery
FR-04 obtains matching merchant, price and availability data.
3. Price / Inventory Validation
FR-05 deterministically checks current terms.
4. Checkout
FR-06 creates the exact item, quantity, price, merchant, total, expiry and status.
5. Trusted Review
FR-07 displays exact terms through the Wallet.
6. Explicit Approval
The user approves or rejects; changed terms require renewed approval.
7. Checkout Mandate
FR-08 binds verifiable AP2 checkout evidence to the approved merchant checkout.
8. Payment Mandate
FR-09 creates signed payment evidence bound to the checkout and selected mock credential.
9. Verification
FR-10 verifies schema, signature, expiry, binding, identity and constraints.
10. Payment Execution
FR-11 checks duplicate, account, balance and limits before authorization/decline/pending.
11. Receipt / Result
FR-12 records one decision/ledger effect and returns receipt or structured rejection/pending.
12. Order Update
FR-13 completes and reduces inventory only after a valid approved result.
13. Audit
FR-14 and FR-15 correlate every critical transition and expose timelines, errors and health.
FR-03 streams progress across this chain, FR-16 constrains every unsafe branch, and FR-17 supports
reproducible administration. NFRs define the required security, determinism, auditability, performance,
reliability, integrity, recovery, usability, maintainability, portability, interoperability, privacy and
observability of the same flow.


## Page 49

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 49
29. Viva / Exam Revision Guide
29.1 What is Requirement Analysis?
The systematic examination of stakeholder needs, required behavior, constraints, quality targets,
dependencies, risks and acceptance evidence.
29.2 What is a Functional Requirement?
A statement of what the system must do, such as searching products or authorizing mock payment.
29.3 What is a Non-Functional Requirement?
A measurable quality or constraint, such as TLS, response time, idempotency or portability.
29.4 What is the difference between FR and NFR?
FR describes behavior; NFR describes how well or under what rule that behavior operates.
29.5 What is the scope of AgentPay - Nexus?
A simulated human-present agent-assisted shopping and AP2 payment reference flow with audit; no
real banking or real money.
29.6 Who are the main actors?
Shopper/User, authorized team administrator, Merchant participant, Wallet participant and Mock Bank
participant.
29.7 Why is explicit user approval important?
Shopping intent alone does not authorize the exact merchant, item, amount, expiry and constraints.
29.8 Why is Checkout Mandate needed?
It provides verifiable evidence binding the merchant checkout to exact terms used for approval and later
payment.
29.9 Why is mandate verification required?
To detect invalid schema, signature, expiry, identity, constraints or altered checkout binding before a
protected action.
29.10 What is deterministic validation?
Repeatable application code, not an LLM alone, decides price, stock, evidence, balance and state
changes.
29.11 Why can the LLM not control payment decisions?
Model output is probabilistic; payment safety requires testable deterministic controls.
29.12 What is idempotency?
The same payment request key returns the prior result and creates no second ledger or order effect.
29.13 Why must order completion wait for valid payment?
To prevent fulfillment or inventory reduction without confirmed authorization.


## Page 50

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 50
29.14 What is requirement traceability?
The mapping from each requirement to actors, flow, design evidence, quality constraints and acceptance
tests.
29.15 What are the major constraints?
Mock data only, no real payment, deterministic controls, pinned protocols, fixed deployment options
and academic milestones.
29.16 What ambiguities remain?
Pending continuation, renewed-approval restart point, response schemas and some operational details
remain unspecified.
29.17 What happens when evidence is invalid?
The receiving component rejects the protected operation, returns a structured failure and records an
audit outcome.
29.18 Why are audit events important?
They reconstruct the authorization chain and support diagnosis, accountability and testing.
29.19 What is ambiguity versus design flexibility?
Ambiguity prevents one clear interpretation; design flexibility leaves multiple safe implementations that
satisfy the same outcome.
29.20 How are requirements linked to UML diagrams?
Workflow maps to Activity, structure to Class, runtime messages to Sequence, and object lifecycles to
the three State Diagrams.


## Page 51

AgentOps / AgentPay - Nexus - Requirement Analysis
Page 51
30. Final Requirement Analysis Summary
AgentPay - Nexus is a feasible pre-implementation Software Engineering project for a simulated,
human-present, agent-assisted purchase and payment journey. Its scope covers intent capture, product
discovery, validation, checkout, explicit Wallet approval, Checkout Mandate and Payment Mandate
evidence, deterministic Mock Bank payment, receipt/result handling, order completion and auditable
monitoring.
The 17 functional requirements form a coherent dependency chain. The 13 non-functional requirements
add measurable security, deterministic control, auditability, performance, idempotency, data integrity,
recoverability, usability/accessibility, maintainability, portability, interoperability, privacy and
observability expectations. Critical business rules require exact-term approval, verifiable binding,
deterministic verification, exactly-once payment effects, payment-before-order completion and
append-only trace evidence.
Major data concepts include mock identities, sessions, requests, products, checkout, Checkout Mandate,
Payment Mandate, mock accounts, PaymentTransaction, ledger entry, receipt/rejection, order, inventory
and audit event. Failures are explicitly safe for unauthorized access, invalid or altered evidence,
insufficient funds and duplicates. Pending continuation, the exact renewed-approval restart point and
some response/operational schemas remain genuine small ambiguities. These do not invalidate the
baseline, but should be clarified before detailed API and retry implementation.
No direct requirement contradiction was identified. The primary source distinguishes actual requirement
issues from normal implementation flexibility: WebSockets versus SSE, protocol allocation, specific
providers and storage tools may vary, provided measurable outcomes remain satisfied. The six finalized
UML diagrams collectively provide strong workflow, structure, interaction and lifecycle traceability.
Deployment, process and quality requirements still require test, configuration and operational evidence
beyond UML.
Overall Readiness: The requirements are sufficiently defined for baseline architecture, implementation
 planning and test design, subject to protocol version pinning and clarification of the identified
interface/recovery details.

