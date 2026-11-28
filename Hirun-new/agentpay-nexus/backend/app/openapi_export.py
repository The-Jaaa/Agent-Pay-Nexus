"""Export the OpenAPI definition Choreo uses to build the managed API.

The Choreo endpoint is declared with basePath `/api` (see .choreo/component.yaml), so the
paths in the exported file are relative to `/api`. Run from the backend directory:

    python -m app.openapi_export
"""
from pathlib import Path

import yaml

from .main import app


def to_openapi_30(node):
    """FastAPI emits OpenAPI 3.1; API gateways commonly import 3.0. Convert the 3.1-only forms:
    `anyOf: [X, {type: null}]` -> X + `nullable: true`, and numeric exclusiveMinimum/Maximum ->
    `minimum`/`maximum` + boolean flag."""
    if isinstance(node, list):
        return [to_openapi_30(item) for item in node]
    if not isinstance(node, dict):
        return node
    node = dict(node)
    options = node.get("anyOf")
    if isinstance(options, list) and {"type": "null"} in options:
        rest = [option for option in options if option != {"type": "null"}]
        node.pop("anyOf")
        node.update(rest[0] if len(rest) == 1 else {"anyOf": rest})
        node["nullable"] = True
    for bound, plain in (("exclusiveMinimum", "minimum"), ("exclusiveMaximum", "maximum")):
        if isinstance(node.get(bound), (int, float)) and not isinstance(node.get(bound), bool):
            node[plain] = node[bound]
            node[bound] = True
    return {key: to_openapi_30(value) for key, value in node.items()}


def choreo_openapi() -> dict:
    spec = app.openapi()
    paths = {path[len("/api"):] or "/": item for path, item in spec["paths"].items() if path.startswith("/api")}
    return to_openapi_30({**spec, "openapi": "3.0.3", "paths": paths})


if __name__ == "__main__":
    target = Path(__file__).parents[1] / "openapi.yaml"
    target.write_text(yaml.safe_dump(choreo_openapi(), sort_keys=False, allow_unicode=True))
    print(f"Wrote {target}")
