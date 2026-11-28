from __future__ import annotations

import copy
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def add_geometry(cell: ET.Element, x: float, y: float, width: float, height: float) -> None:
    ET.SubElement(
        cell,
        "mxGeometry",
        {
            "x": str(x),
            "y": str(y),
            "width": str(width),
            "height": str(height),
            "as": "geometry",
        },
    )


def add_vertex(
    graph: ET.Element,
    cell_id: str,
    value: str,
    style: str,
    x: float,
    y: float,
    width: float,
    height: float,
) -> ET.Element:
    cell = ET.SubElement(
        graph,
        "mxCell",
        {
            "id": cell_id,
            "value": value,
            "style": style,
            "vertex": "1",
            "parent": "1",
        },
    )
    add_geometry(cell, x, y, width, height)
    return cell


def add_edge(
    graph: ET.Element,
    edge_id: str,
    source: str,
    target: str,
    value: str = "",
    *,
    kind: str = "association",
    points: list[tuple[float, float]] | None = None,
    ports: tuple[float, float, float, float] | None = None,
    label_position: tuple[float, float] | None = None,
) -> ET.Element:
    if kind == "association":
        style = (
            "edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=18;"
            "html=1;startArrow=none;endArrow=none;strokeWidth=1.5;"
        )
    else:
        style = (
            "edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=22;"
            "html=1;dashed=1;dashPattern=8 8;startArrow=none;endArrow=open;"
            "endFill=0;endSize=10;strokeWidth=1.5;fontSize=12;labelBackgroundColor=#ffffff;"
        )
    if ports:
        exit_x, exit_y, entry_x, entry_y = ports
        style += (
            f"exitX={exit_x};exitY={exit_y};exitDx=0;exitDy=0;exitPerimeter=1;"
            f"entryX={entry_x};entryY={entry_y};entryDx=0;entryDy=0;entryPerimeter=1;"
        )
    edge = ET.SubElement(
        graph,
        "mxCell",
        {
            "id": edge_id,
            "value": value,
            "style": style,
            "edge": "1",
            "parent": "1",
            "source": source,
            "target": target,
        },
    )
    geometry_attrs = {"relative": "1", "as": "geometry"}
    if label_position:
        geometry_attrs["x"] = str(label_position[0])
        geometry_attrs["y"] = str(label_position[1])
    geometry = ET.SubElement(edge, "mxGeometry", geometry_attrs)
    if points:
        arr = ET.SubElement(geometry, "Array", {"as": "points"})
        for x, y in points:
            ET.SubElement(arr, "mxPoint", {"x": str(x), "y": str(y)})
    return edge


