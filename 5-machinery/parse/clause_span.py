"""One structural span check for a clause the parse labels, with no gold.

Shared by the C5/C6a Book of Mormon driver and the relative-word tagger: neither keeps its own copy. Tree only: no punctuation test of any kind
(a PUNCT token is an ordinary token here), no word list (a relativizer is the token the caller names, never recognised by its form).
Returns a VALUE, never a bare flag:

  no-structural-fault-found        (never "verified": it cannot see an end that is too early, or a wrong-but-valid noun)
  span-flagged:no_relcl            a relative call whose marked word is not inside the clause head's subtree
  span-flagged:wrong_head          a relative call whose governor is the root, is not a nominal, or follows the clause
  span-flagged:far-attachment      the governor lies more than FAR tokens before the clause, outside its own subtree
  span-flagged:dangling-edge       a token inside the clause's span hull (the subtree hull) is attached outside it as a parenthetical
                                   (parataxis, appos) or to something that is not an ancestor of the governor; the clause head itself is excepted
  extraposed                       governor and clause parted by 1..FAR tokens outside the governor's subtree, none a nominal head
  intervening-nominal              the same, but a nominal head lies between ("a man saw the king who ...")
  free-or-fused                    a NON-relative call whose clause head bears an argument relation and whose relativizer (a PRON) is its child
  sentential                       clause head deprel in SENT_RELS on a verb / auxiliary / clause-head governor
  rel-adverb                       the relativizer is an adverb (where, whence ...): a counted lane, not asked in the first run
  unchecked:input-type / :ids / :id-range / :cycle / :relativizer-is-governor / :relativizer-is-clause-head / :no-relativizer
                                   the sentence or the call cannot be checked, with the reason; no input makes the function raise

Order matters in two places. far-attachment is tested BEFORE intervening-nominal on purpose: a long gap nearly always holds a nominal, so the
other order would hide every far-attachment fault; intervening-nominal exists only to keep a near genitive-like construction ("the king of the
land which") from being flagged.

The dangling-edge rule, in full. A GAP token is a token inside the clause's span hull (first to last token of the clause head's subtree) that
is not in that subtree. Each gap token is tested on its OWN relation and on the top of its chain of gap tokens:
  - its own relation is parataxis or appos (PAREN_RELS): flagged wherever it hangs, including under a matrix adverb;
  - the top of its chain (climbing through gap heads) hangs on something that is not the governor or one of its ancestors: flagged, whatever the
    relation (a second root, a head off the governor's line, a vocative on the matrix object);
  - otherwise it is matrix material inside a discontinuous span and is exempt. Vocative and discourse are exempt ONLY when their head is the
    governor or one of its ancestors.
The relativizer is the token the caller names; rel_index may be None for a call that has none (a purpose / complement question): a relative
call with no relativizer is unchecked. A None relativizer also switches off free-or-fused and rel-adverb detection: the caller owns passing the
relativizer on a free-relative or where-relative call.

Rows: a list of dicts {"id", "head", "deprel", "upos"} (id 1..n, head 0 = root). rows_from_toks() adapts the parse's Tok objects: it drops
multiword-token ranges and empty nodes, and a head of "_" becomes a non-integer head, so the check returns unchecked:input-type.
calibrate() runs on import: the five sets equal a frozen snapshot, FAR is 6, every named condition and set element is a named mutation, each
must be killed by a plant that lists it (a table of kills), and every condition in this source must be in that table; a failure raises, so a
build that imports this refuses to report.
"""
import re
from pathlib import Path

NOMINAL = {"NOUN", "PROPN", "PRON", "NUM"}
DETADJ = {"DET", "ADJ"}
NOMINAL_RELS = {"nsubj", "nsubj:pass", "obj", "iobj", "obl", "nmod", "appos", "conj"}
CLAUSE_RELS = {"acl:relcl", "acl", "ccomp", "csubj", "csubj:pass", "advcl", "parataxis", "xcomp"}
RELATIVE_RELS = {"acl:relcl", "acl"}
SENT_RELS = {"advcl", "parataxis"}
SENT_GOV_UPOS = {"VERB", "AUX"}
ARG_RELS = {"nsubj", "nsubj:pass", "obj", "obl", "dislocated", "csubj", "csubj:pass"}
PAREN_RELS = {"parataxis", "appos"}
FAR = 6
SETS = {"NOMINAL": NOMINAL, "DETADJ": DETADJ, "NOMINAL_RELS": NOMINAL_RELS, "CLAUSE_RELS": CLAUSE_RELS, "RELATIVE_RELS": RELATIVE_RELS,
        "SENT_RELS": SENT_RELS, "SENT_GOV_UPOS": SENT_GOV_UPOS, "ARG_RELS": ARG_RELS, "PAREN_RELS": PAREN_RELS}
_FLIP, _DROP = set(), set()          # mutation checks only


def c(name, val):
    """a named condition: its value, or its negation under the one-condition mutation `name`"""
    return (not val) if name in _FLIP else val


def m(setname, x):
    """membership in a named set, minus an element a mutation removed"""
    return x in SETS[setname] and (setname, x) not in _DROP


FROZEN = {"NOMINAL": ["NOUN", "NUM", "PRON", "PROPN"], "DETADJ": ["ADJ", "DET"],
          "NOMINAL_RELS": ["appos", "conj", "iobj", "nmod", "nsubj", "nsubj:pass", "obj", "obl"],
          "CLAUSE_RELS": ["acl", "acl:relcl", "advcl", "ccomp", "csubj", "csubj:pass", "parataxis", "xcomp"],
          "RELATIVE_RELS": ["acl", "acl:relcl"], "SENT_RELS": ["advcl", "parataxis"], "SENT_GOV_UPOS": ["AUX", "VERB"],
          "ARG_RELS": ["csubj", "csubj:pass", "dislocated", "nsubj", "nsubj:pass", "obj", "obl"], "PAREN_RELS": ["appos", "parataxis"]}


def rows_from_toks(toks):
    """Rows from the parse's Tok objects. A multiword-token range ("1-2") or an empty node ("1.1") has no place in the tree and is dropped; a
    head of "_" becomes the string "_", which the check returns as unchecked:input-type (never a root, never an exception)."""
    rows = []
    for t in toks:
        if not all(hasattr(t, a) for a in ("id", "head", "deprel", "upos")):
            rows.append({"id": None, "head": None, "deprel": None, "upos": None})          # a malformed token: unchecked:input-type, never an exception
            continue
        i = t.id
        if isinstance(i, str):
            if not (i.isascii() and i.isdigit()):
                continue
            i = int(i)
        elif not isinstance(i, int) or isinstance(i, bool):
            continue
        h = t.head
        if h is None:
            h = 0
        elif isinstance(h, str):
            h = int(h) if (h.isascii() and h.isdigit()) else "_"
        rows.append({"id": i, "head": h, "deprel": t.deprel or "", "upos": t.upos or ""})
    return rows


def _well_typed(S, clause_head, rel_index):
    isint = lambda x: isinstance(x, int) and not isinstance(x, bool)
    if not isinstance(S, list) or not isint(clause_head) or not (rel_index is None or isint(rel_index)):
        return False
    for r in S:
        if not isinstance(r, dict) or any(k not in r for k in ("id", "head", "deprel", "upos")):
            return False
        if not (isint(r["id"]) and isint(r["head"]) and isinstance(r["deprel"], str) and isinstance(r["upos"], str)):
            return False
    return True


