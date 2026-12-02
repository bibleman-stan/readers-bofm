"""Compare in-memory lines (live vs pre-June parse) and the published v5 files.
Also: lines holding an internal sentence stop + capital; which verses are PDS-merged; pinned verses."""
import json, re
from collections import Counter
from h_common import *
from h_lines import split_verses

L = json.loads((HERE / "h_lines_live.json").read_text(encoding="utf-8"))
B = json.loads((HERE / "h_lines_base.json").read_text(encoding="utf-8"))
PUB = {}
for b in BOOKS:
    stem = b.replace("-", "_")
    if stem[0].isdigit():
        stem = stem[0] + "_" + stem[1:]
    f = [p for p in (REPO / "data/text-files/v5-published").glob(f"*-{stem}-2020-sb-v5.txt")]
    assert len(f) == 1, (b, f)
    PUB[b] = split_verses(f[0].read_text(encoding="utf-8").splitlines())

# known-good / known-bad for the comparator: exact (no strip) and whitespace-insensitive
def same_exact(a, b): return a == b
def same_ws(a, b): return [x.strip() for x in a] == [x.strip() for x in b]
assert same_exact(["a b"], ["a b"]) and not same_exact(["a b"], ["a b "]) and same_ws(["a b"], ["a b "])
assert not same_ws(["a", "b"], ["a b"])

pv = sum(len(v) for v in PUB.values())
ex = ws = 0; miss_gen = miss_pub = 0; pl = 0
for b in BOOKS:
    for v, ls in PUB[b].items():
        pl += len(ls)
        g = L[b].get(v)
        if g is None:
            miss_gen += 1; continue
        ex += same_exact(ls, g); ws += same_ws(ls, g)
    miss_pub += len(set(L[b]) - set(PUB[b]))
print(f"published verses {pv}, lines {pl}; live-generate exact-equal {ex}, whitespace-equal {ws}; "
      f"in pub not gen {miss_gen}; in gen not pub {miss_pub}")
print("verse total in v0 (generate):", sum(len(L[b]) for b in BOOKS))

nb = sum(len(x) for b in BOOKS for x in B[b].values()); nl = sum(len(x) for b in BOOKS for x in L[b].values())
diff = {}
for b in BOOKS:
    for v in L[b]:
        if B[b].get(v) != L[b][v]:
            diff[(b, v)] = (len(B[b].get(v, [])), len(L[b][v]))
more = sum(1 for a, c in diff.values() if c > a); fewer = sum(1 for a, c in diff.values() if c < a)
print(f"lines base {nb}; live {nl}; verses differing {len(diff)} (live more {more}, fewer {fewer}, same count {len(diff) - more - fewer})")

# pinned verses (overrides) -- the parse cannot reach their lines except via the frame split
import sys
sys.path.insert(0, str(REPO / "5-machinery" / "scripts"))
ov = json.loads((REPO / "data/text-files/v4-editorial/overrides.json").read_text(encoding="utf-8"))
print("overrides.json top-level type:", type(ov).__name__, "size:", len(ov))

# lines holding an internal sentence stop followed by a capitalised word
STOP = re.compile(r"[.?!]\s+[\"'(]?[A-Z]")
assert STOP.search("things. And thus") and not STOP.search("things, and thus") and not STOP.search("O Lord. ")
edits = json.load(open(HERE / "h_edits_cls.json"))
pdsv = {(e["book"], e["cv"]) for e in edits if e.get("cls") == "PDS"}
def two_sent(D):
    return {(b, v) for b in BOOKS for v, ls in D[b].items() if any(STOP.search(x) for x in ls)}
tb, tl = two_sent(B), two_sent(L)
only = tl - tb
print(f"verses with a stop+capital inside a line: base {len(tb)}, live {len(tl)}; live-only {len(only)}; of those PDS-merged {len(only & pdsv)}")
print("   live-only:", sorted(only))
# 3 Ne 27:14 and 4 Ne 1:41
for k in (("3nephi", "27:14"), ("4nephi", "1:41")):
    print(k, "\n  BASE:", B[k[0]][k[1]], "\n  LIVE:", L[k[0]][k[1]])
json.dump({f"{b} {v}": d for (b, v), d in diff.items()}, open(HERE / "h_lines_diff.json", "w"))
