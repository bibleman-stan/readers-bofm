"""Seam probe - scoping for atu-nlp-wiki w37 (seam.md, dff7264/cdaefc5). OFFLINE: reads the v0
parse and the published lines, changes nothing.

Counts the seams the parse shows INSIDE published lines, by type (seam.md's S-a..S-g, plus S-h,
proposed here), after the veto list (a line may not end right after a preposition, determiner or
auxiliary that introduces a later word). Punctuation has no force (framework §2.1): a boundary
that falls on punctuation moves to the next word, and no seam is detected from a comma.

  S-a clause-like   advcl / acl / xcomp / ccomp / csubj / parataxis with its own dependents
  S-b member        conj
  S-c non-integrated  appos / parataxis / vocative; and S-h's interposed adjunct
  S-d fronted       obl / advcl / dislocated / discourse ending before the main verb
  S-e regulatory    behold, I say unto you, (and / now) it came to pass  - closed list
  S-f resumption    the far edge of an S-c / S-h insertion
  S-g heavy subject end of an nsubj / csubj of 4+ words
  S-h interposed    [proposed, ours] an obl or advmod phrase of 3+ words standing between its verb
                    and a later dependent of the same verb ("yieldeth himself, according to the
                    words of the angel, as a man", 1 Ne 19:10) - a structural, comma-free test
                    for the parenthetical reading

    python 5-machinery/scripts/seam_probe.py            # calibrate, then report
"""
import sys, io, re, contextlib
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bofm_generate as g

al = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
CLAUSAL = {"advcl", "acl", "xcomp", "ccomp", "csubj", "parataxis"}
REGULATORY = ("behold", "and it came to pass", "now it came to pass", "i say unto you")


def _tree(sent):
    by = {int(t.id): t for t in sent}
    kids = {i: [] for i in by}
    for t in sent:
        if t.head and int(t.head) in by and int(t.head) != int(t.id):
            kids[int(t.head)].append(int(t.id))
    memo = {}

    def span(i, seen=()):
        if i not in memo:
            lo = hi = i
            for k in kids[i]:
                if k in seen:
                    continue            # a cycle in the parse (restarted ids): drop the back edge
                a, b = span(k, seen + (i,)); lo, hi = min(lo, a), max(hi, b)
            memo[i] = (lo, hi)
        return memo[i]
    return by, kids, {i: span(i) for i in by}


def seams(sent):
    """{token id the line would START with: set of seam types} for one sentence."""
    by, kids, sp = _tree(sent)
    first, last = min(by), max(by)
    root = next((i for i, t in by.items() if (t.deprel or "") == "root"), None)
    out = {}

    def add(i, ty):
        while i in by and by[i].upos == "PUNCT" and i < last:
            i += 1
        if first < i <= last and by[i].upos != "PUNCT":
            out.setdefault(i, set()).add(ty)
    for i, t in by.items():
        rel = (t.deprel or "").split(":")[0]
        lo, hi = sp[i]
        nwords = sum(1 for j in range(lo, hi + 1) if j in by and by[j].upos != "PUNCT")
        if rel in CLAUSAL and (t.upos in ("VERB", "AUX") or rel == "parataxis") and kids[i]:
            add(lo, "S-a"); add(hi + 1, "S-a")
        if rel == "conj":
            add(lo, "S-b")
        if rel in ("appos", "parataxis", "vocative"):
            add(lo, "S-c"); add(hi + 1, "S-f")
        if rel in ("obl", "advcl", "dislocated", "discourse") and root and hi < root:
            add(hi + 1, "S-d")
        if rel in ("nsubj", "csubj") and nwords >= 4:
            add(hi + 1, "S-g")
        if rel in ("obl", "advmod") and nwords >= 3 and t.head and int(t.head) in by:
            h = int(t.head)
            later = [k for k in kids[h] if k != i and sp[k][0] > hi
                     and (by[k].deprel or "").split(":")[0] not in ("punct", "cc", "conj")]
            if h < lo and later:
                add(lo, "S-h"); add(lo, "S-c"); add(hi + 1, "S-f")
    return out, by


