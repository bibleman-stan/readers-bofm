"""Q3: at which commit did each currently defective sentence first become defective, and which
lever-2 class does that commit carry? Also: crossing arcs (non-projectivity) introduced, as a
softer malformation signal, counted base vs live."""
import json
from collections import Counter, defaultdict
from common import BOOKS, CHAIN, load_book, SCR, ID, HEAD, DEPREL, UPOS
from treecheck import check_sentence, self_test

self_test()
rows = json.loads((SCR / "treecheck_work.json").read_text(encoding="utf-8"))
first = Counter()
kind_by_commit = defaultdict(Counter)
detail = []
for book, verse, si, ns, flags in rows:
    intro = None
    for c, label in CHAIN[1:]:
        sents = load_book(c, book)[verse]
        if any(check_sentence(s) for s in sents):
            intro = (c, label)
            break
    first[intro] += 1
    kind = "interleaved" if flags.get("interleaved") else "head0_not_root_label" if flags.get("head0_not_root_label") else "root_label_with_head" if flags.get("root_label_with_head") else "other"
    kind_by_commit[intro][kind] += 1
    detail.append((book, verse, kind, intro[0] if intro else None))
print("currently defective sentences, by the commit at which the verse first shows any defect:")
for (c, label), n in sorted(first.items(), key=lambda x: [k[0] for k in CHAIN].index(x[0][0])):
    print(f"   {c} {label:38} {n:3d}  {dict(kind_by_commit[(c, label)])}")
(SCR / "damage_detail.json").write_text(json.dumps(detail), encoding="utf-8")


def crossings(sent):
    arcs = [(min(t[ID], t[HEAD]), max(t[ID], t[HEAD])) for t in sent if t[HEAD] and t[UPOS] != "PUNCT"]
    n = 0
    for i, (a, b) in enumerate(arcs):
        for (c, d) in arcs[i + 1:]:
            if a < c < b < d or c < a < d < b:
                n += 1
    return n


assert crossings([[1, 3, "x", "N"], [2, 4, "x", "N"], [3, 0, "root", "V"], [4, 3, "x", "N"]]) == 1   # known-bad: one crossing
assert crossings([[1, 2, "x", "N"], [2, 0, "root", "V"], [3, 2, "x", "N"]]) == 0                         # known-good
for c in ("45278ed", "WORK"):
    tot = sents_with = 0
    for b in BOOKS:
        for v, sents in load_book(c, b).items():
            for s in sents:
                k = crossings(s)
                tot += k
                sents_with += k > 0
    print(f"[{c}] crossing arc pairs (punct ignored): {tot}; sentences with at least one: {sents_with}")
