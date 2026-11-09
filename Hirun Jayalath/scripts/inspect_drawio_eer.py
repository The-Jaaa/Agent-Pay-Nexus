from __future__ import annotations

import html
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path


def clean(value: str | None) -> str:
    value = html.unescape(value or "")
    value = re.sub(r"<br\s*/?>", " | ", value, flags=re.I)
    value = re.sub(r"<[^>]+>", "", value)
    return re.sub(r"\s+", " ", value).strip()


def main() -> None:
    path = Path(sys.argv[1])
    root = ET.parse(path).getroot()
    print("PAGES")
    for diagram in root.findall("diagram"):
        print(f"- {diagram.get('name')} [{diagram.get('id')}]")

    cells = root.findall(".//mxCell")
    user_objects = root.findall(".//UserObject")
    print(f"\nCOUNTS user_objects={len(user_objects)} cells={len(cells)} "
          f"vertices={sum(c.get('vertex') == '1' for c in cells)} "
          f"edges={sum(c.get('edge') == '1' for c in cells)}")

    by_parent: dict[str, list[ET.Element]] = defaultdict(list)
    for cell in cells:
        if cell.get("parent"):
            by_parent[cell.get("parent")].append(cell)

    print("\nUSER OBJECTS")
    for obj in user_objects:
        obj_id = obj.get("id") or ""
        label = clean(obj.get("label"))
        cell = obj.find("mxCell")
        geo = cell.find("mxGeometry") if cell is not None else None
        xywh = ""
        if geo is not None:
            xywh = f"x={geo.get('x')} y={geo.get('y')} w={geo.get('width')} h={geo.get('height')}"
        print(f"- {label} :: {obj_id} :: {xywh}")

    print("\nEDGES")
    user_by_cell_identity = {}
    for obj in user_objects:
        embedded = obj.find("mxCell")
        if embedded is not None:
            user_by_cell_identity[id(embedded)] = obj
    for cell in cells:
        if cell.get("edge") != "1":
            continue
        wrapper = user_by_cell_identity.get(id(cell))
        wrapper_label = clean(wrapper.get("label")) if wrapper is not None else ""
        print(
            f"- id={cell.get('id')} source={cell.get('source')} target={cell.get('target')} "
            f"label={wrapper_label!r} value={clean(cell.get('value'))!r} style={cell.get('style')!r}"
        )

    print("\nENTITY ATTRIBUTE ROWS")
    entity_objects = [o for o in user_objects if (o.find("mxCell") is not None and o.find("mxCell").get("vertex") == "1")]
    for obj in entity_objects:
        obj_id = obj.get("id") or ""
        label = clean(obj.get("label"))
        descendants: list[ET.Element] = []
        queue = [obj_id]
        seen = set(queue)
        while queue:
            parent = queue.pop(0)
            for child in by_parent.get(parent, []):
                child_id = child.get("id")
                if child_id and child_id not in seen:
                    seen.add(child_id)
                    queue.append(child_id)
                descendants.append(child)
        row_data = []
        for row in descendants:
            row_id = row.get("id")
            if not row_id:
                continue
            kids = by_parent.get(row_id, [])
            values = [clean(k.get("value")) for k in kids if clean(k.get("value"))]
            if len(values) >= 2:
                row_data.append(values)
        print(f"- {label}")
        for values in row_data:
            print("  * " + " | ".join(values))

    print("\nALL NONEMPTY VALUES")
    for cell in cells:
        value = clean(cell.get("value"))
        if value:
            print(f"- {cell.get('id')} parent={cell.get('parent')} :: {value}")


if __name__ == "__main__":
    main()
