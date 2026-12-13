"""Seam probe - scoping for atu-nlp-wiki w37 (seam.md, dff7264/cdaefc5). OFFLINE: reads the v0
parse and the published lines, changes nothing.

Counts the seams the parse shows INSIDE published lines, by type (seam.md's S-a..S-g as revised in
atu-nlp-wiki 2504cdf), after the veto list (a line may not end right after a preposition, determiner or
auxiliary that introduces a later word). Punctuation has no force (framework §2.1): a boundary
that falls on punctuation moves to the next word, and no seam is detected from a comma.

  S-a clause-like   advcl / acl / xcomp / ccomp / csubj / parataxis with its own dependents
  S-b member        conj
  S-c non-integrated  appos / vocative, and a disjunct from a closed list (_disjunct: "according to
                    the words of" + a speaker, "verily", an inverted "saith the Lord"), wherever it
                    stands - never a place or manner adjunct ("in a sepulchre"). It must survive a
                    parse of the text with punctuation stripped (asserted in calibrate()).
  S-d fronted       obl / advcl / dislocated / discourse ending before the main verb
  S-e regulatory    a stand-alone "behold" or "yea" (discourse use) - closed list. A frame that
                    takes a complement ("I say unto you, that", "it came to pass that") is not one.
  S-f resumption    the far edge of an S-c / S-h insertion
  S-g heavy subject end of an nsubj / csubj of 9+ words (shorter cuts failed the blind audits,
                    2026-12-02)

    python 5-machinery/scripts/seam_probe.py            # calibrate, then report
"""
import sys, io, re, os, contextlib
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bofm_generate as g

al = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
CLAUSAL = {"advcl", "acl", "xcomp", "ccomp", "csubj", "parataxis"}
REGULATORY = {"behold", "yea"}
# atu-nlp-wiki w62 (c0feeb1): a lone "behold" sets no line edge of its own - the clause around it decides.
# on by default since the fronted clause's own edge carries the break (framework S-e lists only yea, atu-method 284ae10); 0 = the old S-e at behold
if os.environ.get("SEAM_W62", "1") == "1":
    REGULATORY = {"yea"}


def _tree(sent):
    by = {int(t.id): t for t in sent}
    kids = {i: [] for i in by}
    for t in sent:
        if t.head and int(t.head) in by and int(t.head) != int(t.id):
            kids[int(t.head)].append(int(t.id))
    memo = {}

    def span(i, seen=()):
        if i not in memo:
            lo = hi = i
            for k in kids[i]:
                if k in seen:
                    continue            # a cycle in the loaded parse: drop the back edge. The 4 loops (2 Ne 1:12,
                                # Mosiah 4:11, 4:24, 4:26) are made at load time by parse_repair's
                                # _repair_desiderative_would, not by restarted ids (lever-2 review, Q3)
                a, b = span(k, seen + (i,)); lo, hi = min(lo, a), max(hi, b)
            memo[i] = (lo, hi)
        return memo[i]
    return by, kids, {i: span(i) for i in by}


W79_APPOS_LOG = set()   # (verse, head phrase, name): the restrictive appositions w79 (4) opens no S-c for
VERSE_TAG = None        # set by seam_sim while it lays a verse out


def _w79(part):
    return os.environ.get("SEAM_W79", "0") == "1" and part in os.environ.get("SEAM_W79_PARTS", "conj,floor,tail,appos").split(",")


REL_PRON = {"who", "which", "that", "whom", "whose", "whosoever", "whatsoever", "whoso", "what"}

# FW-TEST-FWD's own words: "an additive or focusing particle (also, even ...) ... are not remnants" (seam_sim's _NOT_REMNANT)
NOT_REMNANT = {"also", "even"}
# atu-nlp-wiki w146 (a)(1)'s own words: "an appended clause, *and this/that* (+ *be*) + adverbial" (Quirk §13.10 Note p.923,
# "an elliptical appended clause"; Mosiah 12:12) - the demonstrative is the subject of a verbless clause, not a remnant
APPENDED_DEM = {"this", "that"}
# a constituent of a clause that can be a remnant or its counterpart: an argument, an adjunct or an adverb (FW-TEST-FWD)
_GAP_ROLE = ("nsubj", "csubj", "obj", "iobj", "xcomp", "ccomp", "obl", "advmod", "advcl", "expl")


def _gap_kind(x, by, kids):
    """What a remnant or counterpart is, for the contrast test: ('clause',), ('pp', preposition), ('adv',) or ('nom',)."""
    rel_ = lambda c: (by[c].deprel or "").split(":")[0]
    t = by[x]
    if t.upos in ("VERB", "AUX") or rel_(x) in ("advcl", "ccomp", "csubj") or any(rel_(c) == "cop" for c in kids.get(x, [])):
        return ("clause",)
    cs = sorted(c for c in kids.get(x, []) if rel_(c) == "case")
    if cs:
        return ("pp", (by[cs[0]].lemma or by[cs[0]].form or "").lower())
    if t.upos == "ADV":
        return ("adv",)
    return ("nom",)


def _gap_contrasts(rk, ck):
    """A remnant of kind rk can contrast with a counterpart of kind ck: the same kind, any two prepositional phrases (2 Ne
    13:25 "by the sword" / "in the war"); an adverb with an adjunct phrase (2 Ne 21:6 "together" / "with the kid"); anything
    but a clause with a copular predicate ("pred": the gapped copula's complement, whatever its form - 2 Ne 8:8 "shall be
    forever, and my salvation from generation to generation"); and an adjunct fronted before the verb ("front", a
    preposition) only with a phrase of the same preposition (2 Ne 13:24 "instead of sweet smell there shall be stink; and
    instead of a girdle, a rent")."""
    if ck[0] == "front":
        return rk == ("pp", ck[1])
    if ck == ("pred",):
        return rk != ("clause",)
    return rk[0] == ck[0] or (rk == ("adv",) and ck[0] == "pp")


