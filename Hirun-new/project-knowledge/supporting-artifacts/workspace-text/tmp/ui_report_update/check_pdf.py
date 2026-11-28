from pathlib import Path
from pypdf import PdfReader
import sys
p=Path(sys.argv[1])
r=PdfReader(str(p))
print(p, len(r.pages))
