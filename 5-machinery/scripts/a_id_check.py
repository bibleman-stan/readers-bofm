"""a-ID conservation (the wiki's request, mirroring atu-method's m-check aba2a30): every decision ID a1 .. a(N-1), where N is
bofm-pending-decisions.md's "Next ID", is either open in bofm-pending-decisions.md (a '### aK' heading) or logged in bofm-decision-log.md
(a '| **aK** |' row) - exactly once in total. Reports missing, duplicated and out-of-range IDs; exit 1 on any.
Calibration (m23): a planted duplicate and a planted gap are both caught before the real check runs.

    py -3 5-machinery/scripts/a_id_check.py
"""
import re, sys
from collections import Counter
from pathlib import Path
R = Path(__file__).resolve().parents[2]


def ids(pending, log):
    nxt = int(re.search(r"Next ID: \*\*a(\d+)\*\*", pending).group(1))
    open_ = re.findall(r"^### a(\d+)\b", pending, re.M)
    logged = re.findall(r"^\| \*\*a(\d+)\*\* \|", log, re.M)
    return nxt, Counter(int(x) for x in open_ + logged)


def problems(nxt, seen):
    missing = [k for k in range(1, nxt) if seen[k] == 0]
    dup = sorted(k for k, n in seen.items() if n > 1)
    over = sorted(k for k in seen if k >= nxt)
    return missing, dup, over


def calibrate():
    p = "Next ID: **a4**.\n### a3 - x\n"
    l = "| **a1** | d |\n| **a1** | d |\n"
    m, d, o = problems(*ids(p, l))
    assert m == [2] and d == [1] and o == [], (m, d, o)


def main():
    calibrate()
    pending = (R / "bofm-pending-decisions.md").read_text(encoding="utf-8")
    log = (R / "bofm-decision-log.md").read_text(encoding="utf-8")
    nxt, seen = ids(pending, log)
    missing, dup, over = problems(nxt, seen)
    print(f"a-IDs a1..a{nxt - 1}: {sum(1 for k in range(1, nxt) if seen[k] == 1)} conserved; "
          f"missing {missing or 'none'}; duplicated {dup or 'none'}; at/after Next ID {over or 'none'}")
    sys.exit(1 if (missing or dup or over) else 0)


if __name__ == "__main__":
    main()
