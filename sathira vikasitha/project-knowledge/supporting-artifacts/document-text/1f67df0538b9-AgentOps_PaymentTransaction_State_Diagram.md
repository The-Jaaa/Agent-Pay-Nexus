# AgentOps_PaymentTransaction_State_Diagram.pdf

Source SHA-256: `1f67df0538b9ea5c76cab4cc3401a5da6132660e0646af56c38209de92d2b041`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

AgentOps - UML State Diagram
State machine for PaymentTransaction
Created
Verifying Mandate
Ready for Authorization
Processing
Authorized
Completed
Rejected
Declined Pending
create(paymentMandate, idempotencyKey)
submitForAuthorization()
verifyMandate()
[mandate valid]
authorize()
checkAccountBalanceAndLimits()
[authorized] / recordDecision()
finalize() / recordLedgerEntry(), generateReceipt()
[mandate invalid] / recordRejection()
[declined] / recordDecision(reason) [decision unavailable] / returnPending()
