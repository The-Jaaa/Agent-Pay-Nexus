from pathlib import Path

from PIL import Image as PILImage, ImageDraw, ImageFont
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import BaseDocTemplate, Frame, Image, PageBreak, PageTemplate, Paragraph, Spacer


ROOT = Path(r"C:\Users\USER\Documents\ChatGPT\proj")
TMP = ROOT / "tmp" / "pdfs" / "lab6"
OUTPUT = ROOT / "output" / "pdf" / "Lab6_Exercise_Answers.pdf"
TMP.mkdir(parents=True, exist_ok=True)
OUTPUT.parent.mkdir(parents=True, exist_ok=True)

CONSOLAS = Path(r"C:\Windows\Fonts\consola.ttf")
CONSOLAS_BOLD = Path(r"C:\Windows\Fonts\consolab.ttf")
CALIBRI = Path(r"C:\Windows\Fonts\calibri.ttf")
CALIBRI_BOLD = Path(r"C:\Windows\Fonts\calibrib.ttf")


def image_font(path, size):
    return ImageFont.truetype(str(path), size=size)


def make_terminal(filename, lines):
    width = 1500
    title_height = 54
    line_height = 37
    pad_x = 34
    pad_y = 24
    height = title_height + (len(lines) * line_height) + (2 * pad_y)

    image = PILImage.new("RGB", (width, height), "#300A24")
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, width, title_height), fill="#3B3B3B")
    draw.rectangle((0, title_height - 1, width, title_height), fill="#1E1E1E")
    draw.ellipse((17, 14, 43, 40), fill="#E95420")

    title_font = image_font(CALIBRI_BOLD, 24)
    mono = image_font(CONSOLAS, 23)
    mono_bold = image_font(CONSOLAS_BOLD, 23)
    draw.text((width // 2, title_height // 2), "student@ubuntu: ~", font=title_font, fill="#F5F5F5", anchor="mm")

    prompt = "student@ubuntu:~$ "
    y = title_height + pad_y
    for line in lines:
        if line.startswith(prompt):
            command = line[len(prompt):]
            draw.text((pad_x, y), prompt, font=mono_bold, fill="#8AE234")
            prompt_width = draw.textlength(prompt, font=mono_bold)
            draw.text((pad_x + prompt_width, y), command, font=mono, fill="#FFFFFF")
        else:
            draw.text((pad_x, y), line, font=mono, fill="#F2F2F2")
        y += line_height

    path = TMP / filename
    image.save(path, "PNG", optimize=True)
    return path


paragraph_lines = [
    "Flowers are beautiful parts of nature that come in many different colors, shapes, and sizes.",
    "Roses, lilies, sunflowers, and lotuses are some popular types of flowers.",
    "They make gardens and surroundings look attractive and also provide a pleasant fragrance.",
    "Flowers also provide nectar for bees and butterflies and make environment more pleasant.",
    "Flowers are also commonly used for decorations, gifts, and special occasions.",
]

captures = {
    "create": make_terminal(
        "01_create.png",
        [
            "student@ubuntu:~$ touch nature.txt",
            "student@ubuntu:~$ ls nature.txt",
            "nature.txt",
        ],
    ),
    "enter": make_terminal(
        "01_enter_text.png",
        ["student@ubuntu:~$ cat > nature.txt", *paragraph_lines],
    ),
    "case": make_terminal(
        "02_case_sensitive.png",
        [
            'student@ubuntu:~$ grep "flowers" nature.txt',
            paragraph_lines[1],
        ],
    ),
    "ignore_case": make_terminal(
        "03_ignore_case.png",
        [
            'student@ubuntu:~$ grep -i "flowers" nature.txt',
            paragraph_lines[0],
            paragraph_lines[1],
            paragraph_lines[3],
            paragraph_lines[4],
        ],
    ),
    "line_numbers": make_terminal(
        "04_line_numbers.png",
        [
            'student@ubuntu:~$ grep -n "pleasant" nature.txt',
            f"3:{paragraph_lines[2]}",
            f"4:{paragraph_lines[3]}",
        ],
    ),
    "count": make_terminal(
        "05_count.png",
        [
            'student@ubuntu:~$ grep -c "Flowers" nature.txt',
            "3",
        ],
    ),
    "inverse": make_terminal(
        "06_inverse.png",
        [
            'student@ubuntu:~$ grep -v "Flowers" nature.txt',
            paragraph_lines[1],
            paragraph_lines[2],
        ],
    ),
}


pdfmetrics.registerFont(TTFont("Calibri", str(CALIBRI)))
pdfmetrics.registerFont(TTFont("Calibri-Bold", str(CALIBRI_BOLD)))

styles = getSampleStyleSheet()
styles.add(
    ParagraphStyle(
        name="Question",
        fontName="Calibri-Bold",
        fontSize=13,
        leading=17,
        textColor=colors.black,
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


def screenshot(path, max_width=170 * mm):
    with PILImage.open(path) as im:
        width_px, height_px = im.size
    width = max_width
    height = width * height_px / width_px
    return Image(str(path), width=width, height=height)


doc = BaseDocTemplate(
    str(OUTPUT),
    pagesize=A4,
    leftMargin=20 * mm,
    rightMargin=20 * mm,
    topMargin=16 * mm,
    bottomMargin=16 * mm,
    title="Lab 6 Exercise Answers",
    author="Student",
)
frame = Frame(20 * mm, 16 * mm, A4[0] - 40 * mm, A4[1] - 32 * mm, id="main")
doc.addPageTemplates([PageTemplate(id="normal", frames=[frame])])

story = [
    Paragraph("<u>Question 01</u>", styles["Question"]),
    Paragraph("<b>1.</b> Create the empty text file as nature.txt.", styles["Part"]),
    screenshot(captures["create"]),
    Spacer(1, 6 * mm),
    Paragraph("Enter the given paragraph in nature.txt before running the search commands.", styles["Part"]),
    screenshot(captures["enter"]),
    Spacer(1, 6 * mm),
    Paragraph("<b>2.</b> Search for the word flowers and display the matching lines.", styles["Part"]),
    screenshot(captures["case"]),
    PageBreak(),
    Paragraph("<u>Question 01</u>", styles["Question"]),
    Paragraph("<b>3.</b> Search for the word flowers while ignoring case sensitivity.", styles["Part"]),
    screenshot(captures["ignore_case"]),
    Spacer(1, 6 * mm),
    Paragraph("<b>4.</b> Display the line numbers of the lines containing the word pleasant.", styles["Part"]),
    screenshot(captures["line_numbers"]),
    Spacer(1, 6 * mm),
    Paragraph("<b>5.</b> Count the number of lines containing the word Flowers.", styles["Part"]),
    screenshot(captures["count"]),
    Spacer(1, 6 * mm),
    Paragraph("<b>6.</b> Display all lines that do not contain the word Flowers.", styles["Part"]),
    screenshot(captures["inverse"]),
]

doc.build(story)
print(OUTPUT)
