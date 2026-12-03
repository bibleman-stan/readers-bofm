"""Tree-validity gate for a proposed parse overlay (a61's gate): apply a61 then the overlay to the BoFM
parse and check every touched sentence - one root, no cycle, every head in the sentence. Writes the
overlay's valid subset next to it (<name>.valid.json) and lists the refused corrections.
    PYTHONPATH=../atu-method python 5-machinery/scripts/overlay_validity.py <overlay.json>"""
import sys, io, json, os, contextlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import seam_sim as ss, bofm_generate as g

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
src = Path(sys.argv[1])
corr = json.loads(src.read_text(encoding="utf-8"))["corrections"]


def valid(snt):
    toks = {int(t.id): t for t in snt if str(t.id).isdigit()}
    roots = [k for k, t in toks.items() if int(t.head or 0) == 0]
    if len(roots) != 1 or any(int(t.head or 0) not in toks and int(t.head or 0) != 0 for t in toks.values()):
        return False
    for k in toks:
        seen, j = set(), k
        while j != 0:
            if j in seen:
                return False
            seen.add(j); j = int(toks[j].head or 0)
    return True


keep, refused = [], []
by_book = {}
for c in corr:
    by_book.setdefault(c["case"].split()[0], []).append(c)
for book, cs in by_book.items():
    with contextlib.redirect_stderr(io.StringIO()):
        parsed = g.parse_book(book)
    ss.apply_a61(book, parsed)
    for c in cs:
        cv = tuple(int(x) for x in c["case"].split()[1].split(":"))
        snt = parsed[cv][c["sent"]]
        tok = next(t for t in snt if str(t.id).isdigit() and int(t.id) == c["id"])
        assert (tok.form or "") == c["form"], c
        old = (tok.head, tok.deprel)
        tok.head, tok.deprel = str(c["head"]), c["deprel"]
        if valid(snt):
            keep.append(c)
        else:
            tok.head, tok.deprel = old
            refused.append(c)
out = src.with_suffix(".valid.json")
out.write_text(json.dumps({"about": "tree-valid subset of " + src.name, "corrections": keep}, indent=1, ensure_ascii=False),
               encoding="utf-8")
print(f"{len(keep)} valid, {len(refused)} refused (cycle, root or head outside the sentence) -> {out}")
for c in refused[:10]:
    print("  refused:", c["case"], c["form"], "->", c["head"])
