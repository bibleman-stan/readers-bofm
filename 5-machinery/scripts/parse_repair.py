#!/usr/bin/env python3
"""Deterministic parse repairs for systematic stanza mis-parses of Early-Modern
English. Applied at parse load-time (idempotent), BEFORE the binding rules run --
the same architectural slot as archaic_normalize (which repairs morphology); this
repairs ATTACHMENT. Each repair targets a NAMED, structurally-detectable mis-parse
class, never a single verse.

BOFM-R-INV  Inverted speech-attribution ("thus saith THE LORD, I have led...", "said HE,
       I have seen..."). stanza puts the POSTPOSED speech-subject ("the Lord", "he")
       as a non-subject (obj/nmod) of the QUOTED verb instead of the subject of the
       verbum dicendi, so the subject lands inside the quote and any speech-release
       strands it. Repair: re-attach that postposed nominal to the speech verb as its
       nsubj. After this, the M2 direct-speech release renders "thus saith the Lord,"
       as the frame line and the quotation as its own ATU(s).

BOFM-R-WLD  EME desiderative "would" ("I would THAT ye should remember ..." = "I wish/
       desire that ..."). stanza tags this volitional matrix "would" as a stranded
       modal AUX -- NOT as `aux` of a finite verb (the modal reading), but as a
       clause-level node (conj/parataxis/root/reparandum/acl/advcl/ccomp) with NO
       lexical verb of its own, its content sitting in the FOLLOWING `that`-clause.
       So the desiderative "would" surfaces as a stranded fragment ("...therefore I
       would" / "that ye should remember ..."). Repair: when "would" is a clause-level
       node (deprel != aux) whose IMMEDIATELY-following content token is a `that`
       SCONJ-mark heading a clause, re-tag "would" -> main VERB and re-attach that
       `that`-clause head as "would"'s `ccomp`. The existing complement-bind (fabric
       ccomp default) then reunites "I would that ye should remember ..." as one ATU.
       Discriminator is punctuation-invariant: "would" deprel (NOT aux = not a modal
       of a finite verb) + the `that` complementizer lexeme + clause-head attachment;
       the comma after "would" is never consulted. The 546 modal-AUX "would believe"/
       "would not give" cases (deprel == aux) are untouched -- only the small
       desiderative-matrix class re-tags. LOAD-BEARING: validated by Alma 32:22 render
       regression test -- disabling BOFM-R-WLD strands "and I would" as its own line
       (verified 2026-05-26; the consistency audit's "output-inert" finding was
       incorrect for this verse).

BOFM-R-LIKEN  The bare verb "liken" lemmatized "like" (its past "likened" gets "liken"): a lemma repair, so rules that
       read the verb liken (SEAM_W119, w119 / FW-BAR-COMP) see every form. Keyed on the form and a verbal tag; the
       adjective / preposition "like" is never touched. Calibrated by calibrate_liken (run in seam_sim's calibration).
"""
import sys
import scripts.bofm_generate  # noqa: F401 (ensures package import path)
from scripts.bofm_v1_fabric import _VERBA_DICENDI


import os as _os


def _i(v):
    try:
        return int(v)
    except (TypeError, ValueError):
        return None


def _repair_inverted_speech(sent):
    """BOFM-R-INV. Returns count of re-attachments made in this sentence."""
    n = 0
    for v in sent:
        if (v.lemma or "").lower() not in _VERBA_DICENDI:
            continue
        # the verbum dicendi must NOT already have its own subject (the inverted
        # mis-parse is precisely the case where stanza failed to give it one).
        if any(_i(c.head) == _i(v.id) and (c.deprel or "").split(":")[0] in ("nsubj", "csubj")
               for c in sent):
            continue
        # its quoted complement
        ccomp = next((c for c in sent if _i(c.head) == _i(v.id)
                      and (c.deprel or "").split(":")[0] == "ccomp"), None)
        if ccomp is None:
            continue
        # postposed subject: a PROPN/PRON bound to the QUOTED verb as a NON-subject,
        # sitting immediately after the speech verb (the mis-grabbed attribution).
        for s in sent:
            if s.upos == "PROPN" and _i(s.head) == _i(ccomp.id) \
               and (s.deprel or "").split(":")[0] not in ("nsubj", "csubj", "vocative") \
               and 0 < (_i(s.id) - _i(v.id)) <= 3:
                s.head = v.id
                s.deprel = "nsubj"
                n += 1
                break
    return n


def _repair_desiderative_would(sent):
    """BOFM-R-WLD. Re-tag a stranded EME desiderative "would" to a main VERB governing its
    following `that`-clause as `ccomp`. Returns count of re-tags made."""
    n = 0
    toks = sorted(sent, key=lambda t: (_i(t.id) if _i(t.id) is not None else 0))
    for idx, w in enumerate(toks):
        if (w.form or "").lower() != "would":
            continue
        # MODAL guard: a `would` serving as `aux` of a finite verb ("would believe",
        # "would not give") is the 546-case modal reading -> never touched. Only a
        # CLAUSE-LEVEL `would` (it is a node in its own right, not an auxiliary) can
        # be the stranded desiderative matrix.
        wbase = (w.deprel or "").split(":")[0]
        if wbase == "aux":
            continue
        # REPARANDUM guard: stanza's `reparandum` (disfluency/restart) relation marks a
        # BROKEN sub-tree -- re-rooting a `that`-clause onto a reparandum-`would` shatters
        # the clause-atom grouping (the verse explodes into per-token lines). These
        # cases ALSO already render bound in the deployed edition (the `would that` is
        # glued within a larger clause), so there is nothing to repair. Restrict BOFM-R-WLD
        # to genuine clause-node attachments (conj/parataxis/root/advcl/acl/ccomp/csubj),
        # where `would` is a real but DISCONNECTED node that strands at render.
        if wbase not in ("conj", "parataxis", "root", "advcl", "acl", "ccomp", "csubj"):
            continue
        # The immediately-following CONTENT token must be the `that` complementizer
        # (SCONJ `mark`) -- "would THAT ...". (Skip intervening punctuation only.)
        rest = [t for t in toks[idx + 1:] if (t.form or "").strip(",;:.!?—–’\"()")]
        nxt = rest[0] if rest else None
        if nxt is None or (nxt.form or "").lower() != "that" \
           or (nxt.deprel or "") != "mark" or nxt.upos != "SCONJ":
            continue
        # The `that`-clause head is the token `that` attaches to as its mark.
        clause_head = next((t for t in sent if _i(t.id) == _i(nxt.head)), None)
        if clause_head is None:
            continue
        # NO-LOOP restructure (a64, 2026-12-02; lever-2 review Q3): when "would" already sits
        # INSIDE the that-clause (the parse hung it under the clause head), hanging the clause head on
        # it closes a cycle (2 Ne 1:12; Mosiah 4:11, 4:24, 4:26). The grammar is the same either way -
        # "I would that ye would remember" = would + its that-complement - so "would" takes the
        # clause head's place in the tree, and the clause hangs on it. One tree, the bond kept.
        by_id = {_i(t.id): t for t in sent}
        anc, seen, inside = w, set(), False
        while anc is not None and _i(anc.head) not in (None, 0) and _i(anc.id) not in seen:
            seen.add(_i(anc.id))
            if _i(anc.head) == _i(clause_head.id):
                inside = True
                break
            anc = by_id.get(_i(anc.head))
        if inside:
            w.head, w.deprel = clause_head.head, clause_head.deprel
            w.upos = "VERB"
            clause_head.head = w.id
            clause_head.deprel = "ccomp"
            n += 1
            continue
        # Re-tag: "would" becomes the desiderative main VERB; the that-clause head
        # becomes its `ccomp`. Keep "would"'s own deprel/head (its slot in the tree
        # is fine -- conj of the prior speech verb in Alma 32:22, etc.); we only give
        # it the complement so the complement-bind reunites the two segments.
        w.upos = "VERB"
        clause_head.head = w.id
        clause_head.deprel = "ccomp"
        n += 1
    return n


def _verb_lemma(t):
    """Lemma, with the EModE -eth/-est ending stripped when stanza left it on."""
    lem = (t.lemma or t.form or "").lower()
    for suf in ("eth", "est"):
        if lem.endswith(suf) and len(lem) > len(suf) + 2:
            return lem[: -len(suf)]
    return lem


def _repair_orphaned_complement(sent):
    """BOFM-R-CMP. Give a complement-taking verb back the complement clause stanza hung
    elsewhere. Returns count of re-attachments made.

    Class: a verb of knowing/saying/willing (the stack detector's single-complement
    verb class, `_PARALLEL_STACK_EXCLUDE_VERBS`) that has NO complement of its own
    (no obj/ccomp/xcomp/csubj child), immediately followed (punctuation skipped) by a
    complementizer -- "that", or "but what" / "but that" (EModE "who knoweth but what
    ..." = "who knows whether ... not"). stanza attaches the clause that complementizer
    opens somewhere else -- to a verb before it (Mosiah 29:7 "who knoweth / but what my
    son ... should turn" hung on the verse's opening "if"; Alma 36:30 "ought to know as I
    do know, / that inasmuch as ... ye shall prosper" hung on "ought", with "that" read
    as an adverb), or as a coordinate (Alma 58:35 "we do not know / but what ye are
    unsuccessful" read as "know, but ..."). The same sentence of Alma 36:30 shows the
    correct parse two clauses later ("ought to know also, that ... ye shall be cut off",
    ccomp of know) and that line already binds.

    Repair: the clause head is the highest ancestor of the complementizer that still
    lies AFTER the verb; it becomes the verb's `ccomp`, and the complementizer its
    `mark`. The fabric's BOFM-R17 complement-bind (ccomp with a subordinating mark) then
    keeps what is known on the line of "know"."""
    from scripts.bofm_generate import _PARALLEL_STACK_EXCLUDE_VERBS
    n = 0
    toks = sorted(sent, key=lambda t: (_i(t.id) if _i(t.id) is not None else 0))
    by_id = {_i(t.id): t for t in toks}
    COMP = ("obj", "ccomp", "xcomp", "csubj")
    for idx, v in enumerate(toks):
        if v.upos != "VERB" or _verb_lemma(v) not in _PARALLEL_STACK_EXCLUDE_VERBS:
            continue
        if any(_i(c.head) == _i(v.id) and (c.deprel or "").split(":")[0] in COMP for c in toks):
            continue
        rest = [t for t in toks[idx + 1:] if t.upos != "PUNCT"]
        if not rest:
            continue
        f0 = (rest[0].form or "").lower()
        if f0 == "that":
            comp = rest[0]
        elif f0 == "but" and len(rest) > 1 and (rest[1].form or "").lower() in ("what", "that"):
            comp = rest[0]
        else:
            continue
        # "that" as a determiner/pronoun ("know that man") is not a complementizer: it
        # then heads or modifies a nominal, which would be the verb's obj (excluded above)
        if f0 == "that" and (comp.deprel or "").split(":")[0] in ("det", "nsubj", "obj"):
            continue
        # climb to the highest ancestor still after the verb (guard against head loops)
        head, seen = comp, set()
        while True:
            up = by_id.get(_i(head.head))
            if up is None or _i(up.id) in seen or _i(up.id) <= _i(v.id):
                break
            seen.add(_i(up.id))
            head = up
        if head is comp or _i(head.head) == _i(v.id) and (head.deprel or "").startswith("ccomp"):
            continue
        # never attach a clause under a verb that sits INSIDE that clause - it makes a
        # loop and the tree (and every line drawn from it) falls apart. Alma 46:27 "who
        # knoweth but what the remnant … are those …" is parsed with "knoweth" already
        # inside the clause, which the existing fabric then reads correctly.
        up, seen = v, set()
        while up is not None and _i(up.id) not in seen and _i(up.id) != _i(head.id):
            seen.add(_i(up.id))
            up = by_id.get(_i(up.head))
        if up is not None and _i(up.id) == _i(head.id):
            continue
        head.head, head.deprel = v.id, "ccomp"
        comp.head, comp.deprel, comp.upos = head.id, "mark", "SCONJ"
        n += 1
    return n


