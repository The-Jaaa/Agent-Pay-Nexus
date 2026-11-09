# AgentPay Nexus Interim Report — Page Numbering Validation

## Result

The corrected editable Word document contains 89 pages and preserves the report content and embedded media. Only the preliminary page-number format and footer alignment were changed.

## Verified page-number sequence

- Cover page: no page number
- Title page: no page number
- Abstract: i
- Table of Contents: ii–v
- List of Figures: vi–vii
- List of Tables: viii
- Chapter 1: restarts at Arabic page 1
- Remaining main and appendix pages: continuous Arabic numbering through page 79
- Page numbers: centered at the physical bottom of portrait and landscape pages

## Preservation checks

- Final page count: 89
- A4 page dimensions retained, including the existing landscape diagram page
- Margins retained: left 1.5 inches; top, right, and bottom 1 inch
- Existing Times New Roman styles, body-text size, and line-spacing definitions unchanged
- Body text, tables, captions, references, and relationships unchanged
- All 48 embedded media files are byte-identical to the baseline document
- All 25 Appendix C UML/ER figure captions remain present on pages 41–65 of the Arabic sequence (physical pages 51–75)
- Table of Contents remains on four pages and its Chapter 1 entry points to page 1
- Baseline source file was not overwritten

## Package-level changes

Only these Word package parts differ from the baseline:

- `word/document.xml`: preliminary section changed to lowercase Roman numbering starting at i
- `word/footer1.xml` through `word/footer4.xml`: page-number paragraphs centered on the physical page

All other package parts are unchanged.

## Additional compliance note

The supplied PDF and Microsoft Word can render line and page breaks slightly differently because they use different rendering paths. The corrected DOCX was therefore compared with a fresh Microsoft Word export of the unchanged baseline DOCX. That comparison confirms no body-content or diagram-placement changes from this correction. The included verification PDF was exported from Microsoft Word and contains 89 pages. If the university submission system creates its own PDF, perform one final visual check after that conversion.