def gapped_conjoin(k, by, kids):
    """SEAM_ORPHAN_GAP's remnant test (atu-method ledger ORPHAN_GAP_REMNANT_TEST; FW-TEST-FWD, m37 (b)): the conjunct k is a
    later conjoin whose verb is gapped from the conjoin before it, with at least two remnants that each contrast with a
    counterpart there. FW-TEST-FWD: "when a verb is gapped from the conjoin before it (the immediately prior clause, or along
    an unbroken chain of such restorations) ... at least two remnants of the gapped clause stay on it (subject and object,
    say). A remnant is a constituent of the gapped clause that contrasts with a counterpart in the earlier conjoin - an
    argument, an adjunct or an adverb ...; an additive or focusing particle (also, even ...), a negator, a conjunction, a
    vocative, and a modifier inside a remnant phrase are not remnants."
    (1) The verb is elided: k is no verb and carries no copula or auxiliary; UD marks its further remnants as orphans. A
        demonstrative opening w146 (a)(1)'s appended clause is no remnant ("and this because of thine iniquities", Mosiah
        12:12; "and that eternally", Ether 3:14): those are clause conjuncts by w146, not gapped conjoins.
    (2) The conjoin before it is a clause: the nearest earlier conjoin of the coordination (k's governor, or a sister conjunct
        before k) with a verb or a copula; the remnants of an earlier gapped conjoin are passed over (the unbroken chain). A
        noun's conjunct has no gapped verb (Hel 11:13 "her fruit, and her grain in the season of grain"; Alma 5:1 "first in
        the land of Zarahemla, and from thence throughout all the land").
    (3) Two remnants contrast with two different counterparts of that conjoin (_gap_contrasts), in the same order. `[ours]`,
        Claude's reading of "contrasts with a counterpart": gapping keeps the parallel order of its remnants (2 Ne 15:20 "put
        darkness for light, and light for darkness"); and an adjunct fronted before the earlier conjoin's verb is its frame,
        which the later conjoin shares rather than contrasts with, unless the remnant repeats its preposition (1 Ne 15:13 "in the latter days, ... then shall the fulness
        of the gospel ... come unto the Gentiles, and from the Gentiles unto the remnant": "from the Gentiles" has no
        counterpart, so the conjunct has one remnant). The subject is a counterpart wherever it stands. With one counterpart
        the conjunct is a coordinated phrase with an added adjunct, not an elliptical clause (2 Ne 20:25 "the indignation
        shall cease, and mine anger in their destruction")."""
    rel_ = lambda c: (by[c].deprel or "").split(":")[0]
    t = by.get(k)
    if t is None or not (t.deprel or "").startswith("conj") or t.upos in ("VERB", "AUX") or not t.head or int(t.head) not in by:
        return False
    ks = kids.get(k, [])
    if any(rel_(c) in ("cop", "aux") for c in ks) or not any(rel_(c) == "orphan" for c in ks):
        return False
    if appended_clause(k, by, kids):          # w146 (a)(1)'s appended clause - the one detector, shared with SEAM_W146
        return False
    g_ = int(t.head)
    pred = lambda x: by[x].upos in ("VERB", "AUX") or any(rel_(c) == "cop" for c in kids.get(x, []))
    prior = next((x for x in sorted([g_] + [c for c in kids.get(g_, []) if rel_(c) == "conj" and c < k], reverse=True)
                  if pred(x)), None)
    if prior is None:
        return False
    notrem = lambda x: (by[x].form or "").lower() in NOT_REMNANT or by[x].upos == "PART"
    rems = sorted([k] + [c for c in ks if rel_(c) == "orphan" and not notrem(c)])
    cps = sorted([c for c in kids.get(prior, []) if rel_(c) in _GAP_ROLE and c < k and not notrem(c)]
                 + ([prior] if by[prior].upos not in ("VERB", "AUX") else []))
    rk = [_gap_kind(x, by, kids) for x in rems]

    def ck_(x):
        if x == prior:
            return ("pred",)
        kx = _gap_kind(x, by, kids)
        if x < prior and rel_(x) not in ("nsubj", "csubj", "expl"):        # fronted: the frame, shared
            return ("front", kx[1]) if kx[0] == "pp" else ("front", None)
        return kx
    ck = [ck_(x) for x in cps]
    # the longest order-preserving matching of remnants to counterparts
    best = [[0] * (len(cps) + 1) for _ in range(len(rems) + 1)]
    for a in range(1, len(rems) + 1):
        for b in range(1, len(cps) + 1):
            best[a][b] = max(best[a - 1][b], best[a][b - 1],
                             best[a - 1][b - 1] + (1 if _gap_contrasts(rk[a - 1], ck[b - 1]) else 0))
    return best[len(rems)][len(cps)] >= 2


def clause_conjunct(k, by, kids):
    """w83 (SEAM_CONJ_CLAUSE) with F1-F4 (atu-method's lens verdict): the conjunct k is a clause conjunct.
    F1: a REAL subject of its own - on a verb or copular head, not a relative pronoun, not a vocative, and k not inside a
        relative clause (Alma 1:30, 3 Ne 17:7, Hel 5:8 are relatives); read through a lone "behold" (2 Ne 27:3 "and behold
        he is faint": the subject sits under behold).
    F1 narrowed (atu-method 2026-12-04): the head is finite (l.25 with w86: participle conjuncts are PART_CONJ's), and
        nothing of the conjunct's own stands before its subject but a coordinator, adverb, subordinator, discourse word or
        a fronted adverbial - the seam opens the clause (Alma 11:39: a second nsubj "all things which in them are" before
        "he is the beginning" is no clause opening; 1 Ne 1:6's fronted "because of the things" is).
    (6) the verbless "and this / that because | for"; "wo unto X" is typed through seam_sim's repair_wo_clause.
    F2 (gapped / NP conjuncts) is removed: those stay S-b, licensed (l.301, m37 (a)).
    w140 (a) (FW-SEAM-SA, atu-method 54260da): a conjunct whose first member is a verb's object or complement clause is no
        clause conjunct - its seam is S-b, a break between coordinated complements, and FW-WT-PAIR decides it.
    Class (a) (atu-method's gate 2026-12-05, ledger CONJ_CLAUSE_SUBJECTLESS_BREAK): a conjunct that its governor's own
        subject or object follows shares that argument with it - the seam does not open a clause.
    SEAM_CONJ_FRONTED_OBJ (default off; ledger CLAUSE_SEAM_TYPED_AS_MEMBER, 843e808): F1's narrowing also lets a fronted
        object of the head's own (obj / iobj, before the head and its subject) and the operator it inverts stand before the
        subject - Mosiah 26:29 "and whosoever transgresseth against me, him shall ye judge"; Alma 11:39's second nsubj still
        refuses (see CONJ_FRONTED_OBJ)."""
    t = by[k]
    ck = kids.get(k, [])
    if complement_conjunct(k, by, kids) or shares_later_argument(k, by, kids):
        return False
    # SEAM_W146 (w146 (a)(1)): an appended "and this / that" (+ be) + adverbial is a clause conjunct, S-a
    if APPENDED_S_A and appended_clause(k, by, kids):
        return True
    # F1, behold-through
    if (t.lemma or "").lower() == "behold" and not any((by[c].deprel or "").startswith(("nsubj", "obj")) for c in ck):
        for c in ck:
            if (by[c].deprel or "").split(":")[0] in ("parataxis", "ccomp", "conj", "advcl") and clause_conjunct_subject(c, by, kids):
                return True
    if clause_conjunct_subject(k, by, kids):
        return True
    # (6), atu-method's ruling 2026-12-04: a verbless "and this because …" - the demonstrative is a subject of its own, the
    # copula understood (framework fn 5; l.203's copula default): Morm 5:15, Alma 59:12, Hel 13:23, Mosiah 16:2, Mormon 4:13
    if t.upos in ("PRON", "DET") and (t.form or "").lower() in ("this", "that") and any(
            (by[m].form or "").lower() in ("because", "for") and (by[m].deprel or "") in ("case", "mark")
            for c in ck for m in kids.get(c, [])):
        return True
    # (6) on the folded parse: the audit writes the same verbless clause in UD's own shape - the nominal heads the conjunct,
    # the demonstrative is its nsubj and "because" / "for" its case ("and this because of their unbelief": unbelief
    # conj, this nsubj>unbelief, because case>unbelief; Morm 5:15, Alma 59:12, Hel 13:23)
    if any((by[c].deprel or "").startswith("nsubj") and by[c].upos in ("PRON", "DET") and (by[c].form or "").lower() in ("this", "that")
           for c in ck) and any((by[c].form or "").lower() in ("because", "for") and (by[c].deprel or "") in ("case", "mark") for c in ck):
        return True
    # F2 (gapped / NP conjuncts) removed - atu-method's lens verdict 2026-12-04 (15 of 26 reverts, mostly stranded single
    # remnants): a gapped or NP conjunct is no clause for the S-a default. It keeps its licence - an elliptical clause
    # is "licensed by §2 step 1 and taken like any other break" (framework l.301, m37 (a)) - typed S-b, decided by the
    # member and list weights
    return False


