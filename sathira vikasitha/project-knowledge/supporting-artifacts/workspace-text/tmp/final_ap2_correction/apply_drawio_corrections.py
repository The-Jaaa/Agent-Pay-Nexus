from copy import deepcopy
from pathlib import Path
import shutil
import xml.etree.ElementTree as ET

SRC = Path(r"C:\Users\USER\Documents\ChatGPT\proj\tmp\final_uml_insertion\extracted")
OUT = Path(r"C:\Users\USER\Documents\ChatGPT\proj\output\AgentPay_Nexus_AP2_Corrected_Final\editable")
OUT.mkdir(parents=True, exist_ok=True)

FILES = [
    "01_Jayalath_Shopping_Agent.drawio",
    "02_Dahamsa_Merchant_Cart.drawio",
    "03_Seneviratne_Wallet_AP2.drawio",
    "04_Udeshika_Audit.drawio",
    "05_Kamburawala_Mock_Bank.drawio",
]

for name in FILES:
    shutil.copy2(SRC / name, OUT / name)


def load(name):
    path = OUT / name
    tree = ET.parse(path)
    return path, tree, tree.getroot()


def page(root, name):
    for diagram in root.findall("diagram"):
        if diagram.get("name") == name:
            return diagram
    raise KeyError(name)


def cell(diagram, cell_id):
    for item in diagram.iter("mxCell"):
        if item.get("id") == cell_id:
            return item
    raise KeyError(f"{diagram.get('name')}:{cell_id}")


def set_value(diagram, cell_id, value):
    cell(diagram, cell_id).set("value", value)


def set_geometry(diagram, cell_id, **attrs):
    geom = cell(diagram, cell_id).find("mxGeometry")
    if geom is None:
        raise KeyError(f"geometry {diagram.get('name')}:{cell_id}")
    for key, value in attrs.items():
        geom.set(key, str(value))


def add_vertex(diagram, template_id, new_id, value, x, y, width, height):
    model_root = diagram.find("mxGraphModel/root")
    template = cell(diagram, template_id)
    new = deepcopy(template)
    new.set("id", new_id)
    new.set("value", value)
    geom = new.find("mxGeometry")
    geom.set("x", str(x))
    geom.set("y", str(y))
    geom.set("width", str(width))
    geom.set("height", str(height))
    model_root.append(new)
    return new


def add_edge(diagram, template_id, new_id, source, target):
    model_root = diagram.find("mxGraphModel/root")
    template = cell(diagram, template_id)
    new = deepcopy(template)
    new.set("id", new_id)
    new.set("source", source)
    new.set("target", target)
    geom = new.find("mxGeometry")
    if geom is not None:
        for child in list(geom):
            geom.remove(child)
        geom.attrib.clear()
        geom.set("relative", "1")
        geom.set("as", "geometry")
    model_root.append(new)
    return new


# 01 - Conversational Shopping Agent
path, tree, root = load(FILES[0])
uc = page(root, "Use Case")
set_value(uc, "n24", "Prepare Checkout and Payment<br>Mandate content")
set_value(uc, "n25", "Request Trusted Surface<br>review and signing")
set_value(uc, "n30", "Shopping Agent records intent, queries Merchant, receives the merchant-signed Checkout JWT, assembles Checkout and Payment Mandate content, and passes it to Wallet.<br>Wallet acts as the Trusted Surface: it displays the exact terms and obtains user-authorized signatures. The Agent does not approve the purchase or own the user signing credential.<br>Repeated actor symbols denote the same actor. FR-02,03,04,07,08,09,14,16; NFR-02,03,08,11,12,13")

act = page(root, "Activity")
set_value(act, "n7", "Merchant / Wallet (Trusted Surface)")
set_value(act, "n35", "Merchant: create validated checkout and signed Checkout JWT")
set_value(act, "n37", "Wallet Trusted Surface: display content and obtain user-authorized signatures")
set_value(act, "n44", "Unclear constraints request clarification; no matches returns a searchable outcome. A revised request starts another attempt.<br>Merchant supplies a signed Checkout JWT. Shopping Agent prepares both mandate contents; Wallet owns review, explicit approval and obtaining user-authorized signatures.<br>The signing credential/key remains a team or WSO2 decision. Critical progress/outcome events carry trace and allocated transaction IDs.")
add_vertex(act, "n35", "ap2_prepare_mandates", "Prepare Checkout and Payment Mandate content", 595, 1607, 260, 60)
cell(act, "e38").set("target", "ap2_prepare_mandates")
add_edge(act, "e38", "ap2_prepare_to_wallet", "ap2_prepare_mandates", "n37")

