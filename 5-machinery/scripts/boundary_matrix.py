"""Boundary decision matrix (atu-nlp-wiki `boundary-decision-matrix`, draft w20) — graded from
the parse, measured on the gold, and the self-consistency audit of the live edition.
OFFLINE: nothing here changes the published text.

The wiki owns the dimensions and their definitions; this script owns grading them from the
parse (division of work agreed 2026-12-01). Each dimension is graded on the SECOND side of a
candidate break, i.e. on the clause the break would open:

  D1 own clause    the clause head has its own subject (nsubj / csubj / expletive "it"), or
                   is a finite verb coordinated with one (restored: m37 gapping / m1)
  D2 own content   the clause head carries its own complement or adjunct (not bare)
  D3 vantage       +1 each, cap 3: (a) a new protagonist - a switched subject naming a
                   participant, not a time or place noun, not already in the sentence
                   (bofm_decisions.protagonist_shift); (b) a new time or place frame
                   (when / after / before / until / while / then; "in that day / year …",
                   there / thither); (c) a causal or purpose turn from a closed list (because,
                   for, lest, insomuch, wherefore, therefore, thereby; that + may / might).
                   (c) weighs 0 under w107 D3 (c) (a) until the gold measures it: it is
                   kept as D3c and does not add to D3.
                   A cue word counts only as a subordinator or clause adverb, never as a
                   preposition or the expletive "there". Temporal "since" (wiki c5dc643) is not
                   graded: the parse cannot tell it from causal "since", which never counts.
  D4 parallel      repeats the opener or the relation of an earlier member, in the same function
                   (same first word with the same relation; same relation to the same head, and
                   for adverbial clauses the same subordinator). A coordinated pair is never its
                   own parallel. Weight 0 in narrative summation, 2 in a heightened passage.
  D5 marker        opens with the corpus's registry token - BoFM: yea, or rather
  (atu-nlp-wiki c5dc643 / the step-3 grounding audit of 2026-12-01)
  D6 continuity    -1: a conjunct with no subject of its own (zero anaphora). A pronoun subject
                   that repeats the first side's subject no longer scores (w107 (D6), 2026-12-13)
  D7 same event    semantic - never graded here; review only

Register (m47 features, per verse): HEIGHTENED if any of - second person / a vocative; a run
of 2+ imperatives; a repeated subordinator stack (2+ "that" on one head); line-initial
repetition across 2+ lines. NARRATIVE if none and the verse narrates in the past. Otherwise
DOUBT (D4 then weighs 0 and the site is counted for review).

Layers 1-4 are gates the score never overrides. A site is licensed and guarded here when
D1 or D5 fires and D2 fires. The rules' own joins at such sites are the join-defaults
(layer 4: a21-a23, a27, a34, m37(c) ... as the generator applies them).
Decision:  5a (join-default site) break iff D3 + D4*w + D5 >= 2;
           5b (any other licensed site) the break is taken; REVIEW when D6 = -1 and nothing
           positive beyond D1 fires (D7 is not computable, so a 5b tail is never asserted).
Length is NOT a dimension: output lines over a ceiling are counted as flags, separately.

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/boundary_matrix.py gold [--out f.md]
    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/boundary_matrix.py audit [--out f.md]
"""
import argparse, io, json, re, sys, contextlib
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO / "5-machinery" / "scripts"))
import bofm_generate as g      # noqa: E402
import bofm_decisions as d     # noqa: E402

GOLD = REPO / "private" / "substrate" / "emode-substrate" / "bofm-atu-gold-yardstick.json"
RETIRED_GOLD_NOTE = ("NOTE: the gold yardstick is RETIRED (Stan, atu-nlp-wiki w26 / readers-bofm a43, "
                     "2026-12-01). Scores below are agreement with a retired gold, not accuracy; "
                     "do not tune or select rules on them. Evaluate with the self-consistency audit.")

CLAUSAL = ("advcl", "conj", "parataxis", "ccomp", "csubj", "acl")
TIME = {"when", "after", "before", "until", "while", "then", "whensoever"}
TIME_NOUNS = {"day", "days", "year", "years", "time", "morning", "night", "month", "months", "end", "beginning"}
PLACE = {"there", "thither", "thence", "hither"}
CAUSE = {"because", "for", "lest", "insomuch", "wherefore", "therefore", "thereby"}
MARKERS = {"yea"}       # wiki c5dc643: D5 is the corpus's registry - BoFM yea + "or rather" (grade)
PLACE_NOUNS = {"land", "city", "place", "earth", "world", "wilderness", "country", "sea", "river",
               "valley", "mountain", "hill", "house", "temple", "borders", "ground"}
SECOND = {"ye", "you", "thou", "thee", "thy", "your", "thine", "yourselves", "thyself"}
CONNECT = {"and", "but", "or", "nor", "yea", "behold", "now", "o"}
DIMS = ("D1", "D2", "D3", "D4", "D5", "D6")


