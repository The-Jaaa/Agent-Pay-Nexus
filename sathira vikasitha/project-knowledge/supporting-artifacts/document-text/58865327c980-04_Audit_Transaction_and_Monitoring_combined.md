# 04_Audit_Transaction_and_Monitoring_combined.pdf

Source SHA-256: `58865327c980f3ce57105c360f52439010638822e2b50fc14420caeb68d0cde2`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

AgentPay - Nexus | Use Case
Udeshika P S ([REDACTED:student-id]) | Audit, Transaction and Monitoring
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
Audit, Transaction and Monitoring
All source
components
Receive audit event Validate required fields<<include>>
All source
components
Store valid audit event Append immutable record<<include>>
Authorized team
member
Search transaction timeline Inspect verification and errors<<extend>>
[details requested]
Authorized team
member
Monitor component health Read health status<<include>>
Component health
endpoints
Search results are read-only. There is no audit update/delete use case. Invalid events return a structured rejection.
Trace IDs are required; transaction IDs are preserved whenever allocated. Never log secrets or complete credentials.
Repeated actor symbols denote the same actor. Requirements: FR-14,15,17; NFR-01,03,07,12,13

## Page 2

AgentPay - Nexus | ER
Udeshika P S ([REDACTED:student-id]) | Audit, Transaction and Monitoring
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
SHOPPING_SESSION [external]
PK session_id
UQ trace_id; status
AUDIT_EVENT
PK event_id
trace_id (required correlation key)
FK session_id -> SHOPPING_SESSION (nullable)
FK transaction_id -> PAYMENT_TRANSACTION (nullable)
actor_id; action; occurred_at; outcome
PAYMENT_TRANSACTION [external]
PK transaction_id
status; amount; decided_at
EVENT_DETAILS [proposed view]
PK,FK event_id -> AUDIT_EVENT
verification / error details
Redacted JSON; stored in AUDIT_EVENT.details
SERVICE_STATUS [proposed view]
PK component_id
status; checked_at
Health endpoint projection, not audit history
TIMELINE [proposed view]
trace_id; transaction_id (nullable)
ordered event references
Derived from AUDIT_EVENT; no duplicate storage
session context0..1 0..*
transaction context0..1
0..*
details projection
1
0..1
derived grouping
0..*
0..*
AUDIT_EVENT is append-only. Trace IDs are required; pre-payment and health events may have null transaction/session references.
Views are conceptual query projections, not new mandatory tables. Health data is operational; no audit update/delete is modeled.
Notation: endpoint min..max cardinalities; PK primary key, FK foreign key, UQ unique. All schema details are design candidates.

## Page 3

AgentPay - Nexus | Activity
Udeshika P S ([REDACTED:student-id]) | Audit, Transaction and Monitoring
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
Source component Audit service / store Authorized dashboard user
Emit redacted event with trace, actor,
action and outcome
Validate schema and required event
data
Event valid? Return structured event
rejection[invalid]
Append immutable AUDIT_EVENT;
preserve identifiers
[valid]
Correlate trace and available
transaction/session IDs
Make chronological timeline searchable
Search by trace / transaction; inspect
errors
Check role authorization? Deny access to audit
search[unauthorized]
Read timeline and current component
health
[authorized]
Display redacted results and health
status
Each failure exit ends this attempt; clarification or changed terms start a new attempt with renewed review.
Critical transitions emit redacted append-only audit events. Role checks and deterministic controls apply. Requirements: FR-14,15,17; NFR-01,03,07,12,13

## Page 4

AgentPay - Nexus | Sequence
Udeshika P S ([REDACTED:student-id]) | Audit, Transaction and Monitoring
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
alt
alt
source: Component audit: AuditService store: EventStore dashboard: AuditDashboard health: HealthMonitor
collectEvent(event, traceId, transactionId?)
validateRequiredFields(); redactSensitiveDetails()
[event valid]
appendImmutable(event)
stored eventId
eventAccepted(eventId)
[event invalid]
structured event rejection
searchByTrace(traceId) / buildTimeline(transactionId)
authorizeRole(search)
[authorized]
findByTrace / findByTransaction
immutable events ordered by timestamp
getServiceHealth()
component statuses and checkedAt
timeline, verification outcomes, errors, health
[unauthorized]
accessDenied
Solid filled arrow: call; dashed open arrow: return. Thin rectangles: execution; alt operands are mutually exclusive.
Messages and helper APIs are proposed contracts. All requests carry trace IDs; transaction IDs are propagated when allocated. FR-14,15,17; NFR-01,03,07,12,13

## Page 5

AgentPay - Nexus | Class
Udeshika P S ([REDACTED:student-id]) | Audit, Transaction and Monitoring
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
AuditService
- auditStoreId: String
- retentionMode: AppendOnly
+ collectEvent(event): void
+ searchByTrace(traceId): AuditEvent[]
+ buildTimeline(txId): AuditEvent[]
AuditEvent
- eventId: String; traceId: String
- transactionId: String?; actor: String
- action: String; timestamp: DateTime
+ validateRequiredFields(): Boolean
+ outcome(): String
<<immutable after append>>
EventStore [proposed]
<<append-only repository>>
- storageRef: String
+ append(event): void
+ findByTrace(traceId): AuditEvent[]
+ findByTransaction(txId): AuditEvent[]
AuditSearch [proposed]
- filters: SearchCriteria
<<read-only / role-authorized>>
+ chronological(events): AuditEvent[]
+ inspectErrors(events): AuditEvent[]
HealthMonitor [proposed]
- componentEndpoints: Map
- checkedAt: DateTime
+ getServiceHealth(): ServiceStatus[]
AuditDashboard [proposed]
- selectedTraceId: String?
- selectedTransactionId: String?
+ displayTimeline(events): void
+ displayHealth(statuses): void
collects1 0..*
uses append-only store
1
1
queried by1 1
uses health interface
returns redacted results
All attributes, method signatures and helper classes are proposed design candidates; named service/domain concepts reuse the overall UML.
Solid line: association with multiplicities; dashed line: dependency. No new inheritance is assumed. Search results are read-only. There is no audit update/delete use case. Invalid events return a structured rejection.
