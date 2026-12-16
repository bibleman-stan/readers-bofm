"""w212b: the "according to" step on Stan's w296 ruling (FW-ACCORDING-TO, kind S; 2026-12-11; wiki Decision-Log w296 (a), Framework.md).
Shipped; its flag SEAM_W212_ACCORDING_TO retired 2026-12-13 (m185 (3)) - the publisher runs it on every build.

THE RULE (length alone; NO comma cue - FW-PUNCT, w207 (b), w226 (b), unamended): a trailing "according to" phrase takes its own
line when the joined line would reach CUT_SYL syllables (about 20: the wiki's reading, 306 of 355 against Skousen - not Stan's
number); below that it joins; a phrase that is what "be" says of its subject stays joined (1 Nephi 14:4). The outer bound (35)
and the other rulings still govern. The syllable count is the engine's own (seam_sim.line_syllables).

    python 5-machinery/scripts/w212b.py <out.md>                  reach report (writes no edition)
    python 5-machinery/scripts/w212b.py --thresholds <out.md>     the site counts at 18 / 19 / 20 / 21 / 22 (why CUT_SYL is what it is)
    python 5-machinery/scripts/w212b.py --apply-folder <folder>   pins, Stan's override lines and w212b-held.txt are never touched

BREAK: a phrase on a line of CUT_SYL+ syllables, set off (a break before it), where the line-end bars allow (w244 and
atu-method's gates sec. 77, now all structural): the line before would not end on a relative pronoun, auxiliary, copula, "not",
"only", "therefore" or "so"; would not end on the phrase's own ACTIVE predicate still lacking an object (a bare verb; a passive 'was destroyed / according to' is not one: "do / according
to his will", "give", "say", "render"); would not split a distributive ("every man / according to", seam_sim.DISTRIBUTIVE); at
least three words are left before; and the phrase runs to its line end.
JOIN: a phrase set on its own line whose joined line is under CUT_SYL syllables is joined to the line before when the parse
calls it trailing (nothing of its clause follows it), it runs to its line end, and the joined line stays within the outer bound.
Pins and Stan's override lines are never touched."""
import json, os, sys
from pathlib import Path
from publish_steps import skip_protected, take_protected_out, unrecorded   # C4's skip writer (step provenance, group 3)

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "5-machinery/scripts"))
from w71_w222_counts import verses  # noqa: E402
from w222_reach import new_layout  # noqa: E402
from w214 import al, _tree, _sub  # noqa: E402

CUT_SYL = 20      # THE PARAMETER: the joined line's syllables at which a trailing phrase takes its own line (see --thresholds)
OUTER = 35        # the outer bound; a join is never made past it
NO_END = {"which", "who", "whom", "whose", "that", "not", "shall", "should", "will", "would", "may", "might", "can",
          "could", "must", "do", "did", "does", "doth", "hath", "have", "has", "had", "and", "or", "but", "even"}
NO_END_MORE = {"only", "therefore", "so"}       # w205's own line-end bars, shared
COPULA_FORMS = {"be", "is", "are", "was", "were", "am", "been", "being", "art", "wast"}


def decide(syl, be):
    """Pure. (action, why): 'keep-join' (be-predicate), 'break' (syl >= CUT_SYL) or 'join'."""
    if be:
        return "keep-join", "be-predicate: what 'be' says of its subject stays joined"
    if syl >= CUT_SYL:
        return "break", f"joined line {syl} >= {CUT_SYL} syllables: own line"
    return "join", f"joined line {syl} < {CUT_SYL} syllables: joins"


def is_be_predicate(by, kids, k, noun):
    """Structural, from the live parse: the phrase hangs on a predicate whose copula ("be") is in the clause - the noun
    carries a 'cop' dependent, or the noun hangs on a verb/aux whose lemma is "be". No word lists."""
    cop_before = any((by[c].deprel or "").split(":")[0] == "cop" and c < k for c in kids.get(noun, []))
    h = int(by[noun].head or 0)
    head_be = h in by and (by[h].lemma or "").lower() == "be" and by[h].upos in ("AUX", "VERB") and h < k
    own_be = (by[noun].lemma or "").lower() == "be" and by[noun].upos in ("AUX", "VERB") and noun < k
    return cop_before or head_be or own_be


CORE = ("obj", "iobj", "ccomp", "xcomp", "nsubj", "csubj", "expl", "obl", "nmod", "compound")   # the predicate's non-clausal dependents (and its complement clauses); not advcl / acl / conj / parataxis / advmod


