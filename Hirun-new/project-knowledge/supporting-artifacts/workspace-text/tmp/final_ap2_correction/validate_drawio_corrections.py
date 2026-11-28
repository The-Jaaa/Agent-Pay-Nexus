from pathlib import Path
import hashlib
import re
import xml.etree.ElementTree as ET

SRC = Path(r"C:\Users\USER\Documents\ChatGPT\proj\tmp\final_uml_insertion\extracted")
OUT = Path(r"C:\Users\USER\Documents\ChatGPT\proj\output\AgentPay_Nexus_AP2_Corrected_Final\editable")
FILES = sorted(p.name for p in OUT.glob("*.drawio"))
allowed_changed = {
    "01_Jayalath_Shopping_Agent.drawio": {"Use Case", "Activity", "Sequence", "Class"},
    "02_Dahamsa_Merchant_Cart.drawio": {"Activity", "Sequence", "Class"},
    "03_Seneviratne_Wallet_AP2.drawio": {"Use Case", "Activity", "Sequence", "Class"},
    "04_Udeshika_Audit.drawio": set(),
    "05_Kamburawala_Mock_Bank.drawio": set(),
}
forbidden = [
    "CheckoutMandate.signByMerchant",
    "sign approved CheckoutMandate",
    "bind/sign approved CheckoutMandate",
    "createPaymentMandate(); signByWallet",
    "createPaymentMandate(approval, credentialRef); signByWallet",
]

def digest(element):
    return hashlib.sha256(ET.tostring(element, encoding="utf-8")).hexdigest()

for name in FILES:
    src_root = ET.parse(SRC / name).getroot()
    out_root = ET.parse(OUT / name).getroot()
    src_pages = {d.get("name"): d for d in src_root.findall("diagram")}
    out_pages = {d.get("name"): d for d in out_root.findall("diagram")}
    assert list(src_pages) == list(out_pages), (name, list(src_pages), list(out_pages))
    assert len(out_pages) == 5, (name, len(out_pages))
    changed = {p for p in out_pages if digest(src_pages[p]) != digest(out_pages[p])}
    assert changed == allowed_changed[name], (name, changed, allowed_changed[name])
    for page_name, diagram in out_pages.items():
        ids = {c.get("id") for c in diagram.iter("mxCell") if c.get("id")}
        assert len(ids) == len([c for c in diagram.iter("mxCell") if c.get("id")]), (name, page_name, "duplicate ids")
        for edge in (c for c in diagram.iter("mxCell") if c.get("edge") == "1"):
            if edge.get("source"):
                assert edge.get("source") in ids, (name, page_name, edge.get("id"), "bad source")
            if edge.get("target"):
                assert edge.get("target") in ids, (name, page_name, edge.get("id"), "bad target")
    text = (OUT / name).read_text(encoding="utf-8")
    for bad in forbidden:
        assert bad not in text, (name, bad)
    print(name, "pages=5 changed=", sorted(changed))

print("All five combined draw.io files are valid; only the specified 11 pages changed.")
