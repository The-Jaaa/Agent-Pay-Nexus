from pathlib import Path
from zipfile import ZipFile
from PIL import Image, ImageStat
import io

docx = Path(r"C:\Users\USER\Downloads\AgentPay_Nexus_Interim_Report_UI_Updated.docx")
handoff = Path(r"C:\Users\USER\Documents\ChatGPT\proj\tmp\ui_report_update\handoff\AgentPay_Nexus_Presentation_Assets")

print("HANDOFF PNGS")
for p in sorted(handoff.rglob("*.png")):
    try:
        im = Image.open(p).convert("RGB")
        stat = ImageStat.Stat(im)
        diff = sum(abs(a-b) for a,b in zip(stat.mean, stat.mean[1:]+stat.mean[:1]))
        print(p.relative_to(handoff), im.size, tuple(round(x,1) for x in stat.mean), round(diff,1), p.stat().st_size)
    except Exception as e:
        print("ERR", p, e)

print("\nDOCX MEDIA")
with ZipFile(docx) as z:
    for name in sorted(n for n in z.namelist() if n.startswith("word/media/")):
        data = z.read(name)
        try:
            im = Image.open(io.BytesIO(data)).convert("RGB")
            stat = ImageStat.Stat(im)
            print(name, im.size, tuple(round(x,1) for x in stat.mean), len(data))
        except Exception:
            pass