def phrase_position(by, kids, noun, last):
    """'fronted' | 'interrupting' | 'trailing', from the live parse. The phrase's noun hangs on a predicate p; fronted if p comes
    after the noun; INTERRUPTING in the canon's sense (framework.md Sec. 2, line 46: it interrupts a clause that resumes after it) only when a
    non-clausal dependent of p (obj, iobj, ccomp, xcomp, nsubj, csubj, expl, obl, nmod) follows the phrase. A later adjunct clause (advcl,
    acl, conj, parataxis, advmod, vocative, discourse) is a new thing said, not the clause resuming: the phrase still trails."""
    p = int(by[noun].head or 0)
    if p not in by or p > noun:
        return "fronted"
    own = _sub(noun, kids)
    # blind spot (harmless): only the predicate's DIRECT dependents are read, so a later conjunct of its subject
    # ('X, according to the law, and Y ...': Alma 62:9) is not seen; it can only turn 'interrupting' into 'trailing'
    for c in kids.get(p, []):
        if c > last and c not in own and (by[c].deprel or "").split(":")[0] in CORE and by[c].upos != "PUNCT":
            return "interrupting"
    return "trailing"


_PARA = {}      # lemma -> True when at least 15% of its active uses carry a parataxis (direct speech follows: 'say')
RECIPIENT_CASE = ("to", "unto", "with")    # closed-class markers of a recipient / comitative oblique: not the theme of the verb
_TRANS = {}     # lemma -> True when most of its ACTIVE uses in the corpus carry a content child (set by _load_stats)
CONTENT = ("obj", "ccomp", "xcomp", "parataxis", "csubj")
THEME = ("obj", "ccomp", "parataxis")       # what a verb TAKES, for the corpus statistic: an object or a complement clause


def _load_stats(items):
    """Transitivity by corpus statistic (no word list): a lemma is transitive when at least 70% of its >= 5 active verb uses in
    the parse carry a THEME child (obj, ccomp or parataxis: what is given, said, done). xcomp is left out of the statistic: 'it came to
    pass' is 1,400 uses of 'come' with an xcomp, and 'come' takes no object. 70% keeps give, say, do, tell, grant; it leaves out
    work, administer, impart, speak (they take an object about half the time or less)."""
    n, c, pa = {}, {}, {}
    for key, lines, V, err in items:
        if err:
            continue
        for sent in V.sents:
            by, kids = _tree(sent)
            for k, t in by.items():
                if t.upos != "VERB":
                    continue
                if any((by[x].deprel or "") in ("nsubj:pass", "aux:pass") for x in kids.get(k, [])):
                    continue
                if any((by[x].deprel or "") == "mark" and by[x].form.lower() == "to" for x in kids.get(k, [])):
                    continue        # infinitival uses are left out: 'came to pass that ...' carries a clause on 'pass' that is not its theme
                lem = (t.lemma or t.form).lower()
                n[lem] = n.get(lem, 0) + 1
                if any((by[x].deprel or "").split(":")[0] in THEME for x in kids.get(k, [])):
                    c[lem] = c.get(lem, 0) + 1
                if any((by[x].deprel or "").split(":")[0] == "parataxis" for x in kids.get(k, [])):
                    pa[lem] = pa.get(lem, 0) + 1
    _TRANS.clear()
    _PARA.clear()
    for lem, m in n.items():
        _TRANS[lem] = (m >= 5 and c.get(lem, 0) / m >= 0.7)
        _PARA[lem] = (m >= 5 and pa.get(lem, 0) / m >= 0.15)
    return n, c


