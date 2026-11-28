from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


EXPECTED = {
    "PARTICIPANT", "USER", "MERCHANT", "WALLET", "MOCK_CREDENTIAL",
    "BANK_ACCOUNT", "SHOPPING_SESSION", "PRODUCT", "INVENTORY_RECORD",
    "CHECKOUT", "MANDATE", "CheckoutMandate", "PAYMENT_MANDATE",
    "SIGNATURE", "APPROVAL_REQUEST", "PAYMENT_TRANSACTION", "LEDGER_ENTRY",
    "RECEIPT", "ORDER", "AUDIT_EVENT",
}

FORBIDDEN = {
    "CHECKOUT_ITEM", "VERIFIABLE_CREDENTIAL", "INTENT_MANDATE",
    "SPENDING_CONSTRAINT", "EVIDENCE_CHAIN", "CHAT_MESSAGE",
    "AGENT_INTERACTION", "SERVICE_AGENT", "PRODUCT_CATEGORY",
    "PRODUCT_CATEGORY_MAP", "INVENTORY_RESERVATION", "SIGNING_KEY",
    "CONTROL_CHECK", "MANDATE_CHECK", "AUTHORIZATION_CHECK",
    "TXN_STATE_HISTORY",
}

EXPECTED_FIELDS = {
    "CHECKOUT": {
        "checkout_id", "session_id", "merchant_id", "product_id", "quantity",
        "unit_price_snapshot", "total_amount", "currency", "status",
        "created_at", "expires_at",
    },
    "APPROVAL_REQUEST": {
        "approval_id", "checkout_mandate_id", "wallet_id", "channel",
        "presented_summary", "status", "requested_at", "decided_at",
    },
    "PAYMENT_TRANSACTION": {
        "transaction_id", "payment_mandate_id", "account_id", "merchant_id",
        "idempotency_key", "amount", "currency", "status", "decision_reason",
        "decided_at",
    },
    "AUDIT_EVENT": {
        "event_id", "trace_id", "transaction_id", "session_id", "actor_id",
        "action", "occurred_at", "outcome", "details",
    },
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
        label = obj.get("label")
        if cell is not None and cell.get("vertex") == "1" and label:
            assert label not in entities, f"duplicate entity label: {label}"
            entities[label] = obj
    assert set(entities) == EXPECTED, (set(entities) - EXPECTED, EXPECTED - set(entities))
    assert not (set(entities) & FORBIDDEN)

    cells = graph_root.findall("mxCell")
    by_parent = {}
    for cell in cells:
        by_parent.setdefault(cell.get("parent", ""), []).append(cell)

    fields = {}
    for label, obj in entities.items():
        entity_id = obj.get("id")
        rows = by_parent.get(entity_id, [])
        keys = []
        names = set()
        for row in rows:
            row_parts = by_parent.get(row.get("id"), [])
            for part in row_parts:
                value = part.get("value", "")
                part_id = part.get("id", "")
                if part_id.endswith("-name") and value:
                    names.add(value)
                if "PK" in value:
                    keys.append(value)
        assert keys, f"missing PK: {label}"
        fields[label] = names

    for label, expected in EXPECTED_FIELDS.items():
        assert fields[label] == expected, (label, fields[label] - expected, expected - fields[label])

    entity_ids = {obj.get("id") for obj in entities.values()}
    edges = []
    for obj in graph_root.findall("UserObject"):
        cell = obj.find("mxCell")
        if cell is None or cell.get("edge") != "1":
            continue
        edges.append(cell)
        assert cell.get("source") in entity_ids, (obj.get("label"), "source", cell.get("source"))
        assert cell.get("target") in entity_ids, (obj.get("label"), "target", cell.get("target"))
        style = cell.get("style", "")
        assert "orthogonalEdgeStyle" in style, obj.get("label")
        assert "startArrow=ER" in style and "endArrow=ER" in style, obj.get("label")
    assert len(edges) == 34, len(edges)

    for pattern in (r"cart[ _-]mandate", r"CheckoutMandate\s*\(Cart Mandate\)"):
        assert not re.search(pattern, text, flags=re.I), pattern

    boxes = []
    for label, obj in entities.items():
        geo = obj.find("mxCell/mxGeometry")
        assert geo is not None
        x = float(geo.get("x", "0"))
        y = float(geo.get("y", "0"))
        w = float(geo.get("width", "0"))
        h = float(geo.get("height", "0"))
        assert w >= 300 and h >= 60, (label, w, h)
        boxes.append((label, x, y, x + w, y + h))
    overlaps = []
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            if min(a[3], b[3]) > max(a[1], b[1]) and min(a[4], b[4]) > max(a[2], b[2]):
                overlaps.append((a[0], b[0]))
    assert not overlaps, overlaps

    # Validate the deliberately routed internal waypoint segments against every
    # unrelated entity interior. Auto-routed endpoint stubs are excluded because
    # draw.io computes their exact border attachment during rendering.
    box_by_id = {
        obj.get("id"): next(b for b in boxes if b[0] == label)
        for label, obj in entities.items()
    }
    route_hits = []
    for edge in edges:
        geo = edge.find("mxGeometry")
        points = [] if geo is None else geo.findall("Array[@as='points']/mxPoint")
        xy = [(float(p.get("x", "0")), float(p.get("y", "0"))) for p in points]
        source = edge.get("source")
        target = edge.get("target")
        for p1, p2 in zip(xy, xy[1:]):
            for label, left, top, right, bottom in boxes:
                entity_id = entities[label].get("id")
                if entity_id in {source, target}:
                    continue
                if p1[0] == p2[0]:
                    x = p1[0]
                    lo, hi = sorted((p1[1], p2[1]))
                    if left < x < right and max(lo, top) < min(hi, bottom):
                        route_hits.append((edge.get("id"), label))
                elif p1[1] == p2[1]:
                    y = p1[1]
                    lo, hi = sorted((p1[0], p2[0]))
                    if top < y < bottom and max(lo, left) < min(hi, right):
                        route_hits.append((edge.get("id"), label))
    assert not route_hits, route_hits

    print(
        f"PASS entities={len(entities)} relationships={len(edges)} overlaps=0 "
        "explicit_route_hits=0 deprecated_terms=0 all_entities_have_PK=true"
    )


if __name__ == "__main__":
    main()
