"""Which lemma literals in the gated validators exist in one parse's lemma inventory but not
another's? A validator that tests `lemma == "according"` goes blind on a parse whose lemmatizer
writes "accord" (VALIDATOR_READS_STALE_PARSE repoint, 2026-12-05).

    py -3 5-machinery/scripts/lemma_convention_scan.py data/parses/llm-direct data/parses/v0-cache-conllu

Reports every quoted lowercase word in a parse-reading validator that is a lemma in the OLD
parse but never a lemma in the NEW one, with how often the word's FORM occurs in the new parse
and the lemma(s) the new parse gives that form. Calibration: 'according' must be reported
(known-bad, found by hand); 'that' must not (a lemma in both).
"""
import re, sys
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
old_dir, new_dir = Path(sys.argv[1]), Path(sys.argv[2])
BOOKS = ["1nephi", "2nephi", "jacob", "enos", "jarom", "omni", "words-of-mormon", "mosiah",
         "alma", "helaman", "3nephi", "4nephi", "mormon", "ether", "moroni"]


def inventory(d):
    lem, form_lem = Counter(), defaultdict(Counter)
    for b in BOOKS:
        for ln in (d / f"{b}.conllu").read_text(encoding="utf-8").splitlines():
            c = ln.split("\t")
            if len(c) == 10 and c[0].isdigit():
                lem[c[2].lower()] += 1
                form_lem[c[1].lower()][c[2].lower()] += 1
    return lem, form_lem


old_lem, _ = inventory(old_dir)
new_lem, new_form = inventory(new_dir)
RETIRED = {"validate_m4_bofm_1_subject_orphan.py"}
vals = [p for sub in ("syntax", "colometry") for p in sorted((REPO / "5-machinery/validators" / sub).glob("validate_*.py"))
        if p.name not in RETIRED and re.search(r"book_paths|line_mapping", p.read_text(encoding="utf-8"))]
LIT = re.compile(r"""["']([a-z]+)["']""")
hits = defaultdict(list)
for p in vals:
    for w in sorted(set(LIT.findall(p.read_text(encoding="utf-8")))):
        if old_lem[w] and not new_lem[w]:
            hits[w].append(p.name)
print(f"{len(vals)} parse-reading validators scanned")
print("| literal | lemma count, old | form count, new | new parse's lemma(s) for that form | validators |")
print("|---|---:|---:|---|---|")
for w in sorted(hits):
    fl = new_form.get(w, Counter())
    print(f"| {w} | {old_lem[w]} | {sum(fl.values())} | {', '.join(f'{k} {v}' for k, v in fl.most_common(3))} | {', '.join(hits[w])} |")
assert "according" in hits, "calibration: 'according' (known-bad) not reported"
assert "that" not in hits, "calibration: 'that' (lemma in both) reported"
print("calibration: OK ('according' reported, 'that' not)")