def lacks_theme(by, kids, p, k, prev_tok):
    """The phrase hangs on a verb p that is transitive by the corpus and has no content child (obj, ccomp, xcomp, csubj; parataxis
    only for a verb that takes direct speech), and the line before ends inside p's own arguments: 'give unto him / according to',
    'say unto Nephi, /', 'do with these things which are sacred /'. A to/unto recipient or a with-phrase is NOT the theme, so it never
    exempts the verb (round 4, A); a source / partitive / goal oblique (from, of, out of, into) does: it is the verb's own complement. p is ACTIVE, or PASSIVE with a bare placeholder 'it'
    for its subject ('to him it is given / according to'): that subject refers to nothing, so the passive still lacks its theme
    (round 4, B); a passive with a referring subject (Alma 12:12 'ye shall be judged', Hel 8:20 'was destroyed') is not barred."""
    if p not in by or by[p].upos != "VERB" or p > k or prev_tok is None:
        return False
    psubj = [x for x in kids.get(p, []) if (by[x].deprel or "") == "nsubj:pass"]
    passive = bool(psubj) or any((by[x].deprel or "") == "aux:pass" for x in kids.get(p, []))
    # the verb's obliques before the phrase (the phrase's own noun is not one of them)
    own = _sub(int(by[k].head or 0), kids)
    obls = [x for x in kids.get(p, []) if (by[x].deprel or "").split(":")[0] in ("obl", "iobj") and x < k and x not in own]
    only_recipient = all(any((by[y].deprel or "") == "case" and (by[y].lemma or by[y].form).lower() in RECIPIENT_CASE for y in kids.get(x, []))
                         for x in obls)
    if not only_recipient:        # a source / partitive / goal oblique ('from the house', 'of the fruit', 'out of darkness') is a complement of its own
        return False
    if passive and not (obls and any(by[x].upos == "PRON" and (by[x].lemma or by[x].form).lower() == "it" for x in psubj)):
        return False             # a passive lacks its theme only when its subject is a bare placeholder 'it' and a recipient stands before the phrase
    if not _TRANS.get((by[p].lemma or by[p].form).lower()):
        return False
    if (by[p].deprel or "").split(":")[0] == "xcomp":      # a resultative ('made known unto them') takes its theme from the matrix verb
        return False
    lem = (by[p].lemma or by[p].form).lower()
    cont = ("obj", "ccomp", "xcomp", "csubj") + (("parataxis",) if _PARA.get(lem) else ())   # parataxis counts only for verbs that take direct speech
    if any((by[x].deprel or "").split(":")[0] in cont for x in kids.get(p, [])):
        return False
    return int(prev_tok.id) in _sub(p, kids)


def lone_complement(by, kids, left):
    """The break would leave, as a line of its own, nothing but one required complement (obl / iobj / obj / xcomp / ccomp) of a verb
    that stays on the line before: 'which he doth grant / unto the children of men, / according to ...' (w164 (a)). A phrase only: a line that
    holds a verb is a clause, not a lone complement."""
    toks = [int(t.id) for t in left if t.upos != "PUNCT"]
    if not toks:
        return False
    first = min(toks)
    for c in toks:
        h = int(by[c].head or 0)
        if h in by and h < first and (by[c].deprel or "").split(":")[0] in ("obl", "iobj", "obj") \
                and set(toks) <= set(_sub(c, kids)) | {c} and not any(by[x].upos in ("VERB", "AUX") for x in toks) \
                and ((by[c].deprel or "").split(":")[0] in ("iobj", "obj")
                     or any((by[y].deprel or "") == "case" and (by[y].lemma or by[y].form).lower() in ("to", "unto") for y in kids.get(c, []))):
            return True
    return False


def verbless_be(by, kids, prev_tok, k):
    """'and this [is] according to ...': the line would end on a bare pronoun subject with no verb or auxiliary in its clause
    before the phrase - a be-clause with the copula understood."""
    if prev_tok is None or prev_tok.upos != "PRON" or (prev_tok.deprel or "").split(":")[0] not in ("nsubj", "csubj"):
        return False
    return not any(by[i].upos in ("VERB", "AUX") for i in by if i < k and i >= _clause_start(by, kids, k))


def _clause_start(by, kids, k):
    s = 1
    for i in sorted(by):
        if i >= k - 1:          # a mark right before the phrase does not start a clause of its own
            break
        if by[i].upos == "PUNCT" and by[i].form in ",;:.":
            s = i + 1
    return s


def hangs_on_noun(by, kids, p, noun, last, left):
    """The phrase hangs on a noun / pronoun that stands on an EARLIER line, the line before being only the tail of that noun's own
    phrase ('through the preaching of / Ammon and his brethren, / according to'), or sits inside a subject whose verb comes after it."""
    toks = [int(t.id) for t in left if t.upos != "PUNCT"]
    if p in by and by[p].upos in ("NOUN", "PROPN", "PRON") and toks and p < min(toks) and set(toks) <= set(_sub(p, kids)):
        return "hangs on the noun '%s' of an earlier line, the line before being only the tail of its phrase" % by[p].form
    a, seen = p, 0
    while a in by and seen < 50:
        seen += 1
        if (by[a].deprel or "").split(":")[0] in ("nsubj", "csubj"):
            h = int(by[a].head or 0)
            if h > last:
                return "sits inside a subject whose verb comes after it"
        a = int(by[a].head or 0)
        if a == 0:
            break
    return None


