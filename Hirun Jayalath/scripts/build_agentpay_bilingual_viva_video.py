from __future__ import annotations

import asyncio
import json
import subprocess
import textwrap
import wave
from pathlib import Path

import edge_tts
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
FIGMA = ROOT / "tmp" / "viva_pack" / "figma"
WORK = ROOT / "tmp" / "agentpay_english_navigation_video"
OUTPUT = ROOT / "output" / "video"
FFMPEG = ROOT / "tmp" / "video_tools" / "node_modules" / "ffmpeg-static" / "ffmpeg.exe"

WIDTH, HEIGHT = 1920, 1080
FPS = 12
EN_VOICE = "en-US-AndrewNeural"

BG = "#07101C"
PANEL = "#101B2B"
PANEL_2 = "#162338"
TEXT = "#F8FAFC"
MUTED = "#A7B3C7"
ORANGE = "#FF7600"
BLUE = "#3B82F6"
GREEN = "#10B981"
AMBER = "#F59E0B"
RED = "#EF4444"


TEAM = {
    "jayalath": "Jayalath J.H.P.H.K. · 244082X",
    "seneviratne": "Seneviratne MVTP · 244195V",
    "dahamsa": "Dahamsa WKMS · 244039A",
    "kamburawala": "Kamburawala K.K.D.S.V. · 244098C",
    "udeshika": "Udeshika P S · 244211U",
    "shared": "Shared administration · All five members",
}


def screen_scene(number, title, image, owner, component, entry, bullets, en, si, viva):
    return {
        "kind": "screen",
        "number": number,
        "title": title,
        "image": image,
        "owner": owner,
        "component": component,
        "entry": entry,
        "bullets": bullets,
        "en": en,
        "si": si,
        "viva": viva,
    }


