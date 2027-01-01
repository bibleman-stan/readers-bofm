"""Sentence capitals are punctuation in disguise (Stan 2026-12-17, atu-method m206, FW-PUNCT).

With punctuation hidden, a capital that is there only because the word opens a sentence is the old mark showing
through. This module decides, per verse, which capitals are such capitals; the site's Lines view with punctuation
hidden lowercases them (display only: make_reader.py wraps them in class "cap"; the traditional view keeps every
capital and no line break moves).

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
  - being a proper noun: the parse's PROPN in this verse or a neighbouring one (the lines of a merged verse);
  - being a word named in KEEP below, each with its reason.
Capitals not after a mark ("Holy Ghost") are never touched. Otherwise no word list: the tests are the marks, the
parse's UPOS and its tree. KEEP holds only the words the parse rightly tags as common nouns whose capital is still
the word's own, each added on a ruling; tests/kept_capitals.py fails if one of them is lowered on any page.
"""
import re

PARSE = {}    # book id -> {"chapter:verse": sentences}; make_reader.py fills it
SUP = "²³⁰¹⁴⁵⁶⁷⁸⁹"
WORD = re.compile(r"[A-Za-z]+")
SENT_MARK = re.compile(r"[.;:?!]|--|—")
# words whose capital is kept wherever they stand, with the reason (F243)
KEEP = {
    # Alma 18:13, twice. CodWiki ruled it a common noun (NOUN) at both places (wiki 2c5c7e15), so the parse will not
    # keep it; but the verse itself explains the word as a title ("which is, being interpreted, powerful, or great
    # king"), the 1830 prints both capitals (page 274), and it is the only one of the six words the text translates
    # that would lose one (ClAM, 2027-01-01). Under UD76 the second, after "him,", was lowered.
    "Rabbanah": "a title kept in its own language, explained by its verse (Alma 18:13; F243)",
}


def _sents(book, c, v):
    return PARSE[book].get(f"{c}:{v}", [])


def _propn(book, c, v):
    out = set()
    for vv in (v - 1, v, v + 1):
        for s in _sents(book, c, vv):
            for t in s:
                if t[3] == "PROPN":
                    out.add(t[5])
    return out


def _clause_opener(sent, tid):
    """True when token tid opens a clause (comma rule (ii)). sent: [id, head, deprel, upos, lemma, form, start, end]."""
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


def decide(lines, book, c, v):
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
        if not w[0].isupper() or w in ("I", "O") or w in propn or w in KEEP:
            continue
        if SENT_MARK.search(gap):
            low.add((w, k))
        elif "," in gap:
            s, tid = _token_for(book, c, v, w, k)
            if s is not None and _clause_opener(s, tid):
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
                # a word further in than the swap's first keeps its own mark inside the swap, which shows the 1830
                # words while Modern is off ("And again: It came to pass that", Mosiah 6:3, w432)
                later = swap is not None and (WORD.search(p[:m.start()]) or any(
                    WORD.search(parts[j]) for j in range(swap + 1, i) if not parts[j].startswith("<")))
                if swap is None or later:
                    return f'<span class="cap">{w}</span>'
                # lowercase the whole swap text only if no other word in either wording is capitalized
                vals = re.findall(r'data-(?:orig|mod)="([^"]*)"', parts[swap])
                if all(not x[0].isupper() for val in vals for x in WORD.findall(val)[1:] if x not in ("I", "O")):
                    parts[swap] = parts[swap].replace('class="swap', 'class="cap swap', 1)
                return w
            parts[i] = WORD.sub(rep, p)
        out.append("".join(parts))
    return out