def _subtree(kids, h):
    out, st = set(), [h]
    while st:
        x = st.pop()
        if x in out:
            continue
        out.add(x)
        st.extend(kids.get(x, ()))
    return out


def _has_cycle(R, n):
    for k in R:
        a, steps = k, 0
        while a and steps <= n:
            a = R[a]["head"]
            steps += 1
        if a:
            return True
    return False


def _nominal(R, g):
    r = R[g]
    return c("nom_upos", m("NOMINAL", r["upos"])) or (c("nom_detadj", m("DETADJ", r["upos"])) and c("nom_rel", m("NOMINAL_RELS", r["deprel"])))


def _dangling(R, sub, lo, hi, gov):
    gap = {k for k in range(lo, hi + 1) if c("gap_outside_sub", k not in sub)}
    anc, a = set(), gov
    while a:
        anc.add(a)
        a = R[a]["head"]
    for k in sorted(gap):
        # a parenthetical is flagged by its own relation, wherever it hangs
        if c("gap_paren", m("PAREN_RELS", R[k]["deprel"])):
            return True
        top = k
        while c("gap_climb", R[top]["head"] in gap):
            top = R[top]["head"]
        # a matrix dependent inside the hull (a discontinuous span) is no fault; a token whose chain hangs off the governor's line is
        if c("gap_head_not_anc", R[top]["head"] not in anc):
            return True
    return False


def clause_span_check(S, clause_head, rel_index):
    if c("input_type", not _well_typed(S, clause_head, rel_index)):
        return "unchecked:input-type"
    n = len(S)
    if c("ids_not_contiguous", [r["id"] for r in S] != list(range(1, n + 1))):
        return "unchecked:ids"
    if c("clause_head_out_of_range", not 1 <= clause_head <= n) or c("rel_out_of_range", rel_index is not None and not 1 <= rel_index <= n):
        return "unchecked:id-range"
    R = {r["id"]: r for r in S}
    if c("head_out_of_range", any(not 0 <= r["head"] <= n for r in S)) \
            or c("head_cycle", _has_cycle(R, n)):
        return "unchecked:cycle"
    kids = {}
    for r in S:
        kids.setdefault(r["head"], []).append(r["id"])
    ch = R[clause_head]
    rel = R[rel_index] if rel_index is not None else None
    gov = ch["head"]
    if c("rel_is_clause_head", rel_index == clause_head):
        return "unchecked:relativizer-is-clause-head"
    if c("rel_is_governor", gov != 0 and rel_index == gov):
        return "unchecked:relativizer-is-governor"
    sub = _subtree(kids, clause_head)
    lo, hi = min(sub), max(sub)
    if c("rel_is_adv", rel is not None and rel["upos"] == "ADV"):
        return "rel-adverb"

    if not c("is_relative", m("RELATIVE_RELS", ch["deprel"])):
        if c("sent_deprel", m("SENT_RELS", ch["deprel"])) and c("sent_has_gov", gov != 0) and \
                (c("sent_gov_verb", m("SENT_GOV_UPOS", R[gov]["upos"])) or c("sent_gov_clause", m("CLAUSE_RELS", R[gov]["deprel"]))):
            return "sentential"
        if c("ff_arg_rel", m("ARG_RELS", ch["deprel"])) and c("ff_has_rel", rel is not None) and c("ff_rel_pron", rel["upos"] == "PRON") \
                and c("ff_rel_child", rel["head"] == clause_head):
            return "free-or-fused"
        return "span-flagged:dangling-edge" if c("nonrel_dangling", _dangling(R, sub, lo, hi, gov)) else "no-structural-fault-found"

    # a relative call
    if c("no_relativizer", rel is None):
        return "unchecked:no-relativizer"
    if c("rel_outside_clause", rel_index not in sub):
        return "span-flagged:no_relcl"
    if c("gov_missing", gov == 0) or c("gov_not_nominal", not _nominal(R, gov)) or c("gov_follows", gov > lo):
        return "span-flagged:wrong_head"
    gsub = _subtree(kids, gov)
    between = [k for k in range(gov + 1, lo) if c("between_outside_gsub", k not in gsub)]
    if c("between_nonempty", bool(between)):
        if c("far", len(between) > FAR):
            return "span-flagged:far-attachment"
        if c("nominal_between", any(_nominal(R, k) for k in between)):
            return "intervening-nominal"
        return "extraposed"
    return "span-flagged:dangling-edge" if c("rel_dangling", _dangling(R, sub, lo, hi, gov)) else "no-structural-fault-found"


# ---------------------------------------------------------------- planted cases (hand-built rows; no verse, no corpus wording)
OK, WH, NR, FAR_, EXT, INT_, FF, SENT, RADV, DANG = (
    "no-structural-fault-found", "span-flagged:wrong_head", "span-flagged:no_relcl", "span-flagged:far-attachment", "extraposed",
    "intervening-nominal", "free-or-fused", "sentential", "rel-adverb", "span-flagged:dangling-edge")
UI, UR, UC, UG = "unchecked:ids", "unchecked:id-range", "unchecked:cycle", "unchecked:relativizer-is-governor"
PLANTS = []          # (name, builder() -> (rows, clause_head, relativizer), expected, kills)


def plantf(name, builder, want, *kills):
    PLANTS.append((name, builder, want, tuple(kills)))


def plant(name, toks, ch, rel, want, *kills):
    """toks: (form, upos, head, deprel), or (upos, head, deprel) with a form of "w" supplied"""
    spec = [x if len(x) == 4 else ("w",) + tuple(x) for x in toks]

    def build():
        return [{"id": i, "head": h, "deprel": d, "upos": u} for i, (_f, u, h, d) in enumerate(spec, 1)], ch, rel
    plantf(name, build, want, *kills)


def rel_call(gov_upos, gov_deprel, clause_deprel="acl:relcl", rel_upos="PRON"):
    """1 verb (root), 2 governor, 3 relativizer, 4 clause verb (hangs on 2)"""
    return [("V", "VERB", 0, "root"), ("G", gov_upos, 1, gov_deprel), ("rel", rel_upos, 4, "nsubj"), ("C", "VERB", 2, clause_deprel)], 4, 3


def nonrel_call(clause_deprel, rel_upos="PRON", rel_head=3, gov_upos="VERB", gov_deprel="root", gov_head=0):
    """1 governor, 2 relativizer, 3 clause head (hangs on 1), 4 its object"""
    return [("G", gov_upos, gov_head, gov_deprel), ("rel", rel_upos, rel_head, "nsubj"), ("C", "VERB", 1, clause_deprel), ("X", "NOUN", 3, "obj")], 3, 2


# --- must-not shapes (no structural fault found)
plant("clean relative: the man who came",
      [("the", "DET", 2, "det"), ("man", "NOUN", 0, "root"), ("who", "PRON", 4, "nsubj"), ("came", "VERB", 2, "acl:relcl")], 4, 3, OK,
      "flip:nom_upos", "flip:between_nonempty")
plant("stranded preposition: the man whom I spoke to",
      [("the", "DET", 2, "det"), ("man", "NOUN", 0, "root"), ("whom", "PRON", 5, "obl"), ("I", "PRON", 5, "nsubj"), ("spoke", "VERB", 2, "acl:relcl"),
       ("to", "ADP", 3, "case")], 5, 3, OK)
