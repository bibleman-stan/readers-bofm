"""Integrity of data/parses/llm-direct/<book>.conllu as a witness: for each sentence, do the token
FORMs spell the sentence's own '# text' line? Also tree well-formedness (one root, no cycle,
head in range)."""
import re
from collections import Counter
from common import REPO, BOOKS
from treecheck import check_sentence, self_test
self_test()
sq = lambda s: re.sub(r"\s+", "", s)
# known-good / known-bad for the text check
assert sq("And they left .") == sq("And they left.")
assert sq("I , Mormon , do make") != sq("And now I, Mormon, make")
tot = Counter()
print(f"{'book':16} {'sents':>6} {'text!=tokens':>12} {'bad-tree':>8}  tree-defects")
for book in BOOKS:
    sents, cur, text = [], [], None
    for ln in (REPO / "data/parses/llm-direct" / f"{book}.conllu").read_text(encoding="utf-8").splitlines() + [""]:
        if ln.startswith("# text = "):
            text = ln[9:]
        elif ln.startswith("#"):
            continue
        elif not ln.strip():
            if cur:
                sents.append((text, cur)); cur = []; text = None
        else:
            c = ln.split("\t")
            if len(c) >= 8 and c[0].isdigit():
                cur.append([int(c[0]), int(c[6]) if c[6].isdigit() else -99, c[7], c[3], c[2], c[1], 0, 0])
    mism = sum(1 for t, toks in sents if t is None or sq(t) != sq("".join(x[5] for x in toks)))
    defects = Counter()
    bad = 0
    for t, toks in sents:
        f = check_sentence(toks)
        if f:
            bad += 1
            for k in f: defects[k] += 1
    tot["s"] += len(sents); tot["m"] += mism; tot["b"] += bad
    print(f"{book:16} {len(sents):6d} {mism:12d} {bad:8d}  {dict(defects)}")
print(f"{'ALL':16} {tot['s']:6d} {tot['m']:12d} {tot['b']:8d}")
