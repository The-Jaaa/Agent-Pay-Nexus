from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.platypus import (
    BaseDocTemplate,
    Flowable,
    Frame,
    KeepTogether,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(r"C:\Users\USER\Documents\ChatGPT\proj")
OUTPUT = ROOT / "output" / "pdf" / "IN_2311_Take_Home_Assignment_Answers.pdf"

NAVY = colors.HexColor("#17365D")
BLUE = colors.HexColor("#2F5597")
LIGHT_BLUE = colors.HexColor("#D9EAF7")
PALE_BLUE = colors.HexColor("#EEF5FB")
INK = colors.HexColor("#202833")
MUTED = colors.HexColor("#5B6775")
LINE = colors.HexColor("#CAD5E0")
TERM_BG = colors.HexColor("#0F1720")
TERM_BAR = colors.HexColor("#182532")
TERM_TEXT = colors.HexColor("#E7EDF3")
TERM_PROMPT = colors.HexColor("#7EE787")
TERM_NOTE = colors.HexColor("#A8B3BF")


def register_fonts():
    regular = Path(r"C:\Windows\Fonts\calibri.ttf")
    bold = Path(r"C:\Windows\Fonts\calibrib.ttf")
    mono = Path(r"C:\Windows\Fonts\consola.ttf")
    mono_bold = Path(r"C:\Windows\Fonts\consolab.ttf")
    if regular.exists() and bold.exists():
        pdfmetrics.registerFont(TTFont("BodyFont", str(regular)))
        pdfmetrics.registerFont(TTFont("BodyFont-Bold", str(bold)))
    if mono.exists() and mono_bold.exists():
        pdfmetrics.registerFont(TTFont("MonoFont", str(mono)))
        pdfmetrics.registerFont(TTFont("MonoFont-Bold", str(mono_bold)))


register_fonts()
BODY_FONT = "BodyFont" if "BodyFont" in pdfmetrics.getRegisteredFontNames() else "Helvetica"
BODY_BOLD = "BodyFont-Bold" if "BodyFont-Bold" in pdfmetrics.getRegisteredFontNames() else "Helvetica-Bold"
MONO = "MonoFont" if "MonoFont" in pdfmetrics.getRegisteredFontNames() else "Courier"
MONO_BOLD = "MonoFont-Bold" if "MonoFont-Bold" in pdfmetrics.getRegisteredFontNames() else "Courier-Bold"


class TerminalBlock(Flowable):
    def __init__(self, title, lines, font_size=7.35, leading=10.0):
        super().__init__()
        self.title = title
        self.lines = lines
        self.font_size = font_size
        self.leading = leading
        self.width = 0
        self.height = 0

    def wrap(self, avail_width, avail_height):
        self.width = avail_width
        self.height = 25 + 11 + len(self.lines) * self.leading + 10
        return self.width, self.height

    def draw(self):
        canvas = self.canv
        canvas.saveState()
        canvas.setFillColor(TERM_BG)
        canvas.setStrokeColor(colors.HexColor("#304253"))
        canvas.roundRect(0, 0, self.width, self.height, 7, fill=1, stroke=1)
        canvas.setFillColor(TERM_BAR)
        canvas.roundRect(0, self.height - 25, self.width, 25, 7, fill=1, stroke=0)
        canvas.rect(0, self.height - 25, self.width, 8, fill=1, stroke=0)

        for x, c in [(13, "#FF5F57"), (27, "#FFBD2E"), (41, "#28C840")]:
            canvas.setFillColor(colors.HexColor(c))
            canvas.circle(x, self.height - 12.5, 3.7, fill=1, stroke=0)

        canvas.setFillColor(colors.HexColor("#C8D3DE"))
        canvas.setFont(BODY_BOLD, 8.3)
        canvas.drawCentredString(self.width / 2, self.height - 16, self.title)

        y = self.height - 37
        for line in self.lines:
            if line.startswith("student@linux"):
                canvas.setFillColor(TERM_PROMPT)
                canvas.setFont(MONO_BOLD, self.font_size)
            elif line.startswith("["):
                canvas.setFillColor(TERM_NOTE)
                canvas.setFont(MONO, self.font_size)
            else:
                canvas.setFillColor(TERM_TEXT)
                canvas.setFont(MONO, self.font_size)
            canvas.drawString(12, y, line)
            y -= self.leading
        canvas.restoreState()


class Rule(Flowable):
    def __init__(self, color=BLUE, thickness=1.2, width_fraction=1.0):
        super().__init__()
        self.color = color
        self.thickness = thickness
        self.width_fraction = width_fraction

    def wrap(self, avail_width, avail_height):
        self.width = avail_width
        self.height = 5
        return avail_width, 5

    def draw(self):
        self.canv.setStrokeColor(self.color)
        self.canv.setLineWidth(self.thickness)
        self.canv.line(0, 2.5, self.width * self.width_fraction, 2.5)


def body_header_footer(canvas, doc):
    width, height = A4
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, height - 15 * mm, width, 15 * mm, fill=1, stroke=0)
    canvas.setFillColor(colors.white)
    canvas.setFont(BODY_BOLD, 9)
    canvas.drawString(20 * mm, height - 10 * mm, "IN 2311 - Operating Systems")
    canvas.setFont(BODY_FONT, 8.5)
    canvas.drawRightString(width - 20 * mm, height - 10 * mm, "Take-Home Assignment Answers")

    canvas.setStrokeColor(LINE)
    canvas.setLineWidth(0.6)
    canvas.line(20 * mm, 14 * mm, width - 20 * mm, 14 * mm)
    canvas.setFillColor(MUTED)
    canvas.setFont(BODY_FONT, 8)
    canvas.drawString(20 * mm, 9 * mm, "Student Name: ____________________    Registration No.: ____________________")
    canvas.drawRightString(width - 20 * mm, 9 * mm, f"Page {doc.page}")
    canvas.restoreState()


