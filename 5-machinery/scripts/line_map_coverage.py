"""Per book: how many parse tokens line_mapping places on a published line, for one or more
CoNLL-U directories (the validators silently drop an unplaced token, so coverage is part of
calibrating a parse source).

    py -3 5-machinery/scripts/line_map_coverage.py data/parses/llm-direct data/parses/v0-cache-conllu
"""
import io, sys, contextlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from validators.parsing.line_mapping import _v2_for, DEFAULT_V2_DIR, build_line_map_full, load_conllu

BOOKS = ["1nephi", "2nephi", "jacob", "enos", "jarom", "omni", "words-of-mormon", "mosiah",
         "alma", "helaman", "3nephi", "4nephi", "mormon", "ether", "moroni"]
dirs = [Path(d) for d in sys.argv[1:]]
print("| book | " + " | ".join(f"{d.name} sents | tokens | placed | anchor misses" for d in dirs) + " |")
print("|---|" + "---:|---:|---:|---:|" * len(dirs))
tot = {d: [0, 0, 0, 0] for d in dirs}
for b in BOOKS:
    cells = []
    for d in dirs:
        cu = d / f"{b}.conllu"
        sents = load_conllu(cu)
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            m = build_line_map_full(_v2_for(DEFAULT_V2_DIR, b), cu, verbose=True)
        am = err.getvalue().count("[anchor-miss]")
        nt = sum(len(s.tokens) for s in sents)
        for i, v in enumerate((len(sents), nt, len(m), am)):
            tot[d][i] += v
        cells.append(f"{len(sents)} | {nt} | {len(m)} | {am}")
    print(f"| {b} | " + " | ".join(cells) + " |")
print("| **all** | " + " | ".join(f"{a} | {t} | {p} ({100*p/t:.2f}%) | {am}" for a, t, p, am in tot.values()) + " |")