def build_corrected(original: Path, output: Path) -> None:
    tree = ET.parse(original)
    mxfile = tree.getroot()
    diagram = mxfile.find("diagram")
    if diagram is None:
        raise ValueError("No diagram page found")
    model = diagram.find("mxGraphModel")
    if model is None:
        raise ValueError("No mxGraphModel found")
    old_root = model.find("root")
    if old_root is None:
        raise ValueError("No graph root found")

    # Preserve the original file, page id and page container. Replace only the invalid
    # graph contents with the proposal-corrected use-case model.
    new_root = ET.Element("root")
    ET.SubElement(new_root, "mxCell", {"id": "0"})
    ET.SubElement(new_root, "mxCell", {"id": "1", "parent": "0"})
    model.remove(old_root)
    model.insert(0, new_root)
    diagram.set("name", "AgentPay - Nexus Use Case Diagram")
    model.attrib.update(
        {
            "dx": "2000",
            "dy": "1800",
            "grid": "1",
            "gridSize": "10",
            "guides": "1",
            "tooltips": "1",
            "connect": "1",
            "arrows": "1",
            "fold": "1",
            "page": "1",
            "pageScale": "1",
            "pageWidth": "2000",
            "pageHeight": "1800",
            "math": "0",
            "shadow": "0",
        }
    )

    boundary_style = (
        "rounded=0;whiteSpace=wrap;html=1;container=0;collapsible=0;"
        "verticalAlign=top;align=center;spacingTop=14;fontSize=20;fontStyle=1;"
        "strokeWidth=2;fillColor=none;"
    )
    actor_style = (
        "shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;"
        "outlineConnect=0;fontSize=14;fontStyle=1;"
    )
    use_case_style = (
        "ellipse;whiteSpace=wrap;html=1;shapeInside=1;align=center;verticalAlign=middle;"
        "fontSize=14;spacing=10;strokeWidth=1.5;fillColor=#ffffff;"
    )
    support_style = use_case_style + "fillColor=#f5f5f5;"
    outcome_style = use_case_style + "fillColor=#fff2cc;strokeColor=#d6b656;"
    admin_style = use_case_style + "fillColor=#e1d5e7;strokeColor=#9673a6;"

    add_vertex(
        new_root,
        "system_boundary",
        "AgentPay - Nexus",
        boundary_style,
        250,
        60,
        1600,
        1660,
    )

    add_vertex(new_root, "actor_shopper", "Shopper", actor_style, 65, 560, 50, 90)
    add_vertex(
        new_root,
        "actor_admin",
        "Administrator /<br>Authorized Team Member",
        actor_style,
        55,
        1450,
        60,
        100,
    )

    # User-facing goals retained from the original where proposal-supported.
    add_vertex(
        new_root,
        "uc_auth",
        "Access Role-Appropriate Functions<br>with Mock Identity",
        use_case_style,
        330,
        120,
        360,
        70,
    )
    add_vertex(new_root, "uc_find", "Find Products", use_case_style, 330, 260, 330, 65)
    add_vertex(
        new_root,
        "uc_submit",
        "Submit Shopping Request",
        support_style,
        330,
        370,
        330,
        65,
    )
    add_vertex(
        new_root,
        "uc_progress",
        "View Request, Checkout &amp;<br>Payment Progress",
        use_case_style,
        330,
        480,
        330,
        70,
    )
    add_vertex(
        new_root,
        "uc_review",
        "Review Checkout &amp; Decide Purchase",
        use_case_style,
        330,
        640,
        360,
        70,
    )
    add_vertex(
        new_root,
        "uc_display_terms",
        "Display Exact Checkout Terms",
        support_style,
        330,
        760,
        350,
        65,
    )
    add_vertex(
        new_root,
        "uc_receive_result",
        "Receive Payment Result<br>&amp; Receipt on Success",
        use_case_style,
        330,
        1250,
        350,
        75,
    )
    add_vertex(
        new_root,
        "uc_monitor",
        "Monitor Transaction Timelines,<br>Verification, Errors &amp; Service Health",
        admin_style,
        330,
        1450,
        390,
        80,
    )
    add_vertex(
        new_root,
        "uc_demo_admin",
        "Reset Mock Data &amp;<br>Prepare Demo Scenarios",
        admin_style,
        330,
        1580,
        360,
        75,
    )

    # Proposal-supported merchant and checkout behavior.
    add_vertex(new_root, "uc_discover", "Discover Products", support_style, 780, 260, 330, 65)
    add_vertex(new_root, "uc_checkout", "Create Checkout", use_case_style, 780, 390, 330, 65)
    add_vertex(
        new_root,
        "uc_validate_terms",
        "Validate Price &amp; Inventory",
        support_style,
        780,
        500,
        330,
        65,
    )
    add_vertex(
        new_root,
        "uc_checkout_mandate",
        "Create &amp; Sign Checkout Mandate",
        support_style,
        780,
        610,
        350,
        70,
    )

    # Proposal-supported secure-wallet, mandate and payment behavior.
    add_vertex(
        new_root,
        "uc_process_approved",
        "Process Approved Purchase",
        use_case_style,
        780,
        760,
        340,
        70,
    )
    add_vertex(
        new_root,
        "uc_payment_mandate",
        "Create &amp; Sign Payment Mandate",
        support_style,
        1230,
        680,
        360,
        70,
    )
    add_vertex(new_root, "uc_verify", "Verify Mandates", support_style, 1230, 800, 340, 65)
    add_vertex(
        new_root,
        "uc_execute",
        "Execute Mock Payment<br>(Account, Balance, Limits &amp; Idempotency)",
        support_style,
        1230,
        920,
        390,
        80,
    )
    add_vertex(
        new_root,
        "uc_record_result",
        "Record Decision &amp; Return<br>Receipt or Structured Result",
        support_style,
        1230,
        1045,
        390,
        80,
    )
    add_vertex(
        new_root,
        "uc_complete_order",
        "Complete Order &amp; Update Inventory",
        outcome_style,
        1230,
        1175,
        380,
        70,
    )
    add_vertex(
        new_root,
        "uc_safe_failure",
        "Return Safe Rejection<br>or Pending Result",
        outcome_style,
        780,
        1035,
        350,
        75,
    )
    add_vertex(
        new_root,
        "uc_audit",
        "Record Structured Audit Events",
        support_style,
        780,
        1360,
        360,
        70,
    )

    # Actor associations: solid, non-directional UML associations.
    add_edge(new_root, "assoc_shopper_auth", "actor_shopper", "uc_auth", points=[(210, 605), (210, 155)])
    add_edge(new_root, "assoc_shopper_find", "actor_shopper", "uc_find", points=[(225, 605), (225, 292)])
    add_edge(new_root, "assoc_shopper_progress", "actor_shopper", "uc_progress")
    add_edge(new_root, "assoc_shopper_review", "actor_shopper", "uc_review")
    add_edge(new_root, "assoc_shopper_result", "actor_shopper", "uc_receive_result", points=[(200, 605), (200, 1288)])

    add_edge(new_root, "assoc_admin_auth", "actor_admin", "uc_auth", points=[(185, 1500), (185, 155)])
    add_edge(new_root, "assoc_admin_monitor", "actor_admin", "uc_monitor")
    add_edge(
        new_root,
        "assoc_admin_demo",
        "actor_admin",
        "uc_demo_admin",
        points=[(210, 1500), (210, 1618)],
    )

    # Mandatory reused behavior.
    add_edge(
        new_root,
        "inc_find_submit",
        "uc_find",
        "uc_submit",
        "&lt;&lt;include&gt;&gt;",
        kind="include",
        ports=(0.5, 1, 0.5, 0),
    )
    add_edge(
        new_root,
        "inc_find_discover",
        "uc_find",
        "uc_discover",
        "&lt;&lt;include&gt;&gt;",
        kind="include",
        ports=(1, 0.5, 0, 0.5),
    )
    add_edge(
        new_root,
        "inc_checkout_validate",
        "uc_checkout",
        "uc_validate_terms",
        "&lt;&lt;include&gt;&gt;",
        kind="include",
        ports=(0.5, 1, 0.5, 0),
    )
    add_edge(
        new_root,
        "ext_checkout_find",
        "uc_checkout",
        "uc_find",
        "&lt;&lt;extend&gt;&gt;<br>[product selected]",
        kind="extend",
        ports=(0, 0.5, 1, 0.5),
        points=[(730, 422), (730, 292)],
        label_position=(0.0, -18),
    )
    add_edge(
        new_root,
        "inc_process_checkout_mandate",
        "uc_process_approved",
        "uc_checkout_mandate",
        "&lt;&lt;include&gt;&gt;",
        kind="include",
        ports=(0.5, 0, 0.5, 1),
    )
    add_edge(
        new_root,
        "inc_review_terms",
        "uc_review",
        "uc_display_terms",
        "&lt;&lt;include&gt;&gt;",
        kind="include",
        ports=(0.5, 1, 0.5, 0),
    )
    add_edge(
        new_root,
        "inc_process_mandate",
        "uc_process_approved",
        "uc_payment_mandate",
        "&lt;&lt;include&gt;&gt;",
        kind="include",
        ports=(1, 0.35, 0, 0.5),
    )
    add_edge(
        new_root,
        "inc_process_verify",
        "uc_process_approved",
        "uc_verify",
        "&lt;&lt;include&gt;&gt;",
        kind="include",
        ports=(1, 0.65, 0, 0.5),
    )
    add_edge(
        new_root,
        "inc_execute_result",
        "uc_execute",
        "uc_record_result",
        "&lt;&lt;include&gt;&gt;",
        kind="include",
        ports=(0.5, 1, 0.5, 0),
    )
    add_edge(
        new_root,
        "inc_process_audit",
        "uc_process_approved",
        "uc_audit",
        "&lt;&lt;include&gt;&gt;",
        kind="include",
        ports=(0, 0.65, 0, 0.5),
        points=[(740, 805), (740, 1395)],
        label_position=(0.55, -14),
    )

    # Conditional behavior. The arrow points to the complete base use case.
    add_edge(
        new_root,
        "ext_process_review",
        "uc_process_approved",
        "uc_review",
        "&lt;&lt;extend&gt;&gt;<br>[approved]",
        kind="extend",
        ports=(0, 0.35, 1, 0.65),
    )
    add_edge(
        new_root,
        "ext_execute_verify",
        "uc_execute",
        "uc_verify",
        "&lt;&lt;extend&gt;&gt;<br>[mandates valid]",
        kind="extend",
        ports=(0.5, 0, 0.5, 1),
    )
    add_edge(
        new_root,
        "ext_order_execute",
        "uc_complete_order",
        "uc_execute",
        "&lt;&lt;extend&gt;&gt;<br>[authorized]",
        kind="extend",
        ports=(1, 0.5, 1, 0.5),
        points=[(1680, 1210), (1680, 960)],
    )
    add_edge(
        new_root,
        "ext_failure_verify",
        "uc_safe_failure",
        "uc_verify",
        "&lt;&lt;extend&gt;&gt;<br>[mandate invalid]",
        kind="extend",
        ports=(1, 0.3, 0, 0.5),
        label_position=(-0.1, -22),
    )
    add_edge(
        new_root,
        "ext_failure_execute",
        "uc_safe_failure",
        "uc_execute",
        "&lt;&lt;extend&gt;&gt;<br>[declined / duplicate / pending]",
        kind="extend",
        ports=(1, 0.7, 0, 0.5),
        label_position=(0.1, 22),
    )

    output.parent.mkdir(parents=True, exist_ok=True)
    ET.indent(tree, space="  ")
    tree.write(output, encoding="utf-8", xml_declaration=False)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: correct_use_case_drawio.py ORIGINAL OUTPUT")
    build_corrected(Path(sys.argv[1]), Path(sys.argv[2]))
