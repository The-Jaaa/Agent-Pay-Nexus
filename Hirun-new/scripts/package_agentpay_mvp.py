from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


root = Path(__file__).resolve().parents[1]
source = root / "agentpay-nexus"
destinations = [
    root / "output" / "AgentPay_Nexus_Full_Stack_MVP_2026-10-22.zip",
    Path.home() / "Downloads" / "AgentPay_Nexus_Full_Stack_MVP_2026-10-22.zip",
]
excluded_dirs = {"node_modules", "dist", "__pycache__", ".pytest_cache", ".venv"}
excluded_suffixes = {".pyc", ".db", ".tsbuildinfo"}

for destination in destinations:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(destination, "w", ZIP_DEFLATED) as archive:
        for path in sorted(source.rglob("*")):
            relative = path.relative_to(source)
            if not path.is_file() or any(part in excluded_dirs for part in relative.parts):
                continue
            if path.suffix in excluded_suffixes or path.name == ".env":
                continue
            archive.write(path, Path("AgentPay_Nexus") / relative)
    print(destination)
