from __future__ import annotations

import copy
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path


SOURCE = Path(r"C:\Users\USER\Desktop\AgentsOps EER diagram.drawio")
OUTPUT = Path(r"C:\Users\USER\Documents\ChatGPT\proj\output\eer\AgentPay_Nexus_Final_EER_Corrected.drawio")

ROW_H = 30
HEADER_H = 34
TABLE_W = 330
TYPE_W = 82
NAME_W = 202
KEY_W = 46


ENTITY_SPECS = {
    "PARTICIPANT": {
        "label": "PARTICIPANT",
        "position": (100, 80),
        "rows": [
            ("uuid", "participant_id", "PK"),
            ("string", "display_name", ""),
            ("string", "role", ""),
            ("string", "oidc_subject", "UQ"),
            ("string", "status", ""),
            ("timestamp", "created_at", ""),
        ],
    },
    "HUMAN_USER": {
        "label": "USER",
        "position": (100, 430),
        "rows": [("uuid", "participant_id", "PK,FK")],
    },
    "MERCHANT": {
        "label": "MERCHANT",
        "position": (1900, 430),
        "rows": [
            ("uuid", "participant_id", "PK,FK"),
            ("string", "merchant_name", ""),
        ],
    },
    "WALLET": {
        "label": "WALLET",
        "position": (100, 750),
        "rows": [
            ("uuid", "wallet_id", "PK"),
            ("uuid", "user_id", "FK"),
            ("string", "status", ""),
            ("timestamp", "created_at", ""),
        ],
    },
    "PAYMENT_METHOD": {
        "label": "MOCK_CREDENTIAL",
        "position": (100, 1630),
        "rows": [
            ("uuid", "credential_id", "PK"),
            ("uuid", "wallet_id", "FK"),
            ("uuid", "account_id", "FK"),
            ("string", "credential_type", ""),
            ("string", "credential_ref", "UQ"),
            ("string", "status", ""),
        ],
    },
    "BANK_ACCOUNT": {
        "label": "BANK_ACCOUNT",
        "position": (100, 1120),
        "rows": [
            ("uuid", "account_id", "PK"),
            ("uuid", "user_id", "FK"),
            ("string", "account_no", "UQ"),
            ("decimal", "balance", ""),
            ("decimal", "daily_limit", ""),
            ("decimal", "per_txn_limit", ""),
            ("string", "currency", ""),
            ("string", "status", ""),
        ],
    },
    "SHOPPING_SESSION": {
        "label": "SHOPPING_SESSION",
        "position": (700, 430),
        "rows": [
            ("uuid", "session_id", "PK"),
            ("uuid", "user_id", "FK"),
            ("string", "trace_id", "UQ"),
            ("text", "original_intent", ""),
            ("jsonb", "constraints", ""),
            ("timestamp", "started_at", ""),
            ("timestamp", "ended_at", ""),
            ("string", "status", ""),
        ],
    },
    "PRODUCT": {
        "label": "PRODUCT",
        "position": (1900, 900),
        "rows": [
            ("uuid", "product_id", "PK"),
            ("uuid", "merchant_id", "FK"),
            ("string", "sku", "UQ"),
            ("string", "name", ""),
            ("string", "description", ""),
            ("decimal", "unit_price", ""),
            ("string", "currency", ""),
            ("boolean", "active", ""),
        ],
    },
    "INVENTORY_RECORD": {
        "label": "INVENTORY_RECORD",
        "position": (2350, 1370),
        "rows": [
            ("uuid", "product_id", "PK,FK"),
            ("int", "quantity_on_hand", ""),
            ("int", "quantity_reserved", ""),
            ("timestamp", "updated_at", ""),
        ],
    },
    "CART": {
        "label": "CHECKOUT",
        "position": (700, 1070),
        "rows": [
            ("uuid", "checkout_id", "PK"),
            ("uuid", "session_id", "FK"),
            ("uuid", "merchant_id", "FK"),
            ("decimal", "total_amount", ""),
            ("string", "currency", ""),
            ("string", "status", ""),
            ("timestamp", "created_at", ""),
            ("timestamp", "expires_at", ""),
        ],
    },
    "CART_ITEM": {
        "label": "CHECKOUT_ITEM",
        "position": (1320, 1370),
        "rows": [
            ("uuid", "checkout_id", "PK,FK"),
            ("int", "line_no", "PK"),
            ("uuid", "product_id", "FK"),
            ("int", "quantity", ""),
            ("decimal", "unit_price_snapshot", ""),
            ("decimal", "line_total", "DERIVED"),
        ],
    },
    "MANDATE": {
        "label": "MANDATE",
        "position": (700, 1930),
        "rows": [
            ("uuid", "mandate_id", "PK"),
            ("uuid", "session_id", "FK"),
            ("uuid", "issuer_id", "FK"),
            ("string", "schema_version", ""),
            ("string", "mandate_type", ""),
            ("jsonb", "payload", ""),
            ("string", "payload_hash", ""),
            ("timestamp", "issued_at", ""),
            ("timestamp", "expires_at", ""),
            ("string", "status", ""),
        ],
    },
    "SIGNATURE": {
        "label": "SIGNATURE",
        "position": (1500, 2100),
        "rows": [
            ("uuid", "signature_id", "PK"),
            ("uuid", "mandate_id", "FK"),
            ("string", "key_ref", ""),
            ("string", "algorithm", ""),
            ("string", "signature_value", ""),
            ("timestamp", "signed_at", ""),
        ],
    },
    "CART_MANDATE": {
        "label": "CheckoutMandate",
        "position": (520, 2570),
        "rows": [
            ("uuid", "mandate_id", "PK,FK"),
            ("uuid", "checkout_id", "FK,UQ"),
            ("string", "checkout_hash", ""),
            ("uuid", "merchant_signature_id", "FK"),
            ("timestamp", "user_approved_at", ""),
        ],
    },
    "PAYMENT_MANDATE": {
        "label": "PAYMENT_MANDATE",
        "position": (1050, 2870),
        "rows": [
            ("uuid", "mandate_id", "PK,FK"),
            ("uuid", "checkout_mandate_id", "FK,UQ"),
            ("uuid", "wallet_id", "FK"),
            ("uuid", "credential_id", "FK"),
            ("decimal", "amount", ""),
            ("string", "currency", ""),
            ("timestamp", "approved_at", ""),
        ],
    },
    "PAYMENT_TRANSACTION": {
        "label": "PAYMENT_TRANSACTION",
        "position": (1050, 3540),
        "rows": [
            ("uuid", "txn_id", "PK"),
            ("uuid", "payment_mandate_id", "FK,UQ"),
            ("uuid", "account_id", "FK"),
            ("uuid", "merchant_id", "FK"),
            ("string", "idempotency_key", "UQ"),
            ("decimal", "amount", ""),
            ("string", "currency", ""),
            ("string", "status", ""),
            ("string", "decision_reason", ""),
            ("timestamp", "decided_at", ""),
        ],
    },
    "LEDGER_ENTRY": {
        "label": "LEDGER_ENTRY",
        "position": (300, 4230),
        "rows": [
            ("uuid", "entry_id", "PK"),
            ("uuid", "account_id", "FK"),
            ("uuid", "txn_id", "FK,UQ"),
            ("decimal", "amount", ""),
            ("decimal", "balance_after", ""),
            ("string", "entry_type", ""),
            ("timestamp", "created_at", ""),
        ],
    },
    "RECEIPT": {
        "label": "RECEIPT",
        "position": (1050, 4230),
        "rows": [
            ("uuid", "receipt_id", "PK"),
            ("uuid", "txn_id", "FK,UQ"),
            ("string", "receipt_no", "UQ"),
            ("decimal", "total_amount", ""),
            ("timestamp", "issued_at", ""),
            ("jsonb", "receipt_document", ""),
        ],
    },
    "ORDER": {
        "label": "ORDER",
        "position": (1700, 4230),
        "rows": [
            ("uuid", "order_id", "PK"),
            ("uuid", "checkout_id", "FK,UQ"),
            ("uuid", "txn_id", "FK,UQ"),
            ("string", "status", ""),
            ("timestamp", "completed_at", ""),
        ],
    },
    "AUDIT_EVENT": {
        "label": "AUDIT_EVENT",
        "position": (2450, 3480),
        "rows": [
            ("uuid", "event_id", "PK"),
            ("string", "trace_id", ""),
            ("uuid", "transaction_id", "FK"),
            ("uuid", "session_id", "FK"),
            ("uuid", "actor_id", "FK"),
            ("string", "action", ""),
            ("timestamp", "occurred_at", ""),
            ("string", "outcome", ""),
            ("jsonb", "details", ""),
        ],
    },
}


