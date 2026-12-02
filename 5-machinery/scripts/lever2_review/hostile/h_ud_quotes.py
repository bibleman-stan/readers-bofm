"""Verify the UD-paper quotations against the PDF on disk (own extraction)."""
import re, sys
PDF = r"C:\Users\bibleman\work\atu-nlp-wiki\raw\DeMarneffe-2021.pdf"
try:
    import pypdf
    r = pypdf.PdfReader(PDF)
    pages = [p.extract_text() or "" for p in r.pages]
except ImportError:
    import fitz
    pages = [p.get_text() for p in fitz.open(PDF)]


def norm(s):
    s = s.replace("\ufb01", "fi").replace("\ufb02", "fl").replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    s = re.sub(r"-\s*\n\s*", "", s)
    return re.sub(r"\s+", " ", s).lower()


NP = [norm(p) for p in pages]


def printed(i):
    # first standalone 3-digit number in page header/footer
    m = re.findall(r"(?m)^\s*(\d{3})\s*$", pages[i])
    return m[0] if m else "?"


Q = {
    "series": "the first conjunct in the linear order is by convention always treated as the parent of all other conjuncts",
    "parataxis": "whether or not there is punctuation",
    "parataxis2": "placed side by side without any explicit coordination or subordination",
    "ccomp": "clausal complement of a verb or adjective without an obligatorily controlled subject",
    "andthey": "and they left",
    "zz-phantom": "the parse is always projective in every treebank",  # must NOT be found
}
found = {}
for k, q in Q.items():
    hits = [(i, printed(i)) for i, p in enumerate(NP) if norm(q) in p]
    found[k] = hits
    print(f"{k:12} {hits}")
assert found["series"], "known-present quote not found: extractor broken"
assert not found["zz-phantom"], "phantom quote found: matcher broken"
if len(sys.argv) > 1:
    for i in map(int, sys.argv[1:]):
        print(f"---- pdf page index {i} (printed {printed(i)})\n", pages[i][:4000])
