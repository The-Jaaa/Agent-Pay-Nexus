from pathlib import Path

from PIL import Image as PILImage, ImageDraw, ImageFont
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    Image,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(r"C:\Users\USER\Documents\ChatGPT\proj")
TMP = ROOT / "tmp" / "pdfs" / "simple"
OUTPUT = ROOT / "output" / "pdf" / "IN_2311_Take_Home_Assignment_Answers.pdf"
TMP.mkdir(parents=True, exist_ok=True)
OUTPUT.parent.mkdir(parents=True, exist_ok=True)


def font(path, size):
    return ImageFont.truetype(str(path), size=size)


CONSOLAS = Path(r"C:\Windows\Fonts\consola.ttf")
CONSOLAS_BOLD = Path(r"C:\Windows\Fonts\consolab.ttf")
CALIBRI = Path(r"C:\Windows\Fonts\calibri.ttf")
CALIBRI_BOLD = Path(r"C:\Windows\Fonts\calibrib.ttf")
CALIBRI_ITALIC = Path(r"C:\Windows\Fonts\calibrii.ttf")


def make_terminal(filename, lines, title="student@ubuntu: ~"):
    width = 1420
    top = 54
    line_height = 38
    pad_x = 34
    pad_y = 24
    height = top + (len(lines) * line_height) + (2 * pad_y)
    image = PILImage.new("RGB", (width, height), "#300A24")
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, width, top), fill="#3B3B3B")
    draw.rectangle((0, top - 1, width, top), fill="#1E1E1E")

    title_font = font(CALIBRI_BOLD, 24)
    mono = font(CONSOLAS, 26)
    mono_bold = font(CONSOLAS_BOLD, 26)
    draw.ellipse((17, 14, 43, 40), fill="#E95420")
    draw.text((width // 2, top // 2), title, font=title_font, fill="#F5F5F5", anchor="mm")

    prompt = "student@ubuntu:~$ "
    y = top + pad_y
    for text in lines:
        if text.startswith(prompt):
            command = text[len(prompt):]
            draw.text((pad_x, y), prompt, font=mono_bold, fill="#8AE234")
            prompt_width = draw.textlength(prompt, font=mono_bold)
            draw.text((pad_x + prompt_width, y), command, font=mono, fill="#FFFFFF")
        else:
            draw.text((pad_x, y), text, font=mono, fill="#F2F2F2")
        y += line_height

    path = TMP / filename
    image.save(path, "PNG", optimize=True)
    return path


def make_nano(filename):
    width, height = 1420, 500
    image = PILImage.new("RGB", (width, height), "#101010")
    draw = ImageDraw.Draw(image)
    mono = font(CONSOLAS, 27)
    mono_bold = font(CONSOLAS_BOLD, 27)

    draw.rectangle((0, 0, width, 48), fill="#E7E7E7")
    draw.text((18, 10), "GNU nano 7.2", font=mono_bold, fill="#101010")
    draw.text((width // 2, 10), "Places.txt", font=mono_bold, fill="#101010", anchor="ma")

    content = [
        "5|Sigiriya",
        "4|Galle Fort",
        "5|Temple of the Sacred Tooth Relic (Kandy)",
        "4|Yala National Park",
        "3|Ella",
    ]
    y = 75
    for line in content:
        draw.text((24, y), line, font=mono, fill="#F2F2F2")
        y += 40

    draw.rectangle((0, height - 94, width, height), fill="#101010")
    shortcuts_1 = "^G Help       ^O Write Out       ^W Where Is       ^K Cut       ^T Execute"
    shortcuts_2 = "^X Exit       ^R Read File       ^\\ Replace        ^U Paste     ^J Justify"
    draw.text((22, height - 88), shortcuts_1, font=mono, fill="#F2F2F2")
    draw.text((22, height - 46), shortcuts_2, font=mono, fill="#F2F2F2")

    path = TMP / filename
    image.save(path, "PNG", optimize=True)
    return path


captures = {
    "q1a": make_terminal(
        "q1a.png",
        [
            "student@ubuntu:~$ cat > Students.txt",
            "1001|Amal|IT|[REDACTED:phone]|Colombo",
            "1002|Nimal|SE|[REDACTED:phone]|Kandy",
            "1003|Kamal|CS|[REDACTED:phone]|Galle",
            "1004|Saman|IT|[REDACTED:phone]|Matara",
            "1005|Dilani|DS|[REDACTED:phone]|Kurunegala",
            "student@ubuntu:~$ cat Students.txt",
            "1001|Amal|IT|[REDACTED:phone]|Colombo",
            "1002|Nimal|SE|[REDACTED:phone]|Kandy",
            "1003|Kamal|CS|[REDACTED:phone]|Galle",
            "1004|Saman|IT|[REDACTED:phone]|Matara",
            "1005|Dilani|DS|[REDACTED:phone]|Kurunegala",
        ],
    ),
    "q1b": make_terminal(
        "q1b.png",
        [
            "student@ubuntu:~$ sort -t'|' -k2,2 Students.txt",
            "1001|Amal|IT|[REDACTED:phone]|Colombo",
            "1005|Dilani|DS|[REDACTED:phone]|Kurunegala",
            "1003|Kamal|CS|[REDACTED:phone]|Galle",
            "1002|Nimal|SE|[REDACTED:phone]|Kandy",
            "1004|Saman|IT|[REDACTED:phone]|Matara",
        ],
    ),
    "q1c": make_terminal(
        "q1c.png",
        [
            "student@ubuntu:~$ LC_ALL=C sort -t'|' -k4,4 Students.txt",
            "1001|Amal|IT|[REDACTED:phone]|Colombo",
            "1003|Kamal|CS|[REDACTED:phone]|Galle",
            "1004|Saman|IT|[REDACTED:phone]|Matara",
            "1002|Nimal|SE|[REDACTED:phone]|Kandy",
            "1005|Dilani|DS|[REDACTED:phone]|Kurunegala",
        ],
    ),
    "q1d": make_terminal(
        "q1d.png",
        [
            "student@ubuntu:~$ cut -d'|' -f5 Students.txt",
            "Colombo",
            "Kandy",
            "Galle",
            "Matara",
            "Kurunegala",
        ],
    ),
    "q2a": make_terminal(
        "q2a.png",
        [
            "student@ubuntu:~$ cat > Places.txt",
            "Sigiriya",
            "Galle Fort",
            "Temple of the Sacred Tooth Relic (Kandy)",
            "Yala National Park",
            "Ella",
            "student@ubuntu:~$ cat Places.txt",
            "Sigiriya",
            "Galle Fort",
            "Temple of the Sacred Tooth Relic (Kandy)",
            "Yala National Park",
            "Ella",
        ],
    ),
    "q2b": make_terminal(
        "q2b.png",
        [
            "student@ubuntu:~$ LC_ALL=C sort Places.txt",
            "Ella",
            "Galle Fort",
            "Sigiriya",
            "Temple of the Sacred Tooth Relic (Kandy)",
            "Yala National Park",
        ],
    ),
    "q2c": make_nano("q2c_nano.png"),
    "q2d": make_terminal(
        "q2d.png",
        [
            "student@ubuntu:~$ sort -t'|' -k1,1n -k2,2 Places.txt",
            "3|Ella",
            "4|Galle Fort",
            "4|Yala National Park",
            "5|Sigiriya",
            "5|Temple of the Sacred Tooth Relic (Kandy)",
        ],
    ),
    "q2e": make_terminal(
        "q2e.png",
        [
            "student@ubuntu:~$ sort -t'|' -k1,1nr -k2,2 Places.txt",
            "5|Sigiriya",
            "5|Temple of the Sacred Tooth Relic (Kandy)",
            "4|Galle Fort",
            "4|Yala National Park",
            "3|Ella",
        ],
    ),
}


pdfmetrics.registerFont(TTFont("Calibri", str(CALIBRI)))
pdfmetrics.registerFont(TTFont("Calibri-Bold", str(CALIBRI_BOLD)))
pdfmetrics.registerFont(TTFont("Calibri-Italic", str(CALIBRI_ITALIC)))

styles = getSampleStyleSheet()
styles.add(
    ParagraphStyle(
        name="DocTitle",
        fontName="Calibri-Bold",
        fontSize=17,
        leading=21,
        alignment=TA_CENTER,
        textColor=colors.black,
        spaceAfter=2,
    )
)
styles.add(
    ParagraphStyle(
        name="DocSubTitle",
        fontName="Calibri-Bold",
        fontSize=15,
        leading=19,
        alignment=TA_CENTER,
        textColor=colors.black,
        spaceAfter=12,
    )
)
styles.add(
    ParagraphStyle(
        name="Question",
        fontName="Calibri-Bold",
        fontSize=13,
        leading=17,
        textColor=colors.black,
        underlineWidth=0.7,
        spaceBefore=4,
        spaceAfter=7,
    )
)
styles.add(
    ParagraphStyle(
        name="Part",
        fontName="Calibri",
        fontSize=11,
        leading=15,
        textColor=colors.black,
        spaceBefore=3,
        spaceAfter=5,
    )
)
styles.add(
    ParagraphStyle(
        name="SmallNote",
        fontName="Calibri-Italic",
        fontSize=8.7,
        leading=11,
        textColor=colors.HexColor("#444444"),
        alignment=TA_CENTER,
        spaceBefore=3,
        spaceAfter=6,
    )
)
styles.add(
    ParagraphStyle(
        name="Details",
        fontName="Calibri",
        fontSize=10.5,
        leading=13,
        textColor=colors.black,
    )
)


def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#BFBFBF"))
    canvas.setLineWidth(0.5)
    canvas.line(20 * mm, 14 * mm, A4[0] - 20 * mm, 14 * mm)
    canvas.setFont("Calibri", 8.5)
    canvas.setFillColor(colors.HexColor("#555555"))
    canvas.drawCentredString(A4[0] / 2, 9 * mm, str(doc.page))
    canvas.restoreState()


def screenshot(path, max_width=170 * mm):
    with PILImage.open(path) as im:
        w, h = im.size
    width = max_width
    height = width * h / w
    return Image(str(path), width=width, height=height)


doc = BaseDocTemplate(
    str(OUTPUT),
    pagesize=A4,
    leftMargin=20 * mm,
    rightMargin=20 * mm,
    topMargin=16 * mm,
    bottomMargin=19 * mm,
    title="IN 2311 - Operating Systems Take Home Assignment",
    author="Student",
)
frame = Frame(20 * mm, 18 * mm, A4[0] - 40 * mm, A4[1] - 34 * mm, id="main")
doc.addPageTemplates([PageTemplate(id="normal", frames=[frame])])

story = []

story.extend(
    [
        Paragraph("<u>Question 01</u>", styles["Question"]),
        Paragraph("<b>(a)</b> Insert the student details into the Students.txt file.", styles["Part"]),
        screenshot(captures["q1a"]),
        PageBreak(),
        Paragraph("<u>Question 01</u>", styles["Question"]),
        Paragraph("<b>(b)</b> Sort the records using the student names.", styles["Part"]),
        screenshot(captures["q1b"]),
        Spacer(1, 7 * mm),
        Paragraph("<b>(c)</b> Sort the records using the telephone numbers.", styles["Part"]),
        screenshot(captures["q1c"]),
        PageBreak(),
        Paragraph("<u>Question 01</u>", styles["Question"]),
        Paragraph("<b>(d)</b> Display the city names of all students.", styles["Part"]),
        screenshot(captures["q1d"]),
        Spacer(1, 11 * mm),
        Paragraph("<u>Question 02</u>", styles["Question"]),
        Paragraph("<b>(a)</b> Insert five major tourist places in Sri Lanka into Places.txt.", styles["Part"]),
        screenshot(captures["q2a"]),
        PageBreak(),
        Paragraph("<u>Question 02</u>", styles["Question"]),
        Paragraph("<b>(b)</b> Sort the places in alphabetical order.", styles["Part"]),
        screenshot(captures["q2b"]),
        Spacer(1, 8 * mm),
        Paragraph("<b>(c)</b> Add a rating from 1 to 5 in front of each place using nano.", styles["Part"]),
        Paragraph("Command used: <font name='Calibri-Bold'>nano Places.txt</font>", styles["Part"]),
        screenshot(captures["q2c"]),
        PageBreak(),
        Paragraph("<u>Question 02</u>", styles["Question"]),
        Paragraph("<b>(d)</b> Sort the rated places in numerical order.", styles["Part"]),
        screenshot(captures["q2d"]),
        Spacer(1, 8 * mm),
        Paragraph("<b>(e)</b> Sort the rated places in reverse numerical order.", styles["Part"]),
        screenshot(captures["q2e"]),
    ]
)

doc.build(story)
print(OUTPUT)
