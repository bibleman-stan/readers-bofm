"""Scan the published edition for three defect classes the two-lens audits found (atu-method, 2026-12-03). Counts
and verse names only. Calibrated before it reports (m23): each class must find its known-bad and must not count
its known-good.

  NUM   a number cut inside itself: a line ends on a number word and the next opens "and" + the number's next
        part ("save it were twenty / and four of us", Mormon 6:11) - F l.65, a noun phrase is not cut inside itself
  PAIR  a pair of bare nouns cut: "by the Lamanites / and the Amlicites" (Alma 3:20) - the second member has no
        dependent of its own beyond a determiner, and the pair has only two members
  (ZREL, a noun cut from a relative clause with no relative word - "at the time / the Lord confounded", Ether 1:33 -
  is not scannable: the parse reads that zero relative as parataxis, so it goes to a61 as a parse class.)
  A73   the a73 frame alone on a line, the future form included: "And it shall come to pass /" (2 Ne 24:4)

    PYTHONPATH=../atu-method python 5-machinery/scripts/v5_defect_scan.py [layout_dir] [--list]
"""
import sys, io, re, contextlib
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import seam_sim as ss, seam_probe as sp, bofm_generate as g, skousen_column as sc

REPO = Path(__file__).resolve().parents[2]
FRAME = re.compile(r"^\W*(?:(?:and|but|now|thus|wherefore|behold)[\s,]+)*it\s+(?:came|shall\s+come|will\s+come)\s+to\s+pass\W*$", re.I)


def boundary_tokens(lines, sents):
    """[(k, last word token of line k-1, first word token of line k)] for one verse."""
    v = ss.Verse(lines, sents)
    starts, acc = [], 0
    for ln in lines:
        starts.append(acc); acc += len(ss.al(ln))
    toks = sorted(((v.off[id(t)], t, s) for s in sents for t in s if id(t) in v.off and t.upos != "PUNCT"),
                  key=lambda x: x[0])
    out = []
    for k in range(1, len(lines)):
        before = [x for x in toks if x[0] < starts[k]]
        after = [x for x in toks if x[0] >= starts[k]]
        if before and after:
            out.append((k, before[-1], after[0], after[1] if len(after) > 1 else None))
    return out


def classify(lines, sents):
    found = []
    for k, (_, a, sa), (_, b, sb), nxt in boundary_tokens(lines, sents):
        if FRAME.match(lines[k - 1]):
            found.append(("A73", k))
        if sa is not sb:
            continue
        by, kids, span = sp._tree(sa)
        # NUM: last word a NUM, next "and" then a NUM in the same number
        if a.upos == "NUM" and (b.form or "").lower() == "and" and nxt is not None and nxt[1].upos == "NUM" \
                and nxt[2] is sa and (int(nxt[1].head or 0) == int(a.id) or int(a.head or 0) == int(nxt[1].id)
                                      or int(nxt[1].head or 0) == int(a.head or 0)):
            found.append(("NUM", k))
        # PAIR: "and" + a bare noun that is the only conjunct of the noun ending the line
        if (b.form or "").lower() == "and" and (b.deprel or "") == "cc" and b.head and int(b.head) in by:
            m = by[int(b.head)]
            if (m.deprel or "").split(":")[0] == "conj" and m.upos in ("NOUN", "PROPN") and m.head and int(m.head) == int(a.id) \
                    and a.upos in ("NOUN", "PROPN") \
                    and sum(1 for c in kids[int(a.id)] if (by[c].deprel or "").split(":")[0] == "conj") == 1 \
                    and all((by[c].deprel or "") in ("det", "cc", "punct") for c in kids[int(m.id)]):
                found.append(("PAIR", k))
    return found


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else REPO / "data/text-files/v5-published"
    files = {re.sub(r"[^a-z0-9]", "", re.sub(r"^\d+-|-2020.*$", "", f.stem)): f for f in folder.glob("*-v5.txt")}
    parsed = {}

    def verse(book, cv):
        if book not in parsed:
            with contextlib.redirect_stderr(io.StringIO()):
                parsed[book] = g.parse_book(book)
            ss.apply_a61(book, parsed[book])
        c, v = map(int, cv.split(":"))
        return sc.verses(files[re.sub(r"[^a-z0-9]", "", book)])[cv], parsed[book].get((c, v), [])

    # calibration (m23)
    def kinds(book, cv):
        return {k for k, _ in classify(*verse(book, cv))}
    assert "NUM" in kinds("mormon", "6:11"), "calibration: NUM must find Mormon 6:11 'twenty / and four'"
    assert "PAIR" in kinds("alma", "3:20"), "calibration: PAIR must find Alma 3:20 'the Lamanites / and the Amlicites'"
    assert "A73" in kinds("2nephi", "24:4"), "calibration: A73 must find 2 Ne 24:4 'And it shall come to pass /'"
    assert not kinds("3nephi", "24:18") & {"PAIR"}, "calibration: PAIR must not count 3 Ne 24:18 (members with their own phrases)"
    assert not kinds("1nephi", "1:1"), "calibration: 1 Ne 1:1 has none of the four"
    hits = defaultdict(list)
    for book in g.BOOKFILE:
        key = re.sub(r"[^a-z0-9]", "", book)
        if key not in files:
            continue
        for cv in sc.verses(files[key]):
            for kind, k in classify(*verse(book, cv)):
                hits[kind].append(f"{book} {cv}")
    for kind in ("NUM", "PAIR", "A73"):
        print(f"{kind}: {len(hits[kind])} breaks in {len(set(hits[kind]))} verses")
        if "--list" in sys.argv:
            print("   ", ", ".join(sorted(set(hits[kind]))))


if __name__ == "__main__":
    main()