def _left_tokens(before, rj, starts, o):
    """the tokens of the line before the phrase that sit on the same (rejoined) line, left of it"""
    head = al(" ".join(rj))[max(s for s in starts if s < o):o]
    acc, out = "", []
    for t in reversed(before):
        if len(acc) >= len(head):
            break
        acc = al(t.form) + acc
        out.append(t)
    return out[::-1]


def sites(S, V, lines):
    """Every 'according to' site, any phrase already opening a line rejoined to the line before (so the decision is the rule's
    own, not the old layout's). Yields dicts."""
    rj = []
    for ln in lines:
        w = [x.lower().strip(",;:.") for x in ln.split()[:2]]
        if rj and w in (["according", "to"], ["according", "unto"]):
            rj[-1] = rj[-1] + " " + ln
        else:
            rj.append(ln)
    starts_orig, x = set(), 0
    for ln in lines:
        starts_orig.add(x)
        x += len(al(ln))
    starts, ends, x = set(), {}, 0
    for ln in rj:
        starts.add(x)
        x += len(al(ln))
        ends[x] = ln
    for sent in V.sents:
        by, kids = _tree(sent)
        for k in sorted(by):
            t = by[k]
            if t.form.lower() != "according" or k + 1 not in by or by[k + 1].form.lower() not in ("to", "unto"):
                continue
            o = V.off.get(id(t))
            if o is None:
                continue
            was_open = o in starts_orig
            if o in starts:
                continue
            noun = int(t.head or 0)
            if noun not in by or noun <= k:
                yield dict(o=o, sure=False, action="held", why="the parse gives no noun after it", clause="the parse gives no noun after it",
                           phrase=t.form, was_open=was_open)
                continue
            span = sorted(i for i in set(_sub(noun, kids)) | {k, k + 1} if i >= k and by[i].upos != "PUNCT")
            phrase = " ".join(by[i].form for i in span)
            cut_ends = sorted(e for e in ends if e > o)
            line = ends[cut_ends[0]]
            last = V.off.get(id(by[span[-1]]))
            last_end = None if last is None else last + len(al(by[span[-1]].form))
            if last_end is not None and last_end > cut_ends[0]:
                # the whole phrase, not to the first line end: the decision counts the line before through the phrase's last word
                e2 = min((e for e in cut_ends if e >= last_end), default=cut_ends[-1])
                line = " ".join(ends[e] for e in cut_ends if e <= e2)
            syl = S.line_syllables(line.split())
            before = [by[i] for i in sorted(by) if i < k and by[i].upos != "PUNCT"]
            be = is_be_predicate(by, kids, k, noun)
            prev_tok = before[-1] if before else None
            p_gov = int(by[noun].head or 0)
            vbe = (not be) and verbless_be(by, kids, prev_tok, k)
            be = be or vbe
            trailing = phrase_position(by, kids, noun, span[-1])
            runs_to_end = not (last is None or last + len(al(by[span[-1]].form)) not in ends or last < o)
            act, why0 = decide(syl, be)
            d = dict(o=o, phrase=phrase, syl=syl, be=be, was_open=was_open, line=line, trailing=trailing,
                     runs_to_end=runs_to_end, action=act, why=why0)
            bar = None
            if not runs_to_end:
                bar = "the phrase does not run to the end of its line"
            elif not be and trailing != "trailing":
                bar = f"the parse calls the phrase {trailing}, not trailing (a word of its clause follows it, or it is fronted)"
            elif not be and prev_tok is not None and prev_tok.form.lower() in (NO_END | NO_END_MORE | COPULA_FORMS):
                bar = f"the line would end on '{prev_tok.form}'"
            elif not be and lacks_theme(by, kids, p_gov, k, prev_tok):
                bar = f"the line would end inside '{by[p_gov].form}' with its theme still to come (a transitive verb with no object or content)"
            elif not be and hangs_on_noun(by, kids, p_gov, noun, span[-1], _left_tokens(before, rj, starts, o)):
                bar = "the phrase " + hangs_on_noun(by, kids, p_gov, noun, span[-1], _left_tokens(before, rj, starts, o))
            elif not be and lone_complement(by, kids, _left_tokens(before, rj, starts, o)):
                bar = "it would leave a lone required complement ('unto the children of men,') as a line, its verb on the line before (w164 (a))"
            elif not be and len(before) >= 2 and " ".join(b.form.lower() for b in before[-2:]) in S.DISTRIBUTIVE:
                bar = "a distributive ('every man / according to'; w51)"
            elif not be and before:
                words_before, acc = 0, ""
                head = al(" ".join(rj))[max(s for s in starts if s < o):o]
                for w in reversed([b.form for b in before]):
                    if len(acc) >= len(head):
                        break
                    acc = al(w) + acc
                    words_before += 1
                if words_before < 3:
                    bar = "under three words would be left before"
            d["bar"] = bar
            if d["action"] == "break" and bar:
                d.update(action="held", why=f"{d['why']}; held: {bar}")
            elif d["action"] == "join" and was_open:
                if trailing != "trailing" or not runs_to_end:
                    d.update(action="keep-open", why=f"{d['why']}; not joined: the parse does not call it trailing / it does not run to its line end")
                else:
                    d.update(action="release", why=d["why"] + ": the phrase's own line is joined to the line before")
            d["sure"] = d["action"] == "break"
            d["clause"] = d["why"]
            yield d


