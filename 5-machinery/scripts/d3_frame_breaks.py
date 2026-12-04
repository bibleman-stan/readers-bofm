"""Report only (atu-method 2026-12-04, on Stan's Alma 1:2): every published (v5, read-aloud) line break that falls
between a fronted adverbial PHRASE frame and the clause it opens, with its score parts - the seam's rank, its D3 parts
(new referent / participant / action), any other motivation, and the size pressure of the joined line - and whether the
D3 part is DECISIVE (without it the score + pressure falls under the threshold). Framework l.104: a time / place
discontinuity "never [scores] the break between the frame and the clause it opens"; "A frame that is a clause keeps S-a's
default" - so clause frames are out of scope.

The frame-edge detector (calibrated in-script, atu-method's corrections 2026-12-04): the last word before the break ends
a dependent F of a clause head c, where
  - F is a phrase: obl / advmod (any subtype), with no clause inside it (no mark, no verb with a subject of its own);
  - F is fronted: it stands before c, and c's dependents before F are connectives only (cc, mark, punct, discourse);
  - c opens on the next line: c and everything of c after F lie after the break;
  - c is a predication with its own subject (or expletive) after the break.
Scored with SEAM_D3B_FRONT on (D3b only before a fronted frame, never at its edge).

usage: d3_frame_breaks.py --out <report.md> [--inc15 <file of verse keys>]"""
import os
os.environ.setdefault("SEAM_D3B_FRONT", "1")
import sys, io, re, json, contextlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.stdout.reconfigure(encoding="utf-8")
import seam_sim as ss, seam_probe as sp, bofm_generate as g, skousen_column as sc

REPO = Path(__file__).resolve().parents[2]
V5 = REPO / "data/text-files/v5-published"
D3 = ("new referent", "new participant", "new action", "D3")
REPLACED_CUT = {"mormon 1:8", "mormon 2:2", "mormon 4:1", "ether 13:18", "2nephi 4:13"}
CONNECT = ("cc", "mark", "punct", "discourse")
# calibration (m23): breaks the detector must find, and must not
MUST_FIND = {("alma", "1:2", "there was a man"), ("alma", "57:6", None), ("alma", "63:4", None)}
MUST_NOT = {("2nephi", "30:18", "shall at that day"), ("2nephi", "9:33", "for a knowledge"), ("3nephi", "28:1", "after that I am gone"),
            ("alma", "12:13", "then will our state"), ("alma", "33:22", "then cast about")}


def rel(by, k):
    return (by[k].deprel or "").split(":")[0]


def clausal(by, kids, span, k):
    """k's subtree holds a clause: a subordinator, or a verb with a subject of its own."""
    lo, hi = span[k]
    return any(j in by and (rel(by, j) == "mark" or (by[j].upos in ("VERB", "AUX") and any(rel(by, x) in ("nsubj", "csubj") for x in kids[j])))
               for j in range(lo, hi + 1))


def frame_edge(v, s, o):
    """(F, c) when the break at offset o falls between a fronted phrase frame F and the clause c it opens, else None."""
    by, kids, span = sp._tree(s)
    toks = [k for k in sorted(by) if by[k].upos != "PUNCT" and id(by[k]) in v.off]
    before = [k for k in toks if v.off[id(by[k])] < o]
    after = [k for k in toks if v.off[id(by[k])] >= o]
    if not before or not after:
        return None
    last, first = before[-1], after[0]
    for F in by:
        if rel(by, F) not in ("obl", "advmod") or not by[F].head or int(by[F].head) not in by:
            continue
        lo, hi = span[F]
        if max(k for k in range(lo, hi + 1) if k in by and by[k].upos != "PUNCT") != last:
            continue
        if clausal(by, kids, span, F):
            continue                                   # a clause, not a phrase
        c = int(by[F].head)
        if c < first or not any(rel(by, x) in ("nsubj", "csubj", "expl") and span[x][0] >= first for x in kids[c]):
            continue                                   # the clause opens after the break, with its own subject there: a
            # subjectless "clause" is a misparse here (2 Ne 9:33: "for a knowledge … shall smite them" read as a
            # for-phrase on a subjectless verb, "Wo unto the uncircumcised" as its fronted frame)
        # fronted: whatever of c stands before the break is connectives or other phrase frames (stacked: "in the first
        # year, in the land of X, / there was"), never a subject, object or clause - else the clause began before it
        if any(x != F and span[x][0] < first and rel(by, x) not in CONNECT
               and not (rel(by, x) in ("obl", "advmod") and not clausal(by, kids, span, x)) for x in kids[c]):
            continue
        return F, c
    return None


def stan_col(key, line_start):
    """Stan's lines at this break: an ANCHORS_SPLIT phrase opening the line (he breaks here), a MUST_NOT phrase (he does
    not), or the verse is his override / a final pin."""
    bk, cv = key.split(" ")
    cvt = tuple(int(x) for x in cv.split(":"))
    ls = line_start.lower()
    out = []
    for variants in ss.ANCHORS_SPLIT.get((bk, cvt), []):
        if any(ls.startswith(ph) for ph in variants):
            out.append("Stan breaks here (anchor)")
            break
    else:
        if (bk, cvt) in ss.ANCHORS_SPLIT:
            out.append("Stan line: no break here")
    for m in ss.MUST_NOT:
        if m[0] == bk and m[1] == cvt and ls.startswith(m[2]):
            out.append("Stan: must not open here")
    if key in ss.STAN_OV_VERSES:
        out.append("Stan override verse")
    return "; ".join(out)