plant("pied-piped preposition: the land in which they dwelt",
      [("the", "DET", 2, "det"), ("land", "NOUN", 0, "root"), ("in", "ADP", 4, "case"), ("which", "PRON", 6, "obl"), ("they", "PRON", 6, "nsubj"),
       ("dwelt", "VERB", 2, "acl:relcl")], 6, 4, OK)
plant("possessive whose: a man whose son died",
      [("a", "DET", 2, "det"), ("man", "NOUN", 0, "root"), ("whose", "PRON", 4, "nmod:poss"), ("son", "NOUN", 5, "nsubj"), ("died", "VERB", 2, "acl:relcl")],
      5, 3, OK)
_nest = [("the", "DET", 2, "det"), ("man", "NOUN", 0, "root"), ("who", "PRON", 4, "nsubj"), ("knew", "VERB", 2, "acl:relcl"), ("the", "DET", 6, "det"),
         ("king", "NOUN", 4, "obj"), ("who", "PRON", 8, "nsubj"), ("ruled", "VERB", 6, "acl:relcl")]
plant("nested relative, outer clause", _nest, 4, 3, OK)
plant("nested relative, inner clause", _nest, 8, 7, OK)
_coord = [("the", "DET", 2, "det"), ("men", "NOUN", 0, "root"), ("who", "PRON", 4, "nsubj"), ("came", "VERB", 2, "acl:relcl"), ("and", "CCONJ", 7, "cc"),
          ("who", "PRON", 7, "nsubj"), ("went", "VERB", 4, "conj")]
plant("coordinated relatives: the men who came and who went", _coord, 4, 3, OK)
_ca = [("the", "DET", 2, "det"), ("king", "NOUN", 0, "root"), ("and", "CCONJ", 5, "cc"), ("the", "DET", 5, "det"), ("priest", "NOUN", 2, "conj"),
       ("who", "PRON", 7, "nsubj"), ("came", "VERB", 5, "acl:relcl")]
plant("coordinated antecedent, clause on the second conjunct", _ca, 7, 6, OK)
plant("coordinated antecedent, clause on the first conjunct", [*_ca[:6], ("came", "VERB", 2, "acl:relcl")], 7, 6, OK)
plant("long-distance extraction: the thing which I know that he did",
      [("the", "DET", 2, "det"), ("thing", "NOUN", 0, "root"), ("which", "PRON", 8, "obj"), ("I", "PRON", 5, "nsubj"), ("know", "VERB", 2, "acl:relcl"),
       ("that", "SCONJ", 8, "mark"), ("he", "PRON", 8, "nsubj"), ("did", "VERB", 5, "ccomp")], 5, 3, OK)
plant("a pronoun antecedent: he who came saw",
      [("he", "PRON", 4, "nsubj"), ("who", "PRON", 3, "nsubj"), ("came", "VERB", 1, "acl:relcl"), ("saw", "VERB", 0, "root")], 3, 2, OK)
plant("DET antecedent: those who came died",
      [("those", "DET", 4, "nsubj"), ("who", "PRON", 3, "nsubj"), ("came", "VERB", 1, "acl:relcl"), ("died", "VERB", 0, "root")], 3, 2, OK)
plant("ADJ antecedent: the righteous who came rejoiced",
      [("the", "DET", 2, "det"), ("righteous", "ADJ", 5, "nsubj"), ("who", "PRON", 4, "nsubj"), ("came", "VERB", 2, "acl:relcl"), ("rejoiced", "VERB", 0, "root")],
      4, 3, OK)
plant("a modifier of the governor stands between it and the clause (not in the gap): the man great who came",
      [("the", "DET", 2, "det"), ("man", "NOUN", 0, "root"), ("great", "ADJ", 2, "amod"), ("who", "PRON", 5, "nsubj"), ("came", "VERB", 2, "acl:relcl")], 5, 4, OK,
      "flip:between_outside_gsub")
plant("that-complement is not free-or-fused: he said that he came",
      [("he", "PRON", 2, "nsubj"), ("said", "VERB", 0, "root"), ("that", "SCONJ", 5, "mark"), ("he", "PRON", 5, "nsubj"), ("came", "VERB", 2, "ccomp")], 5, 3, OK)
# discontinuous span: a matrix dependent inside the hull (the man who then came saw it) - exempt; vocative and discourse likewise
_disc = lambda form, upos, head, dep: [("the", "DET", 2, "det"), ("man", "NOUN", 6, "nsubj"), ("who", "PRON", 5, "nsubj"), (form, upos, head, dep),
                                       ("came", "VERB", 2, "acl:relcl"), ("saw", "VERB", 0, "root"), ("it", "PRON", 6, "obj")]
plant("matrix adverb inside the hull, attached to the root", _disc("then", "ADV", 6, "advmod"), 5, 3, OK)
plant("matrix adverb inside the hull, attached to the governor", _disc("then", "ADV", 2, "advmod"), 5, 3, OK)
plant("vocative on the matrix root inside the hull (the man who, O king, came saw it)", _disc("king", "NOUN", 6, "vocative"), 5, 3, OK)
plant("discourse on the matrix root inside the hull", _disc("well", "INTJ", 6, "discourse"), 5, 3, OK)
plant("vocative on the governor inside the hull", _disc("king", "NOUN", 2, "vocative"), 5, 3, OK)
plant("a parenthetical INSIDE the span is in the subtree",
      [("the", "DET", 2, "det"), ("man", "NOUN", 0, "root"), ("who", "PRON", 6, "nsubj"), ("I", "PRON", 5, "nsubj"), ("think", "VERB", 6, "parataxis"),
       ("came", "VERB", 2, "acl:relcl")], 6, 3, OK)
plant("a relative call with a where-word is its own lane",
      [("the", "DET", 2, "det"), ("land", "NOUN", 0, "root"), ("where", "ADV", 5, "advmod"), ("they", "PRON", 5, "nsubj"), ("dwelt", "VERB", 2, "acl:relcl")],
      5, 3, RADV, "flip:rel_is_adv")

# --- must-find / routed shapes
plant("governor is a verb: he said who came",
      [("he", "PRON", 2, "nsubj"), ("said", "VERB", 0, "root"), ("who", "PRON", 4, "nsubj"), ("came", "VERB", 2, "acl:relcl")], 4, 3, WH,
      "flip:gov_not_nominal", "flip:is_relative", "drop:RELATIVE_RELS:acl:relcl")
plant("a bare acl hung on a verb stays flagged",
      [("he", "PRON", 2, "nsubj"), ("said", "VERB", 0, "root"), ("who", "PRON", 4, "nsubj"), ("came", "VERB", 2, "acl")], 4, 3, WH, "drop:RELATIVE_RELS:acl")
plant("a relative whose clause head is the root (no governor)",
      [("who", "PRON", 2, "nsubj"), ("came", "VERB", 0, "acl:relcl")], 2, 1, WH, "flip:gov_missing")
plant("the clause precedes its governor: who came the man",
      [("who", "PRON", 2, "nsubj"), ("came", "VERB", 4, "acl:relcl"), ("the", "DET", 4, "det"), ("man", "NOUN", 0, "root")], 2, 1, WH, "flip:gov_follows")
plant("the marked word lies outside the clause",
      [("the", "DET", 2, "det"), ("king", "NOUN", 0, "root"), ("who", "PRON", 4, "nsubj"), ("came", "VERB", 2, "acl:relcl")], 4, 1, NR, "flip:rel_outside_clause")
