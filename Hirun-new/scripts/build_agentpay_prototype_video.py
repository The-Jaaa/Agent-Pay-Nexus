from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import textwrap
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
FIGMA = ROOT / "tmp" / "viva_pack" / "figma"
WORK = ROOT / "tmp" / "agentpay_prototype_video"
OUTPUT = ROOT / "output" / "video"
FFMPEG = ROOT / "tmp" / "video_tools" / "node_modules" / "ffmpeg-static" / "ffmpeg.exe"
NARRATION_SCRIPT = ROOT / "scripts" / "generate_agentpay_narration.ps1"

WIDTH, HEIGHT = 1920, 1080
FPS = 15

BG = "#08111D"
BG_2 = "#0B1422"
CARD = "#111C2C"
CARD_2 = "#182538"
TEXT = "#F8FAFC"
MUTED = "#A7B2C4"
ORANGE = "#FF7300"
BLUE = "#3B82F6"
GREEN = "#10B981"
AMBER = "#F59E0B"
RED = "#EF4444"


def img(name: str, label: str, crop=None, click=None):
    return {
        "path": str(FIGMA / name),
        "label": label,
        "crop": crop,
        "click": click,
    }


SCENES = [
    {
        "title": "AgentPay Nexus Prototype Demo",
        "kind": "title",
        "narration": (
            "This video demonstrates the AgentPay Nexus Figma prototype. It is a simulated, "
            "agent-assisted shopping and payment experience. No real money is transferred."
        ),
    },
    {
        "title": "1. The shopper starts with a goal",
        "images": [img("01_shopper_shopping_checkout.png", "SHOPPER WORKSPACE")],
        "narration": (
            "The shopper asks the agent to find in-stock wireless noise-cancelling headphones "
            "under one hundred and fifty dollars. The agent compares options and prepares, but cannot approve, a checkout."
        ),
    },
    {
        "title": "2. Click: Review & Pay in Secure Wallet",
        "action": "CLICK → REVIEW & PAY IN SECURE WALLET",
        "images": [
            img(
                "01_shopper_shopping_checkout.png",
                "CHECKOUT SUMMARY",
                crop=[740, 20, 1275, 700],
                click=[1068, 545],
            )
        ],
        "narration": (
            "The selected Sony headset costs one hundred and twenty-eight dollars. Clicking Review and Pay in Secure Wallet "
            "moves the user away from the shopping agent and into the trusted approval surface."
        ),
    },
    {
        "title": "3. The Secure Wallet is the Trusted Surface",
        "images": [img("02_shopper_wallet_review.png", "SECURE WALLET REVIEW")],
        "narration": (
            "The Secure Wallet shows the merchant, product, exact amount, expiry, budget comparison, and security checks. "
            "This supports informed consent before any payment request is created."
        ),
    },
    {
        "title": "4. Click: Approve & Request Authorization",
        "action": "CLICK → APPROVE & REQUEST PAYMENT AUTHORIZATION",
        "images": [
            img(
                "05_wallet_purchase_review.png",
                "PAYMENT METHOD AND APPROVAL",
                crop=[60, 450, 780, 1020],
                click=[425, 883],
            )
        ],
        "narration": (
            "After selecting a payment method, the wallet owner clicks Approve and Request Payment Authorization. "
            "The prototype then represents a signed Checkout Mandate and Payment Mandate bound to these exact terms."
        ),
    },
    {
        "title": "5. The Mock Bank performs deterministic checks",
        "images": [
            img(
                "11_bank_authorizations_ledger.png",
                "AUTHORIZATION CHECKLIST",
                crop=[60, 150, 1250, 690],
            )
        ],
        "narration": (
            "The Mock Bank verifies the signature, checkout binding, available balance, spending limit, and idempotency key. "
            "It authorizes only when every deterministic check passes."
        ),
    },
    {
        "title": "6. The shopper receives a clear result",
        "images": [img("03_shopper_purchase_result.png", "SUCCESSFUL PURCHASE RESULT")],
        "narration": (
            "A successful authorization produces one simulated debit, one receipt, and one merchant order. "
            "The shopper receives a clear confirmation with transaction evidence."
        ),
    },
    {
        "title": "7. Audit connects the complete journey",
        "images": [
            img(
                "13_audit_end_to_end_trace.png",
                "END-TO-END TRACE",
                crop=[70, 150, 1375, 1180],
            )
        ],
        "narration": (
            "The Audit Console connects shopper, merchant, wallet, bank, and order events using one trace identifier. "
            "Selecting an event reveals authorized technical evidence."
        ),
    },
    {
        "title": "8. Shopper activity preserves the original intent",
        "images": [
            img(
                "04_shopper_activity_intent.png",
                "SHOPPING ACTIVITY AND INTENT",
                crop=[0, 0, 1280, 900],
            )
        ],
        "narration": (
            "The shopper activity view keeps the original request, budget, and status visible. "
            "This explains why the agent selected the product and supports traceability."
        ),
    },
    {
        "title": "9. Wallet settings and the Mandate Vault",
        "images": [
            img("06_wallet_settings_payment_methods.png", "PAYMENT METHODS", crop=[0, 0, 1280, 850]),
            img("07_wallet_mandate_vault.png", "MANDATE VAULT", crop=[0, 0, 1280, 930]),
        ],
        "narration": (
            "Wallet settings manage payment methods and spending limits. The Mandate Vault lets an authorized user "
            "inspect approvals, signatures, checkout bindings, and expiry."
        ),
    },
    {
        "title": "10. The Merchant prepares and signs checkout evidence",
        "images": [
            img("08_merchant_inventory_orders.png", "INVENTORY & ORDERS", crop=[0, 0, 1280, 880]),
            img("09_merchant_storefront_checkout.png", "STOREFRONT & CHECKOUT", crop=[0, 0, 1280, 880]),
            img("10_merchant_identity_settings.png", "IDENTITY & SETTINGS", crop=[0, 0, 1280, 850]),
        ],
        "narration": (
            "The merchant manages inventory and orders, prepares the storefront checkout, and maintains merchant identity. "
            "It signs checkout evidence before the wallet asks for consent."
        ),
    },
    {
        "title": "11. Mock accounts and digital receipts",
        "images": [img("12_bank_accounts_receipts.png", "MOCK BANK ACCOUNTS & RECEIPTS")],
        "narration": (
            "The second bank view shows mock accounts, balances, limits, and digital receipts. "
            "These are demonstration records, not connections to a real bank."
        ),
    },
    {
        "title": "12. Audit health and rejection evidence",
        "images": [
            img(
                "14_audit_service_health_rejections.png",
                "SERVICE HEALTH & REJECTIONS",
                crop=[0, 0, 1280, 1040],
            )
        ],
        "narration": (
            "The audit health view exposes service status and rejected security events. "
            "Ordinary shoppers do not see this technical evidence."
        ),
    },
    {
        "title": "13. Demo Admin: select a controlled scenario",
        "action": "CLICK A–F → PREVIEW EXPECTED OUTCOME",
        "images": [
            img(
                "15_demo_admin_controls_scenarios.png",
                "SCENARIO LIBRARY",
                crop=[80, 430, 1245, 1240],
                click=[715, 1165],
            )
        ],
        "narration": (
            "The Demo Admin screen provides scenarios A through F. Clicking a scenario previews its assumptions and expected result. "
            "In Figma, this does not mutate a backend."
        ),
    },
    {
        "title": "14. Failure-safe consent and financial checks",
        "images": [
            img(
                "15_demo_admin_controls_scenarios.png",
                "B · CHANGED CHECKOUT PRICE",
                crop=[100, 610, 540, 900],
                click=[275, 715],
            ),
            img(
                "15_demo_admin_controls_scenarios.png",
                "C · INSUFFICIENT FUNDS",
                crop=[100, 740, 540, 1030],
                click=[275, 815],
            ),
        ],
        "narration": (
            "Scenario B changes the price from one hundred and twenty-eight to one hundred and forty-five dollars. "
            "Old consent becomes invalid and fresh consent is required. Scenario C is declined when balance or limit is insufficient."
        ),
    },
    {
        "title": "15. Expiry and tamper protection",
        "images": [
            img(
                "15_demo_admin_controls_scenarios.png",
                "D · EXPIRED CHECKOUT",
                crop=[100, 840, 540, 1140],
                click=[275, 915],
            ),
            img(
                "15_demo_admin_controls_scenarios.png",
                "E · INVALID SIGNATURE",
                crop=[100, 940, 540, 1245],
                click=[275, 1015],
            ),
        ],
        "narration": (
            "Scenario D stops an expired checkout and releases the reservation. "
            "Scenario E rejects an invalid or tampered signature before any bank mutation."
        ),
    },
    {
        "title": "16. Click: Run duplicate-request test",
        "action": "CLICK → REPLAY THE SAME PAYMENT REQUEST",
        "images": [
            img(
                "11_bank_authorizations_ledger.png",
                "IDEMPOTENCY & REPLAY DEFENSE",
                crop=[660, 150, 1255, 620],
                click=[970, 510],
            )
        ],
        "narration": (
            "Scenario F repeats the same payment request. Idempotency returns the original result, creates no second ledger entry, "
            "and prevents a duplicate debit."
        ),
    },
    {
        "title": "17. The responsibility boundary",
        "kind": "flow",
        "narration": (
            "Remember the main responsibility split. The agent prepares. The merchant checks and signs. "
            "The wallet asks the human. The bank authorizes. Audit records the evidence."
        ),
    },
    {
        "title": "How to explain any screen in the VIVA",
        "kind": "outro",
        "narration": (
            "For the viva, explain who uses each screen, what they click, why the design is safe, what backend operation would follow, "
            "and what could go wrong. This Figma file is a prototype, not the implemented payment system."
        ),
    },
]