def main():
    outp = Path(sys.argv[sys.argv.index("--out") + 1])
    inc15 = set(Path(sys.argv[sys.argv.index("--inc15") + 1]).read_text(encoding="utf-8").split("\n")) if "--inc15" in sys.argv else set()
    pins = json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"]
    rows, found = [], set()
    calib = {(b, c) for b, c, _p in MUST_FIND | MUST_NOT}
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
            j = " ".join(lines)
            v = ss.Verse([j], p[cv])
            starts, acc = [0], 0
            for l_ in lines:
                acc += len(ss.al(l_)); starts.append(acc)
            # calibration: the must-not breaks are tested on the verse joined at that phrase, published or not
            for (cb, ccv, ph) in MUST_NOT:
                if (cb, ccv) == (bk, f"{cv[0]}:{cv[1]}"):
                    o_ = len(ss.al(j[:j.index(ph)]))
                    assert not any(frame_edge(v, s_, o_) for s_ in p[cv]), f"calibration: the frame-edge detector must not find {key} / {ph!r}"
            for k in range(1, len(lines)):
                o, a, b = starts[k], starts[k - 1], starts[k + 1]
                hit = next((x for x in (frame_edge(v, s_, o) for s_ in p[cv]) if x), None)
                if not hit:
                    continue
                found.add((bk, f"{cv[0]}:{cv[1]}"))
                c = [(ty, s_, i_) for oo, ty, s_, i_ in v.cands if oo == o]
                if not c:
                    rows.append((key, lines[k - 1][-45:], lines[k][:45], "(no seam)", None, [], [], 0, None, False, stan_col(key, lines[k])))
                    continue
                ty, s_, i_ = next((x for x in c if "S-d" in x[0]), c[0])
                sc_, _x, why = ss.score(v, a, o, b, ty, s_, i_)[:3]
                if sc_ is None:
                    rows.append((key, lines[k - 1][-45:], lines[k][:45], ";".join(sorted(ty)), None, [], why, 0, None, False, stan_col(key, lines[k])))
                    continue
                d3 = [w for w in why if any(m in w for m in D3)]
                other = [w for w in why if not any(m in w for m in D3) and "rank" not in w]
                words = len((lines[k - 1] + " " + lines[k]).split())
                pr = ss.pressure("oral", words)
                pr = 99 if pr is None else pr          # past the outer bound: a forced split, size decides
                d3v = sum(int(m.group(1)) for w in d3 for m in [re.search(r"\(([+-]?\d+)\)", w)] if m) or len(d3)
                decisive = bool(d3) and sc_ + pr >= ss.THRESHOLD and (sc_ - d3v) + pr < ss.THRESHOLD
                rows.append((key, lines[k - 1][-45:], lines[k][:45], ";".join(sorted(ty)), sc_, d3, other, words, pr, decisive,
                             stan_col(key, lines[k])))
    for bk, cv, _ph in MUST_FIND:
        assert (bk, cv) in found, f"calibration: the frame-edge detector must find {bk} {cv}"
    dec = [r for r in rows if r[9]]
    out = ["# D3 at the frame / clause edge - published read-aloud breaks after a fronted PHRASE frame (report only)", "",
           f"Detector calibrated (in-script): finds Alma 1:2, 57:6, 63:4; refuses 2 Ne 30:18 (subject | verb), 2 Ne 9:33 "
           "(exclamation | reason clause), 3 Ne 28:1 (trailing clause), Alma 12:13 and Alma 33:22 (clause frames, which keep "
           "S-a's default under l.104). Scored with SEAM_D3B_FRONT on.", "",
           f"{len(rows)} published breaks fall at a phrase-frame edge; at **{len(dec)}** the D3 part is decisive (without it, "
           f"score + size pressure < {ss.THRESHOLD}). 'pressure' is the oral band's for the two lines joined (99 = past the outer "
           "bound: a forced split). Flags: [inc15] a verse increment 15 changed; [replaced a cut] the break replaced a barred "
           "cut; [pinned] a final pin. Stan column (w97): his anchor / must-not / override lines at this break. Tool: "
           "`5-machinery/scripts/d3_frame_breaks.py`.", "",
           "| verse | flags | line ends | next starts | types | score | D3 parts | other parts | words | pressure | D3 decisive | Stan |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(rows, key=lambda r: (not r[9], r[0])):
        fl = " ".join(x for x in (("[inc15]" if r[0] in inc15 else ""), ("[replaced a cut]" if r[0] in REPLACED_CUT else ""),
                                  ("[pinned]" if r[0] in pins else "")) if x)
        out.append(f"| {r[0]} | {fl} | … {r[1]} | {r[2]} … | {r[3]} | {'barred' if r[4] is None else r[4]} | {'; '.join(r[5])} | "
                   f"{'; '.join(r[6])} | {r[7]} | {'' if r[8] is None else r[8]} | {'yes' if r[9] else ''} | {r[10]} |")
    outp.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(len(rows), "phrase-frame breaks;", len(dec), "D3-decisive")


if __name__ == "__main__":
    main()