def _pins_sources():
    """the verses the step skips, by the file that holds each: the pins, and Stan's own override lines, which outrank
    the rule (m92)"""
    return {"final-pins.json": set(json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"]),
            "stan-overrides.json": set(json.loads((REPO / "5-machinery/scripts/stan-overrides.json").read_text(encoding="utf-8"))["verses"])}


def _held_list():
    return {"w212b-held.txt": {x.split("#")[0].strip() for x in (REPO / "5-machinery/scripts/w212b-held.txt").read_text(encoding="utf-8").splitlines()
                               if not x.startswith("own-line:")} - {""}}


def _own_line_list():
    """Named holds at the published layout ('own-line: <verse>  # reason; exit'): the step puts the verse's 'according to' phrase on
    its own line where guard B bars it, so the verse keeps the published layout. A named hold, not an engine rule."""
    return {"w212b-held.txt": {x.split("#")[0].split(":", 1)[1].strip() for x in (REPO / "5-machinery/scripts/w212b-held.txt").read_text(encoding="utf-8").splitlines()
                               if x.startswith("own-line:")}}


def _join_at(lines, offs):
    """lines with each line that STARTS at an alnum offset in offs joined to the line before"""
    out, x = [], 0
    for ln in lines:
        if out and x in offs:
            out[-1] = out[-1] + " " + ln
        else:
            out.append(ln)
        x += len(al(ln))
    return out


def _changes(folder):
    import seam_sim as S
    pins = _pins_sources()
    would, doubt, errors, allsites = {}, [], [], []
    items = list(verses(folder))
    _load_stats(items)
    own_line = _own_line_list()
    for key, lines, V, err in items:
        if err:
            errors.append((key, err))
            continue
        cuts, joins, notes = [], [], []
        for d in sites(S, V, lines):
            d["key"] = key
            d["pinned"] = skip_protected(key, pins)
            allsites.append(d)
            if d["pinned"]:
                continue
            act = d["action"]
            if not d["was_open"] and act == "held" and "theme" in d["why"] and skip_protected(key, own_line):
                d.update(action="break", why=d["why"] + "; own-line hold (named in w212b-held.txt): the verse keeps its published own line")
                act = "break"
            if d["was_open"] and act == "release":
                # a join: the merged line must stay within the outer bound, or it is not made
                if d["syl"] > OUTER:
                    d.update(action="keep-open", why=d["why"] + f"; not released: the joined line is {d['syl']} syllables (past {OUTER})")
                    doubt.append((key, d["why"], d["phrase"]))
                    continue
                joins.append(d["o"])
                notes.append(("join", d["phrase"]))
            elif not d["was_open"] and act == "break":
                if new_layout(lines, [d["o"]]) is None:
                    d.update(action="held", why="it would cut a set expression or a word", sure=False)
                    doubt.append((key, d["why"], d["phrase"]))
                    continue
                cuts.append(d["o"])
                notes.append(("break", d["phrase"]))
            elif act == "held":
                doubt.append((key, d["why"], d["phrase"]))
        if cuts or joins:
            new = list(lines)
            if joins:
                new = _join_at(new, set(joins))
            if cuts:
                new = new_layout(new, cuts)
            assert new and al(" ".join(new)) == al(" ".join(lines)), key
            # REAL bound check: a cut only shortens; a join never makes a line past the outer bound
            src = max(S.line_syllables(o.split()) for o in lines)
            for n in new:
                s = S.line_syllables(n.split())
                if joins and s > max(OUTER, src):
                    raise AssertionError(f"{key}: a join made a line of {s} syllables (> {OUTER}): {n}")
                if cuts and not joins and s > src:
                    raise AssertionError(f"{key}: a cut made a line longer ({s} > {src}): {n}")
            if new != lines:
                would[key] = (lines, new, notes)
    return would, doubt, errors, allsites


def calibrate(allsites):
    """Refuse to run on failure."""
    assert decide(CUT_SYL, False)[0] == "break" and decide(CUT_SYL + 15, False)[0] == "break", "calibration must-find: a line at the threshold breaks"
    assert decide(CUT_SYL - 1, False)[0] == "join", "calibration must-not: one syllable under the threshold joins"
    assert decide(30, True)[0] == "keep-join", "calibration must-not: a be-predicate stays joined (1 Ne 14:4)"
    by = {}
    for d in allsites:
        by.setdefault(d["key"], []).append(d)

    def one(key, frag, n=0):
        c = sorted([d for d in by.get(key, []) if frag in d["phrase"].lower()], key=lambda d: d["o"])
        assert len(c) > n, f"calibration: {key} '{frag}' site {n} not found"
        return c[n]
    a = one("alma 12:22", "according to")
    assert a["action"] == "break" and a["syl"] >= CUT_SYL and not a["be"], f"calibration must-find Alma 12:22 failed: {a}"
    b = one("1nephi 14:4", "according to")
    assert b["action"] == "keep-join" and b["be"], f"calibration must-not 1 Ne 14:4 (be-predicate) failed: {b}"
    c = one("alma 30:50", "according to")
    assert c["syl"] == 17 and c["action"] in ("release", "join") and "17 < 20" in c["why"], \
        f"calibration Alma 30:50 (17 syllables, under {CUT_SYL}: joins by length alone) failed: {c}"
    e = one("3nephi 1:20", "according to")
    assert e["syl"] == 17 and e["action"] in ("release", "join"), f"calibration 3 Ne 1:20 (17 syl: joins) failed: {e}"
    h = one("helaman 8:20", "according to")
    assert h["syl"] == 23 and h["action"] in ("break", "held"), f"calibration Hel 8:20 first site (23 syl: by length it breaks) failed: {h}"
    h2 = one("helaman 8:20", "according to his prophecy")
    assert h2["syl"] == 17 and h2["action"] in ("release", "join"), f"calibration Hel 8:20 'his prophecy' (17: joins) failed: {h2}"
    wm = [d for d in allsites if d["key"].startswith("words-of-mormon ")]
    assert len(wm) >= 6, f"calibration: the detector found {len(wm)} Words of Mormon sites (expected the book's 6)"
    w11 = one("words-of-mormon 1:11", "according to the word of god")
    assert w11["syl"] >= CUT_SYL and w11["action"] in ("break", "held"), f"calibration Words of Mormon 1:11 failed: {w11}"
    # (1) extent: the whole phrase is measured, coordinated objects included (Alma 12:30, 23 syl through 'works')
    x = one("alma 12:30", "according to their faith")
    assert x["syl"] >= 23 and x["action"] not in ("release", "join"), f"calibration extent Alma 12:30 failed: {x}"
    # (2) theme slot: must-find a transitive verb with only its recipient; must-not an intransitive 'come'
    for key, frag in (("alma 55:3", "according to my words"), ("helaman 11:9", "according to the words which had been desired")):
        t = one(key, frag)
        # since a93 (3498150) Alma 55:3's fronted 'as' frame has its own line, so the phrase's line is 14 syllables and
        # joins by length alone: there the guard's own reading (its bar, the theme still to come after 'give') is the
        # must-find; Hel 11:9 is past the threshold and is held by it
        assert (t["action"] == "held" and "theme" in t["why"]) or \
               (t["action"] in ("join", "release") and t["syl"] < CUT_SYL and "theme" in (t.get("bar") or "")), \
            f"calibration theme guard must-find {key} failed: {t}"
    assert one("helaman 11:9", "according to the words which had been desired")["action"] == "held", \
        "calibration theme guard must-find: Hel 11:9, past the threshold, must be held by the guard"
    for key, frag in (("1nephi 22:27", "according to the flesh"), ("alma 4:13", "according to the spirit of prophecy")):
        t = one(key, frag)
        assert t["action"] != "held" and "theme" not in t["why"], f"calibration theme guard must-not {key} (intransitive come) failed: {t}"
    # (2b) round 4, A: a with-phrase is not the theme (Alma 37:16 'do with these things / according to'); B: a passive with a bare
    # placeholder 'it' lacks its theme (Alma 29:5 'to him it is given /'), a passive with a referring subject does not
    # layout guard: the fixtures above are written against the published layout, where Alma 37:16's phrase ends its line. On raw engine
    # lines it is one 66-syllable line and the phrase does not (the --no-holds failure); if calibrate is ever fed such a layout again,
    # fail here, naming the cause, not at a guard that merely reads differently
    assert one("alma 37:16", "according to that which the lord")["runs_to_end"], \
        "calibration: fixtures must be read on the published layout (apply_folder calibrates on _changes(None), never on the folder being built)"
    for key, frag in (("alma 37:16", "according to that which the lord"), ("alma 29:5", "according to his desires")):
        t = one(key, frag)
        assert t["action"] == "held" and "theme" in t["why"], f"calibration theme guard A/B must-find {key} failed: {t}"
    for key, frag, n in (("alma 12:12", "according to our works", 0), ("mormon 6:21", "according to your works", 0), ("mosiah 16:10", "according to their works", 0),
                         ("helaman 8:20", "according to the words of jeremi", 0)):
        t = one(key, frag, n)
        assert "theme" not in t["why"], f"calibration theme guard B must-not (referring subject) {key} failed: {t}"
    # (2c) round 5: guard B cannot tell a placeholder 'it' from a referring one in the parse (Alma 29:5 / Alma 62:28 / Enos 1:18 have the same
    # structure; no antecedent test is possible from nouns present). Alma 62:28 is a named own-line hold; Enos 1:18 is decided by length first.
    assert "alma 62:28" in _own_line_list()["w212b-held.txt"], "calibration: the Alma 62:28 own-line hold is named in w212b-held.txt"
    t = one("alma 62:28", "according to their desires")
    assert t["action"] in ("held", "break"), f"calibration Alma 62:28 failed: {t}"
    t = one("enos 1:18", "according to their faith")
    assert t["action"] != "break" and t["action"] != "held" and t["syl"] < CUT_SYL, f"calibration Enos 1:18 (16 syl: joins by length, guard B never consulted) failed: {t}"
    # (3) be-clause: verbless 'and this [is] according to' joined; 1 Ne 14:4 joined; 2 Ne 10:2 (copular predicate, not a be-clause) is not
    t = one("alma 3:27", "according to the words of the spirit")
    assert t["be"] and t["action"] == "keep-join", f"calibration verbless be-clause Alma 3:27 failed: {t}"
    t = one("2nephi 10:2", "according to the flesh")
    assert not t["be"], f"calibration must-not: 2 Ne 10:2 is not a be-clause: {t}"
    # (4) the phrase hangs on a noun inside a dislocated subject
    t = one("alma 23:6", "according to the spirit of revelation")
    assert t["action"] == "held" and "noun" in t["why"], f"calibration hangs-on-noun Alma 23:6 failed: {t}"
    # (5) 'interrupting' only when a non-clausal dependent of the predicate follows (canon: the clause resumes after it)
    for key, frag in (("jacob 2:11", "according to the plainness"), ("alma 18:14", "according to their time"), ("1nephi 22:27", "according to the flesh")):
        assert one(key, frag)["trailing"] == "trailing", f"calibration narrowed interrupting must-not {key} failed"
    assert one("1nephi 7:12", "according to his will")["trailing"] == "interrupting", "calibration interrupting must-find 1 Ne 7:12 failed"
    # (6) the lone complement (Alma 12:9)
    t = one("alma 12:9", "according to", 1)
    assert t["action"] == "held" and "lone" in t["why"], f"calibration lone complement Alma 12:9 failed: {t}"
    assert one("alma 12:22", "according to")["action"] == "break", "calibration must-not: Alma 12:22 still breaks"
    invariants(allsites)
    return True


def invariants(allsites):
    """Layout-free: true of the sites of ANY input layout (the real outer-bound check is in _changes: it raises on a joined line over OUTER)"""
    assert all(d["syl"] < CUT_SYL for d in allsites if d.get("action") == "release"), "calibration: a release is only below the threshold"
    assert all(d["syl"] <= OUTER for d in allsites if d.get("action") == "release"), "calibration: a release past the outer bound"


def apply_folder(folder):
    os.chdir(REPO)
    from w218 import _verses
    held = _held_list()
    # The calibration's fixtures are named verses ('Alma 37:16', 'Alma 23:6', 'Alma 12:9'), and several guards are defined on the LINE
    # BEFORE the phrase (hangs_on_noun, lone_complement, the line-end bars), so a fixture only means what it says on the layout it was
    # written against: the published v5 (as main() already runs it). It is read there, never from the folder being built - under
    # --no-holds the folder holds raw engine lines (Alma 37:16 is one 66-syllable line) and the same rule rightly decides differently.
    # Read first: _changes reloads the transitivity statistic from whatever it is given, so the folder pass below sets its own.
    with unrecorded():   # C4: the published edition's protections are not this build's skips
        calibrate(_changes(None)[3])
    would, _doubt, errors, allsites = _changes(folder)
    assert not errors, errors[:3]
    invariants(allsites)
    new_of = {k: v[1] for k, v in would.items() if not skip_protected(k, held)}
    for f in sorted(Path(folder).glob("*.txt")):
        book = f.stem.split("-2020")[0].split("-", 1)[1].replace("_", "")
        book = "words-of-mormon" if book == "wordsofmormon" else book
        L, nl, spans = _verses(f)
        for cv, i, e in reversed(spans):
            if f"{book} {cv}" in new_of:
                L[i:e] = new_of[f"{book} {cv}"]
        f.write_bytes(nl.join(L).encode("utf-8"))
    return sorted(new_of), sum(1 for k, v in would.items() if k in new_of for n in v[2] if n[0] == "join"), \
        sum(1 for k, v in would.items() if k in new_of for n in v[2] if n[0] == "break")


def thresholds(out_path):
    """the site counts at 18..22 on the live layout: why CUT_SYL is what it is"""
    os.chdir(REPO)
    would, doubt, errors, allsites = _changes(None)
    dec = [d for d in allsites if d.get("syl") is not None and not d["be"] and d.get("trailing") is not None]
    allc = [d for d in allsites if d.get("syl") is not None]
    M = ["# Threshold check on our own sites (w212b; length alone)", "",
         f"Sites found: {len(allsites)}; with a joined-line count: {len(allc)} (be-predicate sites: {sum(1 for d in allc if d['be'])}, counted as joined at every threshold). "
         "'now own line' = the phrase opens its own line in the layout read (the published v5, which carries w212's breaks plus the engine's). "
         "Agreement = the site's current layout (own line / joined) equals the rule's decision.", "",
         "| threshold | sites that break | sites that join | agree with the current layout | flip vs 20 (break->join) | flip vs 20 (join->break) |", "|---|---|---|---|---|---|"]
    base = {id(d): (d["syl"] >= 20 and not d["be"]) for d in allc}
    for T in (17, 18, 19, 20, 21, 22):
        br = lambda d: d["syl"] >= T and not d["be"]
        nb = sum(1 for d in allc if br(d)); nj = len(allc) - nb
        ag = sum(1 for d in allc if br(d) == d["was_open"])
        f1 = sum(1 for d in allc if base[id(d)] and not br(d)); f2 = sum(1 for d in allc if not base[id(d)] and br(d))
        M.append(f"| {T} | {nb} | {nj} | {ag} of {len(allc)} | {f1} | {f2} |")
    M += ["", "Sites by joined-line syllables, 15 to 25 (n; of which currently on their own line):", "", "| syl | n | own line now |", "|---|---|---|"]
    for sy in range(15, 26):
        g = [d for d in allc if d["syl"] == sy and not d["be"]]
        M.append(f"| {sy} | {len(g)} | {sum(1 for d in g if d['was_open'])} |")
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).write_text("\n".join(M) + "\n", encoding="utf-8")
    print("\n".join(M[6:14]))