seq = page(root, "Sequence")
set_value(seq, "n41", "validatedCheckout + merchantSignedCheckoutJWT")
set_value(seq, "n44", "prepare Checkout and Payment Mandate content; request Trusted Surface review")
set_value(seq, "n46", "user-authorized mandates OR rejection / pending")
set_value(seq, "n56", "Solid filled arrow: call; dashed open arrow: return. Thin rectangles: execution; alt operands are mutually exclusive.<br>Shopping Agent assembles both mandate contents from the merchant-signed Checkout JWT. Wallet is the Trusted Surface that obtains user authorization; the credential/key mechanism remains unresolved.<br>All requests carry trace IDs; transaction IDs are propagated when allocated. FR-02,03,04,07,08,09,14,16; NFR-02,03,08,11,12,13")

cls = page(root, "Class")
set_value(cls, "n9", "+ interpretIntent(request): Constraints<br>+ searchProducts(criteria): Product[]<br>+ requestCheckout(selection): Checkout<br>+ prepareMandateContents(checkoutJwt): Map")
set_value(cls, "n56", "All attributes, method signatures and helper classes are proposed design candidates; named service/domain concepts reuse the overall UML.<br>Shopping Agent prepares Checkout and Payment Mandate content from the merchant-signed Checkout JWT. Wallet obtains consent and user-authorized signatures; the signing credential/key remains unresolved.<br>Solid line: association with multiplicities; dashed line: dependency. Merchant owns catalogue and checkout validation.")
tree.write(path, encoding="utf-8", xml_declaration=True)


# 02 - Merchant and Cart
path, tree, root = load(FILES[1])
act = page(root, "Activity")
set_value(act, "n20", "Create expiring checkout snapshot; sign Checkout JWT")
set_value(act, "n22", "Shopping Agent prepares mandate content; Wallet displays exact terms")
set_value(act, "n24", "User approval obtained and content unchanged?")
set_value(act, "fix_terms_valid", "User-authorized CheckoutMandate received?")
set_value(act, "fix_terms_valid_fail", "Request renewed review; no payment")
set_value(act, "fix_approved_checkout", "Merchant verifies CheckoutMandate against signed Checkout JWT")
set_value(act, "fix_returned_cm_valid", "User-authorized PaymentMandate available?")
set_value(act, "fix_returned_cm_valid_fail", "Reject evidence; no payment")
set_value(act, "n31", "Submit PaymentMandate; Bank verifies and decides")
set_value(act, "n54", "Merchant signs the Checkout JWT before approval; Shopping Agent prepares both mandate contents and Wallet obtains user-authorized signatures.<br>Merchant verifies the CheckoutMandate against the original Checkout JWT. Bank verifies the submitted PaymentMandate; its credential/key allocation remains unresolved.<br>Declined, pending, invalid and replay outcomes preserve one order/inventory commit and emit redacted audit events.")

seq = page(root, "Sequence")
set_value(seq, "n29", "checkout + merchantSignedCheckoutJWT")
set_value(seq, "n32", "prepare mandate contents; request Trusted Surface review")
set_value(seq, "n36", "submit user-authorized CheckoutMandate for Merchant verification")
set_value(seq, "n38", "Checkout Receipt: accepted OR rejection / fresh review")
set_value(seq, "n41", "use user-authorized PaymentMandate; credential role unresolved")
set_value(seq, "fix_wallet_verify_label", "Shopping Agent receives user-authorized mandates from Trusted Surface")
set_value(seq, "fix_cm_frame_guard", "[CheckoutMandate accepted; terms unchanged]")
set_value(seq, "fix_cm_else_guard", "[CheckoutMandate rejected / terms changed]")
set_value(seq, "n71", "Merchant creates and signs the Checkout JWT before approval, then verifies the user-authorized CheckoutMandate against it.<br>Shopping Agent prepares both mandate contents; Wallet Trusted Surface obtains user-authorized signatures. Payment signing credential ownership remains unresolved.<br>Other result/replay branches are preserved. Message names remain conceptual contracts, not confirmed internal APIs.")

cls = page(root, "Class")
set_value(cls, "n9", "+ searchCatalogue(criteria): Product[]<br>+ createCheckout(item, qty): Checkout<br>+ createSignedCheckoutJWT(checkout): String<br>+ verifyCheckoutMandate(mandate): Boolean<br>+ completeOrder(result): Order")
set_value(cls, "n56", "Proposed signatures. MerchantService creates and signs the Checkout JWT and verifies the user-authorized CheckoutMandate against the original JWT.<br>Shopping Agent prepares mandate content; Wallet Trusted Surface obtains user-authorized signatures. Payment signing credential ownership remains unresolved.<br>Result validation gates a single order/inventory commit. Solid line: association with multiplicities; dashed open arrow: dependency.")
tree.write(path, encoding="utf-8", xml_declaration=True)


# 03 - Secure Wallet and AP2 Mandates
path, tree, root = load(FILES[2])
uc = page(root, "Use Case")
set_value(uc, "n18", "Obtain user-authorized signatures for<br>closed Checkout and Payment Mandates")
set_value(uc, "n21", "Shopping Agent")
set_value(uc, "n28", "One Decide purchase use case displays exact terms (include) and obtains explicit approval/rejection.<br>Shopping Agent prepares both closed mandate contents from the merchant-signed Checkout JWT. This use case extends the decision only [approved &amp; valid] to obtain user-authorized signatures.<br>Wallet is the Trusted Surface; the signing credential/key remains a team or WSO2 decision. Rejection, expiry or changed terms cannot authorize payment. FR-07,08,09,10,16.")

