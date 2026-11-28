from pypdf import PdfReader
from pathlib import Path
import sys
p=Path(sys.argv[1]); pages=[int(x) for x in sys.argv[2:]]; r=PdfReader(str(p))
for n in pages:
    print(f'\n===== PAGE {n} =====')
    print(r.pages[n-1].extract_text() or '')
