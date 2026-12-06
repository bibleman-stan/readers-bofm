"""The UD fold's hold list (atu-method's staged fold, 2026-12-05: the parse audit's corrections fold into v0-cache now; every
verse whose built lines differ from v5-published is held at its published lines until the two lenses clear it - m41).

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/ud_fold_hold.py [--run <existing seam_sim dir>]

Builds with the shipped flags on the live (folded) parse - or reads --run - compares the read-aloud (oral, published) band
with data/text-files/v5-published verse by verse, and writes 5-machinery/scripts/ud-fold-held.txt: one 'book c:v' per line,
the verses whose lines differ. publish_edition.py restores each listed verse to its published lines with the reason "UD fold:
lines held until gated (atu-method staged fold)". Prints the count and every verse, always.

Calibration (m23), before the list is written: the comparison must flag a planted one-break change in a copy of the build and
must flag nothing between v5 and itself; and 1 Ne 16:23 (the 1 Ne gate ruled its folded line a bad break) must be on the
list when its lines differ. A failed calibration exits 2.
"""
import io, os, re, sys, json, shutil, tempfile, subprocess
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import skousen_column as sc

REPO = Path(__file__).resolve().parents[2]
V5 = REPO / "data/text-files/v5-published"
OUT = REPO / "5-machinery/scripts/ud-fold-held.txt"


def key_of(f):
    return re.sub(r"^\d+-|-2020.*$", "", f.stem).replace("_", "").replace("wordsofmormon", "words-of-mormon")


def differing(build_oral, ref=V5):
    out = []
    for f in sorted(Path(ref).glob("*-v5.txt")):
        A, B = sc.verses(f), sc.verses(Path(build_oral) / f.name)
        bk = key_of(f)
        out += [f"{bk} {cv}" for cv in A if [sc.al(x) for x in A[cv]] != [sc.al(x) for x in B.get(cv, [])]
                or A[cv] != B.get(cv, [])]
    return out


def calibrate(build_oral):
    """must-not: v5 against itself flags nothing; must-find: a join planted in a verse that is identical to v5 is flagged."""
    if differing(V5, V5):
        return "v5 against itself shows a difference"
    base = set(differing(build_oral))
    with tempfile.TemporaryDirectory() as td:
        cp = Path(td) / "oral"
        shutil.copytree(build_oral, cp)
        f = sorted(cp.glob("*-v5.txt"))[0]
        bk = key_of(f)
        L = f.read_text(encoding="utf-8").splitlines()
        cur, planted = None, None
        for i, ln in enumerate(L):
            s = ln.strip()
            if re.fullmatch(r"\d+:\d+", s):
                cur = s; continue
            if cur and s and f"{bk} {cur}" not in base and i + 1 < len(L) and L[i + 1].strip() \
                    and not re.fullmatch(r"\d+:\d+", L[i + 1].strip()):
                L[i:i + 2] = [L[i].rstrip() + " " + L[i + 1].strip()]
                planted = f"{bk} {cur}"; break
        if planted is None:
            return "no unheld multi-line verse to plant in"
        f.write_text("\n".join(L) + "\n", encoding="utf-8")
        if planted not in set(differing(cp)):
            return f"a planted join ({planted}) is not flagged"
    return None


def main():
    a = sys.argv[1:]
    if "--run" in a:
        run = Path(a[a.index("--run") + 1])
    else:
        run = Path(tempfile.mkdtemp()) / "build"
        r = subprocess.run([sys.executable, str(REPO / "5-machinery/scripts/seam_sim.py"), str(run)], cwd=REPO,
                           capture_output=True, text=True, encoding="utf-8")
        if r.returncode != 0:
            print(r.stdout[-1500:], r.stderr[-2500:]); sys.exit("seam_sim failed")
    err = calibrate(run / "oral")
    held = differing(run / "oral")
    if not err:
        b16 = sc.verses(next(V5.glob("01-*-v5.txt"))).get("16:23")
        n16 = sc.verses(next((run / "oral").glob("01-*-v5.txt"))).get("16:23")
        if b16 != n16 and "1nephi 16:23" not in held:
            err = "1 Ne 16:23 differs but is not held"
    if err:
        print(f"CALIBRATION FAILED - {err}"); sys.exit(2)
    OUT.write_text("# UD fold: lines held until gated (atu-method staged fold, 2026-12-05) - one 'book c:v' per line\n"
                   + "\n".join(held) + "\n", encoding="utf-8")
    by = {}
    for h in held:
        by.setdefault(h.split()[0], []).append(h.split()[1])
    print(f"held {len(held)} verses -> {OUT.name}: " + "; ".join(f"{b} {len(v)}" for b, v in sorted(by.items())))
    for b, v in sorted(by.items()):
        print(f"  {b}: {', '.join(v)}")


if __name__ == "__main__":
    main()
