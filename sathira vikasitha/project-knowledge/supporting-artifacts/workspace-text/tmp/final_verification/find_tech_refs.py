from docx import Document

path = r"C:\Users\USER\Documents\ChatGPT\proj\output\AgentPay_Nexus_Interim_Report_Submission_Ready\AgentPay_Nexus_Interim_Report_Submission_Ready.docx"
doc = Document(path)

for i, p in enumerate(doc.paragraphs):
    text = p.text.strip()
    if any(term.lower() in text.lower() for term in ("TypeScript", "React", "Microsoft TypeScript", "Quick Start")):
        print(f"P{i} [{p.style.name}] {text}")
        for j in range(max(0, i - 2), min(len(doc.paragraphs), i + 3)):
            if j != i and doc.paragraphs[j].text.strip():
                print(f"  context P{j} [{doc.paragraphs[j].style.name}] {doc.paragraphs[j].text.strip()}")
        print("---")
