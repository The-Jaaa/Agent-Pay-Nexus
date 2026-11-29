"""Statement coverage of the Shopping Agent code (NFR-09 target: at least 75%).

Run from backend/:
    python -m coverage run --branch -m pytest -q
    python scripts/coverage_shopping_agent.py

Counts every file in app/shopping_agent/. Exits with code 1 below the target.
"""
import json
import subprocess
import sys
from pathlib import Path

TARGET = 75.0
BACKEND = Path(__file__).resolve().parents[1]
PACKAGE = "app/shopping_agent/"


def main() -> int:
    report = BACKEND / "coverage-shopping-agent.json"
    subprocess.run([sys.executable, "-m", "coverage", "json", "-q", "-o", str(report)], cwd=BACKEND, check=True)
    files = json.loads(report.read_text())["files"]
    report.unlink()
    rows = [(name, data["summary"]["covered_lines"], data["summary"]["num_statements"], data["missing_lines"])
            for name, data in sorted(files.items()) if name.replace("\\", "/").startswith(PACKAGE)]
    if not rows:
        print("No coverage data for app/shopping_agent/; run the tests under coverage first.")
        return 1
    for name, hit, count, miss in rows:
        print(f"{name:40} {hit:4}/{count:<4} {100 * hit / count if count else 100:5.1f}%   missing: {miss}")
    covered, total = sum(row[1] for row in rows), sum(row[2] for row in rows)
    percent = 100 * covered / total
    print(f"{'Shopping Agent total':40} {covered:4}/{total:<4} {percent:5.1f}%   (target {TARGET:.0f}%)")
    return 0 if percent >= TARGET else 1


if __name__ == "__main__":
    raise SystemExit(main())
