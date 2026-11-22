# AgentPay Nexus Final Academic and Technical Verification

## Scope and preservation

This was a read-only, targeted verification of the 89-page submission-ready report. The PDF, DOCX, 25 UML and ER diagrams, figures, tables, references and appendices were not modified.

Evidence reviewed:

- `AgentPay_Nexus_Interim_Report_Submission_Ready.pdf` and its DOCX source
- `30_AgentOps_Final Proposal.pdf`
- `Guidelines to Prepare the Interim Report.pdf`
- The five combined editable draw.io files, especially the Merchant and Wallet files
- The available interface prototype archive
- The official AP2 v0.2.0 specification, Checkout Mandate, Payment Mandate and Agent Authorization documents

## 1. CheckoutMandate signing analysis

### Findings

| Question | Verified answer | Status |
|---|---|---|
| Who creates the CheckoutMandate? | AP2 v0.2 says the Shopping Agent creates/assembles the Checkout Mandate content. In the direct flow, the Shopping Agent passes the closed mandate content to a Trusted Surface, which obtains the user-authorized signature. | **ACTION REQUIRED** - local diagrams assign creation/binding to the Merchant after approval. |
| Who signs the CheckoutMandate? | The Merchant signs the Checkout object/JWT. The Merchant does not sign the Checkout Mandate. In the human-present flow, the closed mandate signature represents direct user authorization. Depending on the authorization model, the cryptographic operation may use a user credential or a trusted Agent Provider key after the Trusted Surface obtains consent. | **ACTION REQUIRED** - `CheckoutMandate.signByMerchant()` is inconsistent with AP2 v0.2. |
| When is it created? | The Merchant-signed Checkout JWT exists before approval. The Shopping Agent assembles closed Checkout and Payment Mandate content and sends it to the Trusted Surface. The signed mandates are produced only after the user approves the displayed closed terms. Therefore, “mandate content before approval” and “signed mandate after approval” must be distinguished. | **PASS with terminology clarification** |
| How is user approval represented? | In the direct flow, approval is represented by a user-authorized signature over the closed Checkout and Payment Mandate content obtained through the Trusted Surface. A separate approval record may be retained locally, but it is not a substitute for the protocol signature. | **NEEDS CONFIRMATION** - the local signature mechanism has not been selected. |
| Who creates and signs the PaymentMandate? | The Shopping Agent creates/assembles Payment Mandate content. The Trusted Surface obtains a user-authorized signature in the direct flow. Payment-side roles verify it. | **NEEDS CONFIRMATION** - the proposal’s “Wallet creates and signs payment evidence” can be a valid local role aggregation only if the Wallet’s Trusted Surface, credential-holder/provider and signing responsibilities are stated explicitly. |

### Evidence and conclusion

The proposal is mostly aligned with AP2 at the conceptual level. It says that the Merchant signs checkout evidence, the Wallet is the trusted review surface, the Wallet obtains approval before producing signed evidence, and receiving components verify the evidence. FR-08 binds an approved merchant checkout to a Checkout Mandate or equivalent evidence. FR-09 assigns creation and signing of payment evidence to the Wallet as a local component responsibility. The proposal does not say that the Merchant signs the CheckoutMandate.

The local UML goes further and repeatedly states that the Merchant creates or signs the approved CheckoutMandate. Confirmed examples include:

- Figure C.8: `Revalidate exact terms; bind/sign approved CheckoutMandate`
- Figure C.9: `bindApprovedCheckout(approval, exactCheckoutHash)` and return of an approved CheckoutMandate
- Figure C.10: `bindApprovedCheckout(approval): CheckoutMandate` and the note `CheckoutMandate.signByMerchant is a Merchant responsibility`
- Figure C.13: `Merchant: revalidate; sign only unchanged approved terms`
- Figure C.14: `sign approved CheckoutMandate only if unchanged`
- Figure C.15: `CheckoutMandate.signByMerchant()` and `PaymentMandate.signByWallet()`

This is a genuine role-allocation discrepancy, not only a naming difference. The timing statement is partly terminological because AP2 distinguishes unsigned mandate content from the signed mandate. Sections 4.3 and 7.3 correctly disclose that the local model has not established AP2 conformance, but the underlying UML still requires correction if the project intends to claim AP2 v0.2 alignment.

Official evidence:

- [AP2 v0.2.0 specification](https://github.com/google-agentic-commerce/AP2/blob/v0.2.0/docs/ap2/specification.md): the Shopping Agent assembles both mandate contents; the Trusted Surface obtains signed mandates; the Merchant supplies a merchant-signed Checkout JWT and verifies the Checkout Mandate.
- [Checkout Mandate v0.2.0](https://github.com/google-agentic-commerce/AP2/blob/v0.2.0/docs/ap2/checkout_mandate.md): the Shopping Agent creates the content, the Trusted Surface renders it, and the Merchant verifies it; the Merchant creates the signed Checkout object included in the content.
- [Payment Mandate v0.2.0](https://github.com/google-agentic-commerce/AP2/blob/v0.2.0/docs/ap2/payment_mandate.md): the Shopping Agent creates the content, the Trusted Surface renders it, and payment-side roles verify it.
- [Agent Authorization v0.2.0](https://github.com/google-agentic-commerce/AP2/blob/v0.2.0/docs/ap2/agent_authorization.md): in the human-present case, the user directly authorizes the closed mandate; a trusted Agent Provider may perform the signing operation only after its Trusted Surface obtains consent.

### Exact proposed report text

These changes are proposed only; none has been applied.

**Section 4.3, replace the paragraph beginning “The Wallet displays the exact terms...” with:**

> The Wallet displays the exact terms and records an explicit decision. Approval must remain bound to those unchanged terms before signed mandates are issued. In the AP2 v0.2 human-present flow, the Merchant first signs the Checkout JWT. The Shopping Agent then assembles the closed Checkout Mandate and Payment Mandate content, and the Wallet, acting as the Trusted Surface, displays the content and obtains the user-authorized signatures. The Merchant verifies the resulting Checkout Mandate, while the relevant payment-side roles verify the Payment Mandate.

**Section 7.3, replace the sentence beginning “The local CheckoutMandate signing allocation...” with:**

> The local UML currently assigns `CheckoutMandate.signByMerchant()` to the Merchant. This is inconsistent with AP2 v0.2: the Merchant signs the Checkout JWT, the Shopping Agent assembles the Checkout and Payment Mandate content, and the Trusted Surface obtains user-authorized signatures in the human-present flow. The UML signing responsibilities must therefore be corrected before AP2 v0.2 conformance is claimed.

**Reference [6], replace the mutable `main` URL with the pinned version:**

> [6] Google Agentic Commerce. Agentic Payment Protocol Specification, version 0.2.0. https://github.com/google-agentic-commerce/AP2/blob/v0.2.0/docs/ap2/specification.md. Accessed 19 October 2026.

### Exact proposed UML responsibility changes

These are role corrections for later approval, not automatic edits:

- Figures C.8 and C.13: replace the post-approval Merchant-signing node with a pre-approval node, `Create and sign Checkout JWT for finalized terms`. After approval, use `Verify user-authorized CheckoutMandate against original Checkout JWT` as the Merchant action.
- Figures C.9 and C.14: replace `bindApprovedCheckout(...)` and Merchant signing after approval with a pre-approval return `merchantSignedCheckoutJWT`; after approval, send `userAuthorizedCheckoutMandate` to the Merchant for verification.
- Figure C.10: replace `bindApprovedCheckout(approval): CheckoutMandate` with `createSignedCheckoutJWT(checkout): CheckoutJWT` and `verifyCheckoutMandate(mandate): Boolean`. Replace the note with `Merchant signs the Checkout JWT and verifies the user-authorized CheckoutMandate.`
- Figure C.11: replace `Obtain approved CheckoutMandate; create/sign PaymentMandate` with `Obtain user-authorized Checkout and Payment Mandates` and keep the approval condition.
- Figure C.15: remove `CheckoutMandate.signByMerchant()`. Replace `PaymentMandate.signByWallet()` with wording that identifies the chosen authorization model, such as `obtainUserAuthorizedSignature()`, after WSO2 confirms the prototype’s credential and key ownership.

### Confirmation required from WSO2 or the project team

1. Will the Wallet act only as the Trusted Surface and mock Credential Provider, or also as a trusted Agent Provider/credential holder that performs signing after user consent?
2. What key or credential represents the user in the human-present prototype?
3. Will the Shopping Agent assemble both mandate contents as specified by AP2, or will that work be delegated to the Wallet? If delegated, how will the report document the role aggregation?

## 2. Individual contribution verification

The proposal’s five component assignments match Appendix A and the five combined draw.io files. The available artefacts support the existence of five component diagrams and two interface views for each component. They do not independently prove who authored each artefact or how much implementation each student personally completed.

| Member | Assignment and artefact consistency | Five-part description check | Status |
|---|---|---|---|
| Jayalath J.H.P.H.K. [REDACTED:student-id] | Shopping Agent assignment matches the proposal. The five Shopping Agent diagrams and shopper workspace/activity prototypes exist. | Assigned responsibility, design work, a handoff/approval challenge and remaining work are distinguishable. A personal lesson learned is not stated explicitly. Implementation is correctly described as remaining. | **NEEDS CONFIRMATION** |
| Dahamsa WKMS [REDACTED:student-id] | Merchant and Cart assignment matches the proposal. The five Merchant diagrams and storefront/admin prototypes exist. | Assigned responsibility, design work, changed-term/replay challenges and remaining work are distinguishable. A personal lesson learned is not stated explicitly. No completed API or database implementation is claimed. | **NEEDS CONFIRMATION** |
| Seneviratne MVTP [REDACTED:student-id] | Secure Wallet and AP2 Mandates assignment matches the proposal. The five Wallet diagrams and review/vault prototypes exist. | Assigned responsibility, design work, signing/binding challenge and remaining work are distinguishable. A personal lesson learned is not stated explicitly. The signing allocation is correctly acknowledged as unresolved. | **NEEDS CONFIRMATION** |
| Udeshika P S [REDACTED:student-id] | Audit, Transaction and Monitoring assignment matches the proposal. The five Audit diagrams and timeline/health prototypes exist. | Assigned responsibility, design work, event-validation/correlation challenge and remaining work are distinguishable. A personal lesson learned is not stated explicitly. Persistence and dashboard implementation are correctly described as remaining. | **NEEDS CONFIRMATION** |
| Kamburawala K.K.D.S.V. [REDACTED:student-id] | Mock Bank and Payment assignment matches the proposal. The five Bank diagrams and account/ledger prototypes exist. | Assigned responsibility, design work, idempotency challenge and remaining work are distinguishable. A personal lesson learned is not stated explicitly. Runtime concurrency behavior is correctly described as unproven. | **NEEDS CONFIRMATION** |

### Questions each member should answer before Appendix A is treated as verified

- **Jayalath:** Which Shopping Agent UML and UI artefacts did you personally create or revise? What did you learn from separating conversational intent from Wallet approval? Was any frontend or integration code completed?
- **Dahamsa:** Which Merchant artefacts did you personally create or revise? What did you learn from changed terms, stock reservation and replay-safe completion? Was any API, persistence or order-completion code completed?
- **Seneviratne:** Which Wallet artefacts did you personally create or revise? What did you learn from the AP2 trust and signing model? Was any approval, credential or cryptographic code completed?
- **Udeshika:** Which Audit artefacts did you personally create or revise? What did you learn from event validation, outcomes, correlation and redaction? Was any persistence, search or health-dashboard code completed?
- **Kamburawala:** Which Bank artefacts did you personally create or revise? What did you learn from matching retries, conflicting key reuse and atomicity? Were any runtime idempotency or concurrency tests completed?

No contribution text should be changed until the named student confirms the answer. The proposal’s equal 20% allocation is a plan, not evidence of measured contribution; Appendix A already states this correctly.

## 3. Critical University of Moratuwa guideline check

| Requirement | Result | Status |
|---|---|---|
| A4, margins, Times New Roman, 12-point body, 18-point chapter headings, 1.5 body spacing | Verified in the document structure; the report uses the required section geometry and styles. | **PASS** |
| Preliminary pages | Cover/title pages, one-page abstract, table of contents, list of figures and list of tables are present. The abstract has no citations, unexplained abbreviations or future-work claims. | **PASS** |
| Page numbering | No number is shown on the cover/title pages; preliminary pages use centered Roman numerals and the main report uses centered Arabic numerals. | **PASS** |
| Chapter structure | Chapters 1-7 each begin with an Introduction and end with a Summary. | **PASS** |
| Analysis and design | A top-level component architecture figure is included and the 25 individual UML and ER diagrams are retained with captions. | **PASS** |
| References | Fourteen entries are alphabetically ordered and all fourteen are cited in the body, including the grouped citation `[7, 12]`. | **PASS** |
| Appendices | Appendix A has the required title and one separate full page for each member. Appendices B-E are cited in the main text. | **PASS** |
| Version-specific AP2 citation | Reference [6] names version 0.2 but currently points to the mutable `main` branch. | **ACTION REQUIRED** for technical reproducibility; use the v0.2.0 tag URL proposed above. |

No other critical university-guideline issue was found in this targeted review.

## 4. Overall assessment

**Overall status: ACTION REQUIRED before claiming AP2 v0.2 conformance.**

The report is structurally and academically ready under the checked University of Moratuwa requirements. It also accurately warns readers that the local CheckoutMandate signing allocation is unresolved. However, the Merchant-signs-CheckoutMandate model is inconsistent with AP2 v0.2 and with the proposal’s distinction between merchant-signed checkout evidence and approved mandate evidence. The report and affected UML diagrams should be corrected after the team approves the signing model. Each student should also confirm authorship, completed work and an actual lesson learned before Appendix A is treated as fully verified.

Baseline preservation checksums:

- PDF SHA-256: `11e9cfc0d6ac96d164f36139a9d90d4db6cd2a4f32069bb4cf7a0b155f63a2f6`
- DOCX SHA-256: `0e1278082c63d8b0751cdd5408bde1ff957adb54fa5fec2147317570b6f72060`