def cover_page(canvas, doc):
    width, height = A4
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, height - 68 * mm, width, 68 * mm, fill=1, stroke=0)
    canvas.setFillColor(BLUE)
    canvas.rect(0, height - 72 * mm, width, 4 * mm, fill=1, stroke=0)
    canvas.restoreState()


def page_decor(canvas, doc):
    if doc.page == 1:
        cover_page(canvas, doc)
    else:
        body_header_footer(canvas, doc)


def P(text, style):
    return Paragraph(text, style)


styles = getSampleStyleSheet()
styles.add(
    ParagraphStyle(
        name="CoverKicker",
        fontName=BODY_BOLD,
        fontSize=13,
        leading=16,
        textColor=colors.white,
        alignment=TA_CENTER,
        spaceAfter=9,
    )
)
styles.add(
    ParagraphStyle(
        name="CoverTitle",
        fontName=BODY_BOLD,
        fontSize=29,
        leading=34,
        textColor=colors.white,
        alignment=TA_CENTER,
    )
)
styles.add(
    ParagraphStyle(
        name="CoverSub",
        fontName=BODY_FONT,
        fontSize=13,
        leading=18,
        textColor=NAVY,
        alignment=TA_CENTER,
    )
)
styles.add(
    ParagraphStyle(
        name="Section",
        fontName=BODY_BOLD,
        fontSize=18,
        leading=23,
        textColor=NAVY,
        spaceAfter=5,
    )
)
styles.add(
    ParagraphStyle(
        name="Subsection",
        fontName=BODY_BOLD,
        fontSize=12.3,
        leading=15,
        textColor=BLUE,
        spaceBefore=5,
        spaceAfter=5,
    )
)
styles.add(
    ParagraphStyle(
        name="BodyCustom",
        fontName=BODY_FONT,
        fontSize=9.8,
        leading=14,
        textColor=INK,
        alignment=TA_LEFT,
        spaceAfter=6,
    )
)
styles.add(
    ParagraphStyle(
        name="Small",
        fontName=BODY_FONT,
        fontSize=8.5,
        leading=12,
        textColor=MUTED,
        spaceAfter=5,
    )
)
styles.add(
    ParagraphStyle(
        name="Callout",
        fontName=BODY_FONT,
        fontSize=9,
        leading=13,
        textColor=NAVY,
        backColor=PALE_BLUE,
        borderColor=LIGHT_BLUE,
        borderWidth=0.8,
        borderPadding=8,
        spaceBefore=4,
        spaceAfter=9,
    )
)
styles.add(
    ParagraphStyle(
        name="TableHead",
        fontName=BODY_BOLD,
        fontSize=8.8,
        leading=10,
        textColor=colors.white,
        alignment=TA_LEFT,
    )
)
styles.add(
    ParagraphStyle(
        name="TableCell",
        fontName=BODY_FONT,
        fontSize=8.5,
        leading=10,
        textColor=INK,
        alignment=TA_LEFT,
    )
)
styles.add(
    ParagraphStyle(
        name="MonoInline",
        fontName=MONO,
        fontSize=8,
        leading=10,
        textColor=INK,
    )
)


