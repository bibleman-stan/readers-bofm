"""Guard cuts (framework §2.1 forward closure): a line break that separates a word from the
head of its OWN clause - a subject from its verb, an object or auxiliary from its verb, a
stranded connective adverb - leaves at least one line that is not grammatically complete.
Clause-level links (conj, parataxis, advcl, ccomp, acl, relcl, mark, cc, punct, discourse,
vocative, dislocated) are where breaks are licensed and are never counted.

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/guard_cuts.py [--corpus]

Default: classify the a53 Class 3 places (private/pin-class-places.json, RULES-BREAK|PARATACTIC|other).
--corpus: count every break the RULES make (no pins) that is a guard cut, by kind.
Calibration (m23): asserts a known cut it must find and a known licensed break it must not.
BLIND SPOT: it sees only the cuts the parse shows. Where the parser hangs a free relative
(whoso / whosoever / whatsoever …) or "Here" ("Here am I") as a clause of its own, the cut is
invisible - a53 Class 3 found 30 guard cuts by reading, this script 12. A zero here is not a clean bill.
"""
import argparse, io, json, re, sys, contextlib
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO / "5-machinery" / "scripts"))
import bofm_generate as g      # noqa: E402

# a dependent on one side whose head is on the other side, by relation
LEFT_TO_RIGHT = {"nsubj": "subject|predicate", "csubj": "subject|predicate", "expl": "subject|predicate",
                 "aux": "auxiliary|verb", "cop": "copula|predicate", "obj": "object|verb", "iobj": "object|verb",
                 "advmod": "adverb|clause", "det": "determiner|noun", "case": "preposition|noun",
                 "amod": "determiner|noun", "nummod": "determiner|noun", "compound": "name", "flat": "name",
                 "fixed": "fixed"}
RIGHT_TO_LEFT = {"nsubj": "predicate|subject", "obj": "verb|object", "iobj": "verb|object",
                 "aux": "auxiliary|verb", "cop": "copula|predicate", "fixed": "fixed", "flat": "name",
                 "compound": "name", "case": "case"}


def al(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def cut_at(sents, pos):
    """The guard cut a break at character position pos makes, or None."""
    toks = [t for s in sents for t in s]
    off, p = {}, 0
    for t in toks:
        off[id(t)] = p; p += len(al(t.form or ""))
    for s in sents:
        by = {int(x.id): x for x in s}
        words = [x for x in s if al(x.form or "")]
        if not words or not (off[id(words[0])] < pos <= off[id(words[-1])]):
            continue
        for x in s:
            if not x.head or not al(x.form or ""):
                continue
            h = by.get(int(x.head))
            if h is None or not al(h.form or ""):
                continue
            rel = (x.deprel or "").split(":")[0]
            xl, hl = off[id(x)] < pos, off[id(h)] < pos
            if xl and not hl and rel in LEFT_TO_RIGHT:
                # the dependent's whole phrase must sit on the left (a subject phrase, not a clause)
                return LEFT_TO_RIGHT[rel], x, h
            if hl and not xl and rel in RIGHT_TO_LEFT:
                return RIGHT_TO_LEFT[rel], x, h
    return None


def _calibrate():
    with contextlib.redirect_stderr(io.StringIO()):
        p = g.parse_book("1nephi")
        v0 = g.read_v0("1nephi")
    # must find: 1 Ne 17:48 "whoso ‖ shall lay his hands upon me"
    text = v0[(17, 48)]
    i = al(text).index(al("whoso")) + len(al("whoso"))
    c = cut_at(p[(17, 48)], i)
    assert c and c[0] == "subject|predicate", f"calibration: missed whoso | shall lay ({c})"
    # must not find: 1 Ne 3:7 "I will go and do the things which the Lord hath commanded, ‖ for I know"
    text = v0[(3, 7)]
    i = al(text).index(al("for I know"))
    c = cut_at(p[(3, 7)], i)
    assert c is None, f"calibration: flagged a licensed break ({c})"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", action="store_true")
    ap.add_argument("--kind", default=None, help="with --corpus: list every cut of this kind")
    a = ap.parse_args()
    _calibrate()
    if not a.corpus:
        C = json.loads((REPO / "private" / "pin-class-places.json").read_text(encoding="utf-8"))
        xs = C["RULES-BREAK|PARATACTIC|other"]
        cache, kinds = {}, Counter()
        for x in xs:
            book, cv = x["ref"].rsplit(" ", 1); c, v = map(int, cv.split(":"))
            if book not in cache:
                with contextlib.redirect_stderr(io.StringIO()):
                    cache[book] = g.parse_book(book)
            r = cut_at(cache[book][(c, v)], x["pos"])
            k = r[0] if r else "-"
            kinds[k] += 1
            print(f"{k:<20} {x['ref']:<14} …{x['left'][-34:]} ‖ {x['right'][:40]}")
        print(kinds)
        return
    kinds, ex = Counter(), defaultdict(list)
    n = 0
    for book in g.BOOKFILE:
        with contextlib.redirect_stderr(io.StringIO()):
            v0, parsed = g.read_v0(book), g.parse_book(book)
            for k in sorted(v0):
                lines = g.verse_atu_lines(v0[k], parsed.get(k, []))
                pos = 0
                for ln in lines[:-1]:
                    pos += len(al(ln)); n += 1
                    r = cut_at(parsed.get(k, []), pos)
                    if r:
                        kinds[r[0]] += 1
                        if a.kind == r[0]:
                            nxt = lines[lines.index(ln) + 1] if lines.index(ln) + 1 < len(lines) else ""
                            print(f"{book} {k[0]}:{k[1]} | …{ln[-45:]} ‖ {nxt[:45]}… [{r[1].form}->{r[2].form}]")
                        if len(ex[r[0]]) < 6:
                            ex[r[0]].append(f"{book} {k[0]}:{k[1]} …{ln[-30:]} ‖ {r[1].form}->{r[2].form}")
    print(f"rule breaks examined: {n}")
    for k, m in kinds.most_common():
        print(f"{m:>6}  {k}")
        for e in ex[k]:
            print("          ", e)


if __name__ == "__main__":
    main()
