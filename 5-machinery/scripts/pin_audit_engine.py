"""Pin audit through the FULL engine (atu-method on Stan's "i thought we had an accumulation of weighted
criteria?", 2026-12-03): for every verse an override (v4-editorial/overrides.json) or a final pin replaces,
the shipped lines against what the weighing alone produces (generator with BOFM_BYPASS_OVERRIDES=1, then
seam_sim). pin_vs_rules.py compared against the old generator rules only.

Classes: same (the engine reproduces it: redundant, for review to drop) / engine-finer (the engine breaks
more) / engine-coarser (breaks less) / mixed. For each verse that differs, Skousen's column says which of the
two layouts matches his breaks better (counts; his lines go only to the local report).

    python 5-machinery/scripts/pin_audit_engine.py <engine_alone_dir> <committed_list.md> <local_report.md>
"""
import sys, json, re
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import skousen_column as sc

REPO = Path(__file__).resolve().parents[2]
SHIPPED = REPO / "data/text-files/v5-published"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    eng, listing, local = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    ov = json.loads((REPO / "data/text-files/v4-editorial/overrides.json").read_text(encoding="utf-8"))
    pins = json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"]
    keys = {k: "override" for k in ov} | {k: "final pin" for k in pins}
    norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
    files = {norm(re.sub(r"^\d+-|-2020.*$", "", f.stem)): f.name for f in SHIPPED.glob("*-v5.txt")}
    tally, sk_tally, rows, missing = Counter(), Counter(), [], []
    cache = {}
    for key, kind in sorted(keys.items()):
        book, cv = key.rsplit(" ", 1)
        fn = files.get(norm(book))
        if fn is None:
            missing.append(key); continue
        if fn not in cache:
            skf = sc.skousen_file(SHIPPED / fn, sc.SKOUSEN)
            cache[fn] = (sc.verses(SHIPPED / fn), sc.verses(eng / fn), sc.verses(skf) if skf else {})
        vs, ve, vk = cache[fn]
        a, b = vs.get(cv), ve.get(cv)
        if a is None or b is None:
            missing.append(key); continue
        ba, bb = sc.breaks(a), sc.breaks(b)
        cls = "same" if ba == bb else "engine-finer" if ba < bb else "engine-coarser" if bb < ba else "mixed"
        tally[(kind, cls)] += 1
        nearer = None
        sk = vk.get(cv)
        if cls != "same" and sk and sc.al(" ".join(sk)) == sc.al(" ".join(a)):
            bk = sc.breaks(sk)
            da, db = len(ba ^ bk), len(bb ^ bk)
            nearer = "shipped" if da < db else "engine" if db < da else "tie"
            sk_tally[(kind, nearer)] += 1
        rows.append((key, kind, cls, a, b, sk, nearer))
    print(f"verses audited: {len(rows)} (not found: {len(missing)})\n")
    print("| kind | same (redundant) | engine finer | engine coarser | mixed |")
    print("|---|---|---|---|---|")
    for kind in ("override", "final pin"):
        print(f"| {kind} | " + " | ".join(str(tally[(kind, c)]) for c in ("same", "engine-finer", "engine-coarser", "mixed")) + " |")
    print("\nWhere they differ, which layout matches Skousen better (counts only):")
    for kind in ("override", "final pin"):
        print(f"- {kind}: shipped {sk_tally[(kind, 'shipped')]}, engine {sk_tally[(kind, 'engine')]}, tie {sk_tally[(kind, 'tie')]}")
    with open(listing, "w", encoding="utf-8") as f:
        f.write("# Every override and pin against the weighing alone (2026-12-03)\n\n"
                "Shipped lines (override or pin applied) beside what the engine alone produces. Skousen's lines are "
                "kept out of git; his column is in a local report. Nothing is dropped or changed from this list "
                "without review.\n\n")
        for key, kind, cls, a, b, sk, nearer in rows:
            if cls == "same":
                continue
            f.write(f"## {key} ({kind}; {cls}; nearer Skousen: {nearer or 'n/a'})\n\nshipped:\n" +
                    "".join(f"    {x}\n" for x in a) + "\nengine alone:\n" + "".join(f"    {x}\n" for x in b) + "\n")
        same = [k for k, kind, cls, *_ in rows if cls == "same"]
        f.write("## Redundant (the engine reproduces the shipped lines exactly; for review to drop)\n\n" + ", ".join(same) + "\n")
    with open(local, "w", encoding="utf-8") as f:
        f.write("# LOCAL ONLY - Skousen's lineation; never commit\n\n")
        for key, kind, cls, a, b, sk, nearer in rows:
            if cls != "same" and sk:
                f.write(f"## {key}\n\nSkousen:\n" + "".join(f"    {x}\n" for x in sk) + "\n")


if __name__ == "__main__":
    main()
