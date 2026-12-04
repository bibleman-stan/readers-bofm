"""Per-set cap check on the previous-mention cells (atu-method 2026-12-04, w89 audit): the backward-looking sign only.
For dependent x 9+ words x each previous-mention band: units, distinct sets, largest set's share, Skousen / ours one-line
rate uncapped and with each set capped at 5 (seed 20261204). Counts only. usage: pair_trio_cap_prev.py <tsv> <out.md>"""
import sys, csv, random
from collections import defaultdict
sys.stdout.reconfigure(encoding="utf-8")
rows = [r for r in csv.DictReader((l for l in open(sys.argv[1], encoding="utf-8") if not l.startswith("#")), delimiter="\t")]
def rate(sel, col):
    xs = [r[col] for r in sel if r[col] in ("one line", "split", "uneven")]
    return f"{100 * sum(1 for x in xs if x == 'one line') // len(xs)}% (n {len(xs)})" if xs else "-"
md = ["", "### Previous-mention cells, capped per set (dependent, 9+ words)", "",
      "| previous mention | units | distinct sets | largest set | Skousen | ours | Skousen capped at 5 | ours capped at 5 |", "|---|---|---|---|---|---|---|---|"]
total = 0
for band in ("first mention", "farther", "within 5 chapters", "same chapter"):
    cell = [r for r in rows if r["dep"] == "True" and sum(int(x) for x in r["words"].split(",")) >= 9 and (r["distance_band"] or "first mention") == band]
    total += len(cell)
    by = defaultdict(list)
    for r in cell:
        by[" + ".join(sorted(r["lemmas"].split(" + ")))].append(r)
    big = max(by.items(), key=lambda kv: len(kv[1]))
    rng = random.Random(20261204)
    capped = [x for k, rs in sorted(by.items()) for x in (rng.sample(rs, 5) if len(rs) > 5 else rs)]
    md.append(f"| {band} | {len(cell)} | {len(by)} | {big[0]} {len(big[1])} | {rate(cell, 'skousen')} | {rate(cell, 'live_oral')} | "
              f"{rate(capped, 'skousen')} | {rate(capped, 'live_oral')} |")
assert total == 797 + 205 + 63 + 47, f"calibration: the cells must be the committed table's (1112 units; got {total})"
md.append("")
open(sys.argv[2], "a", encoding="utf-8").write("\n".join(md) + "\n")
print("\n".join(md))