plant("the relativizer is the clause head's governor (which thing he did)",
      [("which", "PRON", 0, "root"), ("he", "PRON", 3, "nsubj"), ("did", "VERB", 1, "acl:relcl")], 3, 1, UG, "flip:rel_is_governor")
plant("extraposed relative: a man came who was good",
      [("a", "DET", 2, "det"), ("man", "NOUN", 3, "nsubj"), ("came", "VERB", 0, "root"), ("who", "PRON", 6, "nsubj"), ("was", "AUX", 6, "cop"),
       ("good", "ADJ", 2, "acl:relcl")], 6, 4, EXT, "flip:far")
plant("an intervening nominal: a man saw the king who came (clause on 'man')",
      [("a", "DET", 2, "det"), ("man", "NOUN", 3, "nsubj"), ("saw", "VERB", 0, "root"), ("the", "DET", 5, "det"), ("king", "NOUN", 3, "obj"),
       ("who", "PRON", 7, "nsubj"), ("came", "VERB", 2, "acl:relcl")], 7, 6, INT_, "flip:nominal_between")


def _gap(k, nominal=False):
    """a man, a verb, then k-1 fillers outside the man's subtree, then the relative: exactly k tokens between governor and clause"""
    toks = [("a", "DET", 2, "det"), ("man", "NOUN", 3, "nsubj"), ("came", "VERB", 0, "root")]
    for j in range(k - 1):
        toks.append(("n", "NOUN", 3, "obj") if (nominal and j == 0) else ("f", "ADV", 3, "advmod"))
    toks += [("who", "PRON", len(toks) + 2, "nsubj"), ("was", "VERB", 2, "acl:relcl")]
    return toks, len(toks), len(toks) - 1


for k, want, kills in ((1, EXT, ()), (6, EXT, ("flip:far",)), (7, FAR_, ("flip:far",))):
    t, ch_, rl_ = _gap(k)
    plant(f"{k} tokens between governor and clause", t, ch_, rl_, want, *kills)
t, ch_, rl_ = _gap(7, nominal=True)
plant("7 tokens between, one a nominal: far-attachment is tested before intervening-nominal", t, ch_, rl_, FAR_, "flip:far")
t, ch_, rl_ = _gap(6, nominal=True)
plant("6 tokens between, one a nominal", t, ch_, rl_, INT_, "flip:nominal_between")

# sentential and its non-matches
for gu, gd, cd, want, kill in (
        ("VERB", "root", "parataxis", SENT, "drop:SENT_RELS:parataxis"), ("VERB", "root", "advcl", SENT, "drop:SENT_RELS:advcl"),
        ("AUX", "root", "advcl", SENT, "drop:SENT_GOV_UPOS:AUX"), ("VERB", "root", "advcl", SENT, "drop:SENT_GOV_UPOS:VERB"),
        ("NOUN", "obj", "advcl", OK, None), ("NOUN", "obj", "parataxis", OK, None)):
    t, ch_, rl_ = nonrel_call(cd, gov_upos=gu, gov_deprel=gd)
    plant(f"{cd} on a {gu} governor (deprel {gd})", t, ch_, rl_, want, *( (kill,) if kill else ()), *(("flip:sent_deprel", "flip:sent_gov_verb") if (want == SENT and gu == "VERB" and cd == "advcl") else ()))
for el in FROZEN["CLAUSE_RELS"]:
    t, ch_, rl_ = nonrel_call("advcl", gov_upos="NOUN", gov_deprel=el)
    plant(f"advcl on a clause-head governor ({el})", t, ch_, rl_, SENT, f"drop:CLAUSE_RELS:{el}", *(("flip:sent_gov_clause",) if el == "ccomp" else ()))
t, ch_, rl_ = nonrel_call("advcl", gov_head=0, gov_deprel="advcl", gov_upos="VERB")
t[2] = ("C", "VERB", 0, "advcl")          # the clause head is itself the root: no governor
plant("an advcl with no governor is not sentential", t, 3, 2, OK, "flip:sent_has_gov")
# free-or-fused: every argument relation, and the non-matches
for el in FROZEN["ARG_RELS"]:
    t, ch_, rl_ = nonrel_call(el)
    plant(f"free or fused as {el}", t, ch_, rl_, FF, f"drop:ARG_RELS:{el}", *(("flip:ff_arg_rel", "flip:ff_rel_pron", "flip:ff_rel_child") if el == "obj" else ()))
t, ch_, rl_ = nonrel_call("obj", rel_upos="DET")
plant("a DET relativizer is not free-or-fused", t, ch_, rl_, OK, "flip:ff_rel_pron")
t, ch_, rl_ = nonrel_call("obj", rel_head=4)
plant("a relativizer that is not a child of the clause head is not free-or-fused", t, ch_, rl_, OK, "flip:ff_rel_child")
t, ch_, rl_ = nonrel_call("obj", rel_head=1)
plant("a relativizer outside the clause subtree is not free-or-fused", t, ch_, rl_, OK)
t, ch_, rl_ = nonrel_call("ccomp")
plant("a ccomp clause with a PRON relativizer is not free-or-fused", t, ch_, rl_, OK, "flip:ff_arg_rel")
t, ch_, rl_ = nonrel_call("advcl", gov_upos="NOUN", gov_deprel="obj")
plant("an advcl clause with a PRON relativizer on a noun is not free-or-fused", t, ch_, rl_, OK)
# dangling edges
_d = lambda form, upos, head, dep: [("the", "DET", 2, "det"), ("man", "NOUN", 6, "nsubj"), ("who", "PRON", 5, "nsubj"), (form, upos, head, dep),
                                    ("came", "VERB", 2, "acl:relcl"), ("saw", "VERB", 0, "root"), ("it", "PRON", 6, "obj"), ("yesterday", "ADV", 7, "advmod")]
plant("a parenthetical (parataxis) attached outside the span", _d("think", "VERB", 6, "parataxis"), 5, 3, DANG, "drop:PAREN_RELS:parataxis", "flip:gap_outside_sub", "flip:gap_paren", "flip:rel_dangling")
plant("an appositive attached outside the span", _d("king", "NOUN", 2, "appos"), 5, 3, DANG, "drop:PAREN_RELS:appos")
plant("a gap token attached off the governor's line", _d("then", "ADV", 7, "advmod"), 5, 3, DANG, "flip:gap_head_not_anc")
plant("a PUNCT gap token attached off the governor's line is flagged like any token", _d(",", "PUNCT", 7, "punct"), 5, 3, DANG)
plant("a PUNCT gap token attached to the root is exempt like any matrix dependent", _d(",", "PUNCT", 6, "punct"), 5, 3, OK)
plant("a non-relative call with a parenthetical attached outside",
      [("said", "VERB", 0, "root"), ("that", "SCONJ", 5, "mark"), ("I", "PRON", 4, "nsubj"), ("think", "VERB", 1, "parataxis"), ("came", "VERB", 1, "ccomp")],
      5, 2, DANG, "flip:nonrel_dangling")
# unchecked
def _noncontig():
    S = [{"id": 1, "head": 2, "deprel": "det", "upos": "DET"}, {"id": 2, "head": 0, "deprel": "root", "upos": "NOUN"}, {"id": 5, "head": 2, "deprel": "obj", "upos": "NOUN"}]
    return S, 2, 1