def font(path_name: str, size: int) -> ImageFont.FreeTypeFont:
    candidates = [
        Path("C:/Windows/Fonts") / path_name,
        Path("C:/Windows/Fonts/segoeui.ttf"),
    ]
    for candidate in candidates:
        if candidate.exists():
            return ImageFont.truetype(str(candidate), size)
    return ImageFont.load_default()


F_SMALL = font("segoeui.ttf", 22)
F_LABEL = font("seguisb.ttf", 23)
F_BODY = font("segoeui.ttf", 31)
F_TITLE = font("seguisb.ttf", 44)
F_BIG = font("seguisb.ttf", 72)
F_HUGE = font("seguisb.ttf", 88)


def rounded(draw: ImageDraw.ImageDraw, box, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def wrap_pixels(draw, text: str, font_obj, max_width: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = word if not current else f"{current} {word}"
        if draw.textbbox((0, 0), candidate, font=font_obj)[2] <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_caption(draw, narration: str):
    rounded(draw, (60, 835, 1860, 1030), 24, "#0D1828", "#24334A", 2)
    draw.rectangle((60, 835, 72, 1030), fill=ORANGE)
    draw.text((98, 858), "ENGLISH SUBTITLES", fill=ORANGE, font=F_LABEL)
    lines = wrap_pixels(draw, narration, F_BODY, 1680)
    y = 905
    for line in lines[:3]:
        draw.text((98, y), line, fill=TEXT, font=F_BODY)
        y += 39


def base_canvas(scene_index: int, title: str, progress: float) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    canvas = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(canvas)
    for y in range(0, HEIGHT, 6):
        ratio = y / HEIGHT
        c1 = (8, 17, 29)
        c2 = (12, 24, 40)
        color = tuple(int(a + (b - a) * ratio) for a, b in zip(c1, c2))
        draw.rectangle((0, y, WIDTH, y + 6), fill=color)
    draw.ellipse((-180, -240, 650, 590), fill="#10223A")
    draw.ellipse((1430, 620, 2180, 1370), fill="#151E30")
    draw.text((62, 28), "AGENTPAY", fill=TEXT, font=F_LABEL)
    draw.text((190, 28), "NEXUS", fill=ORANGE, font=F_LABEL)
    draw.text((62, 66), title, fill=TEXT, font=F_TITLE)
    draw.text((1760, 34), f"{scene_index + 1:02d} / {len(SCENES):02d}", fill=MUTED, font=F_SMALL)
    draw.rounded_rectangle((60, 1050, 1860, 1062), radius=6, fill="#26364D")
    draw.rounded_rectangle((60, 1050, int(60 + 1800 * progress), 1062), radius=6, fill=ORANGE)
    return canvas, draw


def image_panel(canvas: Image.Image, draw: ImageDraw.ImageDraw, spec: dict, area, local_t: float):
    x0, y0, x1, y1 = area
    rounded(draw, area, 24, CARD, "#2B3C55", 2)
    label_h = 46
    draw.text((x0 + 22, y0 + 11), spec["label"], fill=ORANGE, font=F_LABEL)
    inner = (x0 + 15, y0 + label_h + 10, x1 - 15, y1 - 15)
    source = Image.open(spec["path"]).convert("RGB")
    crop = spec.get("crop") or [0, 0, source.width, source.height]
    crop_img = source.crop(tuple(crop))
    iw, ih = inner[2] - inner[0], inner[3] - inner[1]
    scale = min(iw / crop_img.width, ih / crop_img.height)
    sw, sh = max(1, int(crop_img.width * scale)), max(1, int(crop_img.height * scale))
    resized = crop_img.resize((sw, sh), Image.Resampling.LANCZOS)
    px = inner[0] + (iw - sw) // 2
    py = inner[1] + (ih - sh) // 2
    canvas.paste(resized, (px, py))
    draw.rounded_rectangle((px - 2, py - 2, px + sw + 2, py + sh + 2), radius=10, outline="#405270", width=2)

    click = spec.get("click")
    if click:
        cx = px + (click[0] - crop[0]) * scale
        cy = py + (click[1] - crop[1]) * scale
        if local_t < 0.64:
            cursor_t = 0.0
        else:
            cursor_t = min(1.0, (local_t - 0.64) / 0.20)
        start_x, start_y = px + sw * 0.82, py + sh * 0.88
        cursor_x = start_x + (cx - start_x) * cursor_t
        cursor_y = start_y + (cy - start_y) * cursor_t
        shadow = [(cursor_x + 4, cursor_y + 5), (cursor_x + 4, cursor_y + 36), (cursor_x + 14, cursor_y + 28), (cursor_x + 23, cursor_y + 46), (cursor_x + 32, cursor_y + 41), (cursor_x + 23, cursor_y + 23), (cursor_x + 37, cursor_y + 20)]
        pointer = [(cursor_x, cursor_y), (cursor_x, cursor_y + 31), (cursor_x + 10, cursor_y + 23), (cursor_x + 19, cursor_y + 41), (cursor_x + 28, cursor_y + 36), (cursor_x + 19, cursor_y + 18), (cursor_x + 33, cursor_y + 15)]
        draw.polygon(shadow, fill="#000000")
        draw.polygon(pointer, fill="#FFFFFF", outline="#0B0F19")
        if local_t >= 0.82:
            pulse = (local_t - 0.82) / 0.18
            radius = 24 + 42 * pulse
            alpha = int(255 * (1 - pulse))
            overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
            od = ImageDraw.Draw(overlay)
            od.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), outline=(255, 115, 0, alpha), width=8)
            canvas.paste(overlay, (0, 0), overlay)


