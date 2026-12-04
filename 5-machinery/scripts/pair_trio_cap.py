"""Concentration check for the pair/trio confound section (atu-method 2026-12-04): in the dependent x 9+ words x recurrence
4+ cell, the number of distinct lemma sets, the largest set's share, and the Skousen / ours one-line rate with each set
capped at 5 occurrences (seeded pick). Counts only. usage: pair_trio_cap.py <pair-trio-inventory.tsv> <out.md>"""
import sys, csv, random
from collections import defaultdict
sys.stdout.reconfigure(encoding="utf-8")
rows = [r for r in csv.DictReader((l for l in open(sys.argv[1], encoding="utf-8") if not l.startswith("#")), delimiter="\t")]
cell = [r for r in rows if r["dep"] == "True" and sum(int(x) for x in r["words"].split(",")) >= 9 and int(r["occurrences"]) >= 4]
assert len(cell) == 274, f"calibration: the cell must be the 274 units of the committed table ({len(cell)})"
by = defaultdict(list)
for r in cell:
    by[" + ".join(sorted(r["lemmas"].split(" + ")))].append(r)
big = max(by.items(), key=lambda kv: len(kv[1]))
rng = random.Random(20261204)
capped = [x for k, rs in sorted(by.items()) for x in (rng.sample(rs, 5) if len(rs) > 5 else rs)]
def rate(sel, col):
    xs = [r[col] for r in sel if r[col] in ("one line", "split", "uneven")]
    return f"{100 * sum(1 for x in xs if x == 'one line') // len(xs)}% (n {len(xs)})" if xs else "-"
top = sorted(by.items(), key=lambda kv: -len(kv[1]))[:5]
md = ["", "### Concentration of the dependent x 9+ x recurrence 4+ cell", "",
      f"- units {len(cell)}, distinct lemma sets {len(by)}; largest set '{big[0]}' with {len(big[1])} units ({100 * len(big[1]) // len(cell)}%)",
      f"- top sets: " + "; ".join(f"{k} {len(v)}" for k, v in top),
      f"- uncapped: Skousen one line {rate(cell, 'skousen')}, ours {rate(cell, 'live_oral')}",
      f"- each set capped at 5 occurrences (seed 20261204): Skousen {rate(capped, 'skousen')}, ours {rate(capped, 'live_oral')}", ""]
open(sys.argv[2], "a", encoding="utf-8").write("\n".join(md) + "\n")
print("\n".join(md))
