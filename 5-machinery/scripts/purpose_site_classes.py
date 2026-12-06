"""m134 (atu-method eb7a2c9, for atu-nlp-wiki): how many trailing purpose sites changed class - finite / infinitival / not
purpose - between two parses (purpose_length_measure.sites on each, the a61 overlay applied).

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/purpose_site_classes.py --dump <out.json>
        (on the parse BOFM_V0_CACHE_DIR names, or the live v0-cache)
    python 5-machinery/scripts/purpose_site_classes.py --compare <old.json> <new.json> [--list]

A site is keyed by verse + the purpose clause's first word (its token id and form - the fold changes labels, never tokens).
Calibration (m23): a dump must classify 1 Ne 5:6 'to obtain' infinitival and 1 Ne 4:36 'lest' finite.
"""
import io, sys, json, contextlib
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))


def dump(out):
    import purpose_length_measure as pm, bofm_generate as g, seam_sim as ss
    rows = {}
    for bk in g.BOOKFILE:
        with contextlib.redirect_stderr(io.StringIO()):
            p = g.parse_book(bk)
        ss.apply_a61(bk, p)
        for cv, sents in p.items():
            for sn, s in enumerate(sents):
                for kind, gv, lo, last, opener, by in pm.sites(s):
                    rows[f"{bk} {cv[0]}:{cv[1]}|{sn}|{lo}|{by[lo].form}"] = kind
    if rows.get(next((k for k in rows if k.startswith("1nephi 5:6|") and k.endswith("|to")), ""), "") != "infinitival":
        print("CALIBRATION FAILED - 1 Ne 5:6 'to obtain' not infinitival"); sys.exit(2)
    if rows.get(next((k for k in rows if k.startswith("1nephi 4:36|") and k.endswith("|lest")), ""), "") != "finite":
        print("CALIBRATION FAILED - 1 Ne 4:36 'lest' not finite"); sys.exit(2)
    Path(out).write_text(json.dumps(rows), encoding="utf-8")
    print(f"{len(rows)} sites: " + ", ".join(f"{k} {n}" for k, n in Counter(rows.values()).items()) + f" -> {out}")


def compare(a, b, do_list):
    A, B = json.loads(Path(a).read_text(encoding="utf-8")), json.loads(Path(b).read_text(encoding="utf-8"))
    moves = Counter()
    listing = []
    for k in sorted(set(A) | set(B)):
        x, y = A.get(k, "not purpose"), B.get(k, "not purpose")
        if x != y:
            moves[(x, y)] += 1
            listing.append(f"  {k.split('|')[0]} '{k.split('|')[3]}': {x} -> {y}")
    print(f"sites old {len(A)} ({dict(Counter(A.values()))}), new {len(B)} ({dict(Counter(B.values()))}); "
          f"changed class: {sum(moves.values())}")
    for (x, y), n in moves.most_common():
        print(f"  {x} -> {y}: {n}")
    if do_list:
        print("\n".join(listing))


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--dump" in a:
        dump(a[a.index("--dump") + 1])
    else:
        i = a.index("--compare")
        compare(a[i + 1], a[i + 2], "--list" in a)
