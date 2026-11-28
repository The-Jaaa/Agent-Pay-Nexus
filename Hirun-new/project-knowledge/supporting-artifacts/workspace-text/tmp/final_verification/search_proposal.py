import pdfplumber

path = r"C:\Users\USER\Desktop\30_AgentOps_Final Proposal.pdf"
terms = [
    "Checkout Mandate", "CheckoutMandate", "Payment Mandate", "PaymentMandate",
    "merchant-signed", "merchant signed", "FR-08", "FR-09", "Wallet",
    "work distribution", "Dahamsa", "Seneviratne", "Jayalath", "Udeshika", "Kamburawala",
]
with pdfplumber.open(path) as pdf:
    for n, page in enumerate(pdf.pages, 1):
        text = page.extract_text() or ""
        hits = [t for t in terms if t.lower() in text.lower()]
        if hits:
            print(f"\n=== PDF PAGE {n} hits={hits} ===")
            print(text)
