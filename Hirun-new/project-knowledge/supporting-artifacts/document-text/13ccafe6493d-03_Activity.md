# 03_Activity.pdf

Source SHA-256: `13ccafe6493d4964a1b8d752dec4b1a2eed7a3833ea89f1e4495cdb5d7509a37`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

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
