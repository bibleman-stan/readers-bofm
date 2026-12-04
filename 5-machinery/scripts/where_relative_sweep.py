"""Sweep (Stan 2026-12-04 on 1 Ne 5:8 "and given them power / whereby they could accomplish …"): a relative adverb
(whereby, wherein, whereof, wherewith, whereunto, whereon, whereupon) right after a noun, which the parse reads as the
MARK of an adverbial clause (so the seam before it looks like an ordinary clause seam) instead of a relative clause on
that noun. Lists each with the parse's reading and whether a published (v5, read-aloud) break falls before it.

Calibration (m23): must find 1 Ne 5:8 "power / whereby" read as mark, with a published break.

usage: where_relative_sweep.py --out <report.md>"""
import sys, io, re, contextlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.stdout.reconfigure(encoding="utf-8")
import seam_sim as ss, seam_probe as sp, bofm_generate as g, skousen_column as sc

REPO = Path(__file__).resolve().parents[2]
V5 = REPO / "data/text-files/v5-published"
WH = ("whereby", "wherein", "whereof", "wherewith", "whereunto", "whereon", "whereupon", "wherefrom", "whereinto")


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
                    if (by[k].form or "").lower() not in WH or id(by[k]) not in v.off:
                        continue
                    prev = next((by[j] for j in range(k - 1, 0, -1) if j in by and by[j].upos != "PUNCT"), None)
                    if prev is None or prev.upos not in ("NOUN", "PROPN", "PRON"):
                        continue
                    hd = by.get(int(by[k].head)) if by[k].head else None
                    clause_rel = (hd.deprel or "") if hd is not None else ""
                    reading = "relative on the noun" if clause_rel.startswith("acl") and hd.head and by.get(int(hd.head)) is prev \
                        else f"{(by[k].deprel or '')} of a {clause_rel or 'root'} clause on '{by[int(hd.head)].form if hd is not None and hd.head and int(hd.head) in by else '-'}'"
                    ctx = " ".join(by[j].form for j in range(max(1, k - 5), min(max(by), k + 7) + 1) if j in by)
                    rows.append((f"{bk} {cv[0]}:{cv[1]}", ctx, (by[k].form or "").lower(), reading, v.off[id(by[k])] in starts))
    assert any(r[0] == "1nephi 5:8" and r[2] == "whereby" and r[4] and not r[3].startswith("relative") for r in rows), \
        "calibration: must find 1 Ne 5:8 'power / whereby' read as a mark, with a published break"
    mis = [r for r in rows if not r[3].startswith("relative")]
    out = ["# A relative adverb (whereby, wherein, whereof …) after a noun, as the parse reads it - sweep", "",
           f"{len(rows)} occurrences right after a noun; the parse reads **{len(mis)}** as something other than a relative on that "
           f"noun; a published read-aloud break falls before {sum(1 for r in rows if r[4])} ({sum(1 for r in mis if r[4])} of the "
           "misread). Found from Stan's 1 Ne 5:8. Tool: `5-machinery/scripts/where_relative_sweep.py`.", "",
           "| verse | context | word | parse reading | published break before |", "|---|---|---|---|---|"]
    out += [f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {'**yes**' if r[4] else ''} |" for r in sorted(rows, key=lambda r: (not r[4], r[0]))]
    outp.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(len(rows), "after a noun;", len(mis), "misread;", sum(1 for r in rows if r[4]), "published breaks before")


if __name__ == "__main__":
    main()
