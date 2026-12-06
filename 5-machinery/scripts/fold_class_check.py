"""Check an engine fix for a parse-fold class (atu-method 975784c: the fold's wrong lines are correct UD read by engine rules
keyed to the old labels). For each verse: the published (v5) lines, the layout on the corrected parse with the shipped
flags, and the layout on the corrected parse with the candidate fix's switches - so a fix can be read against its
must-finds (the verse's published lines, per the lenses) at a glance.

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/fold_class_check.py <overlay[;overlay…]> \
        "SEAM_X=1,SEAM_Y=1" "1nephi 4:2" "1nephi 15:20" … [--band silent]

Read-only. Prints MATCH where the fixed layout equals the published one.
"""
import os, re, sys, io, contextlib, importlib
from pathlib import Path


def run(overlay, flags, verses, band):
    os.environ["SEAM_L2_OVERLAY"] = overlay
    for k in [k for k in os.environ if k.startswith("SEAM_") and k != "SEAM_L2_OVERLAY"]:
        pass
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import seam_sim as ss, seam_probe as sp, bofm_generate as g, skousen_column as sc
    out = {}
    for label, fl in (("corrected", {}), ("fixed", flags)):
        for k, v in fl.items():
            os.environ[k] = v
        ss = importlib.reload(ss)
        cache = {}
        for key in verses:
            bk, cv = key.split()
            cvt = tuple(map(int, cv.split(":")))
            if bk not in cache:
                with contextlib.redirect_stderr(io.StringIO()):
                    cache[bk] = (sp.published(bk), g.parse_book(bk))
                ss.apply_a61(bk, cache[bk][1])
            pub, p = cache[bk]
            ss.CURRENT_VERSE = key; ss.CURRENT_BAND = band
            out.setdefault(key, {})[label] = [x.strip() for x in ss.simulate(pub[cvt], p[cvt], band)[0]]
        for k in fl:
            os.environ.pop(k, None)
    return out


def main():
    a = sys.argv[1:]
    band = a[a.index("--band") + 1] if "--band" in a else "oral"
    a = [x for i, x in enumerate(a) if x != "--band" and (i == 0 or a[i - 1] != "--band")]
    overlay, flags, verses = a[0], a[1], a[2:]
    fl = dict(kv.split("=") for kv in flags.split(",") if kv.strip())
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    res = run(overlay, fl, verses, band)
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import skousen_column as sc
    import bofm_generate as g
    for key in verses:
        bk, cv = key.split()
        f = next(x for x in (Path(__file__).resolve().parents[2] / "data/text-files/v5-published").glob("*.txt")
                 if re.sub(r"[^a-z0-9]", "", re.sub(r"^\d+-|-2020.*$", "", x.stem).lower()) == re.sub(r"[^a-z0-9]", "", bk))
        pub = sc.verses(f).get(cv, [])
        fixed = res[key]["fixed"]
        tag = "MATCH" if [sc.al(x) for x in fixed] == [sc.al(x) for x in pub] else "differs"
        print(f"== {key} [{tag}]")
        print("  published: " + " / ".join(pub))
        print("  corrected: " + " / ".join(res[key]["corrected"]))
        print("  fixed    : " + " / ".join(fixed))


if __name__ == "__main__":
    main()
