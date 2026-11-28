import pdfplumber

path = r"C:\Users\USER\Desktop\Guidelines to Prepare the Interim Report.pdf"
terms = ["Abstract", "margin", "Times New Roman", "Introduction", "Summary", "Individual's Contribution", "References", "Roman", "List of Figures"]
with pdfplumber.open(path) as pdf:
    for n, page in enumerate(pdf.pages, 1):
        text = page.extract_text() or ""
        hits = [t for t in terms if t.lower() in text.lower()]
        if hits:
            print(f"\n=== PAGE {n} hits={hits} ===")
            print(text)