REMOVE_ENTITIES = {
    "AGENT",
    "SIGNING_KEY",
    "VERIFIABLE_CREDENTIAL",
    "MESSAGE",
    "INTENT_MANDATE",
    "DEBIT_ENTRY",
    "CREDIT_ENTRY",
    "MANDATE_VERIFICATION_EVENT",
    "PAYMENT_STATUS_EVENT",
    "SECURITY_REJECTION_EVENT",
}


RELATIONS = [
    ("PARTICIPANT", "USER", "has user profile", "ERmandOne", "ERzeroToOne", []),
    ("PARTICIPANT", "MERCHANT", "has merchant profile", "ERmandOne", "ERzeroToOne", []),
    ("USER", "SHOPPING_SESSION", "starts", "ERmandOne", "ERzeroToMany", []),
    ("USER", "WALLET", "owns", "ERmandOne", "ERzeroToMany", []),
    ("USER", "BANK_ACCOUNT", "holds", "ERmandOne", "ERzeroToMany", [(50, 520), (50, 1250), (100, 1250)]),
    ("MERCHANT", "PRODUCT", "catalogues", "ERmandOne", "ERzeroToMany", []),
    ("PRODUCT", "INVENTORY_RECORD", "has inventory", "ERmandOne", "ERmandOne", []),
    ("SHOPPING_SESSION", "CHECKOUT", "produces", "ERmandOne", "ERzeroToMany", []),
    ("MERCHANT", "CHECKOUT", "issues", "ERmandOne", "ERzeroToMany", [(2250, 770), (2250, 1240), (1030, 1240)]),
    ("CHECKOUT", "CHECKOUT_ITEM", "contains", "ERmandOne", "ERoneToMany", []),
    ("PRODUCT", "CHECKOUT_ITEM", "appears in", "ERmandOne", "ERzeroToMany", []),
    ("SHOPPING_SESSION", "MANDATE", "records", "ERmandOne", "ERzeroToMany", [(1100, 850), (1100, 1870), (1030, 1870)]),
    ("PARTICIPANT", "MANDATE", "issues", "ERmandOne", "ERzeroToMany", [(450, 250), (450, 2110), (700, 2110)]),
    ("MANDATE", "SIGNATURE", "has", "ERmandOne", "ERoneToMany", []),
    ("MANDATE", "CheckoutMandate", "has checkout details", "ERmandOne", "ERzeroToOne", []),
    ("MANDATE", "PAYMENT_MANDATE", "has payment details", "ERmandOne", "ERzeroToOne", []),
    ("CHECKOUT", "CheckoutMandate", "is bound by", "ERmandOne", "ERzeroToOne", [(620, 1400), (620, 2500)]),
    ("CheckoutMandate", "SIGNATURE", "uses merchant signature", "ERmandOne", "ERmandOne", [(900, 2650), (1900, 2650), (1900, 2200), (1830, 2200)]),
    ("CheckoutMandate", "PAYMENT_MANDATE", "authorizes", "ERmandOne", "ERzeroToOne", []),
    ("WALLET", "MOCK_CREDENTIAL", "stores", "ERmandOne", "ERzeroToMany", [(500, 870), (500, 1740), (430, 1740)]),
    ("BANK_ACCOUNT", "MOCK_CREDENTIAL", "backs", "ERmandOne", "ERzeroToMany", []),
    ("WALLET", "PAYMENT_MANDATE", "creates", "ERmandOne", "ERzeroToMany", [(520, 900), (520, 3010), (1050, 3010)]),
    ("MOCK_CREDENTIAL", "PAYMENT_MANDATE", "selected for", "ERmandOne", "ERzeroToMany", [(430, 1820), (430, 3070), (1050, 3070)]),
    ("PAYMENT_MANDATE", "PAYMENT_TRANSACTION", "authorizes", "ERmandOne", "ERzeroToOne", []),
    ("BANK_ACCOUNT", "PAYMENT_TRANSACTION", "funds", "ERmandOne", "ERzeroToMany", [(570, 1400), (570, 3700), (1050, 3700)]),
    ("MERCHANT", "PAYMENT_TRANSACTION", "receives result", "ERmandOne", "ERzeroToMany", [(2240, 520), (2240, 3780), (1380, 3780)]),
    ("BANK_ACCOUNT", "LEDGER_ENTRY", "records", "ERmandOne", "ERzeroToMany", [(80, 1300), (80, 4370), (300, 4370)]),
    ("PAYMENT_TRANSACTION", "LEDGER_ENTRY", "creates", "ERmandOne", "ERzeroToOne", []),
    ("PAYMENT_TRANSACTION", "RECEIPT", "returns", "ERmandOne", "ERzeroToOne", []),
    ("CHECKOUT", "ORDER", "fulfilled as", "ERmandOne", "ERzeroToOne", [(1030, 1230), (2100, 1230), (2100, 4230)]),
    ("PAYMENT_TRANSACTION", "ORDER", "determines", "ERmandOne", "ERzeroToOne", []),
    ("SHOPPING_SESSION", "AUDIT_EVENT", "traced by", "ERmandOne", "ERzeroToMany", [(1030, 720), (2780, 720), (2780, 3480)]),
    ("PARTICIPANT", "AUDIT_EVENT", "acts in", "ERmandOne", "ERzeroToMany", [(300, 250), (2900, 250), (2900, 3630), (2780, 3630)]),
    ("PAYMENT_TRANSACTION", "AUDIT_EVENT", "emits", "ERmandOne", "ERzeroToMany", []),
]


