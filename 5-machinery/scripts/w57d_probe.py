"""w57 (d) probe: the layout of given verses, and each added break's reasons, under the current
SEAM_* environment.   PYTHONPATH=../atu-method python 5-machinery/scripts/w57d_probe.py mosiah 18:28 18:5"""
import sys, io, contextlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import seam_sim as ss, seam_probe as sp, bofm_generate as g

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
book = sys.argv[1]
with contextlib.redirect_stderr(io.StringIO()):
    pub, p = sp.published(book), g.parse_book(book)
ss.apply_a61(book, p)
for ref in sys.argv[2:]:
    c, v = map(int, ref.split(":"))
    out, added = ss.simulate(pub[(c, v)], p.get((c, v), []), "oral")
    print(f"== {book} {ref}  (W57D={ss.W57D})")
    for ln in out:
        print("   ", ln)
    for x in added or []:
        print("    +", str(x)[:400])
