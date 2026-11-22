from __future__ import annotations

import asyncio
import json
import subprocess
import wave
from pathlib import Path

import edge_tts
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
FIGMA = ROOT / "tmp" / "viva_pack" / "figma"
WORK = ROOT / "tmp" / "agentpay_simple_walkthrough"
OUTPUT = ROOT / "output" / "video"
FFMPEG = ROOT / "tmp" / "video_tools" / "node_modules" / "ffmpeg-static" / "ffmpeg.exe"

WIDTH, HEIGHT, FPS = 1920, 1080, 12
VOICE = "en-US-AndrewNeural"

BG = "#07101C"
PANEL = "#101B2B"
PANEL_2 = "#162338"
TEXT = "#F8FAFC"
MUTED = "#A7B3C7"
ORANGE = "#FF7600"
BLUE = "#3B82F6"
GREEN = "#10B981"
AMBER = "#F59E0B"


def font(size, bold=False):
    choices = [
        Path("C:/Windows/Fonts/seguisb.ttf") if bold else Path("C:/Windows/Fonts/segoeui.ttf"),
        Path("C:/Windows/Fonts/arialbd.ttf") if bold else Path("C:/Windows/Fonts/arial.ttf"),
    ]
    for path in choices:
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


F_SMALL = font(22)
F_SMALL_B = font(22, True)
F_BODY = font(30)
F_BODY_B = font(30, True)
F_TITLE = font(48, True)
F_BIG = font(66, True)


