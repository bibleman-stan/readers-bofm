"""Stan's line-break decisions of 2026-11-30 (bofm-decision-log.md a1–a23), as production code.

The mechanical pipeline (bofm_v1_fabric + bofm_generate) is left intact; this module adds
the approved rules at the same four points the Mosiah trial used, and each rule names the
decision that licenses it. `ACTIVE["on"] = False` restores the pre-decision behaviour
exactly (used to compute the baseline the post-passes compare against, and for audits).

Decisions implemented here
  a1/a2/a4  amplifiers yea / even / lo / wo / or rather start a line      colon_eligible, registry
  a18 (+a20) an amplifier line closes where the main thought resumes     marker_split
  a12(b)    a fronted if-clause may stand when both halves have a subject clause_head (+ post)
  a21/a22/a23 trailing reason/purpose clauses JOIN by default; split only clause_head
            for a stack, a parallel series, list / multi-clause scope, a
            therefore-hinge; never under negation; reason-for inside a
            sentence behaves like because
  a17       a quotation starts a line; the speaker's own "I say unto you"  post
            joins what follows; a joining "that" never ends a line
  (G)       a stranded leader word moves to the start of the next line     post
Ported from 5-machinery/scripts/trial_approved_rules.py; acceptance test: Mosiah output
identical to the trial's (2-evidence/mosiah-trial-2026-11-30.md).
"""
import re

ACTIVE = {"on": True}

MODALS = {"may", "might", "shall", "should", "will", "would", "can", "could", "must"}
R26_HEADS = {"expedient", "needful", "necessary", "wisdom", "possible", "desirous",
             "impossible", "better", "well", "requisite"}
NEG = {"not", "never", "neither", "nor", "no"}
WORD = re.compile(r"[A-Za-z']+")
SUBORD = {"as", "that", "if", "so", "though", "when", "while", "until", "because"}
LEAD_SKIP = {"yea", "even", "and", "or", "rather", "lo"}
AMP = {"yea", "even", "lo", "wo"}
NEW_MARKERS = {"even", "wo", "lo"}                 # a2, a4, a1 (added to the §2.2 registry)# (a27, 2026-11-30: no length number anywhere - the a12 interim 16-word test is retired)


class off:
    """Context manager: run the pipeline with the decisions switched off."""
    def __enter__(self):
        self.prev = ACTIVE["on"]; ACTIVE["on"] = False
    def __exit__(self, *exc):
        ACTIVE["on"] = self.prev


def _i(v):
    try:
        return int(v)
    except (TypeError, ValueError):
        return None


def _mark(tok, reason):
    try:
        tok.split_by = reason
    except AttributeError:            # token classes without the slot (validators) - fine
        pass


# Per-sentence caches. The fabric asks clause_head about every word, and walks up the tree
# from every word, so without these the same children/subtrees are recomputed many times
# over - fine on short sentences, effectively stuck on Alma's longest. Keyed on the
# sentence's by_id dict (one per sentence), reset when a new sentence arrives.
_CACHE = {"by_id": None, "kids": None, "head": {}}


def _kidmap(by_id):
    if _CACHE["by_id"] is not by_id:
        m = {}
        for c in by_id.values():
            m.setdefault(_i(c.head), []).append(c)
        _CACHE["by_id"], _CACHE["kids"], _CACHE["head"] = by_id, m, {}
    return _CACHE["kids"]


def kids(tok, by_id):
    return list(_kidmap(by_id).get(_i(tok.id), []))


def _subtree(t, by_id):
    # visited-guard: the parse contains head-attachment LOOPS (Alma 23:6), and without
    # it this walk circles forever - which is what stalled the full regeneration
    out, frontier, seen = [t], [t], {id(t)}
    while frontier:
        nxt = []
        for f in frontier:
            for c in kids(f, by_id):
                if id(c) not in seen:
                    seen.add(id(c)); nxt.append(c)
        out += nxt
        frontier = nxt
    return out


# ============================================================== fabric: clause heads
def clause_head(tok, by_id, mech):
    """Decided is_clause_head (memoised per sentence). `mech` = the mechanical function."""
    if by_id is None:
        return _clause_head(tok, by_id, mech)
    _kidmap(by_id)
    key = (id(tok), ACTIVE["on"])
    memo = _CACHE["head"]
    if key not in memo:
        memo[key] = _clause_head(tok, by_id, mech)
    return memo[key]


DEICTIC = {"i", "me", "my", "mine", "myself", "we", "us", "our", "ours", "ourselves",
           "thou", "thee", "thy", "thine", "thyself", "ye", "you", "your", "yours", "yourselves"}


def _reported_not_quoted(tok, by_id):
    """a17 / m33: the fabric releases a speech verb's complement with no "that" as direct
    speech. It is a quotation only when it shows a deictic shift - the quoted words carry
    their own I / we / thou / ye. Otherwise it is reported speech with "that" unstated and
    stays with its verb: "Thou sayest / there is a true and living God?" (Alma 11:26)."""
    if (tok.deprel or "").split(":")[0] != "ccomp":
        return False
    h = by_id.get(_i(tok.head))
    if h is None:
        return False
    from bofm_v1_fabric import _VERBA_DICENDI
    if (h.lemma or "").lower() not in _VERBA_DICENDI:
        return False
    if any((c.deprel or "") == "mark" or c.upos == "SCONJ" for c in kids(tok, by_id)):
        return False                              # has "that": the fabric already binds it
    between = [t for t in by_id.values() if _i(h.id) < _i(t.id) < _i(tok.id)]
    if any((t.form or "") == ":" for t in between):
        return False                              # "said:" - a17's colon frame decides
    sub = _subtree(tok, by_id)
    return not any((t.form or "").lower() in DEICTIC or (t.deprel or "") == "vocative" for t in sub)


COMPLEMENT_RELS = ("obj", "ccomp", "xcomp", "iobj")
import os as _os_a53
# a54 (Stan 2026-12-01, "Let's go with your rec"): on by default as "sib"; BOFM_A53H=0 turns it off
A53H_MODE = _os_a53.environ.get("BOFM_A53H", "sib").strip().lower()    # "0" off, "1" (all), "sib", "frame"
A53H = A53H_MODE not in ("", "0")
RUN3_ADJUNCT = _os_a53.environ.get("BOFM_RUN3_ADJUNCT", "1") not in ("0", "")


def _series_member_with_complement(tok, by_id):
    """a30 (c): a later member of a series sharing one subject takes its own line when it
    carries its own object or complement ("we must come forth and stand before him …, /
    and acknowledge … that all his judgments are just", Alma 12:15; "who has created you
    …, / and is preserving you …", Mosiah 2:21). A member with only a phrase after it
    ("and stand before him in his glory") stays with the one before it."""
    if (tok.deprel or "").split(":")[0] != "conj" or tok.upos != "VERB":
        return False
    head = by_id.get(_i(tok.head))
    if head is None:
        return False
    # the series may open on a copular predicate ("But the king was more wroth, / and caused
    # that Alma should be cast out …, / and sent his servants …", Mosiah 17:3)
    copular = head.upos not in ("VERB", "AUX") and any(
        (c.deprel or "") == "cop" for c in kids(head, by_id))
    if head.upos not in ("VERB", "AUX") and not copular:
        return False
    # a series inside a relative clause is one description of its noun ("every man that
    # believeth on his name and bringeth forth fruit", Alma 12:15) - not a30's series
    # only the main predicates of a clause - not a series inside a relative clause, a
    # complement ("supposed … that he had slain me and had sought …", 1 Ne 4:30) or a noun
    # phrase ("whosoever believed or had been taught to believe", Alma 14:8). The main
    # clause of "it came to pass that …" is a main predicate even though the parser hangs
    # it as a complement of "pass" (Mosiah 17:13 "that they took him and bound him, and
    # scourged …"; 18:1)
    if (head.deprel or "").split(":")[0] not in ("root", "conj", "parataxis", "advcl") \
            and not _is_aictp_main(head, by_id):
        return False
    # a free relative ("whosoever believed or had been taught …") is a noun phrase even
    # when the parser hangs it as a clause
    if any((c.form or "").lower() in ("whosoever", "whoso", "whatsoever", "whoever", "whatever")
           for c in kids(head, by_id)):
        return False
    ks = kids(tok, by_id)
    if any((c.deprel or "").split(":")[0] in ("nsubj", "csubj", "expl") for c in ks):
        return False                       # own subject: the fabric already decides
    rels = [(c.deprel or "").split(":")[0] for c in ks]
    if not any(r in COMPLEMENT_RELS for r in rels):
        # framework §2.1, the N=3 cliff: in a run of three or more, every member that is not
        # bare keeps its line - an adjunct is enough ("repented of his sins and iniquities, /
        # and went about privately among the people, / and began to teach …", Mosiah 18:1;
        # Stan 2026-12-01). In a pair, a30's "short pairs stay together" still asks for an
        # object or complement.
        run = sum(1 for c in kids(head, by_id)
                  if (c.deprel or "").split(":")[0] == "conj" and c.upos == "VERB") + 1
        # a member joined by "or" restates or corrects the one before ("placing themselves
        # in a state to act, or being placed in a state to act", Alma 12:31) - BOFM-R5's
        # equivalence-or, not a new member of the run
        or_joined = any((c.deprel or "") == "cc" and (c.form or "").lower() == "or" for c in ks)
        if not (RUN3_ADJUNCT and run >= 3 and not or_joined and any(r in ("obl", "advcl") for r in rels)):
            return False
    # a member with no auxiliary of its own shares the first verb's ("had been cursed …
    # and chastened") - one verb phrase; canon Rule 12 never splits a verb from its aux
    head_aux = any((c.deprel or "").startswith("aux") for c in kids(head, by_id))
    if head_aux and not any(r == "aux" for r in rels):
        return False
    # "short pairs stay together": a bare verb + object ("that ye will serve him / and keep
    # his commandments" - Stan's Mosiah 18:10 keeps it whole) does not split; the member
    # splits when it carries more of its own - a phrase or clause besides its object
    # ("is preserving you from day to day", "acknowledge to our everlasting shame that …")
    # - or when the series has three or more members
    # Stan 2026-11-30 (option 3): narrative only. The gold yardstick agrees with a30 in
    # narrative and disagrees in sermon / liturgical / parallel passages; narrative is told
    # in the past ("took … and put", "did visit … and did soften"), a sermon's series is
    # present, future or imperative ("must come forth … and acknowledge", "is preserving")
    # a53 class 2 (Stan 2026-12-01, "Weigh by register"): in a HEIGHTENED speech span
    # (register_spans.py, the m47 features) the past-tense condition is lifted - a sermon's
    # parallel members with their own complement take a line too ("who has created you …,
    # / and is preserving you …", Mosiah 2:21 - a30's own founding re-break). Plain
    # narration keeps a30 as it was. On by default as "sib" (a54); BOFM_A53H=0 turns it off.
    # "behold" opening a clause is the registry marker (§2.2), not a predicate in a series
    # ("But behold these things matter not", Alma 54:22 - the parser makes it a verb)
    heightened = A53H and getattr(tok, "register", None) == "HEIGHTENED" \
        and (tok.lemma or "").lower() != "behold"
    if heightened and A53H_MODE in ("sib", "frame"):
        # the matrix's reading of "weigh by register": in heightened speech PARALLELISM is
        # what earns the line (D4 x register weight). sib: the member repeats the relation of
        # an earlier member (a third or later member of the series - matrix D4); frame: or it
        # repeats the first member's frame, verb + object ("crush them to pieces / and grind
        # them to powder")
        sib_before = any((c.deprel or "").split(":")[0] == "conj" and c.upos == "VERB"
                         and _i(c.id) < _i(tok.id) for c in kids(head, by_id))
        frame = A53H_MODE == "frame" and \
            any((c.deprel or "").split(":")[0] == "obj" for c in kids(tok, by_id)) and \
            any((c.deprel or "").split(":")[0] == "obj" for c in kids(head, by_id))
        heightened = sib_before or frame
    if not heightened and not (_past(head, by_id) and _past(tok, by_id)):
        return False
    # atu-method m37 (c), Stan-ratified: a verb series with ANY bare member - a verb that
    # shares the subject and has nothing of its own - stays on one line ("that ye may live
    # and move and do according to your own will", Mosiah 2:21; "and told Helaman all the
    # things which he had seen, / and heard, and done", Helaman 2:9, would strand one)
    def _bare(v, is_head):
        own = [(c.deprel or "").split(":")[0] for c in kids(v, by_id)]
        if not is_head and any(r in ("nsubj", "csubj", "expl") for r in own):
            return False
        return not any(r in COMPLEMENT_RELS + ("obl", "advcl", "iobj") for r in own)
    # m37 (c) as narrowed by atu-method audit round 3 (framework 0019f8d): the series
    # stays whole only when its verbs share ONE auxiliary or modal ("may live and move and
    # do"), or when it is a pair ("And I looked and beheld a tree"). A run of three or
    # more independently finite verbs keeps its lines; a bare member joins only the verb
    # before it ("the first came and stood before my father, / and gave unto him a book, /
    # and bade him that he should read").
    sibs = [s for s in kids(head, by_id)
            if (s.deprel or "").split(":")[0] == "conj" and s.upos == "VERB"]
    any_bare = _bare(head, True) or any(_bare(s, False) for s in sibs if s is not tok)
    shared_aux = any((c.deprel or "").startswith("aux") for c in kids(head, by_id)) and \
        not any((c.deprel or "").startswith("aux") for c in ks)
    if any_bare and (shared_aux or len(sibs) + 1 < 3):
        return False
    # "a bare member joins only the verb before it": never split a member off when a LATER
    # bare member would then sit on a line by itself ("and told Helaman all the things which
    # he had seen, / and heard, and done" - Helaman 2:9, the parser hangs "heard" on the run)
    if any(_bare(s, False) and _i(s.id) > _i(tok.id) for s in sibs):
        return False
    more = any(r in ("obl", "advcl", "ccomp", "xcomp", "iobj") for r in rels)
    members = sum(1 for c in kids(head, by_id)
                  if (c.deprel or "").split(":")[0] == "conj" and c.upos == "VERB") + 1
    return more or members >= 3


