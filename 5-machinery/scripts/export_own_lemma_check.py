"""Calibrate the export's own-word lemmas (archaic_normalize.own_lemma via write_conllu) against
the export written before them.

    py -3 5-machinery/scripts/export_own_lemma_check.py <old export dir> [<new export dir>]

must-find: every token of wherefore / yea / notwithstanding / howbeit / tarry carries its own form
as lemma; must-not: no token whose form the normalizer leaves alone changed lemma, and no column
other than LEMMA changed. Exits 1 on failure.
"""
import sys
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent.parent))   # build_book.py (the swap lexicon) lives at the repo root
from archaic_normalize import normalize  # noqa: E402

old_dir = Path(sys.argv[1])
new_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE.parent.parent / "data/parses/v0-cache-conllu"
MUST = ["wherefore", "yea", "notwithstanding", "howbeit", "tarry"]
must, untouched_changed, other_cols, changed = Counter(), 0, 0, 0
for f in sorted(new_dir.glob("*.conllu")):
    o = (old_dir / f.name).read_text(encoding="utf-8").splitlines()
    n = f.read_text(encoding="utf-8").splitlines()
    assert len(o) == len(n), f.name
    for a, b in zip(o, n):
        ca, cb = a.split("\t"), b.split("\t")
        if len(cb) != 10:
            other_cols += a != b
            continue
        other_cols += (ca[:2] + ca[3:]) != (cb[:2] + cb[3:])
        form = cb[1].lower()
        if ca[2] != cb[2]:
            changed += 1
            untouched_changed += normalize(cb[1]).lower() == form
        if form in MUST:
            must[(form, cb[2] == form)] += 1
fails = [w for w in MUST if must[(w, False)] or not must[(w, True)]]
print(f"lemmas changed: {changed}; changed on a form the normalizer leaves alone: {untouched_changed}; "
      f"lines with another column changed: {other_cols}")
print("must-find (form: tokens with own lemma / without): "
      + ", ".join(f"{w} {must[(w, True)]}/{must[(w, False)]}" for w in MUST))
ok = not fails and untouched_changed == 0 and other_cols == 0
print("calibration:", "PASS" if ok else f"FAIL {fails}")
sys.exit(0 if ok else 1)