def _repair_must_needs(sent):
    """BOFM-R-NEEDS. EModE "must needs <verb>" = "must necessarily <verb>": "needs" is an
    adverb. stanza reads it as the verb "need" and hangs the real verb on it as a separate
    clause, so "wherefore there must needs / be a place of filthiness prepared" splits
    (1 Ne 15:34). Repair: the following verb takes over "needs"' place in the tree (its
    head, relation and dependents); "needs" becomes its advmod. Returns count."""
    n = 0
    toks = sorted(sent, key=lambda t: (_i(t.id) if _i(t.id) is not None else 0))
    for k, t in enumerate(toks):
        if (t.form or "").lower() != "needs" or t.upos not in ("VERB", "AUX", "NOUN"):
            continue
        prev = toks[k - 1] if k > 0 else None
        if prev is None or (prev.form or "").lower() != "must":
            continue
        nxt = next((x for x in toks[k + 1:] if x.upos != "PUNCT"), None)
        if nxt is None or nxt.upos not in ("VERB", "AUX") or _i(nxt.head) != _i(t.id):
            continue
        for c in toks:                       # dependents of "needs" move to the real verb
            if _i(c.head) == _i(t.id) and c is not nxt:
                c.head = nxt.id
        nxt.head, nxt.deprel = t.head, t.deprel
        if nxt.upos == "AUX":
            nxt.upos = "VERB"
        t.head, t.deprel, t.upos = nxt.id, "advmod", "ADV"
        n += 1
    return n


def _repair_crossing_clause(sent, parallel_guard=True):
    """BOFM-R-CROSS. A clause hung back ACROSS a later coordinate clause. Returns count.

    Class: clause D is attached to verb H, but between them stands the head C of a
    coordinate clause that itself hangs higher up (head(C) < H < C < D) - the arc H->D
    crosses the arc head(C)->C. English dependency trees essentially never cross; when
    stanza produces one, D belongs to the clause it follows. Mormon 3:16 "…I utterly
    refused to go up against mine enemies; and I did even as the Lord had commanded me"
    ("even as …" hung on "refused", stranding "and I did"); Ether 15:15 "…and they fought
    all that day, and conquered not" ("conquered" hung on an earlier verb, splitting it
    from "fought"). Repair: D's head becomes the nearest such C; its relation is kept.

    Exception, parallel subordination: a coordinate D that opens with the SAME subordinator
    as H ("…bless my God … that he brought our fathers out … ( and no one knew it … ) and
    that he hath given me …", 3 Ne 5:20) is the second member of H's own pair - the repeated
    complementizer says which clause it coordinates with - while C, a bare main clause, is a
    parenthesis that the parse hung high on a distant verb. Re-hanging D on C would make it a
    conjunct of the parenthesis. Test (tree only, no word list, no punctuation): D is `conj`,
    D and H each have a `mark` child of the same form, and C has none of that form.
    The guard keys on a closed-class function word - the mark's form - which is a feature of the tree,
    not an exception list: no verse and no content word is named.  A subordinator that is repeated is
    how English marks the second member of a coordinate subordinate pair.
    `parallel_guard=False` restores the unguarded behaviour (the calibration plants it)."""
    n = 0
    toks = sorted(sent, key=lambda t: (_i(t.id) if _i(t.id) is not None else 0))
    by_id = {_i(t.id): t for t in toks}
    CLAUSAL = ("advcl", "conj", "ccomp", "xcomp", "parataxis")
    for d in toks:
        if d.upos not in ("VERB", "AUX") or (d.deprel or "").split(":")[0] not in CLAUSAL:
            continue
        h = by_id.get(_i(d.head))
        if h is None or _i(h.id) >= _i(d.id):
            continue
        dk = [s for s in toks if _i(s.head) == _i(d.id)]
        # D is a FINITE dependent: an infinitive ("and to keep the peace", Alma 50:39) or
        # participle belongs to a run of its own kind, and a clause with its own subject and
        # no subordinator ("behold the armies … had followed", Alma 28:1) is independent -
        # neither is what this repair is about
        if any((s.deprel or "") == "mark" and (s.form or "").lower() == "to" for s in dk) \
                or (d.form or "").lower().endswith("ing") \
                or any((s.form or "").lower() in ("having", "being") for s in dk if (s.deprel or "").startswith("aux")):
            continue
        own_subj = any((s.deprel or "").split(":")[0] in ("nsubj", "csubj") for s in dk)
        marked = any((s.deprel or "") == "mark" or s.upos == "SCONJ" for s in dk)
        if own_subj and not marked:
            continue
        # C must hang on one of H's ANCESTORS - only then does its arc enclose H and cross
        # H->D. A fused multi-sentence parse (2 Ne 27:27) otherwise sends D to an unrelated
        # clause far away
        anc, up, seen = set(), by_id.get(_i(h.head)), set()
        while up is not None and _i(up.id) not in seen:
            seen.add(_i(up.id)); anc.add(_i(up.id))
            up = by_id.get(_i(up.head))
        # C must be an INDEPENDENT clause - its own subject: once a new subject has taken
        # over, nothing after it can still belong to the earlier verb. (Without this the
        # repair also caught UD's first-conjunct attachment of participial and imperative
        # runs, merging lines the misparse had happened to keep apart - Mosiah 8:8.)
        crossers = [c for c in toks
                    if _i(h.id) < _i(c.id) < _i(d.id) and c.upos in ("VERB", "AUX")
                    and (c.deprel or "").split(":")[0] in ("conj", "parataxis")
                    and by_id.get(_i(c.head)) is not None and _i(c.head) < _i(h.id)
                    and _i(c.head) in anc
                    and any(_i(s.head) == _i(c.id) and (s.deprel or "").split(":")[0]
                            in ("nsubj", "csubj") for s in toks)
                    and not any(_i(s.head) == _i(d.id) and (s.deprel or "").split(":")[0]
                                in ("nsubj", "csubj") and _i(s.id) < _i(c.id) for s in toks)]
        if not crossers:
            continue
        c = max(crossers, key=lambda t: _i(t.id))
        if parallel_guard and (d.deprel or "").split(":")[0] == "conj":
            def _marks(x):
                return {(s.form or "").lower() for s in toks
                        if _i(s.head) == _i(x.id) and (s.deprel or "") == "mark"}
            shared = _marks(d) & _marks(h)
            if shared and not (shared & _marks(c)):
                continue
        # never make a loop: c must not sit inside d's own subtree
        up, seen = c, set()
        while up is not None and _i(up.id) not in seen and up is not d:
            seen.add(_i(up.id))
            up = by_id.get(_i(up.head))
        if up is d:
            continue
        d.head = c.id
        n += 1
    return n


def _repair_crossing_conjunct(sent):
    """BOFM-R-CROSS-N. The nominal twin of BOFM-R-CROSS: a coordinated NOUN hung back across the start
    of another clause. Returns count.

    Class: nominal conj D attached to H, where some word between them hangs OUTSIDE the
    span H..D (the arcs cross). Alma 57:25 "…who had fainted because of the loss of blood;
    nevertheless, according to the goodness of God, and to our great astonishment, and also
    the joy of our whole army, there was not one soul …" - "joy" hung on "loss" (in the
    clause before "nevertheless"), so "and also the joy of our whole army" was cut off from
    the phrase it closes. Repair: D joins the coordination of the nearest noun before it
    that lies in the crossing material (UD attaches every conjunct to the first)."""
    n = 0
    toks = sorted(sent, key=lambda t: (_i(t.id) if _i(t.id) is not None else 0))
    by_id = {_i(t.id): t for t in toks}
    NOM = ("NOUN", "PROPN")
    for d in toks:
        rel = (d.deprel or "").split(":")[0]
        if d.upos not in NOM or rel not in ("conj", "obj", "iobj"):
            continue
        h = by_id.get(_i(d.head))
        if h is None or _i(h.id) >= _i(d.id):
            continue
        # an OBJECT can only belong to a verb: hung on a noun it is a misparse (Ether 9:24
        # "his wife died … And it came to pass that Coriantum took to wife, in his old age, a
        # young maid" - "maid" hung as object of the first sentence's "wife")
        if rel in ("obj", "iobj") and h.upos in ("VERB", "AUX"):
            continue
        lo, hi = _i(h.id), _i(d.id)

        def _escapes(t):
            """t's head chain leaves the span lo..hi without passing through h."""
            up, seen = t, set()
            while up is not None and _i(up.id) not in seen:
                seen.add(_i(up.id))
                if up is h:
                    return False
                nxt = by_id.get(_i(up.head))
                if nxt is None or not (lo <= _i(nxt.id) <= hi):
                    return True
                up = nxt
            return False

        between = [t for t in toks if lo < _i(t.id) < hi and t.upos != "PUNCT"]
        if not any(_escapes(t) for t in between):
            continue                          # projective: nothing to repair
        if rel in ("obj", "iobj"):
            v = next((t for t in reversed(between) if t.upos == "VERB" and _escapes(t)), None)
            if v is not None:
                d.head = v.id
                n += 1
            continue
        y = next((t for t in reversed(between) if t.upos in NOM and _escapes(t)
                  and (t.deprel or "").split(":")[0] in ("conj", "obl", "obj", "nsubj", "nmod", "appos")), None)
        if y is None:
            continue
        first = by_id.get(_i(y.head)) if (y.deprel or "").split(":")[0] == "conj" else y
        # the new head is a noun (Jarom 1:8: "silver" was itself hung on the verb
        # "multiplied" - following it would make a noun the conjunct of a verb), and the
        # material crossed belongs to ANOTHER clause: a crossing inside one long noun list
        # (Helaman 3:14) is the list's internal shape, not a phrase hung across a clause
        if first is None or first is d or first.upos not in NOM:
            continue
        if _clause_of(y, by_id) is _clause_of(h, by_id):
            continue
        d.head = first.id
        n += 1
    return n


