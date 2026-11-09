from pathlib import Path
import comtypes.client

DOCX = Path(r"C:\Users\USER\Documents\ChatGPT\proj\output\AgentPay_Nexus_Interim_Report_Guideline_Corrected\AgentPay_Nexus_Interim_Report_Guideline_Corrected.docx")
PDF = DOCX.with_suffix(".pdf")

word = None
document = None
try:
    word = comtypes.client.CreateObject("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    word.Options.UpdateFieldsAtPrint = False
    word.Options.UpdateLinksAtPrint = False
    document = word.Documents.Open(str(DOCX), ConfirmConversions=False, ReadOnly=True, AddToRecentFiles=False, Visible=False)
    document.ExportAsFixedFormat(
        OutputFileName=str(PDF),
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
    print(f"PDF={PDF}")
    print(f"SIZE={PDF.stat().st_size}")
finally:
    if document is not None:
        document.Close(SaveChanges=False)
    if word is not None:
        word.Quit()
