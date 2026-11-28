"""Statement coverage of the Shopping Agent code (NFR-09 target: at least 75%).

Run from backend/:
    python -m coverage run --branch -m pytest -q
    python scripts/coverage_shopping_agent.py

Counts app/intent.py, app/llm_intent.py and the Shopping Agent section of app/main.py
(from the "# Jayalath" marker to the "# Dahamsa" marker). Exits with code 1 below the target.
"""
import json
import subprocess
import sys
from pathlib import Path

TARGET = 75.0
BACKEND = Path(__file__).resolve().parents[1]


def main() -> int:
    report = BACKEND / "coverage-shopping-agent.json"
    subprocess.run([sys.executable, "-m", "coverage", "json", "-q", "-o", str(report)], cwd=BACKEND, check=True)
    data = json.loads(report.read_text())["files"]
    report.unlink()
    rows = []
    for name in ("app/intent.py", "app/llm_intent.py"):
        summary = data[name]["summary"]
        rows.append((name, summary["covered_lines"], summary["num_statements"], data[name]["missing_lines"]))
    source = (BACKEND / "app/main.py").read_text().splitlines()
    start = next(i for i, line in enumerate(source, 1) if line.startswith("# Jayalath"))
    end = next(i for i, line in enumerate(source, 1) if line.startswith("# Dahamsa"))
    main_py = data["app/main.py"]
    covered = [line for line in main_py["executed_lines"] if start <= line < end]
    missing = [line for line in main_py["missing_lines"] if start <= line < end]
    rows.append((f"app/main.py (Shopping Agent, lines {start}-{end - 1})", len(covered), len(covered) + len(missing), missing))
    total_covered = sum(row[1] for row in rows)
    total = sum(row[2] for row in rows)
    for name, hit, count, miss in rows:
        print(f"{name:52} {hit:4}/{count:<4} {100 * hit / count:5.1f}%   missing: {miss}")
    percent = 100 * total_covered / total
    print(f"{'Shopping Agent total':52} {total_covered:4}/{total:<4} {percent:5.1f}%   (target {TARGET:.0f}%)")
    return 0 if percent >= TARGET else 1


if __name__ == "__main__":
    raise SystemExit(main())
