"""Resolve seam_sim.py merge conflicts that are pure LIST UNIONS (release train, m147: Lane B branches each add their switch
to _batch_on() and their log to the log-clear tuple, so every merge collides there).

    py -3 5-machinery/scripts/merge_list_unions.py [path/to/seam_sim.py]

Handles exactly two shapes, and refuses (exit 1, file untouched) on any other conflict block - resolve those by hand:
  - the _batch_on() list tail ('... if globals().get(f)]'): the union of the ("SEAM_X", "X") pairs, HEAD's order first;
  - the log-clear tuple tail ('...LOG, ...):'): the union of the names.
After resolving, it CHECKS (atu-method 2026-12-06, after a hand-merge of the review-held union broke a line): the file parses,
no conflict marker is left, and every switch pair / log name that either side of every resolved block carried is present in the
output. Calibration (m23): a planted block whose union drops a name must fail the check.
"""
import ast, re, sys
from pathlib import Path

BLK = re.compile(r"<<<<<<< [^\r\n]*\r?\n(.*?)=======\r?\n(.*?)>>>>>>> [^\r\n]*\r?\n", re.S)
PAIR = re.compile(r'\("[A-Z0-9_]+", "[A-Z0-9_]+"\)')
NAME = re.compile(r"\b[A-Z][A-Z0-9_]+\b")


def resolve_block(a, b, nl):
    if "if globals().get(f)]" in a and "if globals().get(f)]" in b:
        pa, pb = PAIR.findall(a), PAIR.findall(b)
        return "                           " + ", ".join(pa + [x for x in pb if x not in pa]) + ") if globals().get(f)]" + nl, pa + pb
    if a.rstrip().endswith("):") and b.rstrip().endswith("):") and "LOG" in a and "LOG" in b and "(" not in a.replace("):", ""):
        na, nb = NAME.findall(a), NAME.findall(b)
        return "                 " + ", ".join(na + [x for x in nb if x not in na]) + "):" + nl, na + nb
    return None, None


def resolve(t):
    nl = "\r\n" if "\r\n" in t else "\n"
    need, bad = [], []

    def fix(m):
        out, names = resolve_block(m.group(1), m.group(2), nl)
        if out is None:
            bad.append(m.group(0))
            return m.group(0)
        need.extend(names)
        return out
    n = len(BLK.findall(t))
    t2 = BLK.sub(fix, t)
    return t2, n, need, bad


def check(t2, need):
    ast.parse(t2)                                          # the file must parse
    assert "<<<<<<<" not in t2 and ">>>>>>>" not in t2, "conflict marker left"
    missing = sorted({x for x in need if x not in t2})
    assert not missing, f"names dropped by the union: {missing}"


def calibrate():
    a = '                 A_LOG, B_LOG):\n'
    b = '                 A_LOG, C_LOG):\n'
    out, names = resolve_block(a, b, "\n")
    assert "C_LOG" in out and "B_LOG" in out
    try:                                                   # a union that drops a name must fail the check
        check("x = (A_LOG, B_LOG)\n", names)
    except AssertionError:
        pass
    else:
        raise SystemExit("calibration: the check did not catch a dropped name")


def main():
    calibrate()
    p = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "seam_sim.py"
    t = p.read_bytes().decode("utf-8")
    t2, n, need, bad = resolve(t)
    if bad:
        print(f"REFUSE: {len(bad)} conflict block(s) are not list unions - resolve by hand:")
        for b_ in bad:
            print(b_[:600])
        sys.exit(1)
    check(t2, need)
    p.write_bytes(t2.encode("utf-8"))
    print(f"resolved {n} list-union conflict(s); parses; all {len(set(need))} names kept")


if __name__ == "__main__":
    main()
