"""SEAM_M122_WHOLE reach, oral band: every verse whose simulated lines differ with the switch on (edition flags on),
plus the published (v5) lines. Measurement for atu-method's ruling; the switch's calibration conflicts with the
M119 R5 must-not at 1 Ne 16:17."""
import sys, io, contextlib
from pathlib import Path
sys.path.insert(0, r"c:\Users\bibleman\repos\readers-bofm\5-machinery\scripts")
sys.stdout.reconfigure(encoding="utf-8")
import seam_sim as ss, seam_probe as sp, bofm_generate as g

out = []
n = 0
for bk in g.BOOKFILE:
    with contextlib.redirect_stderr(io.StringIO()):
        pub, p = sp.published(bk), g.parse_book(bk)
    ss.apply_a61(bk, p)
    for cv, lines in pub.items():
        res = {}
        for on in (False, True):
            ss.M122_WHOLE = on
            ss.CURRENT_VERSE = sp.VERSE_TAG = f"{bk} {cv[0]}:{cv[1]}"
            res[on] = [x.strip() for x in ss.simulate(lines, p.get(cv, []), "oral")[0]]
        if res[False] != res[True]:
            n += 1
            out += [f"## {bk} {cv[0]}:{cv[1]}", "", "before (switch off):", ""] + [f"    {x}  [{len(x.split())}]" for x in res[False]] + \
                   ["", "after (switch on):", ""] + [f"    {x}  [{len(x.split())}]" for x in res[True]] + [""]
Path(sys.argv[1]).write_text("\n".join([f"# SEAM_M122_WHOLE - oral band, {n} verses change", ""] + out) + "\n", encoding="utf-8")
print("verses", n)
