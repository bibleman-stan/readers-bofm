"""Diff two BOFM-EP-1 site lists (validate_ep_01_according_to_ud.py --verbose output, BOFM_FULL_REPORT=1)
taken on the same published text: identity = book + the verse of the matrix line + matrix form + NP form
(parse sentence numbers dropped; they differ between parses).

    py -3 5-machinery/scripts/ep01_site_diff.py <listing A> <listing B>
"""
import re, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from violation_diff import Anchor, DEPLOYED  # noqa: E402

REC = re.compile(r"^\s*\[([\w-]+)\] sent=\d+ matrix='([^']*)' \(lemma=[^)]*\) L(\d+) / NP='([^']*)' \(lemma=[^)]*\) L(\d+)\s+\[([^\]]+)\]")
anc = Anchor(DEPLOYED)


def sites(path):
    out = Counter()
    for ln in Path(path).read_text(encoding="utf-8").splitlines():
        m = REC.match(ln)
        if m:
            b, mf, ml, nf, nl, cls = m.groups()
            out[f"{anc.at(b, int(ml))} | {mf} … according to … {nf} | {cls.split(':')[0]}"] += 1
    return out


a, b = sites(sys.argv[1]), sites(sys.argv[2])
print(f"A {sum(a.values())} sites, B {sum(b.values())} sites; in both {sum((a & b).values())}; "
      f"only A {sum((a - b).values())}; only B {sum((b - a).values())}")
for tag, c in (("only A", a - b), ("only B", b - a)):
    print(f"\n{tag}:")
    for k in sorted(c.elements()):
        print("  " + k)


def by_site(c):                                     # verse + NP, matrix ignored (the parses attach differently)
    out = Counter()
    for k, n in c.items():
        v, mid, _cls = k.split(" | ")
        out[f"{v} | {mid.split(' … ')[-1]}"] += n
    return out


sa, sb = by_site(a), by_site(b)
print(f"\nby verse + NP (matrix ignored): in both {sum((sa & sb).values())}; only A {sum((sa - sb).values())}; "
      f"only B {sum((sb - sa).values())}")
print("only A: " + "; ".join(sorted((sa - sb).elements())))
