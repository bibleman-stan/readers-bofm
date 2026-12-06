"""Every corpus word-form the archaic normalizer swaps before parsing, with the substitute and the
lemma the live parse gave it (data/parses/v0-cache-conllu). Feeds the lemma-kind-(a) fix in
bofm_generate.write_conllu (a swapped form must carry a lemma of its own word).

    py -3 5-machinery/scripts/normalizer_swap_inventory.py [--tsv out.tsv]
"""
import sys
from collections import Counter, defaultdict
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent.parent))   # build_book.py (the swap lexicon) lives at the repo root
from archaic_normalize import normalize  # noqa: E402

REPO = HERE.parent.parent
BOOKS = ["1nephi", "2nephi", "jacob", "enos", "jarom", "omni", "words-of-mormon", "mosiah",
         "alma", "helaman", "3nephi", "4nephi", "mormon", "ether", "moroni"]
lem = defaultdict(Counter)
for b in BOOKS:
    for ln in (REPO / "data/parses/v0-cache-conllu" / f"{b}.conllu").read_text(encoding="utf-8").splitlines():
        c = ln.split("\t")
        if len(c) == 10 and c[0].isdigit():
            f = c[1].lower()
            if normalize(f) .lower() != f:
                lem[f][(normalize(f).lower(), c[2], c[3])] += 1
rows = sorted(lem.items(), key=lambda kv: -sum(kv[1].values()))
print(f"{len(rows)} swapped types, {sum(sum(v.values()) for _, v in rows)} tokens")
out = ["form\tsubstitute\tlemma\tupos\tcount"]
for f, cnt in rows:
    for (sub, l, u), n in cnt.most_common():
        out.append(f"{f}\t{sub}\t{l}\t{u}\t{n}")
if "--tsv" in sys.argv:
    Path(sys.argv[sys.argv.index("--tsv") + 1]).write_text("\n".join(out) + "\n", encoding="utf-8")
print("\n".join(out[:1] + [r for r in out[1:] if not r.split("\t")[0].endswith(("eth", "est"))][:80]))
