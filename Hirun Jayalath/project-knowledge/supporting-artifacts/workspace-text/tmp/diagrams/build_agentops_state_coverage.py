from pathlib import Path
import xml.etree.ElementTree as ET


OUT = Path(r"C:\Users\USER\Documents\ChatGPT\proj\output\diagrams")
OUT.mkdir(parents=True, exist_ok=True)


STATE_STYLE = (
    "rounded=1;whiteSpace=wrap;html=1;arcSize=18;"
    "fillColor=#FFFFFF;strokeColor=#1F4E79;strokeWidth=2;"
    "fontColor=#102A43;fontSize=16;fontStyle=1;align=center;verticalAlign=middle;"
    "spacing=10;"
)
SUCCESS_STYLE = STATE_STYLE.replace("#FFFFFF", "#EAF6EE").replace("#1F4E79", "#2E7D32")
ALT_STYLE = STATE_STYLE.replace("#FFFFFF", "#FFF4F4").replace("#1F4E79", "#B4233C")
PENDING_STYLE = STATE_STYLE.replace("#FFFFFF", "#FFF8DF").replace("#1F4E79", "#B7791F")
CHOICE_STYLE = "rhombus;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#334E68;strokeWidth=2;"
INITIAL_STYLE = "ellipse;whiteSpace=wrap;html=1;aspect=fixed;fillColor=#102A43;strokeColor=#102A43;"
FINAL_OUTER_STYLE = "ellipse;whiteSpace=wrap;html=1;aspect=fixed;fillColor=#FFFFFF;strokeColor=#102A43;strokeWidth=2;"
FINAL_INNER_STYLE = "ellipse;whiteSpace=wrap;html=1;aspect=fixed;fillColor=#102A43;strokeColor=#102A43;"
TITLE_STYLE = "text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;fontSize=24;fontStyle=1;fontColor=#102A43;"
SUBTITLE_STYLE = "text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;fontSize=12;fontColor=#52667A;"
EDGE_STYLE = (
    "edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;"
    "strokeColor=#334E68;strokeWidth=1.8;endArrow=block;endFill=1;endSize=8;"
    "fontColor=#334E68;fontSize=12;labelBackgroundColor=#FFFFFF;"
)


class Diagram:
    def __init__(self, name: str, width: int = 1250, height: int = 1050):
        self.mxfile = ET.Element(
            "mxfile",
            host="app.diagrams.net",
            modified="2026-09-26T00:00:00.000Z",
            agent="Codex",
            version="24.7.17",
        )
        self.page = ET.SubElement(self.mxfile, "diagram", id=name.lower().replace(" ", "-"), name=name)
        self.model = ET.SubElement(
            self.page,
            "mxGraphModel",
            dx="1250",
            dy="1050",
            grid="1",
            gridSize="10",
            guides="1",
            tooltips="1",
            connect="1",
            arrows="1",
            fold="1",
            page="1",
            pageScale="1",
            pageWidth=str(width),
            pageHeight=str(height),
            math="0",
            shadow="0",
        )
        self.root = ET.SubElement(self.model, "root")
        ET.SubElement(self.root, "mxCell", id="0")
        ET.SubElement(self.root, "mxCell", id="1", parent="0")
        self.n = 2

    def _id(self, prefix: str) -> str:
        value = f"{prefix}-{self.n}"
        self.n += 1
        return value

    def vertex(self, value, x, y, w, h, style, ident=None):
        ident = ident or self._id("v")
        cell = ET.SubElement(self.root, "mxCell", id=ident, value=value, style=style, vertex="1", parent="1")
        ET.SubElement(cell, "mxGeometry", x=str(x), y=str(y), width=str(w), height=str(h), **{"as": "geometry"})
        return ident

    def state(self, value, x, y, w=270, h=72, style=STATE_STYLE, ident=None):
        return self.vertex(value, x, y, w, h, style, ident)

    def initial(self, x, y, ident=None):
        return self.vertex("", x, y, 24, 24, INITIAL_STYLE, ident)

    def choice(self, x, y, ident=None):
        return self.vertex("", x, y, 46, 46, CHOICE_STYLE, ident)

    def final(self, x, y, ident=None):
        outer = self.vertex("", x, y, 30, 30, FINAL_OUTER_STYLE, ident or self._id("final"))
        self.vertex("", x + 7, y + 7, 16, 16, FINAL_INNER_STYLE, self._id("final-dot"))
        return outer

    def label(self, value, x, y, w, h, style=TITLE_STYLE):
        return self.vertex(value, x, y, w, h, style)

    def edge(self, source, target, label="", waypoints=None, style=EDGE_STYLE):
        ident = self._id("e")
        cell = ET.SubElement(
            self.root,
            "mxCell",
            id=ident,
            value=label,
            style=style,
            edge="1",
            parent="1",
            source=source,
            target=target,
        )
        geom = ET.SubElement(cell, "mxGeometry", relative="1", **{"as": "geometry"})
        if waypoints:
            arr = ET.SubElement(geom, "Array", **{"as": "points"})
            for x, y in waypoints:
                ET.SubElement(arr, "mxPoint", x=str(x), y=str(y))
        return ident

    def write(self, filename):
        ET.indent(self.mxfile, space="  ")
        ET.ElementTree(self.mxfile).write(OUT / filename, encoding="utf-8", xml_declaration=True)