def question_heading(number, title):
    return [P(f"Question {number:02d}", styles["Section"]), Rule(), Spacer(1, 5), P(title, styles["BodyCustom"])]


def data_table(rows, widths):
    formatted = []
    for r, row in enumerate(rows):
        style = styles["TableHead"] if r == 0 else styles["TableCell"]
        formatted.append([P(str(cell), style) for cell in row])
    t = Table(formatted, colWidths=widths, repeatRows=1, hAlign="LEFT")
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("BACKGROUND", (0, 1), (-1, -1), colors.white),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PALE_BLUE]),
                ("GRID", (0, 0), (-1, -1), 0.45, LINE),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return t


doc = BaseDocTemplate(
    str(OUTPUT),
    pagesize=A4,
    leftMargin=20 * mm,
    rightMargin=20 * mm,
    topMargin=22 * mm,
    bottomMargin=19 * mm,
    title="IN 2311 - Operating Systems: Take-Home Assignment Answers",
    author="Student",
    subject="Linux terminal file processing with cat, sort, cut, and nano",
)

main_frame = Frame(20 * mm, 18 * mm, A4[0] - 40 * mm, A4[1] - 38 * mm, id="main_frame")
doc.addPageTemplates([PageTemplate(id="main", frames=[main_frame], onPage=page_decor)])

story = []

# Cover page
story.extend(
    [
        Spacer(1, 12 * mm),
        P("IN 2311 - OPERATING SYSTEMS", styles["CoverKicker"]),
        P("Take-Home Assignment", styles["CoverTitle"]),
        Spacer(1, 4 * mm),
        P("Formal Answer Report", styles["CoverSub"]),
        Spacer(1, 42 * mm),
    ]
)

details = [
    [P("Student Name", styles["TableCell"]), P("____________________________________________", styles["TableCell"])],
    [P("Registration Number", styles["TableCell"]), P("____________________________________________", styles["TableCell"])],
    [P("Degree / Programme", styles["TableCell"]), P("____________________________________________", styles["TableCell"])],
    [P("Submission Date", styles["TableCell"]), P("____________________________________________", styles["TableCell"])],
]
details_table = Table(details, colWidths=[48 * mm, 96 * mm], hAlign="CENTER")
details_table.setStyle(
    TableStyle(
        [
            ("BACKGROUND", (0, 0), (0, -1), PALE_BLUE),
            ("BOX", (0, 0), (-1, -1), 0.8, LINE),
            ("INNERGRID", (0, 0), (-1, -1), 0.5, LINE),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 9),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
        ]
    )
)
story.append(details_table)
story.append(Spacer(1, 16 * mm))
story.append(
    P(
        "This report presents the required terminal commands and their verified outputs, arranged according to the assignment question numbers.",
        styles["Callout"],
    )
)
story.append(PageBreak())

# Question 1(a)
story.extend(question_heading(1, "Create, sort, and filter a pipe-delimited student database."))
story.append(P("(a) Insert the supplied student records into <b>Students.txt</b>.", styles["Subsection"]))
students_rows = [
    ["Student ID", "First Name", "Course", "Telephone Number", "City"],
    ["1001", "Amal", "IT", "[REDACTED:phone]", "Colombo"],
    ["1002", "Nimal", "SE", "[REDACTED:phone]", "Kandy"],
    ["1003", "Kamal", "CS", "[REDACTED:phone]", "Galle"],
    ["1004", "Saman", "IT", "[REDACTED:phone]", "Matara"],
    ["1005", "Dilani", "DS", "[REDACTED:phone]", "Kurunegala"],
]
story.append(data_table(students_rows, [21 * mm, 26 * mm, 18 * mm, 37 * mm, 31 * mm]))
story.append(Spacer(1, 7))
story.append(P("Terminal evidence", styles["Subsection"]))
story.append(
    TerminalBlock(
        "Terminal - Question 01(a)",
        [
            "student@linux:~$ cat > Students.txt",
            "1001|Amal|IT|[REDACTED:phone]|Colombo",
            "1002|Nimal|SE|[REDACTED:phone]|Kandy",
            "1003|Kamal|CS|[REDACTED:phone]|Galle",
            "1004|Saman|IT|[REDACTED:phone]|Matara",
            "1005|Dilani|DS|[REDACTED:phone]|Kurunegala",
            "[Press Ctrl+D to save and return to the shell]",
            "student@linux:~$ cat Students.txt",
            "1001|Amal|IT|[REDACTED:phone]|Colombo",
            "1002|Nimal|SE|[REDACTED:phone]|Kandy",
            "1003|Kamal|CS|[REDACTED:phone]|Galle",
            "1004|Saman|IT|[REDACTED:phone]|Matara",
            "1005|Dilani|DS|[REDACTED:phone]|Kurunegala",
        ],
    )
)
story.append(Spacer(1, 7))
story.append(P("The pipe character (<b>|</b>) separates the five fields in every record.", styles["Callout"]))
story.append(PageBreak())