def main(out_path):
    os.chdir(REPO)
    would, doubt, errors, allsites = _changes(None)
    calibrate(allsites)                        # refuses to report on failure
    show = lambda ls: [f"> {x}  " for x in ls]
    M = ["# The 'according to' step (w212b, length alone at %d syllables; review only), run on the published v5" % CUT_SYL, "",
         f"- Calibrations passed. Verses that would change on published v5: **{len(would)}**. Held / not made: {len(doubt)}.", "",
         "## Would change", ""]
    for k, (old, new, notes) in would.items():
        M += [f"**{k}**  ({', '.join(n[0] for n in notes)})", "", "now:"] + show(old) + ["", "would be:"] + show(new) + [""]
    M += ["## Held", ""] + [f"- {k}: {why}: *{p}*" for k, why, p in doubt]
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).write_text("\n".join(M) + "\n", encoding="utf-8")
    print("would change", len(would), "| held", len(doubt), "| errors", len(errors), errors[:2])


if __name__ == "__main__":
    take_protected_out()   # C4: takes '--protected-out <path>' off sys.argv before anything reads it
    if sys.argv[1] == "--apply-folder":
        ks, nj, nb = apply_folder(sys.argv[2])
        print(f"'according to' step (w212b): {len(ks)} verses ({nj} phrases joined, {nb} breaks)")
    elif sys.argv[1] == "--thresholds":
        thresholds(sys.argv[2])
    else:
        main(sys.argv[1])
