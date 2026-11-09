# 02_ER.pdf

Source SHA-256: `2a4dbb783fcfbaaed7ea233dc90ad73b8ce29cdc28d1001689b42571ad97a43e`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

AgentPay - Nexus | ER
Jayalath J.H.P.H.K. ([REDACTED:student-id]) | Conversational Shopping Agent
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
USER [external]
PK participant_id
display_name; status
SHOPPING_SESSION
PK session_id
FK user_id -> USER
UQ trace_id; original_intent
constraints; status; started_at
REQUEST_RECORD [proposed]
PK request_id
FK session_id -> SHOPPING_SESSION
request_text; captured_at
INTENT_CONSTRAINT [proposed]
PK constraint_id
FK request_id -> REQUEST_RECORD
constraint_name; constraint_value
PROGRESS_UPDATE [proposed]
PK progress_id
FK session_id -> SHOPPING_SESSION
status; occurred_at; trace_id
CHECKOUT [external]
PK checkout_id
FK session_id -> SHOPPING_SESSION
transaction_id (correlation ref)
status; total_amount; expires_at
starts1 0..*
records
1
0..*
interpreted as10..*
streams
1
0..*
produces
1
0..*
Proposed decomposition: REQUEST_RECORD, INTENT_CONSTRAINT and PROGRESS_UPDATE support the assigned records/UI;
original_intent and constraints remain the established session snapshot. No intent mandate or autonomous purchase is assumed.
Notation: endpoint min..max cardinalities; PK primary key, FK foreign key, UQ unique. All schema details are design candidates.
