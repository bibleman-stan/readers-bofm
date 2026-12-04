"""Report only (atu-method 2026-12-04, on Stan's Alma 1:2): every published (v5, read-aloud) line break that falls
between a fronted S-d frame and the clause it opens, with its score parts - the seam's rank, its D3 parts (new referent
/ participant / action), any other motivation, and the size pressure of the joined line - and whether the D3 part is
DECISIVE (without it the score + pressure falls under the threshold). Framework l.104: a time / place discontinuity
"never [scores] the break between the frame and the clause it opens"; the wiki is asked whether that covers every D3 kind.

usage: d3_frame_breaks.py --out <report.md> [--inc15 <file of verse keys>]"""
import sys, io, re, json, contextlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.stdout.reconfigure(encoding="utf-8")
import seam_sim as ss, bofm_generate as g, skousen_column as sc

REPO = Path(__file__).resolve().parents[2]
V5 = REPO / "data/text-files/v5-published"
D3 = ("new referent", "new participant", "new action", "D3")
REPLACED_CUT = {"mormon 1:8", "mormon 2:2", "mormon 4:1", "ether 13:18", "2nephi 4:13"}


def main():
    outp = Path(sys.argv[sys.argv.index("--out") + 1])
    inc15 = set(Path(sys.argv[sys.argv.index("--inc15") + 1]).read_text(encoding="utf-8").split("\n")) if "--inc15" in sys.argv else set()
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
            key = f"{bk} {cv[0]}:{cv[1]}"
            ss.CURRENT_VERSE = key
            lines = pub[cv]
            if len(lines) < 2:
                continue
            j = " ".join(lines)
            v = ss.Verse([j], p[cv])
            starts, acc = [0], 0
            for l_ in lines:
                acc += len(ss.al(l_)); starts.append(acc)
            for k in range(1, len(lines)):
                o, a, b = starts[k], starts[k - 1], starts[k + 1]
                c = [(ty, s_, i_) for oo, ty, s_, i_ in v.cands if oo == o]
                if not c or not any("S-d" in ty for ty, _s, _i in c):
                    continue
                ty, s_, i_ = next(x for x in c if "S-d" in x[0])
                sc_, _x, why = ss.score(v, a, o, b, ty, s_, i_)[:3]
                if sc_ is None:
                    continue
                d3 = [w for w in why if any(m in w for m in D3)]
                other = [w for w in why if not any(m in w for m in D3) and "rank" not in w]
                words = len((lines[k - 1] + " " + lines[k]).split())
                pr = ss.pressure("oral", words)
                pr = 99 if pr is None else pr          # past the outer bound: a forced split, size decides
                d3v = sum(int(m.group(1)) for w in d3 for m in [re.search(r"\(([+-]?\d+)\)", w)] if m) or len(d3)
                decisive = bool(d3) and sc_ + pr >= ss.THRESHOLD and (sc_ - d3v) + pr < ss.THRESHOLD
                rows.append((key, lines[k - 1][-45:], lines[k][:45], ";".join(sorted(ty)), sc_, d3, other, words, pr, decisive))
    dec = [r for r in rows if r[9]]
    out = ["# D3 at the frame / clause edge - published read-aloud breaks after a fronted S-d frame (report only)", "",
           f"{len(rows)} published breaks fall at an S-d frame edge; at **{len(dec)}** the D3 part is decisive (without it, score + size "
           f"pressure < {ss.THRESHOLD}). Score parts per break; 'pressure' is the oral band's for the two lines joined. "
           "Flags: [inc15] = a verse increment 15 changed; [replaced a cut] = the break replaced a barred cut. Tool: "
           "`5-machinery/scripts/d3_frame_breaks.py`.", "",
           "| verse | flags | line ends | next starts | types | score | D3 parts | other parts | words | pressure | D3 decisive |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(rows, key=lambda r: (not r[9], r[0])):
        fl = " ".join(x for x in (("[inc15]" if r[0] in inc15 else ""), ("[replaced a cut]" if r[0] in REPLACED_CUT else "")) if x)
        out.append(f"| {r[0]} | {fl} | … {r[1]} | {r[2]} … | {r[3]} | {r[4]} | {'; '.join(r[5])} | {'; '.join(r[6])} | {r[7]} | {r[8]} | {'yes' if r[9] else ''} |")
    outp.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(len(rows), "S-d frame breaks;", len(dec), "D3-decisive")


if __name__ == "__main__":
    main()
