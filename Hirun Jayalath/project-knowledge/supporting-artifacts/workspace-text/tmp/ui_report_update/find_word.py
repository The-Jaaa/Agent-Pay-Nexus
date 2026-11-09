from pathlib import Path
for root in [Path(r"C:\Program Files"),Path(r"C:\Program Files (x86)")]:
    for p in root.rglob('WINWORD.EXE'):
        print(p)
