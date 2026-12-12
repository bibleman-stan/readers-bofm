"""One structural span check for a clause the parse calls a relative (or any clause a question is asked about), with no gold.

Shared by the C5/C6a Book of Mormon driver and the relative-word tagger: neither keeps its own copy. Tree only: no punctuation test, no
word list (a relativizer is recognised by the position and UPOS the caller gives, never by its form). Returns a VALUE, never a bare flag:

  no-structural-fault-found   (never "verified": the check cannot see an end that is too early, or a wrong-but-valid noun)
  span-flagged:no_relcl       a relative call whose marked word is not inside the clause head's subtree
  span-flagged:wrong_head     a relative call whose governor (read through its conj chain) is not a nominal (a conjunct is itself a nominal or not), is the root, or follows the clause
  span-flagged:far-attachment the nominal governor lies more than FAR tokens before the clause, outside its own subtree
  span-flagged:dangling-edge  a non-punctuation token inside the clause's span hull is attached outside it (a parenthetical, or a gap
                              not made by a matrix dependent), the clause head itself excepted
  extraposed                  governor and clause parted by 1..FAR tokens outside the governor's subtree, none a nominal head (asked, own value)
  intervening-nominal         the same, but a nominal head lies between (counted, not flagged: "a man saw the king who ...")
  free-or-fused               a NON-relative call whose clause head bears an argument relation and whose relativizer is its argument
  sentential                  clause head deprel in {advcl, parataxis} on a verb / clause-head governor (a which-clause on a clause)
  rel-adverb                  the relativizer is an adverb (where, whence ...): a counted lane, not asked in the first run
  unchecked                   token ids are not 1..n, or a given id is not in the sentence

Rows: a list of dicts {"id", "head", "deprel", "upos"} (id 1..n, head 0 = root). rows_from_toks() adapts the parse's Tok objects.
Calibrated on import by calibrate(): planted must-find and must-not cases, each with its attachment written out, and a mutation check
per test (switch one test off: a planted case must change). A failure raises, so a build that imports this refuses to report.
"""
NOMINAL = {"NOUN", "PROPN", "PRON", "NUM"}
NOMINAL_RELS = {"nsubj", "nsubj:pass", "obj", "iobj", "obl", "nmod", "appos", "conj"}
CLAUSE_RELS = {"acl:relcl", "acl", "ccomp", "csubj", "csubj:pass", "advcl", "parataxis", "xcomp", "root", "dep"}
RELATIVE_RELS = {"acl:relcl", "acl"}
ARG_RELS = {"nsubj", "nsubj:pass", "obj", "obl", "dislocated", "csubj", "csubj:pass"}
PAREN_RELS = {"parataxis", "discourse", "vocative", "appos"}
REL_UPOS = {"PRON", "DET", "ADV", "SCONJ"}
FAR = 6
_OFF = set()          # mutation checks only


def rows_from_toks(toks):
    return [{"id": int(t.id), "head": int(t.head or 0), "deprel": t.deprel or "", "upos": t.upos or ""} for t in toks]


def _subtree(kids, h):
    out, st = set(), [h]
    while st:
        x = st.pop()
        if x in out:
            continue
        out.add(x)
        st.extend(kids.get(x, ()))
    return out


def _is_nominal_head(R, g):
    r = R[g]
    return r["upos"] in NOMINAL or (r["upos"] in ("DET", "ADJ") and r["deprel"] in NOMINAL_RELS)


