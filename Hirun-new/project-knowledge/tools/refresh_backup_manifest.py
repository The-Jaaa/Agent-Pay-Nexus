"""Refresh intended Git file hashes after an append-only archive update."""
from __future__ import annotations

import hashlib
import json
import pathlib
import subprocess

ROOT = pathlib.Path(__file__).resolve().parents[2]
PATH = ROOT / "project-knowledge/evidence/backup-file-manifest.json"
MUTABLE = {
    "project-knowledge/COMPLETION_REPORT.md",
    "project-knowledge/evidence/BACKUP_VERIFICATION.md",
    "project-knowledge/evidence/backup-file-manifest.json",
    "project-knowledge/evidence/privacy-scan.json",
}


def main() -> None:
    output = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
        cwd=ROOT, check=True, capture_output=True,
    ).stdout.decode("utf-8")
    paths = sorted(set(output.split("\0")) - {""})
    files = []
    for rel in paths:
        path = ROOT / rel
        if rel in MUTABLE:
            files.append({
                "path": rel,
                "sha256": None,
                "note": "Self-referential/mutable verification report; exact bytes verified through Git object IDs",
            })
        else:
            data = path.read_bytes()
            files.append({"path": rel, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()})
    manifest = {
        "intended_git_files": len(paths),
        "files": files,
        "excluded_local_originals": "project-knowledge/local-only/ is intentionally not in Git",
        "line_endings": "Root .gitattributes disables newline conversion for byte fidelity",
        "refreshed_local_date": "2026-11-09",
    }
    PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"intended_git_files": len(paths), "hashed": len(paths) - len(MUTABLE)}))


if __name__ == "__main__":
    main()