plantf("ids not contiguous", _noncontig, UI, "flip:ids_not_contiguous")
_ids = [("the", "DET", 2, "det"), ("man", "NOUN", 0, "root"), ("who", "PRON", 4, "nsubj"), ("came", "VERB", 2, "acl:relcl")]
plant("clause head id out of range (0)", _ids, 0, 3, UR, "flip:clause_head_out_of_range")
plant("clause head id out of range (past the end)", _ids, 99, 3, UR)
plant("relativizer id out of range", _ids, 4, 99, UR, "flip:rel_out_of_range")
plant("a head out of range", [("the", "DET", 9, "det"), ("man", "NOUN", 0, "root"), ("who", "PRON", 4, "nsubj"), ("came", "VERB", 2, "acl:relcl")], 4, 3, UC,
      "flip:head_out_of_range")
plant("a token that is its own head", [("the", "DET", 2, "det"), ("man", "NOUN", 0, "root"), ("who", "PRON", 4, "nsubj"), ("came", "VERB", 4, "acl:relcl")], 4, 3, UC,
      "flip:head_cycle")
plant("a head cycle", [("the", "DET", 2, "det"), ("man", "NOUN", 3, "root"), ("who", "PRON", 2, "nsubj"), ("came", "VERB", 2, "acl:relcl")], 4, 3, UC,
      "flip:head_cycle")
# nominal governors: every upos, and DET / ADJ with every nominal relation, and without one
for u in FROZEN["NOMINAL"]:
    t, ch_, rl_ = rel_call(u, "obj")
    plant(f"a {u} governor", t, ch_, rl_, OK, f"drop:NOMINAL:{u}")
for u in FROZEN["DETADJ"]:
    for rel_ in FROZEN["NOMINAL_RELS"]:
        t, ch_, rl_ = rel_call(u, rel_)
        plant(f"a {u} governor with deprel {rel_}", t, ch_, rl_, OK, f"drop:NOMINAL_RELS:{rel_}", f"drop:DETADJ:{u}",
              *(("flip:nom_detadj", "flip:nom_rel") if (u == "DET" and rel_ == "obj") else ()))
    t, ch_, rl_ = rel_call(u, "det" if u == "DET" else "amod")
    plant(f"a {u} governor with a non-nominal deprel", t, ch_, rl_, WH, *(("flip:nom_rel",) if u == "DET" else ()))
t, ch_, rl_ = rel_call("VERB", "obj")
plant("a verb governor", t, ch_, rl_, WH)
t, ch_, rl_ = rel_call("NOUN", "obj", clause_deprel="acl")
plant("a bare acl on a noun is a relative call", t, ch_, rl_, OK)

# --- the independent audit's cases (its legitimate relatives 3.x and survivor-killers S1-S16), promoted to plants
_L = lambda *toks: list(toks)
plant("3.1 vocative and discourse on the matrix line inside the hull",
      _L(("VERB", 0, "root"), ("DET", 3, "det"), ("NOUN", 1, "obj"), ("PRON", 8, "nsubj"), ("INTJ", 6, "discourse"), ("PROPN", 1, "vocative"),
         ("AUX", 8, "aux"), ("VERB", 3, "acl:relcl")), 8, 4, OK)
plant("3.2a 'that which he gave': the relativizer is a child of the clause, 'that' is the governor",
      _L(("VERB", 0, "root"), ("PRON", 1, "obj"), ("PRON", 5, "obj"), ("PRON", 5, "nsubj"), ("VERB", 2, "acl:relcl")), 5, 3, OK)
plant("3.2b 'that which he gave' with the governor itself marked as the relativizer",
      _L(("VERB", 0, "root"), ("PRON", 1, "obj"), ("PRON", 2, "nmod"), ("PRON", 5, "nsubj"), ("VERB", 3, "acl:relcl")), 5, 3, UG)
plant("3.3 a man whose servants in the land died",
      _L(("DET", 2, "det"), ("NOUN", 0, "root"), ("PRON", 4, "nmod:poss"), ("NOUN", 8, "nsubj"), ("ADP", 7, "case"), ("DET", 7, "det"), ("NOUN", 4, "nmod"),
         ("VERB", 2, "acl:relcl")), 8, 3, OK)
plant("3.4a an appositive between the governor and the clause (clause on the name)",
      _L(("PRON", 2, "nsubj"), ("VERB", 0, "root"), ("PROPN", 2, "obj"), ("DET", 5, "det"), ("NOUN", 3, "appos"), ("PRON", 7, "nsubj"),
         ("VERB", 3, "acl:relcl")), 7, 6, OK)
plant("3.4b the same, clause on the appositive noun",
      _L(("PRON", 2, "nsubj"), ("VERB", 0, "root"), ("PROPN", 2, "obj"), ("DET", 5, "det"), ("NOUN", 3, "appos"), ("PRON", 7, "nsubj"),
         ("VERB", 5, "acl:relcl")), 7, 6, OK)
plant("3.5 the man who said that he came (a complement clause inside)",
      _L(("DET", 2, "det"), ("NOUN", 0, "root"), ("PRON", 4, "nsubj"), ("VERB", 2, "acl:relcl"), ("SCONJ", 7, "mark"), ("PRON", 7, "nsubj"),
         ("VERB", 4, "ccomp")), 4, 3, OK)
plant("3.6 discourse inside the span, in the subtree",
      _L(("DET", 2, "det"), ("NOUN", 0, "root"), ("PRON", 5, "nsubj"), ("INTJ", 5, "discourse"), ("VERB", 2, "acl:relcl")), 5, 3, OK)
_c37 = _L(("DET", 2, "det"), ("NOUN", 0, "root"), ("PRON", 4, "nsubj"), ("VERB", 2, "acl:relcl"), ("CCONJ", 8, "cc"), ("PRON", 8, "obj"),
          ("PRON", 8, "nsubj"), ("VERB", 4, "conj"))
plant("3.7a a conjoined second relative, first call", _c37, 4, 3, OK)
plant("3.7b a conjoined second relative, second call (the clause head is a conj)", _c37, 8, 6, OK)
plant("3.7c two relatives both on the noun",
      _L(("DET", 2, "det"), ("NOUN", 0, "root"), ("PRON", 4, "nsubj"), ("VERB", 2, "acl:relcl"), ("CCONJ", 8, "cc"), ("PRON", 8, "obj"),
         ("PRON", 8, "nsubj"), ("VERB", 2, "acl:relcl")), 8, 6, OK)
plant("3.8a a chain of three verbs, all on the first",
      _L(("DET", 2, "det"), ("NOUN", 0, "root"), ("PRON", 4, "nsubj"), ("VERB", 2, "acl:relcl"), ("CCONJ", 6, "cc"), ("VERB", 4, "conj"),
         ("CCONJ", 8, "cc"), ("VERB", 4, "conj")), 4, 3, OK)
plant("3.8b a chain of three verbs, conj on conj",
      _L(("DET", 2, "det"), ("NOUN", 0, "root"), ("PRON", 4, "nsubj"), ("VERB", 2, "acl:relcl"), ("CCONJ", 6, "cc"), ("VERB", 4, "conj"),
         ("CCONJ", 8, "cc"), ("VERB", 6, "conj")), 4, 3, OK)
plant("3.9 a vocative on the matrix OBJECT (not the governor or an ancestor) inside the hull is flagged",
      _L(("DET", 2, "det"), ("NOUN", 6, "nsubj"), ("PRON", 5, "nsubj"), ("NOUN", 7, "vocative"), ("VERB", 2, "acl:relcl"), ("VERB", 0, "root"),
         ("PRON", 6, "obj")), 5, 3, DANG)
