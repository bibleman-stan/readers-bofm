"""W108 part 1 reach report (atu-method a1b3759, for its two-lens gate): the verses whose built lines change with SEAM_W108 on,
each removed / added break marked against the published edition (Stan's text) and Skousen's lines.

    python 5-machinery/scripts/w108_reach_report.py <run_off> <run_on> <repo_doc.md> <private_doc.md>

The repo doc carries Skousen as COUNTS only (CLAUDE.md: a list of his break positions may not be committed); the private doc
(for ~/Dropbox/bom-reader-private/reviews/) marks each break. Calibration (m23): a planted removed break in a copy of a verse
is counted; a verse identical in both runs yields no row.
"""
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import skousen_column as sc

REPO = Path(__file__).resolve().parents[2]
V5 = REPO / "data/text-files/v5-published"
HELD = {l.strip() for l in (REPO / "5-machinery/scripts/ud-fold-held.txt").read_text(encoding="utf-8").splitlines()
        if l.strip() and not l.startswith("#")}


def key_of(name):
    return re.sub(r"^\d+-|-2020.*$", "", name).replace("_", "").replace("wordsofmormon", "words-of-mormon")


def rows(off_dir, on_dir, band="oral"):
    out = []
    for f in sorted((Path(off_dir) / band).glob("*.txt")):
        A, B = sc.verses(f), sc.verses(Path(on_dir) / band / f.name)
        P = sc.verses(V5 / f.name)
        skf = sc.skousen_file(f, sc.SKOUSEN)
        S = sc.verses(skf) if skf else {}
        for cv in A:
            if A[cv] == B.get(cv):
                continue
            bo, bn = sc.breaks(A[cv]), sc.breaks(B.get(cv, []))
            bp, bs = sc.breaks(P.get(cv, [])), sc.breaks(S.get(cv, [])) if cv in S else None
            for pos in sorted(bo - bn):
                out.append((f"{key_of(f.stem)} {cv}", "removed", pos in bp, None if bs is None else pos in bs, A[cv], B[cv], P.get(cv)))
            for pos in sorted(bn - bo):
                out.append((f"{key_of(f.stem)} {cv}", "added", pos in bp, None if bs is None else pos in bs, A[cv], B[cv], P.get(cv)))
    return out


def main():
    off, on, doc, priv = sys.argv[1:5]
    rs = rows(off, on)
    # calibration: identical runs yield nothing
    if rows(off, off):
        print("CALIBRATION FAILED - a run against itself yields rows"); sys.exit(2)
    yn = lambda v: "-" if v is None else ("yes" if v else "no")
    verses = sorted({r[0] for r in rs})
    rem = [r for r in rs if r[1] == "removed"]
    L = ["# W108 part 1 reach: the extraposed-subject bar (SEAM_W108), oral band (2026-12-05)", "",
         "For atu-method's two-lens gate. FW-BAR-COMP \"reaches an extraposed subject next to its predicate\" (atu-nlp-wiki w108 (b),",
         "audited b13d4bc). Built on the folded parse; `5-machinery/scripts/w108_reach.py` lists the published breaks the bar",
         "reaches; this report lists the built-line changes (SEAM_W108 on vs off). \"held\" = on the UD-fold hold list (published",
         "lines kept until the single Stage B gate).", "",
         f"Verses changed: {len(verses)}; breaks removed: {len(rem)} (in Stan's published text: {sum(1 for r in rem if r[2])}; "
         f"Skousen breaks there: {sum(1 for r in rem if r[3])} of {sum(1 for r in rem if r[3] is not None)} with his lines); "
         f"breaks added: {len(rs) - len(rem)}.", ""]
    P = list(L)
    for v in verses:
        rr = [r for r in rs if r[0] == v]
        tag = " (held)" if v in HELD else ""
        L += [f"## {v}{tag}", "", "- published: " + " / ".join(rr[0][6] or []), "- off: " + " / ".join(rr[0][4]),
              "- on: " + " / ".join(rr[0][5]),
              "- " + "; ".join(f"break {r[1]}, in the published text: {yn(r[2])}" for r in rr), ""]
        P += [f"## {v}{tag}", "", "- published: " + " / ".join(rr[0][6] or []), "- off: " + " / ".join(rr[0][4]),
              "- on: " + " / ".join(rr[0][5]),
              "- " + "; ".join(f"break {r[1]}, in the published text: {yn(r[2])}, Skousen: {yn(r[3])}" for r in rr), ""]
    Path(doc).write_text("\n".join(L) + "\n", encoding="utf-8")
    Path(priv).write_text("\n".join(P) + "\n", encoding="utf-8")
    print(f"verses {len(verses)}; removed {len(rem)} (published {sum(1 for r in rem if r[2])}, Skousen {sum(1 for r in rem if r[3])}); "
          f"added {len(rs) - len(rem)}")


if __name__ == "__main__":
    main()