def draw_title_card(canvas, draw):
    draw.text((90, 185), "A guided walkthrough of", fill=MUTED, font=F_TITLE)
    draw.text((90, 245), "how the prototype works", fill=TEXT, font=F_HUGE)
    draw.text((90, 360), "Main success flow • button outcomes • security boundaries • failure scenarios", fill="#C7D2E5", font=F_BODY)
    roles = [
        ("SHOPPER", BLUE),
        ("MERCHANT", AMBER),
        ("SECURE WALLET", ORANGE),
        ("MOCK BANK", GREEN),
        ("AUDIT", BLUE),
    ]
    x = 95
    for index, (label, color) in enumerate(roles):
        rounded(draw, (x, 500, x + 300, 610), 20, CARD_2, color, 3)
        draw.text((x + 30, 538), label, fill=TEXT, font=F_LABEL)
        if index < len(roles) - 1:
            draw.line((x + 300, 555, x + 340, 555), fill="#64748B", width=5)
            draw.polygon([(x + 340, 555), (x + 325, 545), (x + 325, 565)], fill="#64748B")
        x += 350
    rounded(draw, (95, 665, 1090, 760), 20, "#11271F", GREEN, 2)
    draw.text((130, 695), "SIMULATED DEMO — NO REAL MONEY OR REAL BANK", fill=GREEN, font=F_LABEL)


