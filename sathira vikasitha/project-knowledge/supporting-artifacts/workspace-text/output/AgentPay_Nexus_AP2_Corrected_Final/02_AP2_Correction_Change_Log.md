# AgentPay Nexus AP2 Correction Change Log

## Scope and evidence

This was a targeted correction against the AP2 v0.2.0 tag. The technical basis was:

- AP2 roles, mandates, direct flow and verification: https://github.com/google-agentic-commerce/AP2/blob/v0.2.0/docs/ap2/specification.md
- Checkout Mandate usage: https://github.com/google-agentic-commerce/AP2/blob/v0.2.0/docs/ap2/checkout_mandate.md
- Payment Mandate usage: https://github.com/google-agentic-commerce/AP2/blob/v0.2.0/docs/ap2/payment_mandate.md
- Agent authorization model: https://github.com/google-agentic-commerce/AP2/blob/v0.2.0/docs/ap2/agent_authorization.md

The specification states that the Merchant supplies a merchant-signed Checkout JWT; the Shopping Agent assembles Checkout and Payment Mandate content; the Trusted Surface displays the content and obtains user-authorized signatures in the human-present flow; the Merchant verifies the CheckoutMandate; and the relevant payment-side roles verify the PaymentMandate. The AP2 roles remain distinct unless the project explicitly assigns multiple roles to one component.

## Editable UML changes

Five combined draw.io files remain present, with five pages each. Eleven pages were changed.

### Conversational Shopping Agent

- **Use Case, Figure C.1:** Added preparation of Checkout and Payment Mandate content and the request for Trusted Surface review and signing. Approval remains a Wallet responsibility.
- **Activity, Figure C.3:** Added receipt of the Merchant-signed Checkout JWT, Shopping Agent mandate-content preparation, and Wallet Trusted Surface review and signature acquisition.
- **Sequence, Figure C.4:** Replaced the former Wallet-created mandate flow with Merchant Checkout JWT delivery, Shopping Agent content preparation, and a Wallet response containing user-authorized mandates or rejection/pending status.
- **Class, Figure C.5:** Added `prepareMandateContents(checkoutJwt): Map` to the Shopping Agent responsibilities. No signing credential was assigned to the Shopping Agent.

### Merchant and Cart

- **Activity, Figure C.8:** The Merchant creates and signs the Checkout JWT, later verifies the user-authorized CheckoutMandate against it, and completes the order only after a valid payment result.
- **Sequence, Figure C.9:** Removed the implication that the Merchant signs the approved CheckoutMandate. The Shopping Agent submits the user-authorized CheckoutMandate for Merchant verification. Payment-side verification remains separate.
- **Class, Figure C.10:** Replaced the incorrect approved-mandate signing operation with `createSignedCheckoutJWT(checkout): String` and `verifyCheckoutMandate(mandate): Boolean`.

### Secure Wallet and AP2 Mandates

- **Use Case, Figure C.11:** The Wallet acts as the Trusted Surface for exact-term review, explicit approval and obtaining user-authorized signatures for both closed mandates.
- **Activity, Figure C.13:** The Shopping Agent prepares the mandate contents. The Wallet checks the Checkout JWT binding, displays the content, records approval or rejection, obtains user-authorized signatures after approval, and returns both mandates.
- **Sequence, Figure C.14:** Removed Wallet-specific creation/signing ownership. The Wallet obtains user-authorized signatures; the Merchant verifies the CheckoutMandate; payment-side roles verify the PaymentMandate.
- **Class, Figure C.15:** Removed `CheckoutMandate.signByMerchant()` and `PaymentMandate.signByWallet()`. Added neutral user-authorization and verification operations: `obtainUserAuthorizedSignatures()`, `verifyUserAuthorization()` and `isUserAuthorized()`.

The Merchant Use Case, every ER page, all five Audit pages, and all five Mock Bank pages were preserved.

## Report changes

Exactly 14 report paragraphs changed:

1. **Section 4.3:** Replaced the local Merchant-signed CheckoutMandate description with the AP2 v0.2.0 human-present allocation: Merchant-signed Checkout JWT, Shopping Agent mandate-content preparation, Wallet Trusted Surface approval/signature acquisition, Merchant CheckoutMandate verification and payment-side PaymentMandate verification. The credential/key question remains unresolved.
2. **Section 7.3:** Replaced the former general discrepancy statement with the corrected role allocation and an explicit statement that full AP2 conformance is not claimed while the signing credential/key allocation remains unresolved.
3. **Reference [6]:** Changed the specification URL from the mutable main branch to `https://github.com/google-agentic-commerce/AP2/blob/v0.2.0/docs/ap2/specification.md`. Citation number [6] was preserved.
4. **Appendix C descriptions:** Updated the descriptions above Figures C.1, C.3-C.5, C.8-C.11 and C.13-C.15 so they describe the corrected diagrams.

The same 11 corrected diagram images replaced their earlier versions in the existing Appendix C positions. Captions, numbering and all other report content were preserved.

## Preservation result

- Baseline PDF and DOCX hashes remain unchanged.
- The corrected DOCX contains the same 920 paragraphs; only 14 paragraph texts differ.
- The corrected DOCX contains the same 73 media objects; only the 11 intended UML images differ.
- Individual contribution statements were not changed.
- The corrected report remains 89 pages.