def _repair_fronted_coordinated_phrase(sent):
    """BOFM-R-CC. "he should impart more abundantly; and of him that had but little, but little
    should be required" (Mosiah 18:27): stanza hangs "and of him that had but little" on the
    verb BEFORE it ("impart"), coordinator and all, so the line breaks after it. A phrase
    (not a conjunct) carrying its own "and" opens the coordinated clause that follows: when
    V has a later conj clause C with no coordinator of its own, the phrase and its "and" are
    C's (fronted before C). Returns count."""
    n = 0
    toks = sorted(sent, key=lambda t: (_i(t.id) if _i(t.id) is not None else 0))
    by_id = {_i(t.id): t for t in toks}
    for x in toks:
        rel = (x.deprel or "").split(":")[0]
        if rel not in ("obl", "advmod", "obj", "iobj") or x.upos == "PUNCT":
            continue
        cc = next((c for c in toks if _i(c.head) == _i(x.id) and (c.deprel or "") == "cc"
                   and _i(c.id) < _i(x.id)), None)
        if cc is None:
            continue
        # "eighty and four years" (4 Ne 1:20): an "and" inside a numeral is no clause opener
        if x.upos == "NUM" or any(t.upos == "NUM" and _i(cc.id) < _i(t.id) <= _i(x.id) for t in toks):
            continue
        v = by_id.get(_i(x.head))
        if v is None or v.upos not in ("VERB", "AUX") or _i(v.id) > _i(x.id):
            continue
        xs = max(_i(t.id) for t in toks if t is x or _descends(t, x, by_id))
        c = next((t for t in toks if _i(t.id) > xs and _i(t.head) == _i(v.id)
                  and (t.deprel or "").split(":")[0] == "conj" and t.upos in ("VERB", "AUX")), None)
        # (C may carry a "but" of its own: in "but little should be required" it is the old
        # "only", which the parser tags a coordinator - the phrase's own "and" decides)
        if c is None:
            continue
        # nothing of V's own may stand between the phrase and C (else it is not fronted)
        if any(_i(t.head) == _i(v.id) and xs < _i(t.id) < _i(c.id) and t.upos != "PUNCT" for t in toks):
            continue
        x.head = c.id
        cc.head = c.id
        n += 1
    return n


def _descends(t, anc, by_id):
    up, seen = by_id.get(_i(t.head)), set()
    while up is not None and _i(up.id) not in seen:
        if up is anc:
            return True
        seen.add(_i(up.id)); up = by_id.get(_i(up.head))
    return False


_LIGHT_HEADS = {"them", "they", "he", "him", "those", "these", "all", "one", "ye", "you"}


_SG_FIN = {"is", "was", "hath", "has", "doth", "does"}        # third-singular finite auxiliary / copula forms
_PL_FIN = {"are", "were", "have"}                              # plural finite auxiliary / copula forms
_PAST_AUX = {"did", "had", "was", "were", "been"}


def _pron_number(pron):
    """he / him are singular, them / they / those / these plural, ye / you plural-or-second-person (ambiguous: 'you' may be
    one person, so it is clashed only by a third-singular mark, never by a bare or plural form). Anything else: None."""
    f = (pron.form or "").lower()
    if f in ("he", "him"):
        return "sg"
    if f in ("them", "they", "those", "these"):
        return "pl"
    if f in ("ye", "you"):
        return "you"
    return None


def _verb_number(v, old, toks):
    """The relative verb's own number from its surface marks only (never the lemma): 'sg3' = -eth / -s on the verb, or a
    finite is / was / hath / has / doth / does; 'sg2' = -est; 'pl' = a finite are / were / have; 'bare' = a bare plural
    present (a VERB with none of -eth / -est / -th / -s / -ed / -'d and no aux), counted ONLY when the clause it hangs on
    is a verb that is itself not past (no did / had / was / were / been and no -ed form) - otherwise a bare form may be an
    irregular past (smote, gave) that carries no number. A modal, did / had / been, a past form, or a nominal predicate
    without a copula form: None (cannot tell). The first auxiliary or copula (by position) decides."""
    marks = sorted((t for t in toks if _i(t.head) == _i(v.id) and (t.deprel.startswith("aux") or t.deprel == "cop")),
                   key=lambda t: _i(t.id))
    if marks:
        f = (marks[0].form or "").lower()
        return "sg3" if f in _SG_FIN else "pl" if f in _PL_FIN else None
    if v.upos != "VERB":
        return None
    f = (v.form or "").lower()
    if f.endswith("eth") or (f.endswith("s") and not f.endswith("ss")):
        return "sg3"
    if f.endswith("est"):
        return "sg2"
    if f.endswith(("ed", "th", "'d")):
        return None
    if old is not None and old.upos == "VERB" and not (old.form or "").lower().endswith("ed") \
            and not any(_i(t.head) == _i(old.id) and t.deprel.startswith("aux") and (t.form or "").lower() in _PAST_AUX
                        for t in toks):
        return "bare"
    return None


def _plural_noun(t):
    """Stated plural rule for a common noun (upos NOUN), from its surface form only, never the lemma: the form ends in -s
    (but not -ss: grass, press), or in -men or -ren (the suffix patterns of men, women, brethren, children). Two suffix
    tests, not a word list. Blind spot: unmarked or other irregular plurals (people, feet) and collectives (multitude,
    company) are NOT read as plural."""
    f = (t.form or "").lower()
    return t.upos == "NOUN" and ((f.endswith("s") and not f.endswith("ss")) or f.endswith(("men", "ren")))


def number_clash(pron, v, old, toks):
    """True when the relative verb's own number explicitly contradicts the pronoun's, so the relative cannot restrict it.
    Surface marks only (see _verb_number). Two directions, deliberately asymmetric (Stan 2026-12-12, read on 2 Ne 7:10,
    Alma 32:4, 3 Ne 20:40):
      - a singular-marked verb (-eth / -s, is / was / hath; -est) against a plural-marked pronoun (them / they / those /
        these; ye / you only against -eth / -s / is / was / hath): 'Who is among you that feareth' (the relative hangs on
        'Who'), 'him that bringeth ... unto them, that publisheth' (on 'him'). Always a clash.
      - a plural verb (are / were / have, or a bare plural present) against he / him: a clash ONLY when an explicit plural
        noun subject (_plural_noun) of the clause the relative hangs on stands before the pronoun, as the nearer real
        antecedent: 'all men should serve him who dwell' (Ether 13:2, on 'men'). Without one it is NOT a clash: a generic
        'him' ('he who' = 'all those who') takes a plural verb, and a collective noun (multitude, people, company) takes one
        too, so 'a great multitude unto him, who were those' (Alma 32:4, expected head 'multitude') is NOT skipped - a
        collective is not told from a singular noun without a word list, so that case is left firing and stays wrong.
    Blind spots, all of which keep the repair firing: past tense, modals and number-neutral verbs ('him that smote');
    collective and unmarked plural nouns; you / ye number; 'were' after a singular pronoun read as plural though it can be
    subjunctive ('him that were')."""
    pn, vn = _pron_number(pron), _verb_number(v, old, toks)
    if pn == "sg":
        return vn in ("pl", "bare") and old is not None and old.upos == "VERB" and any(
            _i(t.head) == _i(old.id) and t.deprel.startswith("nsubj") and _plural_noun(t) and _i(t.id) < _i(pron.id)
            for t in toks)
    if pn == "pl":
        return vn in ("sg3", "sg2")
    if pn == "you":
        return vn == "sg3"
    return False


def _repair_light_relative(sent):
    """BOFM-R-REL. "I will feed them that oppress thee with their own flesh" (1 Ne 21:26), "Wo unto
    them that join house to house" (2 Ne 15:8): a relative clause opening right after a light
    pronoun restricts that pronoun ("them that oppress" = "those who oppress"), but stanza
    often hangs it on another word, so the restrictive-relative bind never sees it and the
    line breaks between head and relative. Re-hang it on the pronoun. Returns count."""
    n = 0
    toks = sorted(sent, key=lambda t: (_i(t.id) if _i(t.id) is not None else 0))
    by_id = {_i(t.id): t for t in toks}
    words = [t for t in toks if t.upos != "PUNCT"]
    for k, pron in enumerate(words[:-1]):
        rel = words[k + 1]
        if (pron.form or "").lower() not in _LIGHT_HEADS or pron.upos != "PRON":
            continue
        # (not "which": it points to things, never to a person like them / him / you - "he doth
        # call you, which is the name of Christ", Alma 5:38, refers back to "his own name")
        if (rel.form or "").lower() not in ("that", "who", "whom"):
            continue
        v = by_id.get(_i(rel.head))
        if v is None or "relcl" not in (v.deprel or "") or _i(v.head) == _i(pron.id):
            continue
        # never make a loop: the pronoun must not sit inside the relative clause
        up, seen = pron, set()
        while up is not None and _i(up.id) not in seen and up is not v:
            seen.add(_i(up.id))
            up = by_id.get(_i(up.head))
        if up is v:
            continue
        # a partitive's relative restricts the partitive's head, not its pronoun: "one among you that doeth good" (Moroni
        # 10:25), "many among them who began" (Alma 1:22), "not one soul of them who did perish" (Alma 57:25) - the head
        # standing before the pronoun's own among / in phrase, or a quantifier head before its of-phrase. The parse audit
        # reversed this repair on that shape 14 times of 16 (atu-method's ruling on the fold, 2026-12-05); an of-phrase on a
        # plain noun keeps the repair ("the glory of him that created", Mosiah 4:12 - "him that" = "the one who")
        old = by_id.get(_i(v.head))
        if old is not None and _i(old.id) < _i(pron.id) and _i(pron.head) == _i(old.id) \
                and old.upos in ("NOUN", "PROPN", "NUM", "DET", "ADJ", "PRON"):
            preps = [(t.form or "").lower() for t in toks if _i(t.head) == _i(pron.id) and t.deprel == "case"]
            if any(p in ("among", "in") for p in preps) or ("of" in preps and partitive_head(old, toks)):
                continue
        # a relative whose verb's own number explicitly contradicts the pronoun's does not restrict that pronoun: "all men should
        # serve him who dwell" (Ether 13:2, 'who dwell' agrees with 'men'), "Who is among you that feareth" (2 Ne 7:10),
        # "him that bringeth ... unto them, that publisheth" (3 Ne 20:40; Alma 32:4 "unto him, who were those" is NOT covered,
        # see number_clash). The token keeps the head the parse gave it; see number_clash for the rule and its blind spots
        if number_clash(pron, v, old, toks):
            continue
        if REL_LOG is not None:
            REL_LOG.append((sent, pron, v, by_id.get(_i(v.head))))
        v.head = pron.id
        n += 1
    return n


REL_LOG = None          # set to a list to record each BOFM-R-REL firing (pronoun, relative verb, the head it leaves)


