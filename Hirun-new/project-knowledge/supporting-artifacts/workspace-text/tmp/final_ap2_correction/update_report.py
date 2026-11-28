from pathlib import Path
import re
from docx import Document
from docx.oxml.ns import qn

DOCX = Path(r"C:\Users\USER\Documents\ChatGPT\proj\output\AgentPay_Nexus_AP2_Corrected_Final\report\AgentPay_Nexus_Interim_Report_AP2_Corrected.docx")
PNG_DIR = Path(r"C:\Users\USER\Documents\ChatGPT\proj\output\AgentPay_Nexus_AP2_Corrected_Final\diagram_exports\png")

doc = Document(DOCX)

replacements = {
    "The Wallet displays the exact terms and records an explicit decision. Approval must remain bound to those unchanged terms before payment evidence is generated. The local models allocate creation and Merchant signing of the approved CheckoutMandate after approval, followed by Wallet verification and PaymentMandate generation. AP2 version 0.2 distinguishes merchant-signed checkout data from user-signed mandates [6]. The local signing allocation therefore needs reconciliation with the pinned protocol; this report does not treat it as confirmed protocol conformance.":
        "The Wallet displays the exact terms and records an explicit decision. Approval must remain bound to those unchanged terms before user-authorized mandates are issued. In the AP2 v0.2.0 human-present flow, the Merchant first creates and signs the Checkout JWT. The Shopping Agent uses that JWT to assemble the closed Checkout Mandate and Payment Mandate content. The Wallet acts as the Trusted Surface that displays the content and obtains user-authorized signatures. The Merchant then verifies the CheckoutMandate against its Checkout JWT, while the relevant payment-side roles verify the PaymentMandate [6]. The user credential or protected Agent Provider key used for signing remains to be confirmed with the team or WSO2, so this report does not claim complete AP2 conformance.",
    "The design review identified several boundaries that implementation must preserve. Merchant-signed checkout evidence must remain separate from approved payment authority. The Bank must distinguish new requests, matching replays and conflicting reuse. Audit must validate submitted events before persistence. The local CheckoutMandate signing allocation also remains to be reconciled with AP2 version 0.2, as discussed in Section 4.3. Interface wording must reflect these distinctions.":
        "The design review identified several boundaries that implementation must preserve. Merchant-signed checkout evidence must remain separate from approved payment authority. The Bank must distinguish new requests, matching replays and conflicting reuse. Audit must validate submitted events before persistence. The corrected UML distinguishes the Merchant-signed Checkout JWT from the user-authorized CheckoutMandate. It assigns mandate-content preparation to the Shopping Agent, user review and signature acquisition to the Wallet Trusted Surface, and CheckoutMandate verification to the Merchant [6]. The local user credential or protected Agent Provider key remains unresolved and requires team or WSO2 confirmation; full AP2 conformance is therefore not claimed. Interface wording must reflect these distinctions.",
    "[6] Google Agentic Commerce. Agentic Payment Protocol Specification, version 0.2, and AP2 repository. https://github.com/google-agentic-commerce/AP2/blob/main/docs/ap2/specification.md. Repository: https://github.com/google-agentic-commerce/AP2. Accessed 19 October 2026.":
        "[6] Google Agentic Commerce. Agentic Payment Protocol Specification, version 0.2.0, and AP2 repository. https://github.com/google-agentic-commerce/AP2/blob/v0.2.0/docs/ap2/specification.md. Repository: https://github.com/google-agentic-commerce/AP2. Accessed 19 October 2026.",
    "Jayalath J.H.P.H.K. ([REDACTED:student-id]). Figure C.1 illustrates request capture, discovery and Wallet handoff; trusted approval remains with Wallet.":
        "Jayalath J.H.P.H.K. ([REDACTED:student-id]). Figure C.1 illustrates request capture, discovery, mandate-content preparation and the Trusted Surface handoff; trusted approval remains with Wallet.",
    "Jayalath J.H.P.H.K. ([REDACTED:student-id]). Figure C.3 illustrates request capture, product selection and the handoff for explicit Wallet review.":
        "Jayalath J.H.P.H.K. ([REDACTED:student-id]). Figure C.3 illustrates product selection, receipt of the Merchant-signed Checkout JWT, mandate-content preparation and Wallet Trusted Surface review.",
    "Jayalath J.H.P.H.K. ([REDACTED:student-id]). Figure C.4 illustrates Agent exchanges with Merchant, Wallet and Audit across the proposed purchase journey.":
        "Jayalath J.H.P.H.K. ([REDACTED:student-id]). Figure C.4 illustrates the Shopping Agent receiving the Merchant-signed Checkout JWT, preparing both mandate contents and requesting Wallet Trusted Surface review.",
    "Jayalath J.H.P.H.K. ([REDACTED:student-id]). Figure C.5 illustrates proposed Agent classes and their responsibilities for intent and orchestration.":
        "Jayalath J.H.P.H.K. ([REDACTED:student-id]). Figure C.5 illustrates proposed Agent classes for intent, orchestration and mandate-content preparation.",
    "Dahamsa WKMS ([REDACTED:student-id]). Figure C.8 illustrates price and stock checks, approval-dependent evidence and valid-result order completion.":
        "Dahamsa WKMS ([REDACTED:student-id]). Figure C.8 illustrates Merchant creation of the signed Checkout JWT, verification of the user-authorized CheckoutMandate and valid-result order completion.",
    "Dahamsa WKMS ([REDACTED:student-id]). Figure C.9 illustrates checkout exchanges and validation of payment results before completing an order once.":
        "Dahamsa WKMS ([REDACTED:student-id]). Figure C.9 illustrates the Merchant-signed Checkout JWT, Merchant verification of the user-authorized CheckoutMandate and payment-result validation before one order completion.",
    "Dahamsa WKMS ([REDACTED:student-id]). Figure C.10 illustrates proposed Merchant concepts for products, checkout, orders and payment-result checks.":
        "Dahamsa WKMS ([REDACTED:student-id]). Figure C.10 illustrates proposed Merchant operations for signing the Checkout JWT, verifying the CheckoutMandate and completing an order after a valid result.",
    "Seneviratne MVTP ([REDACTED:student-id]). Figure C.11 illustrates trusted purchase review, explicit approval and payment-evidence responsibilities.":
        "Seneviratne MVTP ([REDACTED:student-id]). Figure C.11 illustrates Wallet Trusted Surface review and user-authorized signatures for closed mandate contents prepared by the Shopping Agent.",
    "Seneviratne MVTP ([REDACTED:student-id]). Figure C.13 illustrates evidence checks, explicit review and payment evidence only after approved checkout.":
        "Seneviratne MVTP ([REDACTED:student-id]). Figure C.13 illustrates Checkout JWT checks, explicit review, user-authorized mandate signatures and handoff to the relevant verifiers.",
    "Seneviratne MVTP ([REDACTED:student-id]). Figure C.14 illustrates approval-dependent checkout verification and the subsequent payment-evidence exchange.":
        "Seneviratne MVTP ([REDACTED:student-id]). Figure C.14 illustrates Trusted Surface approval, user-authorized mandates, Merchant CheckoutMandate verification and payment-side verification.",
    "Seneviratne MVTP ([REDACTED:student-id]). Figure C.15 illustrates proposed Wallet, mandate and approval concepts without claiming implemented APIs.":
        "Seneviratne MVTP ([REDACTED:student-id]). Figure C.15 illustrates proposed Wallet, mandate and approval concepts while leaving the user credential or protected signing key unresolved.",
}