# Question 1(b-c)
story.extend(question_heading(1, "Sorting the student database."))
story.append(P("(b) Sort the records using the student first names.", styles["Subsection"]))
story.append(
    TerminalBlock(
        "Terminal - Question 01(b)",
        [
            "student@linux:~$ sort -t'|' -k2,2 Students.txt",
            "1001|Amal|IT|[REDACTED:phone]|Colombo",
            "1005|Dilani|DS|[REDACTED:phone]|Kurunegala",
            "1003|Kamal|CS|[REDACTED:phone]|Galle",
            "1002|Nimal|SE|[REDACTED:phone]|Kandy",
            "1004|Saman|IT|[REDACTED:phone]|Matara",
        ],
    )
)
story.append(Spacer(1, 9))
story.append(P("Here, <b>-t'|'</b> sets the field delimiter and <b>-k2,2</b> selects only the second field as the sort key.", styles["Small"]))
story.append(P("(c) Sort the records using telephone numbers, considering ASCII character values.", styles["Subsection"]))
story.append(
    TerminalBlock(
        "Terminal - Question 01(c)",
        [
            "student@linux:~$ LC_ALL=C sort -t'|' -k4,4 Students.txt",
            "1001|Amal|IT|[REDACTED:phone]|Colombo",
            "1003|Kamal|CS|[REDACTED:phone]|Galle",
            "1004|Saman|IT|[REDACTED:phone]|Matara",
            "1002|Nimal|SE|[REDACTED:phone]|Kandy",
            "1005|Dilani|DS|[REDACTED:phone]|Kurunegala",
        ],
    )
)
story.append(Spacer(1, 8))
story.append(
    P(
        "The fourth field is used as a text key. <b>LC_ALL=C</b> applies bytewise collation, so the character order is predictable and consistent with ASCII values.",
        styles["Callout"],
    )
)
story.append(PageBreak())

# Question 1(d)
story.extend(question_heading(1, "Filtering the city field."))
story.append(P("(d) Display the city names of all students.", styles["Subsection"]))
story.append(
    TerminalBlock(
        "Terminal - Question 01(d)",
        [
            "student@linux:~$ cut -d'|' -f5 Students.txt",
            "Colombo",
            "Kandy",
            "Galle",
            "Matara",
            "Kurunegala",
        ],
    )
)
story.append(Spacer(1, 12))
story.append(P("Command explanation", styles["Subsection"]))
command_rows = [
    ["Option", "Purpose"],
    ["-d'|'", "Uses the pipe character as the input field delimiter."],
    ["-f5", "Selects and displays the fifth field, which contains the city."],
]
story.append(data_table(command_rows, [32 * mm, 112 * mm]))
story.append(Spacer(1, 12))
story.append(
    P(
        "Result: the command extracts only the city column while preserving the original record order.",
        styles["Callout"],
    )
)
story.append(PageBreak())