# SEAM_W146 part def (atu-nlp-wiki w146 (a)): seam_sim sets this to its w146 reading of the complement conjunct when the switch
# is on - the test reads seam_sim's speech-frame helpers (SPEECH_VERBS, _quote_root, the performative frame, _interrogative)
COMPLEMENT_W146 = None
# SEAM_W146 part appended: seam_sim sets this True - w146 (a)(1)'s appended clause is a clause conjunct (S-a)
APPENDED_S_A = False
# SEAM_CONJ_FRONTED_OBJ (default off; atu-method ledger CLAUSE_SEAM_TYPED_AS_MEMBER, 843e808; Lane B): F1's narrowing (atu-method
# 2026-12-04) lets nothing of the conjunct's own stand before its subject but a coordinator, adverb, subordinator, discourse
# word, fronted adverbial or (gate 2026-12-06) a dislocated topic. It was aimed at Alma 11:39's second nsubj ("and all things
# which in them are; he is the beginning": on the pre-fold parse both "things" and "he" are nsubj of the conjunct
# "beginning"), but it also refuses a fronted OBJECT: Mosiah 26:29 "and whosoever transgresseth against me, him shall ye
# judge" (judge conj > Go; and cc, whosoever dislocated, him obj, shall aux, ye nsubj) has a subject of its own, so the seam
# opens a clause (FW-SEAM-SA, w83) and is S-a, not S-b. Under the switch the conjunct head's own obj / iobj may stand before
# its subject, and an auxiliary or copula of the head standing after that fronted object and before the subject is the
# operator the fronting inverts ("him shall ye judge"), the clause's own opening, not material before it. Still refused:
# a second subject before the subject (Alma 11:39), anything else of the head's own. Tree only: no punctuation, no word list.
# seam_sim sets this from its own env read (and its calibration toggles both); read here too so seam_probe run alone agrees
CONJ_FRONTED_OBJ = True   # shipped c06d300; flag retired (release train sec. 4) - its calibration toggles this global
CONJ_FRONTED_OBJ_LOG = set()   # (verse, conjunct head, its subject, the fronted object, the inverted operator or "")
# SEAM_SA_DEFAULT_KEEP (default off; atu-method gates sec. 49, 7545434, and Open-Work's Mosiah 21:23 re-lay; Lane B): the far
# edge of a clause (FW-SEAM-SA, "the far edge of a clause is an S-a seam ... when the clause's governor is a predicate") was
# read off the clause's subtree SPAN, and the span takes in every punctuation token the parse hangs on the clause or inside
# it - also one that stands past the clause's own last word. The parse often hangs a sentence-final mark on a fronted or
# interposed adverbial clause instead of the root (Mosiah 21:23: the period after "cast into prison" hangs on "gates", head
# of "having been without the gates of the city with his guard", advcl of "discovered"), so the far-edge S-a fell past the
# end of the next clause, and the real edge "... with his guard, / discovered" carried no S-a: only an S-d (rank 1, score
# 1), which the read-aloud scoring does not take on a 20-word line once SEAM_SUBJ_INTERPOSED bars "And the king /". Under
# the switch the far edge of an INTERPOSED clause (between its governor's subject and the governor, the next line opening
# on the resumed predicate: interposed_clause) is the clause's own last WORD (its non-punctuation subtree), so the S-a
# default (FW-ACT, m87) reaches the seam the canon types; no join-default reaches an interposed clause. Fronted frames and
# other far edges keep the span reading: measured unscoped, the same reading at them exposes three other gaps (a frame
# join frame_join_site's span walk misses, Mosiah 14:10; frame_kind's inverted "were it not", Jacob 2:22; FRAME_JOIN's  [m187 TC1: FW-KEEP-JD]
# closed-only veto against a frame-first layout, Hel 5:22, 3 Ne 12:1, Alma 15:18, Ether 12:37) and w130's trailing
# phrase at a parataxis far edge (2 Ne 15:3) - lane-b sa-default-drop-reach.md. Tree only: a punctuation mark's
# attachment no longer moves the seam (the switch removes punctuation's influence; it tests no mark); no word list, no
# verse list. seam_sim mirrors its env read into this global
SA_DEFAULT_KEEP = True   # shipped 97bbdb0; flag retired (release train sec. 4) - its calibration toggles this global
SA_DEFAULT_KEEP_LOG = set()   # (verse, clause head, relation, the span's edge word, the own-words edge word)
# SEAM_SA_NEAR_EDGE (shipped 2026-12-11, lineend release; flag retired 2026-12-13, m185 (3): FW-SEAM-SA, kind F, its floor
# FW-RBAR-FLOOR, kind S - atu-method checked the mapping; the near-edge twin of SEAM_SA_DEFAULT_KEEP): the NEAR edge of a
# clause (its S-a seam, FW-SEAM-SA) was read off the clause's subtree SPAN, whose first token is any punctuation mark the
# parse hangs on the clause head - also one that stands before words of the clause's GOVERNOR. Ether 2:25 "...things; /
# for ye cannot cross this great deep save I prepare you ...": the semicolon after "things" hangs on "prepare" (advcl of
# "cross"), so the span of "save I prepare ..." opened at the semicolon and the seam fell on "for" - the governor's own
# mark - and the clause's real edge "deep / save I prepare" carried no seam at all. Under the switch the near edge is the
# clause's own first WORD (its non-punctuation subtree) wherever the walk from the span's start to that word crosses a
# predicate of another clause (a VERB / AUX outside the subtree): the span has swallowed the governor's words. A gap of
# function words only ("; and / because ...") is the clause's own coordinator or mark and keeps its seam where it was.
# Narrowed after atu-method's audit of the first build (2026-12-11): only an adverbial clause (advcl) whose own first word is
# its own mark dependent - a complement, relative or cleft clause, or a clause whose 'own' verb is a misparse, keeps the span
# reading - and only where the words the move strands before the new seam (the walk's gap) are at least SA_NEAR_EDGE_FLOOR
# syllables (FW-RBAR-FLOOR: no short side stands alone, 'neither can ye / if ye have no hope').
# Tree only: no mark is tested and no word or verse list. seam_sim mirrors its env read into this global
SA_NEAR_EDGE = True   # shipped 2026-12-11; flag retired (m185 (3)) - calibrate_sa_near_edge toggles this global
SA_NEAR_EDGE_LOG = set()   # (verse, clause head, relation, the span-walk edge word, the own-words edge word)
SA_NEAR_EDGE_FLOOR = 5     # syllables: the gap before the new seam may not be shorter (1 Ne 10:6 "and ever would be" = 5 is the shortest kept)
SYLLABLES = None           # seam_sim hands in its syllable counter (word -> int); without it the floor counts words


def appended_dem(d, by):
    """w166 (a) / w168 (a)'s frame (framework FW-TEST-FWD, atu-method 1bc8731), read on the words, whatever the parse hangs
    them on: token d is this / that - a pronoun or determiner, not the complementizer - after "and" (with "yea" and "all"
    allowed between: "and all this, that", Ether 3:18; "yea, and this because", Hel 12:2), directly followed by an
    adverbial: a reason, purpose, condition or accordance clause or phrase (its subordinator or preposition: "and this
    because …", "and this that the word might be fulfilled", "and this according to the words …"), an "as" + noun role
    phrase ("and this as a witness", 3 Ne 7:25), or an adverb ("and that eternally", Ether 3:14). No "be" between: "and
    this is according to …" (1 Ne 22:23) is an ordinary clause with a subject and a copula of its own."""
    t = by.get(d)
    if t is None or t.upos not in ("PRON", "DET") or (t.form or "").lower() not in APPENDED_DEM:
        return False
    j = d - 1
    while j in by and (by[j].upos == "PUNCT" or (by[j].form or "").lower() in ("all", "yea")):
        j -= 1
    if j not in by or (by[j].form or "").lower() != "and" or (by[j].deprel or "") != "cc":
        return False
    # a relative pronoun is no demonstrative ("and all that in them is", Mosiah 13:19: that nsubj of the relative clause)
    hd = int(by[d].head) if by[d].head else 0
    if hd in by and (by[hd].deprel or "") == "acl:relcl":
        return False
    # the adverbial opens after the demonstrative; an additive or focusing particle (NOT_REMNANT) is read past - "and this
    # even if thou wilt …" (Mosiah 27:16) is in the frame, "and this also shall be a sign" (Hel 14:5) is not
    n = d + 1
    while n in by and (by[n].upos == "PUNCT" or (by[n].form or "").lower() in NOT_REMNANT):
        n += 1
    if n not in by:
        return False
    x = by[n]
    rel = (x.deprel or "").split(":")[0]
    return x.upos in ("SCONJ", "ADP", "ADV") or rel in ("mark", "case") or (x.form or "").lower() == "according"


