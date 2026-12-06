"""Copy a CoNLL-U directory with XPOS and FEATS blanked to `_` (columns 5 and 6).

    py -3 5-machinery/scripts/strip_xpos_feats.py <src_dir> <dst_dir>

Why: the live-parse export (data/parses/v0-cache-conllu) carries no XPOS / FEATS — the
live parse does not store them. Running the validators on llm-direct and on this stripped
copy isolates how much of the llm-direct -> export count change is the missing columns
alone (same parse, same text, only the two columns gone), separate from the parse itself.
Calibration: every token line keeps its other 8 columns byte-identical (asserted).
"""
import sys
from pathlib import Path

src, dst = Path(sys.argv[1]), Path(sys.argv[2])
dst.mkdir(parents=True, exist_ok=True)
n_tok = n_files = 0
for f in sorted(src.glob("*.conllu")):
    out = []
    for ln in f.read_text(encoding="utf-8").split("\n"):
        c = ln.split("\t")
        if len(c) == 10 and not ln.startswith("#"):
            keep = c[:4] + c[6:]
            c[4] = c[5] = "_"
            assert c[:4] + c[6:] == keep
            n_tok += 1
            ln = "\t".join(c)
        out.append(ln)
    (dst / f.name).write_text("\n".join(out), encoding="utf-8")
    n_files += 1
print(f"{n_files} files, {n_tok} token lines stripped of XPOS/FEATS -> {dst}")
