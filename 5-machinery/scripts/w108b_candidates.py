"""W108 part 2 (w108 (b) (2), atu-method 60e0fe5): the structural review candidates - an adjunct (or a vocative) interrupting a
predicate after anticipatory 'it' and its postponed that- / to- / if-clause - over the whole live parse, any layout.

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/w108b_candidates.py

Prints the count and every verse with its predicate, the interrupting words and the mark; Alma 41:2 is listed as licensed
(Stan's ruling), not as a review candidate.

Calibration (m23): must-list 3 Ne 19:2, Alma 7:20, Moroni 8:9, 3 Ne 12:21, 3 Ne 3:3 (the vocative, atu-method 0bce994) -
each needs its parse to carry the construction (3 Ne 19:2 'it' is nsubj:pass and Alma 7:20's 'by the testimony' obl:agent on
the live parse: printed as waiting on the parse, not failed); must-not 3 Ne 12:27 and Alma 40:11 (a by-agent is a
participant); Alma 41:2 must be found (licensed).
"""
import io, sys, contextlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import seam_sim as ss, bofm_generate as g


def main():
    found = {}
    for bk in g.BOOKFILE:
        with contextlib.redirect_stderr(io.StringIO()):
            p = g.parse_book(bk)
        ss.apply_a61(bk, p)
        for cv, sents in sorted(p.items()):
            c = ss.w108b_candidates(sents)
            if c:
                found[f"{bk} {cv[0]}:{cv[1]}"] = c
    waits = []
    for v, why in (("3nephi 19:2", "'it' nsubj:pass, not expl"), ("alma 7:20", "'by the testimony' obl:agent, a means phrase")):
        if v not in found:
            waits.append(f"{v} ({why})")
    for v in ("moroni 8:9", "3nephi 12:21", "3nephi 3:3", "alma 41:2"):
        if v not in found:
            print(f"CALIBRATION FAILED - {v} is not found"); sys.exit(2)
    for v in ("3nephi 12:27", "alma 40:11"):
        if v in found:
            print(f"CALIBRATION FAILED - {v} (a by-agent) is a candidate: {found[v]}"); sys.exit(2)
    rev = {k: v for k, v in found.items() if k not in ss.W108B_LICENSED}
    print(f"review candidates: {len(rev)} verses; licensed: {sorted(set(found) & ss.W108B_LICENSED)}")
    if waits:
        print("must-list verses waiting on their parse: " + "; ".join(waits))
    for k, v in found.items():
        print(f"  {k}{' [licensed]' if k in ss.W108B_LICENSED else ''}: " + "; ".join(f"{P} … {' '.join(a)} … {m}" for P, a, m in v))


if __name__ == "__main__":
    main()