def appended_clause(k, by, kids):
    """w146 (a)(1) with w166 (a) / w168 (a): the conjunct k is an appended clause, "and (yea) (all) this / that" + an
    adverbial (appended_dem) - the one detector, read by SEAM_W146 (the clause is S-a, and no complement conjunct) and by
    the remnant test (gapped_conjoin (1): no gapped conjoin - "It is not gapping, so the remnant rule neither admits nor bars
    it"). The demonstrative is the conjunct itself ("and that eternally": that conj, eternally orphan, Ether 3:14) or the
    first word of its own after its coordinator (the folded shape "and this because of your iniquities": iniquities conj,
    this nsubj, because case, 1 Ne 3:29)."""
    t = by.get(k)
    if t is None or not (t.deprel or "").startswith("conj"):
        return False
    if appended_dem(k, by):
        return True
    cc = [c for c in kids.get(k, []) if (by[c].deprel or "") == "cc"]
    if not cc:
        return False
    j = min(cc) + 1
    while j in by and (by[j].upos == "PUNCT" or (by[j].form or "").lower() in ("all", "yea")):
        j += 1
    if j not in by or not appended_dem(j, by):
        return False
    a, seen = j, set()                                 # the demonstrative is k's own: k governs it
    while a in by and a != k and a not in seen and by[a].head and int(by[a].head) in by:
        seen.add(a)
        a = int(by[a].head)
    return a == k


def complement_conjunct(k, by, kids):
    """w140 (a) (atu-nlp-wiki w140 (a), framework FW-SEAM-SA, atu-method 54260da; Stan 2026-12-05 "w140-a"): the
    coordination k belongs to has, as its first member, a verb's object or complement clause (obj / ccomp / xcomp), so k
    is one of the verb's complements, not a clause conjunct: 1 Ne 3:25 "when Laban saw our property, and that it was
    exceedingly great" (a noun phrase + a content clause), 1 Ne 4:28 "they supposed it was Laban, and that he had slain
    me" (two content clauses of a thought verb). a73's "it came to pass (that)" is no verb with its complement (framework
    l.35, as SEAM_G7 reads it): "And it came to pass that the people were more angry …, / and they cried out" (Alma
    10:24) keeps its clause conjunct."""
    if COMPLEMENT_W146 is not None:
        return COMPLEMENT_W146(k, by, kids)
    r = k
    while (by[r].deprel or "").startswith("conj") and by[r].head and int(by[r].head) in by:
        r = int(by[r].head)
    if r == k or (by[r].deprel or "").split(":")[0] not in ("obj", "ccomp", "xcomp"):
        return False
    g = by.get(int(by[r].head)) if by[r].head else None
    return g is not None and g.upos in ("VERB", "AUX") and not frame_verb(int(g.id), by, kids)


SHARED_ARG = ("nsubj", "csubj", "obj", "iobj")


def shares_later_argument(k, by, kids):
    """Class (a) of atu-method's SEAM_CONJ_CLAUSE gate (2026-12-05): the conjunct k stands between the conjunct it
    coordinates with and that conjunct's own subject or object - the argument comes after k's last word, so both
    conjuncts frame it (right-node raising) and the seam before k opens no clause: Alma 34:13 "and then shall there be,
    or it is expedient there should be, a stop to the shedding of blood" ("stop" is the subject of "be", after "or it is
    expedient there should be")."""
    g = int(by[k].head) if by[k].head else 0
    if g not in by:
        return False
    end = max(_subtree(k, by, kids))
    return any((by[c].deprel or "").split(":")[0] in SHARED_ARG and c > end for c in kids.get(g, []))


FINITE_AUX = {"is", "are", "was", "were", "am", "art", "be", "shall", "will", "hath", "has", "have", "had", "did", "do", "doth",
              "may", "might", "must", "should", "would", "could", "can", "shalt", "wilt", "hast", "hadst", "didst", "dost"}
PRE_SUBJECT_OK = ("cc", "punct", "advmod", "mark", "discourse", "obl", "advcl")


def _subtree(k, by, kids):
    seen, stack = set(), [k]
    while stack:
        j = stack.pop()
        if j in seen:
            continue
        seen.add(j)
        stack += kids.get(j, [])
    return seen


def _skip_punct(i, by, last):
    """the first non-punctuation token at or after i (seams() add()'s own walk; SEAM_SA_DEFAULT_KEEP's log)"""
    while i in by and by[i].upos == "PUNCT" and i < last:
        i += 1
    return i


def interposed_clause(i, own, by, kids):
    # [m187 TC1: FW-KEEP-JD, FW-W98-JOIN]
    """SEAM_SA_DEFAULT_KEEP's class: clause i (own = its non-punctuation words, sorted) stands between its governor's
    subject and the governor - the governor has a subject whose words all come before the clause, the clause ends before
    the governor, and the first word after the clause is the governor itself or its own auxiliary / copula, so the line
    after the break opens on the resumed predicate (Mosiah 21:23 "And the king having been without the gates of the city
    with his guard, / discovered"). A fronted clause (before the subject) is a frame, which the w98 / w101 / w106 join-
    defaults and SEAM_FRAME_JOIN decide; it is outside the class. Tree only."""
    g = int(by[i].head) if by[i].head else 0
    if g not in by or own[-1] >= g:
        return False
    subj = [k for k in kids.get(g, []) if (by[k].deprel or "").split(":")[0] in ("nsubj", "csubj", "expl")]
    if not any(max((j for j in _subtree(k, by, kids) if by[j].upos != "PUNCT"), default=own[0]) < own[0] for k in subj):
        return False
    nxt = _skip_punct(own[-1] + 1, by, max(by))
    return nxt == g or (nxt in kids.get(g, []) and (by[nxt].deprel or "").split(":")[0] in ("aux", "cop"))