NOUN_PATH = ("acl", "nmod", "appos", "conj", "obl", "flat", "compound")


import os as _os_m45
# ON since 2026-12-02 (Stan, a57: "a57 on"); BOFM_M45=0 switches it off. The parse repair
# BOFM_R_ASIDE stays off: a57 was measured and ruled without it (2 verses: Mosiah 18:4, Alma 6:7)
M45 = _os_m45.environ.get("BOFM_M45", "1") not in ("", "0")


PERCEIVE = {"see", "behold", "hear", "find", "meet", "perceive", "view", "saw", "beheld", "found"}
NAMING = {"call", "name"}
M45_DOUBT = []          # (ref-free) in-doubt candidates seen this run: (reason, aside head form) - for the measurement


def _participial(tok, by_id):
    """A participle with no subject of its own: -ing / having- / being- forms, a bare -ed in
    an aside position, or a copular "being …". Returns True/False."""
    f, lem = (tok.form or "").lower(), (tok.lemma or "").lower()
    ks = kids(tok, by_id)
    if any((c.deprel or "") == "cop" and (c.form or "").lower() == "being" for c in ks):
        return True
    if tok.upos != "VERB":
        return False
    if any((c.form or "").lower() in ("having", "being") for c in ks if (c.deprel or "").startswith("aux")):
        return True
    return f.endswith("ing") and f != lem


def _aside_span(tok, by_id):
    """The aside's own token ids: its subtree minus a stacked aside chained onto it (UD hangs
    "being in the borders …" on "having received …")."""
    own = {_i(t.id) for t in _subtree(tok, by_id)}
    for c in kids(tok, by_id):
        if (c.deprel or "").split(":")[0] in ("conj", "advcl", "acl") and _i(c.id) > _i(tok.id) \
                and _participial(c, by_id) and not any((x.deprel or "") == "cc" for x in kids(c, by_id)):
            own -= {_i(t.id) for t in _subtree(c, by_id)}
    return own


def _named(n, by_id):
    """The noun is identified by its name: a proper noun, or a phrase that ends in the name
    given it ("a place which was called Mormon"; "whose name was …")."""
    if n.upos == "PROPN":
        return True
    for c in kids(n, by_id):
        if "relcl" in (c.deprel or "") and (c.lemma or "").lower() in NAMING:
            return True
        if (c.deprel or "").split(":")[0] in ("appos", "flat") and c.upos == "PROPN":
            return True
    return False


def descriptive_participial(tok, by_id, doubt=None):
    """Framework §2.1 named class 1 - descriptive participial asides (atu-method m45, ruled as
    m80/m81 2026-12-01; ON since 2026-12-02, a57; BOFM_M45=0 switches it off). A participial phrase with no subject of its
    own, describing a noun just named, takes its own line only when all of (i)-(vii) hold
    ("…to a place which was called Mormon, / having received its name from the king, / …",
    Mosiah 18:4). Every test keys on words and their relations, never on punctuation.

    (iv) describe vs identify is decided on meaning; the one case the words settle is a noun
    identified by its NAME (a proper noun, or a phrase ending in the name given it) - a name
    already picks the thing out, so the aside can only describe it. Every other noun is in
    doubt -> v3/v4 (m41): the aside stays joined and is recorded in `doubt`."""
    if not M45:
        return False
    rel = (tok.deprel or "").split(":")[0]
    if rel not in ("acl", "advcl", "conj", "xcomp") or not _participial(tok, by_id):
        return False
    ks = kids(tok, by_id)
    if any((c.deprel or "").split(":")[0] in ("nsubj", "csubj", "expl", "mark", "case") for c in ks):
        return False            # subject-bearing (BOFM-R21's absolute) / subordinated / a gerund after a preposition (iii)
    if rel == "conj" and any((c.deprel or "") == "cc" for c in ks):
        return False            # (iii) a later conjunct of one aside, not an aside of its own
    span = _aside_span(tok, by_id)
    words = sorted(i for i in span if by_id[i].upos != "PUNCT")
    if not words or words[-1] - words[0] + 1 != len([i for i in range(words[0], words[-1] + 1)
                                                     if i in by_id and by_id[i].upos != "PUNCT"]) \
            or any(i not in span for i in range(words[0], words[-1] + 1) if i in by_id and by_id[i].upos != "PUNCT"):
        return False            # not one unbroken piece
    start, end = words[0], words[-1]
    if not any((c.deprel or "").split(":")[0] in ("obj", "obl", "xcomp", "ccomp", "advmod", "iobj", "nmod")
               or (c.deprel or "") == "cop" for c in ks):
        return False            # (iii) a complement or adjunct of its own
    # (ii) the understood subject: the noun whose phrase ends directly before the aside - judged
    # on position and role, not on where the parse hangs the aside. A stacked aside on the same
    # head passes through to it.
    prev = next((by_id[i] for i in range(start - 1, 0, -1) if i in by_id and by_id[i].upos != "PUNCT"), None)
    if prev is None:
        return False
    # climb from the word before the aside through every phrase that ENDS there; the highest
    # noun reached is the head. A naming relative ("which was called Mormon") is part of the
    # noun's phrase; any other clause stops the climb. Reaching an earlier participial aside
    # means the head is either that aside's noun (stacked) or a noun inside it (nested) - the
    # words do not decide which, so the case is in doubt -> v3/v4.
    n, node = None, prev
    while node is not None:
        own = [_i(t.id) for t in _subtree(node, by_id) if _i(t.id) < start and t.upos != "PUNCT"]
        if not own or max(own) != _i(prev.id):
            break
        if node is not prev and node is not tok and (node.deprel or "").split(":")[0] in ("acl", "advcl", "conj", "xcomp") \
                and _participial(node, by_id) and not any((c.deprel or "").split(":")[0] in ("nsubj", "csubj")
                                                          for c in kids(node, by_id)):
            if doubt is not None:
                doubt.append(("stacked or nested aside", tok.form))
            return False
        if node.upos in ("NOUN", "PROPN"):
            n = node
            if "relcl" in (node.deprel or ""):
                break           # the noun heads a relative clause of its own ("which was in the valley")
        elif node.upos in ("VERB", "AUX") and not ("relcl" in (node.deprel or "") and (node.lemma or "").lower() in NAMING):
            break
        node = by_id.get(_i(node.head)) if node.head else None
    if n is None:
        return False            # (ii) no noun's phrase ends directly before the aside
    nrel = (n.deprel or "").split(":")[0]
    nk = kids(n, by_id)
    has_cop = any((c.deprel or "") == "cop" for c in nk)
    has_case = any((c.deprel or "").split(":")[0] == "case" for c in nk)
    if has_cop and not has_case:
        return False            # (ii) a predicate nominal is coreferent with the subject ("am a jealous God")
    if nrel not in ("obj", "obl", "iobj", "nmod", "appos", "conj") and not (has_cop and has_case):
        return False            # (ii) a role of its own (an argument, an adjunct, a place predicate
                                # "which was in the valley"); never the subject (incl. "there came …")
    # (v) never inside a subject before its verb; (i) never inside a clause whose main clause is still to come
    up, seen = n, set()
    while up is not None and up.head and _i(up.id) not in seen:
        seen.add(_i(up.id))
        h = by_id.get(_i(up.head))
        r = (up.deprel or "").split(":")[0]
        if h is not None and _i(h.id) > end and r in ("nsubj", "csubj", "dislocated", "advcl", "ccomp"):
            return False
        if h is not None and r in ("acl", "advcl", "conj", "xcomp") and _participial(up, by_id) and up is not tok:
            if doubt is not None:
                doubt.append(("nested aside", tok.form))
            return False        # an aside nested in another -> v3/v4
        up = h
    # (vi) the predicative complement of a verb of seeing / hearing / finding / meeting binds
    gov = by_id.get(_i(n.head))
    if gov is not None and nrel in ("obj", "iobj") and (gov.lemma or "").lower() in PERCEIVE:
        return False
    # (vii) the break after it: the aside ends its sentence, or what follows is a clause of its own
    after = [by_id[i] for i in sorted(by_id) if i > end and by_id[i].upos != "PUNCT"]
    if after:
        t = after[0]
        while t.head and _i(t.head) > end and by_id.get(_i(t.head)) is not None:
            t = by_id[_i(t.head)]
        r = (t.deprel or "").split(":")[0]
        if t.head and r not in ("conj", "parataxis", "advcl") or not any(
                by_id[i].upos in ("VERB", "AUX") for i in {_i(x.id) for x in _subtree(t, by_id)} if i > end):
            return False
    # (iv) describes: the noun is identified by its name; anything else is in doubt
    if not _named(n, by_id):
        if doubt is not None:
            doubt.append(("describe-or-identify", tok.form))
        return False
    # (ii) the understood subject, judged by meaning. A participial clause's implied subject is
    # read by default as the main clause's subject ([ours]: the m45 audit's subject-oriented
    # failures, 1 Ne 1:4, Alma 32:41, show the default; no grammar section checked), so the noun is the understood
    # subject only where the aside's own words rule the main subject out: a pronoun in it that
    # can refer only to the noun ("having received ITS name", Mosiah 18:4 - the subject is people),
    # or a naming predicate on a named noun ("the valley that was called Gideon, / being called
    # after the man", Alma 6:7). Otherwise the aside may be the subject's own activity ("I spake
    # unto Sam, making known unto him …", 1 Ne 2:17) - in doubt -> v3/v4.
    own_words = {(by_id[i].form or "").lower() for i in span if i in by_id}
    naming = (tok.lemma or "").lower() in NAMING and any(
        (c.deprel or "").startswith("aux:pass") or (c.form or "").lower() in ("being", "been") for c in ks)
    neuter = bool(own_words & {"its", "itself"}) and _subject_not_neuter(n, by_id)
    if not (naming or neuter):
        if doubt is not None:
            doubt.append(("understood subject may be the clause's subject", tok.form))
        return False
    return True


