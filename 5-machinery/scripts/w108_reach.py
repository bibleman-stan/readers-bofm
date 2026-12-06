"""W108 part 1 reach (atu-method a1b3759): every published break (v5) that seam_sim.w108_bar would bar - a postponed subject
clause (that- / to- / if-) after anticipatory 'it', cut from its predicate with nothing interrupting.

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/w108_reach.py [--it expl|expl+nsubj] [--list]

Reads the live parse (the loader + apply_a61) and data/text-files/v5-published. A line boundary is mapped to the token that
opens the next line by cumulative letter count (punctuation-free), within a sentence; a boundary between sentences is skipped.
Reports the barred published breaks by mark and by the 'it' that licenses them, and every one with --list. Also reports the
sites the bar finds in the parse at all (break or not), for the if-clause count atu-method asked for.

Calibration (m23): must-find Mosiah 9:10 'of king Laman, / to bring' and Alma 37:12 'And it may suffice / if I only say'
(the latter needs --it expl+nsubj on a parse with 'it' nsubj); must-not: no 'And it came to pass that' boundary is barred, and
a boundary with an interrupting adjunct (a planted obl between predicate and clause) is not.
"""
import io, re, os, sys, contextlib
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
a_ = sys.argv[1:]
if "--it" in a_:
    os.environ["SEAM_W108_IT"] = a_[a_.index("--it") + 1]
import seam_sim as ss, bofm_generate as g
import skousen_column as sc

V5 = Path(__file__).resolve().parents[2] / "data/text-files/v5-published"
alnum = lambda s: len(re.sub(r"[^A-Za-z0-9]", "", s or ""))


def boundaries(lines, sents):
    """[(sentence, token id opening the next line, line-1 ids)] for each line boundary inside a sentence."""
    toks = [(sn, t) for sn, s in enumerate(sents) for t in s]
    cum, pos = [], 0
    for sn, t in toks:
        pos += alnum(t.form); cum.append(pos)
    out, at, prev_ids = [], 0, None
    line_starts = []
    for ln in lines[:-1]:
        at += alnum(ln); line_starts.append(at)
    for b in line_starts:
        # the first token whose letters start after b
        k = next((n for n, (sn, t) in enumerate(toks) if alnum(t.form) and cum[n] - alnum(t.form) >= b), None)
        if k is None or k == 0:
            continue
        if cum[k] - alnum(toks[k][1].form) != b:
            continue                                  # misaligned (a word split differently) - skipped
        sn, t = toks[k]
        # previous non-punct token in the same sentence
        pk = next((n for n in range(k - 1, -1, -1) if alnum(toks[n][1].form)), None)
        if pk is None or toks[pk][0] != sn:
            continue
        out.append((sn, int(t.id)))
    return out


def scan(do_list):
    barred, sites = [], Counter()
    for f in sorted(V5.glob("*-v5.txt")):
        bk = re.sub(r"^\d+-|-2020.*$", "", f.stem).replace("_", "").replace("wordsofmormon", "words-of-mormon")
        with contextlib.redirect_stderr(io.StringIO()):
            p = g.parse_book(bk)
        ss.apply_a61(bk, p)
        for cv, lines in sc.verses(f).items():
            key = tuple(int(x) for x in cv.split(":"))
            sents = p.get(key)
            if not sents:
                continue
            for sn, s in enumerate(sents):
                by = {int(t.id): t for t in s}
                kids = {}
                for t in s:
                    if t.head and int(t.head) in by:
                        kids.setdefault(int(t.head), []).append(int(t.id))
                for fid in by:
                    st = ss.w108_site(fid, by, kids)
                    if st and ss.w108_adjacent(st[0], fid, by, kids):
                        sites[(by[fid].form.lower(), by[st[2]].deprel)] += 1
            for sn, fid in boundaries(lines, sents):
                s = sents[sn]; by = {int(t.id): t for t in s}
                kids = {}
                for t in s:
                    if t.head and int(t.head) in by:
                        kids.setdefault(int(t.head), []).append(int(t.id))
                st = ss.w108_cut(fid, by, kids)
                if st:
                    mk = by[st[3]].form.lower() + ("" if st[3] == fid else " (seam before the mark)")
                    barred.append((f"{bk} {cv}", mk, by[st[2]].deprel, by[st[0]].form,
                                   " ".join(by[k].form for k in sorted(by) if st[0] - 3 <= k <= st[3] + 4)))
    return barred, sites


def main():
    barred, sites = scan("--list" in a_)
    keys = {b[0] for b in barred}
    miss = [v for v in ("mosiah 9:10",) if v not in keys]
    if ss.W108_IT == "expl+nsubj" and "alma 37:12" not in keys:
        miss.append("alma 37:12")
    if miss:
        print(f"CALIBRATION FAILED - must-find not barred: {miss}"); sys.exit(2)
    if any("came to pass" in b[4] or "come to pass" in b[4] for b in barred if b[1] == "that"
           and re.search(r"(came|come) to pass that", b[4])):
        print("CALIBRATION FAILED - a came-to-pass boundary is barred"); sys.exit(2)
    # planted interrupter: predicate, an obl adjunct (case 'in'), then the clause
    class T:
        def __init__(s, i, f, h, r, u="X"):
            s.id, s.form, s.head, s.deprel, s.upos, s.lemma = i, f, h, r, u, f
    pl = {1: T(1, "it", 3, "expl"), 2: T(2, "is", 3, "cop"), 3: T(3, "good", 0, "root"), 4: T(4, "in", 5, "case"),
          5: T(5, "truth", 3, "obl"), 6: T(6, "that", 8, "mark"), 7: T(7, "ye", 8, "nsubj"), 8: T(8, "go", 3, "csubj")}
    kd = {3: [1, 2, 5, 8], 5: [4], 8: [6, 7]}
    if ss.w108_site(6, pl, kd) is None or ss.w108_adjacent(3, 6, pl, kd):
        print("CALIBRATION FAILED - the planted interrupting adjunct does not part predicate and clause"); sys.exit(2)
    print(f"W108_IT={ss.W108_IT}: published breaks barred {len(barred)} | by mark "
          + ", ".join(f"{k} {n}" for k, n in Counter(b[1] for b in barred).most_common())
          + " | by 'it' " + ", ".join(f"{k} {n}" for k, n in Counter(b[2] for b in barred).most_common()))
    print("sites in the parse (any layout), by (mark, it): " + ", ".join(f"{k} {n}" for k, n in sites.most_common()))
    if "--list" in a_:
        for b in barred:
            print("  " + " | ".join(b))


if __name__ == "__main__":
    main()