def clause_conjunct_subject(k, by, kids):
    """F1's real-subject test on the clause head k."""
    t = by[k]
    ck = kids.get(k, [])
    # an auxiliary makes the head verbal whatever its tag ("he did quake": "quake" tagged NOUN, 1 Ne 1:6)
    head_ok = t.upos in ("VERB", "AUX") or any((by[c].deprel or "").split(":")[0] in ("cop", "aux") for c in ck)
    if not head_ok:
        return False
    subs = [c for c in ck if (by[c].deprel or "").startswith(("nsubj", "csubj", "expl"))]
    if not subs or all((by[c].form or "").lower() in REL_PRON for c in subs):
        return False
    # a finite head: not an -ing head with no auxiliary or copula, not an aux chain opened by being / having with no finite
    # one, not an infinitive (atu-method 2026-12-04: w83's clause needs its own finite verb)
    aux = sorted(c for c in ck if (by[c].deprel or "").split(":")[0] in ("aux", "cop"))
    if any((by[c].deprel or "") == "mark" and (by[c].form or "").lower() == "to" for c in ck):
        return False
    if not aux and (t.form or "").lower().endswith("ing"):
        return False
    if aux and (by[aux[0]].form or "").lower() in ("being", "having") and not any(
            (by[c].form or "").lower() in FINITE_AUX for c in aux[1:]):
        return False
    # the seam opens the clause: nothing of the conjunct's own before its subject (the one nearest the head) but a
    # coordinator, adverb, subordinator, discourse word or fronted adverbial
    real = [c for c in subs if (by[c].form or "").lower() not in REL_PRON]
    before = [c for c in real if c < k]
    sj = max(before) if before else min(real)
    sj_lo = min(_subtree(sj, by, kids))
    # negative inversion: a conjunct opened by 'neither' / 'nor' puts its operator before its subject ("neither should they
    # be scattered again", 1 Ne 15:20 - the 1 Nephi fold's class 2; Quirk §10.60-61 subject-operator inversion after a
    # negative), so an auxiliary or copula there is the clause's own opening, not material before it
    neg_inv = any((by[c].deprel or "") == "cc" and (by[c].form or "").lower() in ("neither", "nor") for c in ck)
    # the gate of 2026-12-06 (ledger GATE_20261206_ENGINE_MISREADS, class (i), Ether 13:11 "and the inhabitants thereof,
    # blessed are they"): a left-dislocated topic is the clause's own (its subject resumes it; UD "dislocated"), and in a
    # subject-complement inversion the fronted predicate (the head itself, before its subject) puts the copula or operator
    # before the subject (Quirk-1985 §18.23 "subject-complement inversion") - the seam opens the clause either way
    inv = k < sj
    pre_ = lambda c: c < sj_lo and (by[c].deprel or "").split(":")[0] not in PRE_SUBJECT_OK + ("dislocated",) \
        and not ((neg_inv or inv) and (by[c].deprel or "").split(":")[0] in ("aux", "cop"))
    if any(pre_(c) for c in ck):
        # SEAM_CONJ_FRONTED_OBJ: a fronted object of the head's own, and an operator of the head's own after it (the inversion
        # the fronting brings), stand before the subject; whatever else stands there still refuses (Alma 11:39's second nsubj)
        fo_ = [c for c in ck if c < sj_lo and c < k and (by[c].deprel or "").split(":")[0] in ("obj", "iobj")]             if CONJ_FRONTED_OBJ else []
        op_ = lambda c: bool(fo_) and min(fo_) < c and (by[c].deprel or "").split(":")[0] in ("aux", "cop")
        if not fo_ or any(pre_(c) and c not in fo_ and not op_(c) for c in ck):
            return False
        fired_ = (VERSE_TAG or "", t.form or "", by[sj].form or "", " ".join(by[c].form or "" for c in fo_),
                  " ".join(by[c].form or "" for c in ck if pre_(c) and op_(c)))
    else:
        fired_ = None
    a, seen = by.get(int(t.head)) if t.head else None, set()
    while a is not None and int(a.id) not in seen:              # not inside a relative clause
        seen.add(int(a.id))
        if (a.deprel or "") == "acl:relcl":
            return False
        a = by.get(int(a.head)) if a.head else None
    if fired_:
        CONJ_FRONTED_OBJ_LOG.add(fired_)
    return True


def part_clause(i, lo, by, kids):
    """w86: the conj unit i is a nonfinite participle clause (Quirk §14.5 p.992) with dependents of its own: an -ing head
    with no finite auxiliary, or a head opened by "being" / "having" (aux or copula); not an infinitive (w61 / m108 keep
    Stan's Mosiah 18:25); not a clause with its own subject (w83's); and not right after a noun it could postmodify,
    unless it opens with an auxiliary or "be" (Quirk §15.61) - those stay with w47 / S-c / class 1."""
    t = by[i]
    ck = kids.get(i, [])
    if any((by[c].deprel or "").startswith(("nsubj", "csubj", "expl")) for c in ck):
        return False
    # the coordination's first member decides its function (the lens batch, atu-method 2026-12-04): a gerund governed by a
    # preposition is no clause ("in the attitude of singing / and praising their God", 1 Ne 1:8, Alma 36:22), and a member
    # that is a verb's complement stays with it ("see … and coming to the Lord", Alma 29:10: class 1 (vi))
    r = i
    while (by[r].deprel or "").startswith("conj") and by[r].head and int(by[r].head) in by:
        r = int(by[r].head)
    if any((by[c].deprel or "").split(":")[0] in ("case", "mark") and (by[c].upos == "ADP" or (by[c].form or "").lower() in (
            "of", "in", "by", "with", "for", "from", "without", "upon", "unto", "on", "at", "through", "after", "before"))
           for c in kids.get(r, [])):
        return False
    # the parse may hang the second predicative member on the verb itself ("when I see many of my brethren truly penitent,
    # / and coming to the Lord their God": "coming" conj of "see", Alma 29:10) - a verb with an xcomp before the conjunct
    if any((by[c].deprel or "").split(":")[0] == "xcomp" and c < i for c in kids.get(r, [])):
        return False
    if (by[r].deprel or "").split(":")[0] in ("xcomp", "obj"):   # not ccomp: the parse tags 1 Ne 2:16's "being exceedingly young" ccomp
        return False
    if any((by[c].deprel or "") == "mark" and (by[c].form or "").lower() == "to" for c in ck):
        return False
    auxs = [by[c] for c in ck if (by[c].deprel or "").split(":")[0] in ("aux", "cop")]
    opens_be = any((x.form or "").lower() in ("being", "having") for x in auxs)
    finite_aux = any((x.form or "").lower() not in ("being", "having", "been") for x in auxs)
    ing = (t.form or "").lower().endswith("ing") and t.upos == "VERB"
    if not (opens_be or (ing and not finite_aux)) or (finite_aux and not opens_be):
        return False
    own = [c for c in ck if (by[c].deprel or "").split(":")[0] not in ("cc", "punct", "aux", "cop", "advmod", "discourse", "conj", "mark")]
    if not own:
        return False
    j = lo - 1
    while j in by and (by[j].upos == "PUNCT" or (by[j].deprel or "") == "cc"):
        j -= 1
    if j in by and by[j].upos in ("NOUN", "PROPN") and not opens_be:
        return False
    return True


def title_name_unit(i, by, kids):
    """SEAM_TITLE_NAME's form (framework l.28): token i is a bare proper name, the very next word after the title or common
    noun it hangs on (appos / flat / compound / nmod), with no word of its own. Not w81's possessor + father / mother; not
    a naming verb's complement ("called the place / Bountiful", 1 Ne 17:6); not a head made unique by a superlative or an
    ordinal ("his eldest son / Nephi", Hel 3:37: nonrestrictive)."""
    if os.environ.get("SEAM_TITLE_NAME", "0") != "1":
        return False
    t = by[i]
    if t.upos != "PROPN" or not t.head or int(t.head) not in by or int(t.head) != i - 1:
        return False
    if (t.deprel or "").split(":")[0] not in ("appos", "flat", "compound", "nmod") or any(by[k].upos != "PUNCT" for k in kids.get(i, [])):
        return False
    hd = by[int(t.head)]
    if hd.upos not in ("NOUN", "PROPN"):
        return False
    hk = kids.get(int(hd.id), [])
    if (hd.lemma or "").lower() in ("father", "mother") and any((by[k].deprel or "") == "nmod:poss" for k in hk):
        return False
    if any((by[k].deprel or "").startswith("amod") and ((by[k].form or "").lower().endswith("est") or
                                                       (by[k].form or "").lower() in ("first", "firstborn", "second", "third", "only"))
           for k in hk):
        return False
    gv = by.get(int(hd.head)) if hd.head else None
    if gv is not None and (gv.lemma or "").lower() in ("call", "name"):
        return False
    return True


def frame_verb(k, by, kids):
    """a73's frame: token k is "pass" under "come", or "come" with an xcomp "pass" (the parse hangs the framed clause on
    either, 1 Ne 1:12)."""
    t = by.get(k)
    if t is None:
        return False
    lem = (t.lemma or "").lower()
    if lem == "pass":
        return bool(t.head) and int(t.head) in by and (by[int(t.head)].lemma or "").lower() == "come"
    return lem == "come" and any((by[c].lemma or "").lower() == "pass" and (by[c].deprel or "").startswith("xcomp")
                                 for c in kids.get(k, []))


