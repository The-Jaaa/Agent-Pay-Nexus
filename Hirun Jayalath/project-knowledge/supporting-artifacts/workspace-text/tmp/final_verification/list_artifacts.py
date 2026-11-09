from pathlib import Path
from zipfile import ZipFile

for path in [
    Path(r"C:\Users\USER\Downloads\UI wireframes.zip"),
    Path(r"C:\Users\USER\Downloads\video slides.zip"),
]:
    print("ZIP", path)
    with ZipFile(path) as zf:
        for info in zf.infolist():
            if not info.is_dir():
                print(info.filename, info.file_size)
