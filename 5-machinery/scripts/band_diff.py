"""Line diff of two seam_sim output folders, one band: every verse whose lines differ, before / after, with any
final pin or edition hold on it named (those verses keep their pinned / held lines when published).

usage: band_diff.py <base dir> <new dir> <band> <out.md> <title> [intro]"""
import sys, re, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.stdout.reconfigure(encoding="utf-8")
import bofm_generate as g, skousen_column as sc

REPO = Path(__file__).resolve().parents[2]


def main():
    base, new, band, outp, title = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], Path(sys.argv[4]), sys.argv[5]
    intro = sys.argv[6] if len(sys.argv) > 6 else ""
    pins = json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"]
    holds = json.loads((REPO / "5-machinery/scripts/edition-flags.json").read_text(encoding="utf-8"))["holds"]
    # the w102 (2) review set (atu-method 2026-12-04): verses frozen at published lines until Stan rules w103 - every reach
    # counts how many of its changes fall there, so the frozen work stays counted
    rv = REPO / "5-machinery/scripts/w102-review-held.txt"
    review = {k.strip() for k in rv.read_text(encoding="utf-8").splitlines() if k.strip()} if rv.exists() else set()
    in_review = 0
    stem2bk = {Path(src).stem.lower(): bk for bk, src in g.BOOKFILE.items()}
    out, n = [], 0
    for f in sorted((base / band).glob("*.txt")):
        A, B = sc.verses(f), sc.verses(new / band / f.name)
        bk = stem2bk.get(re.sub(r"^\d+-|-2020.*$", "", f.stem), f.stem)
        for r in A:
            if A[r] == B.get(r):
                continue
            n += 1
            key = f"{bk} {r}"
            note = " (pinned: publishes its pin)" if key in pins else (" (held: publishes its v5 lines)" if key in holds else "")
            if key in review:
                in_review += 1
                note += " (w102 review set: frozen until w103)"
            out += [f"## {key}{note}", "", "before:", ""] + [f"    {x}" for x in A[r]] + ["", "after:", ""] + \
                   [f"    {x}" for x in B.get(r, [])] + [""]
    head = f"**{n} verses** ({band} band); {in_review} of them in the w102 review set (frozen until w103, `5-machinery/scripts/w102-review-held.txt`)."
    outp.write_text("\n".join([f"# {title}", "", head, ""] + ([intro, ""] if intro else []) + out) + "\n", encoding="utf-8")
    print(n, "verses")


if __name__ == "__main__":
    main()
