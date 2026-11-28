from __future__ import annotations

import shutil
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from correct_eer_drawio import (
    add_edge,
    direct_entity_map,
    object_cell,
    rebuild_entity,
    remove_descendant_cells,
)


RETAINED = {
    "PARTICIPANT",
    "USER",
    "MERCHANT",
    "WALLET",
    "MOCK_CREDENTIAL",
    "BANK_ACCOUNT",
    "SHOPPING_SESSION",
    "PRODUCT",
    "INVENTORY_RECORD",
    "CHECKOUT",
    "MANDATE",
    "CheckoutMandate",
    "PAYMENT_MANDATE",
    "SIGNATURE",
    "APPROVAL_REQUEST",
    "PAYMENT_TRANSACTION",
    "LEDGER_ENTRY",
    "RECEIPT",
    "ORDER",
    "AUDIT_EVENT",
}


UPDATED_ENTITIES = {
    "INVENTORY_RECORD": {
        "position": (2350, 1370),
        "rows": [
            ("uuid", "product_id", "PK,FK"),
            ("int", "quantity_on_hand", ""),
            ("timestamp", "updated_at", ""),
        ],
    },
    "CHECKOUT": {
        "position": (700, 1070),
        "rows": [
            ("uuid", "checkout_id", "PK"),
            ("uuid", "session_id", "FK"),
            ("uuid", "merchant_id", "FK"),
            ("uuid", "product_id", "FK"),
            ("int", "quantity", ""),
            ("decimal", "unit_price_snapshot", ""),
            ("decimal", "total_amount", ""),
            ("string", "currency", ""),
            ("string", "status", ""),
            ("timestamp", "created_at", ""),
            ("timestamp", "expires_at", ""),
        ],
    },
    "CheckoutMandate": {
        "position": (520, 2570),
        "rows": [
            ("uuid", "mandate_id", "PK,FK"),
            ("uuid", "checkout_id", "FK,UQ"),
            ("string", "checkout_hash", ""),
        ],
    },
    "APPROVAL_REQUEST": {
        "position": (100, 2200),
        "rows": [
            ("uuid", "approval_id", "PK"),
            ("uuid", "checkout_mandate_id", "FK"),
            ("uuid", "wallet_id", "FK"),
            ("string", "channel", ""),
            ("jsonb", "presented_summary", ""),
            ("string", "status", ""),
            ("timestamp", "requested_at", ""),
            ("timestamp", "decided_at", ""),
        ],
    },
    "PAYMENT_TRANSACTION": {
        "position": (1050, 3540),
        "rows": [
            ("uuid", "transaction_id", "PK"),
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
        "position": (300, 4230),
        "rows": [
            ("uuid", "entry_id", "PK"),
            ("uuid", "account_id", "FK"),
            ("uuid", "transaction_id", "FK,UQ"),
            ("decimal", "amount", ""),
            ("decimal", "balance_after", ""),
            ("string", "entry_type", ""),
            ("timestamp", "created_at", ""),
        ],
    },
    "RECEIPT": {
        "position": (1050, 4230),
        "rows": [
            ("uuid", "receipt_id", "PK"),
            ("uuid", "transaction_id", "FK,UQ"),
            ("string", "receipt_no", "UQ"),
            ("decimal", "total_amount", ""),
            ("timestamp", "issued_at", ""),
            ("jsonb", "receipt_document", ""),
        ],
    },
    "ORDER": {
        "position": (1700, 4230),
        "rows": [
            ("uuid", "order_id", "PK"),
            ("uuid", "checkout_id", "FK,UQ"),
            ("uuid", "transaction_id", "FK,UQ"),
            ("string", "status", ""),
            ("timestamp", "completed_at", ""),
        ],
    },
    "AUDIT_EVENT": {
        "position": (2450, 3480),
        "rows": [
            ("uuid", "event_id", "PK"),
            ("string", "trace_id", ""),
            ("uuid", "transaction_id", "FK,NULL"),
            ("uuid", "session_id", "FK,NULL"),
            ("uuid", "actor_id", "FK"),
            ("string", "action", ""),
            ("timestamp", "occurred_at", ""),
            ("string", "outcome", ""),
            ("jsonb", "details", ""),
        ],
    },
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
    ("PRODUCT", "CHECKOUT", "selected in", "ERmandOne", "ERzeroToMany", [(1900, 1020), (1690, 1020), (1690, 1190), (1030, 1190)]),
    ("SHOPPING_SESSION", "MANDATE", "records", "ERmandOne", "ERzeroToMany", [(1100, 850), (1100, 1870), (1030, 1870)]),
    ("PARTICIPANT", "MANDATE", "issues", "ERmandOne", "ERzeroToMany", [(450, 250), (450, 2110), (700, 2110)]),
    ("MANDATE", "SIGNATURE", "has", "ERmandOne", "ERoneToMany", []),
    ("MANDATE", "CheckoutMandate", "has checkout details", "ERmandOne", "ERzeroToOne", []),
    ("MANDATE", "PAYMENT_MANDATE", "has payment details", "ERmandOne", "ERzeroToOne", []),
    ("CHECKOUT", "CheckoutMandate", "is bound by", "ERmandOne", "ERzeroToOne", [(620, 1400), (620, 2500)]),
    ("CheckoutMandate", "PAYMENT_MANDATE", "authorizes", "ERmandOne", "ERzeroToOne", []),
    ("WALLET", "APPROVAL_REQUEST", "presents", "ERmandOne", "ERzeroToMany", [(80, 850), (80, 2350), (100, 2350)]),
    ("CheckoutMandate", "APPROVAL_REQUEST", "reviewed through", "ERmandOne", "ERzeroToMany", [(520, 2650), (430, 2650), (430, 2350)]),
    ("WALLET", "MOCK_CREDENTIAL", "stores", "ERmandOne", "ERzeroToMany", [(500, 870), (500, 1740), (430, 1740)]),
    ("BANK_ACCOUNT", "MOCK_CREDENTIAL", "backs", "ERmandOne", "ERzeroToMany", []),
    ("WALLET", "PAYMENT_MANDATE", "creates", "ERmandOne", "ERzeroToMany", [(470, 900), (470, 3010), (1050, 3010)]),
    ("MOCK_CREDENTIAL", "PAYMENT_MANDATE", "selected for", "ERmandOne", "ERzeroToMany", [(430, 1820), (430, 3070), (1050, 3070)]),
    ("PAYMENT_MANDATE", "PAYMENT_TRANSACTION", "authorizes", "ERmandOne", "ERzeroToOne", []),
    ("BANK_ACCOUNT", "PAYMENT_TRANSACTION", "funds", "ERmandOne", "ERzeroToMany", [(490, 1400), (490, 3700), (1050, 3700)]),
    ("MERCHANT", "PAYMENT_TRANSACTION", "receives result", "ERmandOne", "ERzeroToMany", [(2240, 520), (2240, 3780), (1380, 3780)]),
    ("BANK_ACCOUNT", "LEDGER_ENTRY", "records", "ERmandOne", "ERzeroToMany", [(80, 1300), (80, 4370), (300, 4370)]),
    ("PAYMENT_TRANSACTION", "LEDGER_ENTRY", "creates", "ERmandOne", "ERzeroToOne", []),
    ("PAYMENT_TRANSACTION", "RECEIPT", "returns", "ERmandOne", "ERzeroToOne", []),
    ("CHECKOUT", "ORDER", "fulfilled as", "ERmandOne", "ERzeroToOne", [(1030, 1230), (2100, 1230), (2100, 4230)]),
    ("PAYMENT_TRANSACTION", "ORDER", "determines", "ERmandOne", "ERzeroToOne", []),
    ("SHOPPING_SESSION", "AUDIT_EVENT", "traced by", "ERzeroToOne", "ERzeroToMany", [(1030, 720), (2780, 720), (2780, 3480)]),
    ("PARTICIPANT", "AUDIT_EVENT", "acts in", "ERmandOne", "ERzeroToMany", [(300, 250), (2900, 250), (2900, 3630), (2780, 3630)]),
    ("PAYMENT_TRANSACTION", "AUDIT_EVENT", "emits", "ERzeroToOne", "ERzeroToMany", []),
]


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("usage: correct_current_er_drawio.py SOURCE OUTPUT")
    source = Path(sys.argv[1])
    output = Path(sys.argv[2])
    output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, output)

    tree = ET.parse(output)
    mxfile = tree.getroot()
    diagram = mxfile.find("diagram")
    if diagram is None:
        raise ValueError("No diagram page found")
    diagram.set("name", "AgentPay - Nexus Final ER Diagram")
    graph_root = diagram.find("mxGraphModel/root")
    if graph_root is None:
        raise ValueError("No mxGraphModel/root found")

    root_group = next(
        obj for obj in graph_root.findall("UserObject")
        if not obj.get("label") and object_cell(obj).get("vertex") == "1"
    )
    parent_id = root_group.get("id") or "1"
    root_group.attrib.pop("mermaidData", None)

    # Relationship connectors are rebuilt after validation so removed entities,
    # duplicate specialization links, and corrected optionalities cannot survive.
    for obj in list(graph_root.findall("UserObject")):
        cell = obj.find("mxCell")
        if cell is not None and cell.get("edge") == "1":
            graph_root.remove(obj)

    # Iterate the actual objects rather than a label-keyed map because the
    # source contains three separate EER specialization markers all labelled
    # "d".  A dictionary would collapse them and leave two stray symbols.
    for obj in list(graph_root.findall("UserObject")):
        cell = obj.find("mxCell")
        label = obj.get("label")
        if cell is not None and cell.get("vertex") == "1" and label and label not in RETAINED:
            remove_descendant_cells(graph_root, obj.get("id") or "")
            graph_root.remove(obj)

    entities = direct_entity_map(graph_root)
    for label, spec in UPDATED_ENTITIES.items():
        obj = entities.get(label)
        if obj is None:
            raise KeyError(f"Required retained entity missing: {label}")
        rebuild_entity(graph_root, obj, label, spec["rows"], spec["position"])

    entities = direct_entity_map(graph_root)
    missing = RETAINED - set(entities)
    unexpected = set(entities) - RETAINED
    if missing or unexpected:
        raise ValueError(f"Entity mismatch missing={sorted(missing)} unexpected={sorted(unexpected)}")

    ids = {label: obj.get("id") or "" for label, obj in entities.items()}
    for index, relation in enumerate(RELATIONS, 1):
        add_edge(graph_root, parent_id, ids, index, relation)

    model = diagram.find("mxGraphModel")
    if model is not None:
        model.set("grid", "1")
        model.set("gridSize", "10")
        model.set("guides", "1")
        model.set("page", "0")
        model.set("shadow", "0")

    ET.indent(tree, space="  ")
    tree.write(output, encoding="utf-8", xml_declaration=False)
    print(output)


if __name__ == "__main__":
    main()
