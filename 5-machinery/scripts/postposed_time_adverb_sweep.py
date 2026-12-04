"""Sweep (atu-method 2026-12-04, Alma 9:26 "And not many days / hence the Son of God shall come"): a postposed time
adverb (hence / ago / since / before / after) right after its time noun phrase ("many days hence", "a long time ago"),
with the parse's attachment and whether a published (v5, read-aloud) line break falls between the noun and the adverb.

Calibration (m23): must find Alma 9:26's published cut.

usage: postposed_time_adverb_sweep.py --out <report.md>"""
import sys, io, re, contextlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.stdout.reconfigure(encoding="utf-8")
import seam_sim as ss, seam_probe as sp, bofm_generate as g, skousen_column as sc, boundary_matrix as bm

REPO = Path(__file__).resolve().parents[2]
V5 = REPO / "data/text-files/v5-published"
POST = ("hence", "ago", "since", "before", "after", "afterward", "afterwards", "hereafter")
TIME_N = set(bm.TIME_NOUNS) | {"day", "days", "year", "years", "month", "months", "time", "times", "season", "while", "hour", "hours",
                                "week", "weeks", "night", "nights", "generation", "generations"}


def main():
    outp = Path(sys.argv[sys.argv.index("--out") + 1])
    rows = []
    for bk, src in g.BOOKFILE.items():
        stem = Path(src).stem.lower()
        f = next(x for x in V5.glob("*-v5.txt") if re.sub(r"^\d+-|-2020.*$", "", x.stem) == stem)
        pub = {tuple(int(x) for x in k.split(":")): v for k, v in sc.verses(f).items()}
        with contextlib.redirect_stderr(io.StringIO()):
            p = g.parse_book(bk)
        ss.apply_a61(bk, p)
        for cv in sorted(pub):
            if cv not in p:
                continue
            lines = pub[cv]
            ss.CURRENT_VERSE = f"{bk} {cv[0]}:{cv[1]}"
            v = ss.Verse([" ".join(lines)], p[cv])
            starts, acc = set(), 0
            for l_ in lines[:-1]:
                acc += len(ss.al(l_)); starts.add(acc)
            for s in p[cv]:
                by, kids, span = sp._tree(s)
                for k in sorted(by):
                    if (by[k].form or "").lower() not in POST or k - 1 not in by:
                        continue
                    n = by[k - 1]
                    if (n.form or "").lower() not in TIME_N:
                        continue
                    if id(by[k]) not in v.off:
                        continue
                    cut = v.off[id(by[k])] in starts
                    head = by.get(int(by[k].head)) if by[k].head else None
                    on_noun = head is n
                    ctx = " ".join(by[j].form for j in range(max(1, k - 5), min(max(by), k + 6) + 1) if j in by)
                    rows.append((f"{bk} {cv[0]}:{cv[1]}", ctx, (by[k].deprel or ""), head.form if head else "ROOT", on_noun, cut))
    assert any(r[0] == "alma 9:26" and r[5] for r in rows), "calibration: must find Alma 9:26's published cut"
    cuts = [r for r in rows if r[5]]
    out = ["# Postposed time adverb cut from its time noun (hence / ago / since …) - sweep", "",
           f"{len(rows)} occurrences of a time noun + postposed time adverb; a published read-aloud break falls between them at "
           f"**{len(cuts)}**; the parse hangs the adverb on the noun at {sum(1 for r in rows if r[4])}. "
           "Tool: `5-machinery/scripts/postposed_time_adverb_sweep.py`.", "",
           "| verse | context | adverb's deprel | hung on | on the noun | published cut |", "|---|---|---|---|---|---|"]
    out += [f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {'yes' if r[4] else ''} | {'**yes**' if r[5] else ''} |"
            for r in sorted(rows, key=lambda r: (not r[5], r[0]))]
    outp.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(len(rows), "occurrences;", len(cuts), "published cuts")


if __name__ == "__main__":
    main()