def _subject_not_neuter(n, by_id):
    """The clause the noun belongs to has a subject that "its" cannot refer to: a personal
    pronoun other than it, or a plural."""
    v = by_id.get(_i(n.head))
    while v is not None and v.upos not in ("VERB", "AUX"):
        v = by_id.get(_i(v.head)) if v.head else None
    while v is not None:
        subj = [c for c in kids(v, by_id) if (c.deprel or "").split(":")[0] in ("nsubj", "csubj")]
        if subj:
            s = subj[0]
            f = (s.form or "").lower()
            return f in ("i", "me", "we", "us", "ye", "you", "they", "them", "he", "him", "she", "her", "thou", "thee",
                         "many", "all", "those", "these") or \
                (s.upos == "NOUN" and f.endswith("s")) or s.upos == "PROPN"
        if (v.deprel or "").split(":")[0] != "conj":
            return False
        v = by_id.get(_i(v.head))
    return False


def _carries_clause(tok, by_id, skip=()):
    """tok's own words hold a FINITE clause: a relative clause ("which was to be brought to
    pass …") or a verb with a subject of its own. A participle or infinitive does not
    ("the sword girded about my loins", 1 Ne 4:21). `skip`: conjuncts whose words are
    not tok's own (UD hangs a phrase's later members on its first)."""
    out = set()
    for s in skip:
        out |= {_i(t.id) for t in _subtree(s, by_id)}
    for x in _subtree(tok, by_id):
        if x is tok or x.upos not in ("VERB", "AUX") or _i(x.id) in out:
            continue
        # the clause must belong to the NOUN - reached through its own modifiers - not to
        # a sentence the noun happens to head as predicate ("what you do with me … shall be
        # as a type", Mosiah 13:10: the subject clause is not the noun's)
        up, ok, seen = x, True, set()
        while up is not None and up is not tok and _i(up.id) not in seen:
            seen.add(_i(up.id))
            if up is not x and (up.deprel or "").split(":")[0] not in NOUN_PATH:
                ok = False; break
            if up is x and (x.deprel or "").split(":")[0] not in ("acl", "nmod", "appos", "conj"):
                ok = False; break
            up = by_id.get(_i(up.head))
        if not ok:
            continue
        if "relcl" in (x.deprel or ""):
            return True
        if any((c.deprel or "").split(":")[0] in ("nsubj", "csubj") for c in kids(x, by_id)) \
                and not (x.form or "").lower().endswith("ing"):
            return True
    return False


def _phrase_member_with_clause(tok, by_id):
    """a37 (b): a later member of a coordinated phrase that carries a clause of its own
    takes its own line, from its connective ("Yea, concerning that which was to come, /
    and also concerning the resurrection of the dead, and the redemption of the people,
    which was to be brought to pass …", Mosiah 18:2). A bare phrase still joins (1 Ne 4:21).
    A member nested under another such member goes with it (UD hangs the later conjuncts
    of one phrase on its first)."""
    if (tok.deprel or "").split(":")[0] != "conj" or tok.upos not in ("NOUN", "PROPN", "PRON"):
        return False
    head = by_id.get(_i(tok.head))
    if head is None or _i(head.id) > _i(tok.id) or head.upos not in ("NOUN", "PROPN", "PRON", "DET"):
        return False
    # a member with a subject or copula of its own is a clause, which the fabric decides
    # (Alma 30:9 "it was his privilege; or rather, … it was his privilege")
    if any((c.deprel or "").split(":")[0] in ("nsubj", "csubj", "cop") for c in kids(tok, by_id) + kids(head, by_id)):
        return False
    # never inside a SUBJECT whose verb is still to come ("the things which he saw and heard,
    # and also the things which he read in the book, manifested plainly …", 1 Ne 1:19)
    if (head.deprel or "").split(":")[0] in ("nsubj", "csubj") and _i(head.head) > _i(tok.id):
        return False
    if not _carries_clause(tok, by_id):
        return False
    # nested: its head is itself a later member - the two are one line
    if (head.deprel or "").split(":")[0] == "conj":
        hh = by_id.get(_i(head.head))
        if hh is not None and _i(hh.id) < _i(head.id):
            return False
    # PARALLEL members: the phrase it is coordinated with carries a clause of its own too
    # ("concerning that which was to come, / and also concerning the resurrection …, and
    # the redemption …, which was to be brought to pass …", 18:2). When the first member
    # is a bare noun the clause is a tail on the last ("to the knowledge of their
    # forefathers, and also to the knowledge of the gospel …, which was ministered …",
    # 1 Ne 15:14; "the wisdom, and power, and justice, and mercy of him who created all
    # things", Mosiah 5:15) and the gold yardstick joins every such case (10 of 10).
    later = [c for c in kids(head, by_id) if (c.deprel or "").split(":")[0] == "conj"]
    if not _carries_clause(head, by_id, skip=later):
        return False
    # one unbroken piece, or the line would tear (as the advcl rule requires)
    ids = sorted(_i(t.id) for t in _subtree(tok, by_id))
    return ids[-1] - ids[0] + 1 == len(ids)


def _is_aictp_main(v, by_id):
    """v is the displaced main clause of an "it came to pass that …" frame."""
    from bofm_v1_fabric import _is_aictp_frame, aictp_main_complements
    frame = by_id.get(_i(v.head))
    if frame is not None and (frame.lemma or "").lower() == "pass":
        frame = by_id.get(_i(frame.head))
    return frame is not None and _is_aictp_frame(frame, by_id) and \
        any(c is v for c in aictp_main_complements(frame, by_id))


def _past(v, by_id):
    """Past tense: periphrastic "did/had + verb", or a verb form that differs from its
    lemma and is not -eth / -est / -ing / -s (took, put, went, slew, came; not saith).
    A copular predicate is past when its copula is ("was more wroth")."""
    cop = [c for c in kids(v, by_id) if (c.deprel or "") == "cop"]
    if cop and v.upos not in ("VERB", "AUX"):
        return (cop[0].form or "").lower() in ("was", "were", "wast", "wert")
    if any((c.deprel or "").startswith("aux") and (c.form or "").lower() in ("did", "didst", "had", "hadst")
           for c in kids(v, by_id)):
        return True
    if any((c.deprel or "").startswith("aux") for c in kids(v, by_id)):
        return False                       # will / shall / may / must … - not narrative past
    f, lem = (v.form or "").lower(), (v.lemma or "").lower()
    if f == lem or f.endswith(("eth", "est", "ing")) or (f.endswith("s") and f[:-1] == lem):
        return False
    return True


