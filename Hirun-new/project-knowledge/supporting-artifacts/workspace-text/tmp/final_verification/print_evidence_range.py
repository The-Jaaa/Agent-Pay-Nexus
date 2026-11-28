from pathlib import Path
import sys

p = Path(r"C:\Users\USER\Documents\ChatGPT\proj\tmp\final_verification\evidence.txt")
lines = p.read_text(encoding="cp1252").splitlines()
start = int(sys.argv[1])
end = int(sys.argv[2])
for i in range(start, min(end, len(lines))):
    print(f"{i+1}: {lines[i]}")
