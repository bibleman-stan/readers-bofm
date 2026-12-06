"""Gate D's publish probe (atu-method 2026-12-05): with SEAM_OUTER_ATU + SEAM_PARA_FRAME + SEAM_GAP_FLOOR on, the publish must
keep the published lines of every verse SEAM_OUTER_ATU sends to review, and must let a non-review D change through.

    python 5-machinery/scripts/gate_d_publish_probe.py <D build dir (seam_sim output with the three switches on)>

A dry run: copies the build's oral band to a temp folder and applies publish_edition's own hold_drift (review-held.txt
beside it, the UD-fold, edition-flags and dash holds) and apply_pins there - v5 is never written. Must-find: 1 Ne 2:5 keeps
its published lines; every outer-review verse equals v5; must-pass: at least one para-frame (or gap-floor) verse not under
any hold differs from v5 (a D change gets through). Exit 2 on a failure.
"""
import re, sys, shutil, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import publish_edition as pe, skousen_column as sc

REPO = Path(__file__).resolve().parents[2]
V5 = REPO / "data/text-files/v5-published"


def key_of(name):
    return re.sub(r"^\d+-|-2020.*$", "", name).replace("_", "").replace("wordsofmormon", "words-of-mormon")


def main():
    build = Path(sys.argv[1])
    outer = [l.strip() for l in (build / "outer-review.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
    para = [l.split("\t")[0].strip() for l in (build / "para-frame.txt").read_text(encoding="utf-8").splitlines() if l.strip()] \
        if (build / "para-frame.txt").exists() else []
    gap = [l.split("\t")[0].strip() for l in (build / "gap-floor.txt").read_text(encoding="utf-8").splitlines() if l.strip()] \
        if (build / "gap-floor.txt").exists() else []
    with tempfile.TemporaryDirectory() as td:
        tdp = Path(td)
        shutil.copytree(build / "oral", tdp / "oral")
        shutil.copy(build / "review-held.txt", tdp / "review-held.txt")
        held = set(pe.hold_drift(tdp / "oral"))
        pe.apply_pins(tdp / "oral")
        V, P = {}, {}
        for f in sorted(V5.glob("*-v5.txt")):
            bk = key_of(f.stem)
            for cv, ls in sc.verses(f).items():
                V[f"{bk} {cv}"] = ls
            for cv, ls in sc.verses(tdp / "oral" / f.name).items():
                P[f"{bk} {cv}"] = ls
    bad = [v for v in outer if P.get(v) != V.get(v)]
    print(f"outer-review verses: {len(outer)}; equal to v5 after the publish's holds: {len(outer) - len(bad)}")
    ok = True
    if bad:
        print("  NOT kept:", bad[:10]); ok = False
    print("1 Ne 2:5 published:", V.get("1nephi 2:5")); print("1 Ne 2:5 after publish:", P.get("1nephi 2:5"))
    if "1nephi 2:5" not in outer or P.get("1nephi 2:5") != V.get("1nephi 2:5"):
        print("  must-find FAILED: 1 Ne 2:5 not on outer-review or not kept"); ok = False
    through = [v for v in para + gap if v not in held and P.get(v) != V.get(v)]
    print(f"non-review D changes that reach the published text: {len(through)} (e.g. {through[:5]})")
    for v in through[:3]:
        print(f"  {v}\n    v5:  {' / '.join(V.get(v) or [])}\n    new: {' / '.join(P.get(v) or [])}")
    if not through:
        print("  must-pass FAILED: no D change gets through"); ok = False
    if not ok:
        print("PROBE FAILED"); sys.exit(2)
    print("PROBE PASSED")


if __name__ == "__main__":
    main()