def _clause_head(tok, by_id, mech):
    res = mech(tok, by_id)
    if not ACTIVE["on"] or by_id is None:
        return res
    if res and _reported_not_quoted(tok, by_id):
        return False
    if not res and _series_member_with_complement(tok, by_id):
        return True
    if not res and descriptive_participial(tok, by_id):
        _mark(tok, "m45")
        return True
    if not res and _phrase_member_with_clause(tok, by_id):
        _mark(tok, "a37")
        return True
    if res:
        # a22(c): reason-"for" INSIDE a sentence, hanging on its main clause, behaves like
        # "because" under a21 - join by default, split only for a structural reason.
        if (tok.deprel or "").split(":")[0] in ("advcl", "parataxis", "conj"):
            ks = kids(tok, by_id)
            has_for = any((c.form or "").lower() == "for" and
                          ((c.deprel or "") in ("mark", "cc") or c.upos in ("SCONJ", "CCONJ"))
                          for c in ks)
            own = any((c.deprel or "").split(":")[0] in ("nsubj", "csubj") for c in ks)
            head = by_id.get(_i(tok.head))
            # a36 (a): no full-stop test - a reason "for" is judged by what it explains
            # (a21 / a23 below), never by the edition's punctuation before it
            if has_for and own and head is not None and _i(tok.id) > _i(head.id):
                sub = _subtree(tok, by_id)
                reason = a21_reason(tok, head, sub, ["for"], by_id)
                if reason:
                    return True
                return False
        return res
    if (tok.deprel or "").split(":")[0] != "advcl":
        return res
    ks = kids(tok, by_id)
    marks = [(c.form or "").lower() for c in ks
             if (c.deprel or "") in ("mark", "fixed") or c.upos == "SCONJ"
             or (c.deprel or "").split(":")[0] == "advmod"]
    own_subj = any((c.deprel or "").split(":")[0] in ("nsubj", "csubj") for c in ks)
    participial = any((c.deprel or "").startswith("aux") and (c.form or "").lower() in ("having", "being")
                      for c in ks)
    if not own_subj or participial:
        return res
    head = by_id.get(_i(tok.head))
    if head is None:
        return res
    # only split a clause that is ONE unbroken piece (else inner breaks shatter it - 2:18)
    sub = _subtree(tok, by_id)
    if _i(tok.id) < _i(head.id):
        # a fronted clause ends before the verb it modifies: words the parser hung under it
        # from AFTER that verb are misattachments, not part of it (2 Ne 2:13 - the parser
        # fused the verse and hung "And if there is no God …" under the first if-clause)
        sub = [t for t in sub if _i(t.id) < _i(head.id)]
    ids = sorted(_i(t.id) for t in sub)
    if ids[-1] - ids[0] + 1 != len(ids):
        return res
    trailing = _i(tok.id) > _i(head.id)
    # the inner-clause guard (fronted if-clauses only) - judged by the CORRECTED test: a
    # reported complement the a17 test binds ("if ye shall say there is no law") is not an
    # inner clause head (2 Ne 2:13)
    if not trailing and any(clause_head(t, by_id, mech) for t in sub if t is not tok):
        return res
    modal = any((c.deprel or "").startswith("aux") and (c.lemma or c.form or "").lower() in MODALS
                for c in ks)
    # BOFM-R26 complements stay: check the word as written too - the parser lemmatises
    # "better" to "good", so a lemma-only test misses "better that … than that" (20:22)
    r26 = (head.lemma or "").lower() in R26_HEADS or (head.form or "").lower() in R26_HEADS
    # a comparison ("than that we should lose our lives") is not a purpose clause
    than = "than" in marks or (by_id.get(min(_i(t.id) for t in sub) - 1) is not None and
                               (by_id.get(min(_i(t.id) for t in sub) - 1).form or "").lower() == "than")
    if "because" in marks and "that" in marks:
        marks = [m for m in marks if m != "that"]      # "because that" is one marker (10:13)
    first_ids = {_i(t.id) for t in by_id.values() if _i(t.id) < min(_i(t.id) for t in sub)}
    if trailing and not r26 and not than:
        if "because" in marks or "insomuch" in marks or ("that" in marks and modal):
            reason = a21_reason(tok, head, sub, marks, by_id)          # a21 / a23
            if reason:
                _mark(tok, "a21:" + reason)
                return True
            # a38 s1: a new protagonist in the trailing clause activates the break a21
            # permits; a21's negation scope still forbids it
            # - but not when the main clause is copular: "this was contrary to the laws …
            #   that any man should be put to death" (3 Ne 6:24) and "the time is at hand that
            #   all men shall reap" (Alma 9:28) are content clauses, not purposes; nor inside a
            #   QUESTION, which, like a negation, asks about the reason itself ("have miracles
            #   ceased because Christ hath ascended …?", Moroni 7:27)
            # - and only a clause that OPENS with its subordinator (Alma 57:33 "because of
            #   their rebellion we did cause …" is not a because-clause), and for "that" only a
            #   real purpose (may / might): "that … would / should" is most often the content
            #   of an oath, a sign or a teaching (Mosiah 19:25, 3 Ne 2:7, Alma 56:47)
            opens = _opener(sub)
            purpose_ok = opens in ("because", "insomuch") or (
                opens == "that" and any((c.deprel or "").startswith("aux")
                                        and (c.form or "").lower() in ("may", "might", "mayest", "mightest")
                                        for c in kids(tok, by_id)))
            if "s1" in A38 and purpose_ok \
                    and not any((c.lemma or c.form or "").lower() in NEG for c in kids(head, by_id)) \
                    and not any((c.deprel or "") == "cop" for c in kids(head, by_id)) \
                    and not _in_question(head, by_id) \
                    and protagonist_shift(first_ids, tok, by_id):
                _mark(tok, "a38:s1")
                return True
            return res
        # a38 s3: a trailing comparison whose picture has a new protagonist ("…driven and
        # scattered to and fro, / even as a wild flock is driven by wild and ferocious beasts").
        # Only a plain or "even" as, opening the clause with a full verb of its own - not
        # "inasmuch / according / as often / as soon as", and not the "as" that completes
        # "do" ("and I did even as the Lord had commanded me", Mormon 3:16)
        # A comparison that only cites a word ("even as the Father hath commanded me",
        # "even as Nephi had testified") paints no new picture; one inside a negation
        # ("do not sound a trumpet …, as will hypocrites do") is in its scope (a21); and the
        # comparison must close its clause ("as the Lord liveth so shall it be" is an oath)
        from bofm_v1_fabric import _VERBA_DICENDI
        cites = (tok.lemma or "").lower() in _VERBA_DICENDI or \
            (tok.lemma or "").lower() in ("command", "prophesy", "testify", "speak", "say", "tell", "write")
        last = max(_i(t.id) for t in sub)
        nxt = by_id.get(last + 1)
        closes = nxt is None or nxt.upos == "PUNCT"
        if "s3" in A38 and _plain_as(tok, sub, by_id) and tok.upos == "VERB" and not cites and closes \
                and not any((c.lemma or c.form or "").lower() in NEG for c in kids(head, by_id)) \
                and (head.lemma or "").lower() != "do" and protagonist_shift(first_ids, tok, by_id):
            _mark(tok, "a38:s3")
            return True
    if not trailing and "s2" in A38 and "if" not in marks and _frame_leader(tok, sub, by_id):
        # a38 s2: a fronted frame (a12's permission, extended by the a38 ruling from "if" to
        # "when / as …") stands apart when the main clause brings on a new protagonist
        # ("when Abinadi had finished these sayings, / that the king commanded …", 17:1)
        head_subj = _subject(head, by_id)
        in_complement = (head.deprel or "").split(":")[0] in ("ccomp", "csubj", "xcomp") \
            and not _is_aictp_main(head, by_id)
        frame_ids = {_i(t.id) for t in sub} | first_ids
        start = min(_i(t.id) for t in sub)
        before = [t for t in by_id.values() if _i(t.id) < start]
        # a parser-fused double sentence (Omni 1:18 "… in his language. And it came to pass
        # that after …") would strand the second sentence's opening on the first's line
        fused = any((t.form or "") in (".", "?", "!") for t in before)
        # part of the main clause already said before the frame ("And now, because of their
        # steadfastness / when they do believe …", Helaman 15:10) would be stranded
        hsub = {_i(t.id) for t in _subtree(head, by_id)} - {_i(t.id) for t in sub}
        early = any(_i(t.id) in hsub and t.upos not in ("PUNCT", "CCONJ", "INTJ", "SCONJ")
                    and (t.deprel or "").split(":")[0] not in ("cc", "discourse", "mark", "expl")
                    and (t.form or "").lower() not in ("now", "behold", "therefore", "wherefore", "yea", "and")
                    for t in before)
        # a frame verb of seeing / knowing / saying with no object of its own still owes its
        # complement: "And when the armies of the Lamanites saw / that the people of Nephi …
        # had prepared" (Alma 43:19) - the parser made the complement the main clause
        owes = (tok.lemma or "").lower() in PERCEIVE and \
            not any((c.deprel or "").split(":")[0] in ("obj", "ccomp", "xcomp") for c in kids(tok, by_id)) and \
            any((c.deprel or "") == "mark" and (c.form or "").lower() == "that" for c in kids(head, by_id))
        if head_subj is not None and not in_complement and not fused and not early and not owes \
                and protagonist_shift(frame_ids, head, by_id):
            _mark(tok, "a38:s2")
            return True
    if not trailing and "if" in marks:                                    # a12(b) + a27(c)
        head_subj = any((c.deprel or "").split(":")[0] in ("nsubj", "csubj", "expl")
                        for c in kids(head, by_id))
        in_complement = (head.deprel or "").split(":")[0] in ("ccomp", "csubj", "xcomp")
        # a27(c): no length number - the if-clause JOINS its main clause by default and
        # splits only when the main clause carries clauses of its own (Stan's calls:
        # 2:21 "…yet ye would be unprofitable servants" joins; 18:10, 2:38 split)
        # split when EITHER half carries clauses of its own (2:38 "if that man repenteth not,
        # and remaineth and dieth…"); join when both are plain (2:21, 4:24 "but if I had I
        # would give")
        if head_subj and not in_complement and (_main_has_clause(head, sub, by_id)
                                                or _if_has_clause(tok, sub, by_id)):
            _mark(tok, "a12")
            return True
    return res


def _if_has_clause(tok, if_sub, by_id):
    """Does the if-clause itself carry a clause of its own (a second verb, an adverbial
    or relative clause)? An infinitive tied to its verb ("listeth to obey him", xcomp) is
    part of that verb's phrase, not a clause of its own."""
    for x in if_sub:
        if x is tok:
            continue
        rel = (x.deprel or "").split(":")[0]
        clausal = x.upos in ("VERB", "AUX") or any(
            (c.deprel or "").split(":")[0] in ("nsubj", "cop") for c in kids(x, by_id))
        if clausal and rel in ("ccomp", "advcl", "acl", "csubj", "parataxis", "conj"):
            return True
    return False


def _main_has_clause(head, if_sub, by_id):
    """Does the main clause (the head's material AFTER the if-clause) carry a clause of
    its own - a that-/relative/adverbial clause, or a second verb?"""
    skip = {id(x) for x in if_sub}
    last_if = max(_i(t.id) for t in if_sub)
    for x in _subtree(head, by_id):
        if x is head or id(x) in skip or _i(x.id) is None or _i(x.id) <= last_if:
            continue
        rel = (x.deprel or "").split(":")[0]
        clausal = x.upos in ("VERB", "AUX") or any(
            (c.deprel or "").split(":")[0] in ("nsubj", "cop") for c in kids(x, by_id))
        if clausal and rel in ("ccomp", "advcl", "acl", "csubj", "xcomp", "parataxis", "conj"):
            return True
    return False


# ============================================================== a38 camera angle
# a38 (a), Stan 2026-11-30: a shift on the Event Indexing Model's dimensions (Zwaan,
# Langston & Graesser 1995) ACTIVATES a break the grammar already permits but a join-
# default joins (m27: activate, never license). HELD for Stan's Mosiah 17 sheet: off unless
# BOFM_A38 names the sites to try - s1 (a21 trailing reason/purpose/result), s2 (a fronted
# frame before its main clause - a12's permission), s3 (a trailing comparison "even as").
import os as _os
# a39 (Stan, 2026-12-01): "Ship all three" - S1, S2 and S3 are ON by default. BOFM_A38 still
# overrides for measurement ("" or "none" switches the cue off).
_A38_ENV = _os.environ.get("BOFM_A38")
A38 = {"s1", "s2", "s3"} if _A38_ENV is None else \
    {s.strip() for s in _A38_ENV.split(",") if s.strip() and s.strip() != "none"}
FRAME_LEADERS = {"if", "when", "after", "before", "until", "while", "as", "since", "though",
                 "although", "whensoever", "unless", "lest", "whereas"}
EXPL = {"it", "there"}
PERCEIVE = {"see", "behold", "hear", "know", "perceive", "understand", "find", "think",
            "suppose", "say", "learn", "discover", "believe"}


def _subject(v, by_id):
    """The clause's subject; through an expletive ("so shall it come to pass that thy seed
    …", "there were many …") to the clause that carries the content."""
    s = next((c for c in kids(v, by_id) if (c.deprel or "").split(":")[0] in ("nsubj", "csubj")), None)
    if s is None or (s.form or "").lower() in EXPL or (s.deprel or "") == "expl":
        from bofm_v1_fabric import _is_aictp_frame, aictp_main_complements
        if _is_aictp_frame(v, by_id):
            mains = aictp_main_complements(v, by_id)
            if mains:
                return _subject(mains[0], by_id)
        if s is not None and (s.form or "").lower() == "there":
            return s
    return s


def protagonist_shift(first_ids, second, by_id):
    """A NEW protagonist takes over in clause `second`: its subject is a full noun phrase
    (noun or name) not already present in the words before (`first_ids`). A pronoun is the
    language's own signal of continuity - it points back to someone already on stage
    ("that they might slay him": the servants just sent) - so it never counts as a shift."""
    s = _subject(second, by_id)
    if s is None or s.upos not in ("NOUN", "PROPN"):
        return False
    lem = (s.lemma or s.form or "").lower()
    return not any((by_id[i].lemma or by_id[i].form or "").lower() == lem
                   for i in first_ids if i in by_id)


def _first_words(sub):
    return [t for t in sorted(sub, key=lambda x: _i(x.id)) if t.upos != "PUNCT"]


def _frame_leader(tok, sub, by_id):
    """The frame opens with a real subordinator from the closed list (after and / but /
    yea / even / now) - never an adverb somewhere inside it ("in times before", Ether 3:26)."""
    for t in _first_words(sub):
        f = (t.form or "").lower()
        if f in ("and", "but", "yea", "even", "now", "behold", "or"):
            continue
        return f in FRAME_LEADERS and ((t.deprel or "") in ("mark", "advmod") or t.upos == "SCONJ") \
            and _i(t.head) == _i(tok.id)
    return False


def _plain_as(tok, sub, by_id):
    """The comparison opens with "as" or "even as", and the word before it is not part of a
    compound ("inasmuch as", "according as", "as often as", "as soon as", "so … as")."""
    words = _first_words(sub)
    ws = [(t.form or "").lower() for t in words]
    if ws[:1] == ["as"]:
        k = 0
    elif ws[:2] == ["even", "as"]:
        k = 1
    else:
        return False
    if _i(words[k].head) != _i(tok.id):
        return False
    prev = by_id.get(_i(words[0].id) - 1)
    while prev is not None and prev.upos == "PUNCT":
        prev = by_id.get(_i(prev.id) - 1)
    if prev is None:
        return True
    # a degree comparison ("as long as", "eternal as", "so … as") or the "as" that
    # completes "do" ("went and did as his father had commanded him", Mosiah 1:18)
    # ("even as" is never a degree comparison: "scattered to and fro, even as a wild flock …")
    if (prev.upos in ("ADJ", "ADV") and k == 0) or (prev.lemma or "").lower() == "do" or \
            (prev.form or "").lower() in ("did", "do", "doth", "done", "didst", "dost"):
        return False
    return (prev.form or "").lower() not in ("inasmuch", "according", "often", "soon", "so", "as", "forasmuch")


