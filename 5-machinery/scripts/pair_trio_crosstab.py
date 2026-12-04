"""Confound check on the pair/trio inventory (atu-method 2026-12-04): is recurrence (and irreversibility, and nearness) a
sign of its own, or a stand-in for bare members? Each factor x l.45 own-dependent (yes / no) x total words in the
coordination (<=4 / 5-8 / 9+): units, Skousen one line, ours (oral) one line. Reads the LOCAL inventory TSV; writes a
counts-only section. usage: pair_trio_crosstab.py <pair-trio-inventory.tsv> <out.md>"""
import sys, csv
from collections import defaultdict
sys.stdout.reconfigure(encoding="utf-8")
rows = list(csv.DictReader((l for l in open(sys.argv[1], encoding="utf-8") if not l.startswith("#")), delimiter="\t"))
assert len(rows) > 3000, f"calibration: the inventory must hold every pair and trio ({len(rows)})"
for r in rows:
    r["_dep"] = "dependent" if r["dep"] == "True" else "bare"
    w = sum(int(x) for x in r["words"].split(","))
    r["_len"] = "<=4" if w <= 4 else "5-8" if w <= 8 else "9+"
    o = int(r["occurrences"])
    r["_rec"] = "1" if o == 1 else "2-3" if o <= 3 else "4+"
    r["_rev"] = "first only" if o == 1 else ("never reversed" if r["never_reversed"] == "True" else "reversed")
    r["_dist"] = r["distance_band"] or "first mention"

def cell(sel, col):
    xs = [r[col] for r in sel if r[col] in ("one line", "split", "uneven")]
    return f"{100 * sum(1 for x in xs if x == 'one line') // len(xs)}%" if xs else "-"

md = ["", "## Confound check: is recurrence a sign of its own? (counts only)", "",
      "Each factor crossed with l.45's own-dependent flag and the coordination's total words. Cells: units / Skousen one line / ours one line (oral).",
      "If a factor still raises Skousen's join rate inside the 'dependent' rows at the same length, it is a sign of its own; "
      "if not, it is the bare-member effect already weighted.", ""]
for fac, levels in (("_rec", ["1", "2-3", "4+"]), ("_rev", ["first only", "reversed", "never reversed"]),
                    ("_dist", ["first mention", "farther", "within 5 chapters", "same chapter"])):
    name = {"_rec": "recurrence", "_rev": "order", "_dist": "previous mention"}[fac]
    md += [f"### {name}", "", "| members | length | " + " | ".join(levels) + " |", "|---|---|" + "---|" * len(levels)]
    for dep in ("bare", "dependent"):
        for ln in ("<=4", "5-8", "9+"):
            cells = []
            for lv in levels:
                sel = [r for r in rows if r["_dep"] == dep and r["_len"] == ln and r[fac] == lv]
                cells.append(f"{len(sel)} / {cell(sel, 'skousen')} / {cell(sel, 'live_oral')}")
            md.append(f"| {dep} | {ln} | " + " | ".join(cells) + " |")
    md.append("")
open(sys.argv[2], "a", encoding="utf-8").write("\n".join(md) + "\n")
print("\n".join(md))