def partitive_head(head, sent):
    """The head of a partitive ('one among you', 'many of them', 'one soul of them'): a numeral, determiner, pronoun or
    adjective standing as the head itself, or a noun counted by a numeral."""
    if head.upos in ("NUM", "DET", "PRON", "ADJ"):
        return True
    return any(_i(t.head) == _i(head.id) and (t.deprel or "") == "nummod" for t in sent)


def _participial(p, by_id):
    """A participle (having/being + participle, a bare -ing form) or a copular participial
    ("being in the borders of the land")."""
    ks = [x for x in by_id.values() if _i(x.head) == _i(p.id)]
    f, lem = (p.form or "").lower(), (p.lemma or "").lower()
    if p.upos == "VERB" and (any((x.form or "").lower() in ("having", "being") and (x.deprel or "").startswith("aux")
                                 for x in ks) or (f.endswith("ing") and f != lem)):
        return True
    return any((x.deprel or "") == "cop" and (x.form or "").lower() == "being" for x in ks)


def _repair_descriptive_aside(sent):
    """BOFM-R-ASIDE (feeds atu-method m45). "…did go forth to a place which was called Mormon,
    having received its name from the king, being in the borders of the land …" (Mosiah
    18:4): stanza hangs the participial aside on the clause's VERB ("go", as a conj), so it
    reads as something the subject did, and m45 - which asks for an aside on a noun - never
    sees it. When the participle has no subject of its own, directly follows a noun
    phrase of that verb's clause (no comma test - framework §2.1 punctuation invariance), and points back at that noun with "its" (which cannot
    refer to people, so a participle describing the subject - "they went forth, having
    received instructions" - is never moved), it is re-hung on the noun as `acl`. A second
    aside chained straight after it ("being in the borders of the land") follows it onto
    the same noun. Returns count."""
    n = 0
    toks = sorted(sent, key=lambda t: (_i(t.id) if _i(t.id) is not None else 0))
    by_id = {_i(t.id): t for t in toks}

    def kids(x):
        return [y for y in toks if _i(y.head) == _i(x.id)]

    def subtree(x):
        out, front = {_i(x.id)}, [x]
        while front:
            nxt = [y for y in toks if _i(y.head) in {_i(f.id) for f in front} and _i(y.id) not in out]
            out |= {_i(y.id) for y in nxt}; front = nxt
        return out

    def clean(x):
        return not any((y.deprel or "").split(":")[0] in ("nsubj", "csubj", "expl", "mark") for y in kids(x))

    for p in toks:
        if (p.deprel or "").split(":")[0] not in ("conj", "advcl") or not _participial(p, by_id) or not clean(p):
            continue
        v = by_id.get(_i(p.head))
        if v is None or v.upos not in ("VERB", "AUX") or _i(v.id) > _i(p.id):
            continue
        # the aside's own words: its subtree minus any further participial aside chained on it
        chained = [q for q in kids(p) if (q.deprel or "").split(":")[0] in ("advcl", "conj")
                   and _participial(q, by_id) and clean(q) and _i(q.id) > _i(p.id)]
        own = subtree(p) - set().union(*[subtree(q) for q in chained]) if chained else subtree(p)
        start = min(own)
        # (no comma test: framework §2.1 - a binding decision never keys on punctuation)
        prev = next((by_id[i] for i in range(start - 1, 0, -1) if i in by_id and by_id[i].upos != "PUNCT"), None)
        if prev is None:
            continue
        # climb from the word before to the noun phrase that hangs on the verb
        node, seen = prev, set()
        while node is not None and _i(node.head) != _i(v.id) and _i(node.id) not in seen:
            seen.add(_i(node.id)); node = by_id.get(_i(node.head))
        if node is None or node.upos not in ("NOUN", "PROPN") or _i(node.id) < _i(v.id)                 or (node.deprel or "").split(":")[0] not in ("obl", "obj", "nmod", "iobj"):
            continue
        if not any((by_id[i].form or "").lower() == "its" for i in own):
            continue
        p.head, p.deprel = node.id, "acl"
        n += 1
        # a second aside chained straight after the first follows it onto the noun
        for q in chained:
            if min(subtree(q)) > max(own):
                q.head, q.deprel = node.id, "acl"
                n += 1
    return n


def _repair_there_being(sent):
    """BOFM-R-THERE. The existential absolute "there being X" ("and Alma resorted thither, there
    being near the water a thicket of small trees", Mosiah 18:5): stanza hangs "there" on
    the verb before as an adverb and makes X the OBJECT of "being". "there being X" is "there
    was X": "there" is the expletive of "being" and X its subject. Returns count."""
    n = 0
    toks = sorted(sent, key=lambda t: (_i(t.id) if _i(t.id) is not None else 0))
    words = [t for t in toks if t.upos != "PUNCT"]
    for k, t in enumerate(words[:-1]):
        b = words[k + 1]
        if (t.form or "").lower() != "there" or (b.form or "").lower() != "being" or b.upos not in ("VERB", "AUX"):
            continue
        if _i(t.head) == _i(b.id) and (t.deprel or "") == "expl":
            continue
        obj = next((x for x in toks if _i(x.head) == _i(b.id) and (x.deprel or "").split(":")[0] == "obj"
                    and x.upos in ("NOUN", "PROPN", "PRON")), None)
        t.head, t.deprel, t.upos = b.id, "expl", "PRON"
        if obj is not None:
            obj.deprel = "nsubj"
        n += 1
    return n


def _repair_vocative_object(sent):
    """BOFM-R-VOC. "saying: O Lord, I have performed the work …" (Ether 2:18): stanza tags "O
    Lord" the OBJECT of the speech verb, so the vocative stays on the frame line while the
    words it opens take the next. "O" is never an object: the phrase is the vocative of the
    first clause after it (a35 - a vocative goes with the words it opens). Returns count."""
    from bofm_v1_fabric import _VERBA_DICENDI
    n = 0
    toks = sorted(sent, key=lambda t: (_i(t.id) if _i(t.id) is not None else 0))
    by_id = {_i(t.id): t for t in toks}
    for o in toks:
        if (o.form or "") != "O" or (o.deprel or "").split(":")[0] not in ("obj", "iobj", "ccomp", "xcomp"):
            continue
        h = by_id.get(_i(o.head))
        if h is None or _i(h.id) > _i(o.id) or (h.lemma or "").lower() not in _VERBA_DICENDI:
            continue
        span = {_i(o.id)} | {_i(t.id) for t in toks if _i(t.head) == _i(o.id)}
        nxt = next((t for t in toks if _i(t.id) > max(span) and t.upos in ("VERB", "AUX")
                    and (t.deprel or "").split(":")[0] not in ("aux", "cop")), None)
        if nxt is None:
            continue
        o.head, o.deprel = nxt.id, "vocative"
        n += 1
    return n


def _clause_of(t, by_id):
    """Nearest ancestor-or-self that is a verb (the clause a word belongs to)."""
    up, seen = t, set()
    while up is not None and _i(up.id) not in seen:
        seen.add(_i(up.id))
        if up.upos in ("VERB", "AUX"):
            return up
        up = by_id.get(_i(up.head))
    return None


def _fine_to_upos(code):
    """Map a Carmack fine POS code (e.g. V.lex.pres.ptcp, N.prop.sing, CONJ.subord.that)
    to a UD UPOS. Returns None for codes we don't confidently map."""
    parts = code.split(".")
    p0 = parts[0]
    if p0 == "N":
        return "PROPN" if "prop" in parts else "NOUN"
    if p0 == "V":
        if "aux" in parts or (len(parts) > 1 and parts[1] == "mod"):
            return "AUX"
        return "VERB"                     # V.lex.*
    if p0 == "CONJ":
        if len(parts) > 1 and parts[1] == "coord":
            return "CCONJ"
        if len(parts) > 1 and parts[1] == "subord":
            return "SCONJ"
        return "CCONJ"                    # CONJ.phr
    return {"ADJ": "ADJ", "ADV": "ADV", "PRON": "PRON", "DET": "DET", "ART": "DET",
            "PREP": "ADP", "NUM": "NUM", "INTERJ": "INTJ", "PTCL": "PART",
            "EXIST": "PRON", "OTH": "PART"}.get(p0)


_GOLD_UPOS = None   # word(lower) -> UPOS, only for words whose gold maps to ONE UPOS


def _load_gold_upos():
    """Build the safe override lexicon: a word is included ONLY when ALL its Carmack
    gold fine-codes map to a SINGLE UD UPOS (no aux/lex or N/V ambiguity). This keeps
    the override deterministic and risk-free — it corrects Stanza on words that have
    exactly one possible POS in the gold (e.g. concerning->ADP, saith/cometh->VERB,
    those/these->DET, verily->ADV), and abstains on genuinely ambiguous words."""
    global _GOLD_UPOS
    if _GOLD_UPOS is not None:
        return _GOLD_UPOS
    from pathlib import Path
    import collections
    repo = Path(__file__).resolve().parent.parent.parent
    tsv = repo / "research" / "carmack-pos" / "wordwheel-fine.tsv"
    word_upos = collections.defaultdict(set)
    try:
        for ln in tsv.read_text(encoding="utf-8").splitlines():
            c = ln.split("\t")
            if len(c) >= 3 and c[1].strip() and c[2].strip():
                u = _fine_to_upos(c[2].strip())
                if u:
                    word_upos[c[1].strip().lower()].add(u)
    except FileNotFoundError:
        word_upos = {}
    _GOLD_UPOS = {w: next(iter(s)) for w, s in word_upos.items() if len(s) == 1}
    return _GOLD_UPOS


def _repair_gold_pos(sent):
    """GOLD-POS OVERRIDE (Carmack tagged BoFM). For each token whose surface form is
    UPOS-unambiguous in the gold lexicon, force the gold UPOS onto the parse — correcting
    Stanza's EModE mis-tags (concerning->ADP, archaic -th/-st verbs saith/cometh read as
    NOUN/INTJ -> VERB) BEFORE the clause-head logic runs. Deterministic, single-UPOS-only
    (risk-free). Returns count of corrections."""
    gold = _load_gold_upos()
    n = 0
    for t in sent:
        g = gold.get((t.form or "").lower())
        if g and t.upos != g:
            t.upos = g
            n += 1
    return n


_LIKEN_FORMS = {"liken", "likened", "likeneth", "likening"}
# a clause-level relation only a verb takes (root / conj are open to any part of speech, so they do not count)
_VERBAL_DEPRELS = ("aux", "cop", "ccomp", "xcomp", "advcl", "acl", "parataxis", "csubj")


