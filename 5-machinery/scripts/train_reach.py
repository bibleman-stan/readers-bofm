"""The release train's order (m147): each switch's reach on its own against the integrated default build, both bands -
verses whose lines change, and how many would reach the published text after publish_edition's own pins and holds -
sorted fewest-first.

    PYTHONPATH=../atu-method python 5-machinery/scripts/train_reach.py <off_dir> <out.md> <label>=<on_dir> [...]

"Would publish" applies publish_edition's apply_pins and hold_drift to a copy of each build and counts the verses that then
differ from v5-pregold (the default build gives 0 in the read-aloud band - publish reproduces v5). publish_edition writes
the read-aloud band only; the silent band is counted the same way for comparison. Counts and refs only (our own data).
"""
import sys, shutil, tempfile, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.stdout.reconfigure(encoding="utf-8")
import publish_steps as pe            # the pins and holds (publish_edition is imported by nothing)
from edition_paths import PREGOLD
import switch_reach as sr


def published_diff(build, band):
    """{verse} that differ from v5-pregold after pins and holds, on a copy of build's band"""
    with tempfile.TemporaryDirectory() as td:
        tdir = Path(td) / band
        shutil.copytree(build / band, tdir)
        if (build / "review-held.txt").exists():
            shutil.copyfile(build / "review-held.txt", Path(td) / "review-held.txt")
        pe.apply_pins(tdir)
        pe.hold_drift(tdir)
        out = set()
        for f in sorted(tdir.glob("*-v5.txt")):
            num = f.name.split("-")[0]
            a, b = sr.verses(f), sr.verses(PREGOLD / f.name)
            out |= {f"{sr.KEYS[num]} {k}" for k in a if a[k] != b.get(k)}
        return out


off = Path(sys.argv[1])
out_md = Path(sys.argv[2])
base = {b: published_diff(off, b) for b in ("oral", "silent")}
rows = []
for arg in sys.argv[3:]:
    label, d = arg.split("=", 1)
    d = Path(d)
    ch = sr.compare(off, d, None)
    c = {b: sorted({x["ref"] for x in ch if x["band"] == b}) for b in ("oral", "silent")}
    pub = {b: sorted(published_diff(d, b) - base[b]) for b in ("oral", "silent")}
    rows.append((label, c, pub))
    print(label, {b: (len(c[b]), len(pub[b])) for b in c}, flush=True)
rows.sort(key=lambda r: (len(r[1]["oral"]) + len(r[1]["silent"]), r[0]))
L = ["| order | switch | read-aloud: verses changed | read-aloud: would publish | silent: verses changed | silent: after pins and holds |",
     "|---|---|---|---|---|---|"]
for n, (label, c, pub) in enumerate(rows, 1):
    L.append(f"| {n} | {label} | {len(c['oral'])} | {len(pub['oral'])} | {len(c['silent'])} | {len(pub['silent'])} |")
L += [""]
for label, c, pub in rows:
    L += [f"### {label}", "", f"- read-aloud, would publish ({len(pub['oral'])}): {', '.join(pub['oral']) or 'none'}",
          f"- read-aloud, changed ({len(c['oral'])}): {', '.join(c['oral']) or 'none'}",
          f"- silent, changed ({len(c['silent'])}): {', '.join(c['silent']) or 'none'}", ""]
out_md.write_text("\n".join(L) + "\n", encoding="utf-8")
json.dump([{"label": l, "changed": c, "publish": p} for l, c, p in rows],
          open(out_md.with_suffix(".json"), "w", encoding="utf-8"), indent=1)
print("\n".join(L[:len(rows) + 2]))