plant("3.10 'of whom' pied-piped, governor a numeral",
      _L(("NUM", 0, "root"), ("ADP", 3, "case"), ("PRON", 4, "obl"), ("VERB", 1, "acl:relcl")), 4, 3, OK)
_n4 = _L(("DET", 2, "det"), ("NOUN", 0, "root"), ("PRON", 4, "nsubj"), ("VERB", 2, "acl:relcl"))
plant("S1 a cycle the last node cannot reach", _L(("DET", 2, "det"), ("NOUN", 3, "root"), ("NOUN", 2, "nmod"), ("PRON", 5, "nsubj"), ("VERB", 0, "root")),
      5, 4, UC)
plant("S2 clause head = n+1", _n4, 5, 3, UR)
plant("S3 relativizer 0", _n4, 4, 0, UR)
plant("S4 relativizer n+1", _n4, 4, 5, UR)
plant("S5 relativizer = n is valid (the relativizer is the last token)",
      _L(("DET", 2, "det"), ("NOUN", 0, "root"), ("VERB", 2, "acl:relcl"), ("PRON", 3, "nsubj")), 3, 4, OK)
plant("S6 a head = n+1", _L(("DET", 5, "det"), ("NOUN", 0, "root"), ("PRON", 4, "nsubj"), ("VERB", 2, "acl:relcl")), 4, 3, UC)
plant("S7 a gap token after the clause head (the hull ends there)",
      _L(("NOUN", 6, "nsubj"), ("VERB", 1, "acl:relcl"), ("VERB", 6, "parataxis"), ("ADP", 5, "case"), ("PRON", 2, "obl"), ("VERB", 0, "root")), 2, 5, DANG)
plant("S8 an adverb relativizer on a non-relative call", _L(("VERB", 0, "root"), ("ADV", 3, "advmod"), ("VERB", 1, "ccomp"), ("NOUN", 3, "obj")), 3, 2, RADV)
plant("S9 a NOUN 'relativizer' on an argument clause is not free-or-fused",
      _L(("VERB", 0, "root"), ("NOUN", 3, "nsubj"), ("VERB", 1, "obj"), ("NOUN", 3, "obj")), 3, 2, OK, "flip:ff_rel_pron")
plant("S10 a matrix dependent inside the hull of a non-relative call is exempt",
      _L(("PRON", 2, "nsubj"), ("VERB", 0, "root"), ("SCONJ", 6, "mark"), ("ADV", 2, "advmod"), ("PRON", 6, "nsubj"), ("VERB", 2, "ccomp")), 6, 3, OK)
plant("S11 the governor lies inside the hull (who the man came)", _L(("PRON", 3, "nsubj"), ("NOUN", 0, "root"), ("VERB", 2, "acl:relcl")), 3, 1, WH)
plant("S12 modifiers of the governor in the stretch do not count towards FAR",
      _L(("NOUN", 0, "root"), *[("ADJ", 1, "amod")] * 7, ("PRON", 10, "nsubj"), ("VERB", 1, "acl:relcl")), 10, 9, OK)
plant("S13 a second root inside the hull is flagged",
      _L(("DET", 2, "det"), ("NOUN", 6, "nsubj"), ("PRON", 5, "nsubj"), ("ADV", 0, "root"), ("VERB", 2, "acl:relcl"), ("VERB", 0, "root"),
         ("PRON", 6, "obj")), 5, 3, DANG)
plant("S14 a faulty token in the middle of the gap",
      _L(("DET", 2, "det"), ("NOUN", 8, "nsubj"), ("PRON", 7, "nsubj"), ("ADV", 8, "advmod"), ("VERB", 8, "parataxis"), ("ADV", 8, "advmod"),
         ("VERB", 2, "acl:relcl"), ("VERB", 0, "root")), 7, 3, DANG)
plant("S15 chained gap tokens hanging on each other, then on the matrix root, are exempt",
      _L(("DET", 2, "det"), ("NOUN", 7, "nsubj"), ("PRON", 6, "nsubj"), ("ADV", 5, "advmod"), ("ADV", 7, "advmod"), ("VERB", 2, "acl:relcl"),
         ("VERB", 0, "root")), 6, 3, OK, "flip:gap_climb")
plant("S16 a parataxis hung on a matrix adverb inside the hull is flagged wherever it hangs",
      _L(("DET", 2, "det"), ("NOUN", 7, "nsubj"), ("PRON", 6, "nsubj"), ("VERB", 5, "parataxis"), ("ADV", 7, "advmod"), ("VERB", 2, "acl:relcl"),
         ("VERB", 0, "root")), 6, 3, DANG)
# a call with no relativizer (a purpose / complement question): an argument clause is not free-or-fused; a relative call is unchecked
t, ch_, rl_ = nonrel_call("obj")
plant("no relativizer on an argument clause: not free-or-fused", t, ch_, None, OK, "flip:ff_has_rel")
t, ch_, rl_ = nonrel_call("advcl")
plant("no relativizer on an advcl of a verb: still sentential", t, ch_, None, SENT)
plant("no relativizer on a relative call is unchecked", _n4, 4, None, "unchecked:no-relativizer", "flip:no_relativizer")
plant("relativizer = clause head is unchecked", _n4, 4, 4, "unchecked:relativizer-is-clause-head", "flip:rel_is_clause_head")
UT = "unchecked:input-type"
_g = lambda: [{"id": 1, "head": 2, "deprel": "det", "upos": "DET"}, {"id": 2, "head": 0, "deprel": "root", "upos": "NOUN"},
              {"id": 3, "head": 4, "deprel": "nsubj", "upos": "PRON"}, {"id": 4, "head": 2, "deprel": "acl:relcl", "upos": "VERB"}]


def _with(f, ch=4, rel=3):
    def b():
        S = _g()
        r = f(S)
        return (S if r is None else r), ch, rel
    return b


plantf("input: a string id", _with(lambda S: S[0].update(id="1")), UT, "flip:input_type")
plantf("input: a head of None", _with(lambda S: S[0].update(head=None)), UT)
plantf("input: a head that is True", _with(lambda S: S[0].update(head=True)), UT)
plantf("input: a float head", _with(lambda S: S[0].update(head=2.0)), UT)
plantf("input: a deprel of None", _with(lambda S: S[0].update(deprel=None)), UT)
plantf("input: a missing upos", _with(lambda S: S[0].__delitem__("upos")), UT)
plantf("input: a upos of None", _with(lambda S: S[0].update(upos=None)), UT)
plantf("input: a row that is not a dict", _with(lambda S: S.__setitem__(0, (1, 2, "det", "DET"))), UT)
plantf("input: rows as a tuple", _with(lambda S: tuple(S)), UT)
plantf("input: rows as None", lambda: (None, 4, 3), UT)
plantf("input: a clause head that is a string", lambda: (_g(), "4", 3), UT)
plantf("input: a clause head that is True", lambda: (_g(), True, 3), UT)
plantf("input: a relativizer that is a string", lambda: (_g(), 4, "3"), UT)
plantf("input: empty rows", lambda: ([], 1, 1), UR)
plantf("input: rows out of id order", _with(lambda S: list(reversed(S))), UI)
plant("S12b seven modifiers of the governor plus one stranger in the stretch: one token counts, so extraposed, not far",
      _L(("VERB", 0, "root"), ("NOUN", 1, "obj"), *[("ADJ", 2, "amod")] * 7, ("ADV", 1, "advmod"), ("PRON", 12, "nsubj"), ("VERB", 2, "acl:relcl")), 12, 11, EXT)