def _repair_liken_lemma(sent):
    """BOFM-R-LIKEN (w119, FW-BAR-COMP). stanza lemmatizes the bare verb "liken" as "like" (3 Ne 14:24 "I will liken him
    unto a wise man"; Jacob 5:3, 1 Ne 19:23, 19:24, 2 Ne 11:2, 11:8), while "likened" gets "liken" - so a rule that reads
    the lemma liken (SEAM_W119: "liken ... unto" is an obligatory prepositional complement) saw only the past forms.
    Keyed on the FORM (liken / likened / likeneth / likening) and a verbal tag (VERB / AUX, or a clause-level relation
    only a verb takes): the adjective / preposition "like" ("like unto a tame olive tree", Jacob 5:3) is another form and
    is never touched. Returns the count."""
    n = 0
    for t in sent:
        if (t.form or "").lower() not in _LIKEN_FORMS or (t.lemma or "").lower() != "like":
            continue
        if t.upos not in ("VERB", "AUX") and (t.deprel or "").split(":")[0] not in _VERBAL_DEPRELS:
            continue
        t.lemma = "liken"
        n += 1
    return n


_FJ_MARK_CACHE = []


def _fj_mark():
    """seam_sim._FJ_MARK, the closed class of fronted-frame subordinators (FW-KEEP-JD), read from seam_sim.py's source
    so there is one list (as publish_steps._dash_held reads DASH_HELD): parse_repair cannot import the engine."""
    if not _FJ_MARK_CACHE:
        import ast
        from pathlib import Path as _P
        src = (_P(__file__).resolve().parent / "seam_sim.py").read_text(encoding="utf-8")
        node = next(n for n in ast.parse(src).body if isinstance(n, ast.Assign)
                    and any(getattr(t, "id", None) == "_FJ_MARK" for t in n.targets))
        _FJ_MARK_CACHE.append(frozenset(ast.literal_eval(node.value)) - {"that"})
    return _FJ_MARK_CACHE[0]


def _repair_formula_that(sent):
    """BOFM-R-FTHAT (atu-method 2026-12-15, lever 2; Jacob 5:75's class). In "it came to pass that when X ..., M" the
    formula's "that" marks the main clause M and the fronted frame F ("when X ...") is an adverbial clause of M - the
    shape the parse gives where it reads the verse right (Ether 6:4's second formula: "that when they had done all these
    things they got aboard": that -> got, done advcl of got, got ccomp of pass). The misparse hangs the formula's "that"
    on F itself, and M lands elsewhere: (a) a parataxis of the formula's "came" (Jacob 5:75, Alma 24:17), or (b) a second
    ccomp of "pass" carrying a resumptive "that" of its own (Mosiah 1:9 "that after king Benjamin had made an end ...,
    that he waxed old"). Repair: the formula's "that" -> mark of M, M -> ccomp of "pass", F -> advcl of M.
    The site, by structure: the "that" follows the formula's "pass" (xcomp of come); its head F has a subject, and a
    subordinator of the closed class _FJ_MARK stands between the "that" and that subject (a fronted frame's opener, not
    an infinitive's "to" after the subject - Alma 58:1). M: the first clause after F's whole subtree with a subject of
    its own, in shape (a) or (b); (b) needs M's own "that" and no cc (a cc makes it a coordinate content clause). A
    frame with no such M is left as it is: its main clause is in a later verse (1 Ne 14:1, W of M 1:15, Alma 30:1), in
    a parse sentence of its own (4 Ne 1:47), or the formula restarts (Ether 6:4). An M the parse took for a relative
    clause inside F is not reached here: the two such verses (Alma 46:28, Mosiah 13:25) are corrected to this shape in the
    parse ledger (step lever2-pair-2026-12-15). Folded into the parse cache (step fthat-fold-2026-12-16, Stan's a94):
    it no longer runs at load time; calibrate_fthat checks the folded cache."""
    by = {}
    for t in sent:
        i = _i(t.id)
        if i is not None:
            by[i] = t
    kids = {}
    for i, t in by.items():
        h = _i(t.head)
        if h:
            kids.setdefault(h, []).append(i)
    words = [i for i in sorted(by) if by[i].upos != "PUNCT"]
    marks = _fj_mark()
    rel = lambda i: (by[i].deprel or "").split(":")[0]
    subj = lambda i: [j for j in kids.get(i, []) if rel(j) in ("nsubj", "expl")]

    def sub(i):
        out, todo = set(), [i]
        while todo:
            x = todo.pop()
            if x not in out:
                out.add(x)
                todo.extend(kids.get(x, []))
        return out

    n = 0
    for w, k in enumerate(words[1:], 1):
        P = words[w - 1]
        if (by[k].form or "").lower() != "that" or (by[P].form or "").lower() != "pass" or rel(P) != "xcomp":
            continue
        C = _i(by[P].head)
        F = _i(by[k].head)
        if C not in by or (by[C].lemma or "").lower() != "come" or F not in by or F in (P, C) or rel(k) != "mark":
            continue
        sF = subj(F)
        if not sF or not any(k < j < min(sF) and rel(j) in ("mark", "advmod") and (by[j].form or "").lower() in marks
                             for j in kids.get(F, [])):
            continue
        end = max(sub(F))
        cand = [j for j in kids.get(C, []) if j > end and rel(j) == "parataxis" and subj(j)]
        cand += [j for j in kids.get(P, []) if j > end and j != F and rel(j) == "ccomp" and subj(j)
                 and any((by[x].form or "").lower() == "that" and rel(x) == "mark" for x in kids[j])
                 and not any(rel(x) == "cc" for x in kids[j])]
        if not cand:
            continue
        M = min(cand)
        by[k].head = M
        by[M].head, by[M].deprel = P, "ccomp"
        by[F].head, by[F].deprel = M, "advcl"
        n += 1
    return n


def calibrate_fthat(parse_book, repair_fn=None):
    """BOFM-R-FTHAT's calibration (m23), on copies of live sentences on no pin / hold / override / Stan-override list.
    The repair is folded into the parse cache (ledger step fthat-fold-2026-12-16, 5-machinery/parse/fold_fthat.py; Stan's
    a94) and no longer runs at load time, so this reads the folded cache.
    must-find, live: Mosiah 1:9 ("waxed") and Mosiah 1:15 ("gave") (shape (b), the resumptive "that") are already in
    the target shape in the loaded parse - the formula's "that" on M, M a ccomp of "pass", the frame ("made") an advcl
    of M - and the repair changes nothing there. must-find, set back: with the fold's fields restored to their pre-fold
    values (the ledger's olds), the repair restores the shape, and a repair that does nothing does not. Alma 24:17
    (shape (a)) is no longer a live case: its lines are held pending w334, so the planted twin below carries shape (a).
    When w334 releases Alma 24:17's hold, put it back as a live must-find ("took" / "made"; atu-method 2026-12-16).
    must-not: Alma 8:8 (the formula's "that" already on its main clause "began") and 4 Ne 1:47 (no main clause in the
    sentence: "Amos died" is parsed as the next sentence) are left exactly as they are. Planted must-not: an
    infinitive's "to" after the subject (Alma 58:1's shape) is no frame subordinator; its twin with the subordinator
    before the subject (shape (a): M a parataxis of "came") must be re-hung. repair_fn lets a caller plant a broken
    repair. Returns the check count."""
    import copy, json as _json
    from pathlib import Path as _P
    fn = repair_fn or _repair_formula_that
    from scripts.bofm_generate import Tok
    ledger = _P(__file__).resolve().parent.parent / "parse" / "ledger.jsonl"
    olds = {}
    for ln in ledger.read_text(encoding="utf-8").splitlines():
        if ln.strip():
            r = _json.loads(ln)
            if r.get("step") == "fthat-fold-2026-12-16":
                olds[r["ref"]] = r["set"]

    def state(sents, M_form, F_form):
        for s in sents:
            by = {int(t.id): t for t in s}
            M = next((t for t in s if t.form == M_form), None)
            F = next((t for t in s if t.form == F_form), None)
            P = next((t for t in s if (t.form or "").lower() == "pass"), None)
            if not (M and F and P):
                continue
            th = next(t for t in s if int(t.id) == int(P.id) + 1 and (t.form or "").lower() == "that") \
                if any(int(t.id) == int(P.id) + 1 for t in s) else None
            return (int(th.head) == int(M.id) if th else None, int(M.head) == int(P.id) and M.deprel == "ccomp",
                    int(F.head) == int(M.id) and F.deprel == "advcl")
        return None

    def snap(sents):
        return [[(t.head, t.deprel) for t in s] for s in sents]

    n = 0
    for bk, cv, M_form, F_form in (("mosiah", (1, 9), "waxed", "made"), ("mosiah", (1, 15), "gave", "made")):
        live = parse_book(bk).get(cv, [])
        assert state(live, M_form, F_form) == (True, True, True), \
            f"calibration: BOFM-R-FTHAT - {bk} {cv}: the folded cache must carry the rehang ({state(live, M_form, F_form)})"
        cp = copy.deepcopy(live)
        assert sum(fn(s) for s in cp) == 0 and snap(cp) == snap(live), \
            f"calibration: BOFM-R-FTHAT - {bk} {cv}: the repair must change nothing on the folded cache"
        n += 2
        sets = olds.get(f"{bk} {cv[0]}:{cv[1]}")
        assert sets, f"calibration: BOFM-R-FTHAT - {bk} {cv}: no fold record in the ledger"
        for f, tag in ((fn, "the repair"), ((lambda s: 0), "a repair that does nothing")):
            cp = copy.deepcopy(live)
            for sn, pos, field, old, new in sets:
                t = cp[sn][pos]
                if field == 1:
                    t.head = int(old)
                else:
                    t.deprel = old
            assert state(cp, M_form, F_form) != (True, True, True), f"calibration: BOFM-R-FTHAT - {bk} {cv}: set-back failed"
            for s in cp:
                f(s)
            want = tag == "the repair"
            assert (state(cp, M_form, F_form) == (True, True, True)) == want, \
                f"calibration: BOFM-R-FTHAT - {bk} {cv}: set back to the pre-fold parse, {tag} must " \
                f"{'restore' if want else 'not restore'} the shape"
            n += 1
    for bk, cv in (("alma", (8, 8)), ("4nephi", (1, 47))):
        live = parse_book(bk).get(cv, [])
        cp = copy.deepcopy(live)
        hits = sum(fn(s) for s in cp)
        assert hits == 0 and snap(cp) == snap(live), f"calibration: BOFM-R-FTHAT - {bk} {cv} must be left as it is"
        n += 1

    def mk(rows):
        return [Tok.from_dict((i, h, r, u, "come" if f == "came" else f.lower(), f, 0, 0)) for i, f, h, r, u in rows]
    # "it came to pass that our object was to obtain the city we took it": "to" after the subject - no frame
    keep = [(1, "it", 2, "expl", "PRON"), (2, "came", 0, "root", "VERB"), (3, "to", 4, "mark", "PART"),
            (4, "pass", 2, "xcomp", "VERB"), (5, "that", 10, "mark", "SCONJ"), (6, "our", 7, "nmod:poss", "PRON"),
            (7, "object", 10, "nsubj", "NOUN"), (8, "was", 10, "cop", "AUX"), (9, "to", 10, "mark", "PART"),
            (10, "obtain", 4, "ccomp", "VERB"), (11, "the", 12, "det", "DET"), (12, "city", 10, "obj", "NOUN"),
            (13, "we", 14, "nsubj", "PRON"), (14, "took", 2, "parataxis", "VERB"), (15, "it", 14, "obj", "PRON")]
    s = mk(keep)
    assert fn(s) == 0 and next(int(t.head) for t in s if int(t.id) == 5) == 10, \
        "calibration: BOFM-R-FTHAT - an infinitive's 'to' after the subject is no frame subordinator"
    # its twin with the subordinator before the subject ("that when our object was to obtain the city we took it")
    # must be re-hung: the planted must-not is shown to turn on the subordinator's place alone
    sh = lambda h: h + 1 if h > 5 else h
    find = ([(i, f, sh(h), r, u) for i, f, h, r, u in keep[:5]] + [(6, "when", 11, "advmod", "ADV")]
            + [(i + 1, f, sh(h), r, u) for i, f, h, r, u in keep[5:]])
    s = mk(find)
    assert fn(s) == 1 and next(int(t.head) for t in s if int(t.id) == 5) == 15, \
        "calibration: BOFM-R-FTHAT - the planted frame with its subordinator before the subject must be re-hung"
    return n + 2