act = page(root, "Activity")
set_value(act, "n6", "Secure Wallet (Trusted Surface)")
set_value(act, "n7", "Shopping Agent / Merchant / Mock Bank")
set_value(act, "n9", "Merchant: supply signed Checkout JWT")
set_value(act, "n11", "Verify Checkout JWT signature, expiry, identity and content binding")
set_value(act, "n13", "Checkout JWT and mandate content valid?")
set_value(act, "n14", "Reject invalid JWT/content; emit audit")
set_value(act, "n31", "Record approval bound to exact checkout hash")
set_value(act, "n33", "Obtain user-authorized signatures on both closed mandates")
set_geometry(act, "n33", x=595)
set_value(act, "fix_verify_approved", "Signed mandates issued?")
set_value(act, "fix_verify_approved_fail", "Reject / request renewed review; no payment")
set_value(act, "n35", "Return user-authorized Checkout and Payment Mandates to Shopping Agent")
set_value(act, "n37", "Merchant verifies CheckoutMandate; payment-side role verifies PaymentMandate")
set_value(act, "n39", "Mandates accepted?")
set_value(act, "n51", "Merchant signs the Checkout JWT before review. Shopping Agent prepares both mandate contents and the Wallet Trusted Surface obtains user-authorized signatures after explicit approval.<br>The Merchant verifies the CheckoutMandate; payment-side roles verify the PaymentMandate. The user credential or protected provider key remains unresolved.<br>Rejection, expiry or changed terms creates no user-authorized mandate. Every critical outcome is audited.")
add_vertex(act, "n9", "ap2_prepare_contents", "Shopping Agent: assemble Checkout and Payment Mandate content", 1115, 365, 260, 60)
cell(act, "e12").set("target", "ap2_prepare_contents")
add_edge(act, "e12", "ap2_prepare_to_wallet", "ap2_prepare_contents", "n11")

seq = page(root, "Sequence")
set_value(seq, "n23", "reviewMandateContents(preparedByShoppingAgent, merchantSignedCheckoutJWT)")
set_value(seq, "n26", "verifyCheckoutJWT(signature, expiry, identity, contentBinding)")
set_value(seq, "n27", "[Checkout JWT and mandate content valid]")
set_value(seq, "n36", "recordApproval(exactCheckoutHash); obtainUserAuthorizedSignatures()")
set_value(seq, "n39", "submit user-authorized CheckoutMandate via Shopping Agent")
set_value(seq, "n42", "verify signature and checkout_hash against Merchant Checkout JWT")
set_value(seq, "n44", "Checkout Receipt: accepted OR rejection")
set_value(seq, "n45", "[CheckoutMandate accepted; user-authorized PaymentMandate available]")
set_value(seq, "n48", "selectUserAuthorizedPaymentMandate(credentialRoleUnresolved)")
set_value(seq, "n51", "submitPaymentMandate(paymentMandate, idempotencyKey)")
set_value(seq, "n54", "verify PaymentMandate(schema, signature, expiry, binding, constraints)")
set_value(seq, "n65", "freshReviewRequired; no user-authorized mandates or payment")
set_value(seq, "n70", "recordRejectedReview(); no user-authorized mandates")
set_value(seq, "n82", "structured validation failure; no user-authorized mandate")
set_value(seq, "n83", "The Shopping Agent prepares both closed mandate contents from the merchant-signed Checkout JWT before Trusted Surface review.<br>After explicit approval, Wallet obtains user-authorized signatures and returns the mandates to the Shopping Agent. Merchant verifies CheckoutMandate; payment-side roles verify PaymentMandate.<br>The local user credential or Agent Provider signing key remains a team or WSO2 decision; no Wallet, Shopping Agent or Credential Provider identity is assumed.")

cls = page(root, "Class")
set_value(cls, "n9", "+ reviewMandateContents(contents): void<br>+ obtainApproval(): Boolean<br>+ obtainUserAuthorizedSignatures(): void")
set_value(cls, "n21", "+ verifyUserAuthorization(): Boolean<br>+ matchesCheckout(checkoutJwt): Boolean")
set_value(cls, "n27", "+ bindToCheckout(checkout): void<br>+ isUserAuthorized(): Boolean")
set_value(cls, "n56", "All signatures/helpers are proposed. Merchant signs the Checkout JWT; Shopping Agent prepares both mandate contents; Wallet Trusted Surface obtains user-authorized signatures.<br>CheckoutMandate and PaymentMandate represent user authorization. The user credential or protected Agent Provider key remains a team or WSO2 decision.<br>Solid line: association with multiplicities; dashed open arrow: dependency. Approval persistence and FK direction require team review.")
tree.write(path, encoding="utf-8", xml_declaration=True)

print("Wrote corrected editable files to", OUT)
