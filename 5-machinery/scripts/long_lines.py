"""Long-line review flag (decision a5: line length is a DETECTOR, never a criterion).

Lists every line over a word threshold so the editor can look and see why it is long —
"this is a direct quotation", "this is so-and-so speaking", or a break the grammar
permits that the rules ranked low. It changes nothing.

For each flagged line it prints the cues that usually explain a long line:
  quote   a speech verb followed by ":" or "that" (a quotation or citation inside)
  pinned  the verse is hand-pinned (data/text-files/v4-editorial/overrides.json)
  breaks  clause boundaries the parse sees INSIDE the line (where a break could go):
          the first word of each advcl / ccomp / csubj / parataxis / relative clause /
          coordinated verb clause that starts inside the line

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/long_lines.py [--words 30] [--dir data/text-files/v5-published] [--out report.md] [--calibrate]

Default threshold 30 words = the 90th percentile of the 2026-11-30 regenerated text.
Calibrated (asserted before any report): it must flag Alma 12:21 as it stood before
Stan re-broke it (33 words), and must not flag "And they began to grow up unto the Lord."
"""
import argparse, io, json, re, sys, contextlib
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO / "5-machinery" / "scripts"))
WORD = re.compile(r"[A-Za-z']+")
QUOTE = re.compile(r"(?i)\b(said|saith|spake|saying|cried|answered|says|say|declare[sd]?|testif(?:y|ied|ieth))\b[^.?!]*?(:|\bthat\b)")
CLAUSE_RELS = {"advcl", "ccomp", "csubj", "parataxis", "acl"}
KNOWN_LONG = ("What does the scripture mean, which saith that God placed cherubim and a flaming sword "
              "on the east of the garden of Eden, lest our first parents should enter and partake of "
              "the fruit of the tree of life, and live forever?")
KNOWN_SHORT = "And they began to grow up unto the Lord."


def nwords(s):
    return len(WORD.findall(s))


def flag(line, threshold):
    return nwords(line) > threshold


def calibrate(threshold):
    assert flag(KNOWN_LONG, threshold), f"must flag the pre-edit Alma 12:21 ({nwords(KNOWN_LONG)} words)"
    assert not flag(KNOWN_SHORT, threshold), "must not flag a short line"
    assert QUOTE.search(KNOWN_LONG), "must see the citation cue in Alma 12:21 ('saith that')"
    return f"calibration PASS (Alma 12:21 = {nwords(KNOWN_LONG)} words flagged at > {threshold}; short line not flagged; quote cue seen)"


def book_id(name):
    m = re.match(r"^\d+-(.+)-2020-sb-v2\.txt$", name)
    if not m:
        return None
    b = m.group(1)
    if b[0].isdigit() and b[1:2] == "_":
        b = b[0] + b[2:]
    return b.replace("_", "-")


def clause_starts(line, verse_text, sents):
    """First words of clauses that begin strictly inside `line`."""
    lo = verse_text.find(line)
    if lo < 0:
        return []
    hi = lo + len(line)
    out = []
    for s in sents:
        by_id = {int(t.id): t for t in s}
        for t in s:
            base = (t.deprel or "").split(":")[0]
            is_clause = base in CLAUSE_RELS or (base == "conj" and t.upos in ("VERB", "AUX"))
            if not is_clause:
                continue
            # the clause starts at its leftmost descendant
            sub, frontier = {int(t.id)}, [int(t.id)]
            while frontier:
                nxt = [int(c.id) for c in s if int(c.head) in frontier and int(c.id) not in sub]
                sub.update(nxt)
                frontier = nxt
            words = [i for i in sorted(sub) if by_id[i].upos != "PUNCT"]
            if not words:
                continue
            first = by_id[words[0]]
            if lo < first.start < hi:
                out.append((first.start, f"{first.form}({base})"))
    return [w for _, w in sorted(set(out))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--words", type=int, default=30)
    ap.add_argument("--dir", default=str(REPO / "data" / "text-files" / "v5-published"))
    ap.add_argument("--out", default=None)
    ap.add_argument("--calibrate", action="store_true")
    a = ap.parse_args()
    msg = calibrate(a.words)
    if a.calibrate:
        print(msg)
        return 0
    import bofm_generate as g
    pins = json.loads((REPO / "data/text-files/v4-editorial/overrides.json").read_text(encoding="utf-8"))
    rows, per_book = [], Counter()
    for f in sorted(Path(a.dir).glob("*-v2.txt")):
        book = book_id(f.name)
        with contextlib.redirect_stderr(io.StringIO()):
            verses, parsed = g.read_v0(book), g.parse_book(book)
        ref = None
        for ln in f.read_text(encoding="utf-8").splitlines():
            s = ln.strip()
            if re.fullmatch(r"\d+:\d+", s):
                ref = s
                continue
            if not s or not flag(s, a.words):
                continue
            c, v = (int(x) for x in ref.split(":"))
            cues = []
            if QUOTE.search(s):
                cues.append("quote")
            if f"{book} {ref}" in pins:
                cues.append("pinned")
            breaks = clause_starts(s, verses.get((c, v), ""), parsed.get((c, v), []))
            rows.append((nwords(s), book, ref, s, cues, breaks))
            per_book[book] += 1
    rows.sort(key=lambda r: -r[0])
    R = [f"# Long lines — over {a.words} words ({len(rows)} lines)", "", msg, "",
         "Length is a detector (a5), not a criterion: each line is listed for a look, not a fix.", "",
         "| book | lines |", "|---|---:|"] + [f"| {b} | {n} |" for b, n in per_book.most_common()] + [""]
    for n, book, ref, s, cues, breaks in rows:
        R.append(f"- **{book} {ref}** — {n} words{(' · ' + ', '.join(cues)) if cues else ''}")
        R.append(f"  > {s}")
        if breaks:
            R.append(f"  clause starts inside: {', '.join(breaks)}")
    text = "\n".join(R) + "\n"
    if a.out:
        Path(a.out).write_text(text, encoding="utf-8")
        print(f"{len(rows)} lines over {a.words} words -> {a.out}")
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
