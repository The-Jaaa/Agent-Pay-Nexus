from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from PIL import Image, ImageOps
import io
import shutil

input_docx = Path(r"C:\Users\USER\Downloads\AgentPay_Nexus_Interim_Report_UI_Updated.docx")
output_docx = Path(r"C:\Users\USER\Downloads\AgentPay_Nexus_Interim_Report_UI_Colour.docx")
output_copy = Path(r"C:\Users\USER\Documents\ChatGPT\proj\output\AgentPay_Nexus_Interim_Report_UI_Updated\AgentPay_Nexus_Interim_Report_UI_Colour.docx")
assets = Path(r"C:\Users\USER\Documents\ChatGPT\proj\tmp\ui_report_update\handoff\AgentPay_Nexus_Presentation_Assets")

screens = {
    "D1": assets / r"01_Recommended_Slide_Images\01_Shopping_Agent.png",
    "D2": assets / r"02_Appendix_Images\08_Shopper_Activity.png",
    "D3": assets / r"02_Appendix_Images\09_Merchant_Storefront.png",
    "D4": assets / r"01_Recommended_Slide_Images\03_Merchant_Inventory_Orders.png",
    "D5": assets / r"01_Recommended_Slide_Images\02_Secure_Wallet_Consent.png",
    "D6": assets / r"02_Appendix_Images\07_Wallet_Mandate_Vault.png",
    "D7": assets / r"02_Appendix_Images\10_Bank_Accounts_Receipts.png",
    "D8": assets / r"01_Recommended_Slide_Images\04_Mock_Bank_Authorization.png",
    "D9": assets / r"01_Recommended_Slide_Images\05_End_To_End_Audit.png",
    "D10": assets / r"02_Appendix_Images\11_Audit_Health_Rejections.png",
    "D11": assets / r"01_Recommended_Slide_Images\06_Demo_Admin_Controls.png",
}

# Existing media targets for each Appendix D figure: full screenshot, enlarged detail.
targets = {
    "D1": ("image25.png", "image21.png", (0.50, 0.47)),
    "D2": ("image28.png", "image22.png", (0.53, 0.44)),
    "D3": ("image13.png", "image14.png", (0.56, 0.38)),
    "D4": ("image18.png", "image12.png", (0.61, 0.38)),
    "D5": ("image27.png", "image9.png", (0.62, 0.36)),
    "D6": ("image6.png", "image1.png", (0.53, 0.36)),
    "D7": ("image8.png", "image2.png", (0.52, 0.39)),
    "D8": ("image26.png", "image4.png", (0.49, 0.32)),
    "D9": ("image7.png", "image3.png", (0.55, 0.42)),
    "D10": ("image15.png", "image11.png", (0.53, 0.34)),
    "D11": ("image5.png", "image10.png", (0.54, 0.22)),
}

def contain_on_dark(image, size):
    image = image.convert("RGB")
    fitted = ImageOps.contain(image, size, Image.Resampling.LANCZOS)
    # Match the dark application shell so any padding blends into the screenshot.
    bg = image.resize((1, 1), Image.Resampling.BOX).getpixel((0, 0))
    bg = tuple(max(0, min(35, int(v))) for v in bg)
    canvas = Image.new("RGB", size, bg)
    canvas.paste(fitted, ((size[0] - fitted.width) // 2, (size[1] - fitted.height) // 2))
    return canvas

def detail_crop(image, size, center):
    image = image.convert("RGB")
    target_aspect = size[0] / size[1]
    width, height = image.size
    if width / height > target_aspect:
        crop_h = height * 0.55
        crop_w = crop_h * target_aspect
    else:
        crop_w = width * 0.92
        crop_h = crop_w / target_aspect
    cx, cy = center[0] * width, center[1] * height
    left = max(0, min(width - crop_w, cx - crop_w / 2))
    top = max(0, min(height - crop_h, cy - crop_h / 2))
    box = (round(left), round(top), round(left + crop_w), round(top + crop_h))
    return image.crop(box).resize(size, Image.Resampling.LANCZOS)

with ZipFile(input_docx, "r") as zin:
    original = {info.filename: (info, zin.read(info.filename)) for info in zin.infolist()}

replacements = {}
for key, (main_name, detail_name, center) in targets.items():
    source = Image.open(screens[key]).convert("RGB")
    for name, mode in ((main_name, "main"), (detail_name, "detail")):
        zip_name = f"word/media/{name}"
        current = Image.open(io.BytesIO(original[zip_name][1]))
        size = current.size
        updated = contain_on_dark(source, size) if mode == "main" else detail_crop(source, size, center)
        buf = io.BytesIO()
        updated.save(buf, "PNG", optimize=True)
        replacements[zip_name] = buf.getvalue()

with ZipFile(output_docx, "w", ZIP_DEFLATED) as zout:
    for name, (info, data) in original.items():
        zout.writestr(info, replacements.get(name, data))

output_copy.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(output_docx, output_copy)
print(output_docx)
print(output_docx.stat().st_size)
print("replaced", len(replacements), "media files")
