"""Does seam_sim.apply_a61 (the a61 overlay + SEAM_L2_OVERLAY entries, applied after the loader) overwrite a token the parse
audit set? (atu-method's ruling on the fold, 2026-12-05: the audit wins on a token it sets.) Lists every audited token whose
value apply_a61 changes. Calibration (m23): a planted change to an audited token in a copy of the parse must be found."""
import io, sys, json, copy, contextlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bofm_generate as g, seam_sim as ss

aud = json.loads((Path(__file__).resolve().parents[2] / "data/parses/audited-tokens.json").read_text(encoding="utf-8"))


def diffs(bk, before, after):
    out = []
    for cv, rows in aud.get(bk, {}).items():
        key = tuple(int(x) for x in cv.split(":"))
        for sn, i, form, h, r, u in rows:
            a = next((t for t in before.get(key, [[]] * (sn + 1))[sn] if int(t.id) == i), None) if key in before and sn < len(before[key]) else None
            b = next((t for t in after.get(key, [[]] * (sn + 1))[sn] if int(t.id) == i), None) if key in after and sn < len(after[key]) else None
            if a is None or b is None or a.form != form:
                continue
            if (int(a.head), a.deprel) != (int(b.head), b.deprel):
                out.append(f"{bk} {cv} #{i} {form}: audit {a.deprel}>{a.head}, a61 {b.deprel}>{b.head}")
    return out


found = []
for bk in g.BOOKFILE:
    with contextlib.redirect_stderr(io.StringIO()):
        p = g.parse_book(bk)
    snap = copy.deepcopy(p)
    if bk == "1nephi":                       # calibration: a planted change must be found
        planted = copy.deepcopy(p)
        sn, i = aud["1nephi"]["13:36"][0][0], aud["1nephi"]["13:36"][0][1]
        t = next(t for t in planted[(13, 36)][sn] if int(t.id) == i)
        t.deprel = "planted"
        if not diffs("1nephi", snap, planted):
            print("CALIBRATION FAILED - a planted change to an audited token is not found"); sys.exit(2)
    ss.apply_a61(bk, p)
    found += diffs(bk, snap, p)
print(f"audited tokens apply_a61 changes: {len(found)}")
for f in found:
    print("  " + f)
