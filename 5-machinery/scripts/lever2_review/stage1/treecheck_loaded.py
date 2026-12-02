"""Q3 part 2: the tree the generator actually USES = v0-cache + Skousen re-parse + load-time
parse_repair (bofm_generate.parse_book). Check it with the same detector, and say for each
defective sentence whether the raw cache sentence was already defective."""
import sys, io, contextlib
from collections import Counter
sys.path.insert(0, r"C:\Users\bibleman\repos\readers-bofm\5-machinery\scripts")
from common import BOOKS, load_book
from treecheck import check_sentence, self_test

self_test()
import bofm_generate as g

tot = Counter()
rows = []
nsent = 0
for book in BOOKS:
    with contextlib.redirect_stdout(io.StringIO()):
        parsed = g.parse_book(book)
    raw = load_book("WORK", book)
    for (c, v), sents in sorted(parsed.items()):
        rawsents = raw.get(f"{c}:{v}", [])
        for si, sent in enumerate(sents):
            nsent += 1
            as_list = [[int(t.id), int(t.head), t.deprel, t.upos, t.lemma, t.form, t.start, t.end] for t in sent]
            f = check_sentence(as_list)
            if not f:
                continue
            rawf = check_sentence(rawsents[si]) if si < len(rawsents) and len(rawsents) == len(sents) else {"raw-sentence-count-differs": True}
            origin = "same-defect-in-cache" if rawf == f else ("cache-clean->defect-after-load" if not rawf else "changed-by-load")
            rows.append((book, f"{c}:{v}", si, len(sents), f, origin))
            for k in f:
                tot[k] += 1
            tot["ANY"] += 1
print(f"[parse_book output] sentences={nsent} defective={tot['ANY']} :: " +
      ", ".join(f"{k}={v}" for k, v in sorted(tot.items()) if k != "ANY"))
print("origin:", dict(Counter(r[5] for r in rows)))
for r in rows:
    if r[5] != "same-defect-in-cache" or "cycle" in r[4] or "dup_ids" in r[4]:
        print("  ", r)
