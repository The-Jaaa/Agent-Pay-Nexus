# 04_Sequence.pdf

Source SHA-256: `bcb798a5d869ced0f5db40caabc5bd0916e0124b4408c7787adecbc9a1ad11f1`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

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