def clause_span_check(S, clause_head, rel_index):
    n = len(S)
    if [r["id"] for r in S] != list(range(1, n + 1)) or not (1 <= clause_head <= n and 1 <= rel_index <= n):
        return "unchecked"
    R = {r["id"]: r for r in S}
    kids = {}
    for r in S:
        kids.setdefault(r["head"], []).append(r["id"])
    ch, rel = R[clause_head], R[rel_index]
    sub = _subtree(kids, clause_head)
    lo, hi = min(sub), max(sub)
    gov = ch["head"]
    is_relative = ch["deprel"] in RELATIVE_RELS

    if "rel_adverb" not in _OFF and rel["upos"] == "ADV":
        return "rel-adverb"

    def dangling():
        if "dangling_edge" in _OFF:
            return False
        gap = {k for k in range(lo, hi + 1) if k not in sub and R[k]["upos"] != "PUNCT"}
        for k in gap:
            top = k
            while R[top]["head"] in gap:
                top = R[top]["head"]
            # a matrix dependent that stands inside the hull (discontinuous span) is not a fault; a parenthetical is
            anc, a = set(), gov
            while a:
                anc.add(a)
                a = R[a]["head"] if a in R else 0
            if not (R[top]["head"] in anc and R[top]["deprel"] not in PAREN_RELS):
                return True
        return False

    if not is_relative:
        if "sentential" not in _OFF and ch["deprel"] in ("advcl", "parataxis") and gov and \
                (R[gov]["upos"] in ("VERB", "AUX") or R[gov]["deprel"] in CLAUSE_RELS):
            return "sentential"
        if "free_or_fused" not in _OFF and ch["deprel"] in ARG_RELS and rel["upos"] in REL_UPOS and rel["upos"] != "SCONJ" \
                and rel_index in sub and (R[rel_index]["head"] == clause_head):
            return "free-or-fused"
        return "span-flagged:dangling-edge" if dangling() else "no-structural-fault-found"

    # a relative call
    if "no_relcl" not in _OFF and rel_index not in sub:
        return "span-flagged:no_relcl"
    gsub = _subtree(kids, gov)
    if "wrong_head" not in _OFF and (not gov or not _is_nominal_head(R, gov) or gov > lo):
        # a coordinated antecedent: the clause may hang on a conjunct; the conjunct itself must be nominal
        return "span-flagged:wrong_head"
    between = [k for k in range(gov + 1, lo) if k not in gsub]
    if between:
        if "far_attachment" not in _OFF and len(between) > FAR:
            return "span-flagged:far-attachment"
        if "intervening_nominal" not in _OFF and any(_is_nominal_head(R, k) for k in between):
            return "intervening-nominal"
        if "extraposed" not in _OFF:
            return "extraposed"
    return "span-flagged:dangling-edge" if dangling() else "no-structural-fault-found"


# ---------------------------------------------------------------- planted cases (hand-built rows; no verse, no wording from the corpus)
def _rows(spec):
    return [{"id": i, "head": h, "deprel": d, "upos": u} for i, (_f, u, h, d) in enumerate(spec, 1)]


OK, WH, NR, FAR_, EXT, INT_, FF, SENT, REL_ADV, UNCH, DANG = (
    "no-structural-fault-found", "span-flagged:wrong_head", "span-flagged:no_relcl", "span-flagged:far-attachment", "extraposed",
    "intervening-nominal", "free-or-fused", "sentential", "rel-adverb", "unchecked", "span-flagged:dangling-edge")