SCENES = [
    {
        "kind": "title",
        "title": "AgentPay Nexus · Complete UI/UX VIVA Guide",
        "en": (
            "Welcome. This English guide explains all fifteen active AgentPay Nexus screens, "
            "the exact previous screen and button or icon used to open each one, their assigned students, "
            "visible controls, system operations, security boundaries, "
            "and important viva answers. The Figma file is an interactive prototype using simulated data."
        ),
        "si": (
            "මෙම වීඩියෝවෙන් AgentPay Nexus හි ප්‍රධාන තිර පහළොව, ඒවා භාර සිසුන්, "
            "බොත්තම්වල ක්‍රියාකාරීත්වය සහ විවා සඳහා වැදගත් කරුණු සරලව පැහැදිලි කරයි. "
            "Figma එක සැබෑ ගෙවීම් පද්ධතියක් නොව අන්තර්ක්‍රියාකාරී මූලාකෘතියකි."
        ),
    },
    {
        "kind": "flow",
        "title": "The complete purchase story",
        "en": (
            "Remember the responsibility boundary. The Shopping Agent captures intent and prepares a checkout. "
            "The Merchant validates price and stock and signs checkout evidence. The Secure Wallet shows exact terms "
            "and asks the human. The Mock Bank performs deterministic authorization. Audit records the journey."
        ),
        "si": (
            "Shopping Agent එක userගේ අවශ්‍යතාව ලබාගෙන checkout එක සූදානම් කරයි. Merchant එක මිල සහ stock පරීක්ෂා කරයි. "
            "Secure Wallet එකෙන් userගේ අවසරය ලබාගනී. Mock Bank එක payment checks කරයි. Audit එක මුළු ගමනම වාර්තා කරයි."
        ),
    },
    screen_scene(
        1,
        "Shopper · Shopping & Checkout",
        "01_shopper_shopping_checkout.png",
        TEAM["jayalath"],
        "Conversational Shopping Agent",
        "Start frame: select F1 Shopper [START], then press the Play button.",
        [
            "Captures the shopper request and budget",
            "Compares products, price and stock",
            "Prepares checkout but cannot approve payment",
            "Review & Pay hands control to Secure Wallet",
        ],
        (
            "Screen one belongs to Jayalath and is used by the shopper. The shopper asks for an in-stock headset "
            "under one hundred and fifty dollars. The agent shows two products, marks the selected item, and prepares "
            "a one hundred and twenty-eight dollar checkout. Review and Pay transfers the checkout to the Secure Wallet; it does not charge the user."
        ),
        (
            "පළමු තිරය Jayalathට අයත් Shopping Agent තිරයයි. Userගේ request එක, budget එක, products සහ checkout summary එක පෙන්වයි. "
            "Review and Pay ඔබන විට payment එක සිදු නොවේ; checkout එක Secure Wallet වෙත යවයි."
        ),
        "The agent prepares; the human approves.",
    ),
    screen_scene(
        2,
        "Shopper Flow · Secure Wallet Review",
        "02_shopper_wallet_review.png",
        TEAM["seneviratne"],
        "Secure Wallet and AP2 Mandates",
        "From Screen 01, click Review & Pay in Secure Wallet.",
        [
            "Trusted Surface for explicit human consent",
            "Compares request with the merchant offer",
            "Checks merchant, expiry, budget and terms",
            "Approve submits; Cancel stops the checkout",
        ],
        (
            "Screen two belongs to Seneviratne's Secure Wallet component. It is the trusted surface where the wallet owner "
            "reviews the exact product, merchant, quantity, amount, expiry, and payment method. Before approval the payment mandate is draft and unsigned. "
            "Approval records consent and submits simulated authorization. Two-factor authentication is not implemented."
        ),
        (
            "දෙවන තිරය Seneviratneට අයත් Secure Wallet review එකයි. Product, merchant, amount සහ expiry හරියට බලලා user approve හෝ cancel කරයි. "
            "Approve කිරීමට පෙර mandate එක draft සහ unsigned වේ. මෙහි සැබෑ 2FA ක්‍රියාත්මක කර නැත."
        ),
        "The Wallet obtains consent; it does not directly debit money.",
    ),
    screen_scene(
        3,
        "Shopper · Purchase Result",
        "03_shopper_purchase_result.png",
        TEAM["jayalath"],
        "Shopper result with Merchant and Bank evidence",
        "From Screen 02, click Approve. On the authorization overlay, click View payment result.",
        [
            "Confirms product, merchant and paid amount",
            "Shows transaction, receipt and order IDs",
            "Demonstrates one ledger debit only",
            "Result is simulated, not a real payment",
        ],
        (
            "Screen three is the shopper-facing result, primarily owned by Jayalath with evidence from the Bank and Merchant components. "
            "It confirms transaction TXN nine zero four one two, receipt RCP nine nine one zero four, one ledger debit, and merchant order ORD five five zero zero. "
            "The green design gives a clear final status, but the purchase is simulated."
        ),
        (
            "තුන්වන තිරය shopperට අවසාන result එක පෙන්වයි. Transaction ID, receipt, එකම ledger debit එක සහ merchant order එක මෙහි තිබේ. "
            "Green colour එක success feedback සඳහා යොදාගෙන ඇති අතර මෙය simulated purchase එකකි."
        ),
        "One authorization should create one debit, one receipt and one order.",
    ),
    screen_scene(
        4,
        "Shopper · Activity & Intent",
        "04_shopper_activity_intent.png",
        TEAM["jayalath"],
        "Shopping progress and intent records",
        "From Screen 01, click Shopping activity — 4 steps.",
        [
            "Preserves the original request and constraints",
            "Summarizes catalogue, stock and wallet handoff",
            "Shows current and past sessions",
            "Not the AI's private chain of thought",
        ],
        (
            "Screen four belongs to Jayalath. It summarizes observable operations after the request: catalogue searched, stock and price confirmed, and checkout sent to the Wallet. "
            "It also preserves the budget and previous sessions. This is a safe progress timeline, not hidden AI reasoning or chain of thought."
        ),
        (
            "හතරවන තිරය system එක කරපු වැදගත් actions වල summary එකකි. Catalogue search, stock සහ price confirmation, Wallet handoff පෙන්වයි. "
            "මෙය AI එක ඇතුළතින් හිතන විදිහ නොව userට පෙන්වන progress timeline එකකි."
        ),
        "Show useful milestones, never private model reasoning or secrets.",
    ),
    screen_scene(
        5,
        "Wallet · Purchase Review Module",
        "05_wallet_purchase_review.png",
        TEAM["seneviratne"],
        "Dedicated Wallet module entry",
        "From Screen 02, click the orange Wallet icon, or start the F2 Wallet frame.",
        [
            "Same consent task as the shopper handoff",
            "Provides independent Wallet demonstration entry",
            "Scenario B previews changed terms",
            "Scenario D previews checkout expiry",
        ],
        (
            "Screen five is the Secure Wallet module's own starting screen. It repeats the review task so the Wallet can be demonstrated independently. "
            "The revised-terms button represents scenario B, such as a price changing from one hundred and fifty to one hundred and sixty. "
            "The expiry button represents scenario D. These are separate UI-only previews, not storage locations."
        ),
        (
            "පස්වන තිරය Wallet module එක වෙනම demonstrate කිරීමට භාවිතා කරයි. B කියන්නේ price හෝ terms වෙනස් වූ scenario එක. "
            "D කියන්නේ checkout time එක ඉවර වූ scenario එක. B සහ D database storage නොව වෙන වෙනම test cases දෙකකි."
        ),
        "Changed terms require fresh review; expired checkout requires a new checkout.",
    ),
    screen_scene(
        6,
        "Wallet · Settings & Payment Methods",
        "06_wallet_settings_payment_methods.png",
        TEAM["seneviratne"],
        "Wallet owner preferences and mock credentials",
        "From Screen 05, click the Credit-card icon or the Settings icon.",
        [
            "Primary Visa has $850 and a $500 daily limit",
            "Backup Mastercard has only $120",
            "Displays human approval and evidence rules",
            "No real cards, secrets, add or delete operation",
        ],
        (
            "Screen six displays mock funding instruments and safety settings. The primary Visa has eight hundred and fifty dollars available and can fund the purchase. "
            "The backup Mastercard has only one hundred and twenty dollars and is ineligible for a one hundred and twenty-eight dollar purchase. "
            "This screen mainly displays settings; it does not edit real cards or reveal credentials."
        ),
        (
            "හයවන තිරය mock cards, available funds සහ daily limits පෙන්වයි. Primary Visa එකෙන් purchase එක කළ හැකි නමුත් backup card එකේ balance අඩුය. "
            "මෙය real banking settings screen එකක් නොව demonstration summary එකකි."
        ),
        "Eligibility must be understandable without exposing full credentials.",
    ),
    screen_scene(
        7,
        "Wallet · Mandate Vault & Verifier",
        "07_wallet_mandate_vault.png",
        TEAM["seneviratne"],
        "Mandate evidence and verification",
        "From Screen 05 or 06, click the File-check icon, or click Open mandate vault.",
        [
            "Links checkout and payment evidence",
            "Shows signature, expiry and verification status",
            "Supports authorized technical inspection",
            "Displayed status alone is not cryptographic proof",
        ],
        (
            "Screen seven is the Mandate Vault. It lets an authorized user inspect the relationship between checkout evidence, user approval, and the payment mandate. "
            "It explains signature, expiry, amount and verification status. Sensitive keys must never be displayed, and a green label in a prototype is not proof that cryptographic verification really occurred."
        ),
        (
            "හත්වන තිරය checkout evidence සහ payment mandate අතර සම්බන්ධය පෙන්වයි. Signature status, expiry සහ verification result බලන්න පුළුවන්. "
            "Sensitive keys පෙන්විය යුතු නැති අතර Figma එකේ green status එකක් තිබීම සැබෑ cryptographic proof එකක් නොවේ."
        ),
        "Mandates bind human consent to exact checkout terms.",
    ),
    screen_scene(
        8,
        "Merchant · Inventory & Orders",
        "08_merchant_inventory_orders.png",
        TEAM["dahamsa"],
        "Merchant and Cart administration",
        "From Demo Admin, click Merchant, or start the F3 Merchant frame.",
        [
            "Manages catalogue stock and reservations",
            "Shows active, completed and failed orders",
            "Reservation is not permanent stock reduction",
            "Completes order only after verified payment success",
        ],
        (
            "Screen eight belongs to Dahamsa and is used by the Merchant operator. It displays inventory, reserved quantity, available stock, and order states. "
            "A reservation protects an item temporarily but is not a completed order. The Merchant should finalize the order and permanently reduce stock only after a verified successful Bank result."
        ),
        (
            "අටවන තිරය Dahamsaට අයත් Merchant inventory සහ orders screen එකයි. Reserved stock එක temporary hold එකක් පමණි. "
            "Mock Bank success result එක verify කළ පසු පමණක් order එක complete කර stock එක permanently update කළ යුතුය."
        ),
        "Reserved, paid and completed are different business states.",
    ),
    screen_scene(
        9,
        "Merchant · Storefront & Checkout",
        "09_merchant_storefront_checkout.png",
        TEAM["dahamsa"],
        "Catalogue, cart and checkout preparation",
        "From Screen 08, click Storefront, or click the Store or Cart icon.",
        [
            "Presents products, prices and availability",
            "Builds an expiring cart or checkout snapshot",
            "Revalidates price and stock",
            "Produces merchant checkout evidence",
        ],
        (
            "Screen nine is the Merchant storefront and checkout view, owned by Dahamsa. It exposes catalogue data, price, stock, cart quantity, totals and checkout expiry. "
            "Before creating checkout evidence, the Merchant must revalidate current price and stock. The evidence describes an offer; it does not mean the shopper has approved payment."
        ),
        (
            "නවවන තිරය Merchant storefront සහ checkout screen එකයි. Product, price, stock, cart සහ expiry පෙන්වයි. "
            "Merchant evidence එක offer එක විස්තර කරන නමුත් user payment approve කළ බව එයින් අදහස් නොවේ."
        ),
        "Merchant-signed checkout evidence is not user consent.",
    ),
    screen_scene(
        10,
        "Merchant · Identity & Settings",
        "10_merchant_identity_settings.png",
        TEAM["dahamsa"],
        "Merchant profile and trust configuration",
        "From Screen 08 or 09, click the Tag icon in the Merchant sidebar.",
        [
            "Displays merchant identity and signing metadata",
            "Shows service or callback configuration",
            "Supports verification by Wallet and Bank",
            "Uses mock identity; private keys must remain hidden",
        ],
        (
            "Screen ten belongs to Dahamsa and summarizes the Merchant's demo identity and trust configuration. It helps other components know which merchant created the checkout evidence. "
            "Only public identifiers or safe key metadata should be visible. Private signing keys, secrets and production credentials must never appear in this interface or audit logs."
        ),
        (
            "දහවන තිරය merchant identity සහ trust settings පෙන්වයි. Wallet සහ Bank එකට checkout evidence කවුද නිර්මාණය කළේ කියලා verify කිරීමට මෙය උපකාරී වේ. "
            "Private keys සහ secrets screen එකේ හෝ audit log එකේ පෙන්විය යුතු නැත."
        ),
        "Identity metadata supports trust; secrets stay outside the UI.",
    ),
    screen_scene(
        11,
        "Mock Bank · Authorizations & Ledger",
        "11_bank_authorizations_ledger.png",
        TEAM["kamburawala"],
        "Deterministic authorization and replay defense",
        "From Demo Admin, click Mock Bank, or start the F4 Mock Bank frame.",
        [
            "Checks evidence, balance and spending limit",
            "Verifies binding, expiry and signature status",
            "Uses idempotency to prevent duplicate debit",
            "Appends one simulated ledger entry on success",
        ],
        (
            "Screen eleven belongs to Kamburawala. The Mock Bank performs deterministic checks instead of making a creative AI decision. "
            "It checks payment evidence, amount, balance, limit, expiry, signature and idempotency. If the same valid request is repeated, the original result is returned and no second debit is created."
        ),
        (
            "එකොළොස්වන තිරය Kamburawalaට අයත් Mock Bank authorization සහ ledger screen එකයි. Evidence, balance, limit, expiry සහ signature පරීක්ෂා කරයි. "
            "එකම request එක නැවත ආවත් idempotency නිසා දෙවන debit එකක් සිදු නොවේ."
        ),
        "Idempotency means same request, same result, no duplicate debit.",
    ),
    screen_scene(
        12,
        "Mock Bank · Accounts & Receipts",
        "12_bank_accounts_receipts.png",
        TEAM["kamburawala"],
        "Mock balances, limits and payment receipts",
        "From Screen 11, click the Receipt icon in the Mock Bank sidebar.",
        [
            "Displays simulated account balances",
            "Shows limits, transactions and digital receipts",
            "Explains approved and declined outcomes",
            "Not connected to a real financial institution",
        ],
        (
            "Screen twelve is the Mock Bank account and receipt view, also owned by Kamburawala. It shows demonstration balances, limits, transaction records and receipts. "
            "A receipt is created only after a recorded authorization decision. These values are fixtures for teaching and testing, not real accounts or settlement records."
        ),
        (
            "දොළොස්වන තිරය mock account balances, limits, transactions සහ receipts පෙන්වයි. Authorization decision එක record කළ පසු receipt එක නිර්මාණය වේ. "
            "මෙය real bank එකකට සම්බන්ධ නොවූ demonstration data වේ."
        ),
        "A displayed balance is mock data, not proof of real settlement.",
    ),
    screen_scene(
        13,
        "Audit · End-to-End Trace",
        "13_audit_end_to_end_trace.png",
        TEAM["udeshika"],
        "Audit transaction and monitoring",
        "From Demo Admin, click Audit Console, or start the F5 Audit frame.",
        [
            "Correlates events using one trace ID",
            "Reconstructs shopping, consent, bank and order steps",
            "Supports authorized evidence inspection",
            "Production design should be append-only",
        ],
        (
            "Screen thirteen belongs to Udeshika. The Audit Console reconstructs the complete transaction using a common trace identifier. "
            "It places Shopping Agent, Merchant, Wallet, Mock Bank and order events in chronological order. Technical evidence should be restricted to authorized inspectors and sensitive values should be masked."
        ),
        (
            "දහතුන්වන තිරය Udeshikaට අයත් Audit trace screen එකයි. එකම trace ID එක භාවිතා කර shopping request සිට order completion දක්වා events අනුපිළිවෙළින් පෙන්වයි. "
            "Technical evidence බලන්න අවසර ඇති usersට පමණක් ඉඩ දිය යුතුය."
        ),
        "Audit explains what happened without owning payment or stock.",
    ),
    screen_scene(
        14,
        "Audit · Service Health & Rejections",
        "14_audit_service_health_rejections.png",
        TEAM["udeshika"],
        "Operational monitoring and security failures",
        "From Screen 13, click the Shield-alert icon in the Audit sidebar.",
        [
            "Shows demo service status",
            "Explains rejected and failed attempts",
            "Supports troubleshooting and security review",
            "Sample telemetry is not measured production uptime",
        ],
        (
            "Screen fourteen is the Audit health and rejection view, owned by Udeshika. It summarizes whether demo services appear available and why requests were rejected, such as expiry, signature failure or insufficient funds. "
            "This technical view is for operators or auditors. The displayed timings and healthy indicators are sample telemetry, not proof of production availability."
        ),
        (
            "දහහතරවන තිරය services වල health status සහ rejected requests පෙන්වයි. Expiry, invalid signature හෝ insufficient funds වැනි හේතු මෙහි පෙන්විය හැක. "
            "Displayed timings sample data වන අතර production uptime proof එකක් නොවේ."
        ),
        "Monitoring observes failures; it does not bypass domain controls.",
    ),
    screen_scene(
        15,
        "Demo Admin · Controls & Scenarios",
        "15_demo_admin_controls_scenarios.png",
        TEAM["shared"],
        "Shared demonstration administration",
        "Select F6 Demo Admin Controls and Scenarios [START], then press the Play button.",
        [
            "A success; B changed terms; C insufficient funds",
            "D expiry; E invalid signature; F duplicate request",
            "Preview and reset controls are demonstration tools",
            "Workspace switching is not real authorization",
        ],
        (
            "Screen fifteen is shared administration for the whole team, visually placed within the Audit workspace. It prepares reproducible scenarios A through F: success, changed terms, insufficient funds, expiry, invalid signature, and duplicate request. "
            "The current Figma controls preview expected outcomes only. They do not mutate a backend, and the workspace switcher is not a real authorization mechanism."
        ),
        (
            "පහළොස්වන තිරය කණ්ඩායමේ shared demo administration screen එකයි. A සිට F දක්වා success සහ failure scenarios පෙන්වයි. "
            "Figma buttons backend data වෙනස් නොකරන අතර workspace switcher එක සැබෑ access control එකක් නොවේ."
        ),
        "Scenario controls make the VIVA reproducible, but they are not production administration.",
    ),
    {
        "kind": "scenarios",
        "title": "Six scenarios you must remember",
        "en": (
            "Memorize the six scenarios. A is a successful purchase. B means checkout terms changed and fresh consent is required. "
            "C means insufficient balance or limit. D means the checkout expired. E means the signature is invalid or tampered. "
            "F means a duplicate payment request, where idempotency prevents a second debit."
        ),
        "si": (
            "A success. B terms වෙනස් වූ නිසා නැවත consent අවශ්‍යයි. C balance හෝ limit අඩුයි. D checkout expired. "
            "E signature invalid හෝ tampered. F duplicate request එකක් වන අතර idempotency නිසා දෙවන debit එක වළක්වයි."
        ),
    },
    {
        "kind": "limitations",
        "title": "Prototype versus implemented system",
        "en": (
            "Be precise in the viva. Figma demonstrates navigation and expected states. It does not prove real payments, real bank integration, production AP2 conformance, production identity, live AI reasoning, or two-factor authentication. "
            "The React and FastAPI MVP may implement selected operations, but every claim must be supported by running code, persistent records or tests."
        ),
        "si": (
            "Viva එකේ Figma prototype එක සහ implemented system එක වෙන වෙනම කියන්න. Figma එකෙන් navigation සහ expected UI states පමණක් පෙන්වයි. "
            "Real payments, real bank, production AP2, live AI හෝ 2FA තිබෙන බව කියන්න එපා."
        ),
    },
    {
        "kind": "outro",
        "title": "How to answer any UI/UX VIVA question",
        "en": (
            "For every screen, answer in this order: who owns and uses it, what its purpose is, what information is visible, what each control does, what backend operation should follow, what can fail, and why the design is safe and understandable. "
            "The strongest summary is: the agent prepares, the merchant checks and signs, the wallet asks the human, the bank authorizes, and audit records the evidence."
        ),
        "si": (
            "සෑම screen එකක් ගැනම owner සහ user, purpose, visible information, buttons, backend operation, failures සහ UX reason කියන්න. "
            "මතක තබාගන්න: agent සූදානම් කරයි, merchant පරීක්ෂා කර sign කරයි, wallet userගෙන් අසයි, bank authorize කරයි, audit record කරයි."
        ),
    },
]