SCREENS = [
    {
        "number": 1,
        "title": "Shopping & Checkout",
        "image": "01_shopper_shopping_checkout.png",
        "owner": "Jayalath J.H.P.H.K. · 244082X",
        "user": "Shopper",
        "from": "Figma prototype",
        "source_image": None,
        "click_box": None,
        "click": "Select F1 Shopper [START], then press Play",
        "does": "The shopper requests a product, compares choices, and prepares checkout.",
        "next": "Click Review & Pay in Secure Wallet",
        "result": "The checkout is sent to the Wallet. No money is charged yet.",
    },
    {
        "number": 2,
        "title": "Secure Wallet Review",
        "image": "02_shopper_wallet_review.png",
        "owner": "Seneviratne MVTP · 244195V",
        "user": "Wallet owner",
        "from": "Screen 01 · Shopping & Checkout",
        "source_image": "01_shopper_shopping_checkout.png",
        "click_box": (900, 510, 1240, 580),
        "click": "Review & Pay in Secure Wallet",
        "does": "The user checks the exact item, merchant, amount, expiry, and payment method.",
        "next": "Click Approve to continue, or Cancel to stop",
        "result": "Approve records the human decision and requests bank authorization.",
    },
    {
        "number": 3,
        "title": "Purchase Result",
        "image": "03_shopper_purchase_result.png",
        "owner": "Jayalath J.H.P.H.K. · 244082X",
        "user": "Shopper",
        "from": "Screen 02 · Secure Wallet Review",
        "source_image": "02_shopper_wallet_review.png",
        "click_box": (110, 845, 750, 925),
        "click": "Approve, then View payment result",
        "does": "The shopper sees the final status, transaction ID, receipt, and order ID.",
        "next": "Read the result or return to shopping",
        "result": "One successful authorization creates one debit, receipt, and order.",
    },
    {
        "number": 4,
        "title": "Activity & Intent",
        "image": "04_shopper_activity_intent.png",
        "owner": "Jayalath J.H.P.H.K. · 244082X",
        "user": "Shopper",
        "from": "Screen 01 · Shopping & Checkout",
        "source_image": "01_shopper_shopping_checkout.png",
        "click_box": (125, 225, 375, 275),
        "click": "Shopping activity — 4 steps",
        "does": "It summarizes catalogue search, stock check, price check, and Wallet handoff.",
        "next": "Open a current or previous shopping session",
        "result": "This is a progress summary, not the AI's private thinking.",
    },
    {
        "number": 5,
        "title": "Wallet Purchase Review",
        "image": "05_wallet_purchase_review.png",
        "owner": "Seneviratne MVTP · 244195V",
        "user": "Wallet owner",
        "from": "Screen 02 · Secure Wallet Review",
        "source_image": "02_shopper_wallet_review.png",
        "click_box": (5, 75, 60, 145),
        "click": "Orange Wallet icon, or start F2 Wallet",
        "does": "This is the Wallet module's independent starting screen for approval.",
        "next": "Approve, reject, or preview scenario B or D",
        "result": "B means terms changed. D means the checkout expired.",
    },
    {
        "number": 6,
        "title": "Settings & Payment Methods",
        "image": "06_wallet_settings_payment_methods.png",
        "owner": "Seneviratne MVTP · 244195V",
        "user": "Wallet owner",
        "from": "Screen 05 · Wallet Purchase Review",
        "source_image": "05_wallet_purchase_review.png",
        "click_box": (5, 140, 60, 215),
        "click": "Credit-card icon or Settings icon",
        "does": "It shows demo cards, available balance, daily limits, and approval rules.",
        "next": "Choose an eligible payment method",
        "result": "These are mock cards. No real card details are stored or charged.",
    },
    {
        "number": 7,
        "title": "Mandate Vault & Verifier",
        "image": "07_wallet_mandate_vault.png",
        "owner": "Seneviratne MVTP · 244195V",
        "user": "Authorized Wallet inspector",
        "from": "Screen 05 or Screen 06",
        "source_image": "06_wallet_settings_payment_methods.png",
        "click_box": (5, 215, 60, 290),
        "click": "File-check icon or Open mandate vault",
        "does": "It links checkout evidence, user approval, and the payment mandate.",
        "next": "Inspect a mandate or receipt",
        "result": "The view shows evidence status without exposing secret keys.",
    },
    {
        "number": 8,
        "title": "Inventory & Orders",
        "image": "08_merchant_inventory_orders.png",
        "owner": "Dahamsa WKMS · 244039A",
        "user": "Merchant operator",
        "from": "Demo Admin workspace",
        "source_image": "15_demo_admin_controls_scenarios.png",
        "click_box": (560, 0, 660, 55),
        "click": "Merchant, or start F3 Merchant",
        "does": "The merchant tracks stock, reservations, and order status.",
        "next": "Click Storefront to view the customer-facing catalogue",
        "result": "Reserved stock is temporary; paid and completed are different states.",
    },
    {
        "number": 9,
        "title": "Storefront & Checkout",
        "image": "09_merchant_storefront_checkout.png",
        "owner": "Dahamsa WKMS · 244039A",
        "user": "Shopper and Merchant",
        "from": "Screen 08 · Inventory & Orders",
        "source_image": "08_merchant_inventory_orders.png",
        "click_box": (5, 135, 60, 215),
        "click": "Storefront, or the Store or Cart icon",
        "does": "It shows products, prices, stock, cart total, and checkout expiry.",
        "next": "Create or review the merchant checkout",
        "result": "Merchant checkout evidence is an offer, not user consent.",
    },
    {
        "number": 10,
        "title": "Merchant Identity & Settings",
        "image": "10_merchant_identity_settings.png",
        "owner": "Dahamsa WKMS · 244039A",
        "user": "Merchant operator",
        "from": "Screen 08 or Screen 09",
        "source_image": "08_merchant_inventory_orders.png",
        "click_box": (5, 285, 60, 360),
        "click": "Tag icon in the Merchant sidebar",
        "does": "It shows the demo merchant identity and safe signing-key metadata.",
        "next": "Open Storefront or Inventory & Orders",
        "result": "Public identity data may be shown, but private keys must stay hidden.",
    },
    {
        "number": 11,
        "title": "Authorizations & Ledger",
        "image": "11_bank_authorizations_ledger.png",
        "owner": "Kamburawala K.K.D.S.V. · 244098C",
        "user": "Mock Bank operator",
        "from": "Demo Admin workspace",
        "source_image": "15_demo_admin_controls_scenarios.png",
        "click_box": (660, 0, 765, 55),
        "click": "Mock Bank, or start F4 Mock Bank",
        "does": "The bank checks evidence, balance, limit, expiry, signature, and duplicates.",
        "next": "Run an authorization or duplicate-request test",
        "result": "A repeated request returns the original result without a second debit.",
    },
    {
        "number": 12,
        "title": "Accounts & Receipts",
        "image": "12_bank_accounts_receipts.png",
        "owner": "Kamburawala K.K.D.S.V. · 244098C",
        "user": "Mock Bank operator",
        "from": "Screen 11 · Authorizations & Ledger",
        "source_image": "11_bank_authorizations_ledger.png",
        "click_box": (5, 135, 60, 215),
        "click": "Receipt icon in the Bank sidebar",
        "does": "It shows simulated balances, limits, transactions, and receipts.",
        "next": "Preview a demo receipt",
        "result": "The account and receipt data are demonstrations, not real banking data.",
    },
    {
        "number": 13,
        "title": "End-to-End Audit Trace",
        "image": "13_audit_end_to_end_trace.png",
        "owner": "Udeshika P S · 244211U",
        "user": "Auditor",
        "from": "Demo Admin workspace",
        "source_image": "15_demo_admin_controls_scenarios.png",
        "click_box": (755, 0, 895, 55),
        "click": "Audit Console, or start F5 Audit",
        "does": "The auditor follows the complete journey using one trace ID.",
        "next": "Select an event or View sample JSON",
        "result": "Audit records what happened across Shopping, Wallet, Bank, and Merchant.",
    },
    {
        "number": 14,
        "title": "Service Health & Rejections",
        "image": "14_audit_service_health_rejections.png",
        "owner": "Udeshika P S · 244211U",
        "user": "Auditor or operator",
        "from": "Screen 13 · End-to-End Audit Trace",
        "source_image": "13_audit_end_to_end_trace.png",
        "click_box": (5, 210, 70, 290),
        "click": "Shield-alert icon in the Audit sidebar",
        "does": "It explains service status and why requests were rejected.",
        "next": "Preview incident events",
        "result": "Typical reasons are expiry, invalid signature, or insufficient funds.",
    },
    {
        "number": 15,
        "title": "Demo Admin Controls & Scenarios",
        "image": "15_demo_admin_controls_scenarios.png",
        "owner": "Shared administration · All five members",
        "user": "Demo administrator",
        "from": "Figma prototype",
        "source_image": None,
        "click_box": None,
        "click": "Select F6 Demo Admin [START], then press Play",
        "does": "It prepares scenarios A to F and provides links to the five workspaces.",
        "next": "Select a scenario or open a workspace",
        "result": "These controls preview outcomes; the switcher is not real authorization.",
    },
]