def _opener(sub):
    """The clause's first word after and / but / yea / even."""
    for t in _first_words(sub):
        f = (t.form or "").lower()
        if f in ("and", "but", "yea", "even", "or"):
            continue
        return f
    return None


def _in_question(head, by_id):
    """The main clause is asked, not stated: its sentence ends in a question mark. A question
    asks about its reason or purpose as it asks about the rest."""
    toks = sorted(by_id.values(), key=lambda x: _i(x.id))
    last = next((t for t in reversed(toks) if t.upos == "PUNCT"), None)
    return last is not None and (last.form or "") == "?"


def a21_reason(tok, head, sub, marks, by_id):
    """The structural reason (a21 / a23) a trailing reason/purpose clause may split, or None."""
    if any((c.lemma or c.form or "").lower() in NEG for c in kids(head, by_id)):
        return None                                   # negation scope: never split (2:15)
    first, last = min(_i(t.id) for t in sub), max(_i(t.id) for t in sub)
    toks = sorted(by_id.values(), key=lambda x: _i(x.id))
    after = [t for t in toks if _i(t.id) > last and t.upos != "PUNCT"]
    if after and (after[0].lemma or after[0].form or "").lower() in ("therefore", "wherefore"):
        return "hinge into therefore/wherefore"     # (iv) 20:15
    if "that" in marks:                               # (i) stack of that-clauses (4:27, 18:9)
        before = [t for t in toks if _i(t.id) < first and t.upos not in ("PUNCT", "CCONJ")]
        if before:
            p, seen = before[-1], set()
            while p is not None and _i(p.id) not in seen:
                seen.add(_i(p.id))
                for c in kids(p, by_id):
                    if (c.deprel or "") == "mark" and (c.form or "").lower() == "that":
                        before_mark = by_id.get(_i(c.id) - 1)
                        # the "that" of "it came to pass that…" is not a preceding
                        # that-clause (19:25 "…made an oath unto them, that his people…")
                        if before_mark is not None and (before_mark.form or "").lower() == "pass":
                            continue
                        return "stack of that-clauses"
                if p is head:
                    break
                p = by_id.get(_i(p.head))
    if "because" in marks or "for" in marks:          # (ii) parallel series (10:14)
        n = 0
        for t in toks:
            if (t.deprel or "").split(":")[0] in ("advcl", "parataxis", "conj") and _i(t.head) is not None \
               and _i(t.id) > _i(t.head) \
               and any((c.form or "").lower() in ("because", "for") for c in kids(t, by_id)):
                n += 1
        if n >= 2:
            return "parallel series of because/for-clauses"
    if sum(1 for c in kids(head, by_id)                # (iii) scope over a preceding list (10:5)
           if (c.deprel or "").split(":")[0] == "conj" and _i(c.id) < first) >= 2:
        return "scoped over a list"
    if "because" in marks or "for" in marks:          # (iii-b) a23: multi-clause statement
        tsub = {id(x) for x in sub}
        top, seen = head, set()
        # a because-clause never climbs out of a relative / adnominal clause (acl): "we,
        # who are despised because we take upon us the name of Christ" (Alma 46:18)
        # explains "despised", not the sentence around it. A for-clause does climb: "for"
        # coordinates independent clauses, so it is never really inside a relative
        # clause - the parser only hangs it on the nearest verb (Mosiah 21:5 "no way that
        # they could deliver themselves …, for the Lamanites had surrounded them", 27:16).
        climb = ("advcl", "ccomp", "xcomp", "csubj") + (("acl",) if "for" in marks else ())
        while (top.deprel or "").split(":")[0] in climb \
                and _i(top.id) not in seen and by_id.get(_i(top.head)) is not None:
            seen.add(_i(top.id))
            top = by_id.get(_i(top.head))
        for x in _subtree(top, by_id):
            if x is top or id(x) in tsub or _i(x.id) is None or _i(x.id) > first:
                continue
            rel = (x.deprel or "").split(":")[0]
            clausal = x.upos in ("VERB", "AUX") or any(
                (c.deprel or "").split(":")[0] in ("nsubj", "cop") for c in kids(x, by_id))
            if clausal and (rel in ("ccomp", "advcl", "acl", "csubj", "xcomp", "parataxis") or rel == "conj"):
                return "explains a multi-clause statement"
    return None


# ============================================================== generator hooks
def is_clausal_subject(that_tok, by_id):
    """BOFM-R26, structural: the clause this "that" introduces is the clausal SUBJECT
    (csubj / csubj:pass) of its predicate - "it were possible THAT you could have just
    men" (Mosiah 29:13), "it is expedient THAT he should be diligent" (Mosiah 4:27).
    Such a clause is an argument of its predicate, bound to it, and never a member of a
    parallel that-stack."""
    h = by_id.get(_i(that_tok.head))
    return h is not None and (h.deprel or "").split(":")[0] == "csubj"


# ---- a32 (a): the first member of a that-series, read by structure (ledger A32_SERIES_KEYED_ON_DEPREL_LABEL)
# A "that" after one of these does not open a complement: a result / exception / comparison marker, never a series member
# (1 Ne 18:20 "insomuch that"). Shared by _detect_stack_leaders (the anchor path) and is_first_that_member
NON_COMPLEMENT_THAT_PREV = ("insomuch", "so", "such", "save", "except", "than", "now", "notwithstanding")
PURPOSE_MODALS = frozenset({"may", "might", "mayest", "mightest"})


def is_purpose_that_clause(h, by_id):
    """The purpose reading of a that-clause, the engine's own (seam_sim.is_purpose_that delegates here): an ADVCL whose
    sole subordinator is "that" and whose modal is may / might (mayest, mightest); "if it so be that God may give" is a
    conditional's extraposed subject (Mormon 7:1), not purpose. Looked up from by_id, no log. a21's, never a32's."""
    if (h.deprel or "").split(":")[0] != "advcl":
        return False
    ks = [x for x in by_id.values() if _i(x.head) == _i(h.id)]
    if {(x.form or "").lower() for x in ks if (x.deprel or "") == "mark"} != {"that"}:
        return False
    anc = by_id.get(_i(h.head)) if h.head else None
    if anc is not None and (anc.lemma or "").lower() == "be" and any(
            _i(x.head) == _i(anc.id) and (x.deprel or "") == "mark" and (x.form or "").lower() != "that"
            for x in by_id.values()):
        return False
    return bool({(x.form or "").lower() for x in ks if (x.deprel or "").startswith("aux")} & PURPOSE_MODALS)


# Modal auxiliaries that mark a that-clause as purpose / result (a21's) unless the parse labels it a complement
SERIES_MODALS = PURPOSE_MODALS | {"would", "should", "shall", "could", "can", "will", "must", "wouldest", "shouldest",
                                  "couldest", "shalt", "wilt", "canst"}
_COMPLEMENT_LABELS = ("ccomp", "csubj", "xcomp", "acl")


def is_purposive(h, by_id):
    """a21's, not a32's: the clause h (read at the head of its conjunct chain - a conjunct of a purpose clause is purpose)
    is a purpose clause the engine types (is_purpose_that_clause) or carries a purpose / result modal (may, might, would,
    should, shall, could, can, will, must) while the parse does not label it a complement (ccomp / csubj / xcomp / acl)."""
    root = _conj_root(h, by_id)
    if is_purpose_that_clause(root, by_id) or is_purpose_that_clause(h, by_id):
        return True
    if (root.deprel or "").split(":")[0] in _COMPLEMENT_LABELS:
        return False
    return any(_i(x.head) == _i(root.id) and (x.deprel or "").startswith("aux") and (x.form or "").lower() in SERIES_MODALS
               for x in by_id.values())


def _conj_root(h, by_id):
    """h climbed through its conj arcs to the first conjunct (UD: every conjunct hangs on the first). Loop-guarded."""
    seen = set()
    while (h.deprel or "").split(":")[0] == "conj" and _i(h.id) not in seen and by_id.get(_i(h.head)) is not None:
        seen.add(_i(h.id))
        h = by_id[_i(h.head)]
    return h


def _that_head(t, by_id, ordered):
    """The head of the clause the "that" mark t opens, if t is a complementizer of a would-be series member: not after
    so / such / insomuch / save / except / than / now / notwithstanding / "in order"; not the a73 frame ("to pass that");
    not the mark of a relative clause (acl:relcl). Else None. Purpose is NOT tested here (see _complement_that_head)."""
    if (t.form or "").lower() != "that" or ((t.deprel or "") != "mark" and t.upos != "SCONJ"):
        return None
    h = by_id.get(_i(t.head)) if t.head else None
    if h is None or _i(t.head) == 0 or (h.deprel or "").startswith("acl:relcl"):
        return None
    pos = ordered.index(t)
    prev = [x for x in ordered[:pos] if x.upos != "PUNCT"]
    if prev and ((prev[-1].form or "").lower() in NON_COMPLEMENT_THAT_PREV
                 or ((prev[-1].form or "").lower() == "order" and len(prev) > 1 and (prev[-2].form or "").lower() == "in")):
        return None
    if "to pass" in " ".join((x.form or "").lower() for x in prev[-5:]):
        return None
    return h


def _complement_that_head(t, by_id, ordered):
    """_that_head, and not a purpose clause (is_purposive, a21's)."""
    h = _that_head(t, by_id, ordered)
    return None if h is None or is_purposive(h, by_id) else h


def _complement_series(heads, by_id):
    """A series (the clause heads of its that-members, first member included) is a complement series iff at least two
    members are not purposive (is_purposive). A purpose member does not make one ("that they had become like unto a flint
    ..., that they might not be enticing", 2 Ne 5:21). NOT read from a complement label on a sibling: measured on the
    current parse, a stray ccomp among advcl purpose clauses ("that he himself might go forth, that he might preach",
    Alma 4:19) would then join nine purpose stacks' first members."""
    return sum(1 for h in heads if not is_purposive(h, by_id)) >= 2


def _same_series(ha, hb, by_id):
    """Two that-clause heads belong to one series iff they are siblings (one governor) or conjuncts of one another (a
    chain of conj arcs, or hung on the first conjunct's governor). A clause nested INSIDE the other (a ccomp of its verb,
    not a conj) is no coordinate member - framework l.112, "each propositionally complete"."""
    ra, rb = _conj_root(ha, by_id), _conj_root(hb, by_id)
    return (ra is rb or (_i(ha.head) == _i(hb.head) and _i(ha.head) != 0)
            or (_i(ra.head) == _i(rb.head) and _i(ra.head) != 0))


