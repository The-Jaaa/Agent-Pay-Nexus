# 03_Activity.pdf

Source SHA-256: `750c6ec4c02608ec97806f86840849c6900db8bd0af31eee2cacf81b91837c0d`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

AgentPay - Nexus | Activity
Jayalath J.H.P.H.K. ([REDACTED:student-id]) | Conversational Shopping Agent
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
Shopper Shopping Agent Merchant / Wallet
Submit natural-language purchase
request
Store session, original intent and trace
ID
Interpret constraints through LLM
adapter
Constraints clear? Ask shopper to clarify;
await new request[no]
Merchant: search catalogue
deterministically
[yes]
Matching products? Return no matches and
actionable progress[no]
Present results; stream request
progress
[yes]
Select product and quantity
Merchant: create validated checkout
terms
Wallet: review exact terms and obtain
decision
Stream approval/payment outcome;
emit audit event
Each failure exit ends this attempt; clarification or changed terms start a new attempt with renewed review.
Critical transitions emit redacted append-only audit events. Role checks and deterministic controls apply. Requirements: FR-02,03,04,07,14,16; NFR-02,03,08,11,12,13