def rounded(draw, box, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def wrap(draw, text, chosen_font, max_width):
    lines, current = [], ""
    for word in text.split():
        candidate = word if not current else f"{current} {word}"
        if draw.textbbox((0, 0), candidate, font=chosen_font)[2] <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def wrapped(draw, xy, text, chosen_font, color, max_width, max_lines=4, gap=8):
    x, y = xy
    line_height = draw.textbbox((0, 0), "Ag", font=chosen_font)[3] + gap
    for line in wrap(draw, text, chosen_font, max_width)[:max_lines]:
        draw.text((x, y), line, font=chosen_font, fill=color)
        y += line_height
    return y


def background():
    image = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(image)
    draw.ellipse((-300, -300, 650, 650), fill="#0D2440")
    draw.ellipse((1500, 760, 2200, 1460), fill="#1A1C32")
    return image


def header(draw, label, title, progress):
    draw.text((60, 32), "AGENTPAY", font=F_SMALL_B, fill=TEXT)
    draw.text((190, 32), "NEXUS", font=F_SMALL_B, fill=ORANGE)
    draw.text((60, 82), title, font=F_TITLE, fill=TEXT)
    draw.text((1710, 42), label, font=F_SMALL_B, fill=MUTED)
    draw.rounded_rectangle((60, 1035, 1860, 1052), radius=8, fill="#293850")
    draw.rounded_rectangle((60, 1035, 60 + int(1800 * progress), 1052), radius=8, fill=ORANGE)


def paste_contain(canvas, source, box, label=None):
    draw = ImageDraw.Draw(canvas)
    x0, y0, x1, y1 = box
    scale = min((x1 - x0) / source.width, (y1 - y0) / source.height)
    size = (int(source.width * scale), int(source.height * scale))
    resized = source.resize(size, Image.Resampling.LANCZOS)
    x = x0 + ((x1 - x0) - size[0]) // 2
    y = y0 + ((y1 - y0) - size[1]) // 2
    canvas.paste(resized, (x, y))
    draw.rounded_rectangle((x - 3, y - 3, x + size[0] + 3, y + size[1] + 3), radius=12, outline="#49617F", width=3)
    if label:
        rounded(draw, (x + 15, y + 15, x + 150, y + 52), 14, "#0B1524", "#49617F", 1)
        draw.text((x + 32, y + 21), label, font=F_SMALL, fill=MUTED)


def paste_screenshot(canvas, image_name, box):
    source = Image.open(FIGMA / image_name).convert("RGB")
    x0, y0, x1, y1 = box
    if source.height > 1120:
        midpoint = source.height // 2
        overlap = 45
        top = source.crop((0, 0, source.width, min(source.height, midpoint + overlap)))
        bottom = source.crop((0, max(0, midpoint - overlap), source.width, source.height))
        gap = 15
        middle = (x0 + x1) // 2
        paste_contain(canvas, top, (x0, y0, middle - gap, y1), "TOP")
        paste_contain(canvas, bottom, (middle + gap, y0, x1, y1), "BOTTOM")
    else:
        paste_contain(canvas, source, box)


def paste_click_demo(canvas, screen, box):
    draw = ImageDraw.Draw(canvas)
    x0, y0, x1, y1 = box
    source = Image.open(FIGMA / screen["source_image"]).convert("RGB")
    tx0, ty0, tx1, ty1 = screen["click_box"]
    crop_y = 0
    if source.height > 900:
        crop_height = min(800, source.height)
        center_y = (ty0 + ty1) // 2
        crop_y = max(0, min(source.height - crop_height, center_y - crop_height // 2))
        source = source.crop((0, crop_y, source.width, crop_y + crop_height))
        ty0 -= crop_y
        ty1 -= crop_y
    scale = min((x1 - x0) / source.width, (y1 - y0) / source.height)
    size = (int(source.width * scale), int(source.height * scale))
    resized = source.resize(size, Image.Resampling.LANCZOS)
    px = x0 + ((x1 - x0) - size[0]) // 2
    py = y0 + ((y1 - y0) - size[1]) // 2
    canvas.paste(resized, (px, py))
    draw.rounded_rectangle((px - 3, py - 3, px + size[0] + 3, py + size[1] + 3), radius=12, outline="#49617F", width=3)
    highlight = (
        px + int(tx0 * scale) - 8,
        py + int(ty0 * scale) - 8,
        px + int(tx1 * scale) + 8,
        py + int(ty1 * scale) + 8,
    )
    draw.rounded_rectangle(highlight, radius=12, outline=ORANGE, width=8)
    hx = min(highlight[2] + 12, x1 - 170)
    hy = max(y0 + 12, highlight[1] - 60)
    rounded(draw, (hx, hy, hx + 165, hy + 48), 15, ORANGE)
    draw.text((hx + 20, hy + 11), "CLICK HERE", font=F_SMALL_B, fill="#111827")
    cursor_x = min(x1 - 35, highlight[2] + 25)
    cursor_y = min(y1 - 35, highlight[3] + 25)
    draw.polygon(
        [(cursor_x, cursor_y), (cursor_x + 4, cursor_y + 34), (cursor_x + 13, cursor_y + 24), (cursor_x + 25, cursor_y + 42),
         (cursor_x + 34, cursor_y + 36), (cursor_x + 22, cursor_y + 18), (cursor_x + 35, cursor_y + 16)],
        fill=TEXT,
        outline="#111827",
    )


def route_slide(screen, index, total):
    canvas = background()
    draw = ImageDraw.Draw(canvas)
    header(draw, f"SCREEN {screen['number']:02d}", "How do we open this screen?", (index + 1) / total)
    if screen["source_image"]:
        rounded(draw, (45, 155, 1335, 935), 26, PANEL, "#2B3C55", 3)
        paste_click_demo(canvas, screen, (70, 180, 1310, 910))
        rounded(draw, (1360, 155, 1875, 935), 26, PANEL, "#2B3C55", 3)
        draw.text((1390, 195), "1 · YOU ARE HERE", font=F_SMALL_B, fill=BLUE)
        wrapped(draw, (1390, 235), screen["from"], F_BODY_B, TEXT, 440, 3)
        draw.text((1390, 375), "2 · CLICK", font=F_SMALL_B, fill=ORANGE)
        wrapped(draw, (1390, 415), screen["click"], F_BODY_B, TEXT, 440, 5)
        draw.text((1390, 625), "3 · SCREEN OPENS", font=F_SMALL_B, fill=GREEN)
        wrapped(draw, (1390, 665), f"Screen {screen['number']:02d}\n{screen['title']}", F_BODY_B, TEXT, 440, 4)
    else:
        rounded(draw, (170, 220, 1750, 805), 32, PANEL_2, ORANGE, 4)
        draw.text((245, 275), "IN FIGMA", font=F_SMALL_B, fill=BLUE)
        wrapped(draw, (245, 330), screen["click"], F_BIG, TEXT, 940, 4, 14)
        rounded(draw, (1300, 350, 1635, 650), 28, "#2A1B0D", ORANGE, 4)
        draw.polygon([(1410, 420), (1410, 580), (1545, 500)], fill=ORANGE)
        draw.text((1375, 690), "PLAY BUTTON", font=F_BODY_B, fill=ORANGE)
    return canvas


def detail_slide(screen, index, total):
    canvas = background()
    draw = ImageDraw.Draw(canvas)
    header(draw, f"SCREEN {screen['number']:02d}", screen["title"], (index + 1) / total)
    rounded(draw, (45, 155, 1310, 935), 26, PANEL, "#2B3C55", 3)
    paste_screenshot(canvas, screen["image"], (70, 180, 1285, 910))
    rounded(draw, (1340, 155, 1875, 935), 26, PANEL, "#2B3C55", 3)
    draw.text((1370, 190), "WHO USES IT?", font=F_SMALL_B, fill=MUTED)
    wrapped(draw, (1370, 225), screen["user"], F_BODY_B, TEXT, 455, 2)
    draw.text((1370, 310), "ASSIGNED STUDENT", font=F_SMALL_B, fill=MUTED)
    wrapped(draw, (1370, 345), screen["owner"], F_BODY_B, BLUE, 455, 3)
    draw.text((1370, 455), "WHAT HAPPENS HERE?", font=F_SMALL_B, fill=MUTED)
    wrapped(draw, (1370, 495), screen["does"], F_BODY, TEXT, 455, 4)
    rounded(draw, (1365, 665, 1850, 785), 20, "#2A1B0D", ORANGE, 2)
    draw.text((1390, 686), "NEXT CLICK", font=F_SMALL_B, fill=ORANGE)
    wrapped(draw, (1390, 722), screen["next"], F_SMALL_B, TEXT, 430, 3, 6)
    rounded(draw, (1365, 815, 1850, 910), 20, "#10291F", GREEN, 2)
    wrapped(draw, (1390, 838), screen["result"], F_SMALL, TEXT, 430, 3, 5)
    return canvas


def title_slide(index, total):
    canvas = background()
    draw = ImageDraw.Draw(canvas)
    header(draw, "BEGINNER GUIDE", "AgentPay Nexus · Simple UI Walkthrough", (index + 1) / total)
    draw.text((85, 250), "One screen at a time.", font=F_BIG, fill=TEXT)
    draw.text((85, 345), "One click at a time.", font=F_BIG, fill=ORANGE)
    draw.text((85, 470), "For every screen, learn only four things:", font=F_BODY_B, fill=MUTED)
    items = ["Where it comes from", "What to click", "Who owns it", "What happens next"]
    for i, item in enumerate(items):
        x = 85 + (i % 2) * 900
        y = 555 + (i // 2) * 145
        rounded(draw, (x, y, x + 800, y + 105), 20, PANEL_2, BLUE if i % 2 == 0 else ORANGE, 3)
        draw.text((x + 30, y + 32), item, font=F_BODY_B, fill=TEXT)
    return canvas


def summary_slide(index, total):
    canvas = background()
    draw = ImageDraw.Draw(canvas)
    header(draw, "FINAL SUMMARY", "Remember the five-part story", (index + 1) / total)
    parts = [
        ("SHOPPING AGENT", "Prepares checkout", "Jayalath", BLUE),
        ("MERCHANT", "Checks price and stock", "Dahamsa", AMBER),
        ("SECURE WALLET", "Asks the human", "Seneviratne", ORANGE),
        ("MOCK BANK", "Authorizes payment", "Kamburawala", GREEN),
        ("AUDIT", "Records evidence", "Udeshika", BLUE),
    ]
    x = 55
    for name, action, owner, color in parts:
        rounded(draw, (x, 260, x + 340, 600), 24, PANEL_2, color, 3)
        draw.text((x + 25, 292), name, font=F_SMALL_B, fill=color)
        wrapped(draw, (x + 25, 365), action, F_BODY_B, TEXT, 285, 3)
        draw.text((x + 25, 525), owner, font=F_SMALL, fill=MUTED)
        x += 375
    rounded(draw, (185, 720, 1735, 850), 24, "#2A1B0D", ORANGE, 3)
    draw.text((235, 748), "THE MAIN SAFETY RULE", font=F_SMALL_B, fill=ORANGE)
    draw.text((235, 792), "The agent prepares. The human approves in the Secure Wallet.", font=F_BODY_B, fill=TEXT)
    return canvas


def make_scenes():
    scenes = [
        {
            "image": lambda index, total: title_slide(index, total),
            "narration": (
                "This is the simple AgentPay Nexus walkthrough. For every screen, we will show where it comes from, "
                "the exact button or icon to click, the assigned student, and what happens next."
            ),
            "subtitle": "Learn each screen using: FROM → CLICK → SCREEN OPENS.",
        }
    ]
    for screen in SCREENS:
        route_text = (
            f"Screen {screen['number']}. To open {screen['title']}, begin from {screen['from']}. "
            f"Click {screen['click']}. Then {screen['title']} opens."
        )
        detail_text = (
            f"This screen is used by the {screen['user']} and is assigned to {screen['owner']}. "
            f"{screen['does']} The next action is: {screen['next']}. {screen['result']}"
        )
        scenes.append({
            "image": lambda index, total, data=screen: route_slide(data, index, total),
            "narration": route_text,
            "subtitle": f"{screen['from']} → {screen['click']} → {screen['title']}",
        })
        scenes.append({
            "image": lambda index, total, data=screen: detail_slide(data, index, total),
            "narration": detail_text,
            "subtitle": f"Owner: {screen['owner']} · Next: {screen['next']}",
        })
    scenes.append({
        "image": lambda index, total: summary_slide(index, total),
        "narration": (
            "Remember the complete story. The Shopping Agent prepares the checkout. The Merchant checks price and stock. "
            "The Secure Wallet asks the human. The Mock Bank authorizes the simulated payment. Audit records the evidence. "
            "The most important safety rule is that the agent cannot approve payment for the user."
        ),
        "subtitle": "Agent prepares · Merchant checks · Wallet asks · Bank authorizes · Audit records",
    })
    return scenes


SCENES = make_scenes()


async def synthesize_one(index, text):
    target = WORK / "tts" / f"{index:02d}.mp3"
    if target.exists() and target.stat().st_size > 1024:
        return
    temporary = target.with_suffix(".partial.mp3")
    for attempt in range(5):
        try:
            if temporary.exists():
                temporary.unlink()
            await edge_tts.Communicate(text, VOICE, rate="-7%").save(str(temporary))
            temporary.replace(target)
            return
        except Exception:
            if temporary.exists():
                temporary.unlink()
            if attempt == 4:
                raise
            await asyncio.sleep(2 ** attempt)


async def synthesize_all():
    (WORK / "tts").mkdir(parents=True, exist_ok=True)
    for index, scene in enumerate(SCENES):
        await synthesize_one(index, scene["narration"])


def to_wav(index):
    target = WORK / "audio" / f"{index:02d}.wav"
    target.parent.mkdir(parents=True, exist_ok=True)
    if not target.exists():
        subprocess.run(
            [str(FFMPEG), "-y", "-i", str(WORK / "tts" / f"{index:02d}.mp3"), "-ar", "24000", "-ac", "1", "-c:a", "pcm_s16le", str(target)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    return target


def wav_seconds(path):
    with wave.open(str(path), "rb") as stream:
        return stream.getnframes() / stream.getframerate()


def scene_audio(index):
    source = to_wav(index)
    target = WORK / "audio" / f"scene_{index:02d}.wav"
    if not target.exists():
        with wave.open(str(source), "rb") as input_audio:
            params = input_audio.getparams()
            silence = b"\x00" * params.sampwidth
            with wave.open(str(target), "wb") as output_audio:
                output_audio.setparams(params)
                output_audio.writeframes(silence * int(params.framerate * 0.35))
                output_audio.writeframes(input_audio.readframes(input_audio.getnframes()))
                output_audio.writeframes(silence * int(params.framerate * 0.75))
    return target


def combine_audio(paths):
    target = WORK / "full_audio.wav"
    with wave.open(str(paths[0]), "rb") as first:
        params = first.getparams()
    with wave.open(str(target), "wb") as output_audio:
        output_audio.setparams(params)
        for path in paths:
            with wave.open(str(path), "rb") as input_audio:
                output_audio.writeframes(input_audio.readframes(input_audio.getnframes()))
    return target


def srt_time(seconds):
    millis = int(round(seconds * 1000))
    hours, millis = divmod(millis, 3_600_000)
    minutes, millis = divmod(millis, 60_000)
    secs, millis = divmod(millis, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def write_srt(durations):
    blocks, current = [], 0.0
    for index, (scene, duration) in enumerate(zip(SCENES, durations), start=1):
        blocks.append(f"{index}\n{srt_time(current + 0.2)} --> {srt_time(current + duration - 0.2)}\n{scene['subtitle']}\n")
        current += duration
    target = OUTPUT / "AgentPay_Nexus_Simple_Click_by_Click_Walkthrough.srt"
    target.write_text("\n".join(blocks), encoding="utf-8-sig")
    return target


def render_video(audio_paths, durations):
    slides = WORK / "slides"
    segments = WORK / "segments"
    slides.mkdir(parents=True, exist_ok=True)
    segments.mkdir(parents=True, exist_ok=True)
    manifest_lines = []
    for index, (scene, audio_path, duration) in enumerate(zip(SCENES, audio_paths, durations)):
        slide = slides / f"slide_{index:02d}.png"
        scene["image"](index, len(SCENES)).save(slide)
        segment = segments / f"segment_{index:02d}.mp4"
        subprocess.run(
            [
                str(FFMPEG), "-y", "-loop", "1", "-framerate", str(FPS), "-i", str(slide),
                "-i", str(audio_path), "-t", f"{duration:.3f}", "-c:v", "libx264", "-preset", "ultrafast",
                "-tune", "stillimage", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS),
                "-c:a", "aac", "-b:a", "144k", "-shortest", str(segment),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        manifest_lines.append(f"file '{segment.as_posix()}'")
        print(f"Rendered {index + 1}/{len(SCENES)}")
    manifest = WORK / "segments.ffconcat"
    manifest.write_text("ffconcat version 1.0\n" + "\n".join(manifest_lines) + "\n", encoding="utf-8")
    final = OUTPUT / "AgentPay_Nexus_Simple_Click_by_Click_Walkthrough.mp4"
    subprocess.run(
        [str(FFMPEG), "-y", "-f", "concat", "-safe", "0", "-i", str(manifest), "-c", "copy", "-movflags", "+faststart", str(final)],
        check=True,
    )
    return final, slides / "slide_00.png"


def main():
    for screen in SCREENS:
        if not (FIGMA / screen["image"]).exists():
            raise FileNotFoundError(FIGMA / screen["image"])
    WORK.mkdir(parents=True, exist_ok=True)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    asyncio.run(synthesize_all())
    audio_paths = [scene_audio(index) for index in range(len(SCENES))]
    durations = [wav_seconds(path) for path in audio_paths]
    subtitles = write_srt(durations)
    final, thumbnail_source = render_video(audio_paths, durations)
    thumbnail = OUTPUT / "AgentPay_Nexus_Simple_Click_by_Click_Thumbnail.png"
    Image.open(thumbnail_source).save(thumbnail)
    metadata = {
        "video": str(final),
        "subtitles": str(subtitles),
        "thumbnail": str(thumbnail),
        "resolution": f"{WIDTH}x{HEIGHT}",
        "duration_seconds": round(sum(durations), 2),
        "screen_count": 15,
        "scene_count": len(SCENES),
        "format": "Each screen has a route slide followed by a simple explanation slide",
        "language": "English only",
    }
    metadata_path = OUTPUT / "AgentPay_Nexus_Simple_Click_by_Click_metadata.json"
    metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(json.dumps(metadata, indent=2))


if __name__ == "__main__":
    main()
