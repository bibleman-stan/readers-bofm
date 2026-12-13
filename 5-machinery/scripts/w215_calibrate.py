"""Proves w215's asserts bite (atu-method's lenses on the w215 fix, 2026-12-13): runs the step's reach on v5 (and on an engine
output folder, if one is given), then plants a wrong expectation in each MUST verse and each UNIT row, and a missing
calibration verse, and requires the step to refuse every one.

    python 5-machinery/scripts/w215_calibrate.py [engine-output-folder ...]   (e.g. a seam_sim run's oral and silent)

Exit 0 only when the real run passes and every plant is caught."""
import os, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "5-machinery/scripts"))
os.chdir(REPO)
import w215  # noqa: E402


def refuses(label):
    try:
        w215._changes(None)
    except AssertionError as e:
        print(f"  caught {label}: {str(e)[:100]}")
        return True
    print(f"  NOT CAUGHT {label}")
    return False


def main():
    w, e = w215._changes(None)
    print(f"v5: would change {len(w)}, errors {len(e)}")
    for folder in sys.argv[1:]:
        w, e = w215._changes(folder)
        print(f"{folder}: would change {len(w)}, errors {len(e)}")
        for k, (_o, new, notes) in w.items():
            print(f"  {k}: {notes}")
            for ln in new:
                print(f"      | {ln}")
    ok = True
    must, unit = dict(w215.MUST), list(w215.UNIT)
    for key in must:
        w215.MUST = dict(must, **{key: must[key] + ["planted wrong"]})
        ok &= refuses(f"MUST {key}")
    w215.MUST = dict(must, **{"nosuch 1:1": []})
    ok &= refuses("a MUST verse that is never read")
    w215.MUST = must
    for j, (vk, form, fn, want) in enumerate(unit):
        w215.UNIT = unit[:j] + [(vk, form, fn, not want)] + unit[j + 1:]
        ok &= refuses(f"UNIT {vk} {form} {fn}")
    w215.UNIT = unit + [("alma 1:1", "nosuchword", "is_absolute", True)]
    ok &= refuses("a UNIT word with no token")
    w215.UNIT = unit
    print("all plants caught" if ok else "A PLANT WAS NOT CAUGHT")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