def right_bare_adverb(k, by, kids):
    """the adverbial headed by k ends in a bare adverb hung on k from its right ("when the second trump shall sound
    then / shall they", Mosiah 26:25): a resuming adverb the parse may have pulled into the fronted clause, so the
    clause's far edge is in doubt (atu-method's HELD_BY_MISFIRE: "then" resuming a when-clause joins its clause)."""
    seen, stack, ids = set(), [k], []
    while stack:
        j = stack.pop()
        if j in seen:
            continue
        seen.add(j)
        if by[j].upos != "PUNCT":
            ids.append(j)
        stack += kids.get(j, [])
    if not ids:
        return False
    e = max(ids)
    te = by[e]
    # hung from the right on any head inside the adverbial: "in which he was cast out from among the people there /
    # began to be a great war" (Ether 13:15) - the expletive parsed into the relative
    return te.upos == "ADV" and bool(te.head) and int(te.head) in seen and int(te.head) < e \
        and not any(by[c].upos != "PUNCT" for c in kids.get(e, []))


def framed_clause(k, by, kids):
    """token k heads the clause an a73 frame frames (ccomp / xcomp / csubj of the frame verb)."""
    t = by.get(k)
    return t is not None and bool(t.head) and (t.deprel or "").split(":")[0] in ("ccomp", "xcomp", "csubj") \
        and int(t.head) in by and frame_verb(int(t.head), by, kids)