def order_diagram():
    d = Diagram("Order State Diagram", 1250, 900)
    d.label("Order State Machine", 300, 28, 650, 42)
    d.label("AgentPay - Nexus | One lifecycle: Order", 350, 68, 550, 28, SUBTITLE_STYLE)

    initial = d.initial(613, 115, "order-initial")
    awaiting = d.state("Awaiting Payment Result", 490, 170, ident="order-awaiting")
    choice = d.choice(602, 300, "order-choice")
    completed = d.state("Completed", 490, 430, style=SUCCESS_STYLE, ident="order-completed")
    rejected = d.state("Rejected", 110, 300, style=ALT_STYLE, ident="order-rejected")
    pending = d.state("Pending", 870, 300, style=PENDING_STYLE, ident="order-pending")
    final_ok = d.final(610, 560, "order-final-ok")
    final_rejected = d.final(230, 430, "order-final-rejected")
    final_pending = d.final(990, 430, "order-final-pending")

    d.edge(initial, awaiting, "checkoutApproved()")
    d.edge(awaiting, choice, "paymentResultReceived(result)")
    d.edge(choice, completed, "[approved and valid] / complete(), updateInventory()")
    d.edge(choice, rejected, "[declined, rejected or invalid] / reject(reason)", [(390, 323), (390, 336)])
    d.edge(choice, pending, "[pending] / retainIncompleteState()", [(840, 323), (840, 336)])
    d.edge(completed, final_ok)
    d.edge(rejected, final_rejected)
    d.edge(pending, final_pending)
    d.write("AgentOps_Order_State_Diagram.drawio")


def checkout_mandate_diagram():
    d = Diagram("CheckoutMandate State Diagram", 1450, 1180)
    d.label("CheckoutMandate State Machine", 385, 24, 680, 44)
    d.label("AgentPay - Nexus | One lifecycle: CheckoutMandate", 440, 67, 570, 28, SUBTITLE_STYLE)

    initial = d.initial(713, 105, "cm-initial")
    created = d.state("Created", 590, 155, ident="cm-created")
    signed = d.state("Signed", 590, 265, ident="cm-signed")
    awaiting = d.state("Awaiting Approval", 590, 375, ident="cm-awaiting")
    approval_choice = d.choice(702, 500, "cm-approval-choice")
    approved = d.state("Approved", 590, 610, ident="cm-approved")
    verify_choice = d.choice(702, 735, "cm-verify-choice")
    verified = d.state("Verified", 590, 845, style=SUCCESS_STYLE, ident="cm-verified")
    used = d.state("Used", 590, 955, style=SUCCESS_STYLE, ident="cm-used")

    rejected = d.state("Rejected", 120, 500, style=ALT_STYLE, ident="cm-rejected")
    expired = d.state("Expired", 1060, 500, style=ALT_STYLE, ident="cm-expired")
    invalidated = d.state("Invalidated", 1060, 675, style=ALT_STYLE, ident="cm-invalidated")
    final_used = d.final(710, 1060, "cm-final-used")
    final_rejected = d.final(240, 625, "cm-final-rejected")
    final_expired = d.final(1180, 625, "cm-final-expired")
    final_invalidated = d.final(1180, 800, "cm-final-invalidated")

    d.edge(initial, created, "create(checkout)")
    d.edge(created, signed, "signByMerchant()")
    d.edge(signed, awaiting, "submitForApproval()")
    d.edge(awaiting, approval_choice, "approvalDecision()")
    d.edge(approval_choice, approved, "[approved]")
    d.edge(approval_choice, rejected, "[rejected] / recordRejection()", [(430, 523), (430, 536)])
    d.edge(approval_choice, expired, "[expiry reached] / markExpired()", [(1015, 523), (1015, 536)])
    d.edge(approved, verify_choice, "verifyMandate()")
    d.edge(verify_choice, verified, "[signature, expiry, identity and binding valid]")
    d.edge(verify_choice, rejected, "[invalid, altered, unauthorized or unbound] / recordRejection()", [(430, 758), (430, 536)])
    d.edge(verify_choice, expired, "[expired] / markExpired()", [(1015, 758), (1015, 536)])
    d.edge(approved, invalidated, "termsChanged() / requireRenewedApproval()", [(1015, 646), (1015, 711)])
    d.edge(verified, used, "bindToPaymentMandate()")
    d.edge(used, final_used)
    d.edge(rejected, final_rejected)
    d.edge(expired, final_expired)
    d.edge(invalidated, final_invalidated)
    d.write("AgentOps_CheckoutMandate_State_Diagram.drawio")


if __name__ == "__main__":
    order_diagram()
    checkout_mandate_diagram()
    print(OUT / "AgentOps_Order_State_Diagram.drawio")
    print(OUT / "AgentOps_CheckoutMandate_State_Diagram.drawio")
