from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


EXPECTED_USE_CASES = {
    "uc_auth",
    "uc_find",
    "uc_submit",
    "uc_progress",
    "uc_review",
    "uc_display_terms",
    "uc_receive_result",
    "uc_monitor",
    "uc_demo_admin",
    "uc_discover",
    "uc_checkout",
    "uc_validate_terms",
    "uc_checkout_mandate",
    "uc_process_approved",
    "uc_payment_mandate",
    "uc_verify",
    "uc_execute",
    "uc_record_result",
    "uc_complete_order",
    "uc_safe_failure",
    "uc_audit",
}


def main() -> None:
    path = Path(sys.argv[1])
    text = path.read_text(encoding="utf-8")
    root = ET.fromstring(text)
    diagram = root.find("diagram")
    assert diagram is not None
    assert diagram.get("name") == "AgentPay - Nexus Use Case Diagram"
    graph = diagram.find("mxGraphModel/root")
    assert graph is not None

    cells = {cell.get("id"): cell for cell in graph.findall("mxCell")}
    assert len(cells) == len(set(cells))
    assert "system_boundary" in cells

    actors = {
        cell_id
        for cell_id, cell in cells.items()
        if cell.get("vertex") == "1" and "shape=umlActor" in cell.get("style", "")
    }
    assert actors == {"actor_shopper", "actor_admin"}, actors

    use_cases = {
        cell_id
        for cell_id, cell in cells.items()
        if cell.get("vertex") == "1" and "ellipse" in cell.get("style", "")
    }
    assert use_cases == EXPECTED_USE_CASES, (use_cases - EXPECTED_USE_CASES, EXPECTED_USE_CASES - use_cases)

    boundary_geo = cells["system_boundary"].find("mxGeometry")
    assert boundary_geo is not None
    bx = float(boundary_geo.get("x", "0"))
    by = float(boundary_geo.get("y", "0"))
    br = bx + float(boundary_geo.get("width", "0"))
    bb = by + float(boundary_geo.get("height", "0"))

    overlaps: list[tuple[str, str]] = []
    boxes: dict[str, tuple[float, float, float, float]] = {}
    for cell_id in use_cases:
        geo = cells[cell_id].find("mxGeometry")
        assert geo is not None
        x = float(geo.get("x", "0"))
        y = float(geo.get("y", "0"))
        r = x + float(geo.get("width", "0"))
        b = y + float(geo.get("height", "0"))
        assert bx < x < r < br and by < y < b < bb, (cell_id, x, y, r, b)
        boxes[cell_id] = (x, y, r, b)
    ordered = sorted(boxes)
    for i, first in enumerate(ordered):
        a = boxes[first]
        for second in ordered[i + 1 :]:
            b = boxes[second]
            if min(a[2], b[2]) > max(a[0], b[0]) and min(a[3], b[3]) > max(a[1], b[1]):
                overlaps.append((first, second))
    assert not overlaps, overlaps

    edges = [cell for cell in cells.values() if cell.get("edge") == "1"]
    assert len(edges) == 23, len(edges)
    edge_by_id = {edge.get("id"): edge for edge in edges}
    assert "inc_checkout_mandate" not in edge_by_id
    approved_checkout_mandate = edge_by_id.get("inc_process_checkout_mandate")
    assert approved_checkout_mandate is not None
    assert approved_checkout_mandate.get("source") == "uc_process_approved"
    assert approved_checkout_mandate.get("target") == "uc_checkout_mandate"
    for edge in edges:
        source = edge.get("source")
        target = edge.get("target")
        assert source in cells and target in cells, (edge.get("id"), source, target)
        style = edge.get("style", "")
        value = edge.get("value", "")
        if "&lt;&lt;include&gt;&gt;" in value or "&lt;&lt;extend&gt;&gt;" in value:
            assert "dashed=1" in style and "endArrow=open" in style, edge.get("id")
        else:
            assert source in actors and target in use_cases, edge.get("id")
            assert "dashed=1" not in style and "endArrow=none" in style, edge.get("id")

    forbidden = [
        r"Cart[ -]Mandate",
        r"CheckoutMandate\s*\(Cart Mandate\)",
        r"Auto Place Order",
        r"Notify User of Auto-order",
        r"Merchant Service",
        r"Shopping Agent",
        r"Bank Service",
        r">Model<",
        r"Reverse Inventory",
    ]
    for pattern in forbidden:
        assert not re.search(pattern, text, flags=re.I), pattern

    assert "Checkout Mandate" in text
    print(
        "PASS actors=2 use_cases=21 edges=23 boundary=1 overlaps=0 "
        "orphan_edges=0 deprecated_terms=0"
    )


if __name__ == "__main__":
    main()
