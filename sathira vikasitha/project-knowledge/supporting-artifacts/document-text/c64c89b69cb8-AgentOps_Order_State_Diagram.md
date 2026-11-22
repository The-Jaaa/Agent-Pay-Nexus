# AgentOps_Order_State_Diagram.pdf

Source SHA-256: `c64c89b69cb8dd50b51da3f4f7e208c087abb2c73925ef35aa7ec5349168a733`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

Order State Machine
AgentPay - Nexus | One lifecycle: Order
Awaiting Payment Result
Completed
Rejected Pending
checkoutApproved()
paymentResultReceived(result)
[approved] / complete(payment)
[declined / invalid] / reject(reason) [pending]
