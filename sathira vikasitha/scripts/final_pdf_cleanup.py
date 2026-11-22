from __future__ import annotations

import shutil
from pathlib import Path

from docx import Document


ROOT = Path(r"C:\Users\USER\Documents\ChatGPT\proj")
BASE_DOCX = ROOT / "output/AgentPay_Nexus_Interim_Report_With_UML/AgentPay_Nexus_Interim_Report_With_UML.docx"
OUT_DIR = ROOT / "output/AgentPay_Nexus_Interim_Report_Submission_Ready"
OUT_DOCX = OUT_DIR / "AgentPay_Nexus_Interim_Report_Submission_Ready.docx"
OUT_PDF = OUT_DIR / "AgentPay_Nexus_Interim_Report_Submission_Ready.pdf"


REPLACEMENTS = {
    "Chapter 2 reviews related approaches, and Chapter 3 explains the selected technologies and development method. Chapter 4 follows the proposed purchase journey. Chapter 5 relates the requirements to component responsibilities and the individual design models. Chapter 6 examines the interface prototypes and their implementation limits. Chapter 7 discusses progress and the remaining work. Appendices A to E contain individual contribution statements, requirements and user stories, diagram spaces, interface figures and the evaluation plan.":
        "Chapter 2 reviews related approaches, and Chapter 3 explains the selected technologies and development method. Chapter 4 follows the proposed purchase journey. Chapter 5 relates the requirements to component responsibilities and the individual design models. Chapter 6 examines the interface prototypes and their implementation limits. Chapter 7 discusses progress and the remaining work. Appendices A to E contain individual contribution statements, requirements and user stories, individual UML and ER diagrams, interface figures and the evaluation plan.",
    "The design assigns responsibilities to five components and identifies the interfaces between them. Requirement identifiers are retained from the proposal so that the design can be traced to its source. Appendix B contains the requirements and user stories. Appendix C preserves spaces for the 25 individual draw.io diagrams, grouped by member and component.":
        "The design assigns responsibilities to five components and identifies the interfaces between them. Requirement identifiers are retained from the proposal so that the design can be traced to its source. Appendix B contains the requirements and user stories. Appendix C presents the 25 individual draw.io diagrams, grouped by member and component.",
    "Appendix C provides the captioned diagram spaces in member order. Insert readable exports with all guards, arrowheads and cardinalities intact, and retain the editable originals for live demonstration.":
        "Appendix C presents the captioned diagrams in member order. The inserted exports retain readable guards, arrowheads and cardinalities, while the editable originals are retained for live demonstration.",
    "The requirements and component models define who owns each decision and state change. They provide a basis for implementation, with the 25 individual diagram locations retained in Appendix C. Chapter 6 describes how the interface prototypes present the same purchase journey.":
        "The requirements and component models define who owns each decision and state change. They provide a basis for implementation, with the 25 individual diagrams presented in Appendix C. Chapter 6 describes how the interface prototypes present the same purchase journey.",
    "Figures C.1 to C.25 reserve space for the individual draw.io diagrams. Each member has five locations: Use Case, Entity Relationship, Activity, Sequence and Class. Every individual diagram appears once under its component. Captions and descriptions identify the intended figures. The empty frames still need to be replaced with the final exports before submission.":
        "Figures C.1 to C.25 present the individual draw.io diagrams. Each member has five diagrams: Use Case, Entity Relationship, Activity, Sequence and Class. Every individual diagram appears once under its component. Captions and descriptions identify the figures.",
    "Retain the editable draw.io files for live screen sharing. Exports inserted here must keep labels, guards, arrowheads and cardinalities readable. A wide diagram may need a landscape page rather than reduction to fit a portrait frame. After insertion, update the contents and figure list and export the report again.":
        "The editable draw.io files are retained for live screen sharing. The inserted exports preserve labels, guards, arrowheads and cardinalities. Each diagram is scaled within its page without changing its UML content or aspect ratio.",
}


