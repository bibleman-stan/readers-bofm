"""W218_PHRASE_BREAK_PAST_10_WORDS (atu-method framework FW-KEEP-SCOPE; atu-nlp-wiki w218, Stan 2026-12-10): in a line that
runs past about 10 words, length may open a break before a graspable phrase; never a verb from its object. A weight, not a
forced split. "Graspable" has no test, so this file only counts every phrase start the other rules leave open, by phrase
type. Stan picked series, renaming and 'to ...' phrases (2026-12-10): --apply-folder lays those out, and the publisher runs
a class only when its flag is in edition-flags.json: SEAM_W218_PAIRS, SEAM_W218_SERIES, SEAM_W218_SINGLES (none is).

    python 5-machinery/scripts/w218.py --reach <out.md>

A site: a published line of more than 10 words; a phrase (not a finite clause, not a subject / object / complement) that
starts inside it; 3+ words on each side; the line before does not end on a function word; and the engine's own bars
(score(), with w130's join of a trailing adjunct off, since w218 amends it) do not close the break."""
import io, os, re, sys, json, contextlib, collections
from pathlib import Path
from publish_steps import skip_protected, take_protected_out   # C4's skip writer (step provenance, group 3)

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "5-machinery/scripts"))
import set_expressions  # noqa: E402  (w230 / w231: no break inside a set expression)
from w214 import al, _tree, _sub, split_at, FORWARD  # noqa: E402

MIN_LINE = 11          # "past about 10 words"
MIN_SIDE = 3
NEVER = {"nsubj", "csubj", "obj", "iobj", "ccomp", "xcomp", "expl", "cop", "aux", "mark", "case", "det", "cc", "punct", "root",
         "fixed", "flat", "compound", "vocative", "discourse", "parataxis"}
TYPES = {
    "P1": "prepositional phrase hanging on the verb (other than 'of' / 'according to')",
    "P2": "prepositional phrase hanging on a noun (other than 'of' / 'according to')",
    "P3": "'of' phrase",
    "A1": "-ing / -ed phrase",
    "A2": "'to ...' infinitive phrase",
    "A3": "other adverbial phrase (time phrase without a preposition, adverb phrase)",
    "X1": "renaming phrase (appositive)",
    "X2": "second or later member of a pair or series of phrases",
    "X3": "anything else",
}
GROUPS = (("Prepositional adjuncts", ("P1", "P2", "P3")), ("Other adjuncts", ("A1", "A2", "A3")),
          ("Anything else", ("X1", "X2", "X3")))
CLAUSE_MARKS = {"that", "because", "for", "if", "when", "while", "until", "except", "although", "though", "as", "lest", "after",
                "before", "since", "insomuch", "inasmuch", "whether", "where", "save", "unless", "whereby", "wherein"}


def is_clause(k, by, kids):
    """the phrase is a clause (clause rules decide it, unchanged): its own subject, or a clause-introducing word. The parse
    cache carries no verb-form features, so a non-finite phrase is read from 'to' / -ing / -ed on the head (phrase_type)"""
    for c in kids.get(k, []):
        rel = (by[c].deprel or "").split(":")[0]
        if rel in ("nsubj", "csubj", "expl") or (rel == "mark" and by[c].form.lower() in CLAUSE_MARKS):
            return True
    return (by[k].deprel or "") == "acl:relcl"


def phrase_type(k, span, by, kids):
    t = by[k]
    rel = (t.deprel or "").split(":")[0]
    words = [by[i].form.lower() for i in span]
    if rel in NEVER or is_clause(k, by, kids):
        return None
    if rel == "appos":
        # the phrase itself has 3+ words: "the Lord / my God" is a title, not a renaming phrase set off
        return "X1" if len(words) >= MIN_SIDE else None
    verbal = t.upos in ("VERB", "AUX")
    if rel == "conj":
        return None if verbal else "X2"     # a conjoined predicate is clause-level
    if rel in ("advcl", "acl"):
        if words[0] == "to" or words[:2] == ["for", "to"] or (len(words) > 2 and words[:2] == ["in", "order"]):
            # w259 takes the phrase of purpose (an adverbial clause) out of w219: it stays with its verb at any length
            return None if rel == "advcl" else "A2"
        if not verbal:
            return "X3"
        # a participle phrase: -ing / -ed / -en head with no modal or finite auxiliary; any other form is a finite predicate
        aux = {by[c].form.lower() for c in kids.get(k, []) if (by[c].deprel or "").split(":")[0] == "aux"}
        return "A1" if re.search(r"(ing|ed|en)$", t.form.lower()) and aux <= {"having", "being"} else None
    if rel in ("obl", "nmod"):
        if by[span[0]].upos == "ADP" or (by[span[0]].deprel or "") == "case":
            if words[0] == "of":
                return "P3"
            if words[:2] == ["according", "to"]:
                return None                     # w212 decides these; unchanged
            return "P1" if rel == "obl" else "P2"
        return "A3" if rel == "obl" else "X3"
    if rel == "advmod":
        return "A3"
    return "X3"