class _Tok:
    def __init__(self, **k):
        self.__dict__.update(k)


plantf("rows_from_toks: a head of '_' is unchecked, never a root",
       lambda: (rows_from_toks([_Tok(id=1, head=2, deprel="det", upos="DET"), _Tok(id=2, head=0, deprel="root", upos="NOUN"),
                                _Tok(id=3, head="_", deprel="nsubj", upos="PRON"), _Tok(id=4, head=2, deprel="acl:relcl", upos="VERB")]), 4, 3), UT)
plantf("rows_from_toks: a token missing an attribute is unchecked, never an exception",
       lambda: (rows_from_toks([_Tok(id=1, head=2, deprel="det", upos="DET"), _Tok(id=2)]), 2, 1), UT)
plantf("rows_from_toks: a multiword-token range and an empty node are dropped",
       lambda: (rows_from_toks([_Tok(id="1", head="2", deprel="det", upos="DET"), _Tok(id="2", head="0", deprel="root", upos="NOUN"),
                                _Tok(id="3-4", head="_", deprel="_", upos="_"), _Tok(id="3.1", head="_", deprel="_", upos="_"),
                                _Tok(id="3", head="4", deprel="nsubj", upos="PRON"), _Tok(id="4", head="2", deprel="acl:relcl", upos="VERB")]), 4, 3), OK)


# --- the second independent audit's tree killers and input cases, promoted to plants
_b4 = lambda gu="NOUN", gd="obj": _L(("VERB", 0, "root"), (gu, 1, gd), ("PRON", 4, "nsubj"), ("VERB", 2, "acl:relcl"))
plant("K-c08 the clause head is token 1 (the governor follows it)", _L(("VERB", 2, "acl:relcl"), ("NOUN", 0, "root"), ("PRON", 1, "nsubj")), 1, 3, WH)
plant("K-c19 a head of -1 is out of range", _L(("DET", -1, "det"), ("NOUN", 0, "root"), ("PRON", 4, "nsubj"), ("VERB", 2, "acl:relcl")), 4, 3, UC)
_t = _b4(); _t[2] = ("PRON", 4, "advmod")
plant("K-c43a a PRON relativizer with deprel advmod is not an adverb", _t, 4, 3, OK)
_t = _b4(); _t[2] = ("ADV", 4, "obl")
plant("K-c43b an ADV relativizer with deprel obl is an adverb", _t, 4, 3, RADV)
_t = _b4(); _t[2] = ("PART", 4, "nsubj")
plant("K-c45 a PART relativizer is not an adverb", _t, 4, 3, OK)
plant("K-c78 a non-relative call whose relativizer lies outside the clause, a gap chain off the root",
      _L(("PART", 0, "root"), ("ADP", 4, "root"), ("PUNCT", 1, "amod"), ("NOUN", 0, "acl:relcl")), 1, 2, DANG)
plant("K-c86 the relativizer is a matrix token inside the hull, not in the subtree",
      _L(("DET", 2, "det"), ("NOUN", 6, "nsubj"), ("PRON", 5, "nsubj"), ("PRON", 6, "advmod"), ("VERB", 2, "acl:relcl"), ("VERB", 0, "root"),
         ("PRON", 6, "obj")), 5, 4, NR)
plant("K-c120 the governor's own nominal modifier and an outside adverb in the stretch",
      _L(("VERB", 0, "root"), ("NOUN", 1, "obj"), ("NOUN", 2, "nmod"), ("ADV", 1, "advmod"), ("PRON", 6, "nsubj"), ("VERB", 2, "acl:relcl")), 6, 5, EXT)
plant("K-o09 a verb governor with a stranger in the stretch is wrong_head, not extraposed",
      _L(("VERB", 0, "root"), ("VERB", 1, "obj"), ("ADV", 1, "advmod"), ("PRON", 5, "nsubj"), ("VERB", 2, "acl:relcl")), 5, 4, WH)
plant("K-c139 an AUX governor is not a nominal", _b4("AUX", "obj"), 4, 3, WH)
_t = _L(("DET", 2, "det"), ("NOUN", 0, "root"), ("PRON", 4, "nsubj"), ("ADV", 2, "acl:relcl"))
plant("K-c140 a relativizer equal to the clause head, upos ADV: unchecked before the adverb test", _t, 4, 4, "unchecked:relativizer-is-clause-head")
_t = _L(("DET", 2, "det"), ("ADV", 0, "root"), ("PRON", 4, "nsubj"), ("VERB", 2, "acl:relcl"))
plant("K-o04 a relativizer equal to the governor, upos ADV: unchecked before the adverb test", _t, 4, 2, UG)
plantf("K-o01 ids not contiguous and the clause head out of range: the ids test comes first",
       lambda: ([{"id": 1, "head": 2, "deprel": "det", "upos": "DET"}, {"id": 2, "head": 0, "deprel": "root", "upos": "NOUN"},
                 {"id": 5, "head": 2, "deprel": "obj", "upos": "NOUN"}], 99, 1), UI)
plant("K-o08 the clause head out of range and a head cycle: the range test comes first",
      _L(("DET", 2, "det"), ("NOUN", 3, "root"), ("PRON", 2, "nsubj"), ("VERB", 2, "acl:relcl")), 99, 3, UR)
plant("K-d24 a non-relative call whose governor is an appositive inside the clause's own hull is flagged",
      _L(("PRON", 3, "nsubj"), ("NOUN", 4, "appos"), ("VERB", 2, "ccomp"), ("VERB", 0, "root")), 3, 1, DANG)
# _well_typed: a row lacking only one key, a list row holding the key names
for _key in ("id", "head", "deprel"):
    plantf(f"input: a row lacking only '{_key}'", _with(lambda S, _key=_key: S[0].__delitem__(_key)), UT)
plantf("input: a list row holding the four key names", _with(lambda S: S.__setitem__(0, ["id", "head", "deprel", "upos"])), UT)
# rows_from_toks: each attribute missing singly, odd ids and heads, non-ASCII digits
_gt = lambda: [_Tok(id=1, head=2, deprel="det", upos="DET"), _Tok(id=2, head=0, deprel="root", upos="NOUN"),
               _Tok(id=3, head=4, deprel="nsubj", upos="PRON"), _Tok(id=4, head=2, deprel="acl:relcl", upos="VERB")]


def _tk(f, want_drop=None):
    def b():
        g = _gt()
        r = f(g)
        return rows_from_toks(g if r is None else r), 4, 3
    return b


for _a in ("id", "head", "deprel", "upos"):
    plantf(f"rows_from_toks: the first token lacks only '{_a}'", _tk(lambda g, _a=_a: g[0].__dict__.pop(_a) and None), UT)
for _lab, _v in (("True", True), ("None", None), ("1.5", 1.5)):
    plantf(f"rows_from_toks: an extra token with id {_lab} is dropped", _tk(lambda g, _v=_v: g.append(_Tok(id=_v, head=2, deprel="det", upos="DET"))), OK)
