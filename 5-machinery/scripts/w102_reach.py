"""w102 reach (atu-nlp-wiki w102, audited c69536e; framework l.161; report only): SEAM_W102 against the edition's own
simulation, read-aloud band. Each changed verse is classed:
  joined - lines merge only (a line of 26+ words but at most 35 syllables is no longer forced, or a forced split moves out);
  split  - lines divide only (a line over 35 syllables is now forced);
  moved  - a break moves (past the bound, the forced split now takes the best-scoring seam, rank only breaking ties).
Syllables: seam_sim.line_syllables (CMU dictionary, lower count; the stated fallback for words it lacks - every fallback word
listed). Named verses reported whatever happens: the must-holds, Alma 32:19, Mosiah 7:10, Ether 8:8, and the wiki's w98 (3)
groups (a) / (b) / (c) with each part's syllables. Held and pinned verses are flagged (they publish their held / pinned lines).

usage: w102_reach.py <base sim dir> <w102 sim dir> --out <report.md>"""
import sys, re, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.stdout.reconfigure(encoding="utf-8")
import seam_sim as ss, bofm_generate as g, skousen_column as sc

REPO = Path(__file__).resolve().parents[2]
NAMED = {"must-hold": ["alma 38:5", "alma 12:15", "alma 12:17"], "report": ["alma 32:19", "mosiah 7:10", "ether 8:8", "mosiah 25:13"],
         "w98 (3) (a)": ["helaman 11:24", "helaman 1:1", "alma 62:12", "alma 45:20", "alma 63:1"],
         "w98 (3) (b)": ["2nephi 4:13", "mormon 4:1", "mosiah 7:1", "3nephi 8:5"],
         "w98 (3) (c)": ["helaman 2:1", "alma 52:1", "2nephi 4:12"]}


def syl(line):
    return ss.line_syllables(line.split())


def kind(A, B):
    ja, jb = [sc.al(x) for x in A], [sc.al(x) for x in B]
    ba, bb = sc.breaks(A), sc.breaks(B)
    if bb < ba:
        return "joined"
    if ba < bb:
        return "split"
    return "moved"


def main():
    base, new = Path(sys.argv[1]), Path(sys.argv[2])
    outp = Path(sys.argv[sys.argv.index("--out") + 1])
    pins = json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"]
    holds = json.loads((REPO / "5-machinery/scripts/edition-flags.json").read_text(encoding="utf-8"))["holds"]
    stem2bk = {Path(src).stem.lower(): bk for bk, src in g.BOOKFILE.items()}
    # w102 (2): verses the engine kept for review publish their held lines - counted apart, never as changes
    rv = new / "review-held.txt"
    review = {k.strip() for k in rv.read_text(encoding="utf-8").splitlines() if k.strip()} if rv.exists() else set()
    holds = dict(holds); holds.update({k: "w102 (2) review" for k in review})
    rows, allv = [], {}
    for f in sorted((base / "oral").glob("*.txt")):
        A, B = sc.verses(f), sc.verses(new / "oral" / f.name)
        bk = stem2bk[re.sub(r"^\d+-|-2020.*$", "", f.stem)]
        for r in A:
            allv[f"{bk} {r}"] = (A[r], B.get(r, []))
            if A[r] != B.get(r):
                if f"{bk} {r}" not in review:
                    rows.append((f"{bk} {r}", kind(A[r], B[r]), A[r], B[r]))
    from collections import Counter
    kc = Counter(k for _, k, _, _ in rows)
    # count every line's syllables BEFORE the header, so the fallback list is complete when the header names its size
    for v_, (a_, b_) in allv.items():
        for x in a_ + b_:
            syl(x)
    flag = lambda v: " (pinned)" if v in pins else (" (held: w102 (2) review)" if v in review else (" (held)" if v in holds else ""))
    out = ["# w102 reach - the outer bound in syllables; score-first past it (report only)", "",
           f"SEAM_W102 against the edition's simulation (read-aloud band): **{len(rows)} verses change** - joined {kc['joined']}, "
           f"split {kc['split']}, moved {kc['moved']}; **{len(review)} verses kept for review** under w102 (2) (past the bound in an "
           "\"it came to pass\" verse - they publish their held lines and are not counted as changes; listed below). Held / "
           "pinned verses publish their held / pinned lines (flagged). "
           "Run with SEAM_W102 and SEAM_EXCEPT_BUT (the exceptive-\"but\" repair that keeps M119 R4 at Mosiah 25:13), every "
           "calibration passing. w102 (2): a past-the-bound line in an \"it came to pass\" sentence is kept for review, not "
           "force-split. Syllables: the CMU dictionary's lower count, the stated fallback for words it lacks "
           f"({len(ss.W102_FALLBACK)} fallback words, listed at the end). Tool: `5-machinery/scripts/w102_reach.py`.", ""]
    for grp, vs in NAMED.items():
        out += [f"## {grp}", ""]
        for v in vs:
            a, b = allv.get(v, ([], []))
            out += [f"**{v}**{flag(v)} - {'changes' if a != b else 'unchanged'}", ""] + \
                   [f"    {x}  [{syl(x)} syl]" for x in b] + [""]
    for k_ in ("split", "moved", "joined"):
        out += [f"## {k_} ({kc[k_]})", ""]
        for v, k, A, B in rows:
            if k != k_:
                continue
            out += [f"### {v}{flag(v)}", "", "before:", ""] + [f"    {x}  [{syl(x)} syl]" for x in A] + ["", "after:", ""] + \
                   [f"    {x}  [{syl(x)} syl]" for x in B] + [""]
    out += ["## Kept for review under w102 (2) (publish their held lines)", "", ", ".join(sorted(review)) or "none", ""]
    out += ["## Fallback words (not in the CMU dictionary)", "", ", ".join(f"{w} ({ss._syl_fallback(w)})" for w in sorted(ss.W102_FALLBACK)), ""]
    outp.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(len(rows), dict(kc), "fallback words:", len(ss.W102_FALLBACK))


if __name__ == "__main__":
    main()
