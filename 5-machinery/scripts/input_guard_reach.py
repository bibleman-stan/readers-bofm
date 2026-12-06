"""Reach of SEAM_INPUT_GUARD (read-only; nothing here publishes). Two seam_sim runs on the same base - the default build
(edition-flags.json as shipped) and the same with SEAM_INPUT_GUARD=<tags> - compared in both bands (read-aloud and
silent). For every verse the guard changes: the published v5 lines, the default build's lines, the guard's lines, and
Skousen's mark at every break the guard removes or adds; and every detector site with its verdict (the run's
input-guard.txt), protected ones included.

Calibration (m23, before the report is written; a failure stops the run): with --strict (a guard-only comparison) the
verses whose lines differ between the two runs are exactly the verses the run's log has a 'pass' row for, band by band - a
change the guard did not log, or a logged join that changed nothing, stops the run. Without it (a comparison that also
switches engine rules, e.g. SEAM_W147), each changed verse is attributed: 'guard' if the log has a pass for it, else
'engine'. And the Skousen mark is checked on a planted pair (a break he shares, one he lacks).

Each changed break is TOWARD Skousen (a removed break he joins, an added break he shares) or AWAY.

Skousen (third-party arrangement): only COUNTS go to stdout and <counts.json>; his lines and each site's mark go to
--private (bom-reader-private). His mark is read by word alignment (even_slot_reach.Marks: difflib over alnum words).

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/input_guard_reach.py <default_dir> <guard_dir>
        <counts.json> --private <sites.md> [--strict]
"""
import sys, json
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import even_slot_reach as esr
import skousen_column as sc

g = esr.g
REPO = Path(__file__).resolve().parents[2]
V5 = REPO / "data/text-files/v5-published"
BANDS = ("oral", "silent")


def breaks(lines):
    return sc.breaks(lines)


def calibrate():
    m = esr.Marks(["a b c", "d e"], ["a b c", "d e"])
    assert m.skousen(len("abc")) == "break", "calibration: a break Skousen shares must read 'break'"
    m = esr.Marks(["a b", "c d e"], ["a b c", "d e"])
    assert m.skousen(len("ab")) == "join", "calibration: a break Skousen lacks must read 'join'"
    assert _dir("removed", "join") == "toward" and _dir("added", "join") == "away" and _dir("added", "break") == "toward" \
        and _dir("removed", "break-forced") == "away", "calibration: toward / away"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    base, guard, counts_out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    priv = Path(sys.argv[sys.argv.index("--private") + 1]) if "--private" in sys.argv else None
    calibrate()
    lf = guard / "input-guard.txt"
    log = [ln.split("\t") for ln in lf.read_text(encoding="utf-8").splitlines() if ln.strip()] if lf.exists() else []
    passed = {(r[0], r[1]) for r in log if r[4].startswith("pass")}
    name_of = {b: g._published_target(b).name for b in g.BOOKFILE}
    counts = {b: Counter() for b in BANDS}
    md = ["# SEAM_INPUT_GUARD reach - PRIVATE (Skousen's lines are a third-party arrangement; never commit)", ""]
    changed = {b: set() for b in BANDS}
    for book, name in name_of.items():
        v5 = sc.verses(V5 / name)
        skf = sc.skousen_file(Path(name), esr.SK)
        skv = sc.verses(skf) if skf else {}
        for band in BANDS:
            B, G = sc.verses(base / band / name), sc.verses(guard / band / name)
            for ref, lb in B.items():
                lg = G.get(ref)
                if lg == lb:
                    continue
                key = f"{book} {ref}"
                changed[band].add((key, band))
                assert sc.al(" ".join(lg)) == sc.al(" ".join(lb)), f"reach: {key} {band} - words differ"
                bb, bg = breaks(lb), breaks(lg)
                rem, add = sorted(bb - bg), sorted(bg - bb)
                sk = skv.get(ref)
                Mb, Mg = esr.Marks(lb, sk), esr.Marks(lg, sk)
                c = counts[band]
                by_ = "guard" if (key, band) in passed else "engine"
                c[f"verses changed ({by_})"] += 1
                c["breaks removed"] += len(rem)
                c["breaks added"] += len(add)
                c["verse lines = published v5 before the change"] += lb == v5.get(ref)
                rows = [("removed", o, Mb.skousen(o)) for o in rem] + [("added", o, Mg.skousen(o)) for o in add]
                for kind, o, m in rows:
                    c[f"{kind} break: Skousen {m}"] += 1
                    c[f"Skousen {_dir(kind, m)}"] += 1
                if priv:
                    md += [f"## {key} ({band}; {by_})", "", "published v5:", ""] + [f"    {x}" for x in v5.get(ref, [])] + \
                          ["", "default build:" + ("" if lb == v5.get(ref) else " (differs from v5)"), ""] + \
                          [f"    {x}" for x in lb] + ["", "with the switches:", ""] + [f"    {x}" for x in lg] + \
                          ["", "Skousen:", ""] + [f"    {x}" for x in (sk or ["(no verse)"])] + [""] + \
                          [f"- {kind} at '{_at(lb if kind == 'removed' else lg, o)}': Skousen {m} - {_dir(kind, m)}"
                           for kind, o, m in rows] + [""]
    got = changed["oral"] | changed["silent"]
    if "--strict" in sys.argv:
        assert got == passed, f"reach calibration: changed verses and the log's passes differ - changed only " \
                              f"{sorted(got - passed)}, logged only {sorted(passed - got)}"
    else:
        assert passed <= got, f"reach calibration: logged joins that changed nothing: {sorted(passed - got)}"
    sites = Counter((r[1], r[4].split(" (")[0].split(":")[0]) for r in log)
    out = {"bands": {b: dict(sorted(counts[b].items())) for b in BANDS},
           "detector sites by band and verdict": {f"{b} {v}": n for (b, v), n in sorted(sites.items())}}
    counts_out.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1))
    if priv:
        priv.parent.mkdir(parents=True, exist_ok=True)
        md += ["## every detector site (both bands)", ""] + [f"- {r[0]} {r[1]} {r[2]}: '{r[3]}' - {r[4]}" for r in log]
        priv.write_text("\n".join(md) + "\n", encoding="utf-8")
        print(f"private: {priv}")


def _dir(kind, mark):
    """toward Skousen: a removed break he joins, an added break he shares (a forced break of his counts as a break)"""
    if mark == "n/a":
        return "n/a"
    return "toward" if (kind == "removed") == (mark == "join") else "away"


def _at(lines, o):
    acc = 0
    for j, ln in enumerate(lines[:-1]):
        acc += len(sc.al(ln))
        if acc == o:
            return lines[j][-30:] + " / " + lines[j + 1][:30]
    return f"@{o}"


if __name__ == "__main__":
    main()
