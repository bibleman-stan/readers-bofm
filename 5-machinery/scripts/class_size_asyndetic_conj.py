"""Size two classes found at Mosiah 2:24 (Stan 2026-12-05: "and are, and will be, forever and ever; therefore, of what have ye
to boast? - I thought questions get their own line"):

 (1) PARSE: a clause conjunct with its own subject and NO coordinator of its own (UD conj, no cc child) - the question "therefore,
     of what have ye to boast?" hung as the fourth member of "indebted … and are, and will be" (have conj>indebted). Counted
     on the live parse; the subset whose member is a direct question (subject-operator inversion: an aux / the verb before its
     nsubj, with no mark) printed separately.
 (2) ENGINE: a line that ends on a one-word adverb (advmod) whose head is on the next line - a linking adverb stranded from its
     clause ("…forever and ever; therefore, / of what have ye to boast?"). Counted in a built oral band folder.

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/class_size_asyndetic_conj.py <built oral dir> [--list]

Calibration (m23): Mosiah 2:24's 'have' must be found by (1), as a question; a planted conj with a cc child must not.
"""
import io, re, sys, contextlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bofm_generate as g, seam_sim as ss
import skousen_column as sc


def kids_of(s):
    by = {int(t.id): t for t in s}
    k = {}
    for t in s:
        if t.head and int(t.head) in by:
            k.setdefault(int(t.head), []).append(int(t.id))
    return by, k


def asyndetic(by, kids):
    out = []
    for i, t in by.items():
        if (t.deprel or "").split(":")[0] != "conj":
            continue
        ch = kids.get(i, [])
        rel = lambda c: (by[c].deprel or "").split(":")[0]
        if any(rel(c) == "cc" for c in ch) or not any(rel(c) in ("nsubj", "csubj", "expl") for c in ch):
            continue
        subj = min(c for c in ch if rel(c) in ("nsubj", "csubj", "expl"))
        q = not any(rel(c) == "mark" for c in ch) and (i < subj or any(rel(c) in ("aux", "cop") and c < subj for c in ch))
        out.append((i, q))
    return out


def main():
    a = sys.argv[1:]
    built = Path(a[0])
    hits, qs, listing = 0, 0, []
    for bk in g.BOOKFILE:
        with contextlib.redirect_stderr(io.StringIO()):
            p = g.parse_book(bk)
        ss.apply_a61(bk, p)
        for cv, sents in sorted(p.items()):
            for s in sents:
                by, kids = kids_of(s)
                for i, q in asyndetic(by, kids):
                    hits += 1; qs += q
                    listing.append((f"{bk} {cv[0]}:{cv[1]}", by[i].form, by[int(by[i].head)].form if int(by[i].head) in by else "ROOT", q))
    m224 = [x for x in listing if x[0] == "mosiah 2:24" and x[1] == "have"]
    if not m224 or not m224[0][3]:
        print(f"CALIBRATION FAILED - Mosiah 2:24 'have' not found as an asyndetic question ({m224})"); sys.exit(2)
    class T:
        def __init__(s, i, f, h, r):
            s.id, s.form, s.head, s.deprel = i, f, h, r
    pl = {1: T(1, "he", 2, "nsubj"), 2: T(2, "came", 0, "root"), 3: T(3, "and", 5, "cc"), 4: T(4, "he", 5, "nsubj"), 5: T(5, "saw", 2, "conj")}
    if asyndetic(pl, {2: [1, 5], 5: [3, 4]}):
        print("CALIBRATION FAILED - a conj with its own cc counted"); sys.exit(2)
    # (2) structural: the last word of a line is an adverb (advmod / discourse) whose head is on the next line and which is
    # the only word of its clause on its line (the word before it is outside its head's subtree) - no punctuation, no list
    import w108_reach as wr
    stranded = []
    for f in sorted(built.glob("*.txt")):
        bk = re.sub(r"^\d+-|-2020.*$", "", f.stem).replace("_", "").replace("wordsofmormon", "words-of-mormon")
        with contextlib.redirect_stderr(io.StringIO()):
            p = g.parse_book(bk)
        ss.apply_a61(bk, p)
        for cv, lines in sc.verses(f).items():
            sents = p.get(tuple(int(x) for x in cv.split(":")))
            if not sents:
                continue
            for sn, fid in wr.boundaries(lines, sents):
                by, kids = kids_of(sents[sn])
                pk = max((k for k in by if k < fid and by[k].upos != "PUNCT"), default=None)
                if pk is None or (by[pk].deprel or "").split(":")[0] not in ("advmod", "discourse") or not by[pk].head:
                    continue
                h = int(by[pk].head)
                if h < fid or any(by[c].upos != "PUNCT" for c in kids.get(pk, [])):
                    continue
                before = max((k for k in by if k < pk and by[k].upos != "PUNCT"), default=None)
                sub = ss._sub_ids(h, kids)
                if before is None or before not in sub:
                    stranded.append((f"{bk} {cv}", by[pk].form, by[h].form, lines[lines.index(next(l for l in lines if l))][:0] + ""))
    if built.name == "oral" and not any(x[0] == "mosiah 2:24" and x[1] == "therefore" for x in stranded) and "run_def" in str(built):
        print("CALIBRATION FAILED - Mosiah 2:24 'therefore, /' not found in the default build"); sys.exit(2)
    print(f"(1) parse: clause conjuncts with their own subject and no coordinator: {hits}; of them verb or operator before the "
          f"subject (questions, and imperatives with 'ye'): {qs}")
    print(f"(2) built band {built.name}: lines ending on a one-word linking adverb set off from its clause: {len(stranded)}")
    if "--list" in a:
        for x in listing:
            if x[3]:
                print("  (1q) " + " | ".join(map(str, x[:3])))
        for x in stranded:
            print("  (2) " + " | ".join(x))


if __name__ == "__main__":
    main()
