# 05_Class.pdf

Source SHA-256: `6da3c0db8b38062abef2a97d20fee96135b887463177aaf3f974844829cd95e1`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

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
