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
  unchecked:ids / :id-range / :cycle / :relativizer-is-governor   the sentence or the call cannot be checked, with the reason

Order matters in two places. far-attachment is tested BEFORE intervening-nominal on purpose: a long gap nearly always holds a nominal, so the
other order would hide every far-attachment fault; intervening-nominal exists only to keep a near genitive-like construction ("the king of the
land which") from being flagged. Vocative and discourse tokens attached to the governor or an ancestor are matrix material inside the hull and
are exempt; parataxis and appos there are the flagged "parenthetical attached outside".

Rows: a list of dicts {"id", "head", "deprel", "upos"} (id 1..n, head 0 = root). rows_from_toks() adapts the parse's Tok objects.
calibrate() runs on import: every named condition and every set element is a named mutation, each must be killed by a plant that lists it
(a table of kills), and every condition in this source must be in that table; a failure raises, so a build that imports this refuses to report.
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
    for k in gap:
        top = k
        while R[top]["head"] in gap:
            top = R[top]["head"]
        # a matrix dependent inside the hull (a discontinuous span) is no fault; a parenthetical, or a token attached off the governor's line, is
        if c("gap_head_not_anc", R[top]["head"] not in anc) or c("gap_paren", m("PAREN_RELS", R[top]["deprel"])):
            return True
    return False


def clause_span_check(S, clause_head, rel_index):
    n = len(S)
    if c("ids_not_contiguous", [r["id"] for r in S] != list(range(1, n + 1))):
        return "unchecked:ids"
    if c("clause_head_out_of_range", not 1 <= clause_head <= n) or c("rel_out_of_range", not 1 <= rel_index <= n):
        return "unchecked:id-range"
    R = {r["id"]: r for r in S}
    if c("head_out_of_range", any(not 0 <= r["head"] <= n for r in S)) \
            or c("head_cycle", _has_cycle(R, n)):
        return "unchecked:cycle"
    kids = {}
    for r in S:
        kids.setdefault(r["head"], []).append(r["id"])
    ch, rel = R[clause_head], R[rel_index]
    gov = ch["head"]
    if c("rel_is_governor", gov != 0 and rel_index == gov):
        return "unchecked:relativizer-is-governor"
    sub = _subtree(kids, clause_head)
    lo, hi = min(sub), max(sub)
    if c("rel_is_adv", rel["upos"] == "ADV"):
        return "rel-adverb"

    if not c("is_relative", m("RELATIVE_RELS", ch["deprel"])):
        if c("sent_deprel", m("SENT_RELS", ch["deprel"])) and c("sent_has_gov", gov != 0) and \
                (c("sent_gov_verb", m("SENT_GOV_UPOS", R[gov]["upos"])) or c("sent_gov_clause", m("CLAUSE_RELS", R[gov]["deprel"]))):
            return "sentential"
        if c("ff_arg_rel", m("ARG_RELS", ch["deprel"])) and c("ff_rel_pron", rel["upos"] == "PRON") and c("ff_rel_child", rel["head"] == clause_head):
            return "free-or-fused"
        return "span-flagged:dangling-edge" if _dangling(R, sub, lo, hi, gov) else "no-structural-fault-found"

    # a relative call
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
    return "span-flagged:dangling-edge" if _dangling(R, sub, lo, hi, gov) else "no-structural-fault-found"


# ---------------------------------------------------------------- planted cases (hand-built rows; no verse, no corpus wording)
OK, WH, NR, FAR_, EXT, INT_, FF, SENT, RADV, DANG = (
    "no-structural-fault-found", "span-flagged:wrong_head", "span-flagged:no_relcl", "span-flagged:far-attachment", "extraposed",
    "intervening-nominal", "free-or-fused", "sentential", "rel-adverb", "span-flagged:dangling-edge")
UI, UR, UC, UG = "unchecked:ids", "unchecked:id-range", "unchecked:cycle", "unchecked:relativizer-is-governor"
PLANTS = []          # (name, [(form, upos, head, deprel)], clause_head, relativizer, expected, kills)


def plant(name, toks, ch, rel, want, *kills):
    PLANTS.append((name, list(toks), ch, rel, want, tuple(kills)))


def rel_call(gov_upos, gov_deprel, clause_deprel="acl:relcl", rel_upos="PRON"):
    """1 verb (root), 2 governor, 3 relativizer, 4 clause verb (hangs on 2)"""
    return [("V", "VERB", 0, "root"), ("G", gov_upos, 1, gov_deprel), ("rel", rel_upos, 4, "nsubj"), ("C", "VERB", 2, clause_deprel)], 4, 3


def nonrel_call(clause_deprel, rel_upos="PRON", rel_head=3, gov_upos="VERB", gov_deprel="root", gov_head=0):
    """1 governor, 2 relativizer, 3 clause head (hangs on 1), 4 its object"""
    return [("G", gov_upos, gov_head, gov_deprel), ("rel", rel_upos, rel_head, "nsubj"), ("C", "VERB", 1, clause_deprel), ("X", "NOUN", 3, "obj")], 3, 2


# --- must-not shapes (no structural fault found)
plant("clean relative: the man who came",
      [("the", "DET", 2, "det"), ("man", "NOUN", 0, "root"), ("who", "PRON", 4, "nsubj"), ("came", "VERB", 2, "acl:relcl")], 4, 3, OK,
      "flip:nom_upos", "flip:between_nonempty", "flip:is_relative_x")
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
plant("vocative on the matrix root inside the hull (the man who, O king, came saw it)", _disc("king", "NOUN", 6, "vocative"), 5, 3, OK, "drop:PAREN_RELS:vocative_x")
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
       ("good", "ADJ", 2, "acl:relcl")], 6, 4, EXT, "flip:far", "flip:nominal_between_x")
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
for el in sorted(CLAUSE_RELS):
    t, ch_, rl_ = nonrel_call("advcl", gov_upos="NOUN", gov_deprel=el)
    plant(f"advcl on a clause-head governor ({el})", t, ch_, rl_, SENT, f"drop:CLAUSE_RELS:{el}", "flip:sent_gov_clause" if el == "ccomp" else "flip:sent_gov_clause_x")