def replace_single_run(paragraph, new_text: str) -> None:
    if len(paragraph.runs) != 1:
        raise RuntimeError(
            f"Expected one run for targeted paragraph, found {len(paragraph.runs)}: {paragraph.text!r}"
        )
    paragraph.runs[0].text = new_text


def edit_docx() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy2(BASE_DOCX, OUT_DOCX)
    doc = Document(OUT_DOCX)

    applied = []
    for paragraph in doc.paragraphs:
        old = paragraph.text
        if old in REPLACEMENTS:
            replace_single_run(paragraph, REPLACEMENTS[old])
            applied.append(old)

    if len(applied) != len(REPLACEMENTS):
        missing = set(REPLACEMENTS) - set(applied)
        raise RuntimeError(f"Missing targeted paragraph replacements: {missing}")

    # Preserve the TOC field and page-reference field; change only its displayed title text.
    toc_para = next(
        p for p in doc.paragraphs
        if p.text.startswith("Appendix C Reserved UML Diagram Spaces\t")
    )
    toc_text_nodes = toc_para._p.xpath(".//w:hyperlink//w:t")
    if not toc_text_nodes or toc_text_nodes[0].text != "Appendix C Reserved UML Diagram Spaces":
        raise RuntimeError("Could not identify the Appendix C TOC title node")
    toc_text_nodes[0].text = "Appendix C Individual UML and ER Diagrams"

    heading = next(
        p for p in doc.paragraphs
        if p.text == "Appendix C\nReserved UML Diagram Spaces"
    )
    if len(heading.runs) != 2:
        raise RuntimeError("Unexpected Appendix C heading run structure")
    heading.runs[1].text = "\nIndividual UML and ER Diagrams"

    description_count = 0
    for paragraph in doc.paragraphs:
        old = paragraph.text
        marker = " is reserved for the diagram showing "
        if old.startswith((
            "Jayalath J.H.P.H.K. (244082X). Figure C.",
            "Dahamsa WKMS (244039A). Figure C.",
            "Seneviratne MVTP (244195V). Figure C.",
            "Udeshika P S (244211U). Figure C.",
            "Kamburawala K.K.D.S.V. (244098C). Figure C.",
        )) and marker in old:
            replace_single_run(paragraph, old.replace(marker, " illustrates ", 1))
            description_count += 1
    if description_count != 25:
        raise RuntimeError(f"Expected 25 figure-description updates; found {description_count}")

    old_cell = "Insert final diagram exports and confirm conceptual schema decisions."
    new_cell = "Confirm conceptual schema decisions."
    cell_updates = 0
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    if paragraph.text == old_cell:
                        replace_single_run(paragraph, new_cell)
                        cell_updates += 1
    if cell_updates != 1:
        raise RuntimeError(f"Expected one Table 7.1 update; found {cell_updates}")

    doc.save(OUT_DOCX)
    print(f"paragraph_replacements={len(applied)}")
    print(f"figure_description_replacements={description_count}")
    print(f"table_cell_replacements={cell_updates}")
    print(f"docx={OUT_DOCX}")


def export_pdf() -> None:
    import comtypes.client

    word = comtypes.client.CreateObject("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    doc = None
    try:
        doc = word.Documents.Open(str(OUT_DOCX), ReadOnly=False, AddToRecentFiles=False)
        pages = doc.ComputeStatistics(2)
        print(f"pages_before_export={pages}")
        doc.Save()
        doc.ExportAsFixedFormat(
            str(OUT_PDF),
            17,
            False,
            0,
            0,
            1,
            pages,
            0,
            True,
            True,
            1,
            True,
            True,
            False,
        )
        print(f"pdf={OUT_PDF}")
        print(f"pages_after_export={doc.ComputeStatistics(2)}")
    finally:
        if doc is not None:
            doc.Close(False)
        word.Quit()


if __name__ == "__main__":
    edit_docx()
    export_pdf()

