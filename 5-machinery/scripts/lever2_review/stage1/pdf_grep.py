"""Extract a PDF's text per page (cached) and grep it. Usage: pdf_grep.py <pdf> <regex> [context_chars]"""
import sys, re, json
from pathlib import Path
SCR = Path(__file__).resolve().parent
pdf = Path(sys.argv[1])
cache = SCR / (pdf.stem + ".pages.json")
if cache.exists():
    pages = json.loads(cache.read_text(encoding="utf-8"))
else:
    try:
        import fitz
        doc = fitz.open(str(pdf))
        pages = [p.get_text() for p in doc]
    except ImportError:
        from pypdf import PdfReader
        pages = [(p.extract_text() or "") for p in PdfReader(str(pdf)).pages]
    cache.write_text(json.dumps(pages), encoding="utf-8")
rx = re.compile(sys.argv[2], re.I)
ctx = int(sys.argv[3]) if len(sys.argv) > 3 else 300
print(f"{pdf.name}: {len(pages)} pdf pages")
for i, t in enumerate(pages, 1):
    t1 = re.sub(r"\s+", " ", t)
    for m in rx.finditer(t1):
        s = max(0, m.start() - ctx)
        print(f"--- pdf page {i}: ...{t1[s:m.end() + ctx]}...")
