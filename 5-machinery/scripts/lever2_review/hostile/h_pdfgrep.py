import pypdf, re, sys
r = pypdf.PdfReader(r"C:\Users\bibleman\work\atu-nlp-wiki\raw\DeMarneffe-2021.pdf")
pat = re.compile(sys.argv[1], re.I)
for i, p in enumerate(r.pages):
    t = re.sub(r"\s+", " ", p.extract_text() or "")
    for m in pat.finditer(t):
        sys.stdout.buffer.write(f"[{i}] ...{t[max(0, m.start() - 300):m.end() + 300]}...\n\n".encode("utf-8"))
