"""Publish the edition: lay out the generator's assembled lines (data/text-files/v4-assembled/) with the
w37 seam simulation (seam_sim.py, read-aloud band) and write the result to data/text-files/v5-published/,
which build_book.py and the validators read. Shipped by Stan 2026-12-03 ("ship the preview version;
it's an improvement").

Refuses to write unless every verse's words, headers and order are identical to v4-assembled (only line
breaks may differ) and the simulation's own calibration passed (it exits non-zero otherwise).

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/publish_edition.py [--dry-run]
then: py -3 build_book.py --all booklist.txt --out books/ ; bump sw.js
"""
import re, sys, shutil, subprocess, tempfile, os
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
ASSEMBLED = REPO / "data/text-files/v4-assembled"
PUBLISHED = REPO / "data/text-files/v5-published"


def blocks(text):
    out, cur = [], None
    for ln in text.splitlines():
        s = ln.strip()
        if not s:
            continue
        if re.fullmatch(r"\d+:\d+", s):
            cur = [s, []]; out.append(cur)
        elif cur is None:
            out.append([s, []])
        else:
            cur[1].append(s)
    return out


def main():
    dry = "--dry-run" in sys.argv
    with tempfile.TemporaryDirectory() as td:
        r = subprocess.run([sys.executable, str(REPO / "5-machinery/scripts/seam_sim.py"), td],
                           cwd=REPO, env=os.environ.copy(), capture_output=True, text=True, encoding="utf-8")
        if r.returncode != 0:
            print(r.stdout[-2000:], r.stderr[-3000:])
            sys.exit("seam_sim failed (calibration or error): nothing written")
        oral = Path(td) / "oral"
        bad, lines_old, lines_new = 0, 0, 0
        for f in sorted(ASSEMBLED.glob("*-v5.txt")):
            A, B = blocks(f.read_text(encoding="utf-8")), blocks((oral / f.name).read_text(encoding="utf-8"))
            if [x[0] for x in A] != [x[0] for x in B]:
                print(f.name, "verse headers or order differ"); bad += 1; continue
            for x, y in zip(A, B):
                if " ".join(x[1]).split() != " ".join(y[1]).split():
                    print(f.name, x[0], "words differ"); bad += 1
            lines_old += sum(len(x[1]) for x in A); lines_new += sum(len(x[1]) for x in B)
        if bad:
            sys.exit(f"{bad} parity failures: nothing written")
        print(f"parity: words identical in all books; lines {lines_old:,} assembled -> {lines_new:,} published")
        if dry:
            print("dry run: v5-published not written"); return
        for f in sorted(oral.glob("*-v5.txt")):
            shutil.copyfile(f, PUBLISHED / f.name)
        print(f"wrote {PUBLISHED}")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