# a73: nothing breaks between the formula and what follows it (atu-method 2026-12-10; w214 keeps that)  [m187 TC1: FW-COMPLETE(settings)]
AFTER_FORMULA = re.compile(r"\b(came|come|cometh) to pass(,? (that|behold|yea))*[,;:]?$", re.I)


def line_sites(S, V, a, b, line):
    """[(type, words before, token, bar or None)] for the phrase starts inside the published line [a, b)"""
    out = {}
    for si, sent in enumerate(V.sents):
        by, kids = _tree(sent)
        for k in sorted(by):
            if by[k].upos == "PUNCT":
                continue
            span = sorted(i for i in _sub(k, kids) if by[i].upos != "PUNCT")
            first = by[span[0]]
            o = V.off.get(id(first))
            if o is None or not a < o < b or len(span) < 2:
                continue
            typ = phrase_type(k, span, by, kids)
            if typ is None:
                continue
            head, tail = split_at(line, o - a)
            if len(head.split()) < MIN_SIDE or len(tail.split()) < MIN_SIDE or set_expressions.inside(head, tail):
                continue
            if AFTER_FORMULA.search(head) or al(head.split()[-1]) in FORWARD or (al(tail.split()[0]) == "of" and al(head.split()[-1]) in ("stead", "behalf", "midst")):
                continue
            # the widest phrase that starts here names the site
            if o in out and out[o][0] >= len(span):
                continue
            cand = [(ty, s0, i0) for oo, ty, s0, i0 in V.cands if oo == o]
            tys, s0, i0 = cand[0] if cand else ({"w218"}, sent, span[0])
            S.R7_NO.clear(); S.FORBID.clear()
            res = S.score(V, a, o, b, tys, s0, i0)
            bar = None if res[0] is not None else (res[2] or ["barred"])[0]
            out[o] = (len(span), typ, head, tail, bar)
    return [out[o][1:] for o in sorted(out)]


# ---- the build (SEAM_W218_PHRASE_PAST_10, off): Stan picked X2 (series), X1 (renaming), A2 ('to ...'), 2026-12-10 ------------
PICKED = ("X1", "A2")                 # single breaks; X2 is laid out by series() below
NOMINAL = {"NOUN", "PROPN", "PRON", "NUM"}
# the three classes Stan may take separately; --classes a,b limits the run (publisher: one flag per class)
CLASSES = {"pairs", "series", "singles"}
KINDS = {}            # (verse, offset) -> the class that made the break, for the gate list
HELD = REPO / "5-machinery/scripts/w218-held.txt"     # verses w218 never touches: gate rejections (m41), Stan's marked lines
OPEN_BETWEEN = re.compile(r"\b(between|betwixt)\b(?!.*\band\b)", re.I)     # "between X / and Y": it needs both


def barred(S, V, a, o, b, sent, i):
    cand = [(ty, s0, i0) for oo, ty, s0, i0 in V.cands if oo == o]
    tys, s0, i0 = cand[0] if cand else ({"w218"}, sent, i)
    S.R7_NO.clear(); S.FORBID.clear()
    res = S.score(V, a, o, b, tys, s0, i0)
    return None if res[0] is not None else (res[2] or ["barred"])[0]


def side_ok(head, tail):
    """the floor and the function-word bars between two pieces: None, or why not"""
    if set_expressions.inside(head, tail):
        return "set expression"
    if len(head.split()) < MIN_SIDE or len(tail.split()) < MIN_SIDE:
        return "floor"
    if AFTER_FORMULA.search(head) or al(head.split()[-1]) in FORWARD:
        return "function word"
    if OPEN_BETWEEN.search(head) and al(tail.split()[0]) in ("and", "or"):
        return "between needs both"
    return None


