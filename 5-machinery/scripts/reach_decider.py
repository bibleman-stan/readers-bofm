"""For every break a switch ADDS or REMOVES (off run vs on run, one band), name the rule that decided it, scored with the
switch on (atu-method 2026-12-05: "neither report gives a deciding rule for removed breaks. Add one").

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/reach_decider.py <off_dir> <on_dir> \
        "SEAM_X=1,SEAM_Y=1" [oral|silent]

Added break: scored inside the two on-run lines it separates. Removed break: scored inside the on-run line that now holds
it - the reasons say why it was not taken (a bar, a held join-default, below the threshold). The first reason that names a
bar or a join-default is reported as the decider, with the full reason list beside it.
Calibration (m23): on a verse the switch leaves alone the decider must report no rows.
"""
import os, sys, io, re, contextlib
from pathlib import Path


def main():
    off, on, flags = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    band = sys.argv[4] if len(sys.argv) > 4 else "oral"
    for kv in [x for x in flags.split(",") if x.strip()]:
        k, v = kv.split("=")
        os.environ[k.strip()] = v.strip()
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    import seam_sim as ss, seam_probe as sp, bofm_generate as g, skousen_column as sc
    cache = {}
    rows = 0
    for f in sorted((off / band).glob("*.txt")):
        A, B = sc.verses(f), sc.verses(on / band / f.name)
        bk = re.sub(r"^\d+-|-2020.*$", "", f.stem).replace("_", "").replace("wordsofmormon", "words-of-mormon")
        same = [cv for cv in A if A[cv] == B.get(cv)]
        for cv, la in A.items():
            lb = B.get(cv)
            if la == lb:
                continue
            added, removed = sorted(sc.breaks(lb) - sc.breaks(la)), sorted(sc.breaks(la) - sc.breaks(lb))
            if bk not in cache:
                with contextlib.redirect_stderr(io.StringIO()):
                    cache[bk] = (sp.published(bk), g.parse_book(bk))
                ss.apply_a61(bk, cache[bk][1])
            sents = cache[bk][1][tuple(map(int, cv.split(":")))]
            J = " ".join(lb)
            ss.CURRENT_VERSE = f"{bk} {cv}"; ss.CURRENT_BAND = band
            v = ss.Verse([J], sents)
            ends = [0]
            for ln in lb:
                ends.append(ends[-1] + len(ss.al(ln)))
            for kind, o in [("added", o) for o in added] + [("removed", o) for o in removed]:
                if kind == "added":
                    j = ends.index(o); a, b = ends[j - 1], ends[j + 1]
                else:
                    j = max(i for i, e in enumerate(ends) if e < o); a, b = ends[j], ends[j + 1]
                r = [ss.score(v, a, oo, b, ty, s_, i_) for oo, ty, s_, i_ in v.cands if oo == o]
                why = [w for x in r for w in x[2]]
                dec = next((w for w in why if w.startswith(("[grammar", "[ruling", "join-default", "[undecided", "[ours w48]"))),
                           "no seam" if not r else "weighed: " + "; ".join(why[:2]))
                if kind == "removed":
                    # a post-layout join removes a break the scoring would take (W48_CLAUSE re-gate, 2026-12-05): the pair join
                    # (FW-WT-PAIR, pair_join) or SEAM_REMNANT_SIM's m37 (b) floor - named before the weighing
                    pj = any(ss.pair_site(*sp._tree(s_), i_) for oo, ty, s_, i_ in v.cands if oo == o)
                    rf = getattr(ss, "REMNANT_SIM", False) and o not in sc.breaks(ss.remnant_floor(ss.Verse(la, sents), la))
                    if rf:
                        dec = "post-join: m37 (b) single remnant (SEAM_REMNANT_SIM)"
                    elif pj and ss.PAIR_N:
                        dec = "post-join: FW-WT-PAIR pair (pair_join), if its guards hold"
                left = " ".join(x.form for x in v.toks(a, o))[-28:]
                right = " ".join(x.form for x in v.toks(o, b))[:28]
                print(f"{bk} {cv} {kind}: '…{left} / {right}…' -> {dec} | score {[x[0] for x in r]} | {'; '.join(why)[:200]}")
                rows += 1
    print(f"rows: {rows}")


if __name__ == "__main__":
    main()