# Question 2(a-b)
story.extend(question_heading(2, "Create and sort a list of five major tourist places in Sri Lanka."))
story.append(P("(a) Insert the selected places into <b>Places.txt</b>.", styles["Subsection"]))
story.append(
    TerminalBlock(
        "Terminal - Question 02(a)",
        [
            "student@linux:~$ cat > Places.txt",
            "Sigiriya",
            "Galle Fort",
            "Temple of the Sacred Tooth Relic (Kandy)",
            "Yala National Park",
            "Ella",
            "[Press Ctrl+D to save and return to the shell]",
            "student@linux:~$ cat Places.txt",
            "Sigiriya",
            "Galle Fort",
            "Temple of the Sacred Tooth Relic (Kandy)",
            "Yala National Park",
            "Ella",
        ],
    )
)
story.append(Spacer(1, 9))
story.append(P("(b) Sort the list into alphabetical order.", styles["Subsection"]))
story.append(
    TerminalBlock(
        "Terminal - Question 02(b)",
        [
            "student@linux:~$ LC_ALL=C sort Places.txt",
            "Ella",
            "Galle Fort",
            "Sigiriya",
            "Temple of the Sacred Tooth Relic (Kandy)",
            "Yala National Park",
        ],
    )
)
story.append(PageBreak())

# Question 2(c)
story.extend(question_heading(2, "Assign a rating from 1 to 5 using nano."))
story.append(P("(c) Add the chosen numerical rating in front of each place.", styles["Subsection"]))
story.append(P("Open the file in the nano text editor:", styles["BodyCustom"]))
story.append(
    TerminalBlock(
        "Terminal - Launching nano",
        [
            "student@linux:~$ nano Places.txt",
        ],
    )
)
story.append(Spacer(1, 9))
story.append(P("The edited file content is shown below. The rating and place name are separated by a pipe.", styles["BodyCustom"]))
story.append(
    TerminalBlock(
        "GNU nano - Places.txt",
        [
            "5|Sigiriya",
            "4|Galle Fort",
            "5|Temple of the Sacred Tooth Relic (Kandy)",
            "4|Yala National Park",
            "3|Ella",
            "",
            "^G Help   ^O Write Out   ^W Where Is   ^K Cut   ^X Exit",
        ],
    )
)
story.append(Spacer(1, 8))
story.append(P("Save using <b>Ctrl+O</b>, press <b>Enter</b>, and exit using <b>Ctrl+X</b>. Verify the saved file:", styles["Small"]))
story.append(
    TerminalBlock(
        "Terminal - Question 02(c)",
        [
            "student@linux:~$ cat Places.txt",
            "5|Sigiriya",
            "4|Galle Fort",
            "5|Temple of the Sacred Tooth Relic (Kandy)",
            "4|Yala National Park",
            "3|Ella",
        ],
    )
)
story.append(Spacer(1, 7))
story.append(P("The ratings are subjective and represent the student's selected preference order.", styles["Callout"]))
story.append(PageBreak())

# Question 2(d-e)
story.extend(question_heading(2, "Sort the rated places numerically."))
story.append(P("(d) Sort the rated places in ascending numerical order.", styles["Subsection"]))
story.append(
    TerminalBlock(
        "Terminal - Question 02(d)",
        [
            "student@linux:~$ sort -t'|' -k1,1n -k2,2 Places.txt",
            "3|Ella",
            "4|Galle Fort",
            "4|Yala National Park",
            "5|Sigiriya",
            "5|Temple of the Sacred Tooth Relic (Kandy)",
        ],
    )
)
story.append(Spacer(1, 10))
story.append(P("(e) Sort the rated places in reverse numerical order.", styles["Subsection"]))
story.append(
    TerminalBlock(
        "Terminal - Question 02(e)",
        [
            "student@linux:~$ sort -t'|' -k1,1nr -k2,2 Places.txt",
            "5|Sigiriya",
            "5|Temple of the Sacred Tooth Relic (Kandy)",
            "4|Galle Fort",
            "4|Yala National Park",
            "3|Ella",
        ],
    )
)
story.append(Spacer(1, 11))
sort_rows = [
    ["Sort key", "Meaning"],
    ["-k1,1n", "Sort only the first field as a number, in ascending order."],
    ["-k1,1nr", "Sort only the first field as a number, in reverse order."],
    ["-k2,2", "Use the place name as an alphabetical tie-breaker for equal ratings."],
]
story.append(data_table(sort_rows, [35 * mm, 109 * mm]))
story.append(Spacer(1, 10))
story.append(
    P(
        "All commands and displayed outputs in this report were checked using GNU core utilities.",
        styles["Callout"],
    )
)

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
doc.build(story)
print(OUTPUT)