def series(V):
    """[(sentence, head id, [member token ids], misparse reason or None)] - one per head with phrase-level conjuncts"""
    out = []
    for sent in V.sents:
        by, kids = _tree(sent)
        order = [i for i in sorted(by) if by[i].upos != "PUNCT"]
        for h in sorted(by):
            ms = [c for c in sorted(kids.get(h, [])) if (by[c].deprel or "").split(":")[0] == "conj"
                  and by[c].upos not in ("VERB", "AUX") and not is_clause(c, by, kids)]
            if not ms or by[h].upos in ("VERB", "AUX"):
                continue
            why = None
            for m in ms:
                span = sorted(i for i in _sub(m, kids) if by[i].upos != "PUNCT")
                after = next((i for i in order if i > span[-1]), None)
                fam = lambda x: "N" if by[x].upos in NOMINAL else by[x].upos
                if by[h].form.lower().endswith(by[m].form.lower()) and len(span) <= 2:
                    why = "the same word repeated"       # "more and more", "forever and ever"
                elif fam(m) != fam(h):
                    why = "unlike members"
                elif not any((by[c].deprel or "") == "cc" for x in ms for c in kids.get(x, [])):
                    why = "no 'and' / 'or'"
                elif after is not None and by[after].upos in ("VERB", "AUX") and (by[h].deprel or "").split(":")[0] != "nsubj" \
                        and not re.search(r"(ing|ed)$", by[after].form.lower()):
                    why = "the member may be the next verb's subject"
            out.append((sent, h, ms, why))
    return out


def breaks_for_line(S, V, a, line, log=None):
    """the alnum offsets (inside the line, which starts at offset a) where the picked types break it"""
    if len(line.split()) < MIN_LINE:
        return []
    b = a + len(al(line))
    cuts = set()

    def pieces(extra):
        pts = [a] + sorted(cuts | set(extra)) + [b]
        rest, got = line, []
        for x, y in zip(pts, pts[1:-1]):
            head, rest = split_at(rest, y - x)
            got.append(head)
        return got + [rest]

    # a series: all of its members, or none. A pair inside a larger series breaks only if the larger one did
    left_joined = set()                       # (sentence, member id) of series left joined
    for sent, h, ms, why in series(V):
        by, kids = _tree(sent)
        up, inside = h, False
        while up in by:
            inside = inside or (id(sent), up) in left_joined
            up = int(by[up].head or 0)
        starts = []
        for m in ms:
            span = sorted(i for i in _sub(m, kids) if by[i].upos != "PUNCT")
            o = V.off.get(id(by[span[0]]))
            if o is not None and a < o < b:
                starts.append((o, span[0]))
        if not starts:
            continue
        new = [o for o, _i in starts if o not in cuts]
        P = pieces(new)
        reason = "inside a larger series left joined" if inside else why
        if ("pairs" if len(ms) == 1 else "series") not in CLASSES:
            left_joined.update((id(sent), m) for m in ms)
            continue
        for k in range(len(P) - 1):
            reason = reason or side_ok(P[k], P[k + 1])
        for o, i in starts:
            reason = reason or barred(S, V, a, o, b, sent, i)
        if log is not None:
            log.append(("X2", reason, line, P, "pair" if len(ms) == 1 else "series"))
        if not reason:
            cuts.update(new)
            KINDS.update({(S.CURRENT_VERSE, o): "pair" if len(ms) == 1 else "series" for o in new})
        else:
            left_joined.update((id(sent), m) for m in ms)

    # renaming and 'to ...' phrases: one at a time, the most even split first, while a piece is still past 10 words
    open_ = {}
    full = line_sites(S, V, a, b, line)
    for typ, head, tail, bar in full:
        if "singles" in CLASSES and typ in PICKED and not bar:
            open_[a + len(al(head))] = typ
    while True:
        pts = [a] + sorted(cuts) + [b]
        P = pieces([])
        best = None
        for n, (x, y) in enumerate(zip(pts, pts[1:])):
            if len(P[n].split()) < MIN_LINE:
                continue
            for o, typ in open_.items():
                if x < o < y:
                    head, tail = split_at(P[n], o - x)
                    if side_ok(head, tail) or barred(S, V, x, o, y, *_token_at(V, o)):
                        continue
                    gap = abs(len(head.split()) - len(tail.split()))
                    if best is None or gap < best[0]:
                        best = (gap, o, typ, P[n], [head, tail])
        if best is None:
            return sorted(cuts)
        cuts.add(best[1])
        KINDS[(S.CURRENT_VERSE, best[1])] = {"X1": "renaming", "A2": "to"}[best[2]]
        if log is not None:
            log.append((best[2], None, best[3], best[4]))