t, ch_, rl_ = nonrel_call("advcl", gov_head=0, gov_deprel="advcl", gov_upos="VERB")
t[2] = ("C", "VERB", 0, "advcl")          # the clause head is itself the root: no governor
plant("an advcl with no governor is not sentential", t, 3, 2, OK, "flip:sent_has_gov")
# free-or-fused: every argument relation, and the non-matches
for el in sorted(ARG_RELS):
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
plant("a parenthetical (parataxis) attached outside the span", _d("think", "VERB", 6, "parataxis"), 5, 3, DANG, "drop:PAREN_RELS:parataxis", "flip:gap_outside_sub", "flip:gap_paren")
plant("an appositive attached outside the span", _d("king", "NOUN", 2, "appos"), 5, 3, DANG, "drop:PAREN_RELS:appos")
plant("a gap token attached off the governor's line", _d("then", "ADV", 7, "advmod"), 5, 3, DANG, "flip:gap_head_not_anc")
plant("a PUNCT gap token attached off the governor's line is flagged like any token", _d(",", "PUNCT", 7, "punct"), 5, 3, DANG)
plant("a PUNCT gap token attached to the root is exempt like any matrix dependent", _d(",", "PUNCT", 6, "punct"), 5, 3, OK)
plant("a non-relative call with a parenthetical attached outside",
      [("said", "VERB", 0, "root"), ("that", "SCONJ", 5, "mark"), ("I", "PRON", 4, "nsubj"), ("think", "VERB", 1, "parataxis"), ("came", "VERB", 1, "ccomp")],
      5, 2, DANG)
# unchecked
plant("ids not contiguous", [("the", "DET", 2, "det"), ("man", "NOUN", 0, "root"), ("x", "NOUN", 2, "obj")], 2, 1, UI, "flip:ids_not_contiguous")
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
for u in sorted(NOMINAL):
    t, ch_, rl_ = rel_call(u, "obj")
    plant(f"a {u} governor", t, ch_, rl_, OK, f"drop:NOMINAL:{u}")
for u in sorted(DETADJ):
    for rel_ in sorted(NOMINAL_RELS):
        t, ch_, rl_ = rel_call(u, rel_)
        plant(f"a {u} governor with deprel {rel_}", t, ch_, rl_, OK, f"drop:NOMINAL_RELS:{rel_}", f"drop:DETADJ:{u}",
              *(("flip:nom_detadj", "flip:nom_rel") if (u == "DET" and rel_ == "obj") else ()))
    t, ch_, rl_ = rel_call(u, "det" if u == "DET" else "amod")
    plant(f"a {u} governor with a non-nominal deprel", t, ch_, rl_, WH, *(("flip:nom_rel",) if u == "DET" else ()))
t, ch_, rl_ = rel_call("VERB", "obj")
plant("a verb governor", t, ch_, rl_, WH)
t, ch_, rl_ = rel_call("NOUN", "obj", clause_deprel="acl")
plant("a bare acl on a noun is a relative call", t, ch_, rl_, OK)


# ---------------------------------------------------------------- calibration
def _run(p):
    name, spec, ch_, rel_, _w, _k = p
    S = [{"id": i, "head": h, "deprel": d, "upos": u} for i, (_f, u, h, d) in enumerate(spec, 1)]
    if name == "ids not contiguous":
        S[2]["id"] = 5
    try:
        return clause_span_check(S, ch_, rel_)
    except Exception as e:                       # a mutation that crashes the check has changed it
        return f"EXC:{type(e).__name__}"


def calibrate():
    bad = [f"{p[0]}: wanted {p[4]}, got {_run(p)}" for p in PLANTS if _run(p) != p[4]]
    assert not bad, "clause_span calibration (plants): " + " | ".join(bad)
    src = Path(__file__).read_text(encoding="utf-8")
    body = src.split("# ---------------------------------------------------------------- planted cases")[0]
    flips = set(re.findall(r'\bc\("([a-z_0-9]+)"', body))
    drops = {f"drop:{s}:{e}" for s, v in SETS.items() for e in v}
    required = {f"flip:{f}" for f in flips} | drops
    claimed = {k for p in PLANTS for k in p[5]}
    # "_x" marks a kill claim kept only to document a condition another plant already kills; it is not counted
    claimed = {k for k in claimed if not k.endswith("_x")}
    missing = sorted(required - claimed)
    assert not missing, f"clause_span calibration: mutations no plant is named to kill: {missing}"
    fails = []
    for p in PLANTS:
        for kname in (k for k in p[5] if not k.endswith("_x")):
            kind, rest = kname.split(":", 1)
            if kind == "flip":
                _FLIP.add(rest)
            else:
                s, e = rest.split(":", 1)
                _DROP.add((s, e))
            try:
                changed = _run(p) != p[4]
            finally:
                _FLIP.clear(); _DROP.clear()
            if not changed:
                fails.append(f"{kname} <- '{p[0]}'")
    assert not fails, "clause_span calibration: claimed kills that did not change: " + " | ".join(fails)
    return len(PLANTS), len(required)


NPLANTS, NMUTATIONS = calibrate()