seen = {old: 0 for old in replacements}
for paragraph in doc.paragraphs:
    if paragraph.text in replacements:
        seen[paragraph.text] += 1
        paragraph.text = replacements[paragraph.text]

missing = [old for old, count in seen.items() if count != 1]
if missing:
    raise RuntimeError("Expected exactly one paragraph match for:\n" + "\n".join(missing))

figure_to_png = {
    "C.1": "Figure_C.1_Shopping_Agent_Use_Case.png",
    "C.3": "Figure_C.3_Shopping_Agent_Activity.png",
    "C.4": "Figure_C.4_Shopping_Agent_Sequence.png",
    "C.5": "Figure_C.5_Shopping_Agent_Class.png",
    "C.8": "Figure_C.8_Merchant_Activity.png",
    "C.9": "Figure_C.9_Merchant_Sequence.png",
    "C.10": "Figure_C.10_Merchant_Class.png",
    "C.11": "Figure_C.11_Wallet_Use_Case.png",
    "C.13": "Figure_C.13_Wallet_Activity.png",
    "C.14": "Figure_C.14_Wallet_Sequence.png",
    "C.15": "Figure_C.15_Wallet_Class.png",
}

body = doc._body._element
pending = None
replaced = set()
for child in body.iterchildren():
    text = "".join(child.xpath('.//w:t/text()')).strip()
    match = re.search(r"Figure (C\.\d+) illustrates", text)
    if match and match.group(1) in figure_to_png:
        pending = match.group(1)
        continue
    if pending and child.tag == qn("w:tbl"):
        blips = child.xpath('.//a:blip')
        if len(blips) != 1:
            raise RuntimeError(f"Expected one image for {pending}, got {len(blips)}")
        rid = blips[0].get(qn("r:embed"))
        part = doc.part.rels[rid].target_part
        if part.content_type != "image/png":
            raise RuntimeError(f"Expected PNG target for {pending}, got {part.content_type}")
        part._blob = (PNG_DIR / figure_to_png[pending]).read_bytes()
        replaced.add(pending)
        pending = None

if replaced != set(figure_to_png):
    raise RuntimeError(f"Image replacement mismatch: replaced={sorted(replaced)} expected={sorted(figure_to_png)}")

doc.save(DOCX)
print("Updated paragraphs:", len(replacements))
print("Replaced diagram images:", sorted(replaced))
print("Saved", DOCX)
