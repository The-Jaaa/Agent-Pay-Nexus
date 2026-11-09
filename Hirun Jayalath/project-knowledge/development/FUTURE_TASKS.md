# Future tasks

These are proposed next steps derived from requirements and code gaps. They are not invented historical commitments or a replacement for team priorities.

1. Resolve remaining archival gaps: original missing rollouts, chat attachment files, other relevant conversations/accounts/devices, editable Figma/Lucid exports, and original report/media backup.
2. Confirm team ownership and assessed full-stack contribution evidence. Maintain real author commits/reviews; do not retroactively attribute generated baseline code to members.
3. Agree a state-transition and trust-boundary contract: rejected/completed reapproval, expiry/reapproval, exact checkout content, credential/account ownership and authenticated roles. Add focused negative tests before changing behavior.
4. Pin AP2 version and map Merchant offer, user-authorized mandate generation, Trusted Surface, Wallet and Bank verification responsibilities. Decide real credential and signing-key custody with the team/WSO2.
5. Design Merchant reservation/release and atomic stock/order completion; validate payment-result binding. Define recovery when a debit succeeds but fulfillment fails.
6. Harden concurrent idempotency, mandate consumption and balance updates; test against PostgreSQL with parallel requests.
7. Add immutable/append-only audit policy, actor fields, complete failure/admin event coverage and robust redaction/access controls.
8. Extend UI for confirmed current designs, Merchant editing/restock, correct product-query behavior and usable durable progress. Add meaningful interaction/end-to-end tests and accessibility checks.
9. Define the pending result/retry/timeout/cancellation lifecycle before adding it. Do not infer a recovery state from a diagram that models one attempt only.
10. Add migrations, reproducible dependency locking, CI checks, deployment configuration, TLS, load testing (25 users/p95 2s target), coverage measurement (75% critical backend target), and Docker/Choreo restore validation (10-minute fallback target).

For a concrete first development task, use [CONTINUE_DEVELOPMENT](../ai-handover/CONTINUE_DEVELOPMENT.md).
