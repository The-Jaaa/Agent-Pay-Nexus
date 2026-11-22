from pathlib import Path
from PIL import Image, ImageDraw, ImageOps


RENDER_DIR = Path(r"C:\Users\USER\Documents\ChatGPT\proj\tmp\pdfs\requirement_analysis\rendered")
OUT_DIR = RENDER_DIR.parent / "montages"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    pages = sorted(RENDER_DIR.glob("page-*.png"))
    if not pages:
        raise SystemExit("No rendered pages found")

    thumb_w = 360
    thumb_h = 510
    columns = 3
    rows = 3
    per_sheet = columns * rows
    for sheet_no, start in enumerate(range(0, len(pages), per_sheet), 1):
        canvas = Image.new("RGB", (columns * thumb_w, rows * thumb_h), "#d8d8d8")
        draw = ImageDraw.Draw(canvas)
        for slot, path in enumerate(pages[start:start + per_sheet]):
            with Image.open(path) as source:
                image = source.convert("RGB")
                image.thumbnail((thumb_w - 22, thumb_h - 32), Image.Resampling.LANCZOS)
                image = ImageOps.expand(image, border=1, fill="black")
                x = (slot % columns) * thumb_w + (thumb_w - image.width) // 2
                y = (slot // columns) * thumb_h + 22
                canvas.paste(image, (x, y))
                draw.text((x, 4 + (slot // columns) * thumb_h), path.stem, fill="black")
        canvas.save(OUT_DIR / f"montage-{sheet_no:02d}.png")
    print(f"pages={len(pages)} montages={sheet_no}")


if __name__ == "__main__":
    main()
