from docx import Document

p = r"C:\Users\USER\Documents\ChatGPT\proj\output\AgentPay_Nexus_Interim_Report_Submission_Ready\AgentPay_Nexus_Interim_Report_Submission_Ready.docx"
d = Document(p)
for i, para in enumerate(d.paragraphs):
    if para.style.name.startswith("Heading") and para.text.startswith("4."):
        print(i, repr(para.text))
        for j in range(i, min(i + 5, len(d.paragraphs))):
            print(" ", j, repr(d.paragraphs[j].text))