def _token_at(V, o):
    for sent in V.sents:
        for t in sent:
            if str(t.id).isdigit() and t.upos != "PUNCT" and V.off.get(id(t)) == o:
                return sent, int(t.id)
    return V.sents[0], 1


def apply(S, lines, sents, log=None):
    """to a fixed point, so a later publish never moves a verse that already has these breaks"""
    out = _apply_once(S, lines, sents, log)
    while out != lines:
        more = []                             # a later pass adds only what it breaks; what stays joined was logged above
        lines, out = out, _apply_once(S, out, sents, more)
        if log is not None:
            log += [r for r in more if not r[1]]
    return out


def _apply_once(S, lines, sents, log=None):
    V = S.Verse(list(lines), sents)
    out, a = [], 0
    for line in lines:
        cuts = breaks_for_line(S, V, a, line, log)
        rest, x = line, a
        for o in cuts:
            head, rest = split_at(rest, o - x)
            out.append(head)
            x = o
        out.append(rest)
        a += len(al(line))
    return out


def _verses(path):
    """(lines of the file, newline, [(key 'c:v', first line index, end index)])"""
    raw = path.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    L = raw.split(nl)
    spans, i = [], 0
    while i < len(L):
        if re.fullmatch(r"\d+:\d+", L[i].strip()):
            e = i + 1
            while e < len(L) and L[e].strip():
                e += 1
            spans.append((L[i].strip(), i + 1, e))
            i = e
        else:
            i += 1
    return L, nl, spans