def is_first_that_member(that_tok, by_id, series=None):
    """a32 (a) (Stan's ruling; atu-method ledger A32_SERIES_KEYED_ON_DEPREL_LABEL): is the clause this "that" opens the
    FIRST member of a that-series - so it stays with the word it completes and only the later members take lines?
    One helper for both readers: the seam bar (seam_sim, no series known: it finds the mates itself) and the engine's
    stack detector (_detect_stack_leaders, which has already found the series and passes it as `series`, the that-marks
    it qualified; then t is first iff it is the earliest of them and a complementizer).

    Basis, structure only, no deprel of the governor: (1) t is a complementizer (_that_head); (2) another
    that-mark LATER in the same sentence opens a clause that is a series mate (_same_series: sibling under one governor,
    or conjunct of this clause or of its chain - so a parse that hangs the first member as ccomp, acl or advcl, and the
    later one as its sibling or as its conjunct, reads alike), the same complementizer, no full stop between; (3) no
    EARLIER such mate exists (else t is a later member, which leads its own line); (4) t's clause is not itself a
    conjunct (it follows what it is coordinated with, so it is not the first of anything).

    Blind spots (named): (a) a series whose second member the parser nests inside the first by a non-conj arc is not
    seen by the seam bar (a chain, not a series; the engine's detector decides there); (b) purpose is told by label and
    modal only - an advcl with a modal (would / should / shall / may / might ...) is purpose (a21's), so a modal
    complement the parser relabels advcl (V1, V2) is read as purpose and is NOT found - structure cannot tell it from a
    purpose stack, and a label on a sibling is no evidence (a stray ccomp sits among purpose clauses); an advcl WITHOUT a modal is read as a complement,
    so a consecutive-result series ("it came to pass that ... press upon ..., that they beat them, that they caused them
    to flee", Ether 15:10) reads as a complement series - structure cannot tell the two apart; (c) same complementizer
    only; (d) a "that" with no mark deprel and no SCONJ tag is not seen.
    NOT: a purpose stack (the mark after so / such / insomuch / in order, a clause is_purpose_that_clause types as
    purpose, or a modal advcl, is not a member - a21's); not a relative "that" or relcl; not the "to pass that" frame;
    and it never marks a LATER member."""
    ordered = sorted(by_id.values(), key=lambda x: _i(x.id) or 0)
    h = _that_head(that_tok, by_id, ordered)
    if h is None or (h.deprel or "").split(":")[0] == "conj" or is_purposive(h, by_id):
        return False                    # a conjunct is never the FIRST (it follows what it is coordinated with); nor a purpose clause
    if series is not None:
        # the detector's series: t is its earliest and the series is a complement series (a purpose member does not make
        # one: "that they had become like unto a flint ..., that they might not be enticing", 2 Ne 5:21, stays a21's)
        heads = [_that_head(x, by_id, ordered) for x in series]
        return min(_i(x.id) for x in series) == _i(that_tok.id) and _complement_series([x for x in heads if x is not None], by_id)
    pos = ordered.index(that_tok)
    heads = [h]
    for j, x in enumerate(ordered):
        if x is that_tok:
            continue
        hx = _that_head(x, by_id, ordered)
        if hx is None or hx is h or not _same_series(h, hx, by_id):
            continue
        lo, hi = (pos, j) if pos < j else (j, pos)
        if any((y.form or "") in (".", "?", "!") for y in ordered[lo:hi]):
            continue                    # a full stop between them: a series never runs across one
        if j < pos:
            return False
        heads.append(hx)
    return _complement_series(heads, by_id)


def registry(base):
    return (set(base) | NEW_MARKERS) if ACTIVE["on"] else set(base)


def is_forward_frame(seg, mech):
    """Keep a clause the decisions split off from being pulled FORWARD by the word-keyed
    frame backup (it would bind a trailing reason into the NEXT clause)."""
    if ACTIVE["on"] and any(getattr(t, "split_by", None) for t in seg["toks"]):
        return False
    return mech(seg)


def content(toks):
    return [t for t in toks if WORD.search(t.form or "")]


def colon_eligible(toks, j, mech):
    """a1/a2/a4: may a registered amplifier start a new line here?"""
    if not ACTIVE["on"]:
        return mech(toks, j)
    m = (toks[j].form or "").lower()
    if m not in NEW_MARKERS and mech(toks, j):
        return True                           # existing yea / or rather path unchanged
    after = content(toks[j:])
    rest = [t for t in after if (t.form or "").lower() not in LEAD_SKIP]
    if len(rest) < 2:                         # a new line must carry more than markers
        return False
    before = content(toks[:j])
    prev = before[-1] if before else None
    # the interjection is never a noun: "there is a WO pronounced upon him" (Mosiah 2:33)
    # is the noun "woe" with its article, not the amplifier "Wo unto …"
    if toks[j].upos in ("NOUN", "PROPN") or (prev is not None and prev.upos == "DET"):
        return False
    if m == "even":
        if prev is not None and (prev.form or "").lower() in ("yea", "and"):
            return False                      # stacked: break before yea, not here
        # an "even" heading a RESTATEMENT (its phrase is an appositive of what came before)
        # is the amplifier whatever word precedes it: "the pains that I do suffer, even the
        # pains of death by fire" (Mosiah 17:15 - the old test saw the verb "suffer" before
        # it and called it a plain adverb)
        ehead = next((t for t in toks if _i(t.id) == _i(toks[j].head)), None)
        restates = ehead is not None and (ehead.deprel or "").split(":")[0] == "appos"
        if not restates and prev is not None and (
                prev.upos in ("VERB", "AUX", "ADP", "DET", "PART", "SCONJ")
                or (prev.deprel or "").startswith("nsubj")):
            return False                      # plain adverb inside the clause
        nxt = after[1] if len(after) > 1 else None
        if nxt is not None and (nxt.form or "").lower() in SUBORD:
            third = after[2] if len(after) > 2 else None
            degree = (nxt.form or "").lower() == "so" and third is not None \
                and third.upos in ("ADJ", "ADV", "DET", "NUM")
            if not degree:                    # "even as / even so if…"; but "even so many" (4:29)
                return False
    return m in AMP


def _seg_root(t, ids):
    seen, cur = set(), t
    while str(cur.head) in ids and str(cur.id) not in seen:
        seen.add(str(cur.id)); cur = ids[str(cur.head)]
    return cur


def marker_split(segs, mech):
    """a18 (+a20): after the registry split, close an amplifier line where the main
    thought resumes."""
    out = mech(segs)
    if not ACTIVE["on"]:
        return out
    res = []
    for idx, seg in enumerate(out):
        toks = seg["toks"]
        cont = content(toks)
        is_or_rather = len(cont) > 1 and (cont[0].form or "").lower() == "or" \
            and (cont[1].form or "").lower() == "rather"
        if not cont or ((cont[0].form or "").lower() not in AMP and not is_or_rather):
            res.append(seg); continue
        ids = {str(t.id): t for t in toks}
        m = cont[0]
        rm = _seg_root(m, ids)
        prev_toks = out[idx - 1]["toks"] if idx > 0 else []
        cut, seen_amp, repeats = None, False, False
        for k, t in enumerate(toks):
            if not WORD.search(t.form or ""):
                continue
            r = _seg_root(t, ids)
            if r is rm:
                seen_amp = True; continue
            if seen_amp:
                piece = {str(x.id) for x in toks if _seg_root(x, ids) is r}
                try:
                    back = 0 < int(r.head) < int(m.id)
                except (TypeError, ValueError):
                    back = False
                fwd = any(str(p.head) in piece for p in prev_toks
                          if _i(p.id) is not None and _i(p.id) < _i(m.id))
                # the amplifier's own series continuing is not the main thought resuming:
                # "even the God of Abraham, and the God of Isaac, and the God of Jacob"
                # (Mormon 9:11) - same relation to the same head as the amplified phrase
                series = str(r.head) == str(rm.head) and \
                    (r.deprel or "").split(":")[0] == (rm.deprel or "").split(":")[0]
                if (back or fwd) and not series:
                    cut = k
                break
        if cut is None:
            # "X, even X, … <predicate>" (2:26): the amplified word is the subject of what follows
            h = ids.get(str(m.head))
            prev_words = [x for x in prev_toks if WORD.search(x.form or "")]
            repeats = bool(prev_words) and h is not None and \
                (prev_words[-1].form or "").lower() == (h.form or "").lower()
            if repeats and (h.deprel or "").startswith("nsubj") and str(h.head) in ids:
                sub, frontier = {str(h.id)}, [h]
                while frontier:
                    nxt = [x for x in toks if str(x.head) in {str(f.id) for f in frontier}
                           and str(x.id) not in sub]
                    sub |= {str(x.id) for x in nxt}
                    frontier = nxt
                last = max(int(x) for x in sub)
                for k, t in enumerate(toks):
                    if WORD.search(t.form or "") and int(t.id) > last:
                        cut = k
                        break
        # never close the amplifier between a subject inside it and that subject's verb
        # ("yea, even the very thoughts / that any soul should endure … did cause them",
        # Mosiah 28:3 - atu-method m35: a verbless amplifier closes only clause-finally).
        # The "X, even X, … predicate" repetition (a20, 2:26) is cut by its own branch above.
        if cut is not None and not repeats:
            before_ids = {str(x.id) for x in toks[:cut]}
            after_ids = {str(x.id) for x in toks[cut:]}
            if any((x.deprel or "").startswith("nsubj") and str(x.head) in after_ids
                   for x in toks[:cut] if str(x.id) in before_ids and x is not m):
                cut = None
        if cut is not None and len(content(toks[:cut])) >= 3 and len(content(toks[cut:])) >= 3:
            res.append({**seg, "hi": toks[cut].start, "toks": toks[:cut]})
            res.append({**seg, "lo": toks[cut].start, "toks": toks[cut:]})
        else:
            res.append(seg)
    return res


# ============================================================== post-passes (rendered lines)
LEADERS = {"yea", "even", "and", "or", "but", "nor", "behold", "lo", "now", "for",
           "wherefore", "therefore", "that", "because",   # "because": 10:13 "…all this because /"
           "insomuch",                                     # "insomuch / that" is one connective (1 Ne 3:25)
           "also"}                                         # "and also" travels with what it adds (Alma 24:10)
TRAIL_RE = re.compile(r"((?:\b(?:" + "|".join(sorted(LEADERS)) + r")\b[\s,;:—-]*)+)$", re.I)
OWN_FRAME = re.compile(r"(?i)\b(?:I|we)\s+(?:do\s+|would\s+|will\s+)?(?:say|declare|testify|speak|tell)\b(.*)$")
# a17: a speech verb, then anything in the same clause (its subject, "unto his master",
# "also", "again", "within my heart"), then a colon opens a quotation ("saith the Lamb of
# God: I will …", "cried within my heart: O Jesus …", "the learned say: I cannot …").
# It never reaches across . ; ? ! - a colon after a finished clause is not this frame.
QUOTE_FRAME = re.compile(r"\b(?:said|saith|spake|speak|say|says|saying|cried|cry|answered|answer"
                         r"|prayed|asked|wrote)\b[^:.;?!]{0,80}?:\s*(?=[A-Z\"'])", re.I)
OWN_FRAME_COLON = re.compile(r"(?i)\b(?:I|we)\s+(?:do\s+|would\s+|will\s+)?(?:say|declare|testify|speak|tell)\b"
                             r"[^:.;?!]{0,80}:\s*$")
# a33 (2026-11-30): a citation of scripture is a quotation even with no deictic shift - the
# frame names the source ("the scripture … saith", "it is written [by them of old time]
# [also]"); the cited words start a line and a citing "that" stays on the frame line
# (Alma 12:21 "which saith that / God placed cherubim …"; 3 Ne 12:27, 33, 38, 43)
_CITE_END = r"\s*(?:,\s*(?:that\b\s*,?)?|that\b\s*,?|:)\s*(?=[A-Za-z])"   # must end at , / that / :
CITE_FRAME = re.compile(r"(?i)\b(?:the\s+scriptures?\b[^.;:?!]*?\b(?:saith|says|said)"
                        r"|it\s+is\s+written(?:\s+(?:by|unto|in|of)\s+[^,;:.]+?)?(?:\s+also)?)" + _CITE_END)
