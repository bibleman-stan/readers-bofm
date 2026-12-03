"""For a layout change, which verses only REMOVE breaks (every new line = consecutive old lines joined) and
which move or add one.   python 5-machinery/scripts/removal_check.py <before_dir> <after_dir>"""
import sys, re
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from layout_diff import verses

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
a, b = Path(sys.argv[1]), Path(sys.argv[2])
pure, moved = 0, []
for fa in sorted(a.glob("*.txt")):
    va, vb = verses(fa), verses(b / fa.name)
    for k in va:
        if va[k] == vb.get(k):
            continue
        old, new, i, ok = va[k], vb.get(k, []), 0, True
        for ln in new:
            acc = []
            while i < len(old) and " ".join(acc) != ln:
                acc.append(old[i]); i += 1
            if " ".join(acc) != ln:
                ok = False; break
        ok = ok and i == len(old)
        if ok:
            pure += 1
        else:
            moved.append(f"{fa.stem} {k}")
print(f"pure removals: {pure}; a break moved or added: {len(moved)}")
for m in moved:
    print("  ", m)
