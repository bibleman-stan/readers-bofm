"""Sweep (Stan 2026-12-04 on Alma 38:5 "… put your trust in God / even so much / ye shall be delivered …"): every
published (v5, read-aloud) line break at which the engine finds NO licensed seam candidate (seam_sim.Verse.cands) - a
break the input (v1 fabric / v2 rules / v4) carried that §2 step 1's seam list does not license, which the engine keeps
because it only re-splits and joins under its own rules. Breaks a final pin or a hold sets are flagged.

Calibration (m23): must find both of Alma 38:5's breaks around "even so much"; must not list Mosiah 18:7's
"… at the place of Mormon, / to hear the words of Alma." (a licensed S-a seam).

usage: unlicensed_break_sweep.py --out <report.md>"""
import sys, io, re, json, contextlib
from pathlib import Path
from collections import Counter
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.stdout.reconfigure(encoding="utf-8")
import seam_sim as ss, bofm_generate as g, skousen_column as sc

REPO = Path(__file__).resolve().parents[2]
V5 = REPO / "data/text-files/v5-published"


def main():
    outp = Path(sys.argv[sys.argv.index("--out") + 1])
    pins = json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"]
    holds = json.loads((REPO / "5-machinery/scripts/edition-flags.json").read_text(encoding="utf-8"))["holds"]
    rows, total = [], 0
    for bk, src in g.BOOKFILE.items():
        stem = Path(src).stem.lower()
        f = next(x for x in V5.glob("*-v5.txt") if re.sub(r"^\d+-|-2020.*$", "", x.stem) == stem)
        pub = {tuple(int(x) for x in k.split(":")): v for k, v in sc.verses(f).items()}
        with contextlib.redirect_stderr(io.StringIO()):
            p = g.parse_book(bk)
        ss.apply_a61(bk, p)
        for cv in sorted(pub):
            if cv not in p or len(pub[cv]) < 2:
                continue
            key = f"{bk} {cv[0]}:{cv[1]}"
            ss.CURRENT_VERSE = key
            lines = pub[cv]
            v = ss.Verse([" ".join(lines)], p[cv])
            offs = {oo for oo, _ty, _s, _i in v.cands}
            acc = 0
            for k in range(1, len(lines)):
                acc += len(ss.al(lines[k - 1]))
                total += 1
                if acc not in offs:
                    fl = "pinned" if key in pins else ("held" if key in holds else "")
                    rows.append((key, lines[k - 1][-40:], lines[k][:40], len(lines[k - 1].split()), len(lines[k].split()), fl))
    a385 = [r for r in rows if r[0] == "alma 38:5"]
    assert len(a385) >= 2 and any(r[2].startswith("even so much") for r in a385) and any(r[1].endswith("even so much") for r in a385), \
        f"calibration: must find Alma 38:5's two breaks around 'even so much' ({a385})"
    assert not any(r[0] == "mosiah 18:7" and r[2].startswith("to hear the words of Alma") for r in rows), "calibration: Mosiah 18:7 is licensed"
    short = [r for r in rows if min(r[3], r[4]) <= 3]
    by_book = Counter(r[0].split()[0] for r in rows)
    out = ["# Published breaks with no licensed seam (the engine keeps them; nothing re-examines them) - sweep", "",
           f"{len(rows)} of {total} published read-aloud breaks fall where the engine finds no licensed seam candidate "
           f"({len(rows) / total:.1%}); {len(short)} of them leave a side of 3 words or fewer; "
           f"{sum(1 for r in rows if r[5])} are in a pinned or held verse. Found from Stan's Alma 38:5. Some will be seams the "
           "engine's candidate list misses (a parse fault hides the seam) rather than unlicensed breaks: the list is for "
           "reading, not for a bulk join. Tool: `5-machinery/scripts/unlicensed_break_sweep.py`.", "",
           "By book: " + ", ".join(f"{b} {n}" for b, n in by_book.most_common()), "",
           "## Sides of 3 words or fewer first", "",
           "| verse | line ends | next starts | words before | words after | pin / hold |", "|---|---|---|---|---|---|"]
    out += [f"| {r[0]} | … {r[1]} | {r[2]} … | {r[3]} | {r[4]} | {r[5]} |" for r in sorted(rows, key=lambda r: (min(r[3], r[4]) > 3, r[0]))]
    outp.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(len(rows), "of", total, "breaks unlicensed;", len(short), "with a side <= 3 words")


if __name__ == "__main__":
    main()