def run(folder, write, log_out=None):
    """apply to every unpinned verse of a laid-out folder; returns [(key, old, new)]"""
    os.chdir(REPO)
    import bofm_generate as g
    import seam_sim as S
    S.W130 = False
    S.CURRENT_BAND = "oral"
    pins = {"final-pins.json": set(json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"])}
    changed = []
    held = {HELD.name: {x.split("#")[0].strip() for x in HELD.read_text(encoding="utf-8").splitlines()} if HELD.exists() else set()}
    for f in sorted(Path(folder).glob("*.txt")):
        book = f.stem.split("-2020")[0].split("-", 1)[1].replace("_", "")
        book = "words-of-mormon" if book == "wordsofmormon" else book
        with contextlib.redirect_stderr(io.StringIO()):
            P = g.parse_book(book)
        S.apply_a61(book, P)
        L, nl, spans = _verses(f)
        for cv, i, e in reversed(spans):
            key = f"{book} {cv}"
            old = [x.strip() for x in L[i:e]]
            if skip_protected(key, {**pins, **held}) or not any(len(x.split()) >= MIN_LINE for x in old):
                continue
            S.CURRENT_VERSE = S.sp.VERSE_TAG = key
            log = []
            new = apply(S, old, P.get(tuple(int(x) for x in cv.split(":")), []), log)
            assert al(" ".join(new)) == al(" ".join(old)), key
            if log_out is not None:
                log_out += [(key, *row) for row in log]
            if new != old:
                if apply(S, new, P.get(tuple(int(x) for x in cv.split(":")), [])) != new:
                    print("NOT STABLE (a second pass moves it):", key)
                changed.append((f.name, key, old, new))
                L[i:e] = new
        if write:
            f.write_bytes(nl.join(L).encode("utf-8"))
    return changed


def preview(out_path):
    log = []
    changed = run(REPO / "data/text-files/v5-pregold", False, log)
    changed.sort(key=lambda r: r[0])
    S = sys.modules["seam_sim"]
    taken = collections.Counter(ty for _k, ty, why, *_ in log if not why)
    skipped = collections.Counter(why if why in ("floor", "function word", "unlike members", "no 'and' / 'or'",
                                                 "the member may be the next verb's subject", "the same word repeated", "inside a larger series left joined", "between needs both", "set expression") else "barred by another rule"
                                  for _k, ty, why, *_ in log if why and ty == "X2")
    new_of = {k: new for _f, k, _old, new in changed}
    assert any(x.startswith("and his concubines") for x in new_of.get("mosiah 11:4", [])), "calibration: Mosiah 11:4's series"
    assert not any(x.startswith("and more of the power") for x in new_of.get("alma 12:7", [])), "calibration: more and more"
    assert not any(x.startswith("my God") for x in new_of.get("2nephi 5:1", [])), "calibration: the Lord / my God"
    assert not any(x.startswith("and ever") for x in new_of.get("alma 37:31", [])), "calibration: forever and ever"
    assert not any(re.match(r"and\b", x) and OPEN_BETWEEN.search(w) for k in ("alma 1:15", "alma 22:32", "3nephi 24:18")
                   for w, x in zip(new_of.get(k, []), new_of.get(k, [])[1:])), "calibration: between X / and Y"
    kind = collections.Counter(r[5] for r in log if r[1] == "X2" and not r[2])
    M = ["# w218: series items, renaming phrases and 'to ...' phrases break off long lines (review only; not published)", "",
         "Only lines of 11 or more words. A series breaks before all its items or not at all. Your pinned verses are untouched.", "",
         f"- Verses that would change: **{len(changed):,}**.",
         f"- Pairs broken before the second item: {kind['pair']:,}. Series of three or more laid out: {kind['series']:,}. Renaming phrases broken off: {taken['X1']:,}. 'to ...' phrases: {taken['A2']:,}.",
         "- Series left joined: " + "; ".join(f"{w} {n:,}" for w, n in skipped.most_common()) + ".", ""]
    floor = [(r[0], r[3]) for r in log if r[1] == "X2" and r[2] == "floor"]
    M += ["## Where 'all items or none' hits the 3-word minimum (left joined)", ""] + [f"- **{k}** {ln}" for k, ln in floor[:15]]
    M += ["", "## Mosiah 18", ""]
    show = lambda k, old, new: [f"**{k}**", "", "before:"] + [f"> {x}  " for x in old] + ["", "after:"] + [f"> {x}  " for x in new] + [""]
    for _f, k, old, new in reversed(changed):
        if k.startswith("mosiah 18:"):
            M += show(k, old, new)
    M += ["## Every change, in book order", ""]
    order = {name: n for n, name in enumerate(sorted({r[0] for r in changed}))}
    for _f, k, old, new in sorted(changed, key=lambda r: (order[r[0]], tuple(int(x) for x in r[1].split()[-1].split(":")))):
        M += show(k, old, new)
    Path(out_path).write_text("\n".join(M) + "\n", encoding="utf-8")
    print("\n".join(M[:8]))


def books():
    for f in sorted((REPO / "data/text-files/v5-pregold").glob("*.txt")):
        book = f.stem.split("-2020")[0].split("-", 1)[1].replace("_", "")
        yield ("words-of-mormon" if book == "wordsofmormon" else book), f


def reach(out_path):
    os.chdir(REPO)
    import bofm_generate as g
    import seam_sim as S
    S.W130 = False                                  # the join w218 amends
    pins = set(json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"])
    found, bars, long_lines, errors = [], collections.Counter(), 0, []
    pinned_lines = 0
    for book, f in books():
        with contextlib.redirect_stderr(io.StringIO()):
            P = g.parse_book(book)
        S.apply_a61(book, P)
        cv, lines = None, []
        for ln in f.read_text(encoding="utf-8").splitlines() + [""]:
            s = ln.strip()
            if re.fullmatch(r"\d+:\d+", s):
                cv, lines = s, []
            elif s:
                lines.append(s)
            elif cv:
                c, v = (int(x) for x in cv.split(":"))
                key = f"{book} {cv}"
                longs = [n for n, x in enumerate(lines) if len(x.split()) >= MIN_LINE]
                if longs and key in pins:
                    pinned_lines += len(longs)
                elif longs:
                    S.CURRENT_VERSE = S.sp.VERSE_TAG = key
                    S.CURRENT_BAND = "oral"
                    try:
                        V = S.Verse(list(lines), P.get((c, v), []))
                        for n in longs:
                            long_lines += 1
                            a = len(al(" ".join(lines[:n])))
                            b = a + len(al(lines[n]))
                            for typ, head, tail, bar in line_sites(S, V, a, b, lines[n]):
                                if bar:
                                    bars[bar] += 1
                                else:
                                    found.append((key, n, typ, head, tail))
                    except Exception as e:                      # reported below, never silently skipped
                        errors.append((key, repr(e)[:200]))
                cv = None
    report(out_path, found, bars, long_lines, pinned_lines, errors)


def report(out_path, found, bars, long_lines, pinned_lines, errors):
    # calibration: a known trailing phrase is found, and no site opens on an object
    assert any(k == "alma 50:39" and t.startswith("in the stead of his father") for k, _n, _ty, _h, t in found), \
        "calibration: Alma 50:39 '/ in the stead of his father' must be found"
    assert not any(k == "alma 50:39" and t.startswith("the judgment") for k, _n, _ty, _h, t in found), \
        "calibration: Alma 50:39 'to fill / the judgment-seat' (a verb from its object) must not be found"
    assert not any(AFTER_FORMULA.search(h) for _k, _n, _ty, h, _t in found) and \
        AFTER_FORMULA.search("And it came to pass") and AFTER_FORMULA.search("And it shall come to pass that,") and \
        not AFTER_FORMULA.search("And it came to pass after many days"), "calibration: a73 - no break right after the formula"
    n_type = collections.Counter(ty for _k, _n, ty, _h, _t in found)
    l_type = {ty: len({(k, n) for k, n, t, _h, _x in found if t == ty}) for ty in TYPES}
    all_lines = len({(k, n) for k, n, *_ in found})
    M = ["# w218: where a break could open before a phrase (review only; nothing published)", "",
         "The rule: once a line runs past about 10 words, a graspable phrase may break off, never a verb from its object. "
         "It is a permission, not a forced break. Nothing says yet which phrases count as graspable: **you pick, by type.**", "",
         f"- Published lines of 11+ words (verses you pinned left out): **{long_lines:,}**.",
         f"- Of those, lines with at least one open phrase break: **{all_lines:,}**.",
         f"- Left alone: {pinned_lines:,} long lines in pinned verses.", "",
         "## Counts", "", "| code | phrase type | possible breaks | lines affected |", "|---|---|---:|---:|"]
    for name, codes in GROUPS:
        M.append(f"| | **{name}** | **{sum(n_type[c] for c in codes):,}** | "
                 f"**{len({(k, n) for k, n, t, _h, _x in found if t in codes}):,}** |")
        M += [f"| {c} | {TYPES[c]} | {n_type[c]:,} | {l_type[c]:,} |" for c in codes]
    M += ["", "The types come from the computer's parse, which is sometimes wrong. Check the examples before picking a type.",
          "", "Known leaks: some breaks listed here cut a verb from a preposition it needs (Mosiah 18:34 \"apprised / of "
          "the coming\"), because the engine's list of such verbs is incomplete. Picking a type does not approve those.", ""]

    def show(rows):
        out = []
        for k, _n, ty, head, tail in rows:
            out += [f"**{k}** ({ty})", "", f"> before: {head} {tail}  ", f"> after: {head}  ", f"> {tail}", ""]
        return out

    M += ["## Mosiah 18 (every possible break)", ""] + show([x for x in found if x[0].startswith("mosiah 18:")])
    for name, codes in GROUPS:
        for c in codes:
            rows = [x for x in found if x[2] == c]
            step = max(1, len(rows) // 12)
            M += [f"## {c}: {TYPES[c]}", "", f"12 examples spread through the book, of {len(rows):,}.", ""] + show(rows[::step][:12])
    Path(out_path).write_text("\n".join(M) + "\n", encoding="utf-8")
    print("\n".join(M[:M.index("## Mosiah 18 (every possible break)")]))
    print("barred by the engine's other rules:", sum(bars.values()), bars.most_common(8))
    print("errors:", len(errors), errors[:5])


if __name__ == "__main__":
    take_protected_out()   # C4: takes '--protected-out <path>' off sys.argv before anything reads it
    if "--classes" in sys.argv:
        n = sys.argv.index("--classes")
        picked = set(sys.argv[n + 1].split(","))
        assert picked and picked <= CLASSES, f"unknown class in {picked}; known: {CLASSES}"
        CLASSES.intersection_update(picked)
        del sys.argv[n:n + 2]
    if len(sys.argv) == 3 and sys.argv[1] == "--reach":
        reach(sys.argv[2])
    elif len(sys.argv) == 3 and sys.argv[1] == "--preview":
        preview(sys.argv[2])
    elif len(sys.argv) == 3 and sys.argv[1] == "--apply-folder":
        print(f"w218 applied to {len(run(sys.argv[2], True))} verses")
    else:
        print(__doc__)