def object_cell(obj: ET.Element) -> ET.Element:
    cell = obj.find("mxCell")
    if cell is None:
        raise ValueError(f"UserObject {obj.get('id')} has no mxCell")
    return cell


def geometry(cell: ET.Element) -> ET.Element:
    geo = cell.find("mxGeometry")
    if geo is None:
        geo = ET.SubElement(cell, "mxGeometry", {"as": "geometry"})
    return geo


def direct_entity_map(graph_root: ET.Element) -> dict[str, ET.Element]:
    result = {}
    for obj in graph_root.findall("UserObject"):
        cell = obj.find("mxCell")
        if cell is not None and cell.get("vertex") == "1" and obj.get("label"):
            result[obj.get("label")] = obj
    return result


def remove_descendant_cells(graph_root: ET.Element, entity_id: str) -> None:
    cells = [c for c in graph_root.findall("mxCell") if c.get("id")]
    by_parent: dict[str, list[ET.Element]] = {}
    for cell in cells:
        by_parent.setdefault(cell.get("parent", ""), []).append(cell)
    queue = [entity_id]
    ids: set[str] = set()
    while queue:
        parent = queue.pop(0)
        for child in by_parent.get(parent, []):
            child_id = child.get("id")
            if child_id and child_id not in ids:
                ids.add(child_id)
                queue.append(child_id)
    for child in list(graph_root):
        if child.tag == "mxCell" and child.get("id") in ids:
            graph_root.remove(child)


