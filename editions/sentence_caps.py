"""Sentence capitals are punctuation in disguise (Stan 2026-12-17, atu-method m206, FW-PUNCT).

With punctuation hidden, a capital that is there only because the word opens a sentence is the old mark showing
through. This module decides, per verse, which capitals are such capitals; the site's Lines view with punctuation
hidden lowercases them (display only: build_book.py wraps them in class "cap"; the traditional view keeps every
capital and no line break moves). Reader packets use the same rule.

THE RULE. A capitalized word is lowered when
  (i) it opens a sentence after a mark: . ; : ? ! or a dash; or
  (ii) it follows a comma AND opens a clause (atu-method's comma ruling, 2026-12-17): the word is the leftmost token of
       a clause-headed subtree (a predicate: VERB / AUX, or any head with its own nsubj or cop), or it is an INTJ
       (the discourse word that leads a reply, "Yea" / "Nay"). A word that opens a noun phrase that is not a clause
       (an appositive, a listed name: 2 Ne 19:6 "Wonderful ... The Mighty God") keeps its capital;
and it is not kept by:
  - being the first word of a verse (a verse start is a verse boundary, not punctuation), including a verse merged in
    after a verse-number superscript;
  - being "I" or vocative "O";
  - being a proper noun: the parse's PROPN in this verse or a neighbouring one (the lines of a merged verse).
Capitals not after a mark ("Holy Ghost") are never touched. No word list: the tests are the marks, the parse's
UPOS and its tree.

Calibrated in code (calibrate(), run by build_book before it renders): the rule must lower a mid-verse "Behold" after a
period, a line-opening "And" after a semicolon, Jarom 1:2's "unto you, Yea", a "say, Nay" and Mosiah 12:21's "unto
Zion, Thy God reigneth"; it must keep God, Lord, Nephi, I, O, a verse-initial "And", and 2 Ne 19:6's names of the
child. Knock-out: with the clause test replaced by "every comma capital", 2 Ne 19:6's names must lower (so the clause
test is what keeps them). If the parse ever reads 2 Ne 19:6 as clausal, calibration refuses and says so; the verse is
never special-cased.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "legacy-data" / "parses" / "v0-cache"
SUP = "²³⁰¹⁴⁵⁶⁷⁸⁹"
WORD = re.compile(r"[A-Za-z]+")
SENT_MARK = re.compile(r"[.;:?!]|--|—")
_cache = {}


def _book(book):
    if book not in _cache:
        p = CACHE / f"{book}.json"
        _cache[book] = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    return _cache[book]


def _sents(book, c, v):
    return _book(book).get(f"{c}:{v}", [])


def _propn(book, c, v):
    out = set()
    for vv in (v - 1, v, v + 1):
        for s in _sents(book, c, vv):
            for t in s:
                if t[3] == "PROPN":
                    out.add(t[5])
    return out


def _clause_opener(sent, tid, every_comma=False):
    """True when token tid opens a clause (comma rule (ii)). sent: [id, head, deprel, upos, lemma, form, start, end]."""
    if every_comma:
        return True                                    # knock-out arm
    by = {t[0]: t for t in sent}
    kids = {}
    for t in sent:
        kids.setdefault(t[1], []).append(t[0])
    t = by[tid]
    if t[3] == "INTJ":
        return True

    def left(i):
        m, stack = i, [i]
        while stack:
            j = stack.pop()
            m = min(m, j)
            stack.extend(k for k in kids.get(j, []) if by[k][3] != "PUNCT")
        return m
    # climb while the word stays the leftmost token of the subtree
    h = tid
    while by[h][1] and by[h][1] in by and left(by[h][1]) == tid:
        h = by[h][1]
    # every head on the way from the word up to h: any of them a clause head?
    j = tid
    while True:
        rels = {by[k][2].split(":")[0] for k in kids.get(j, [])}
        if by[j][3] in ("VERB", "AUX") or "nsubj" in rels or "cop" in rels:
            return True
        if j == h:
            return False
        j = by[j][1]


def _token_for(book, c, v, form, k):
    """the k-th (0-based) non-punctuation token whose form is `form`, in text order, with its sentence."""
    n = 0
    for s in _sents(book, c, v):
        for t in s:
            if t[3] != "PUNCT" and t[5] == form:
                if n == k:
                    return s, t[0]
                n += 1
    return None, None


def decide(lines, book, c, v, every_comma=False, comma=True):
    """{(form, k)}: the k-th occurrence (0-based, in the verse block's text order) of each word to lower."""
    text = " ".join(lines)
    propn = _propn(book, c, v)
    low, seen, prev_end, first = set(), {}, 0, True
    for m in WORD.finditer(text):
        w, gap = m.group(0), text[prev_end:m.start()]
        k = seen.get(w, 0)
        seen[w] = k + 1
        prev_end = m.end()
        if first or any(ch in SUP for ch in gap):
            first = False
            continue
        if not w[0].isupper() or w in ("I", "O") or w in propn:
            continue
        if SENT_MARK.search(gap):
            low.add((w, k))
        elif comma and "," in gap:
            s, tid = _token_for(book, c, v, w, k)
            if s is not None and _clause_opener(s, tid, every_comma):
                low.add((w, k))
    return low


def wrap_html(lines_html, low):
    """wrap each decided word in the rendered lines: a plain word -> <span class="cap">W</span>; a word inside a swap
    span (the page swaps its text) -> the swap span gets class cap, only when nothing else in it is capitalized."""
    if not low:
        return lines_html
    seen, out = {}, []
    for h in lines_html:
        parts = re.split(r"(<[^>]+>)", h)
        stack = []                                     # indexes into parts of the open span tags
        for i, p in enumerate(parts):
            if p.startswith("</"):
                if stack:
                    stack.pop()
                continue
            if p.startswith("<"):
                if not p.endswith("/>") and not re.match(r"<(br|img|wbr)\b", p):
                    stack.append(i)
                continue

            def rep(m):
                w = m.group(0)
                k = seen.get(w, 0)
                seen[w] = k + 1
                if (w, k) not in low:
                    return w
                swap = next((j for j in reversed(stack) if 'class="swap' in parts[j]), None)
                if swap is None:
                    return f'<span class="cap">{w}</span>'
                # lowercase the whole swap text only if no other word in either wording is capitalized
                vals = re.findall(r'data-(?:orig|mod)="([^"]*)"', parts[swap])
                if all(not x[0].isupper() for val in vals for x in WORD.findall(val)[1:] if x not in ("I", "O")):
                    parts[swap] = parts[swap].replace('class="swap', 'class="cap swap', 1)
                return w
            parts[i] = WORD.sub(rep, p)
        out.append("".join(parts))
    return out


def calibrate():
    """refuses (AssertionError) unless every must-lower lowers, every must-keep keeps, and the knock-out bites."""
    # planted (no parse needed: the mark rule and the keeps)
    pl = decide(["And he said unto them. Behold the Lord God;", "And Nephi went; I am. O Lord"], "_none_", 0, 0)
    assert ("Behold", 0) in pl, "must lower a mid-verse Behold after a period"
    assert ("And", 1) in pl, "must lower a line-opening And after a semicolon"
    assert ("And", 0) not in pl, "must keep the verse-initial And"
    for w in ("I", "O"):
        assert not any(f == w for f, _ in pl), f"must keep {w}"
    # without a parse, Lord / God / Nephi are not known PROPN: the real-parse checks below carry the names
    # real verses (the parse decides the names and the clause test)
    j = decide([_v0("jarom", 1, 2)], "jarom", 1, 2)
    assert any(f == "Yea" for f, _ in j), "must lower Jarom 1:2 'unto you, Yea'"
    m = decide([_v0("mosiah", 12, 21)], "mosiah", 12, 21)
    assert ("Thy", 0) in m, f"must lower Mosiah 12:21 'unto Zion, Thy God reigneth': {m}"
    assert not any(f in ("God", "Zion") for f, _ in m), "must keep God / Zion in Mosiah 12:21"
    nay = ("2nephi", 26, 25)                           # "I say unto you, Nay; but he saith"
    assert nay and any(f == "Nay" for f, _ in decide([_v0(*nay)], *nay)), f"must lower a 'say, Nay' ({nay})"
    names = ("Wonderful", "The")
    n = decide([_v0("2nephi", 19, 6)], "2nephi", 19, 6)
    bad = sorted(x for x in n if x[0] in names)
    assert not bad, ("2 Ne 19:6: the parse reads a name of the child as clausal: " + str(bad) +
                     " - report it (atu-method); never special-case the verse")
    ko = decide([_v0("2nephi", 19, 6)], "2nephi", 19, 6, every_comma=True)
    assert ("Wonderful", 0) in ko and sum(1 for f, _ in ko if f == "The") == 3, f"knock-out must bite: {ko}"
    for v_ in (("1nephi", 9, 1), ("alma", 5, 1)):
        txt = _v0(*v_)
        d = decide([txt], *v_)
        assert not any(f in ("God", "Lord", "Nephi") for f, _ in d), f"must keep names in {v_}: {d}"
    # the HTML wrapper: a plain word, and a swap span
    h = wrap_html(['said. Behold the <span class="swap" data-orig="Behold" data-mod="Look">Behold</span>'],
                  {("Behold", 0), ("Behold", 1)})
    assert h[0] == ('said. <span class="cap">Behold</span> the '
                    '<span class="cap swap" data-orig="Behold" data-mod="Look">Behold</span>'), h
    return "sentence_caps calibration passed"


def _v0(book, c, v):
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import bofm_generate as g
    import contextlib
    import io
    with contextlib.redirect_stderr(io.StringIO()):
        return g.read_v0(book)[(c, v)]




if __name__ == "__main__":
    print(calibrate())