# the frame split across lines: "What does the scripture mean, / which saith that …"
REL_CITE = re.compile(r"(?i)^\s*which\s+(?:saith|says|said)" + _CITE_END)
CITE_THAT_END = re.compile(r"(?i)(?:\bscriptures?\b[^.;:?!]*\b(?:saith|says|said)|\bit\s+is\s+written\b[^.;:?!]*"
                           r"|^\s*which\s+(?:saith|says|said))\s*,?\s*that\s*,?\s*$")


def words(s):
    return WORD.findall(s)


def alnum(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def starts(lines):
    out, pos = [], 0
    for ln in lines:
        out.append(pos); pos += len(alnum(ln))
    return out


def opener(line):
    w = [x.lower() for x in words(line)]
    while w and w[0] in ("and", "but", "now", "o"):
        w = w[1:]
    if w[:2] == ["or", "rather"]:
        return "or rather"
    return w[0] if w else ""


def _seam(verse_text, a_end, b_start):
    """What stands between two lines being joined, in the verse text: its own spacing, and "" at a no-space junction
    (atu-method ledger LEVER2_INPUT_BREAKS_STALE, 2026-12-17: an always-" " join turned 2 Ne 33:11 "judge ye--for
    Christ" into "judge ye-- for Christ"). Every join in this module goes through it, so a joined line is a cut of
    the text (5-machinery/scripts/line_cut_check.py). Where the two lines cannot be placed side by side in the text
    (something other than whitespace between them), the old single space stands: a join never adds or drops a word."""
    if verse_text is None or not (0 <= a_end <= b_start <= len(verse_text)):
        return " "
    gap = verse_text[a_end:b_start]
    return gap if not gap.strip() else " "


def _seam_after(L, i, verse_text):
    """_seam between L[i] and L[i + 1], the lines placed in the verse text in order (each looked for after the one
    before ends). The old single space when a line cannot be placed."""
    if verse_text is None:
        return " "
    pos, sp = 0, []
    for ln in L[:i + 2]:
        k = verse_text.find(ln.strip(), pos)
        if k < 0:
            return " "
        sp.append((k, k + len(ln.strip())))
        pos = k + len(ln.strip())
    return _seam(verse_text, sp[i][1], sp[i + 1][0])


def for_job_join(lines, verse_text, sentences, clause_count):
    """a36 (a): a reason "For" that the parser starts a new sentence with is judged by its
    job, like any other "for": when the sentence before it is ONE clause, the reason
    explains that clause and joins its line (a21/a22); when the sentence before has more,
    it explains a larger statement and stands (a23). In doubt it stands.
    `clause_count(sentence)` = number of clause atoms the fabric finds in it."""
    if len(sentences) < 2:
        return lines
    # where each line starts and ends in the verse text
    spans, pos = [], 0
    for ln in lines:
        k = verse_text.find(ln.strip(), pos)
        if k < 0:
            return lines                      # cannot place the lines - leave them alone
        spans.append((k, k + len(ln.strip())))
        pos = k + len(ln.strip())
    L = list(lines)
    for si in range(len(sentences) - 1, 0, -1):
        cur, prev = sentences[si], sentences[si - 1]
        first = next((t for t in cur if WORD.search(t.form or "")), None)
        # a reason "For" is the clause's connective (mark / cc), whatever the tagger calls
        # it (it tags ~1/3 of reason-for as ADP); "For this cause …" heads a phrase - not it
        if first is None or (first.form or "").lower() != "for" or \
           (first.deprel or "").split(":")[0] not in ("mark", "cc"):
            continue
        if clause_count(prev) != 1:
            continue                          # explains a larger statement: stands (a23)
        pfirst = next((t for t in prev if WORD.search(t.form or "")), None)
        if pfirst is not None and (pfirst.form or "").lower() == "for":
            continue                          # a series of for-reasons: a21 lets each stand
        if any((t.form or "") == ":" for t in prev[-2:]):
            continue                          # "…the word of the Lord: For …" opens a quotation (a17)
        start = first.start
        prev_end = max(t.end for t in prev)
        li = next((i for i, (a, b) in enumerate(spans) if a == start), None)
        if li is None or li == 0 or spans[li - 1][1] < prev_end - 1:
            continue                          # the previous sentence does not end the line before
        if spans[li - 1][0] > min(t.start for t in prev):
            continue                          # the one-clause sentence is not whole on its line
        L[li - 1] = L[li - 1].rstrip() + _seam(verse_text, spans[li - 1][1], spans[li][0]) + L[li].lstrip()
        del L[li]
        spans[li - 1] = (spans[li - 1][0], spans[li][1])
        del spans[li]
    return L


REUNION = _os_a53.environ.get("BOFM_REUNION", "1") not in ("0", "")
REMNANT = _os_a53.environ.get("BOFM_REMNANT", "1") not in ("0", "")


def remnant_join(lines, verse_text, sentences):
    """framework §2.1 / m37 (b): a single remnant is a coordinated phrase, not a line. A line
    that opens with and / or / nor, has no verb of its own, and hangs on the rest of the
    verse only by coordinates (conj) of words on earlier lines - joins the line
    before ("But they fought for their lives, / and for their wives, and for their
    children", Mosiah 20:11). Two or more words hanging outside the line are the remnants of
    a gapped clause, which may stand ("the women upon the flesh of their husbands, / and the
    children upon the flesh of their fathers", Moroni 9:8). m40's two heavy members carry
    clauses of their own, so they have a verb and are never touched here."""
    if not REMNANT or len(lines) < 2:
        return lines
    spans, pos = [], 0
    for ln in lines:
        k = verse_text.find(ln.strip(), pos)
        if k < 0:
            return lines
        spans.append([k, k + len(ln.strip())])
        pos = k + len(ln.strip())
    toks = [t for s in sentences for t in s]
    sent_of = {id(t): s for s in sentences for t in s}
    L = list(lines)
    li = len(L) - 1
    while li >= 1:
        a, b = spans[li]
        lt = [t for t in toks if a <= t.start < b]
        words = [t for t in lt if WORD.search(t.form or "")]
        ok = bool(words) and (words[0].form or "").lower() in ("and", "or", "nor") and not any(
            t.upos in ("VERB", "AUX") and (t.deprel or "").split(":")[0] not in ("case", "mark", "fixed") for t in lt)
        if ok:
            ids = {id(t) for t in lt}
            tops = []
            for t in words:
                s = sent_of[id(t)]
                by = {int(x.id): x for x in s}
                h = by.get(int(t.head)) if t.head else None
                # a coordinator's own attachment says nothing (Mosiah 20:11 hangs "and" two
                # clauses back); only content words count
                if (h is None or id(h) not in ids) and \
                        (t.deprel or "").split(":")[0] not in ("cc", "punct", "discourse"):
                    tops.append((t, h))
            # every word that hangs outside the line is a coordinate of something before it
            # (one remnant, or a run of them: "and for their wives, and for their children");
            # any other relation is a gapped clause's remnant and may stand
            def _two_remnants(t):
                # a bare noun phrase carrying its own prepositional phrase (not an of-genitive)
                # is two remnants of a gapped clause: "and the children / upon the flesh of
                # their fathers" (Moroni 9:8 - the parser hangs the second under the first)
                s = sent_of[id(t)]
                ks = [x for x in s if x.head and int(x.head) == int(t.id)]
                if any((x.deprel or "") == "case" for x in ks):
                    return False                       # the remnant is itself a PP
                for x in ks:
                    if (x.deprel or "").split(":")[0] in ("nmod", "obl", "advmod"):
                        cs = [c for c in s if c.head and int(c.head) == int(x.id) and (c.deprel or "") == "case"]
                        if (x.deprel or "").startswith("advmod") or (cs and (cs[0].form or "").lower() != "of"):
                            return True
                return False
            if tops and all((t.deprel or "").split(":")[0] == "conj" and h is not None and h.start < a
                            and not _two_remnants(t) for t, h in tops):
                L[li - 1:li + 1] = [L[li - 1].rstrip() + _seam(verse_text, spans[li - 1][1], a) + L[li].lstrip()]
                spans[li - 1:li + 1] = [[spans[li - 1][0], b]]
        li -= 1
    return L


# a55 (Stan 2026-12-01, "switch a51 on"): on by default; BOFM_A51=0 turns it off
A51 = _os_a53.environ.get("BOFM_A51", "1") not in ("", "0")
_AICTP = re.compile(r"^(\W*(?:(?:and|but|now|thus)[\s,]+)*it\s+came\s+to\s+pass,?)(?=\s+\S)", re.I)


def aictp_frame(lines, verse_text, sentences):
    """a51 (Stan 2026-12-01, "approved"; atu-nlp-wiki w4): "And it came to pass" is a
    bleached discourse frame-marker (a calque of wayehi; Chafe's regulatory unit), not a
    thought - it takes its own line, and "that" opens the line it frames. It is not a sole
    arbiter: the frame YIELDS - stays with what follows - when no discrete thought follows
    on that line, i.e. the rest has no finite clause with a subject of its own ("And it came
    to pass in the commencement of the ninth year," with the clause on the next line).
    On by default since a55; BOFM_A51=0 turns it off."""
    if not A51:
        return lines
    # a frame that opens a new sentence inside a line starts its own line too (two independent
    # sentences never share one - framework §2 step 3; 1 Ne 7:16 "… angry with me. And it
    # came to pass that they did lay their hands upon me")
    lines = [part for ln in lines for part in
             re.split(r"(?<=[.?!])\s+(?=(?:And|But|Now)(?:\s+now)?,?\s+it\s+came\s+to\s+pass)", ln)]
    toks = [t for s in sentences for t in s]
    sent_of = {id(t): s for s in sentences for t in s}
    out, pos = [], 0
    for ln in lines:
        k = verse_text.find(ln.strip(), pos)
        pos = k + len(ln.strip()) if k >= 0 else pos
        m = _AICTP.match(ln)
        if k < 0 or not m:
            out.append(ln)
            continue
        cut = m.end()
        rest_start = k + len(ln[:cut].strip()) if ln.strip() == ln else verse_text.find(ln[cut:].strip(), k)
        rest_end = k + len(ln.strip())
        rest = [t for t in toks if rest_start <= t.start < rest_end]
        # a discrete thought: a subject on the rest of the line whose head (a verb, or the
        # predicate of a copula - "they were angry") is there too and is not a participle
        # ("I, Nephi, having been afflicted …" is an absolute, not a clause)
        discrete = False
        for x in rest:
            if (x.deprel or "").split(":")[0] not in ("nsubj", "expl") or not x.head:
                continue
            s = sent_of[id(x)]
            h = next((y for y in s if int(y.id) == int(x.head)), None)
            if h is None or not (rest_start <= h.start < rest_end):
                continue
            f, lem = (h.form or "").lower(), (h.lemma or "").lower()
            participle = (f.endswith("ing") and f != lem) or any(
                y.head and int(y.head) == int(h.id) and (y.form or "").lower() in ("having", "being") for y in s)
            if not participle:
                discrete = True
                break
        if not discrete:
            # or any finite verb on the rest of the line, whatever the parser made its subject
            # ("thus ended the sixty and eighth year", Hel 6:41; "the Lamanites were pursuing
            # us", Alma 56:39): not a participle without a finite auxiliary, not an infinitive
            for t in rest:
                if t.upos not in ("VERB", "AUX"):
                    continue
                s = sent_of[id(t)]
                f, lem = (t.form or "").lower(), (t.lemma or "").lower()
                ks = [y for y in s if y.head and int(y.head) == int(t.id)]
                if f in ("having", "being") or any((y.form or "").lower() == "to" and (y.deprel or "") == "mark" for y in ks):
                    continue
                if (t.deprel or "").split(":")[0] in ("aux", "cop"):
                    h = next((y for y in s if int(y.id) == int(t.head)), None) if t.head else None
                    if f not in ("having", "being", "be", "been") and h is not None and rest_start <= h.start < rest_end:
                        discrete = True
                        break
                    continue
                if f.endswith("ing") and f != lem:
                    continue
                if f.endswith(("ed", "en")) and not any((y.deprel or "").startswith(("nsubj", "aux")) for y in ks) \
                        and (t.deprel or "").split(":")[0] in ("acl", "amod", "advcl"):
                    continue                          # a bare past participle modifying a noun
                discrete = True
                break
        if not discrete:
            out.append(ln)                    # the frame yields
            continue
        out += [ln[:cut].rstrip(), ln[cut:].strip()]
    return out


def subject_reunion(lines, verse_text, sentences):
    """Guard (framework §2.1, forward closure): a line that opens with a predicate whose
    OWN subject stands on an earlier line leaves two incomplete lines - a subject with no
    verb, a verb with no subject ("but he / being an austere and a blood-thirsty man /
    commanded that I should be slain", Mosiah 9:2; "the people who believed / began to be
    very sorrowful", 3 Ne 1:7). The lines from the subject's through the predicate's are
    rejoined. Not a shared-subject coordination (a conjoined verb has no subject of its
    own - a30 decides those); not when the predicate line opens with yea (the §2.2
    amplifier), a pronoun (a resumed subject) or a conjunction; not across a colon or a
    sentence end (a quotation frame)."""
    if not REUNION or len(lines) < 2:
        return lines
    spans, pos = [], 0
    for ln in lines:
        k = verse_text.find(ln.strip(), pos)
        if k < 0:
            return lines
        spans.append([k, k + len(ln.strip())])
        pos = k + len(ln.strip())
    toks = [t for s in sentences for t in s]
    sent_of = {id(t): s for s in sentences for t in s}

    def line_of(t):
        return next((i for i, (a, b) in enumerate(spans) if a <= t.start < b), None)

    L = list(lines)
    li = len(L) - 1
    while li >= 1:
        a, b = spans[li]
        first = next((t for t in toks if a <= t.start < b and WORD.search(t.form or "")), None)
        merged = False
        # "save it be …" / "except …" open an exception, and a subordinator opens a clause of
        # its own - neither is a predicate, whatever the tagger calls it (2 Ne 2:8 "save")
        if first is not None and first.upos not in ("PRON", "CCONJ", "SCONJ", "ADP", "INTJ", "DET", "NOUN", "PROPN") \
                and (first.deprel or "").split(":")[0] not in ("mark", "case", "cc", "discourse") \
                and (first.form or "").lower() not in ("yea", "behold", "and", "but", "or", "nor", "save", "except"):
            s = sent_of[id(first)]
            by = {int(x.id): x for x in s}
            v = first
            if (first.deprel or "").split(":")[0] in ("aux", "cop") or (first.form or "").lower() == "not":
                v = by.get(int(first.head)) if first.head else None
            subj = [x for x in s if v is not None and x.head and int(x.head) == int(v.id)
                    and (x.deprel or "").split(":")[0] in ("nsubj", "csubj")] if v is not None else []
            if v is not None and subj and v.start >= a:
                S = subj[0]
                ls = line_of(S)
                between = verse_text[S.end:a]
                if ls is not None and ls < li and not re.search(r"[:.?!]", between):
                    L[ls:li + 1] = ["".join((_seam(verse_text, spans[j - 1][1], spans[j][0]) if j > ls else "")
                                            + L[j].strip() for j in range(ls, li + 1))]
                    spans[ls:li + 1] = [[spans[ls][0], spans[li][1]]]
                    li = ls
                    merged = True
        if not merged:
            li -= 1
    return L


_BIBLE = None
# KJV British spellings the Book of Mormon text writes the American way ("neighbour" /
# "neighbor", 3 Ne 12:43 = Matt 5:43) - spelling is not a paraphrase
_SPELL = {w + "our": w + "or" for w in ("neighb", "hon", "lab", "savi", "behavi", "sav", "fav", "col",
                                       "rum", "vap", "harb", "endeav", "arm", "od", "splend", "val",
                                       "clam", "vig", "rig", "hum", "tum", "fervo", "succ")}


def _norm_words(text):
    return [_SPELL.get(w, w) for w in re.findall(r"[a-z']+", text.lower())]


def _bible():
    """The KJV (Genesis-Revelation) from data/text-files/lds-scriptures.txt, normalised to
    one lowercase word string for verbatim lookup."""
    global _BIBLE
    if _BIBLE is None:
        from pathlib import Path as _P
        src = _P(__file__).resolve().parent.parent.parent / "data" / "text-files" / "lds-scriptures.txt"
        out = []
        for ln in src.read_text(encoding="utf-8").splitlines():
            ref, _, text = ln.partition("     ")
            out.append(" ".join(_norm_words(text)))
            if ref.startswith("Revelation 22:21"):
                break
        _BIBLE = " | ".join(out)
    return _BIBLE


def verbatim_citation(content):
    """a33 narrowed (Stan, 2026-12-01): a citation of scripture is a quotation only when it is
    WORD FOR WORD - its first clause appears unbroken in a Bible verse ("it is written … that
    thou shalt not commit adultery", 3 Ne 12:27 = Matt 5:27). A paraphrase is a report
    ("which saith that God placed cherubim and a flaming sword on the east of the garden of
    Eden", Alma 12:21 vs Gen 3:24 "placed at the east of the garden of Eden Cherubims"), and
    other criteria place its lines."""
    first = re.split(r"[,;:.?!]", content, maxsplit=1)[0]
    w = _norm_words(first)
    if len(w) < 3:
        return False
    return " " + " ".join(w) + " " in " " + _bible().replace(" | ", "  |  ") + " "


def quote_splits(lines):
    """a33 + a17 (ii): a citation of scripture, and a quotation, start their own line.
    Runs on the rules' lines (inside post) AND on hand-pinned lines (bofm_generate.
    deployed_atu_lines): these decisions hold everywhere, so no pin made before them can
    freeze a quotation onto its frame (Alma 11:22 "And Amulek said unto him: / Yea, …")."""
    L = list(lines)
    # a33: a citation of scripture starts its own line ("that" stays with the frame)
    i = 0
    while i < len(L):
        m = CITE_FRAME.search(L[i])
        if m is None and i > 0 and re.search(r"(?i)\bscriptures?\b", L[i - 1]):
            m = REL_CITE.search(L[i])
        if m and len(words(L[i][m.end():])) >= 3 and len(words(L[i][:m.end()])) >= 3 \
                and verbatim_citation(L[i][m.end():]):
            L[i:i + 1] = [L[i][:m.end()].rstrip(), L[i][m.end():].lstrip()]
            i += 1
        i += 1
    # a17 (ii): a quotation starts its own line - but the speaker's OWN "I say / speak
    # unto you:" is a17 (i) and joins what follows ("Behold I say unto you: Go to …").
    # After a split the remainder is checked again: it can hold a second frame ("…in the
    # land? And again it is said that: Inasmuch as …").
    i = 0
    while i < len(L):
        m = next((x for x in QUOTE_FRAME.finditer(L[i]) if not OWN_FRAME_COLON.search(L[i][:x.end()])), None)
        if m and len(words(L[i][:m.end()])) >= 2 and len(words(L[i][m.end():])) >= 3:
            L[i:i + 1] = [L[i][:m.end()].rstrip(), L[i][m.end():].lstrip()]
        i += 1
    return L


def post(base, lines, verse_text=None):
    """Rendered-line passes, relative to `base` (the same verse with the decisions off).
    a17 (own words join / quotation splits), G (stranded leaders move), a12 interim
    length test, and the 3-word floor for lines the decisions created (a20 exception).
    `verse_text`: every join restores the text's own spacing (_seam_after); None keeps a single space."""
    L = list(lines)
    # a17 (i): the speaker's own "I say unto you (that)" at the end of a line joins what follows
    i = 0
    while i < len(L) - 1:
        m = OWN_FRAME.search(L[i])
        if m and len(words(m.group(1))) <= 4 and not re.search(r"[.?!]\s*$", L[i]):
            L[i] = L[i].rstrip() + _seam_after(L, i, verse_text) + L[i + 1].lstrip()
            del L[i + 1]
            continue
        i += 1
    L = quote_splits(L)
    # G: a stranded leader word moves to the start of the next line
    gmoves = set()
    for i in range(len(L) - 1):
        m = TRAIL_RE.search(L[i])
        if not m or not re.search(r"[A-Za-z]", L[i][:m.start()]):
            continue
        tail = m.group(1)
        if re.search(r"[.?!;]\s*$", tail):            # "Yea." / "and behold;"
            continue
        if re.search(r"(?i)\bthat\s*:\s*$", tail):    # "thou saidst that:" before a quotation
            continue
        if tail.strip(" ,;:").lower() == "also":           # "…together also," - not "and also"
            continue
        if re.fullmatch(r"(?i)\s*that\s*[,;]\s*", tail):  # "strong concerning that," (Alma 7:17):
            continue                                       # the pronoun, not the complementizer
        if CITE_THAT_END.search(L[i]):                     # a33: the citing "that" stays
            continue
        if re.match(r"(?i)\s*now\b", tail) and re.search(r"(?i)\b(until|till|since|from|unto|even)\s*$", L[i][:m.start()]):
            continue                                   # "…until now," - an adverb
        # "I say unto you, yea," - the answer belongs to the saying; only when it follows the
        # verb directly ("knoweth not the gospel of Christ; yea," moves on - Moroni 7)
        if tail.strip(" ,;:").lower() in ("yea", "nay") and re.search(
                r"(?i)\b(say|saith|said)\b(\s+unto\s+\w+)?[\s,]*$", L[i][:m.start()]):
            continue
        seam = _seam_after(L, i, verse_text)          # read before L[i] is cut
        L[i] = L[i][:m.start()].rstrip()
        L[i + 1] = tail.strip() + seam + L[i + 1].lstrip()
        gmoves.add(i + 1)
    # a12/a27: a12 licenses only the break BETWEEN an if-clause and its main clause, so a
    # break the decisions created BEFORE an if-clause is always undone (no length test)
    bstarts = set(starts(base))
    i = 1
    while i < len(L):
        if starts(L)[i] not in bstarts and opener(L[i]) == "if" and i not in gmoves:
            L[i - 1] = L[i - 1].rstrip() + _seam_after(L, i - 1, verse_text) + L[i].lstrip()
            del L[i]
            continue
        i += 1
    # 3-word floor for lines the decisions created; a20: "And I, / even I, …" may stand
    i = 0
    while i < len(L) and len(L) > 1:
        st = starts(L)
        end_new = (i + 1 < len(L) and st[i + 1] not in bstarts)
        nw = [w.lower() for w in words(L[i + 1])] if i + 1 < len(L) else []
        cw = [w.lower() for w in words(L[i])]
        # a20's exception ("And I, / even I, …" may stand) retires under m123 (Stan 2026-12-03, "m123 - a"): m105
        # governs Mosiah 2:26, "And I," no longer stands alone - behind SEAM_M123
        x_even_x = len(nw) >= 2 and nw[0] == "even" and cw and nw[1] == cw[-1] \
            and False
        if len(words(L[i])) < 3 and not x_even_x and (st[i] not in bstarts or end_new) and L[i] not in base:
            if i + 1 < len(L):
                L[i + 1] = L[i].rstrip() + _seam_after(L, i, verse_text) + L[i + 1].lstrip()
            else:
                L[i - 1] = L[i - 1].rstrip() + _seam_after(L, i - 1, verse_text) + L[i].lstrip()
            del L[i]
            continue
        i += 1
    return L