def rebuild_entity(graph_root: ET.Element, obj: ET.Element, label: str, rows: list[tuple[str, str, str]], position: tuple[int, int]) -> None:
    entity_id = obj.get("id") or ""
    remove_descendant_cells(graph_root, entity_id)
    obj.set("label", label)
    for attr in ("mermaidId", "mermaidBaseStyle", "mermaidBaseValue"):
        obj.attrib.pop(attr, None)
    cell = object_cell(obj)
    cell.set("style", "shape=table;startSize=34;container=1;collapsible=0;childLayout=tableLayout;fixedRows=1;rowLines=1;fontSize=15;fontStyle=1;fontFamily=Arial;strokeWidth=1;align=center;resizeLast=1;html=1;fillColor=#ffffff;strokeColor=#000000;fontColor=#000000;")
    geo = geometry(cell)
    geo.set("x", str(position[0]))
    geo.set("y", str(position[1]))
    geo.set("width", str(TABLE_W))
    geo.set("height", str(HEADER_H + ROW_H * len(rows)))

    row_style_a = "shape=tableRow;horizontal=0;startSize=0;swimlaneHead=0;swimlaneBody=1;fillColor=#ffffff;strokeColor=#000000;strokeWidth=1;collapsible=0;dropTarget=0;points=[[0,0.5],[1,0.5]];portConstraint=eastwest;top=0;left=0;right=0;bottom=0;"
    row_style_b = row_style_a.replace("fillColor=#ffffff", "fillColor=#f5f5f5")
    part_style = "shape=partialRectangle;connectable=0;fillColor=none;strokeColor=#000000;strokeWidth=1;fontColor=#000000;fontFamily=Arial;top=1;left=1;bottom=1;right=1;align=left;spacingLeft=6;overflow=hidden;fontSize=13;"
    for index, (data_type, name, key) in enumerate(rows, 1):
        row_id = f"eer-{entity_id}-row-{index}"
        row = ET.SubElement(graph_root, "mxCell", {
            "id": row_id,
            "parent": entity_id,
            "style": row_style_a if index % 2 else row_style_b,
            "vertex": "1",
        })
        ET.SubElement(row, "mxGeometry", {
            "height": str(ROW_H), "width": str(TABLE_W), "y": str(HEADER_H + ROW_H * (index - 1)), "as": "geometry"
        })
        for suffix, value, x, width in (
            ("type", data_type, 0, TYPE_W),
            ("name", name, TYPE_W, NAME_W),
            ("key", key, TYPE_W + NAME_W, KEY_W),
        ):
            part = ET.SubElement(graph_root, "mxCell", {
                "id": f"{row_id}-{suffix}", "parent": row_id, "style": part_style, "value": value, "vertex": "1"
            })
            attrs = {"height": str(ROW_H), "width": str(width), "as": "geometry"}
            if x:
                attrs["x"] = str(x)
            part_geo = ET.SubElement(part, "mxGeometry", attrs)
            ET.SubElement(part_geo, "mxRectangle", {"height": str(ROW_H), "width": str(width), "as": "alternateBounds"})