def seams(sent):
    """{token id the line would START with: set of seam types} for one sentence."""
    by, kids, sp = _tree(sent)
    first, last = min(by), max(by)
    root = next((i for i, t in by.items() if (t.deprel or "") == "root"), None)
    out = {}

    def add(i, ty):
        while i in by and by[i].upos == "PUNCT" and i < last:
            i += 1
        if first < i <= last and by[i].upos != "PUNCT":
            out.setdefault(i, set()).add(ty)
    for i, t in by.items():
        rel = (t.deprel or "").split(":")[0]
        lo, hi = sp[i]
        nwords = sum(1 for j in range(lo, hi + 1) if j in by and by[j].upos != "PUNCT")
        # a clause on "be" has its predicate noun or adjective as head ("which should be a sign",
        # 1 Ne 19:10): a cop dependent makes it a clause (found by the stripped-parse check)
        copular = any((by[k].deprel or "").split(":")[0] == "cop" for k in kids[i])
        # SEAM_WO_CLAUSE (atu-method 2026-12-04): "wo unto X" is a verbless clause with an understood "be" (footnote 5);
        # seam_sim's repair_wo_clause makes its predicate the head with "wo" as nsubj - a clause like a copular one
        if True and any(
                (by[k].deprel or "").startswith("nsubj") and (by[k].form or "").lower() == "wo" for k in kids[i]):
            copular = True
        if rel in CLAUSAL and (t.upos in ("VERB", "AUX") or rel == "parataxis" or copular) and kids[i]:
            lo_near = lo
            if SA_NEAR_EDGE:
                own_n = sorted(j for j in _subtree(i, by, kids) if by[j].upos != "PUNCT")
                walk_ = _skip_punct(lo, by, last)
                gap_ = [j for j in range(walk_, own_n[0]) if j in by and by[j].upos != "PUNCT" and j not in set(own_n)] if own_n else []
                gap_syl = sum((SYLLABLES(by[j].form or "") if SYLLABLES else 1) for j in gap_)
                if own_n and own_n[0] > walk_ and rel == "advcl" and (by[own_n[0]].deprel or "") == "mark" \
                        and by[own_n[0]].head and int(by[own_n[0]].head) == i and gap_syl >= SA_NEAR_EDGE_FLOOR \
                        and any(by[j].upos in ("VERB", "AUX") for j in gap_):
                    lo_near = own_n[0]
                    SA_NEAR_EDGE_LOG.add((VERSE_TAG or "", t.form or "", rel, by[walk_].form or "", by[own_n[0]].form or ""))
            add(lo_near, "S-a")
            # the far edge of a clause is a clause seam only when the clause is not inside a phrase:
            # where a relative or participle on a noun ends, its phrase (often a subject) ends - S-g
            # covers that ("the rod of him that smote thee / is broken", 2 Ne 24:29: a 7-word subject)
            # and only when its governor is a predicate - a verb, or a head with its own cop - on the
            # clause's spine, not a word inside a phrase (atu-method on 604a1f3; Stan's must-not
            # Mosiah 18:3 "And as many as would hear his word / he did teach": "hear" hangs on ADJ
            # "many" inside the fronted object, so that edge is the object's end - S-d at most)
            # A sentence's root is on the spine whatever its tag ("blessed are all the pure in heart, / for
            # they shall see God", 3 Ne 12:8, parsed with ADJ "pure" as root). An ADVERB governor whose own
            # head is a predicate is a complex subordinator - "inasmuch as ye shall keep my commandments,
            # / ye shall prosper" (1 Ne 2:20), "as soon as Ammon had read the record, / the king inquired"
            # (Mosiah 8:6): the clause with its adverb is an adverbial clause of that predicate, and its
            # far edge is a clause edge. An adjective, noun or pronoun governor ("as MANY as", "him that")
            # is a phrase, and its edge is not (measured 2026-12-03: without these two, 25 real fronted
            # adverbial clauses lost their break)
            def _pred(x):
                return x is not None and (x.upos in ("VERB", "AUX") or (x.deprel or "") == "root" or any(
                    (by[k].deprel or "").split(":")[0] == "cop" for k in kids[int(x.id)]))
            gv = by.get(int(t.head)) if t.head else None
            g_pred = _pred(gv) or (gv is not None and gv.upos == "ADV" and gv.head
                                   and _pred(by.get(int(gv.head))))
            if rel != "acl" and (g_pred or os.environ.get("SEAM_SA_PRED", "1") != "1"):
                own_ = sorted(j for j in _subtree(i, by, kids) if by[j].upos != "PUNCT") if SA_DEFAULT_KEEP else []
                if own_ and own_[-1] != hi and interposed_clause(i, own_, by, kids):
                    # SEAM_SA_DEFAULT_KEEP: an interposed clause's far edge is its own last word, not the span a stray
                    # mark stretches (the span's hi stays as it is for every other test below)
                    e_span, e_own = _skip_punct(hi + 1, by, last), _skip_punct(own_[-1] + 1, by, last)
                    if e_span != e_own:
                        SA_DEFAULT_KEEP_LOG.add((VERSE_TAG or "", t.form or "", rel,
                                                 by[e_span].form if e_span in by and e_span < last else "<end>",
                                                 by[e_own].form if e_own in by else "<end>"))
                    add(own_[-1] + 1, "S-a")
                else:
                    add(hi + 1, "S-a")
        if rel == "conj":
            # SEAM_ORPHAN_GAP (default off; the 1 Nephi fold's class 1, atu-method 975784c): UD writes gapping with orphan - a
            # conjunct carrying an orphan remnant has at least two remnants (itself and the orphan), so it is the closed
            # elliptical clause of framework FW-TEST-FWD's ellipsis restoration, an S-a seam, not a list member (1 Ne 16:23
            # "and out of a straight stick, an arrow": arrow conj>make, stick orphan>arrow)
            # (the remnant test, atu-method ledger ORPHAN_GAP_REMNANT_TEST: two remnants contrasting with two counterparts of
            # the conjoin before it - gapped_conjoin; an orphan alone is not enough)
            if True and gapped_conjoin(i, by, kids):
                add(lo, "S-a")
            # w83 (SEAM_CONJ_CLAUSE): a conjunct with a subject of its own is a clause conjunct - its seam is S-a
            elif True and clause_conjunct(i, by, kids):
                add(lo, "S-a")
            # w86 (SEAM_PART_CONJ; framework l.25): a coordinated participle clause with dependents of its own that is not a
            # complement takes the S-a seam whatever its conj label (1 Ne 2:16 "being exceedingly young, / nevertheless
            # being large in stature"); no phrase member under w48 or m84, so it is no S-b
            elif os.environ.get("SEAM_PART_CONJ", "0") == "1" and part_clause(i, lo, by, kids):
                add(lo, "S-a")
            else:
                add(lo, "S-b")
        # m105: a subject ends a line only after a nonrestrictive aside with content of its own (the relative
        # of Mosiah 18:1; a20 / a63's "X, even X"). A bare name in apposition to a subject ("I, Nephi,") is
        # not one - it opens no seam on either side (1 Ne 16:1, Stan 2026-12-03; measured behind SEAM_M105_BARE)
        bare_subj_appos = (rel == "appos" and os.environ.get("SEAM_M105_BARE", "0") == "1"
                           and not any(by[k].upos != "PUNCT" for k in kids[i])
                           and t.head and int(t.head) in by and (by[int(t.head)].deprel or "").startswith("nsubj"))
        # w79 (4) (SEAM_W79, part appos): S-c opens at an apposition only when it is nonrestrictive BY FORM, not by the
        # appos label. A determiner or possessive + a common noun + a bare name right after it (no indicator - namely,
        # even, yea - which would be the name's own word) is strict restrictive apposition: "my son / Mosiah" (Mosiah
        # 2:30; Quirk §17.88 p.1316, "[same information unit]" §17.70 p.1305). Every hit is listed (W79_APPOS_LOG):
        # the "my father Lehi" cases stay open for review, not ruled
        restrictive = False
        if rel == "appos" and _w79("appos") and t.upos == "PROPN" and not any(by[k].upos != "PUNCT" for k in kids[i]) \
                and t.head and int(t.head) in by:
            gv_ = by[int(t.head)]
            gi = int(gv_.id)
            if gv_.upos == "NOUN" and gi < i and not any(j in by and by[j].upos != "PUNCT" for j in range(gi + 1, lo)) \
                    and any((by[k].deprel or "").split(":")[0] == "det" or (by[k].deprel or "") == "nmod:poss" for k in kids[gi]):
                head_ = " ".join(by[j].form for j in range(sp[gi][0], gi + 1) if j in by)
                # atu-nlp-wiki w81 (571edb2; framework l.28, 1f22319): a possessor + father or mother + a PERSONAL name
                # keeps its S-c - an interim [ours] rule under test against Stan's gold. A plural group name is no
                # personal name ("their mother Gentiles", 1 Ne 13:17: the name's lemma differs from its form)
                personal = (t.form or "").lower() == (t.lemma or "").lower()
                if (gv_.lemma or "").lower() in ("father", "mother") and personal \
                        and any((by[k].deprel or "") == "nmod:poss" for k in kids[gi]):
                    W79_APPOS_LOG.add((VERSE_TAG, head_, t.form, "open (kept)"))
                else:
                    restrictive = True
                    W79_APPOS_LOG.add((VERSE_TAG, head_, t.form, "no S-c"))
        # SEAM_TITLE_NAME (framework l.28; atu-method's lens verdict 2026-12-04): a title or noun with the bare name that
        # restricts it right after it ("the prophet Samuel", "the river Sidon") is one unit - no S-c before the name and no
        # far-edge S-f after it either (the far edge was scoring +1 "interruption")
        if not restrictive and title_name_unit(i, by, kids):
            restrictive = True
        if rel in ("appos", "vocative") and not bare_subj_appos and not restrictive:
            add(lo, "S-c"); add(hi + 1, "S-f")
        if (t.form or "").lower() in REGULATORY and rel in ("discourse", "advmod") and not kids[i]:
            add(i, "S-e")
        if rel in ("obl", "advcl", "dislocated", "discourse") and root and hi < root:
            add(hi + 1, "S-d")
        # 5(a) (atu-method's lens finding, built with SEAM_G7's narrow scope 2026-12-04): inside "it came to pass (that)
        # …" the framed clause has its own fronted frame - the test above measures against the sentence root ("came"),
        # so it never fired there. "that in the first year that Ether dwelt in the cavity of a rock, / there were" (Ether
        # 13:18): an obl / advcl ending before its own verb, that verb being the clause the frame frames
        if True and rel in ("obl", "advcl") and t.head and int(t.head) in by \
                and hi < int(t.head) and framed_clause(int(t.head), by, kids) and not right_bare_adverb(i, by, kids):
            add(hi + 1, "S-d")
        # w62 / framework S-d (atu-method 284ae10, wiki 760d4cd): a lone "behold" opens the main clause, so
        # a fronted adverbial before it ends at "behold" - "while I was harrowed up by the memory of my
        # many sins, / behold, I remembered" (Alma 36:17). The parse can hang the comma after "behold" on
        # the fronted clause and make the main verb a parataxis, so the edge is found from the words: the
        # clause's last word, then only punctuation (or a coordinator), then a lone behold whose head is
        # the clause's own governor, after it
        if rel in ("obl", "advcl") and t.head:
            desc, stack = {i}, list(kids[i])
            while stack:
                d = stack.pop(); desc.add(d); stack += kids[d]
            c_end = max(j for j in desc if by[j].upos != "PUNCT")   # its own words, not the span's range
            bj = c_end + 1
            while bj in by and by[bj].upos == "PUNCT":
                bj += 1
            bh = by.get(bj)
            if bh is not None and (bh.form or "").lower() == "behold" and not kids[bj] and bh.head \
                    and int(bh.head) == int(t.head) and int(t.head) > bj:
                add(bj, "S-d")
        # S-g (atu-nlp-wiki 603d832; Chafe-1988 p.421): a long subject - 9+ words, the length of
        # Chafe's own case. His second trigger, a short subject that is wholly new, is not built: the
        # indefinite-article proxy fired on known referents ("more than a thousand of the Lamanites /
        # were slain", Alma 49:23) and 5- and 7-word cuts failed both blind audits (2026-12-02)
        # The length is the subject's own: a participle aside set after it ("the men of Antipus,
        # being confused because of the fall of their leaders, / began") is not subject weight
        # (blind audit round 3, Alma 56:51) - a weighing choice, not grammar
        # retired as a seam of its own by atu-method m105 (Stan 2026-12-03, (a): "The cost is that long
        # subjects with no aside lose their break. - agreed"); SEAM_SG=1 restores it for measurement
        if rel in ("nsubj", "csubj") and os.environ.get("SEAM_SG", "0") == "1":
            aside = set()
            for k in kids[i]:
                if (by[k].deprel or "") == "acl" and by[k].upos in ("VERB", "AUX") and k > i:
                    aside |= set(range(sp[k][0], sp[k][1] + 1))
            own_words = sum(1 for j in range(lo, hi + 1) if j in by and by[j].upos != "PUNCT" and j not in aside)
            if own_words >= 9 and not aside:
                add(hi + 1, "S-g")
        d = _disjunct(t, by, kids, sp)
        if d:
            add(lo, "S-c"); add(d + 1, "S-f")
    return out, by


def _disjunct(t, by, kids, sp):
    """S-c's disjuncts (atu-nlp-wiki 603d832; Quirk-1985 §8.121: "syntactically more detached",
    scope over the sentence), a closed list [the list is ours]:
      - "according to the words of" + a speaker: the source reading of BOFM-EP-1 ("according to
        the words of the angel / of Zenock", 1 Ne 19:10) - "according to his word" (manner) is not;
      - "verily" as a clause adverb;
      - an inverted speech frame, "saith the Lord", set into the clause it attributes.
    Lexical and structural, so it does not rest on punctuation (robustness()). Returns the id of the
    disjunct's last word, or None. A source disjunct ends with its speaker's phrase: whatever the
    parse hangs after it ("into the hands of wicked men" under "words", 1 Ne 19:10 - a mis-attach)
    is the host clause resuming (S-f)."""
    f, rel = (t.form or "").lower(), (t.deprel or "").split(":")[0]
    if rel == "obl" and (t.lemma or "").lower() == "word" and any(
            (by[k].form or "").lower() == "according" for k in kids[int(t.id)]):
        for k in kids[int(t.id)]:
            n = by[k]
            if (n.deprel or "").split(":")[0] == "nmod" and (n.upos == "PROPN" or bm_participant(n)):
                return sp[k][1]
    if f == "verily" and rel == "advmod":
        return sp[int(t.id)][1]
    if (t.lemma or "").lower() in ("say", "saith") and f in ("saith", "sayeth") and rel == "parataxis" and any(
            (by[k].deprel or "").startswith("nsubj") and int(k) > int(t.id) for k in kids[int(t.id)]):
        return sp[int(t.id)][1]
    return None


