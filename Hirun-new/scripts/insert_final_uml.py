from __future__ import annotations

import shutil
from pathlib import Path

from docx import Document


BASE = Path(
    r"C:\Users\USER\Documents\ChatGPT\proj\output\AgentPay_Nexus_Interim_Report_Final_Writing_Pass\AgentPay_Nexus_Interim_Report_Final.docx"
)
EXPORT_DIR = Path(
    r"C:\Users\USER\Documents\ChatGPT\proj\tmp\final_uml_insertion\exports"
)
OUT_DIR = Path(
    r"C:\Users\USER\Documents\ChatGPT\proj\output\AgentPay_Nexus_Interim_Report_With_UML"
)
OUT_DOCX = OUT_DIR / "AgentPay_Nexus_Interim_Report_With_UML.docx"
OUT_PDF = OUT_DIR / "AgentPay_Nexus_Interim_Report_With_UML.pdf"


def prepare_docx() -> None:
    print("Preparing DOCX structure...", flush=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy2(BASE, OUT_DOCX)
    doc = Document(OUT_DOCX)

    placeholder_tables = [
        table
        for table in doc.tables
        if "Space reserved for draw.io diagram" in table.cell(0, 0).text
    ]
    if len(placeholder_tables) != 25:
        raise RuntimeError(f"Expected 25 placeholder tables; found {len(placeholder_tables)}")

    print("Confirmed the 25 existing Appendix C slots.", flush=True)


def insert_images_and_export() -> None:
    import comtypes.client

    print("Starting Microsoft Word...", flush=True)
    word = comtypes.client.CreateObject("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    doc = None
    try:
        print("Opening prepared DOCX...", flush=True)
        doc = word.Documents.Open(str(OUT_DOCX), ReadOnly=False, AddToRecentFiles=False)
        print(f"Opened DOCX with {doc.ComputeStatistics(2)} pages.", flush=True)
        placeholder_tables = []
        for table in doc.Tables:
            cell_text = table.Cell(1, 1).Range.Text
            if "Space reserved for draw.io diagram" in cell_text:
                placeholder_tables.append(table)
        if len(placeholder_tables) != 25:
            raise RuntimeError(
                f"Word found {len(placeholder_tables)} placeholder tables instead of 25"
            )

        svg_files = [
            EXPORT_DIR / f"{member:02d}_{page:02d}.svg"
            for member in range(1, 6)
            for page in range(1, 6)
        ]
        for path in svg_files:
            if not path.exists():
                raise FileNotFoundError(path)

        for figure_index, (table, svg_path) in enumerate(
            zip(placeholder_tables, svg_files), start=1
        ):
            table.AllowAutoFit = True
            table.Borders.Enable = 0
            table.TopPadding = 0
            table.BottomPadding = 0
            table.LeftPadding = 0
            table.RightPadding = 0
            table.PreferredWidthType = 2  # wdPreferredWidthPercent
            table.PreferredWidth = 100
            table.Rows(1).HeightRule = 1  # wdRowHeightAtLeast
            table.Cell(1, 1).VerticalAlignment = 1  # wdCellAlignVerticalCenter

            cell = table.Cell(1, 1)
            clear_range = cell.Range
            clear_range.End -= 1
            clear_range.Text = ""

            insert_range = cell.Range
            insert_range.End -= 1
            insert_range.Collapse(1)  # wdCollapseStart
            shape = doc.InlineShapes.AddPicture(str(svg_path), False, True, insert_range)
            shape.LockAspectRatio = -1

            # 520 pt keeps the longest activity/sequence figures and their existing
            # captions on the same A4 page while retaining the maximum report width.
            max_width, max_height = 407.0, 520.0
            if shape.Width > max_width:
                shape.Width = max_width
            if shape.Height > max_height:
                shape.Height = max_height

            paragraph = cell.Range.Paragraphs(1)
            paragraph.Alignment = 1  # wdAlignParagraphCenter
            paragraph.SpaceBefore = 0
            paragraph.SpaceAfter = 0
            paragraph.LineSpacingRule = 0
            table.Rows(1).Height = float(shape.Height) + 4.0
            print(f"Inserted C.{figure_index}: {svg_path.name}", flush=True)

        print("Saving DOCX...", flush=True)
        doc.Save()
        print("Exporting PDF...", flush=True)
        doc.ExportAsFixedFormat(
            str(OUT_PDF),
            17,  # wdExportFormatPDF
            False,
            0,
            0,
            1,
            doc.ComputeStatistics(2),  # wdStatisticPages
            0,
            True,
            True,
            1,
            True,
            True,
            False,
        )
        print(f"DOCX={OUT_DOCX}")
        print(f"PDF={OUT_PDF}")
        print(f"PAGES={doc.ComputeStatistics(2)}")
    finally:
        if doc is not None:
            doc.Close(False)
        word.Quit()


if __name__ == "__main__":
    prepare_docx()
    insert_images_and_export()