def calibrate_liken(parse_book):
    """BOFM-R-LIKEN's calibration, on the repaired parse (parse_book runs repair at load). must-find: 3 Ne 14:24 "I will
    liken him" -> lemma liken. must-not: Jacob 5:3 "like unto a tame olive tree" keeps lemma like (its verb "liken" is
    repaired). Synthetic must-not: an ADJ "like" and a "liken" tagged neither verbal nor by a verb's relation stay as
    they are. Raises AssertionError on a miss; returns the number of checks."""
    def toks(book, cv, form):
        return [t for s in parse_book(book).get(cv, []) for t in s if (t.form or "") == form]
    lk = toks("3nephi", (14, 24), "liken")
    assert lk and all((t.lemma or "").lower() == "liken" for t in lk), \
        f"calibration: BOFM-R-LIKEN - 3 Ne 14:24 'I will liken him' must get lemma liken ({[(t.form, t.lemma) for t in lk]})"
    lk = toks("jacob", (5, 3), "liken")
    assert lk and all((t.lemma or "").lower() == "liken" for t in lk), \
        f"calibration: BOFM-R-LIKEN - Jacob 5:3 'I will liken thee' must get lemma liken ({[(t.form, t.lemma) for t in lk]})"
    lk = toks("jacob", (5, 3), "like")
    assert lk and all((t.lemma or "").lower() == "like" for t in lk), \
        f"calibration: BOFM-R-LIKEN - Jacob 5:3 'like unto a tame olive tree' must keep lemma like ({[(t.form, t.lemma) for t in lk]})"

    class _T:
        def __init__(self, form, lemma, upos, deprel):
            self.form, self.lemma, self.upos, self.deprel = form, lemma, upos, deprel
    probe = [_T("like", "like", "ADJ", "amod"), _T("like", "like", "ADP", "case"), _T("liken", "like", "NOUN", "obl"),
             _T("likened", "like", "VERB", "conj")]
    assert _repair_liken_lemma(probe) == 1 and [t.lemma for t in probe] == ["like", "like", "like", "liken"], \
        f"calibration: BOFM-R-LIKEN - only a verbal liken-form is repaired ({[t.lemma for t in probe]})"
    return 4


def calibrate_cross(parse_book, repair_fn=None):
    """BOFM-R-CROSS's calibration (m23). must-find, live parse: Mormon 3:16 "and I did even as the Lord had commanded me"
    ("commanded" hung on the verb "did") and Ether 15:15 ("conquered" on "fought") are still re-hung. must-find, planted: a
    true crossing, D with its own mark and no mark shared with H, is re-hung on C. must-not, planted: the 3 Ne 5:20 shape
    ("that he brought ... ( and no one knew it ) and that he hath given me": D a conj with the same mark as H, C a bare main
    clause) keeps its head. The planted must-not must FAIL with parallel_guard off, and the must-find with a repair that
    does nothing: the check is shown able to fail. repair_fn lets a caller plant a broken repair. Returns the check count."""
    fn = repair_fn or _repair_crossing_clause
    from scripts.bofm_generate import Tok

    def mk(rows):
        return [Tok.from_dict((i, h, r, u, f.lower(), f, 0, 0)) for i, f, h, r, u in rows]

    def head(sent, i):
        return next(int(t.head) for t in sent if int(t.id) == i)

    # a true crossing: "it came to pass that I refused to go ; and I did as the Lord commanded me"
    find = [(1, "And", 3, "cc", "CCONJ"), (2, "it", 3, "nsubj", "PRON"), (3, "came", 0, "root", "VERB"),
            (4, "that", 6, "mark", "SCONJ"), (5, "I", 6, "nsubj", "PRON"), (6, "refused", 3, "ccomp", "VERB"),
            (7, "to", 8, "mark", "PART"), (8, "go", 6, "xcomp", "VERB"), (9, "and", 11, "cc", "CCONJ"),
            (10, "I", 11, "nsubj", "PRON"), (11, "did", 3, "conj", "VERB"), (12, "as", 15, "mark", "SCONJ"),
            (13, "the", 14, "det", "DET"), (14, "Lord", 15, "nsubj", "NOUN"), (15, "commanded", 6, "advcl", "VERB"),
            (16, "me", 15, "obj", "PRON")]
    # the 3 Ne 5:20 shape, as the 334 fold leaves it
    keep = [(1, "I", 2, "nsubj", "PRON"), (2, "bless", 0, "root", "VERB"), (3, "God", 2, "obj", "PROPN"),
            (4, "that", 6, "mark", "SCONJ"), (5, "he", 6, "nsubj", "PRON"), (6, "brought", 2, "advcl", "VERB"),
            (7, "us", 6, "obj", "PRON"), (8, "and", 11, "cc", "CCONJ"), (9, "no", 10, "det", "DET"),
            (10, "one", 11, "nsubj", "PRON"), (11, "knew", 2, "conj", "VERB"), (12, "it", 11, "obj", "PRON"),
            (13, "and", 17, "cc", "CCONJ"), (14, "that", 17, "mark", "SCONJ"), (15, "he", 17, "nsubj", "PRON"),
            (16, "hath", 17, "aux", "AUX"), (17, "given", 6, "conj", "VERB"), (18, "me", 17, "iobj", "PRON")]
    s = mk(find); fn(s)
    assert head(s, 15) == 11, f"calibration: BOFM-R-CROSS - a true crossing must be re-hung on its coordinate clause ({head(s, 15)})"
    s = mk(keep); fn(s)
    assert head(s, 17) == 6, f"calibration: BOFM-R-CROSS - the 3 Ne 5:20 shape (same mark on D and H) must keep its head ({head(s, 17)})"
    s = mk(keep); _repair_crossing_clause(s, parallel_guard=False)
    assert head(s, 17) == 11, "calibration: BOFM-R-CROSS - the planted must-not must break with the guard off"
    s = mk(find); (lambda x: 0)(s)
    assert head(s, 15) == 6, "calibration: BOFM-R-CROSS - the planted must-find must fail with a repair that does nothing"
    for bk, cv, form, want in (("mormon", (3, 16), "commanded", "did"), ("ether", (15, 15), "conquered", "fought")):
        sents = parse_book(bk).get(cv, [])
        hit = [(t, {int(x.id): x for x in sn}) for sn in sents for t in sn if (t.form or "") == form]
        assert hit and all((by[int(t.head)].form or "") == want for t, by in hit), \
            f"calibration: BOFM-R-CROSS - {bk} {cv} '{form}' must hang on '{want}'"
    return 6


def _repair_it_cleft(sent):
    """BOFM-R-CLEFT (atu-method's build order 2026-12-15, ledger PARSE_IT_CLEFT). An it-cleft with a prepositional
    focus - "it was by faith that Christ showed himself" (Ether 12:7), "it is because of their iniquity that they know not
    of them" (3 Ne 15:20), "it was for the space of three days and three nights that I could not open my mouth" (Alma
    36:10) - is one statement (CGEL ch.16 sec.9.1, the cleft; UD: the cleft clause is a relative clause of the focus,
    acl:relcl / advcl:relcl). The parse hangs the cleft clause on the focus but labels it csubj, ccomp, acl, conj, advcl
    or parataxis, so the engine's cleft bar (seam_sim: a relcl whose governor has 'it' and a copula) does not read it.
    The site, by structure only: the focus F has a copula child and an 'it' child (expl or nsubj) before the copula, and
    an adposition child (case) standing between the copula and F - the focus is a prepositional phrase. Not reached: an
    adjective ("it is expedient that ..." is an extraposed subject), a bare noun phrase ("it is the wicked that stir up",
    no adverbial focus to key on), and a clause focus: its subordinator (mark) is no cleft signature - "save it were to
    declare the truth, that we may have rejoicings" (Alma 30:34) and "it may be that he will turn away his anger ...,
    that he confound not" (Ether 1:36) carry a purpose clause, and the one true clause-focus cleft on the live parse,
    "it is because that ye are cast out, that ye are despised" (Alma 32:12), is an audited token the overlay keeps.
    The cleft clause C is F's first clausal dependent after F whose subtree opens with "that"; it is relabelled
    advcl:relcl, its head kept. A clause already labelled *relcl is left as it is (Mormon 4:4, Moroni 7:37's first
    cleft). Known structural mis-fire: a prepositional predicate with an extraposed that-subject ("It is against the law
    ... that there should be any slaves", Alma 27:9; "save it be on conditions that ye will deliver", Alma 54:11) has the
    same tree; both are audited tokens, so the overlay keeps their audited value. Built default-off (d44d253); folded into
    the parse cache (ledger step cleft-fold-2026-12-15, 5-machinery/parse/fold_cleft.py; atu-method's gate, m189) and
    retired from load time: kept for its calibration and the fold. Returns the number of clauses relabelled."""
    by = {}
    for t in sent:
        i = _i(t.id)
        if i is not None:
            by[i] = t
    kids = {}
    for i, t in by.items():
        h = _i(t.head)
        if h:
            kids.setdefault(h, []).append(i)
    rel = lambda i: (by[i].deprel or "").split(":")[0]

    def left(i):
        out, todo = [], [i]
        while todo:
            x = todo.pop()
            out.append(x)
            todo.extend(kids.get(x, []))
        return min(j for j in out if by[j].upos != "PUNCT")

    n = 0
    for F in sorted(by):
        ks = kids.get(F, [])
        cop = [k for k in ks if rel(k) == "cop" and k < F]
        if not cop:
            continue
        c0 = min(cop)
        if not any(k < c0 and (by[k].form or "").lower() == "it" and rel(k) in ("expl", "nsubj") for k in ks):
            continue
        if not any(c0 < k < F and rel(k) == "case" for k in ks):
            continue
        for C in sorted(k for k in ks if k > F):
            if rel(C) not in ("csubj", "ccomp", "acl", "conj", "advcl", "parataxis"):
                continue
            if (by[left(C)].form or "").lower() != "that":
                continue
            if "relcl" not in (by[C].deprel or ""):
                by[C].deprel = "advcl:relcl"
                n += 1
            break
    return n


