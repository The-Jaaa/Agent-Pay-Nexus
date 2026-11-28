# Remaining WSO2 Confirmation Questions

The corrected report intentionally does not claim full AP2 conformance until the following project-specific decisions are confirmed.

1. **Signing authority in the human-present flow:** Which project component or external service supplies the user credential or protected Agent Provider key used to sign the closed CheckoutMandate and PaymentMandate?
2. **Wallet role boundary:** Is the Secure Wallet only the AP2 Trusted Surface, or is it also intended to perform Credential Provider responsibilities? If it combines roles, which AP2 checks belong to each role?
3. **Trust model:** Will mandate verification rely on a direct User Credential, a trust list of Agent Providers, or another AP2-compatible arrangement?
4. **Payment-side role mapping:** Which AgentPay Nexus component represents the Credential Provider, Network and Merchant Payment Processor responsibilities in the prototype? The current diagrams use neutral wording because the Mock Bank role mapping is not documented conclusively.
5. **Key custody and verification material:** Where are private keys held, how are public keys or trust anchors distributed, and which identifier or key reference is included in the mandate proof?
6. **Mandate-content boundary:** Should the Shopping Agent construct the complete AP2 mandate content itself, or call a deterministic helper owned by another component while retaining the Shopping Agent responsibility defined by AP2?

Until these points are agreed, the report correctly states that the Wallet obtains user-authorized signatures without assigning the signing credential to the Wallet, Credential Provider or Shopping Agent.

