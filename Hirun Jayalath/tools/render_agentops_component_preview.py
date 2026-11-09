from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

S = 0.5
OUT = Path(__file__).resolve().parents[1] / "output" / "diagrams" / "AgentOps_Overall_UML_Component_Diagram_Preview.png"

def p(v):
    return int(round(v * S))

def font(size, bold=False):
    name = "arialbd.ttf" if bold else "arial.ttf"
    return ImageFont.truetype(str(Path("C:/Windows/Fonts") / name), p(size))

img = Image.new("RGB", (p(3200), p(1700)), "white")
d = ImageDraw.Draw(img)

def rect(x, y, w, h, fill, title, lines=(), kind="component"):
    box = (p(x), p(y), p(x+w), p(y+h))
    d.rectangle(box, fill=fill, outline="#334155", width=p(2))
    if kind == "component":
        d.rectangle((p(x+w-55), p(y+12), p(x+w-18), p(y+34)), outline="#334155", width=p(2))
        d.rectangle((p(x+w-44), p(y+5), p(x+w-28), p(y+19)), fill=fill, outline="#334155", width=p(2))
    d.text((p(x+w/2), p(y+18)), title, font=font(15, True), fill="#0F172A", anchor="ma")
    yy = y + 58
    for line in lines:
        d.text((p(x+w/2), p(yy)), line, font=font(12), fill="#334155", anchor="ma")
        yy += 25

def line(points, color="#334155", width=2):
    pts = [(p(x), p(y)) for x, y in points]
    d.line(pts, fill=color, width=p(width), joint="curve")
    x2, y2 = pts[-1]
    x1, y1 = pts[-2]
    if abs(x2-x1) >= abs(y2-y1):
        s = 1 if x2 > x1 else -1
        tri = [(x2, y2), (x2-p(12)*s, y2-p(6)), (x2-p(12)*s, y2+p(6))]
    else:
        s = 1 if y2 > y1 else -1
        tri = [(x2, y2), (x2-p(6), y2-p(12)*s), (x2+p(6), y2-p(12)*s)]
    d.polygon(tri, outline=color)

def label(x, y, w, h, text):
    d.rounded_rectangle((p(x),p(y),p(x+w),p(y+h)), radius=p(5), fill="white")
    d.multiline_text((p(x+w/2),p(y+h/2)), text, font=font(11), fill="#334155", anchor="mm", align="center", spacing=p(3))

d.text((p(1500), p(28)), "AgentOps / AgentPay - Nexus - Overall UML Component Diagram", font=font(25, True), fill="#0F172A", anchor="ma")
d.rectangle((p(260),p(90),p(2740),p(1550)), fill="#F8FAFC", outline="#1E3A5F", width=p(3))
d.rectangle((p(260),p(90),p(2740),p(148)), fill="#E8F1FA", outline="#1E3A5F", width=p(3))
d.text((p(280),p(117)), "<<system>> AgentOps", font=font(21, True), fill="#0F172A", anchor="lm")

rect(350,200,300,180,"#F5F3FF","Identity & Access Control",("OIDC/OAuth 2.0, JWT and RBAC","Provides: IIdentityService"))
rect(350,520,300,210,"#EFF6FF","Web Client",("Chat, approval, account and admin views","Provides: User Interface"))
rect(750,500,340,240,"#ECFDF5","Conversational Shopping Agent",("Captures intent and constraints","Orchestrates purchase workflow","Provides: IShoppingService"))
rect(1200,500,350,250,"#FFF7ED","Merchant & Cart Service",("Catalogue, pricing and stock","Signed checkout evidence","Provides: IMerchantService / IOrderService"))
rect(750,840,340,250,"#FDF2F8","Secure Wallet & AP2 Mandates",("Trusted review and approval","Signed payment evidence","Provides: IWalletService"))
rect(1200,840,360,260,"#FEFCE8","Mock Bank & Payment Service",("Balance, limits and idempotency","Ledger and receipt","Provides: IPaymentService"))
rect(1800,470,360,250,"#F0FDFA","Audit & Monitoring Service",("Structured correlated events","Search, timelines and health","Provides: IAuditService"))
rect(750,1240,810,190,"#F8FAFC","PostgreSQL Transaction Store",("Sessions, catalogue, carts, approvals","Accounts, ledger and receipts"),"database")
rect(2300,880,360,170,"#F8FAFC","Append-only Audit Event Store",("Immutable correlated audit events",),"database")
rect(2850,210,250,180,"white","LLM Provider",("External provider-neutral model",),"external")
rect(40,550,150,160,"white","User",(),"actor")

routes = [
    [(190,630),(350,625)], [(500,520),(500,380)], [(650,615),(750,608)],
    [(1090,601),(1200,605)], [(920,740),(920,840)],
    [(1090,903),(1125,903),(1125,805),(1375,805),(1375,750)],
    [(1090,940),(1200,944)], [(1008,500),(1010,165),(2775,165),(2775,300),(2850,300)],
    [(650,290),(1700,290),(1700,540),(1800,540)],
    [(879,500),(880,430),(1720,430),(1720,560),(1800,560)],
    [(1550,600),(1800,600)],
    [(1090,1010),(1160,1010),(1160,825),(1700,825),(1700,680),(1800,680)],
    [(1560,931),(1740,930),(1740,640),(1800,640)],
    [(2160,690),(2250,690),(2250,965),(2300,965)],
    [(750,680),(700,680),(700,1320),(750,1320)],
    [(1550,730),(2210,730),(2210,1360),(1560,1360)],
    [(879,1090),(879,1240)], [(1360,1100),(1360,1240)],
]
for route in routes:
    line(route)

labels = [
    (200,610,130,36,"interacts"),(505,430,185,40,"authenticate / authorize"),
    (652,630,96,70,"<<uses>>\nIShoppingService"),(1092,615,106,58,"<<uses>>\nIMerchantService"),
    (930,755,190,58,"<<uses>> IWalletService\nreview + approval"),(1160,752,205,48,"<<uses>> IOrderService\npayment confirmation"),
    (1093,880,105,58,"<<uses>>\nIPaymentService"),(1880,125,310,38,"<<uses>> ILLMAdapter - interpret intent"),
    (850,250,210,38,"authentication events"),(1180,388,250,36,"session and orchestration events"),
    (1570,608,215,38,"<<uses>> IAuditService"),(1370,782,230,38,"approval and mandate events"),
    (1570,890,205,38,"payment and ledger events"),(2260,760,250,58,"append-only writes / timeline reads"),
    (555,1090,135,38,"sessions / intent"),(1990,1195,215,38,"catalogue / carts / orders"),
    (885,1140,165,38,"approvals / evidence"),(1370,1140,205,38,"accounts / ledger / receipts"),
]
for args in labels:
    label(*args)

OUT.parent.mkdir(parents=True, exist_ok=True)
img.save(OUT)
print(OUT)