def al(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def kids(t, by):
    return [x for x in by.values() if x.head and int(x.head) == int(t.id)]


def subtree_ids(t, by):
    out, front = {int(t.id)}, [t]
    while front:
        nxt = [x for x in by.values() if x.head and int(x.head) in {int(f.id) for f in front} and int(x.id) not in out]
        out |= {int(x.id) for x in nxt}; front = nxt
    return out


def register(sents, lines):
    toks = [t for s in sents for t in s]
    words = [(t.form or "").lower() for t in toks]
    feats = []
    if any(w in SECOND for w in words) or any((t.deprel or "") == "vocative" for t in toks):
        feats.append("address")
    imps = [t for t in toks if t.upos == "VERB" and (t.deprel or "").split(":")[0] in ("root", "conj", "parataxis")
            and (t.form or "").lower() == (t.lemma or "").lower()
            and not any((x.deprel or "").split(":")[0] in ("nsubj", "aux", "expl", "mark")
                        for x in toks if x.head and x.head == t.head and False)
            and not any(x.head == t.id and (x.deprel or "").split(":")[0] in ("nsubj", "aux", "mark", "expl") for x in toks)]
    if len(imps) >= 2:
        feats.append("imperative-run")
    for s in sents:
        heads = Counter(int(x.head) for x in s if (x.form or "").lower() == "that" and (x.deprel or "") == "mark")
        grand = Counter()
        by = {int(x.id): x for x in s}
        for h, n in heads.items():
            if h in by and by[h].head:
                grand[int(by[h].head)] += n
        if any(n >= 2 for n in grand.values()):
            feats.append("subordinator-stack"); break
    openers = Counter((ln.split()[0].lower().strip(",;:") if ln.split() else "") for ln in lines)
    if any(n >= 2 and w not in ("and",) for w, n in openers.items() if w):
        feats.append("line-initial-repetition")
    if feats:
        return "HEIGHTENED", feats
    past = any(d._past(t, {int(x.id): x for x in s}) for s in sents for t in s
               if t.upos == "VERB" and (t.deprel or "") in ("root",))
    return ("NARRATIVE", []) if past else ("DOUBT", [])


# ------------------------------------------------------------ register v2 (wiki, 2026-12-01)
# The definition and the code live in register_spans.py (shared with the rules, a53 class 2).
import register_spans as _rs   # noqa: E402
_FRAME, _NARR_OPEN, _PL_VOC = _rs.FRAME, _rs.NARR_OPEN, _rs.PL_VOC
MIN_SENT, MIN_FEAT = _rs.MIN_SENT, _rs.MIN_FEAT
_sentences, _imperatives, _stack = _rs.sentences, _rs.imperatives, _rs.stack
_SPAN_CACHE = {}


def _spans(book):
    """{(c, v): (register, features)} for every verse of the book."""
    if book in _SPAN_CACHE:
        return _SPAN_CACHE[book]
    with contextlib.redirect_stderr(io.StringIO()):
        v0, parsed = g.read_v0(book), g.parse_book(book)
    _SPAN_CACHE[book] = _rs.spans(v0, parsed)
    return _SPAN_CACHE[book]


def clause_at(sents, pos, offsets):
    """The clause head whose words begin at character position pos (the second side)."""
    for s in sents:
        by = {int(x.id): x for x in s}
        first = next((x for x in s if offsets[id(x)] == pos and al(x.form or "")), None)
        if first is None:
            continue
        cand = first
        seen = set()
        while cand is not None and int(cand.id) not in seen:
            seen.add(int(cand.id))
            rel = (cand.deprel or "").split(":")[0]
            if cand.upos in ("VERB", "AUX", "ADJ", "NOUN", "PRON", "PROPN") and rel in CLAUSAL + ("root",):
                ids = subtree_ids(cand, by)
                if min(ids) >= int(first.id) or rel != "root":
                    return cand, by
            cand = by.get(int(cand.head)) if cand.head else None
        return first, by
    return None, None


ENH_MARKS = {"when", "after", "before", "until", "while", "because", "for", "if", "unless", "though",
             "although", "lest", "that", "insomuch", "as", "since", "except", "save", "whereas", "inasmuch"}


def clause_category(t, by):
    """w26 (atu-nlp-wiki): D1 graded by what the clause DOES, not its form (Matthiessen &
    Thompson 1988, p.285). PARATACTIC - a coordinated or juxtaposed clause; ENHANCING - a
    circumstantial satellite (time, cause, purpose, condition, means, concession), finite
    or participial; ELABORATING - a descriptive participial on a noun (the m45 class) or an
    appositive; EMBEDDED - a complement or restrictive relative (a gate, never a site);
    NONE - no clause of its own."""
    rel = (t.deprel or "").split(":")[0]
    if rel in ("ccomp", "csubj", "xcomp") or "relcl" in (t.deprel or ""):
        return "EMBEDDED"
    if rel in ("conj", "parataxis"):
        return "PARATACTIC"
    if rel == "advcl":
        return "ENHANCING"
    if rel in ("acl", "appos"):
        return "ELABORATING"
    return "NONE"


_LEX = None


def _participant(s):
    """D3(a): the subject names a participant - a name, or a noun whose first WordNet sense is a
    person, group, spiritual being or animal (data/lexicon/participant-nouns.json, built by
    build_participant_lexicon.py). A noun the lexicon does not know does not count."""
    global _LEX
    if s.upos == "PROPN":
        return True
    if s.upos != "NOUN":
        return False
    _load_lex()
    return bool(_LEX.get((s.lemma or s.form or "").lower()))


_AMB = None


def _load_lex():
    global _LEX, _AMB
    if _LEX is None:
        p = REPO / "data" / "lexicon" / "participant-nouns.json"
        raw = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
        _LEX, _AMB = raw.get("participant", {}), set(raw.get("ambiguous", []))


def _ambiguous(s):
    """atu-nlp-wiki 7a89b3d, D3(a): a noun with a group sense and an event or state sense ("a
    division among the people", Hel 10:1) is decided by context where it can be, else reviewed.
    The list is the lexicon's "ambiguous" set (build_participant_lexicon.py) [ours]."""
    if s.upos != "NOUN":
        return False
    _load_lex()
    return (s.lemma or s.form or "").lower() in _AMB


def _sig(x, by):
    """D4's same-function signature of an opening word: the word, its relation, and the relation
    of the clause it opens (complement "that" ≠ purpose "that"; sentence "For" ≠ reason "for")."""
    h = by.get(int(x.head)) if x.head else None
    return ((x.form or "").lower(), (x.deprel or "").split(":")[0],
            (h.deprel or "").split(":")[0] if h is not None else "root")


# Verbs of coming or appearing that present a participant after expletive "there" [ours]:
# closed list compiled 2026-12-02 from the corpus parse. Expletive-"there" clauses whose subject
# is a participant noun: come 9 of 33, arise 6 of 16, be 108 of 610 (review); rise, appear,
# enter, stand are added as members of the same class with no participant case in the parse.
# "begin" (37) and "have" (4) wrap a "be" ("there began to be …", "there had been …") and are
# routed like "be" (atu-nlp-wiki 7a89b3d); neither has a participant subject in the parse.
COMING = {"come", "arise", "rise", "appear", "enter", "stand"}


def _of_persons(n, by):
    """The noun takes an "of" complement headed by a participant that is not itself a group/event
    noun ("company of men", "party of Lamanites")."""
    for x in by.values():
        if x.head == n.id and (x.deprel or "").split(":")[0] == "nmod" and _participant(x) and not _ambiguous(x) \
                and any(c.head == x.id and (c.form or "").lower() == "of" for c in by.values()):
            return True
    return False


def presentative(t, by, ks, first_ids):
    """None if the clause has no expletive "there"; else "score" (a verb of coming or appearing
    presents a participant), "review" ("be" with a participant not yet in the sentence - the
    wiki's semantic proposal) or "none" (existence, number or absence: never scores)."""
    if not any((x.deprel or "") == "expl" and (x.form or "").lower() == "there" for x in ks):
        return None
    subj = [x for x in ks if (x.deprel or "").split(":")[0] == "nsubj"]
    if not subj or not _participant(subj[0]) or not d.protagonist_shift(first_ids, t, by):
        return "none"
    # a group/event noun after "there" (atu-nlp-wiki, on 65d1162): "there" is exactly where a group
    # comes onto the scene, so the parse does not default to the event reading. One computable
    # context decides it: an "of" complement headed by a person noun ("a large company of men",
    # "a party of Lamanites") is the group reading, and the noun is taken as a participant. Any
    # other ambiguous noun goes to review ("there arose a division among the people", Hel 10:1).
    if _ambiguous(subj[0]) and not _of_persons(subj[0], by):
        return "review"
    lem = (t.lemma or "").lower()
    if lem in COMING:
        return "score"
    # "be", and "be" under an aspect or tense wrapper ("there began to be …", "there had been …";
    # atu-nlp-wiki 7a89b3d): a participant goes to review
    if lem in ("be", "begin", "have") or any((x.lemma or "").lower() == "be" and (x.deprel or "").split(":")[0] in ("cop", "aux") for x in ks):
        return "review"
    return "none"


def grade(t, by, pos, offsets, lines_before, reg):
    D = dict.fromkeys(DIMS, 0)
    ks = kids(t, by)
    rels = [(x.deprel or "").split(":")[0] for x in ks]
    subj = [x for x in ks if (x.deprel or "").split(":")[0] in ("nsubj", "csubj")]
    expl_it = [x for x in ks if (x.deprel or "") == "expl"]
    rel = (t.deprel or "").split(":")[0]
    finite = not (t.form or "").lower().endswith("ing") and not any(
        (x.form or "").lower() in ("having", "being", "to") for x in ks if (x.deprel or "").startswith(("aux", "mark", "cop")))
    D["D1"] = int(bool(subj or expl_it) or (rel == "conj" and t.upos in ("VERB", "AUX") and finite))
    D["D2"] = int(any(r in ("obj", "iobj", "obl", "ccomp", "xcomp", "advmod", "advcl", "cop", "nmod", "acl") for r in rels))
    first_ids = {i for i, x in by.items() if offsets[id(x)] < pos}
    # D3(a), wiki c5dc643: a switched subject that names a PARTICIPANT (a person, a group or a
    # personified agent); a time or place noun counts only under (b)
    # Expletive "there" (atu-nlp-wiki d097453, D3(a)): the switched subject is never "there"; the
    # noun after it scores only when the clause PRESENTS a participant - a change of cast - with a
    # verb of coming or appearing ("there came many prophets", 1 Ne 1:4). With "be" it goes to
    # review (presentative()); stating existence ("for there is one God", 1 Ne 13:41) never scores.
    pres = presentative(t, by, ks, first_ids)
    # a group/event noun outside a "there" clause: the parse cannot decide which sense, so it
    # does not score and the site goes to review (analyse(); atu-nlp-wiki 7a89b3d)
    a = int(bool(subj) and pres in (None, "score") and d.protagonist_shift(first_ids, t, by)
            and _participant(subj[0]) and not (pres is None and _ambiguous(subj[0])))
    opener = [x for x in ks if offsets[id(x)] >= pos and int(x.id) <= int(t.id)]
    # grounding audit 2026-12-01: a cue word counts only in the job the dimension names - a
    # subordinator / clause adverb, never a preposition ("because of their yielding", "look for
    # that he ought not", "before him") or the expletive "there" ("there never were men")
    CLAUSE_JOB = ("mark", "advmod", "cc")
    ow = {(x.form or "").lower() for x in opener if (x.deprel or "").split(":")[0] in CLAUSE_JOB}
    # D3(b), wiki c5dc643: a FRONTED time or place frame - a point of departure set before the
    # clause's verb ("and in that day they shall …", "then shall ye …"). A clause that is itself a
    # trailing time clause ("…, / until three generations shall have passed away") or a
    # contrastive "while" is not a frame: its subordinator (mark) never scores (b) (grounding
    # audit round 2, 2026-12-01)
    ow_b = {(x.form or "").lower() for x in opener if (x.deprel or "").split(":")[0] == "advmod"}
    b = int(bool(ow_b & TIME) or bool(ow_b & PLACE) or any(
        (x.deprel or "").split(":")[0] == "obl" and (x.form or "").lower() in TIME_NOUNS and int(x.id) < int(t.id) for x in ks))
    aux = {(x.form or "").lower() for x in ks if (x.deprel or "").startswith("aux")}
    c = int(bool(ow & CAUSE) or ("that" in ow and bool(aux & {"may", "might", "mayest", "mightest"})))
    # w107 D3 (c) (a) (wiki 56a1bff; atu-method f7677fe): a causal or purpose marker weighs 0 as a
    # discontinuity until the gold measures it. (c) is still read and kept as D3c, so the
    # calibration can show it fires; it no longer adds to D3.
    D["D3"] = min(3, a + b)
    D["D3c"] = c
    # parallel member - D4, wiki c5dc643: a match needs the same FUNCTION (complement "that" is not
    # purpose "that"; sentence-opening "For" is not reason "for"); two adverbial clauses match only
    # if they are the same kind; a coordinated pair is never its own parallel (m37 (c))
    order = sorted(by.values(), key=lambda z: int(z.id))
    words_after = [x for x in order if offsets[id(x)] >= pos and al(x.form or "")]
    ftok = next((x for x in words_after if (x.form or "").lower() not in ("and", "but", "or")), None)
    fw = (ftok.form or "").lower() if ftok is not None else ""
    starts, acc = set(), 0
    for ln in lines_before:
        starts.add(acc); acc += len(al(ln))
    prev_openers = set()
    for st in starts:
        toks_at = [x for x in order if offsets[id(x)] >= st and al(x.form or "")]
        ot = next((x for x in toks_at if (x.form or "").lower() not in ("and", "but", "or")), None)
        if ot is not None and offsets[id(ot)] < pos:
            prev_openers.add(_sig(ot, by))
    def mark_of(x):
        return next(((c.lemma or c.form or "").lower() for c in kids(x, by) if (c.deprel or "") == "mark"), "")
    sib = any((x.deprel or "").split(":")[0] == rel and x.head == t.head and int(x.id) < int(t.id) and x is not t
              and offsets[id(x)] < pos and (rel != "advcl" or mark_of(x) == mark_of(t))
              for x in by.values()) if rel in ("advcl", "ccomp", "parataxis") else False
    par = int(ftok is not None and _sig(ftok, by) in prev_openers) or int(sib)
    D["D4"] = par
    # D5, wiki c5dc643: the corpus's own marker registry (BoFM: yea, or rather - bofm_generate
    # _MARKER_REGISTRY); even + clause and behold are decided by the clause rules, not here
    w2 = [(x.form or "").lower() for x in words_after[:2]]
    D["D5"] = int(fw in MARKERS or w2 == ["or", "rather"])
    # w107 (D6) (Stan 2026-12-13, wiki decision log): the -1 tail sign is kept only for a conjunct verb that continues
    # the previous verb's subject by zero anaphora; the repeated-pronoun branch is dropped (it scored "and I make it",
    # "therefore I make", "because thou art" alike)
    cont = not subj and rel == "conj"
    D["D6"] = -1 if cont else 0
    return D


def verse_sites(text, sents, lines, licensed_extra=None):
    toks = [t for s in sents for t in s]
    offsets, p = {}, 0
    for t in toks:
        offsets[id(t)] = p; p += len(al(t.form or ""))
    total = p
    cand = set()
    for s in sents:
        by = {int(x.id): x for x in s}
        for t in s:
            rel = (t.deprel or "").split(":")[0]
            if rel not in CLAUSAL or "relcl" in (t.deprel or ""):
                continue
            if rel in ("ccomp", "csubj"):
                earlier = any((x.form or "").lower() == "that" and (x.deprel or "") == "mark" and int(x.id) < int(t.id)
                              and by.get(int(x.head)) is not None and by[int(x.head)].head == t.head for x in s)
                if not earlier:
                    continue                                   # law: first that-complement binds
            ids = subtree_ids(t, by)
            h = by.get(int(t.head)) if t.head else None
            if h is not None and int(t.id) > int(h.id):
                ids = {i for i in ids if i > int(h.id)}
            w = [by[i] for i in sorted(ids) if al(by[i].form or "")]
            if w and 0 < offsets[id(w[0])] < total:
                cand.add(offsets[id(w[0])])
    rb, pos = set(), 0
    for ln in lines[:-1]:
        pos += len(al(ln)); rb.add(pos)
    cand |= rb
    return cand, rb, offsets, total


def decide(D, rules_break, reg_w, licensed):
    if not licensed:
        return rules_break, "outside", False
    if rules_break:
        review = D["D6"] == -1 and D["D2"] + D["D3"] + D["D4"] + D["D5"] == 0
        return True, "5b", review
    score = D["D3"] + D["D4"] * reg_w + D["D5"]
    return score >= 2, "5a", False


REGISTER_V2 = True


def analyse(text, sents, lines, book=None, cv=None):
    cand, rb, offsets, total = verse_sites(text, sents, lines)
    if REGISTER_V2 and book is not None:
        reg, feats = _spans(book).get(cv, ("DOUBT", []))
    else:
        reg, feats = register(sents, lines)
    w = 2 if reg == "HEIGHTENED" else 0
    out = []
    for pos in sorted(cand):
        t, by = clause_at(sents, pos, offsets)
        if t is None:
            continue
        before, acc = [], 0
        for ln in lines:
            if acc + len(al(ln)) <= pos:
                before.append(ln); acc += len(al(ln))
            else:
                break
        D = grade(t, by, pos, offsets, before, reg)
        licensed = (D["D1"] == 1 or D["D5"] == 1) and D["D2"] == 1
        brk, layer, review = decide(D, pos in rb, w, licensed)
        first_ids = {i for i, x in by.items() if offsets[id(x)] < pos}
        ks0 = kids(t, by)
        pres = presentative(t, by, ks0, first_ids)
        subj0 = [x for x in ks0 if (x.deprel or "").split(":")[0] in ("nsubj", "csubj")]
        pres_review = pres == "review" or (pres is None and bool(subj0) and _ambiguous(subj0[0])
                                           and d.protagonist_shift(first_ids, t, by))
        out.append({"pos": pos, "D": D, "cat": clause_category(t, by), "w": w,
                    "rules": pos in rb, "matrix": brk, "layer": layer,
                    "review": review or pres_review or (layer == "5a" and reg == "DOUBT" and D["D4"]), "reg": reg})
    return out, reg, feats


def breaks(lines):
    out, pos = set(), 0
    for ln in lines[:-1]:
        pos += len(al(ln)); out.add(pos)
    return out


def calibrate():
    """m23: a known break-worthy join-default site must split, a known tail must not."""
    with contextlib.redirect_stderr(io.StringIO()):
        sents = g.parse_book("mosiah")[(17, 5)]
        text = g.read_v0("mosiah")[(17, 5)]
        lines = g.verse_atu_lines(text, sents)
    res, reg, _ = analyse(text, sents, lines)
    assert any(r["matrix"] for r in res), "calibration: Mosiah 17:5 has no break at all"
    # w107 D3 (c) (a): the cue is still read (D3c fires at 1 Ne 1:16 "for he hath written", so the
    # zero is not blind) and adds nothing to D3 there
    with contextlib.redirect_stderr(io.StringIO()):
        sents = g.parse_book("1nephi")[(1, 16)]
        text = g.read_v0("1nephi")[(1, 16)]
        lines = g.verse_atu_lines(text, sents)
    at = al(text).index(al("for he hath written"))
    hit = [r for r in analyse(text, sents, lines, "1nephi", (1, 16))[0] if r["pos"] == at]
    assert hit and hit[0]["D"]["D3c"] == 1 and hit[0]["D"]["D3"] == 0, \
        f"calibration: 1 Ne 1:16 'for he hath written' D3c/D3 = {hit and hit[0]['D']}, expected 1/0"
    # w107 (D6): a zero-anaphora conjunct keeps -1 (1 Ne 1:6 "and dwelt upon a rock"); a repeated-pronoun conjunct
    # scores 0 (1 Ne 1:3 "and I make it according to my knowledge")
    for cv, phrase, want in (((1, 6), "and dwelt upon a rock", -1), ((1, 3), "and I make it according to my knowledge", 0)):
        with contextlib.redirect_stderr(io.StringIO()):
            sents = g.parse_book("1nephi")[cv]
            text = g.read_v0("1nephi")[cv]
            lines = g.verse_atu_lines(text, sents)
        at = al(text).index(al(phrase))
        hit = [r for r in analyse(text, sents, lines, "1nephi", cv)[0] if r["pos"] == at]
        assert hit and hit[0]["D"]["D6"] == want, \
            f"calibration: w107 (D6) 1 Ne {cv[0]}:{cv[1]} '{phrase}' D6 = {hit and hit[0]['D']}, expected {want}"
    # expletive "there" (atu-nlp-wiki d097453): presenting a participant scores, stating existence
    # never does, and a participant with "be" goes to review
    for book, cv, noun, want in (("1nephi", (1, 4), "prophets", ("score",)),
                                 ("1nephi", (13, 41), "god", ("review", "none")),
                                 ("alma", (1, 21), "man", ("score",)),
                                 ("helaman", (10, 1), "division", ("review",))):   # group or event: the reviewer's call
        with contextlib.redirect_stderr(io.StringIO()):
            ss = g.parse_book(book)[cv]
        got = None
        for s in ss:
            by = {int(x.id): x for x in s}
            for x in s:
                if (x.form or "").lower() == "there" and (x.deprel or "") == "expl" and x.head and int(x.head) in by:
                    t = by[int(x.head)]
                    ks = kids(t, by)
                    if any((k.form or "").lower() == noun for k in ks):
                        got = presentative(t, by, ks, {i for i in by if i < int(x.id)})
        assert got in want, f"calibration: {book} {cv[0]}:{cv[1]} expletive there -> {got}, expected {want}"
    # the group reading of a group/event noun: an "of" complement headed by a person noun
    for book, cv, noun, want in (("alma", (63, 4), "company", True),        # "a large company of men"
                                 ("helaman", (10, 1), "division", False)):  # "a division among the people"
        with contextlib.redirect_stderr(io.StringIO()):
            ss = g.parse_book(book)[cv]
        got = any(_of_persons(x, {int(y.id): y for y in s}) for s in ss for x in s if (x.form or "").lower() == noun)
        assert got == want, f"calibration: {book} {cv[0]}:{cv[1]} '{noun}' of-persons -> {got}, expected {want}"


def run_gold(out):
    gold = json.loads(GOLD.read_text(encoding="utf-8"))
    # conditions: the full matrix; 5a alone (5b = the rules); the wiki's 5b tail-join alone (both
    # tail signs, nothing positive beyond D1 - D7 is not computable, so it can never fire); and
    # the forbidden ONE-sign tail-join (D6 alone, no D3-D5), recorded so its cost is known (m27)
    tot = {"rules": [0, 0, 0], "matrix": [0, 0, 0], "5a-only": [0, 0, 0],
           "5b-tailjoin (wiki)": [0, 0, 0], "5b-one-sign-join (m27-forbidden)": [0, 0, 0]}
    dim_on = Counter(); n_sites = 0; n_review = 0; layers = Counter(); moved = []
    regs = Counter()
    for it in sorted(gold, key=lambda x: x["ref"]):
        ref, gl = it["ref"], it["gold_lines"]
        book, cv = ref.rsplit(" ", 1); c, v = map(int, cv.split(":"))
        with contextlib.redirect_stderr(io.StringIO()):
            text, sents = g.read_v0(book)[(c, v)], g.parse_book(book)[(c, v)]
            rl = g.verse_atu_lines(text, sents)
        res, reg, feats = analyse(text, sents, rl, book, (c, v))
        regs[reg] += 1
        G, R = breaks(gl), breaks(rl)
        M = set(R)
        A5, TJ, OS = set(R), set(R), set(R)
        for r in res:
            n_sites += 1; layers[r["layer"]] += 1; n_review += r["review"]
            for k in DIMS:
                if r["D"][k]:
                    dim_on[k] += 1
            if r["matrix"]:
                M.add(r["pos"])
            else:
                M.discard(r["pos"])
            if r["layer"] == "5a" and r["matrix"]:
                A5.add(r["pos"])
            D_ = r["D"]
            if r["layer"] == "5b" and D_["D6"] == -1 and D_["D2"] + D_["D3"] + D_["D4"] + D_["D5"] == 0:
                TJ.discard(r["pos"])        # needs D7 too - never graded, so this stays empty
            if r["layer"] == "5b" and D_["D6"] == -1 and D_["D3"] + D_["D4"] + D_["D5"] == 0:
                OS.discard(r["pos"])
        for name, S in (("rules", R), ("matrix", M), ("5a-only", A5), ("5b-tailjoin (wiki)", R & TJ),
                        ("5b-one-sign-join (m27-forbidden)", OS)):
            tot[name][0] += len(S & G); tot[name][1] += len(S - G); tot[name][2] += len(G - S)
        if M != R:
            moved.append((ref, reg, len((M - R) & G), len((M - R) - G)))
    f = lambda tp, fp, fn: 2 * tp / (2 * tp + fp + fn) if tp else 0.0
    rep = ["# Boundary matrix on the gold (re-marked 2026-12-01, c607bc9)", "",
           f"Sites graded: {n_sites} · layer 5a {layers['5a']}, 5b {layers['5b']}, outside the matrix {layers['outside']} · review {n_review} ({n_review / max(1, n_sites):.0%})",
           f"Register of the 177 gold verses: " + ", ".join(f"{k} {n}" for k, n in regs.items()), ""]
    for name in tot:
        tp, fp, fn = tot[name]
        rep.append(f"- **{name}**: F1 {f(tp, fp, fn):.3f}; over-split {fp}, over-merge {fn}")
    rep += ["", "Dimension fires (share of sites): " + ", ".join(f"{k} {dim_on[k] / max(1, n_sites):.0%}" for k in DIMS), "",
            f"Gold verses the matrix moves: {len(moved)}", ""]
    rep += [f"- {r} [{reg}]: new breaks {a} matching gold, {b} not" for r, reg, a, b in moved]
    text = "\n".join(rep) + "\n"
    if out:
        Path(out).write_text(text, encoding="utf-8")
    print(text)


def run_audit(out):
    groups = defaultdict(lambda: [0, 0, []])
    flags = Counter()
    n = 0
    for b in g.BOOKFILE:
        with contextlib.redirect_stderr(io.StringIO()):
            v0, parsed = g.read_v0(b), g.parse_book(b)
            live = g.generate(b)
        cur, lv = None, defaultdict(list)
        for ln in live:
            if ln.count(":") == 1 and ln.replace(":", "").isdigit():
                cur = ln
            elif cur and ln.strip():
                lv[cur].append(ln)
        for ref, lines in lv.items():
            c, v = map(int, ref.split(":"))
            if (c, v) not in parsed or al(" ".join(lines)) != al(v0.get((c, v), "")):
                continue
            for ln in lines:
                nw = len(ln.split())
                for ceil in (15, 20, 25):
                    if nw > ceil:
                        flags[ceil] += 1
            res, reg, _ = analyse(v0[(c, v)], parsed[(c, v)], lines, b, (c, v))
            for r in res:
                if r["layer"] == "outside":
                    continue
                # the layer (5a/5b) is set BY the rules' decision, so it must not be in the
                # key - grouping on it makes every group one-sided by construction
                key = (r["cat"],) + tuple(r["D"][k] for k in DIMS) + (reg,)
                grp = groups[key]
                grp[0 if r["rules"] else 1] += 1
                if len(grp[2]) < 6:
                    grp[2].append(f"{b} {ref}")
                n += 1
    assert any(v[0] for v in groups.values()) and any(v[1] for v in groups.values()),         "calibration: the audit saw only one kind of decision - refusing to report"
    mixed = {k: v for k, v in groups.items() if v[0] and v[1]}
    incons = sum(min(v[0], v[1]) for v in mixed.values())
    rep = ["# Self-consistency audit — the live edition graded with the boundary matrix", "",
           f"Decided sites graded: {n}; distinct score vectors: {len(groups)}; vectors decided BOTH ways: {len(mixed)}; "
           f"sites on the minority side of a mixed vector: {incons} ({incons / max(1, n):.1%}).",
           f"Long-line flags (lines over the ceiling, counted, never a break): >15 words {flags[15]}, >20 {flags[20]}, >25 {flags[25]}.", "",
           "| clause kind (w26) | D1 D2 D3 D4 D5 D6 | register | broken | joined | examples |", "|---|---|---|---:|---:|---|"]
    for k, v in sorted(mixed.items(), key=lambda kv: -min(kv[1][0], kv[1][1]))[:40]:
        rep.append(f"| {k[0]} | {' '.join(str(x) for x in k[1:7])} | {k[7]} | {v[0]} | {v[1]} | {'; '.join(v[2][:4])} |")
    text = "\n".join(rep) + "\n"
    if out:
        Path(out).write_text(text, encoding="utf-8")
    print(text)


def run_w26(out):
    """w26: at 5a sites, fit per-category D1 weights and theta on the tune half, score the
    held-out half. (a) graded D1 alone; (b) D6 alone; (c) both. Length is never a term (w21)."""
    import itertools
    gold = sorted(json.loads(GOLD.read_text(encoding="utf-8")), key=lambda x: x["ref"])
    verses = []
    for it in gold:
        book, cv = it["ref"].rsplit(" ", 1); c, v = map(int, cv.split(":"))
        with contextlib.redirect_stderr(io.StringIO()):
            text, sents = g.read_v0(book)[(c, v)], g.parse_book(book)[(c, v)]
            rl = g.verse_atu_lines(text, sents)
        res, reg, _ = analyse(text, sents, rl, book, (c, v))
        verses.append((it["ref"], breaks(it["gold_lines"]), breaks(rl), res, len(al(text))))
    tune, test = verses[0::2], verses[1::2]
    CATS = ("PARATACTIC", "ENHANCING", "ELABORATING")
    import hashlib, random
    gold_ver = hashlib.sha256(GOLD.read_bytes()).hexdigest()[:12]

    def hyp(v, W, use_d6, theta, use_cat):
        _, G, R, res, _n = v
        M = set(R)
        if W is None:
            return M                                  # the rules alone
        for r in res:
            if r["layer"] != "5a":
                continue
            D = r["D"]
            sc = D["D3"] + D["D4"] * r["w"] + D["D5"]
            if use_d6:
                sc += D["D6"]
            if use_cat:
                sc += W.get(r["cat"], 0)
            (M.add if sc >= theta else M.discard)(r["pos"])
        return M

    def counts(vs, cfg):
        out = []
        for v in vs:
            M, G = hyp(v, *cfg), v[1]
            out.append((len(M & G), len(M - G), len(G - M)))
        return out

    def f1_of(cs):
        tp, fp, fn = (sum(c[i] for c in cs) for i in range(3))
        return (2 * tp / (2 * tp + fp + fn) if tp else 0.0), fp, fn

    def f1(vs, W, use_d6, theta, use_cat):
        return f1_of(counts(vs, (W, use_d6, theta, use_cat)))

    def windowdiff(vs, cfg):
        """Pevzner & Hearst 2002, over each verse's letters; k = half the mean gold segment
        length (pooled), errors summed over all windows of all verses."""
        segs = [v[4] / (len(v[1]) + 1) for v in vs]
        k = max(1, round(sum(segs) / len(segs) / 2))
        err = tot = 0
        for v in vs:
            M, G, n = hyp(v, *cfg), v[1], v[4]
            for i in range(0, max(0, n - k)):
                gb = sum(1 for b in G if i < b <= i + k)
                hb = sum(1 for b in M if i < b <= i + k)
                err += gb != hb; tot += 1
        return err / tot if tot else 0.0

    rows, cfgs = [], {}
    cfgs["rules alone"] = (None, False, 99, False)
    rows.append(("rules alone", "-", f1(test, *cfgs["rules alone"])))
    for name, use_cat, use_d6 in (("matrix 5a as drafted (theta fit)", False, False),
                                  ("(a) graded D1", True, False), ("(b) D6 in 5a", False, True),
                                  ("(c) graded D1 + D6", True, True)):
        grid = [dict(zip(CATS, ws)) for ws in itertools.product((-1, 0, 1, 2), repeat=3)] if use_cat else [{}]
        best = max(((W, th) for W in grid for th in range(-1, 6)),
                   key=lambda wt: (f1(tune, wt[0], use_d6, wt[1], use_cat)[0], -wt[1]))
        cfgs[name] = (best[0], use_d6, best[1], use_cat)
        rows.append((name, f"W={best[0]} theta={best[1]}", f1(test, *cfgs[name])))
    # bootstrap the held-out verses: 95% interval for F1(graded D1) - F1(rules)
    rnd = random.Random(20261201)
    ca, cr = counts(test, cfgs["(a) graded D1"]), counts(test, cfgs["rules alone"])
    diffs = []
    for _ in range(2000):
        idx = [rnd.randrange(len(test)) for _ in test]
        diffs.append(f1_of([ca[i] for i in idx])[0] - f1_of([cr[i] for i in idx])[0])
    diffs.sort()
    lo, hi = diffs[int(0.025 * len(diffs))], diffs[int(0.975 * len(diffs)) - 1]
    share = sum(1 for x in diffs if x > 0) / len(diffs)
    rep = ["# w26 — graded clause kind and continuity at join-default sites (held-out half)", "",
           f"**Agreement with Stan's marks, gold version {gold_ver}** (sha256 of the yardstick file, "
           "as re-marked 2026-12-01) — not accuracy (w27). Tune = even refs, test = odd refs (88 "
           "verses); length is no term (w21).", "",
           "| condition | fitted on the tune half | held-out F1 | WindowDiff (lower is better) | over-split | over-merge |",
           "|---|---|---:|---:|---:|---:|"]
    rep += [f"| {n} | {fit} | {r[0]:.3f} | {windowdiff(test, cfgs[n]):.3f} | {r[1]} | {r[2]} |" for n, fit, r in rows]
    rep += ["", f"Bootstrap (2,000 resamples of the 88 held-out verses, seed 20261201): F1(graded D1) − "
            f"F1(rules) = {rows[2][2][0] - rows[0][2][0]:+.3f}, 95% interval **[{lo:+.3f}, {hi:+.3f}]**; "
            f"the difference is positive in {share:.0%} of resamples."]
    text = "\n".join(rep) + "\n"
    if out:
        Path(out).write_text(text, encoding="utf-8")
    print(text)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print(RETIRED_GOLD_NOTE, file=sys.stderr)
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=("gold", "audit", "w26"))
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    calibrate()
    {"gold": run_gold, "audit": run_audit, "w26": run_w26}[a.mode](a.out)


if __name__ == "__main__":
    main()
