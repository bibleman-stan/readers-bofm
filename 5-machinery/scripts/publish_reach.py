"""What a seam_sim build would put on the page: its verses that differ from v5-pregold, raw and after publish_edition's own
pins and holds (final-pins.json; the drift, edition-flags, DASH_HELD, review-held, ud-fold-held and switch-gate-held holds;
m140-released). Read-only: works on a copy of the build.

    PYTHONPATH=../atu-method python 5-machinery/scripts/publish_reach.py <build_dir> [<out.tsv>]

publish_edition publishes the read-aloud band; the silent band is reported the same way (the same pins and holds applied to
its copy) for comparison. Our own lines only.
"""
import sys, shutil, tempfile, json, re
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.stdout.reconfigure(encoding="utf-8")
import publish_steps as pe            # the pins and holds (publish_edition is imported by nothing)
from edition_paths import PREGOLD
import switch_reach as sr

build = Path(sys.argv[1])
out_tsv = Path(sys.argv[2]) if len(sys.argv) > 2 else None
rows, res = [], {}
for band in ("oral", "silent"):
    with tempfile.TemporaryDirectory() as td:
        tdir = Path(td) / band
        shutil.copytree(build / band, tdir)
        for f in ("review-held.txt",):
            if (build / f).exists():
                shutil.copyfile(build / f, Path(td) / f)
        raw = {}
        for f in sorted(tdir.glob("*-v5.txt")):
            num = f.name.split("-")[0]
            a, b = sr.verses(f), sr.verses(PREGOLD / f.name)
            raw.update({f"{sr.KEYS[num]} {k}": 1 for k in a if a[k] != b.get(k)})
        pinned = pe.apply_pins(tdir)
        held = pe.hold_drift(tdir)
        after = {}
        for f in sorted(tdir.glob("*-v5.txt")):
            num = f.name.split("-")[0]
            a, b = sr.verses(f), sr.verses(PREGOLD / f.name)
            after.update({f"{sr.KEYS[num]} {k}": 1 for k in a if a[k] != b.get(k)})
        res[band] = (len(raw), len(after))
        rows += [(band, k, "reaches pre-gold" if k in after else "held / pinned") for k in sorted(raw)]
        rows += [(band, k, "pin or hold differs from pre-gold (not the build's change)") for k in sorted(set(after) - set(raw))]
for band, (r, a) in res.items():
    print(f"{band}: {r} verses differ from pre-gold in the build; {a} would differ after pins and holds")
if out_tsv:
    out_tsv.write_text("\n".join("\t".join(x) for x in rows) + "\n", encoding="utf-8")
