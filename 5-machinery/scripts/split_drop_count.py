"""A1 (atu-method, a68 over-merge audit): how many breaks the engine chooses but the layout cannot take
(matrix_pass._split_at finds no word boundary - a seam inside a dash-joined token, "saying--Repent").
Counts seam_sim.SPLIT_DROPS over the whole book, oral band, current SEAM_* environment.
    PYTHONPATH=../atu-method python 5-machinery/scripts/split_drop_count.py"""
import sys, io, contextlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import seam_sim as ss, seam_probe as sp, bofm_generate as g

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
where = []
for book in g.BOOKFILE:
    with contextlib.redirect_stderr(io.StringIO()):
        pub, p = sp.published(book), g.parse_book(book)
    ss.apply_a61(book, p)
    for cv, lines in pub.items():
        n0 = len(ss.SPLIT_DROPS)
        ss.CURRENT_VERSE = f"{book} {cv[0]}:{cv[1]}"
        ss.simulate(lines, p.get(cv, []), "oral")
        for _v, line, rel in ss.SPLIT_DROPS[n0:]:
            where.append((book, cv, line, rel))
dash = [w for w in where if "--" in w[2]]
print(f"chosen breaks dropped (DASH_SPLIT={ss.DASH_SPLIT}): {len(where)}; in a line with '--': {len(dash)}")
seen = set()
for book, cv, line, rel in where:
    if (book, cv) in seen:
        continue
    seen.add((book, cv))
    print(f"  {book} {cv[0]}:{cv[1]}  ...{line[max(0, rel - 25):rel + 30]}...")
print(f"verses: {len(seen)}")
