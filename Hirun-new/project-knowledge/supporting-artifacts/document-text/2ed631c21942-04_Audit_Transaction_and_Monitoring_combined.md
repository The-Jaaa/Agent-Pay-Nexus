# 04_Audit_Transaction_and_Monitoring_combined.pdf

Source SHA-256: `2ed631c2194287f911ef1ef04182b467bd3eec81ab3aec1ad5509ffeee7c4534`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

AgentPay - Nexus | Use Case
Udeshika P S ([REDACTED:student-id]) | Audit, Transaction and Monitoring
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
Audit, Transaction and Monitoring
Source component
Submit audit event Validate required fields<<include>>
Return structured rejection Append immutable record
Authorized team
member
Search transaction timeline Inspect verification and errors<<extend>>
[details requested]
Authorized team
member
Monitor component health Read health status<<include>>
Component health
endpoints
Source components submit events only. Audit service always validates the submitted data; append occurs only for a valid event.
Append immutable record and Return structured rejection extend submission under mutually exclusive guards. Neither is directly invoked by a source actor.
Search is read-only; trace/allocated transaction IDs are preserved; redact secrets. FR-14,15; NFR-03,12,13.
<<extend>>
[event valid]
<<extend>>
[event invalid]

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
derived grouping
AUDIT_EVENT is append-only; trace required, transaction/session refs nullable before allocation. FK references use only mock identities/data.
Dashed arrows denote read-only derivations, not FK relationships: EVENT_DETAILS and TIMELINE. SERVICE_STATUS is operational telemetry.
These views/storage choices and timeline query key need team approval; no extra tables or many-to-many association are confirmed.

## Page 3

AgentPay - Nexus | Activity
Udeshika P S ([REDACTED:student-id]) | Audit, Transaction and Monitoring
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
Source component Audit service / store Dashboard user
Emit redacted event: trace,
transaction?, actor, action, time,
outcome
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
Invalid event data is rejected before append. Valid events are immutable; correlation preserves trace and allocated transaction/session IDs.
Unauthorized search is denied; it is not a checkout rejection. Dashboard reads do not alter audit history.
Health/search data is operational; redact secrets and complete credentials. FR-14,15; NFR-03,12,13.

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
- outcome: String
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