def calibrate_cleft(parse_book, repair_fn=None):
    """BOFM-R-CLEFT's calibration (m23). The repair is folded into the parse cache (ledger step cleft-fold-2026-12-15,
    5-machinery/parse/fold_cleft.py) and no longer runs at load time, so this reads the folded cache.
    must-find, live: Ether 12:10 "it was by faith that they of old were called" ('called') and Alma 36:10 "it was for the
    space of three days and three nights that I could not open my mouth" ('open') are advcl:relcl in the loaded parse.
    must-find, planted: with the label set back to its pre-fold value (csubj / ccomp, the ledger's old), the repair
    restores advcl:relcl, and a repair that does nothing does not; on the live (folded) sentences the repair changes
    nothing (the cache carries every cleft it finds). must-not, live: 1 Ne 4:13 "It is better that one man should perish"
    (adjective focus: an extraposed subject), Alma 34:9 "it is expedient that an atonement should be made" (the same),
    Alma 14:23's parenthesis "it was on the twelfth day ..." (the that-clause hangs on 'pass', not on the focus), Alma
    30:27 "even as it were in bondage, that ye may glut" (the that-clause hangs on 'keep'), Alma 30:34 "save it were to
    declare the truth, that we may have" and Ether 1:36 "it may be that he will turn ..., that he confound not" (a clause
    focus: a purpose clause, no cleft), and Mormon 4:4 (already advcl:relcl) are left exactly as they are; a variant that
    also takes a subordinator (mark) as the focus signature must fire at Alma 30:34 / Ether 1:36. must-not the overlay
    protects (atu-method 2026-12-15): Alma 27:9 "It is against the law ... that there should be any slaves" ('be') and
    Alma 54:11 "save it be on conditions that ye will deliver" ('deliver') - an extraposed that-subject with a PP
    predicate, the rule's known mis-fire - are audited tokens: the repair DOES fire on them, and the loaded parse must
    keep their audited, non-relcl value. If a later audit change drops either, this fails, so the mis-fire never shows
    silently. Returns the number of checks."""
    import copy
    fn = repair_fn or _repair_it_cleft

    def snap(sents):
        return [[(t.head, t.deprel) for t in s] for s in sents]

    n = 0
    for bk, cv, form, old in (("ether", (12, 10), "called", "csubj"), ("alma", (36, 10), "open", "ccomp")):
        live = parse_book(bk).get(cv, [])
        got = [t.deprel for s in live for t in s if t.form == form]
        assert got and all(r == "advcl:relcl" for r in got), \
            f"calibration: BOFM-R-CLEFT - {bk} {cv} '{form}' is not advcl:relcl in the folded cache ({got})"
        cp = copy.deepcopy(live)
        assert sum(fn(s) for s in cp) == 0 and snap(cp) == snap(live), \
            f"calibration: BOFM-R-CLEFT - {bk} {cv}: the folded cache must already carry the cleft"
        for f, tag in ((fn, "the repair"), ((lambda s: 0), "a repair that does nothing")):
            cp = copy.deepcopy(live)
            for s in cp:
                for t in s:
                    if t.form == form:
                        t.deprel = old
                f(s)
            got = [t.deprel for s in cp for t in s if t.form == form]
            ok = bool(got) and all(r == "advcl:relcl" for r in got)
            assert ok == (tag == "the repair"), f"calibration: BOFM-R-CLEFT - {bk} {cv} '{form}' ({old}) under {tag}: {got}"
            n += 1
        n += 2
    for bk, cv, form in (("alma", (27, 9), "be"), ("alma", (54, 11), "deliver")):
        live = parse_book(bk).get(cv, [])
        toks = [t for s in live for t in s if t.form == form]
        cp = copy.deepcopy(live)
        assert sum(fn(s) for s in cp) >= 1, f"calibration: BOFM-R-CLEFT - {bk} {cv}: the known mis-fire no longer fires"
        assert toks and all(getattr(t, "audited", False) and "relcl" not in (t.deprel or "") for t in toks), \
            f"calibration: BOFM-R-CLEFT - {bk} {cv} '{form}': the audit no longer protects the known mis-fire " \
            f"({[(t.deprel, getattr(t, 'audited', False)) for t in toks]})"
        n += 2
    # the planted wide variant (case or mark as the focus signature) must fire at the clause-focus must-nots
    import inspect, textwrap
    src = textwrap.dedent(inspect.getsource(_repair_it_cleft)).replace('rel(k) == "case"', 'rel(k) in ("case", "mark")')
    assert src != textwrap.dedent(inspect.getsource(_repair_it_cleft)), "calibration: BOFM-R-CLEFT - the planted variant did not plant"
    ns = {"_i": _i}
    exec(src, ns)
    wide = sum(ns["_repair_it_cleft"](s) for bk, cv in (("alma", (30, 34)), ("ether", (1, 36)))
               for s in copy.deepcopy(parse_book(bk).get(cv, [])))
    assert wide == 2, f"calibration: BOFM-R-CLEFT - the mark-wide variant must fire at Alma 30:34 and Ether 1:36 ({wide})"
    n += 1
    for bk, cv in (("1nephi", (4, 13)), ("alma", (34, 9)), ("alma", (14, 23)), ("alma", (30, 27)), ("alma", (30, 34)),
                   ("ether", (1, 36)), ("mormon", (4, 4))):
        live = parse_book(bk).get(cv, [])
        cp = copy.deepcopy(live)
        hits = sum(fn(s) for s in cp)
        assert hits == 0 and snap(cp) == snap(live), f"calibration: BOFM-R-CLEFT - {bk} {cv} must be left as it is"
        n += 1
    return n


def _repair_formula_content(sent):
    """BOFM-R-PASS (atu-method's lever-2 class (iii), 2026-12-15). In "it came to pass" with no "that", the clause the
    formula reports ("And it came to pass in that same year there began to be a war", Mormon 2:1) is the content of
    'pass' - the clause the formula's anticipatory 'it' stands for (UD u/dep/expl: the extraposed clause; the parse's
    own analysis where a "that" is printed: ccomp of 'pass', 1247 times) - but the parse hangs it on 'came' as parataxis,
    as if it were a second sentence beside the formula. Lever 2 ruled ccomp at Alma 51:13.
    The site, by structure: 'pass' is an xcomp of lemma come, with no ccomp of its own (where it has one, the content is
    there - BOFM-R-FTHAT's shape when the 'that' hangs on a frame); K is the first parataxis child of 'came' after 'pass'
    that has a subject of its own (nsubj*, expl, csubj) and no 'that' mark, is not a participle clause (K in -ing or
    with an -ing auxiliary / copula: the absolute "( my father, Lehi, having dwelt at Jerusalem ... )", 1 Ne 1:4,
    w215's unit), with no that-clause standing between 'pass'
    and K (2 Ne 28:3, 3 Ne 7:14: the formula's content is that clause) and not an inverted speech tag (a verb of the
    _VERBA_DICENDI class whose non-expletive subject follows it: "it shall come to pass, saith the Father, that ...",
    3 Ne 20:20). Repair: K -> ccomp of 'pass'. Frames before K (when / after / as clauses, time phrases) keep their heads.
    Folded into the parse cache (ledger step pass-fold-2026-12-15, 5-machinery/parse/fold_pass.py); it no longer runs at
    load time and stays here for its calibration and the fold's replay. Returns the number of clauses re-hung."""
    by = {}
    for t in sent:
        i = _i(t.id)
        if i is not None:
            by[i] = t
    kids = {}
    for i, t in by.items():
        h = _i(t.head)
        if h:
            kids.setdefault(h, []).append(i)
    rel = lambda i: (by[i].deprel or "").split(":")[0]
    n = 0
    for p in sorted(by):
        P = by[p]
        if (P.form or "").lower() != "pass" or (P.deprel or "") != "xcomp":
            continue
        c = _i(P.head)
        if c not in by or (by[c].lemma or "").lower() != "come":
            continue
        if any(rel(k) == "ccomp" for k in kids.get(p, [])):
            continue
        for k in sorted(kids.get(c, [])):
            if k < p or rel(k) != "parataxis":
                continue
            ks = kids.get(k, [])
            subj = [j for j in ks if rel(j) in ("nsubj", "expl", "csubj")]
            if not subj:
                continue
            if any((by[j].form or "").lower() == "that" and rel(j) == "mark" for j in ks):
                continue
            # a participle clause (an absolute: "( my father, Lehi, having dwelt at Jerusalem ... )", 1 Ne 1:4) is no
            # content clause: K in -ing, or an -ing auxiliary / copula of its own
            participle = (by[k].form or "").lower().endswith("ing") or any(
                rel(j) in ("aux", "cop") and (by[j].form or "").lower().endswith("ing") for j in ks)
            if participle:
                continue
            if (by[k].lemma or "").lower() in _VERBA_DICENDI and all(j > k for j in subj if rel(j) != "expl"):
                continue
            if any(p < j < k and (by[j].form or "").lower() == "that" and rel(j) == "mark" for j in by):
                break
            by[k].head, by[k].deprel = p, "ccomp"
            n += 1
            break
    return n


