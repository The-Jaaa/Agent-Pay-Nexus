"""Check that secrets have no fallback and that services stay independent of HTTP."""

import ast
import os
import subprocess
import sys
from pathlib import Path

import pytest

from app.config import required_secret

BACKEND = Path(__file__).resolve().parents[1]
SERVICES = sorted((BACKEND / "app" / "services").glob("*_service.py"))


@pytest.mark.parametrize("value", [None, "", "   "])
def test_missing_or_blank_secret_is_refused(monkeypatch, value):
    if value is None:
        monkeypatch.delenv("ADMIN_TOKEN", raising=False)
    else:
        monkeypatch.setenv("ADMIN_TOKEN", value)
    with pytest.raises(RuntimeError, match="ADMIN_TOKEN is not set"):
        required_secret("ADMIN_TOKEN")


@pytest.mark.parametrize("name", ["ADMIN_TOKEN", "MERCHANT_SIGNING_SECRET", "TRUSTED_SURFACE_SIGNING_SECRET"])
def test_app_does_not_start_without_a_required_secret(name, tmp_path):
    env = {key: value for key, value in os.environ.items() if key != name}
    env["DATABASE_URL"] = f"sqlite:///{(tmp_path / 'startup.db').as_posix()}"
    start = "from fastapi.testclient import TestClient\nfrom app.main import app\nwith TestClient(app): pass"
    result = subprocess.run(
        [sys.executable, "-c", start], cwd=BACKEND, env=env, capture_output=True, text=True, timeout=60
    )
    assert result.returncode != 0
    assert f"{name} is not set" in result.stderr


@pytest.mark.parametrize("path", SERVICES, ids=lambda path: path.stem)
def test_services_do_not_import_the_http_layer(path):
    imported = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.ImportFrom):
            imported.update((node.module or "").split("."))
            imported.update(alias.name for alias in node.names)
        elif isinstance(node, ast.Import):
            imported.update(part for alias in node.names for part in alias.name.split("."))
    assert imported.isdisjoint({"routers", "transport", "fastapi"})