def add_edge(graph_root: ET.Element, parent_id: str, ids: dict[str, str], index: int, relation: tuple) -> None:
    source, target, label, start_arrow, end_arrow, points = relation
    obj = ET.SubElement(graph_root, "UserObject", {"label": label, "id": f"eer-relation-{index:02d}"})
    style = (
        "edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;"
        f"startArrow={start_arrow};startSize=12;endArrow={end_arrow};endSize=12;"
        "strokeColor=#000000;strokeWidth=1;fontColor=#000000;fontSize=13;fontFamily=Arial;"
        "labelBackgroundColor=#ffffff;"
    )
    cell = ET.SubElement(obj, "mxCell", {
        "id": f"eer-relation-cell-{index:02d}", "edge": "1", "parent": parent_id,
        "source": ids[source], "target": ids[target], "style": style,
    })
    geo = ET.SubElement(cell, "mxGeometry", {"relative": "1", "as": "geometry"})
    if points:
        array = ET.SubElement(geo, "Array", {"as": "points"})
        for x, y in points:
            ET.SubElement(array, "mxPoint", {"x": str(x), "y": str(y)})


def main() -> None:
    if not SOURCE.exists():
        raise FileNotFoundError(SOURCE)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SOURCE, OUTPUT)

    tree = ET.parse(OUTPUT)
    mxfile = tree.getroot()
    diagram = mxfile.find("diagram")
    if diagram is None:
        raise ValueError("No diagram page found")
    diagram.set("name", "AgentPay - Nexus Final EER")
    graph_root = diagram.find("mxGraphModel/root")
    if graph_root is None:
        raise ValueError("No mxGraphModel/root found")

    root_group = next(
        obj for obj in graph_root.findall("UserObject")
        if not obj.get("label") and object_cell(obj).get("vertex") == "1"
    )
    parent_id = root_group.get("id") or "1"
    root_group.attrib.pop("mermaidData", None)

    # Remove all old relationship connectors. They include broken endpoints and
    # a mix of inheritance/identifying labels inconsistent with Crow's Foot notation.
    for obj in list(graph_root.findall("UserObject")):
        cell = obj.find("mxCell")
        if cell is not None and cell.get("edge") == "1":
            graph_root.remove(obj)

    entities = direct_entity_map(graph_root)
    for label in REMOVE_ENTITIES:
        obj = entities.get(label)
        if obj is None:
            continue
        remove_descendant_cells(graph_root, obj.get("id") or "")
        graph_root.remove(obj)

    entities = direct_entity_map(graph_root)
    id_by_new_label: dict[str, str] = {}
    for old_label, spec in ENTITY_SPECS.items():
        obj = entities.get(old_label)
        if obj is None:
            raise KeyError(f"Required retained entity missing: {old_label}")
        rebuild_entity(graph_root, obj, spec["label"], spec["rows"], spec["position"])
        id_by_new_label[spec["label"]] = obj.get("id") or ""

    # Remove any unlisted persistent entity that survived by mistake.
    retained_ids = set(id_by_new_label.values())
    for obj in list(graph_root.findall("UserObject")):
        cell = obj.find("mxCell")
        if cell is not None and cell.get("vertex") == "1" and obj.get("label") and obj.get("id") not in retained_ids:
            remove_descendant_cells(graph_root, obj.get("id") or "")
            graph_root.remove(obj)

    for index, relation in enumerate(RELATIONS, 1):
        add_edge(graph_root, parent_id, id_by_new_label, index, relation)

    model = diagram.find("mxGraphModel")
    if model is not None:
        model.set("grid", "1")
        model.set("gridSize", "10")
        model.set("guides", "1")
        model.set("page", "0")
        model.set("shadow", "0")

    ET.indent(tree, space="  ")
    tree.write(OUTPUT, encoding="utf-8", xml_declaration=False)
    print(OUTPUT)


if __name__ == "__main__":
    main()
