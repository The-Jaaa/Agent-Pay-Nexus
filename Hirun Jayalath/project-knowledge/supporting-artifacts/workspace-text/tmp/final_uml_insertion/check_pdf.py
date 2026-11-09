from pypdf import PdfReader

p = r"C:\Users\USER\Documents\ChatGPT\proj\output\AgentPay_Nexus_Interim_Report_With_UML\AgentPay_Nexus_Interim_Report_With_UML.pdf"
r = PdfReader(p)
print("pages", len(r.pages))
for i in range(47, min(84, len(r.pages))):
    text = (r.pages[i].extract_text() or "").replace("\n", " | ")
    print(i + 1, text[:350])