def load_font(size: int, bold: bool = False, sinhala: bool = False):
    candidates = []
    if sinhala:
        candidates.append(Path("C:/Windows/Fonts/Nirmala.ttc"))
    if bold:
        candidates.extend([Path("C:/Windows/Fonts/seguisb.ttf"), Path("C:/Windows/Fonts/arialbd.ttf")])
    candidates.extend([Path("C:/Windows/Fonts/segoeui.ttf"), Path("C:/Windows/Fonts/arial.ttf")])
    for candidate in candidates:
        if candidate.exists():
            return ImageFont.truetype(str(candidate), size)
    return ImageFont.load_default()


F_TINY = load_font(17)
F_SMALL = load_font(20)
F_SMALL_B = load_font(20, bold=True)
F_BODY = load_font(25)
F_BODY_B = load_font(25, bold=True)
F_TITLE = load_font(42, bold=True)
F_BIG = load_font(67, bold=True)
F_SI = load_font(24, sinhala=True)
F_SI_SMALL = load_font(20, sinhala=True)


def rounded(draw, box, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def wrap_pixels(draw, text, font, max_width):
    words = text.split()
    lines = []
    current = ""
    for word in words:
        candidate = word if not current else f"{current} {word}"
        if draw.textbbox((0, 0), candidate, font=font)[2] <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_wrapped(draw, xy, text, font, fill, max_width, max_lines, line_gap=6):
    x, y = xy
    lines = wrap_pixels(draw, text, font, max_width)[:max_lines]
    line_h = draw.textbbox((0, 0), "Ag", font=font)[3] + line_gap
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += line_h
    return y


def gradient_background():
    canvas = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(canvas)
    for y in range(HEIGHT):
        ratio = y / HEIGHT
        color = (
            int(7 + 8 * ratio),
            int(16 + 11 * ratio),
            int(28 + 18 * ratio),
        )
        draw.line((0, y, WIDTH, y), fill=color)
    draw.ellipse((-260, -290, 610, 580), fill="#0D2440")
    draw.ellipse((1510, 720, 2210, 1420), fill="#1A1C32")
    return canvas


def header(draw, index, title):
    draw.text((55, 24), "AGENTPAY", fill=TEXT, font=F_SMALL_B)
    draw.text((184, 24), "NEXUS", fill=ORANGE, font=F_SMALL_B)
    draw.text((55, 64), title, fill=TEXT, font=F_TITLE)
    draw.text((1740, 30), f"{index + 1:02d} / {len(SCENES):02d}", fill=MUTED, font=F_SMALL)
    draw.rounded_rectangle((55, 1050, 1865, 1063), radius=7, fill="#293850")
    progress = (index + 1) / len(SCENES)
    draw.rounded_rectangle((55, 1050, 55 + int(1810 * progress), 1063), radius=7, fill=ORANGE)


def paste_contain(canvas, source, box, label=None):
    draw = ImageDraw.Draw(canvas)
    x0, y0, x1, y1 = box
    iw, ih = x1 - x0, y1 - y0
    scale = min(iw / source.width, ih / source.height)
    sw, sh = max(1, int(source.width * scale)), max(1, int(source.height * scale))
    resized = source.resize((sw, sh), Image.Resampling.LANCZOS)
    px, py = x0 + (iw - sw) // 2, y0 + (ih - sh) // 2
    canvas.paste(resized, (px, py))
    draw.rounded_rectangle((px - 2, py - 2, px + sw + 2, py + sh + 2), radius=9, outline="#41536F", width=2)
    if label:
        rounded(draw, (px + 10, py + 10, px + 150, py + 43), 13, "#0B1524", "#405270", 1)
        draw.text((px + 23, py + 16), label, fill=MUTED, font=F_TINY)


def draw_screenshot(canvas, filename, entry):
    draw = ImageDraw.Draw(canvas)
    rounded(draw, (45, 132, 1335, 790), 22, PANEL, "#2B3C55", 2)
    rounded(draw, (65, 148, 1315, 215), 15, "#2A1B0D", ORANGE, 2)
    draw.text((86, 160), "HOW THIS SCREEN APPEARS", fill=ORANGE, font=F_TINY)
    draw_wrapped(draw, (330, 157), entry, F_SMALL_B, TEXT, 955, 2, 4)
    source = Image.open(FIGMA / filename).convert("RGB")
    if source.height > 1120:
        midpoint = source.height // 2
        overlap = 50
        top = source.crop((0, 0, source.width, min(source.height, midpoint + overlap)))
        bottom = source.crop((0, max(0, midpoint - overlap), source.width, source.height))
        paste_contain(canvas, top, (65, 230, 690, 770), "TOP")
        paste_contain(canvas, bottom, (705, 230, 1315, 770), "BOTTOM")
    else:
        paste_contain(canvas, source, (65, 230, 1315, 770), "FULL SCREEN")


def draw_owner_panel(draw, scene):
    rounded(draw, (1360, 132, 1875, 790), 22, PANEL, "#2B3C55", 2)
    draw.text((1385, 158), f"SCREEN {scene['number']:02d}", fill=ORANGE, font=F_SMALL_B)
    draw.text((1385, 200), "ASSIGNED STUDENT", fill=MUTED, font=F_TINY)
    draw_wrapped(draw, (1385, 228), scene["owner"], F_BODY_B, TEXT, 460, 3)
    draw.text((1385, 312), "COMPONENT", fill=MUTED, font=F_TINY)
    draw_wrapped(draw, (1385, 339), scene["component"], F_SMALL_B, BLUE, 460, 3)
    y = 420
    for bullet in scene["bullets"]:
        draw.ellipse((1388, y + 7, 1400, y + 19), fill=GREEN)
        y = draw_wrapped(draw, (1414, y), bullet, F_SMALL, TEXT, 430, 3, 5) + 12
    rounded(draw, (1380, 700, 1855, 765), 15, "#2A1B0D", ORANGE, 1)
    draw.text((1400, 712), "VIVA POINT", fill=ORANGE, font=F_TINY)
    draw_wrapped(draw, (1500, 710), scene["viva"], F_TINY, TEXT, 335, 2, 3)


def draw_english_caption(draw, en):
    rounded(draw, (45, 810, 1875, 1025), 22, "#0D1828", "#2B3C55", 2)
    draw.rectangle((45, 810, 57, 1025), fill=ORANGE)
    draw.text((78, 834), "ENGLISH EXPLANATION", fill=ORANGE, font=F_SMALL_B)
    draw_wrapped(draw, (78, 878), en, F_SMALL, TEXT, 1750, 5, 7)


def draw_title_scene(draw):
    draw.text((80, 185), "15 SCREENS · 5 OWNERS · 6 TEST SCENARIOS", fill=ORANGE, font=F_BODY_B)
    draw.text((78, 245), "Understand the whole UI", fill=TEXT, font=F_BIG)
    draw.text((78, 330), "English explanation + exact navigation path", fill="#C8D4E7", font=F_TITLE)
    cards = [
        ("JAYALATH", "Shopping Agent", BLUE),
        ("SENEVIRATNE", "Secure Wallet", ORANGE),
        ("DAHAMSA", "Merchant", AMBER),
        ("KAMBURAWALA", "Mock Bank", GREEN),
        ("UDESHIKA", "Audit", BLUE),
    ]
    x = 75
    for name, role, color in cards:
        rounded(draw, (x, 465, x + 330, 610), 20, PANEL_2, color, 3)
        draw.text((x + 24, 492), name, fill=color, font=F_SMALL_B)
        draw.text((x + 24, 548), role, fill=TEXT, font=F_SMALL)
        x += 360
    rounded(draw, (75, 675, 1190, 755), 18, "#10291F", GREEN, 2)
    draw.text((105, 703), "SIMULATED PROTOTYPE · NO REAL MONEY · NO REAL BANK", fill=GREEN, font=F_SMALL_B)


def draw_flow_scene(draw):
    nodes = [
        ("AGENT", "Prepares", TEAM["jayalath"].split(" · ")[0], BLUE),
        ("MERCHANT", "Checks & signs", TEAM["dahamsa"].split(" · ")[0], AMBER),
        ("WALLET", "Asks human", TEAM["seneviratne"].split(" · ")[0], ORANGE),
        ("BANK", "Authorizes", TEAM["kamburawala"].split(" · ")[0], GREEN),
        ("AUDIT", "Records", TEAM["udeshika"].split(" · ")[0], BLUE),
    ]
    x = 45
    for i, (name, action, owner, color) in enumerate(nodes):
        rounded(draw, (x, 250, x + 330, 455), 22, PANEL_2, color, 3)
        draw.text((x + 24, 278), name, fill=color, font=F_BODY_B)
        draw.text((x + 24, 330), action, fill=TEXT, font=F_BODY)
        draw_wrapped(draw, (x + 24, 382), owner, F_TINY, MUTED, 275, 2)
        if i < len(nodes) - 1:
            draw.line((x + 330, 351, x + 365, 351), fill="#718198", width=5)
            draw.polygon([(x + 365, 351), (x + 348, 341), (x + 348, 361)], fill="#718198")
        x += 375
    draw.text((85, 545), "The central safety rule", fill=MUTED, font=F_BODY_B)
    draw.text((85, 595), "The shopping agent cannot approve payment.", fill=TEXT, font=F_BIG)
    draw.text((87, 688), "Human consent happens in the Secure Wallet.", fill=ORANGE, font=F_TITLE)


def draw_scenario_scene(draw):
    items = [
        ("A", "SUCCESS", "One debit, receipt and order", GREEN),
        ("B", "TERMS CHANGED", "Fresh consent required", AMBER),
        ("C", "INSUFFICIENT FUNDS", "Decline without debit", RED),
        ("D", "CHECKOUT EXPIRED", "Create a fresh checkout", AMBER),
        ("E", "INVALID SIGNATURE", "Reject before mutation", RED),
        ("F", "DUPLICATE REQUEST", "Return original result", BLUE),
    ]
    for i, (letter, name, result, color) in enumerate(items):
        col, row = i % 3, i // 3
        x, y = 70 + col * 600, 190 + row * 245
        rounded(draw, (x, y, x + 545, y + 195), 22, PANEL_2, color, 3)
        draw.text((x + 25, y + 25), letter, fill=color, font=F_BIG)
        draw.text((x + 120, y + 38), name, fill=TEXT, font=F_BODY_B)
        draw_wrapped(draw, (x + 120, y + 92), result, F_BODY, MUTED, 380, 3)
    draw.text((75, 730), "B and D are scenario labels — not databases or storage locations.", fill=ORANGE, font=F_BODY_B)


def draw_limitations_scene(draw):
    left = ["Navigation", "Screen hierarchy", "Expected states", "UI feedback", "Demo interactions"]
    right = ["Real payments", "Production AP2", "Production OIDC", "Live AI reasoning", "Implemented 2FA"]
    rounded(draw, (80, 180, 890, 760), 24, "#10291F", GREEN, 3)
    rounded(draw, (1030, 180, 1840, 760), 24, "#311518", RED, 3)
    draw.text((120, 215), "FIGMA CAN DEMONSTRATE", fill=GREEN, font=F_TITLE)
    draw.text((1070, 215), "DO NOT CLAIM", fill=RED, font=F_TITLE)
    for i, item in enumerate(left):
        draw.text((135, 310 + i * 75), f"✓  {item}", fill=TEXT, font=F_BODY)
    for i, item in enumerate(right):
        draw.text((1085, 310 + i * 75), f"✕  {item}", fill=TEXT, font=F_BODY)


def draw_outro_scene(draw):
    questions = [
        "1. Who owns and uses it?",
        "2. What is its purpose?",
        "3. What information is visible?",
        "4. What does each control do?",
        "5. What backend operation follows?",
        "6. What can fail, and why is the UX safe?",
    ]
    draw.text((75, 160), "Use this answer pattern for every screen", fill=TEXT, font=F_BIG)
    for i, q in enumerate(questions):
        col, row = i % 2, i // 2
        x, y = 80 + col * 900, 285 + row * 125
        rounded(draw, (x, y, x + 820, y + 92), 18, PANEL_2, "#344762", 2)
        draw.text((x + 25, y + 27), q, fill=TEXT, font=F_BODY)
    rounded(draw, (80, 700, 1820, 785), 18, "#2A1B0D", ORANGE, 2)
    draw.text((110, 730), "Agent prepares · Merchant checks · Wallet asks · Bank authorizes · Audit records", fill=ORANGE, font=F_BODY_B)


def narration_text(scene):
    if scene["kind"] == "screen":
        return f"How this screen appears: {scene['entry']} {scene['en']}"
    return scene["en"]


def render_slide(index, scene):
    canvas = gradient_background()
    draw = ImageDraw.Draw(canvas)
    header(draw, index, scene["title"])
    kind = scene["kind"]
    if kind == "title":
        draw_title_scene(draw)
    elif kind == "flow":
        draw_flow_scene(draw)
    elif kind == "screen":
        draw_screenshot(canvas, scene["image"], scene["entry"])
        draw_owner_panel(draw, scene)
    elif kind == "scenarios":
        draw_scenario_scene(draw)
    elif kind == "limitations":
        draw_limitations_scene(draw)
    elif kind == "outro":
        draw_outro_scene(draw)
    draw_english_caption(draw, narration_text(scene))
    return canvas


async def synthesize_one(index, language, text, voice, semaphore):
    async with semaphore:
        target = WORK / "tts" / f"{index:02d}_{language}.mp3"
        if target.exists() and target.stat().st_size > 1024:
            return
        temporary = target.with_suffix(".partial.mp3")
        for attempt in range(5):
            try:
                if temporary.exists():
                    temporary.unlink()
                communicator = edge_tts.Communicate(text, voice, rate="-5%")
                await communicator.save(str(temporary))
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
    semaphore = asyncio.Semaphore(1)
    tasks = []
    for index, scene in enumerate(SCENES):
        tasks.append(synthesize_one(index, "en", narration_text(scene), EN_VOICE, semaphore))
    await asyncio.gather(*tasks)


def convert_to_wav(mp3_path, wav_path):
    if wav_path.exists():
        return
    subprocess.run(
        [str(FFMPEG), "-y", "-i", str(mp3_path), "-ar", "24000", "-ac", "1", "-c:a", "pcm_s16le", str(wav_path)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def wav_seconds(path):
    with wave.open(str(path), "rb") as audio:
        return audio.getnframes() / audio.getframerate()


def make_scene_audio(index):
    audio_dir = WORK / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    en_wav = audio_dir / f"{index:02d}_en.wav"
    scene_wav = audio_dir / f"{index:02d}.wav"
    convert_to_wav(WORK / "tts" / f"{index:02d}_en.mp3", en_wav)
    if not scene_wav.exists():
        with wave.open(str(en_wav), "rb") as en_audio:
            params = en_audio.getparams()
            silence = b"\x00" * params.sampwidth
            with wave.open(str(scene_wav), "wb") as output:
                output.setparams(params)
                output.writeframes(silence * int(params.framerate * 0.45))
                output.writeframes(en_audio.readframes(en_audio.getnframes()))
                output.writeframes(silence * int(params.framerate * 0.85))
    return {
        "scene": scene_wav,
        "duration": wav_seconds(scene_wav),
        "en_duration": wav_seconds(en_wav),
    }


def combine_audio(items):
    output_path = WORK / "english_full.wav"
    with wave.open(str(items[0]["scene"]), "rb") as first:
        params = first.getparams()
    with wave.open(str(output_path), "wb") as output:
        output.setparams(params)
        for item in items:
            with wave.open(str(item["scene"]), "rb") as source:
                output.writeframes(source.readframes(source.getnframes()))
    return output_path


def srt_time(seconds):
    millis = int(round(seconds * 1000))
    hours, millis = divmod(millis, 3_600_000)
    minutes, millis = divmod(millis, 60_000)
    secs, millis = divmod(millis, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def write_srt(items):
    blocks = []
    current = 0.0
    cue = 1
    for scene, item in zip(SCENES, items):
        en_start = current + 0.35
        en_end = en_start + item["en_duration"]
        en_text = "\n".join(textwrap.wrap(narration_text(scene), width=92))
        blocks.append(f"{cue}\n{srt_time(en_start)} --> {srt_time(en_end)}\n{en_text}\n")
        cue += 1
        current += item["duration"]
    target = OUTPUT / "AgentPay_Nexus_UI_UX_VIVA_English_Navigation.srt"
    target.write_text("\n".join(blocks), encoding="utf-8-sig")
    return target


def render_slides(items):
    slide_dir = WORK / "slides"
    slide_dir.mkdir(parents=True, exist_ok=True)
    segment_dir = WORK / "segments"
    segment_dir.mkdir(parents=True, exist_ok=True)
    concat_lines = []
    for index, (scene, item) in enumerate(zip(SCENES, items)):
        target = slide_dir / f"slide_{index:02d}.png"
        render_slide(index, scene).save(target, quality=95)
        segment = segment_dir / f"segment_{index:02d}.mp4"
        subprocess.run(
            [
                str(FFMPEG), "-y", "-loop", "1", "-framerate", str(FPS), "-i", str(target),
                "-t", f"{item['duration']:.3f}", "-an", "-c:v", "libx264", "-preset", "ultrafast",
                "-tune", "stillimage", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS), str(segment),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        concat_lines.append(f"file '{segment.as_posix()}'")
        print(f"Rendered chapter {index + 1}/{len(SCENES)}")
    manifest = WORK / "segments.ffconcat"
    manifest.write_text("ffconcat version 1.0\n" + "\n".join(concat_lines) + "\n", encoding="utf-8")
    silent = WORK / "english_navigation_silent.mp4"
    subprocess.run(
        [
            str(FFMPEG), "-y", "-f", "concat", "-safe", "0", "-i", str(manifest),
            "-c", "copy", "-movflags", "+faststart", str(silent),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return silent, slide_dir / "slide_00.png"


def mux(silent, audio):
    final = OUTPUT / "AgentPay_Nexus_UI_UX_VIVA_English_Navigation.mp4"
    subprocess.run(
        [
            str(FFMPEG), "-y", "-i", str(silent), "-i", str(audio),
            "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(final),
        ],
        check=True,
    )
    return final


def main():
    if not FFMPEG.exists():
        raise FileNotFoundError(f"ffmpeg not found: {FFMPEG}")
    for scene in SCENES:
        if scene["kind"] == "screen" and not (FIGMA / scene["image"]).exists():
            raise FileNotFoundError(FIGMA / scene["image"])
    WORK.mkdir(parents=True, exist_ok=True)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    asyncio.run(synthesize_all())
    items = [make_scene_audio(index) for index in range(len(SCENES))]
    audio = combine_audio(items)
    subtitles = write_srt(items)
    silent, thumbnail_source = render_slides(items)
    final = mux(silent, audio)
    thumbnail = OUTPUT / "AgentPay_Nexus_UI_UX_VIVA_English_Navigation_Thumbnail.png"
    Image.open(thumbnail_source).save(thumbnail)
    metadata = {
        "video": str(final),
        "subtitles": str(subtitles),
        "thumbnail": str(thumbnail),
        "resolution": f"{WIDTH}x{HEIGHT}",
        "fps": FPS,
        "duration_seconds": round(sum(item["duration"] for item in items), 2),
        "scene_count": len(SCENES),
        "screen_count": 15,
        "english_voice": EN_VOICE,
        "contains_navigation_path_for_every_screen": True,
        "contains_english_burned_in_text": True,
        "contains_english_only_narration": True,
        "contains_sinhala": False,
    }
    metadata_path = OUTPUT / "AgentPay_Nexus_UI_UX_VIVA_English_Navigation_metadata.json"
    metadata_path.write_text(json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(metadata, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