# (name, tokens [(form, upos, head, deprel)], clause_head id, relativizer id, expected, test the mutation check switches off)
PLANTS = [
    ("clean relative: the man who came",
     [("the", "DET", 2, "det"), ("man", "NOUN", 0, "root"), ("who", "PRON", 4, "nsubj"), ("came", "VERB", 2, "acl:relcl")], 4, 3, OK, None),
    ("stranded preposition: the man whom I spoke to",
     [("the", "DET", 2, "det"), ("man", "NOUN", 0, "root"), ("whom", "PRON", 5, "obl"), ("I", "PRON", 5, "nsubj"),
      ("spoke", "VERB", 2, "acl:relcl"), ("to", "ADP", 3, "case")], 5, 3, OK, None),
    ("pied-piped preposition: the land in which they dwelt",
     [("the", "DET", 2, "det"), ("land", "NOUN", 0, "root"), ("in", "ADP", 4, "case"), ("which", "PRON", 6, "obl"),
      ("they", "PRON", 6, "nsubj"), ("dwelt", "VERB", 2, "acl:relcl")], 6, 4, OK, None),
    ("possessive whose: a man whose son died",
     [("a", "DET", 2, "det"), ("man", "NOUN", 0, "root"), ("whose", "PRON", 4, "nmod:poss"), ("son", "NOUN", 5, "nsubj"),
      ("died", "VERB", 2, "acl:relcl")], 5, 3, OK, None),
    ("nested relative: the man who knew the king who ruled (outer clause)",
     [("the", "DET", 2, "det"), ("man", "NOUN", 0, "root"), ("who", "PRON", 4, "nsubj"), ("knew", "VERB", 2, "acl:relcl"),
      ("the", "DET", 6, "det"), ("king", "NOUN", 4, "obj"), ("who", "PRON", 8, "nsubj"), ("ruled", "VERB", 6, "acl:relcl")], 4, 3, OK, None),
    ("nested relative (inner clause)",
     [("the", "DET", 2, "det"), ("man", "NOUN", 0, "root"), ("who", "PRON", 4, "nsubj"), ("knew", "VERB", 2, "acl:relcl"),
      ("the", "DET", 6, "det"), ("king", "NOUN", 4, "obj"), ("who", "PRON", 8, "nsubj"), ("ruled", "VERB", 6, "acl:relcl")], 8, 7, OK, None),
    ("coordinated relatives: the men who came and who went",
     [("the", "DET", 2, "det"), ("men", "NOUN", 0, "root"), ("who", "PRON", 4, "nsubj"), ("came", "VERB", 2, "acl:relcl"),
      ("and", "CCONJ", 7, "cc"), ("who", "PRON", 7, "nsubj"), ("went", "VERB", 4, "conj")], 4, 3, OK, None),
    ("coordinated antecedent, clause on the second conjunct",
     [("the", "DET", 2, "det"), ("king", "NOUN", 0, "root"), ("and", "CCONJ", 5, "cc"), ("the", "DET", 5, "det"),
      ("priest", "NOUN", 2, "conj"), ("who", "PRON", 7, "nsubj"), ("came", "VERB", 5, "acl:relcl")], 7, 6, OK, None),
    ("coordinated antecedent, clause on the first conjunct",
     [("the", "DET", 2, "det"), ("king", "NOUN", 0, "root"), ("and", "CCONJ", 5, "cc"), ("the", "DET", 5, "det"),
      ("priest", "NOUN", 2, "conj"), ("who", "PRON", 7, "nsubj"), ("came", "VERB", 2, "acl:relcl")], 7, 6, OK, None),
    ("DET antecedent: he did that which he knew",
     [("he", "PRON", 2, "nsubj"), ("did", "VERB", 0, "root"), ("that", "DET", 2, "obj"), ("which", "PRON", 6, "obj"),
      ("he", "PRON", 6, "nsubj"), ("knew", "VERB", 3, "acl:relcl")], 6, 4, OK, "wrong_head"),
    ("DET antecedent: those who came died",
     [("those", "DET", 4, "nsubj"), ("who", "PRON", 3, "nsubj"), ("came", "VERB", 1, "acl:relcl"), ("died", "VERB", 0, "root")], 3, 2, OK, None),
    ("ADJ antecedent: the righteous who came rejoiced",
     [("the", "DET", 2, "det"), ("righteous", "ADJ", 5, "nsubj"), ("who", "PRON", 4, "nsubj"), ("came", "VERB", 2, "acl:relcl"),
      ("rejoiced", "VERB", 0, "root")], 4, 3, OK, None),
    ("pronoun antecedent: he who came saw",
     [("he", "PRON", 4, "nsubj"), ("who", "PRON", 3, "nsubj"), ("came", "VERB", 1, "acl:relcl"), ("saw", "VERB", 0, "root")], 3, 2, OK, None),
    ("long-distance extraction: the thing which I know that he did",
     [("the", "DET", 2, "det"), ("thing", "NOUN", 0, "root"), ("which", "PRON", 8, "obj"), ("I", "PRON", 5, "nsubj"),
      ("know", "VERB", 2, "acl:relcl"), ("that", "SCONJ", 8, "mark"), ("he", "PRON", 8, "nsubj"), ("did", "VERB", 5, "ccomp")], 5, 3, OK, None),
    ("discontinuous span: a matrix adverb inside the hull (the man who then came saw it)",
     [("the", "DET", 2, "det"), ("man", "NOUN", 6, "nsubj"), ("who", "PRON", 5, "nsubj"), ("then", "ADV", 6, "advmod"),
      ("came", "VERB", 2, "acl:relcl"), ("saw", "VERB", 0, "root"), ("it", "PRON", 6, "obj")], 5, 3, OK, "dangling_edge"),
    ("parenthetical INSIDE the span: the man who, I think, came",
     [("the", "DET", 2, "det"), ("man", "NOUN", 0, "root"), ("who", "PRON", 6, "nsubj"), ("I", "PRON", 5, "nsubj"),
      ("think", "VERB", 6, "parataxis"), ("came", "VERB", 2, "acl:relcl")], 6, 3, OK, None),
    ("parenthetical attached OUTSIDE the span (must-find): the man who, I think, came",
     [("the", "DET", 2, "det"), ("man", "NOUN", 0, "root"), ("who", "PRON", 6, "nsubj"), ("I", "PRON", 5, "nsubj"),
      ("think", "VERB", 2, "parataxis"), ("came", "VERB", 2, "acl:relcl")], 6, 3, DANG, "dangling_edge"),
    ("extraposed relative: a man came who was good",
     [("a", "DET", 2, "det"), ("man", "NOUN", 3, "nsubj"), ("came", "VERB", 0, "root"), ("who", "PRON", 6, "nsubj"),
      ("was", "AUX", 6, "cop"), ("good", "ADJ", 2, "acl:relcl")], 6, 4, EXT, "extraposed"),
    ("extraposed-misattachment antecedent: a man saw the king who came (clause on 'man', king intervenes)",
     [("a", "DET", 2, "det"), ("man", "NOUN", 3, "nsubj"), ("saw", "VERB", 0, "root"), ("the", "DET", 5, "det"),
      ("king", "NOUN", 3, "obj"), ("who", "PRON", 7, "nsubj"), ("came", "VERB", 2, "acl:relcl")], 7, 6, INT_, "intervening_nominal"),
    ("far attachment (must-find): clause 8 tokens after its noun",
     [("a", "DET", 2, "det"), ("man", "NOUN", 3, "nsubj"), ("came", "VERB", 0, "root"), ("and", "CCONJ", 5, "cc"), ("went", "VERB", 3, "conj"),
      ("and", "CCONJ", 7, "cc"), ("came", "VERB", 3, "conj"), ("again", "ADV", 7, "advmod"), ("and", "CCONJ", 10, "cc"),
      ("went", "VERB", 3, "conj"), ("who", "PRON", 13, "nsubj"), ("was", "AUX", 13, "cop"), ("good", "ADJ", 2, "acl:relcl")], 13, 11, FAR_, "far_attachment"),
    ("governor is a verb (must-find): he said who came",
     [("he", "PRON", 2, "nsubj"), ("said", "VERB", 0, "root"), ("who", "PRON", 4, "nsubj"), ("came", "VERB", 2, "acl:relcl")], 4, 3, WH, "wrong_head"),
    ("clause precedes its governor (must-find): who came the man",
     [("who", "PRON", 2, "nsubj"), ("came", "VERB", 4, "acl:relcl"), ("the", "DET", 4, "det"), ("man", "NOUN", 0, "root")], 2, 1, WH, "wrong_head"),
    ("marked word outside the clause (must-find)",
     [("the", "DET", 2, "det"), ("king", "NOUN", 0, "root"), ("who", "PRON", 4, "nsubj"), ("came", "VERB", 2, "acl:relcl")], 4, 1, NR, "no_relcl"),
    ("an acl:relcl hung on a verb stays flagged: he came which pleased me",
     [("he", "PRON", 2, "nsubj"), ("came", "VERB", 0, "root"), ("which", "PRON", 4, "nsubj"), ("pleased", "VERB", 2, "acl:relcl"),
      ("me", "PRON", 4, "obj")], 4, 3, WH, "wrong_head"),
    ("sentential relative on a verb: he came, which pleased me (advcl)",
     [("he", "PRON", 2, "nsubj"), ("came", "VERB", 0, "root"), ("which", "PRON", 4, "nsubj"), ("pleased", "VERB", 2, "advcl"),
      ("me", "PRON", 4, "obj")], 4, 3, SENT, "sentential"),
    ("free relative as subject clause: whoso believeth shall live",
     [("whoso", "PRON", 2, "nsubj"), ("believeth", "VERB", 4, "csubj"), ("shall", "AUX", 4, "aux"), ("live", "VERB", 0, "root")], 2, 1, FF, "free_or_fused"),
    ("fused relative as object clause: he took what he saw",
     [("he", "PRON", 2, "nsubj"), ("took", "VERB", 0, "root"), ("what", "PRON", 5, "obj"), ("he", "PRON", 5, "nsubj"),
      ("saw", "VERB", 2, "obj")], 5, 3, FF, "free_or_fused"),
    ("that-complement is NOT free-or-fused: he said that he came",
     [("he", "PRON", 2, "nsubj"), ("said", "VERB", 0, "root"), ("that", "SCONJ", 5, "mark"), ("he", "PRON", 5, "nsubj"),
      ("came", "VERB", 2, "ccomp")], 5, 3, OK, None),
    ("where-relative: the land where they dwelt",
     [("the", "DET", 2, "det"), ("land", "NOUN", 0, "root"), ("where", "ADV", 5, "advmod"), ("they", "PRON", 5, "nsubj"),
      ("dwelt", "VERB", 2, "acl:relcl")], 5, 3, REL_ADV, "rel_adverb"),
    ("ids not contiguous",
     [("the", "DET", 2, "det"), ("man", "NOUN", 0, "root")], 2, 1, UNCH, None),
]


def calibrate():
    bad = []
    for name, spec, ch, rel, want, _t in PLANTS:
        S = _rows(spec)
        if name == "ids not contiguous":
            S[1]["id"] = 4
        got = clause_span_check(S, ch, rel)
        if got != want:
            bad.append(f"{name}: wanted {want}, got {got}")
    assert not bad, "clause_span calibration (plants): " + " | ".join(bad)
    # mutation check: switching a test off must change the plant that depends on it
    for t in sorted({p[5] for p in PLANTS if p[5]}):
        _OFF.add(t)
        try:
            changed = [p[0] for p in PLANTS if p[5] == t and clause_span_check(_rows(p[1]), p[2], p[3]) != p[4]]
        finally:
            _OFF.discard(t)
        assert changed, f"clause_span calibration (mutation): switching off {t} changed no plant, so the plants do not test it"
    return len(PLANTS)


NPLANTS = calibrate()