def calibrate_pass(parse_book, repair_fn=None):
    """BOFM-R-PASS's calibration (m23), on copies of live sentences on no pin / hold / override / Stan-override list and
    outside the gold-study chapters (atu-method's anchors 1 Ne 1:6 and 1 Ne 8:9 are gold, so they are not used here).
    The repair is folded into the parse cache (ledger step pass-fold-2026-12-15, 5-machinery/parse/fold_pass.py) and
    no longer runs at load time, so this reads the folded cache.
    must-find, live: Alma 30:6 "in the latter end of the seventeenth year, there came a man" ('came'), 1 Ne 11:9 "after
    I had seen the tree, I said unto the Spirit" ('said'), Mormon 2:1 "in that same year there began to be a war"
    ('began') are ccomp of 'pass' in the loaded parse, and the repair changes nothing there. must-find, planted: with
    the clause set back to its pre-fold value (parataxis of 'came', the ledger's old), the repair restores it, and a
    repair that does nothing does not. must-not: 1 Ne 11:14 "it came to pass that I saw" and Alma 55:14 "it came to
    pass they did drink" (already ccomp of 'pass'), 3 Ne 20:20 "it shall come to pass, saith the Father, that" (a speech
    tag), 2 Ne 28:3 (a that-clause between the formula and the parataxis), Alma 24:17 (BOFM-R-FTHAT's shape: 'pass'
    has its ccomp) are left exactly as they are; a variant without the speech-tag test must fire at 3 Ne 20:20, and
    one without the that-between test at 2 Ne 28:3. A planted absolute participle clause beside the formula (1 Ne
    1:4's shape; that verse is gold, so the sentence is built, not read) must keep its head, and a variant without the
    participle test must fire on it. must-not the overlay protects (atu-method 2026-12-15): 2 Ne 13:24, 2 Ne 17:22,
    2 Ne 17:23, Alma 4:5, Hel 2:1 - audited tokens a lever-2 review kept at parataxis: the repair DOES fire on them,
    and the loaded parse must keep their audited parataxis. If a later audit change drops one, this fails, so the
    repair's reach there never shows silently. Returns the number of checks."""
    import copy, inspect, textwrap
    fn = repair_fn or _repair_formula_content

    def snap(sents):
        return [[(t.head, t.deprel) for t in s] for s in sents]

    def on_pass(sents, form):
        for s in sents:
            by = {int(t.id): t for t in s}
            for t in s:
                if t.form == form and t.deprel == "ccomp" and int(t.head) in by and (by[int(t.head)].form or "").lower() == "pass":
                    return True
        return False

    n = 0
    for bk, cv, form in (("alma", (30, 6), "came"), ("1nephi", (11, 9), "said"), ("mormon", (2, 1), "began")):
        live = parse_book(bk).get(cv, [])
        assert on_pass(live, form), f"calibration: BOFM-R-PASS - {bk} {cv} '{form}' is not ccomp of 'pass' in the folded cache"
        cp = copy.deepcopy(live)
        assert sum(fn(s) for s in cp) == 0 and snap(cp) == snap(live), \
            f"calibration: BOFM-R-PASS - {bk} {cv}: the folded cache must already carry the rehang"
        n += 2
        for f, tag in ((fn, "the repair"), ((lambda s: 0), "a repair that does nothing")):
            cp = copy.deepcopy(live)
            for s in cp:
                by = {int(t.id): t for t in s}
                for t in s:
                    if t.form == form and t.deprel == "ccomp" and (by[int(t.head)].form or "").lower() == "pass":
                        t.head, t.deprel = by[int(t.head)].head, "parataxis"     # back on 'came', the pre-fold value
                f(s)
            assert on_pass(cp, form) == (tag == "the repair"), f"calibration: BOFM-R-PASS - {bk} {cv} '{form}' under {tag}"
            n += 1
    for bk, cv in (("2nephi", (13, 24)), ("2nephi", (17, 22)), ("2nephi", (17, 23)), ("alma", (4, 5)), ("helaman", (2, 1))):
        live = parse_book(bk).get(cv, [])
        cp = copy.deepcopy(live)
        assert sum(fn(s) for s in cp) >= 1, f"calibration: BOFM-R-PASS - {bk} {cv}: the protected site no longer fires"
        moved = [(sn, pos) for sn, (a, b) in enumerate(zip(live, cp)) for pos, (x, y) in enumerate(zip(a, b))
                 if (x.head, x.deprel) != (y.head, y.deprel)]
        toks = [live[sn][pos] for sn, pos in moved]
        assert toks and all(getattr(t, "audited", False) and t.deprel == "parataxis" for t in toks), \
            f"calibration: BOFM-R-PASS - {bk} {cv}: the audit no longer keeps the clause at parataxis " \
            f"({[(t.form, t.deprel, getattr(t, 'audited', False)) for t in toks]})"
        n += 2
    for bk, cv in (("1nephi", (11, 14)), ("alma", (55, 14)), ("3nephi", (20, 20)), ("2nephi", (28, 3)), ("alma", (24, 17))):
        live = parse_book(bk).get(cv, [])
        cp = copy.deepcopy(live)
        hits = sum(fn(s) for s in cp)
        assert hits == 0 and snap(cp) == snap(live), f"calibration: BOFM-R-PASS - {bk} {cv} must be left as it is"
        n += 1
    # planted must-not (the 1 Ne 1:4 shape, which is a gold verse): an absolute participle clause beside the formula -
    # "And it came to pass , Lehi having dwelt at Jerusalem" - is no content clause and keeps its head
    from scripts.bofm_generate import Tok
    absolute = [(1, "And", 2, "cc", "CCONJ"), (2, "it", 3, "expl", "PRON"), (3, "came", 0, "root", "VERB"),
                (4, "to", 5, "mark", "PART"), (5, "pass", 3, "xcomp", "VERB"), (6, ",", 9, "punct", "PUNCT"),
                (7, "Lehi", 9, "nsubj", "PROPN"), (8, "having", 9, "aux", "AUX"), (9, "dwelt", 3, "parataxis", "VERB"),
                (10, "at", 11, "case", "ADP"), (11, "Jerusalem", 9, "obl", "PROPN")]
    lem = {"came": "come", "dwelt": "dwell", "having": "have"}
    mk = lambda rows: [[Tok.from_dict((i, h, r, u, lem.get(f.lower(), f.lower()), f, 0, 0)) for i, f, h, r, u in rows]]
    s = mk(absolute)
    assert sum(fn(x) for x in s) == 0 and next(t.head for t in s[0] if t.id == 9) == 3, \
        "calibration: BOFM-R-PASS - an absolute participle clause beside the formula must keep its head"
    n += 1
    src = textwrap.dedent(inspect.getsource(_repair_formula_content))
    for cut, sents in (('if (by[k].lemma or "").lower() in _VERBA_DICENDI', parse_book("3nephi").get((20, 20), [])),
                       ('if any(p < j < k and (by[j].form or "").lower() == "that"', parse_book("2nephi").get((28, 3), [])),
                       ('if participle:', mk(absolute))):
        assert cut in src, f"calibration: BOFM-R-PASS - the planted variant did not plant ({cut})"
        ns = {"_i": _i, "_VERBA_DICENDI": _VERBA_DICENDI}
        exec(src.replace(cut, "if False and " + cut[3:]), ns)
        wide = sum(ns["_repair_formula_content"](s) for s in copy.deepcopy(sents))
        assert wide >= 1, f"calibration: BOFM-R-PASS - without its test the variant must fire ({cut})"
        n += 1
    return n


def repair(parsed):
    """Apply all repairs to a {(c,v): [[Tok,...], ...]} parse map, in place.
    Returns {repair_name: count}."""
    counts = {"BOFM-R-INV": 0, "BOFM-R-WLD": 0, "BOFM-R-CMP": 0, "GOLD-POS": 0}
    for sents in parsed.values():
        for sent in sents:
            # first, so any repair or rule after it reads the verb's own lemma
            counts["BOFM-R-LIKEN"] = counts.get("BOFM-R-LIKEN", 0) + _repair_liken_lemma(sent)
            # GOLD-POS override SHELVED 2026-05-27: correcting upos alone (without the
            # deprel) yields an inconsistent parse — the fabric's clause-head logic flips
            # unpredictably, producing MIXED boundary changes incl. new over-merges, and
            # it does NOT recover the archaic-verb-as-noun speech frames (those are mis-
            # ATTACHED, not just mis-tagged). The POS fix needs a re-parse with gold POS
            # (Stanza re-derives deprels) or the gold-STRUCTURE inheritance path. Function
            # retained (_repair_gold_pos) for the re-parse build; not called here.
            # counts["GOLD-POS"] += _repair_gold_pos(sent)
            counts["BOFM-R-INV"] += _repair_inverted_speech(sent)
            counts["BOFM-R-WLD"] += _repair_desiderative_would(sent)
            counts["BOFM-R-CMP"] += _repair_orphaned_complement(sent)
            counts["BOFM-R-NEEDS"] = counts.get("BOFM-R-NEEDS", 0) + _repair_must_needs(sent)
            counts["BOFM-R-CROSS"] = counts.get("BOFM-R-CROSS", 0) + _repair_crossing_clause(sent)
            counts["BOFM-R-CROSS-N"] = counts.get("BOFM-R-CROSS-N", 0) + _repair_crossing_conjunct(sent)
            counts["BOFM-R-VOC"] = counts.get("BOFM-R-VOC", 0) + _repair_vocative_object(sent)
            counts["BOFM-R-CC"] = counts.get("BOFM-R-CC", 0) + _repair_fronted_coordinated_phrase(sent)
            counts["BOFM-R-THERE"] = counts.get("BOFM-R-THERE", 0) + _repair_there_being(sent)
            counts["BOFM-R-REL"] = counts.get("BOFM-R-REL", 0) + _repair_light_relative(sent)
            # held (atu-method, 2026-12-01): on only with BOFM_R_ASIDE=1 until the m45 audit settles its wording
            if _os.environ.get("BOFM_R_ASIDE", "") not in ("0", ""):
                counts["BOFM-R-ASIDE"] = counts.get("BOFM-R-ASIDE", 0) + _repair_descriptive_aside(sent)
            # BOFM-R-FTHAT is folded into the cache (fthat-fold-2026-12-16; Stan's a94) and does not run here
            # BOFM-R-CLEFT is folded into the cache (cleft-fold-2026-12-15) and does not run here
            # BOFM-R-PASS is folded into the cache (pass-fold-2026-12-15) and does not run here
    return counts


def _main():
    """Size the repair classes corpus-wide (read-only report)."""
    import scripts.bofm_generate as G
    print(f"BOFM-R-LIKEN calibration: {calibrate_liken(G.parse_book)} checks pass")
    print(f"BOFM-R-CROSS calibration: {calibrate_cross(G.parse_book)} checks pass")
    books =['1nephi', '2nephi', 'jacob', 'enos', 'jarom', 'omni', 'words-of-mormon',
             'mosiah', 'alma', 'helaman', '3nephi', '4nephi', 'mormon', 'ether', 'moroni']
    total = {"BOFM-R-INV": 0}
    affected = []
    for b in books:
        p = G.parse_book(b)  # NOTE: if wired into parse_book, this is already repaired;
        for (c, v), sents in p.items():
            before = sum(_count_inverted(s) for s in sents)
            if before:
                affected.append((b, c, v, before))
                total["BOFM-R-INV"] += before
    print(f"BOFM-R-INV inverted-speech mis-parses detectable: {total['BOFM-R-INV']} in {len(affected)} verses")
    for r in affected[:30]:
        print(f"   {r[0]:<14} {r[1]}:{r[2]:<3} x{r[3]}")
    if len(affected) > 30:
        print(f"   ... +{len(affected)-30} more")


def _count_inverted(sent):
    """Detection-only twin of _repair_inverted_speech (does not mutate)."""
    n = 0
    for v in sent:
        if (v.lemma or "").lower() not in _VERBA_DICENDI:
            continue
        if any(_i(c.head) == _i(v.id) and (c.deprel or "").split(":")[0] in ("nsubj", "csubj")
               for c in sent):
            continue
        ccomp = next((c for c in sent if _i(c.head) == _i(v.id)
                      and (c.deprel or "").split(":")[0] == "ccomp"), None)
        if ccomp is None:
            continue
        for s in sent:
            if s.upos == "PROPN" and _i(s.head) == _i(ccomp.id) \
               and (s.deprel or "").split(":")[0] not in ("nsubj", "csubj", "vocative") \
               and 0 < (_i(s.id) - _i(v.id)) <= 3:
                n += 1
                break
    return n


if __name__ == "__main__":
    _main()
