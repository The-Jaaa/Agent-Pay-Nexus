# AP2 v0.2.0 Pre Edit Correction Specification

This specification was completed before modifying any report or UML source. It limits the correction to confirmed responsibility errors and preserves the human-present purchase flow.

## Official specification evidence

1. [AP2 v0.2.0 specification](https://github.com/google-agentic-commerce/AP2/blob/v0.2.0/docs/ap2/specification.md)
   - Roles: the Trusted Surface obtains informed user consent before a user-signed Mandate is created.
   - Mandates: the Shopping Agent assembles Checkout and Payment Mandate content and uses a Trusted Surface to obtain signed mandates.
   - Checkout Mandate: the Merchant supplies a merchant-signed Checkout JWT; the Checkout Mandate is bound to its hash and is verified by the Merchant.
   - Direct flow: the Shopping Agent passes both closed mandate contents to the Trusted Surface for display and signing.
2. [Checkout Mandate v0.2.0](https://github.com/google-agentic-commerce/AP2/blob/v0.2.0/docs/ap2/checkout_mandate.md)
   - The Shopping Agent creates the content, the Trusted Surface renders it, and the Merchant verifies it.
   - The Merchant creates the signed Checkout object contained in the closed Checkout Mandate content.
3. [Payment Mandate v0.2.0](https://github.com/google-agentic-commerce/AP2/blob/v0.2.0/docs/ap2/payment_mandate.md)
   - The Shopping Agent creates the content, the Trusted Surface renders it, and payment-side roles verify it.
4. [Agent Authorization v0.2.0](https://github.com/google-agentic-commerce/AP2/blob/v0.2.0/docs/ap2/agent_authorization.md)
   - In a human-present flow, the closed mandate represents direct user authorization.
   - The signing operation may use a user credential or an Agent Provider key after Trusted Surface consent. The local choice remains unresolved.

## Required diagram changes

### Conversational Shopping Agent combined draw.io file

1. **Use Case page**
   - Replace the handoff-only responsibility with `Prepare Checkout and Payment Mandate content`.
   - Replace the included handoff function with `Request Trusted Surface review and signing`.
   - State that the Merchant provides a signed Checkout JWT and that the Wallet obtains user-authorized signatures; do not assign user approval or signing credentials to the Shopping Agent.
2. **Activity page**
   - Change Merchant output to `Merchant: create validated checkout and signed Checkout JWT`.
   - Add a Shopping Agent action `Prepare Checkout and Payment Mandate content` between Merchant checkout creation and Wallet review.
   - Change Wallet action to `Wallet Trusted Surface: display content and obtain user-authorized signatures`.
3. **Sequence page**
   - Rename the Merchant return to `validatedCheckout + merchantSignedCheckoutJWT`.
   - Change the Shopping Agent-to-Wallet message to `prepare Checkout and Payment Mandate content; request Trusted Surface review`.
   - Change the return to `user-authorized mandates OR rejection / pending`.
4. **Class page**
   - Add `prepareMandateContents(checkoutJwt): Map` to `ShoppingAgent`.
   - Replace the note that the Shopping Agent only orchestrates with a note that it prepares mandate content while the Wallet obtains consent and user-authorized signatures.

The Shopping Agent ER page remains unchanged.

### Merchant and Cart combined draw.io file

1. **Activity page**
   - Rename signed terms to the merchant-signed Checkout JWT.
   - Replace Merchant creation/signing of an approved CheckoutMandate with Merchant verification of the user-authorized CheckoutMandate against the original Checkout JWT.
   - Replace `Wallet signs PaymentMandate` with submission and verification of an already user-authorized PaymentMandate.
2. **Sequence page**
   - Rename `signedMerchantTerms` to `merchantSignedCheckoutJWT`.
   - Show the Shopping Agent preparing both mandate contents before requesting Wallet Trusted Surface review.
   - Replace `bindApprovedCheckout(...)` with submission of a user-authorized CheckoutMandate for Merchant verification.
   - Remove `signByWallet()` and retain the PaymentMandate as user-authorized evidence; leave its credential/key mechanism unresolved.
3. **Class page**
   - Replace `bindApprovedCheckout(approval): CheckoutMandate` with `createSignedCheckoutJWT(checkout): String` and `verifyCheckoutMandate(mandate): Boolean`.
   - Replace the note assigning `CheckoutMandate.signByMerchant` to the Merchant with the verified JWT-signing and mandate-verification responsibilities.

The Merchant use-case and ER pages remain unchanged.

### Secure Wallet and AP2 Mandates combined draw.io file

1. **Use Case page**
   - Replace `Obtain approved CheckoutMandate; create/sign PaymentMandate` with `Obtain user-authorized signatures for closed Checkout and Payment Mandates`.
   - Associate the result with the Shopping Agent, not the Merchant as mandate signer.
   - State that the Shopping Agent prepares content and the Wallet is the Trusted Surface; keep the key/credential mechanism unresolved.
2. **Activity page**
   - Add `Shopping Agent: assemble Checkout and Payment Mandate content` after the Merchant supplies the signed Checkout JWT.
   - Change Wallet validation to the Checkout JWT and mandate-content binding.
   - Replace Merchant signing after approval with the Trusted Surface obtaining user-authorized signatures.
   - Return both user-authorized mandates to the Shopping Agent for presentation to verifiers.
3. **Sequence page**
   - State that the received contents were prepared by the Shopping Agent and are bound to the merchant-signed Checkout JWT.
   - Record approval and obtain user-authorized signatures on both closed mandates at the Wallet Trusted Surface.
   - Submit the CheckoutMandate through the Shopping Agent to the Merchant for verification.
   - Replace `signByWallet()` with use of the user-authorized PaymentMandate while keeping credential ownership unresolved.
4. **Class page**
   - Replace `WalletService.createPaymentMandate()` with `obtainUserAuthorizedSignatures()`.
   - Replace `CheckoutMandate.signByMerchant()` with `verifyUserAuthorization()`.
   - Replace `PaymentMandate.signByWallet()` with `isUserAuthorized()`.
   - Update the note to distinguish the merchant-signed Checkout JWT from both user-authorized mandates and to flag the unresolved credential/key allocation.

The Wallet ER page remains unchanged.

## Required report changes

1. Replace the AP2 allocation paragraph in Section 4.3 with the verified direct-flow responsibilities.
2. Replace the unresolved-discrepancy sentence in Section 7.3 with a statement describing the corrected UML and the remaining credential/key uncertainty.
3. Update only Appendix C descriptions above affected figures where they would otherwise misdescribe the corrected content.
4. Replace Reference [6] with the v0.2.0 tag URL while preserving citation number 6.

## Explicitly unresolved decision

The diagrams will state that the Wallet acts as the Trusted Surface and obtains user-authorized signatures. They will not identify the Wallet as the user credential, Credential Provider, Shopping Agent or Agent Provider. The project team or WSO2 must decide which credential and protected signing key represent the user and whether any mandate-content construction is formally delegated.
