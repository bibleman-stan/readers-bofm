"""After merging a Lane B branch into main: list every line the branch ADDED to a file that is missing from main now.
A hand-merge or a resolver can silently drop branch lines (the noun-appos merge at e2450be lost the switch's run report).

    py -3 5-machinery/scripts/merge_loss_check.py <branch-tip> <branch-base> [file] [--at <rev>]

<branch-base> is the commit the branch started from. file defaults to 5-machinery/scripts/seam_sim.py; --at defaults to HEAD.
Prints the missing lines (blank lines ignored); exit 1 if any. A line the merge legitimately changed (a list union) shows up
here too - read each one. Calibration (m23): a planted missing line must be reported.
"""
import subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]


def show(rev, f):
    return subprocess.run(["git", "show", f"{rev}:{f}"], cwd=R, capture_output=True, text=True, encoding="utf-8").stdout


def added_lines(base, tip, f):
    d = subprocess.run(["git", "diff", base, tip, "--", f], cwd=R, capture_output=True, text=True, encoding="utf-8").stdout
    return [l[1:] for l in d.splitlines() if l.startswith("+") and not l.startswith("+++") and l[1:].strip()]


def missing(added, text):
    have = {l.rstrip() for l in text.splitlines()}
    return [l for l in added if l.rstrip() not in have]


def main():
    args = [a for a in sys.argv[1:]]
    at = "HEAD"
    if "--at" in args:
        i = args.index("--at"); at = args[i + 1]; del args[i:i + 2]
    tip, base = args[0], args[1]
    f = args[2] if len(args) > 2 else "5-machinery/scripts/seam_sim.py"
    assert missing(["PLANTED_LINE_XYZ = 1"], "a = 1\n") == ["PLANTED_LINE_XYZ = 1"], "calibration"
    add = added_lines(base, tip, f)
    miss = missing(add, show(at, f))
    print(f"{len(add)} lines added by {tip} over {base} in {f}; {len(miss)} missing at {at}:")
    for l in miss:
        print("   ", l[:200])
    sys.exit(1 if miss else 0)


if __name__ == "__main__":
    main()