def draw_flow_card(canvas, draw):
    labels = [
        ("AGENT", "Prepares", BLUE),
        ("MERCHANT", "Checks & signs", AMBER),
        ("WALLET", "Asks the human", ORANGE),
        ("BANK", "Authorizes", GREEN),
        ("AUDIT", "Records evidence", BLUE),
    ]
    x = 75
    y = 330
    for idx, (name, verb, color) in enumerate(labels):
        rounded(draw, (x, y, x + 310, y + 190), 24, CARD_2, color, 4)
        draw.text((x + 28, y + 35), name, fill=color, font=F_TITLE)
        draw.text((x + 28, y + 112), verb, fill=TEXT, font=F_BODY)
        if idx < len(labels) - 1:
            draw.line((x + 310, y + 95, x + 360, y + 95), fill="#718198", width=6)
            draw.polygon([(x + 360, y + 95), (x + 340, y + 82), (x + 340, y + 108)], fill="#718198")
        x += 370
    draw.text((75, 610), "The shopping agent never approves payment.", fill=TEXT, font=F_BIG)
    draw.text((77, 705), "Human consent happens only inside the Secure Wallet.", fill=ORANGE, font=F_TITLE)


def draw_outro(canvas, draw):
    draw.text((95, 190), "Explain every screen using five questions", fill=TEXT, font=F_BIG)
    questions = [
        "1  Who uses it?",
        "2  What do they click?",
        "3  Why is it designed this way?",
        "4  What backend operation follows?",
        "5  What can go wrong?",
    ]
    for i, question in enumerate(questions):
        x = 100 + (i % 3) * 590
        y = 340 + (i // 3) * 150
        rounded(draw, (x, y, x + 540, y + 112), 22, CARD_2, "#344762", 2)
        draw.text((x + 28, y + 35), question, fill=TEXT, font=F_BODY)
    rounded(draw, (100, 675, 1810, 770), 20, "#301A0E", ORANGE, 2)
    draw.text((145, 707), "FIGMA = INTERACTIVE PROTOTYPE   •   REACT + FASTAPI = IMPLEMENTED MVP", fill=ORANGE, font=F_LABEL)


def render_scene(scene_index: int, local_t: float, overall_progress: float) -> Image.Image:
    scene = SCENES[scene_index]
    canvas, draw = base_canvas(scene_index, scene["title"], overall_progress)
    kind = scene.get("kind")
    if kind == "title":
        draw_title_card(canvas, draw)
    elif kind == "flow":
        draw_flow_card(canvas, draw)
    elif kind == "outro":
        draw_outro(canvas, draw)
    else:
        images = scene.get("images", [])
        count = len(images)
        if count == 1:
            areas = [(60, 125, 1860, 810)]
        elif count == 2:
            areas = [(60, 125, 945, 810), (975, 125, 1860, 810)]
        else:
            areas = [(45, 125, 635, 810), (665, 125, 1255, 810), (1285, 125, 1875, 810)]
        for spec, area in zip(images, areas):
            image_panel(canvas, draw, spec, area, local_t)
        action = scene.get("action")
        if action:
            tw = draw.textbbox((0, 0), action, font=F_LABEL)[2]
            rounded(draw, (1820 - tw - 46, 67, 1840, 108), 18, "#3A210D", ORANGE, 2)
            draw.text((1797 - tw, 77), action, fill=ORANGE, font=F_LABEL)
    draw_caption(draw, scene["narration"])

    if local_t < 0.32:
        alpha = int(255 * (1 - local_t / 0.32))
        overlay = Image.new("RGBA", canvas.size, (0, 0, 0, alpha))
        canvas = Image.alpha_composite(canvas.convert("RGBA"), overlay).convert("RGB")
    elif local_t > 0.94:
        alpha = int(255 * ((local_t - 0.94) / 0.06))
        overlay = Image.new("RGBA", canvas.size, (0, 0, 0, min(255, alpha)))
        canvas = Image.alpha_composite(canvas.convert("RGBA"), overlay).convert("RGB")
    return canvas


def prepare_manifest():
    WORK.mkdir(parents=True, exist_ok=True)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    audio_dir = WORK / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    manifest = [{"index": i, "narration": scene["narration"]} for i, scene in enumerate(SCENES)]
    (WORK / "narration.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")


def synthesize_audio():
    audio_dir = WORK / "audio"
    expected = [audio_dir / f"{i:02d}.wav" for i in range(len(SCENES))]
    if all(path.exists() for path in expected):
        return
    subprocess.run(
        [
            "powershell.exe",
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(NARRATION_SCRIPT),
            "-ManifestPath",
            str(WORK / "narration.json"),
            "-OutputDirectory",
            str(audio_dir),
        ],
        check=True,
    )


def audio_duration(path: Path) -> float:
    with wave.open(str(path), "rb") as wav:
        return wav.getnframes() / wav.getframerate()


def combine_audio(durations: list[float]) -> Path:
    audio_dir = WORK / "audio"
    first = audio_dir / "00.wav"
    with wave.open(str(first), "rb") as wav:
        params = wav.getparams()
    output_path = WORK / "narration_full.wav"
    with wave.open(str(output_path), "wb") as output:
        output.setparams(params)
        bytes_per_frame = params.sampwidth * params.nchannels
        silence_frame = b"\x00" * bytes_per_frame
        for index, duration in enumerate(durations):
            source_path = audio_dir / f"{index:02d}.wav"
            with wave.open(str(source_path), "rb") as source:
                if (
                    source.getnchannels() != params.nchannels
                    or source.getsampwidth() != params.sampwidth
                    or source.getframerate() != params.framerate
                ):
                    raise RuntimeError("Narration WAV files do not share one audio format")
                audio_frames = source.readframes(source.getnframes())
                audio_seconds = source.getnframes() / source.getframerate()
            lead_seconds = 0.35
            tail_seconds = max(0.0, duration - lead_seconds - audio_seconds)
            output.writeframes(silence_frame * int(params.framerate * lead_seconds))
            output.writeframes(audio_frames)
            output.writeframes(silence_frame * int(params.framerate * tail_seconds))
    return output_path


def srt_time(seconds: float) -> str:
    millis = int(round(seconds * 1000))
    hours, millis = divmod(millis, 3_600_000)
    minutes, millis = divmod(millis, 60_000)
    secs, millis = divmod(millis, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def write_srt(durations: list[float]) -> Path:
    current = 0.0
    blocks = []
    for i, (scene, duration) in enumerate(zip(SCENES, durations), start=1):
        start = current + 0.25
        end = current + duration - 0.25
        subtitle = "\n".join(textwrap.wrap(scene["narration"], width=82))
        blocks.append(f"{i}\n{srt_time(start)} --> {srt_time(end)}\n{subtitle}\n")
        current += duration
    path = OUTPUT / "AgentPay_Nexus_Prototype_Demo_English.srt"
    path.write_text("\n".join(blocks), encoding="utf-8")
    return path


def render_video(durations: list[float]) -> Path:
    silent = WORK / "prototype_demo_silent.mp4"
    command = [
        str(FFMPEG),
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{WIDTH}x{HEIGHT}",
        "-r",
        str(FPS),
        "-i",
        "-",
        "-an",
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "19",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(silent),
    ]
    process = subprocess.Popen(command, stdin=subprocess.PIPE)
    total_duration = sum(durations)
    elapsed = 0.0
    try:
        for scene_index, duration in enumerate(durations):
            frame_count = max(1, int(round(duration * FPS)))
            for frame_index in range(frame_count):
                local_seconds = frame_index / FPS
                local_t = min(1.0, local_seconds / duration)
                overall_progress = min(1.0, (elapsed + local_seconds) / total_duration)
                frame = render_scene(scene_index, local_t, overall_progress)
                process.stdin.write(frame.tobytes())
            elapsed += frame_count / FPS
    finally:
        if process.stdin:
            process.stdin.close()
    result = process.wait()
    if result != 0:
        raise RuntimeError(f"ffmpeg video encoding failed with exit code {result}")
    return silent


def mux_video(silent_video: Path, audio_path: Path) -> Path:
    final_path = OUTPUT / "AgentPay_Nexus_Prototype_Demo_English_Subtitles.mp4"
    subprocess.run(
        [
            str(FFMPEG),
            "-y",
            "-i",
            str(silent_video),
            "-i",
            str(audio_path),
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "160k",
            "-shortest",
            "-movflags",
            "+faststart",
            str(final_path),
        ],
        check=True,
    )
    return final_path


def make_thumbnail():
    thumbnail = render_scene(0, 0.6, 0.0)
    path = OUTPUT / "AgentPay_Nexus_Prototype_Demo_Thumbnail.png"
    thumbnail.save(path, quality=95)
    return path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prepare-only", action="store_true")
    args = parser.parse_args()

    if not FFMPEG.exists():
        raise FileNotFoundError(f"ffmpeg was not found at {FFMPEG}")
    prepare_manifest()
    if args.prepare_only:
        return
    synthesize_audio()
    narration_durations = [audio_duration(WORK / "audio" / f"{i:02d}.wav") for i in range(len(SCENES))]
    durations = [max(6.2, seconds + 1.15) for seconds in narration_durations]
    audio_path = combine_audio(durations)
    write_srt(durations)
    make_thumbnail()
    silent_video = render_video(durations)
    final_path = mux_video(silent_video, audio_path)
    metadata = {
        "video": str(final_path),
        "subtitles": str(OUTPUT / "AgentPay_Nexus_Prototype_Demo_English.srt"),
        "thumbnail": str(OUTPUT / "AgentPay_Nexus_Prototype_Demo_Thumbnail.png"),
        "resolution": f"{WIDTH}x{HEIGHT}",
        "fps": FPS,
        "duration_seconds": round(sum(durations), 2),
        "scene_count": len(SCENES),
        "contains_burned_in_subtitles": True,
        "contains_english_narration": True,
    }
    (OUTPUT / "AgentPay_Nexus_Prototype_Demo_metadata.json").write_text(
        json.dumps(metadata, indent=2), encoding="utf-8"
    )
    print(json.dumps(metadata, indent=2))


if __name__ == "__main__":
    main()

