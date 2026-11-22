from pathlib import Path

from pypdf import PdfReader, PdfWriter


root = Path(r"C:\Users\USER\Documents\ChatGPT\proj")
signed_path = Path(r"C:\Users\USER\Desktop\AgentPay_Nexus_Final_Proposal_30.pdf")
updated_path = root / "tmp/pdfs/AgentPay_Nexus_Unsigned_Updated.pdf"
output_path = root / "output/pdf/AgentPay_Nexus_Final_Proposal_30_Updated.pdf"

updated = PdfReader(updated_path)
writer = PdfWriter(fileobj=signed_path, incremental=True)

# Retain the original second page and its Adobe signature widget exactly.
# Replace every other page with the newly generated proposal pages.
for page_index in reversed(range(len(writer.pages))):
    if page_index != 1:
        writer.remove_page(page_index, clean=False)

writer.insert_page(updated.pages[0], index=0)
for page_index in range(2, len(updated.pages)):
    writer.insert_page(updated.pages[page_index], index=page_index)

writer.write(output_path)
print(output_path)
