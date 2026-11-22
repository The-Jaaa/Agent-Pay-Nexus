from pathlib import Path
import comtypes.client

docx = Path(r"C:\Users\USER\Documents\ChatGPT\proj\output\AgentPay_Nexus_AP2_Corrected_Final\report\AgentPay_Nexus_Interim_Report_AP2_Corrected.docx")
pdf = Path(r"C:\Users\USER\Documents\ChatGPT\proj\output\AgentPay_Nexus_AP2_Corrected_Final\report\AgentPay_Nexus_Interim_Report_AP2_Corrected.pdf")

word = None
document = None
try:
    word = comtypes.client.CreateObject("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    word.Options.UpdateFieldsAtPrint = False
    word.Options.UpdateLinksAtPrint = False
    document = word.Documents.Open(str(docx), ConfirmConversions=False, ReadOnly=True, AddToRecentFiles=False, Visible=False)
    document.ExportAsFixedFormat(
        OutputFileName=str(pdf),
        ExportFormat=17,
        OpenAfterExport=False,
        OptimizeFor=0,
        Range=0,
        Item=0,
        IncludeDocProps=True,
        KeepIRM=True,
        CreateBookmarks=1,
        DocStructureTags=True,
        BitmapMissingFonts=True,
        UseISO19005_1=False,
    )
    print(pdf, pdf.stat().st_size)
finally:
    if document is not None:
        document.Close(SaveChanges=False)
    if word is not None:
        word.Quit()