plantf("rows_from_toks: a head of None is the root", _tk(lambda g: setattr(g[1], "head", None)), OK)
plantf("rows_from_toks: a deprel of None becomes empty", _tk(lambda g: setattr(g[0], "deprel", None)), OK)
plantf("rows_from_toks: a upos of None on the governor becomes empty: not a nominal", _tk(lambda g: setattr(g[1], "upos", None)), WH)
plantf("rows_from_toks: a deprel of None on the governor stays checkable", _tk(lambda g: setattr(g[1], "deprel", None)), OK)
plantf("rows_from_toks: string ids and heads are read, the verb governor is flagged",
       _tk(lambda g: [_Tok(id=str(t.id), head=str(t.head), deprel=t.deprel, upos="VERB" if t.id == 2 else t.upos) for t in g]), WH)
for _lab, _s in (("superscript two", "²"), ("circled one", "①"), ("one half", "½")):
    plantf(f"rows_from_toks: an extra token with the non-ASCII id '{_lab}' is dropped", _tk(lambda g, _s=_s: g.append(_Tok(id=_s, head="2", deprel="det", upos="DET"))), OK)
    plantf(f"rows_from_toks: the non-ASCII head '{_lab}' is unchecked, never an exception", _tk(lambda g, _s=_s: setattr(g[0], "head", _s)), UT)


# ---------------------------------------------------------------- calibration
def _run(p):
    try:
        S, ch_, rel_ = p[1]()
        return clause_span_check(S, ch_, rel_)
    except Exception as e:                       # a mutation that crashes the check (or a plant's builder) has changed it
        return f"EXC:{type(e).__name__}"


def calibrate(plants=None):
    plants = PLANTS if plants is None else plants
    assert FAR == 6, "clause_span calibration: FAR is pinned at 6 (the plants at 6 and 7 are exact)"
    assert set(SETS) == set(FROZEN) and {k: sorted(v) for k, v in SETS.items()} == FROZEN, \
        "clause_span calibration: a set differs from its frozen snapshot (an element added or dropped)"
    bad = [f"{p[0]}: wanted {p[2]}, got {_run(p)}" for p in plants if _run(p) != p[2]]
    assert not bad, "clause_span calibration (plants): " + " | ".join(bad)
    src = Path(__file__).read_text(encoding="utf-8")
    body = src.split("# ---------------------------------------------------------------- planted cases")[0]
    flips = set(re.findall(r'\bc\("([a-z_0-9]+)"', body))
    drops = {f"drop:{s}:{e}" for s, v in FROZEN.items() for e in v}
    required = {f"flip:{f}" for f in flips} | drops
    claimed = {k for p in plants for k in p[3]}
    missing = sorted(required - claimed)
    assert not missing, f"clause_span calibration: mutations no plant is named to kill: {missing}"
    stale = sorted(claimed - required)
    assert not stale, f"clause_span calibration: kill claims that name no mutation: {stale}"
    fails = []
    for p in plants:
        for kname in p[3]:
            kind, rest = kname.split(":", 1)
            if kind == "flip":
                _FLIP.add(rest)
            else:
                s, e = rest.split(":", 1)
                _DROP.add((s, e))
            try:
                changed = _run(p) != p[2]
            finally:
                _FLIP.clear(); _DROP.clear()
            if not changed:
                fails.append(f"{kname} <- '{p[0]}'")
    assert not fails, "clause_span calibration: claimed kills that did not change: " + " | ".join(fails)
    return len(plants), len(required)


def _expect_refusal(label, needle, **kw):
    """calibrate() itself is calibrated: a planted defect must make it raise with the named reason, or it could not be trusted to refuse."""
    saved = {k: globals()[k] for k in kw.pop("globs", {})}
    try:
        for k, v in kw.pop("setglobs", {}).items():
            globals()[k] = v
        calibrate(**kw)
    except AssertionError as e:
        assert needle in str(e), f"calibrate self-test ({label}): refused for another reason: {str(e)[:120]}"
        return 1
    finally:
        for k, v in saved.items():
            globals()[k] = v
    raise AssertionError(f"calibrate self-test ({label}): a planted defect was not refused")


def _mixed_rows_exact():
    """rows_from_toks on a mixed input equals this list exactly (a range, an empty node, a missing attribute, a None head, a "_" head, True)"""
    got = rows_from_toks([_Tok(id=1, head=2, deprel="det", upos="DET"), _Tok(id="2", head=None, deprel=None, upos=None), _Tok(id="3-4", head="_", deprel="_", upos="_"),
                          _Tok(id="3.1", head="_", deprel="_", upos="_"), _Tok(id=True, head=1, deprel="x", upos="X"), _Tok(id=5), _Tok(id="6", head="_", deprel="d", upos="u")])
    want = [{"id": 1, "head": 2, "deprel": "det", "upos": "DET"}, {"id": 2, "head": 0, "deprel": "", "upos": ""},
            {"id": None, "head": None, "deprel": None, "upos": None}, {"id": 6, "head": "_", "deprel": "d", "upos": "u"}]
    assert got == want, "clause_span calibration: rows_from_toks changed on a mixed input"


def _meta():
    _mixed_rows_exact()
    clean = [p for p in PLANTS if p[0].startswith("clean relative")][0]
    n = _expect_refusal("a plant with a wrong expectation", "(plants)", plants=PLANTS + [("wrong", clean[1], "extraposed", ())])
    n += _expect_refusal("a mutation no plant is named to kill", "to kill: ['flip:input_type']", plants=[p for p in PLANTS if "flip:input_type" not in p[3]])
    n += _expect_refusal("a set element no plant is named to kill", "to kill: ['drop:NOMINAL:PROPN']", plants=[p for p in PLANTS if "drop:NOMINAL:PROPN" not in p[3]])
    n += _expect_refusal("a kill claim that changes nothing", "did not change", plants=PLANTS + [("idle", clean[1], OK, ("flip:far",))])
    n += _expect_refusal("a kill claim naming no mutation", "name no mutation", plants=PLANTS + [("ghost", clean[1], OK, ("flip:no_such_condition",))])
    try:                                                   # the refusal test itself must refuse a calibration that does NOT raise
        _expect_refusal("nothing wrong", "x", plants=PLANTS)
    except AssertionError as e:
        assert "was not refused" in str(e), "clause_span calibration: the refusal test failed for another reason"
        n += 1
    else:
        raise AssertionError("clause_span calibration: the refusal test accepted a calibration that did not refuse")
    _DROP.add(("SENT_RELS", "advcl"))                      # m() drops one element of one set, not the element everywhere
    try:
        assert m("CLAUSE_RELS", "advcl") and not m("SENT_RELS", "advcl"), "clause_span calibration: m() dropped an element from another set"
        n += 1
    finally:
        _DROP.clear()
    SETS["NOMINAL"].add("X")
    try:
        n += _expect_refusal("a set element added", "frozen snapshot")
    finally:
        SETS["NOMINAL"].discard("X")
    n += _expect_refusal("FAR moved", "FAR is pinned", setglobs={"FAR": 7}, globs=["FAR"])
    return n


NPLANTS, NMUTATIONS = calibrate()
assert NPLANTS == len(PLANTS) and NMUTATIONS > 0, "clause_span calibration: calibrate() returned a count that is not the plants"
NMETA = _meta()
assert NMETA == 9, "clause_span calibration: the self-test did not run every check"
# the self-test restores what it perturbed: confirm it did, so a dropped restore cannot leave the module altered
assert FAR == 6 and {k: sorted(v) for k, v in SETS.items()} == FROZEN, "clause_span: the calibration self-test left a set or FAR altered"
CALIBRATED = NPLANTS > 0 and NMETA == 9