def vetoed(by, i):
    prev = max((j for j in by if j < i and by[j].upos != "PUNCT"), default=None)
    p = by.get(prev)
    return p is not None and p.upos in ("ADP", "DET", "AUX") and p.head and int(p.head) >= i


def published(book):
    out, cur = {}, None
    for ln in g._published_target(book).read_text(encoding="utf-8").split("\n"):
        m = re.fullmatch(r"(\d+):(\d+)", ln.strip())
        if m:
            cur = (int(m.group(1)), int(m.group(2))); out[cur] = []
        elif ln.strip() and cur:
            out[cur].append(ln.strip())
    return out


def line_seams(lines, sents):
    """[(line index, word the new line would start with, types)] for seams inside a published line."""
    A = al(" ".join(lines))
    bounds, acc = [], 0
    for ln in lines:
        bounds.append((acc, acc + len(al(ln)))); acc += len(al(ln))
    res, pos = [], 0
    for s in sents:
        ss, by = seams(s)
        off = {}
        for t in s:
            f = al(t.form or "")
            if f:
                j = A.find(f, pos)
                if j >= 0:
                    off[int(t.id)] = j; pos = j + len(f)
        for i, tys in sorted(ss.items()):
            if i in off and not vetoed(by, i):
                li = next((n for n, (a, b) in enumerate(bounds) if a < off[i] < b), None)
                if li is not None:
                    res.append((li, by[i].form, tys))
    return res


def _verse(book, cv):
    with contextlib.redirect_stderr(io.StringIO()):
        p = g.parse_book(book)
    return published(book)[cv], p[cv]


def calibrate():
    """m23: seams Stan's own 1 Ne 19:10 lines take must be found; vetoed and phrase-internal
    points must not be."""
    lines, sents = _verse("1nephi", (19, 10))
    found = [(w.lower(), tys) for _li, w, tys in line_seams(lines, sents)]
    words = [w for w, _ in found]
    for must in ("to", "according", "as", "which", "more"):     # lifted up / the aside / its resumption / relatives
        assert must in words, f"calibration: 1 Ne 19:10 no seam before '{must}' ({words})"
    assert any(w == "according" and "S-h" in t for w, t in found), "calibration: the interposed aside (S-h)"
    lines, sents = _verse("mosiah", (18, 2))
    words = [w.lower() for _li, w, _t in line_seams(lines, sents)]
    for mustnot in ("resurrection", "redemption", "dead", "people"):    # inside "the resurrection of the dead"
        assert mustnot not in words, f"calibration: Mosiah 18:2 seam inside a phrase before '{mustnot}'"
    return True


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    calibrate()
    tally, nlong, with_any, with_clause, words, nlines = Counter(), 0, 0, 0, 0, 0
    for book in g.BOOKFILE:
        with contextlib.redirect_stderr(io.StringIO()):
            p = g.parse_book(book)
        for k, lines in published(book).items():
            found = line_seams(lines, p.get(k, []))
            for _li, _w, tys in found:
                for ty in tys:
                    tally[ty] += 1
            for li, ln in enumerate(lines):
                n = len(ln.split()); words += n; nlines += 1
                low = ln.lower()
                for r in REGULATORY:
                    if low.find(r, 1) > 0:
                        tally["S-e"] += 1
                if n > 25:
                    nlong += 1
                    tys = set().union(*[t for j, _w, t in found if j == li]) if any(j == li for j, _w, _t in found) else set()
                    with_any += bool(tys); with_clause += "S-a" in tys
    print("calibration: ok")
    print("seams inside published lines, after the veto list:", dict(sorted(tally.items())))
    print(f"published lines {nlines}, words {words} ({words / nlines:.1f} per line)")
    print(f"lines over 25 words: {nlong}; with a seam: {with_any}; with a clause-like (S-a) seam: {with_clause}")


if __name__ == "__main__":
    main()