def bm_participant(n):
    import boundary_matrix as bm
    return bm._participant(n)


def vetoed(by, i):
    prev = max((j for j in by if j < i and by[j].upos != "PUNCT"), default=None)
    p = by.get(prev)
    return p is not None and p.upos in ("ADP", "DET", "AUX") and p.head and int(p.head) >= i


def published(book):
    """The simulation's input: the generator's assembled lines (v4-assembled/), not the published edition,
    which since 2026-12-03 is the simulation's own output (re-reading it would re-split split lines)."""
    out, cur = {}, None
    for ln in (g.ASSEMBLED_DIR / g._published_target(book).name).read_text(encoding="utf-8").split("\n"):
        m = re.fullmatch(r"(\d+):(\d+)", ln.strip())
        if m:
            cur = (int(m.group(1)), int(m.group(2))); out[cur] = []
        elif ln.strip() and cur:
            out[cur].append(ln.strip())
    return out


def line_seams(lines, sents):
    """[(line index, word the new line would start with, types)] for seams inside a published line."""
    A = al(" ".join(lines))
    bounds, acc = [], 0
    for ln in lines:
        bounds.append((acc, acc + len(al(ln)))); acc += len(al(ln))
    res, pos = [], 0
    for s in sents:
        ss, by = seams(s)
        off = {}
        for t in s:
            f = al(t.form or "")
            if f:
                j = A.find(f, pos)
                if j >= 0:
                    off[int(t.id)] = j; pos = j + len(f)
        for i, tys in sorted(ss.items()):
            if i in off and not vetoed(by, i):
                li = next((n for n, (a, b) in enumerate(bounds) if a < off[i] < b), None)
                if li is not None:
                    res.append((li, by[i].form, tys))
    return res


def _verse(book, cv):
    with contextlib.redirect_stderr(io.StringIO()):
        p = g.parse_book(book)
    return published(book)[cv], p[cv]


def calibrate():
    """m23: seams Stan's own 1 Ne 19:10 lines take must be found; vetoed and phrase-internal
    points must not be."""
    if True:
        # SEAM_ORPHAN_GAP must-find, on the parse audit's UD gapping for 1 Ne 16:23 (applied in memory: 'arrow' conj>make,
        # 'stick' orphan>arrow): the seam before "and out of a straight stick" is S-a; a plain conj (no orphan) stays S-b
        import copy as _copy
        _l, _s = _verse("1nephi", (16, 23))
        _s = _copy.deepcopy(_s)
        _by = {int(t.id): t for t in _s[0] if str(t.id).isdigit()}
        assert (_by[24].form, _by[27].form, _by[12].form) == ("stick", "arrow", "make"), "calibration: SEAM_ORPHAN_GAP ids moved"
        _by[27].head, _by[27].deprel = "12", "conj"
        _by[24].head, _by[24].deprel = "27", "orphan"
        _ss = seams(_s[0])
        _ss = _ss[0] if isinstance(_ss, tuple) else _ss
        assert "S-a" in _ss.get(19, set()) or "S-a" in _ss.get(20, set()), f"calibration: SEAM_ORPHAN_GAP - 1 Ne 16:23 must be S-a ({_ss})"
    lines, sents = _verse("1nephi", (19, 10))
    found = [(w.lower(), tys) for _li, w, tys in line_seams(lines, sents)]
    words = [w for w, _ in found]
    for must in ("to", "according", "as", "which", "more"):     # lifted up / the aside / its resumption / relatives
        assert must in words, f"calibration: 1 Ne 19:10 no seam before '{must}' ({words})"
    n = sum(1 for w, t in found if w == "according" and "S-c" in t)
    assert n == 4, f"calibration: 1 Ne 19:10 has 4 source disjuncts 'according to the words of', found {n}"
    assert "in" not in [w for w, t in found if "S-c" in t], "calibration: 'in a sepulchre' is an adjunct, not S-c"
    miss = robustness()
    assert not miss, f"calibration: seams lost when punctuation is stripped: {miss}"
    lines, sents = _verse("mosiah", (18, 2))
    words = [w.lower() for _li, w, _t in line_seams(lines, sents)]
    for mustnot in ("resurrection", "redemption", "dead", "people"):    # inside "the resurrection of the dead"
        assert mustnot not in words, f"calibration: Mosiah 18:2 seam inside a phrase before '{mustnot}'"
    return True


# Stan's own breaks (atu-nlp-wiki session ae6672c8, 2026-12-02; readers-bofm 2026-12-02): the word
# each of his lines starts with, inside the verse. Every one must be a seam in BOTH parses.
ANCHORS = {("1nephi", (19, 10)): ["yea", "according", "as", "to", "according", "and", "according",
                                  "and", "according", "which", "which", "more"],      # his layout 2
           ("mosiah", (18, 2)): ["and", "and", "which", "and"]}


def robustness():
    """atu-nlp-wiki 2504cdf / d802ab4: every structural seam must survive a parse of the text with
    punctuation stripped - a seam that flips with punctuation is punctuation-conditioned (framework
    §2.1, parse-substrate corollary). Checked on Stan's anchor breaks, all seam types. Returns the
    misses as [(verse, word, needed, found)].
    History: the first, interposition-based S-c failed this (2026-12-02) - without commas the parser
    hangs "to be lifted up …" under "the words of the angel", so "yieldeth" kept no dependent after
    the aside. (Both parses also hang "into the hands of wicked men" on "words", a parse error.)
    The disjunct list replaced it."""
    misses = []
    for (book, cv), need in ANCHORS.items():
        lines, _s = _verse(book, cv)
        stripped = re.sub(r"[^\w\s]", " ", " ".join(lines))
        with contextlib.redirect_stderr(io.StringIO()):
            bare = g._parse_verse(stripped)
        have = Counter(w.lower() for _li, w, _t in line_seams([stripped], bare))
        for w, n in Counter(need).items():
            if have[w] < n:
                misses.append((f"{book} {cv[0]}:{cv[1]}", w, n, have[w]))
    return misses


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    calibrate()
    tally, nlong, with_any, with_clause, words, nlines = Counter(), 0, 0, 0, 0, 0
    for book in g.BOOKFILE:
        with contextlib.redirect_stderr(io.StringIO()):
            p = g.parse_book(book)
        for k, lines in published(book).items():
            found = line_seams(lines, p.get(k, []))
            for _li, _w, tys in found:
                for ty in tys:
                    tally[ty] += 1
            for li, ln in enumerate(lines):
                n = len(ln.split()); words += n; nlines += 1
                if n > 25:
                    nlong += 1
                    tys = set().union(*[t for j, _w, t in found if j == li]) if any(j == li for j, _w, _t in found) else set()
                    with_any += bool(tys); with_clause += "S-a" in tys
    print("calibration: ok")
    print("seams inside published lines, after the veto list:", dict(sorted(tally.items())))
    print(f"published lines {nlines}, words {words} ({words / nlines:.1f} per line)")
    print(f"lines over 25 words: {nlong}; with a seam: {with_any}; with a clause-like (S-a) seam: {with_clause}")


if __name__ == "__main__":
    main()
