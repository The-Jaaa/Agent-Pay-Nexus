from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


EXPECTED = {
    "PARTICIPANT", "USER", "MERCHANT", "WALLET", "MOCK_CREDENTIAL",
    "BANK_ACCOUNT", "SHOPPING_SESSION", "PRODUCT", "INVENTORY_RECORD",
    "CHECKOUT", "CHECKOUT_ITEM", "MANDATE", "CheckoutMandate",
    "PAYMENT_MANDATE", "SIGNATURE", "PAYMENT_TRANSACTION", "LEDGER_ENTRY",
    "RECEIPT", "ORDER", "AUDIT_EVENT",
}


def main() -> None:
    path = Path(sys.argv[1])
    text = path.read_text(encoding="utf-8")
    root = ET.fromstring(text)
    graph_root = root.find("diagram/mxGraphModel/root")
    assert graph_root is not None

    entities = {}
    for obj in graph_root.findall("UserObject"):
        cell = obj.find("mxCell")
        if cell is not None and cell.get("vertex") == "1" and obj.get("label"):
            entities[obj.get("label")] = obj
    assert set(entities) == EXPECTED, (set(entities) - EXPECTED, EXPECTED - set(entities))

    cells = graph_root.findall("mxCell")
    by_parent = {}
    for cell in cells:
        by_parent.setdefault(cell.get("parent", ""), []).append(cell)

    missing_pk = []
    for label, obj in entities.items():
        entity_id = obj.get("id")
        rows = by_parent.get(entity_id, [])
        keys = []
        for row in rows:
            for part in by_parent.get(row.get("id"), []):
                value = part.get("value", "")
                if "PK" in value:
                    keys.append(value)
        if not keys:
            missing_pk.append(label)
    assert not missing_pk, missing_pk

    entity_ids = {obj.get("id") for obj in entities.values()}
    edges = []
    for obj in graph_root.findall("UserObject"):
        cell = obj.find("mxCell")
        if cell is not None and cell.get("edge") == "1":
            edges.append(cell)
            assert cell.get("source") in entity_ids, (obj.get("label"), "source", cell.get("source"))
            assert cell.get("target") in entity_ids, (obj.get("label"), "target", cell.get("target"))
    assert len(edges) == 34, len(edges)

    deprecated = [
        r"cart[ _-]mandate",
        r"CheckoutMandate\s*\(Cart Mandate\)",
    ]
    for pattern in deprecated:
        assert not re.search(pattern, text, flags=re.I), pattern

    boxes = []
    for label, obj in entities.items():
        geo = obj.find("mxCell/mxGeometry")
        assert geo is not None
        x = float(geo.get("x", "0"))
        y = float(geo.get("y", "0"))
        w = float(geo.get("width", "0"))
        h = float(geo.get("height", "0"))
        boxes.append((label, x, y, x + w, y + h))
    overlaps = []
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            if min(a[3], b[3]) > max(a[1], b[1]) and min(a[4], b[4]) > max(a[2], b[2]):
                overlaps.append((a[0], b[0]))
    assert not overlaps, overlaps

    print(f"PASS entities={len(entities)} relationships={len(edges)} overlaps=0 deprecated_terms=0 all_entities_have_PK=true")


if __name__ == "__main__":
    main()
