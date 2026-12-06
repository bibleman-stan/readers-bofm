"""Seam simulation - atu-nlp-wiki w37 (b), ruled by Stan 2026-12-02 ("w37 - b"; readers-bofm a59).
OFFLINE: writes candidate files and a sheet; changes nothing published. The guard narrowing it
uses (m86-m88) was ratified by atu-method's framework rewrite (m91, c80cf37, 2026-12-02);
publication still waits on Stan's judgment of the simulation (w37).

It starts from the published lines and only SPLITS (w37 is about lines too long; joins are not in
its scope). Each line over its band's span is split at its best seam while the score clears the
threshold, then each half is tried again. Both reading bands run from one pass (wiki w40), and every
break records its strength.

    score = rank + motivations - counterforces + pressure(words)

  rank          seam_probe.py's seams: S-a clause 3; S-g after a heavy subject 2; the others 1
                (Levelt-1989 pp.304-305 give a qualitative order of options for completing a phonological
                phrase, no numeric rank; the numbers are ours - w75)
  motivations   +1 each: a new participant takes over as subject (D3a); a fronted time frame (D3b);
                a member of a series of three or more, or a repeated opener (D4, any register); a
                registry marker, yea / or rather (D5); an interruption or its resumption (S-c / S-f);
                a new referent introduced by "a / an"
  counterforces binding: a complement (ccomp, or "that" + clause under a verb of saying/knowing)
                -3; a relative clause on a common noun or pronoun (may be restrictive) -2; a relative
                on a name 0 (non-restrictive, Quirk §17.5 p.1241; Hoek p.373 covers only nonrestrictive
                relatives - w75). Continuity: a verb sharing the
                subject of the verb before it -1 (D6)
  never         the veto list (seam_probe.vetoed); a side under 3 words ([ours]: Nasselqvist p.129 counts
                syllables, 7-30, and Marschall pp.146-147 rejects any floor - w75, w79);
                a side ending on a function word; any [grammar] bar (grammar_bar)
  w46 (a')      (atu-nlp-wiki, Stan 2026-12-02) only GRAMMAR verdicts are bars. Weights: m84 -2,
                a bare coordinated member -3 (m37 (c) / m39, [ours]), a shared-subject verb with its own
                complement +1 (a67), an appositive to a subject +1 (a63); m40's subject bar is [ours]
                and runs as a bar or a weight (-2) by SEAM_M40=bar|weight
  pressure      by band - oral: 0 to 6 words, 1 to 13, 3 to 25; silent: 0 to 13, 1 to 19, 3 to 25;
                past 25 words (Marschall L2) the best allowed seam is taken whatever its score
  threshold     5

The weights, the curve and the threshold are starting values [ours], to be fit on Stan's own lines
(ANCHORS) - nothing here is a finding.

    python 5-machinery/scripts/seam_sim.py <out_dir>
"""
import sys, io, re, json, contextlib, random
# usage before the pipeline imports, which need PYTHONPATH=atu-method (atu-method 8e74ea9)
if __name__ == "__main__" and (len(sys.argv) < 2 or sys.argv[1].startswith("-")):
    print(__doc__); sys.exit(0 if len(sys.argv) > 1 else 2)
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import edition_flags                       # the shipped switches are the defaults (edition-flags.json); env overrides
edition_flags.apply()
import bofm_generate as g
import seam_probe as sp
import boundary_matrix as bm

al = sp.al
RANK = {"S-a": 3, "S-g": 2, "S-h": 0}   # S-h lowest (wiki w52): taken last in rank-first selection; its score base is 1 like other sub-clausal seams
# oral 0/2/3 (atu-method m92, 2026-12-02): of 0/1/3, 0/2/3 and 0/2/4, the finest that keeps every
# must-not and a19 join (0/2/4 split Hel 8:26 "and your fornication")
BANDS = {"oral": [(6, 0), (13, 2), (25, 3)], "silent": [(13, 0), (19, 1), (25, 3)]}
# atu-method m92: the oral curve is calibrated - SEAM_ORAL="a/b/c" sets the pressure up to 6 / 13 / 25 words
import os as _os
if _os.environ.get("SEAM_ORAL"):
    _p = [int(x) for x in _os.environ["SEAM_ORAL"].split("/")]
    BANDS["oral"] = [(6, _p[0]), (13, _p[1]), (25, _p[2])]
OUTER, THRESHOLD, MIN_SIDE = 25, 5, 3
# m84 redraft switches (see grammar_bar); set from the environment so variants run side by side
import os
# frozen at their defaults (w75 "off" = no variant switching, atu-method 2026-12-03): the wiki found no basis for
# choosing among the variants; m84's -2 weight stays (l.72). A different value is a new measured proposal.
MEMBER_TEST = "line-taker"     # a list member without a phrase of its own takes the weight
ADJ_COUNTS = True              # an adjective counts as a phrase of its own
PAIR_RULE = "as-list"          # a pair is weighed as a list
# atu-nlp-wiki w46 (a'), ruled by Stan 2026-12-02 ("w46: a'"; evidence wiki/guard-grounding-audit.md):
# only GRAMMAR verdicts stay hard bars. TENDENCY rules are weights here; OURS rules are tagged [ours]
# and tested by the sheet. m40's subject bar is [ours]: run as a bar and as a weight, side by side.
M40_MODE = os.environ.get("SEAM_M40", "m93")                       # bar | weight | m93 (atu-method m93, refines a69)
# m40 waits for a subject's VERB: an absolute participle clause ("he having subjected them", Alma 12:17, which the
# parse makes the root with the sentence before as its outer subject) has no finite verb to wait for
# (atu-method on the w65 basis list, 2026-12-03: a detector fault, fixed behind a flag). Only the OUTER subject the
# parse hangs on such a clause is released: the participle's own subject stays bound ("I, Jacob, / having
# ministered" - Jacob 4:1 and Alma 9:1 must keep "I, Jacob," / "I, Alma," whole, m117)
M40_FINITE = os.environ.get("SEAM_M40_FINITE", "0") == "1"


def nonfinite_head(v, by, kids):
    """A verb whose auxiliary chain opens on a participle or gerund (having / being) and carries no finite
    auxiliary or copula: the head of an absolute clause, not a finite verb."""
    if v is None:
        return False
    aux = sorted(k for k in kids.get(int(v.id), []) if (by[k].deprel or "").split(":")[0] in ("aux", "cop"))
    return bool(aux) and (by[aux[0]].form or "").lower() in ("having", "being") and not any(
        (by[k].form or "").lower() in ("is", "are", "was", "were", "am", "art", "shall", "will", "hath",
                                       "has", "have", "had", "did", "do", "doth", "may", "might", "must", "should",
                                       "would", "could", "can", "shalt", "wilt", "hast", "hadst", "didst")
        for k in aux[1:])
# a70 (m41's v3): relatives and participles that two line-blind readers both judged DESCRIBING. Only
# these lift the [undecided] bar; anything else keeps it
V3_DESCRIBE = Path(__file__).resolve().parents[2] / "data/text-files/v3-adjudication/describe-identify.json"
DESCRIBED, IDENTIFIED = set(), set()
if V3_DESCRIBE.exists() and os.environ.get("SEAM_V3", "1") == "1":
    _v3 = json.loads(V3_DESCRIBE.read_text(encoding="utf-8"))["cases"]
    DESCRIBED = {r["key"] for r in _v3 if r["verdict"] == "describes"}
    IDENTIFIED = {r["key"] for r in _v3 if r["verdict"] == "identifies"}
# w47 (iii), the comma cue: OFF - atu-method m94 declined it (framework §2: punctuation has zero
# force; returned to the wiki). Kept behind a switch only so the wiki's measurement can be rerun
COMMA_CUE = os.environ.get("SEAM_W47_COMMA", "0") == "1"
# atu-method m91 rev 3 / m92: at a join-default site in a line past JD_ONSET words (14, the canon's ceiling;
# 132b66f's 13 was moved back by 05a652c), the threshold is 1.
# Adopted 2026-12-02 after measurement: every A19_JOINS case holds (Mosiah 26:17's line is 13 words),
# 0 must-not splits; Mosiah 18 gains 18:12 and 18:26. Onset 6 (rev 2) split Mosiah 26:17 - rejected
JD_LOW = os.environ.get("SEAM_JD_LOW", "1") == "1"
JD_ONSET = int(os.environ.get("SEAM_JD_ONSET", "14"))   # the canon's BoFM ceiling (framework §2 size, w36); 17 was non-canonical (atu-method, 2026-12-02)
PAIR_MODAL = os.environ.get("SEAM_PAIR_MODAL", "1") == "1"
W48_PHRASE = os.environ.get("SEAM_W48_PHRASE", "1") == "1"   # w48 all-or-none counts a member with no phrase of its own (wiki: within w48; Stan 18:9)
# D4 as the matrix defines it: an earlier SISTER unit on the first side opens with the same head,
# subordinator or preposition in the same function (Stan, Mosiah 18:21 "having … / having …")
# framework §2 step 3 D4 as amended by w60 (atu-method 1401c75): (i) a pair, the second directly after
# the first with no coordinator between, repeating its head / subordinator / frame in the same
# function; (ii) a series of three or more of the same type, coordinated or not. No punctuation test.
D4_SISTER = os.environ.get("SEAM_D4_SISTER", "1") == "1"
D4_REGISTER = os.environ.get("SEAM_D4_REGISTER", "1") == "1"   # D4 weighted by register: +2 on a PAIR in a heightened span, else +1; a series stays +1 under w48 (atu-method m102; on a series the +2 split Stan's 18:9 must-not)
# framework §2 step 1 S-a as amended by w60: a participle clause after its verb is S-a when its three
# [ours] supplementive tests hold, otherwise review. No punctuation test.
SUPPLEMENTIVE = os.environ.get("SEAM_SUPPLEMENTIVE", "1") == "1"
# "1": w60 as framework text - a clause failing a test goes to review. "0" (default until the stand-in passes
# Stan's 18:21): a passing clause is freed from the complement bars; a failing one is left as the engine had it
PART_REVIEW = os.environ.get("SEAM_PART_REVIEW", "1") == "1"   # ON since the a70-style readers ran (participle-supplement.json, 2 rounds, calibration 5/5 both): framework S-a as written (atu-method 9a98ca7)
# test (2)'s noun phrase: "any" (w60 as written) or "obj" (only the verb's own object - measured alternative)
PART_NP = os.environ.get("SEAM_PART_NP", "any")
# [ours] stand-in lists, compiled for w60 after Quirk's complementation chapters (§16.39ff, §3.49 catenatives)
# and §15.62 (position / motion verbs); the wiki's pointers, not page-checked here
CAT_ING = {"avoid", "deny", "detest", "dislike", "enjoy", "escape", "finish", "mind", "miss", "postpone", "risk",
           "admit", "appreciate", "consider", "delay", "resent", "resist", "begin", "start", "commence",
           "continue", "cease", "stop", "quit", "keep", "like", "love", "hate", "prefer", "dread", "remember",
           "forget", "regret", "try", "need", "deserve", "want", "require", "bear", "endure", "forbear",
           "intend", "propose", "recall", "recollect", "anticipate", "contemplate", "excuse", "forgive",
           "imagine", "justify", "mention", "suggest", "leave", "fear"}
CAT_OBJ_ING = {"see", "behold", "hear", "watch", "feel", "notice", "observe", "perceive", "smell", "view", "find",
               "catch", "keep", "have", "get", "set", "send", "discover", "spy", "leave"}
POS_MOTION = {"sit", "stand", "lie", "lay", "come", "go", "run", "walk", "ride", "fly", "kneel", "lean", "hurry", "rush",
              "flee", "hasten"}   # "lay": the parse keeps the past of lie as its own lemma (Alma 31:3 "which lay nearly bordering")
# the m107 guard's motion / posture exemption (a pair of verbs joins when the first is one: "came and stood
# before me", 1 Ne 8:5), grounded in GKC §120d,g and Quirk §13.98 (atu-method 2-evidence/motion-verb-
# coordination.md, 977e6cc / 52ac372), which add return ("he returned and digged", Gn 26:18) and arise /
# rise (§120g). Kept apart from POS_MOTION, which w60 test (3) calibrates on its own cases
PAIR_MOTION = POS_MOTION | {"return", "arise", "rise"}
# canon BOFM-R7: "Non-finite infinitival purpose adjuncts (bare to + VERB) are out of scope and merge with
# their matrix motion verb" (colometry-canon.md). The purpose test: the infinitive is an adverbial on a
# verb of motion or gathering - the motion verbs of PREP_VERBS and PAIR_MOTION, and the gathering verbs
# ("assembling themselves together / to hear the word of the Lord", Mosiah 18:32; "gathered together at
# the place of Mormon, / to hear the words of Alma", 18:7). An infinitive on any other verb may be its
# complement (the parse labels some advcl) and is left alone. [ours] scope, measured behind SEAM_R7INF
# R7's own closed list (5-machinery/validators/colometry/validate_rule_07_inf_merge_ud.py MOTION_VERBS,
# = validate_rule_29_ud.py R7_MOTION_VERBS): subject-control motion verbs; causative motion (send,
# command, suffer + to) is R17's. Replaces the hand-written list of 7f7b740 (audit: it let in lay, stand
# and enter, whose infinitives belong elsewhere - "laying traps", "stand open", "a covenant … to do")
R7_MOTION = {"go", "come", "depart", "return", "journey", "travel", "ascend", "descend", "march", "run", "walk",
             "flee", "retreat", "arise", "rise", "hasten", "pass", "wander", "tarry", "stay", "remain", "abide",
             "sit", "gather", "assemble", "lift", "fall"}
R7_HELD, R7_NO = {}, set()      # per verse: offset -> (sentence, infinitive head, governor); holds dropped after layout
R7_CAP = 26                     # a held line past this many words drops the hold (Mosiah 18:7, an anchor, is 26)
R7INF = os.environ.get("SEAM_R7INF", "1") == "1"   # ON. Not BOFM-R7 as a rule (its motion list is retired, framework §2 size l.154): this is a21's INTERIM detector for a trailing infinitival purpose clause, the join-default step 3 (l.80) still applies. Partially implemented: motion verbs only, the most precise call we have (80% precision / 24% recall on AV gold, d643946); C5 (m112) extends it to any verb once the purpose call clears gold (w74). R7_CAP is the cap. atu-method, 2026-12-03, withdrawing its own default-off ruling (3b334f8)
PART_REVIEW_LIST = set()        # w60 review cases (m102: listed), written to part-review.txt
# a70-style verdicts on test (2)'s cases: both readers "supplementive" -> S-a
V3_SUPPLEMENT = Path(__file__).resolve().parents[2] / "data/text-files/v3-adjudication/participle-supplement.json"
SUPPLEMENT_V3 = set()
if V3_SUPPLEMENT.exists() and os.environ.get("SEAM_V3", "1") == "1":
    SUPPLEMENT_V3 = {r["key"] for r in json.loads(V3_SUPPLEMENT.read_text(encoding="utf-8"))["cases"]
                     if r["verdict"] == "supplementive"}
A27 = os.environ.get("SEAM_A27", "0") == "1"   # a27 fronted-if join-default LIFTED by a72 (b) (Stan 2026-12-03, "a72 - b"); 1 = the old join-default
D4_LOG = []
D4_CAL_BAD = ("alma", (2, 17))   # the D4 known non-case: "contend with the Nephites / with great strength"                      # the D4 sister matches, counted for the run summary
GROUND_OLD = os.environ.get("SEAM_GROUND_OLD", "0") == "1"   # A/B only: w47/w50 before the grounding audit (1dc31e0)   # m101 applied (f0ac7f9); on once its calibration gate passes (calibrate_new)
POSITIVE_SIGNS = ("(D3a)", "(D3b", "(D4", "(D5)")   # the only signs that split a join-default site (§2 step 3)
OLD_BARS = os.environ.get("SEAM_OLD_BARS", "0") == "1"
BC = os.environ.get("SEAM_BC", "1") == "1"                  # m90 backward containment guard
BC_REACH = int(os.environ.get("SEAM_BC_REACH", "1"))       # lines back the antecedent may sit (m90: a tuned number)
BC_LOG = []
FORBID = set()            # breaks m90 refused for the verse being laid out
RETRY_OLD = os.environ.get("SEAM_RETRY_OLD", "0") == "1"   # A/B only: hold the line when its best seam fails (before the m101 audit)
BARE_OLD = os.environ.get("SEAM_BARE_OLD", "0") == "1"     # A/B only: the bare-first-member test before the m101 audit     # A/B only: the complement and speech-frame bars before m99's fixes
BOOKS = [b for b in os.environ.get("SEAM_BOOKS", "").split(",") if b]   # restrict a run (speed)
W48 = 2                  # [ours] w48: a series already broken weights its other members toward a break
BROKEN_SERIES = set()    # (sentence, series head) broken in the verse being simulated


def clause_key(by, kids, h):
    """The clause headed by h, and its sentence, as one key (describe_queue.py writes the same)."""
    def span(k, seen=()):
        lo = hi = k
        for c in kids[k]:
            if c not in seen:
                a, b = span(c, seen + (k,)); lo, hi = min(lo, a), max(hi, b)
        return lo, hi
    lo, hi = span(h)
    clause = " ".join(by[k].form or "" for k in range(lo, hi + 1) if k in by)
    sent = " ".join(by[k].form or "" for k in sorted(by))
    return al(clause)[:120] + "|" + al(sent)[:80]
W = {"m84": -2,          # TENDENCY: Marschall T3(b) p.154 "they tend to correspond to ... qualified by at least one dependent"
     "bare": -3,         # m37 (c) / m39: grounded as a tendency for lexicalized or given pairs (Scheppers p.30;
                         #   Chafe-1994 pp.113, 118-119); applied to every bare pair it exceeds that basis, erring
                         #   toward joining, and is [ours] there (w80). Unnarrowed; SEAM_GROUP_F's m37 part is the record
     "m40": -2,          # [ours] m40's subject bar, when SEAM_M40=weight
     "a67": 1,           # TENDENCY (p.118 as a direction only, w75): Chafe-1994 p.118 "whenever the conjuncts do express separate new ideas, we find
                         #   them in separate intonation units"; "own complement" stands in for "new idea" [ours]
     "a63": 1}           # TENDENCY: Quirk §17.68 pp.1303-04, nonrestrictive appositives in "separate tone units"
FUNCTION_END = {"CCONJ", "SCONJ", "ADP", "DET", "AUX", "PART"}
SAYKNOW = {"say", "know", "testify", "declare", "speak", "tell", "write", "think", "suppose", "believe",
           "perceive", "command", "swear", "behold", "see", "hear", "promise", "show", "teach", "remember"}
# atu-method on the drift audit (2026-12-03): the complement bar under a SAYKNOW verb also caught a PURPOSE clause
# ("I write unto my people, … that they may know the judgments of God", 2 Ne 25:3) - a purpose clause is an
# adjunct, not the verb's complement. Exempted behind a flag: "that" + may / might (the purpose modal)
PURPOSE_EXEMPT = os.environ.get("SEAM_PURPOSE_EXEMPT", "0") == "1"
PURPOSE_BAR_LOG = []       # (verse, clause head) where the bar meets a purpose clause - reported per run


def is_purpose_that(t, by, kids):
    """A that-clause whose modal is may / might (mayest, mightest): the purpose reading. Logged when seen.
    v2 (atu-method's verdict on e6a453a): an ADVCL only, never an acl (a that … might clause on "promise" is a noun
    complement, l.66), and "that" must be its SOLE subordinator - "if it so be that God may give" (Mormon 7:1) is
    a conditional whose that-clause is the extraposed subject of "be"."""
    if (t.deprel or "").split(":")[0] != "advcl":
        return False
    marks = {(by[k].form or "").lower() for k in kids[int(t.id)] if (by[k].deprel or "") == "mark"}
    if marks != {"that"}:
        return False
    anc = by.get(int(t.head)) if t.head else None      # a subordinator on the clause above ("if it so be / that")
    if anc is not None and any((by[k].deprel or "") == "mark" and (by[k].form or "").lower() != "that"
                               for k in kids.get(int(anc.id), [])) and (anc.lemma or "").lower() == "be":
        return False
    aux = {(by[k].form or "").lower() for k in kids[int(t.id)] if (by[k].deprel or "").startswith("aux")}
    hit = bool(aux & {"may", "might", "mayest", "mightest"})
    if hit:
        PURPOSE_BAR_LOG.append((CURRENT_VERSE, t.form))
    return hit


def pressure(band, n):
    if n > OUTER:
        return None                     # forced
    for top, p in BANDS[band]:
        if n <= top:
            return p
    return BANDS[band][-1][1]


# framework §2 step 1 S-h (m100, 85969a3): the closed BoFM list of verbs that take a prepositional
# complement. The same list feeds the obligatory-prepositional-complement bar (§2 step 2 (a)). [ours]:
# motion verbs' goal phrase, placement verbs' place phrase (put, set, lay - 2 Ne 8:23 "put it / into
# the hand" is the bar's known-bad), prepositional verbs (enter into, hearken unto, believe on), and a
# speech or giving verb's addressee or recipient phrase. On a listed verb the FIRST prepositional
# phrase after it (and after its object) is required; any later one is an adjunct. On any other
# verb every prepositional phrase is an adjunct. A break before a required phrase of an unlisted
# verb is a defect: add the verb.
PREP_VERBS = {
    "put", "set", "lay", "place", "cast", "thrust", "plant", "hide",
    "go", "come", "enter", "return", "depart", "flee", "journey", "travel", "pass", "walk", "proceed",
    "ascend", "descend", "arrive", "march", "sail", "bring", "lead", "carry", "send", "drive", "deliver",
    "dwell", "abide", "remain", "tarry", "sojourn", "belong", "pertain", "consist", "depend", "rely",
    "trust", "believe", "hearken", "listen", "look", "call", "cry", "pray", "turn", "lean", "partake",
    "say", "speak", "declare", "preach", "testify", "write", "give", "show", "impart", "minister",
    "eat", "drink", "taste", "partake",              # partitive of-objects (w55): "impart of their substance"
}
SH_SUPPRESSED = set()       # first-phrase S-h candidates the list holds back, for review (wiki, 2026-12-02)
SH_OWN = ("nmod", "acl", "nummod", "compound")
# verbs that take an object plus a to-infinitive complement ("caused them to", "set himself to",
# "suffered themselves to be slain"); after any other verb, object + to-infinitive is purpose [ours]
OBJ_CONTROL = {"cause", "command", "suffer", "set", "persuade", "compel", "constrain", "entice", "bid",
               "charge", "exhort", "beseech", "desire", "will", "want", "teach", "help", "enable", "permit",
               "allow", "lead", "stir", "warn", "call", "ordain", "appoint", "choose", "send", "inspire",
               "deliver", "give", "grant", "make", "let", "require", "tell", "ask", "pray", "begin"}
SLOT_TIME = {"day", "days", "year", "years", "time", "times", "morning", "night", "month", "months",
             "hour", "season", "seasons", "generation", "generations", "age", "ages", "life", "death"}
SLOT_PLACE = {"land", "lands", "city", "cities", "place", "places", "earth", "world", "wilderness",
              "country", "sea", "river", "valley", "mountain", "mountains", "hill", "house", "temple",
              "borders", "ground", "heaven", "heavens"}
SLOT_MANNER = {"manner", "way", "ways", "wise"}
SLOT_EXTENT = {"end", "uttermost", "extent", "degree", "measure"}
# SEAM_EVEN_SLOT (default off; atu-nlp-wiki 2655cc6, settled under w53, relayed by atu-method's INPUT_BREAK_GUARD ledger
# note): a repeated-preposition even-phrase is w53's filled-slot afterthought, a licensed S-c, when an EARLIER phrase with
# the SAME ROLE on the SAME PREDICATE fills the slot ("into the borders of the land, / even into the city of Ammonihah",
# Alma 16:2; Hel 3:31; Ether 14:23). The repeated preposition is the cue, not the test: "unto him … / even unto the ends of
# the earth" (Mormon 9:25) is a recipient then an extent, no filled slot. The two prepositions must give the same role
# (PREP_ROLE, a closed class: goal, place, source, path; atu-method's EVEN_PHRASE ledger order of 2026-12-06 for Alma 50:9
# "into the east wilderness, / even to the borders"), and the phrases must fill one slot: both placed in one slot of the
# closed list (time / place / manner / extent), or the even-phrase restates the earlier phrase's own head noun; a slot the
# list cannot place on either side opens nothing (v3/v4, m41). The phrase must hang on the verb (obl): a parse that hangs it
# on a noun is a parse item, not patched here. Under the same switch, w130's amplifier exclusion (_W130_AMP) drops "even"
# except where w53 fires (S-c, typed here) - and except the shapes w147 holds open (a direction particle before the phrase;
# the second half of a from … to range), which stay excluded until the wiki rules (bofm-cleared-switches.json,
# W130_TRAILING_ADJUNCT_JOIN, 2026-12-06)
EVEN_SLOT = os.environ.get("SEAM_EVEN_SLOT", "0") == "1"
EVEN_SLOT_LOG = set()      # (verse, even-phrase head form, earlier filler form): the S-c this switch adds
W147_HELD_LOG = set()      # (verse, shape, phrase): an even-phrase w130 would join, kept out pending atu-nlp-wiki w147
# (SEAM_EVEN_SH, 2f9c03b, is RETIRED - atu-method's ruling on w156-correl 6903d9c, ledger EVEN_PHRASE_SH_SKIPPED: its only
# layout reach was four clause-final "even as" similes it broke - S-h 1 + FW-MOT-REF's "new referent" on the simile's
# article + read-aloud pressure 3 = the threshold - against FW-SEAM-SH's w155 (a), which joins them. The switch and its
# S-h branch in extra_seams are removed; PREP_ROLE (SEAM_EVEN_SLOT's same-role classes, 0 lines) is kept. The w155 (a)
# join rides on w149 (c)'s existing one: even_reading's "simile" verdict, below.)
_RANGE_TO = {"to", "unto", "until", "till"}   # a from … to range's second preposition (Quirk §9.37, §8.59)


def _slot_any(k, by, kids):
    """slot_of, also reading the head's own form: the slot lists carry plural forms ("borders", "lands") that the
    lemma lookup never meets (the parse lemmatizes "borders" as border)."""
    sl = slot_of(k, by, kids)
    if sl:
        return sl
    f = (by[k].form or "").lower()
    for name, lst in (("time", SLOT_TIME), ("place", SLOT_PLACE), ("manner", SLOT_MANNER), ("extent", SLOT_EXTENT)):
        if f in lst:
            return name
    return None


def _case_word(k, by, kids):
    cs = [m for m in kids.get(k, []) if (by[m].deprel or "") == "case"]
    return (by[min(cs)].form or "").lower() if cs else None


def _opens_before(c, k, by, kids, span):
    """phrase c begins before phrase k: c's head and its preposition precede k's first token (c's subtree may run past k
    where the parse hangs later material on it: Alma 22:27 'from the sea east … even to the sea west')"""
    cs = [m for m in kids.get(c, []) if (by[m].deprel or "") == "case"]
    return c < span[k][0] and (not cs or min(cs) < span[k][0])


# The role a preposition gives its phrase: a closed grammatical class (Quirk §9.15-9.17: destination, position, source,
# path), stated once. A preposition outside these classes is its own class (the repeated preposition stays the cue).
# Alma 50:9 "go forth into the east wilderness, / even to the borders by the seashore": goal, then goal
PREP_ROLE = {"goal": {"to", "unto", "into", "onto", "toward", "towards"},
             "place": {"in", "at", "on", "upon", "within", "among", "amongst"},
             "source": {"from", "out"},
             "path": {"through", "throughout", "across", "along", "over", "past", "via"}}
_PREP_ROLE_OF = {p_: r_ for r_, ps_ in PREP_ROLE.items() for p_ in ps_}


def prep_role(p):
    return _PREP_ROLE_OF.get(p, p)


def even_same_role(k, h, by, kids, span):
    """SEAM_EVEN_SLOT: the earlier phrase on the same predicate h whose preposition has k's role (PREP_ROLE: same class,
    or the same preposition outside the classes) and that fills k's slot - or None."""
    p = _case_word(k, by, kids)
    if p is None:
        return None
    sk = _slot_any(k, by, kids)
    for c in sorted(kids.get(h, [])):
        if c == k or (by[c].deprel or "").split(":")[0] != "obl" or (by[c].deprel or "") == "obl:agent" \
                or not _opens_before(c, k, by, kids, span) or _case_word(c, by, kids) is None \
                or prep_role(_case_word(c, by, kids)) != prep_role(p):
            continue
        sc = _slot_any(c, by, kids)
        if (sc and sk and sc == sk) or ((by[c].lemma or "").lower() == (by[k].lemma or "").lower() and not (sc and sk)):
            return c
    return None


def w147_shape(k, by, kids, span):
    """The two shapes atu-nlp-wiki w147 holds open, at an even-phrase headed by k: 'range' - k is the second half of a
    from … to range: a from-phrase is its sister before it, or k lies inside one ("from the west sea, / even unto the east",
    Hel 4:7; "from the time that Lehi left Jerusalem, / even down until the present time", 3 Ne 5:15); 'particle' - a
    direction adverb (a particle, compound:prt, DIRECTIONAL, or a -ward(s) adverb) on k's governor before the phrase, and
    k's preposition directional ("come forth / even unto the land of promise", Ether 2:7; "pursue Coriantumr eastward, /
    even to the borders", Ether 14:26). None otherwise. An adverb that carries the phrase ("even down to this time") is
    passed over to its own governor; one that heads the phrase (w130's unit head at "even down to this time", Hel 6:29)
    stands for the prepositional phrase hung on it."""
    if _case_word(k, by, kids) is None and by[k].upos == "ADV":
        k = min((c for c in kids.get(k, []) if c > k and _case_word(c, by, kids)), default=k)
    p = _case_word(k, by, kids)
    gov = int(by[k].head) if by[k].head and int(by[k].head) in by else None
    while gov is not None and by[gov].upos == "ADV" and (by[gov].deprel or "").startswith("advmod")             and by[gov].head and int(by[gov].head) in by:
        gov = int(by[gov].head)
    if gov is None:
        return None
    if p in _RANGE_TO:
        if any(_case_word(c, by, kids) == "from" and _opens_before(c, k, by, kids, span) for c in kids.get(gov, []) if c != k):
            return "range"
        if any(_case_word(a, by, kids) == "from" for a in _ancestors(int(by[k].head), by)):
            return "range"
    dirv = lambda c: (by[c].deprel or "") == "compound:prt" or ((by[c].deprel or "").startswith("advmod") and by[c].upos == "ADV"
                                                                and ((by[c].form or "").lower() in DIRECTIONAL
                                                                     or re.search(r"wards?$", (by[c].form or "").lower())))
    if p in DIRECTIONAL and any(c < span[k][0] and dirv(c) for c in kids.get(gov, [])):
        return "particle"
    return None


# SEAM_W147 / SEAM_W149 (default off): atu-nlp-wiki w147 (a) and w149 (c), audited cb837f4; Stan 2026-12-06 "All are
# approved"; carried into FW-SEAM-SC and FW-MARKER-A1 (atu-method fbf7f65). atu-method's build order 6 (bofm-cleared-switches
# .json, INPUT_BREAK_GUARD, the 2026-12-06 w147 / w149 note).
#   W147 (a)  the slot is filled by CLASS (time; place and direction), a direction particle included: a direction particle
#             on the governor before a goal or place even-phrase fills its slot - S-c (Ether 2:7, 2:13, 14:26, Hel 1:9,
#             11:29, 1 Ne 8:20, 13:12, Alma 50:9). An even-phrase of extent or result after a particle is not settled by w147
#             and goes to review (m41): no S-c, logged.
#             A from … to range is one construction: its second half adds to nothing and opens no S-c (Alma 19:11, 22:27,
#             Ether 12:3 lose it). A verb-hung range joins below the outer bound (w122 (a); the guard's RANGE tag at an input
#             break, w130 at an engine seam); a noun-hung one is w130's (Ether 1:3, 1 Ne 5:12-13, Hel 8:16): no tag joins it.
#             "from time to time" (Alma 36:29) is a frequency answer, not a range's first half.
#   W149 (c)  an even that fills an EMPTY slot: where it interrupts and the main thought resumes after it, a2 governs (the
#             marker motivates the break; a18's shape, Mosiah 1:3 "we must have suffered in ignorance, / even at this present
#             time, / not knowing ..."); clause-finally it does not - it joins below the bound under w130 (Alma 27:27, Alma
#             44:12, Moroni 9:10). Under SEAM_W130, _W130_AMP keeps "even" out of the join only for an interrupting one.
# Which phrases a particle fills (w147_particle_fills): one the slot list places as a place; never one it places in another
# class (time, manner, extent: Alma 23:5 "handed down / even to the present time"); an unplaced goal / place phrase only
# after a direction ADVERB (forth, back, along, eastward), not after a phrasal verb's own particle (compound:prt: bring
# down, lift up, puff up - Alma 31:27 "puffed up, / even to greatness"), whose phrase reads as extent or result ([ours]).
# On the ruling's 13 published sites that test agrees 12 times; Alma 29:16 "carried away" (an adverb) is the 13th. So the
# ruling's extent / result sites stay its own REVIEWED CASES (W147_EXTENT_REVIEW), keyed by verse and the phrase's head
# word so a second even-phrase in the verse is not caught; a structural extent / result test that reaches the 13th is owed.
W147 = os.environ.get("SEAM_W147", "0") == "1"
W149 = os.environ.get("SEAM_W149", "0") == "1"
# w155 (a) (atu-nlp-wiki w155 (a), carried at atu-method 9ef1cad in FW-SEAM-SH: "An as + a noun phrase with no finite verb of
# its own is a prepositional phrase, so its seam is S-h: a clause-final even as + a verbless noun phrase joins below the bound
# (w149 (c)), and past the bound the line stays long, in review (w134 (a)). 2 Ne 27:3, Mosiah 12:3, Mormon 4:18 and Ether
# 15:22 stay joined"). The join is w149 (c)'s own: even_reading reads such a phrase 'simile', and the joins that take w149
# (c)'s 'empty' take it too - TRAIL_BARE at a no-candidate input break, the W130 path at an engine seam - with no weight of
# its own. A simile need not be bare (w155 (a) names "a man who is drunken with wine"). Clause-final as w155 (a) reads it:
# nothing of its predicate after it but punctuation or a clause ("valued even as a garment in a hot furnace; for he shall
# know", Mosiah 12:3), and no conjoint predicate sharing its subject (w149 (c), 2bb4950). Acts only under SEAM_W149;
# SEAM_W155_SIMILE=0 is the A/B toggle
W155_SIMILE = os.environ.get("SEAM_W155_SIMILE", "1") == "1"


def _as_simile(k, by, kids):
    """the phrase headed by k is as + a verbless noun phrase: k nominal, 'as' its case or mark, no subject or copula of its
    own (a finite verb of its own makes a clause: "even as he was merciful", Ether 13:7)"""
    x = by.get(k)
    if x is None or x.upos not in ("NOUN", "PROPN", "PRON", "NUM"):
        return False
    ks = kids.get(k, [])
    return any((by[c].form or "").lower() == "as" and (by[c].deprel or "").split(":")[0] in ("case", "mark") for c in ks) \
        and not any((by[c].deprel or "").split(":")[0] in ("nsubj", "cop", "csubj", "expl", "aux") for c in ks)
W147_LOG = set()        # (verse, what, phrase): S-c given by a particle, S-c removed at a range, extent / result to review
W147_EXTENT_REVIEW = {("alma 10:18", "destruction"), ("alma 27:17", "exhausting"), ("alma 29:16", "separation"),
                      ("alma 54:9", "destruction"), ("helaman 3:34", "persecution")}


def _retarget_adv(k, by, kids):
    """an adverb that carries the phrase ("even down to this time") stands for the prepositional phrase hung on it"""
    if _case_word(k, by, kids) is None and by[k].upos == "ADV":
        return min((c for c in kids.get(k, []) if c > k and _case_word(c, by, kids)), default=k)
    return k


def _phrase_gov(u, by):
    """the governor of the phrase unit u: its head, an adverb chain (advmod) passed over, as w147_shape reads it"""
    gov = int(by[u].head) if by[u].head and int(by[u].head) in by else None
    while gov is not None and by[gov].upos == "ADV" and (by[gov].deprel or "").startswith("advmod") \
            and by[gov].head and int(by[gov].head) in by:
        gov = int(by[gov].head)
    return gov


def w147_range(k, by, kids, span):
    """the second half of a from … to range (w147_shape's 'range'), unless every from-phrase it would pair with already
    carries its own to-half ("from time to time / even down to the present day", Alma 36:29: a frequency answer)"""
    if w147_shape(k, by, kids, span) != "range":
        return False
    k = _retarget_adv(k, by, kids)
    gov = _phrase_gov(k, by)
    froms = [c for c in kids.get(gov, []) if c != k and _case_word(c, by, kids) == "from" and _opens_before(c, k, by, kids, span)] \
        if gov is not None else []
    froms += [a for a in _ancestors(int(by[k].head), by) if _case_word(a, by, kids) == "from"] if by[k].head else []
    own_to = lambda c: any(_case_word(d, by, kids) in _RANGE_TO and d < span[k][0] for d in kids.get(c, []))
    return any(not own_to(c) for c in froms)


def w147_particle_fills(k, by, kids, span):
    """w147 (a): a direction particle on the governor before the phrase fills the place-and-direction slot of a goal or
    place even-phrase (its preposition's role is goal or place, or the slot list places its head as a place)"""
    if w147_shape(k, by, kids, span) != "particle":
        return False
    sl = _slot_any(k, by, kids)
    if sl == "place":
        return True
    if sl is not None:
        return False        # the particle fills the place-and-direction class only ("handed down / even to the present time")
    # an unplaced head: a goal / place phrase after a direction ADVERB (forth, back, along, eastward: advmod) has its slot
    # filled; after a phrasal verb's own particle (compound:prt: bring down, lift up, puff up) the phrase reads as extent or
    # result and goes to review ([ours], calibrated on the ruling's 13 published sites: 12 of 13; Alma 29:16 "carried away",
    # an adverb, stays in the ruled list)
    gov = _phrase_gov(k, by)
    adv = [c for c in kids.get(gov, []) if c < span[k][0] and (by[c].deprel or "").startswith("advmod") and by[c].upos == "ADV"
           and ((by[c].form or "").lower() in DIRECTIONAL or re.search(r"wards?$", (by[c].form or "").lower()))] \
        if gov is not None else []
    return bool(adv) and prep_role(_case_word(k, by, kids)) in ("goal", "place")


def _shared_subject_pair_after(gov, end, by, kids):
    """w149 (c) as atu-nlp-wiki 2bb4950 reads it with a18: the even-phrase ends ONE PREDICATE OF A PAIR THAT SHARES ONE
    SUBJECT - one clause with a conjoint predicate (Quirk §13.52 p.948) - so the thought resumes after it and the even is not
    clause-final: "as I have been suffered to spend my days in your service, / even up to this time, / and have not sought
    gold" (Mosiah 2:12). The predicate is the governor climbed through open complements (xcomp: spend > suffered); a later
    conjunct of it (or, where it is itself a conjunct, of its first conjunct) that predicates with no subject of its own
    shares the subject. A later conjunct with its own subject is a second clause: the even ends its clause (Alma 44:12
    "smote it / even to the earth, / and it broke")."""
    j = gov
    while (by[j].deprel or "").split(":")[0] == "xcomp" and by[j].head and int(by[j].head) in by:
        j = int(by[j].head)
    tops = [j] + ([int(by[j].head)] if (by[j].deprel or "").split(":")[0] == "conj" and by[j].head
                  and int(by[j].head) in by else [])
    own = lambda d: any((by[c].deprel or "").startswith(("nsubj", "csubj", "expl")) for c in kids.get(d, []))
    pred = lambda d: by[d].upos in ("VERB", "AUX") or any((by[c].deprel or "").split(":")[0] == "cop" for c in kids.get(d, []))
    return any(d > end and (by[d].deprel or "").split(":")[0] == "conj" and pred(d) and not own(d)
               for t in tops for d in kids.get(t, []))


def even_reading(e, by, kids, span):
    """w147 / w149's reading of the even-phrase opened by the token e (focusing 'even'). None if e opens no prepositional
    phrase. Else a dict: u (the unit e hangs on), k (the phrase head), gov, verdict, bare, interrupts. The verdict:
      yea            'yea, even': the registry marker's seam, before yea (FW-SEAM-SC)
      range-verb     the second half of a range on a verb: joins below the bound (w147 (a), w122 (a))
      range-noun     the same on a noun: w130's, no tag
      particle       a direction particle fills the slot: S-c (w147 (a))
      review-extent  an extent / result phrase after a particle: review (w147 (a), the ruled cases)
      adjcomp        the selected complement of an adjective (FW-BAR-ADJCOMP; Mosiah 15:7 "subject / even unto death"):
                     refiled under the adjective-complement tag (INPUT_BREAK_BARS_UNCALIBRATED), not w149's
      filled         an earlier adjunct of the same class fills the slot (w53's S-c; Mosiah 18:9)
      unplaceable    the slot list cannot place the phrase: review (m41)
      interrupting   an empty slot, and the phrase's own predicate goes on after it - a later dependent of the governor,
                     or a later conjoint predicate sharing its subject (_shared_subject_pair_after; atu-nlp-wiki 2bb4950,
                     Mosiah 2:12): a2's break stands (w149 (c))
      empty          an empty slot, clause-final: joins below the bound under w130 (w149 (c))
      simile         (SEAM_W149 with W155_SIMILE) a clause-final even as + a verbless noun phrase: w155 (a), joined as 'empty'
    The filler scope is w53's: an earlier obl of the same slot on the governor or a clause above it (extra_seams), the
    same-role test, and - w147 (a) - a direction particle; a slot-bearing adverbial CLAUSE is not read as a filler."""
    if not by[e].head or int(by[e].head) not in by:
        return None
    u = int(by[e].head)
    # an adverb that carries no phrase of its own hangs on the phrase it introduces ("even down until the time that ye
    # shall receive", Moroni 10:3; "even down to the commencement", 1 Ne 5:12): that phrase is the unit
    if by[u].upos == "ADV" and _case_word(u, by, kids) is None \
            and not any(c > u and _case_word(c, by, kids) for c in kids.get(u, [])) \
            and by[u].head and int(by[u].head) in by and int(by[u].head) > u and _case_word(int(by[u].head), by, kids):
        u = int(by[u].head)
    first = next((j for j in range(span[u][0], span[u][1] + 1) if j in by and by[j].upos != "PUNCT"), None)
    if first != e:
        return None
    k = _retarget_adv(u, by, kids)
    if _case_word(k, by, kids) is None:
        return None
    gov = _phrase_gov(u, by)
    if gov is None:
        return None
    sub = set(_sub_ids(k, kids)) | {k}
    bare = not any(c != k and (by[c].deprel or "").split(":")[0] not in ("case", "det", "advmod", "cc", "punct", "fixed")
                   and (by[c].deprel or "") != "nmod:poss" for c in sub) and not any(by[c].upos in ("VERB", "AUX") for c in sub)
    after = [d for d in kids.get(gov, []) if d > span[u][1] and (by[d].deprel or "").split(":")[0] not in (
        "conj", "parataxis", "punct", "cc", "discourse")]
    r = dict(u=u, k=k, gov=gov, bare=bare, interrupts=bool(after) or _shared_subject_pair_after(gov, span[u][1], by, kids),
             verdict=None)
    prev = max((j for j in by if j < e and by[j].upos != "PUNCT"), default=None)
    if prev is not None and (by[prev].form or "").lower() == "yea":
        r["verdict"] = "yea"
    elif W149 and W155_SIMILE and _as_simile(k, by, kids):
        # w155 (a): clause-final unless a later dependent of its predicate is no clause, or a conjoint predicate shares its
        # subject; an as-phrase the predicate goes on after is a2's (w149 (c)), read 'interrupting'
        go_on = [d for d in kids.get(gov, []) if d > span[u][1] and (by[d].deprel or "").split(":")[0] not in (
            "conj", "parataxis", "punct", "cc", "discourse", "advcl", "ccomp", "list")]
        r["verdict"] = "interrupting" if go_on or _shared_subject_pair_after(gov, span[u][1], by, kids) else "simile"
    elif w147_range(u, by, kids, span):
        r["verdict"] = "range-verb" if by[gov].upos in ("VERB", "AUX") or any(
            (by[c].deprel or "").split(":")[0] == "cop" for c in kids.get(gov, [])) else "range-noun"
    elif w147_shape(k, by, kids, span) == "particle" and (CURRENT_VERSE, (by[k].form or "").lower()) in W147_EXTENT_REVIEW:
        r["verdict"] = "review-extent"
    elif w147_particle_fills(k, by, kids, span):
        r["verdict"] = "particle"
    elif by[gov].upos == "ADJ" and (by[gov].lemma or by[gov].form or "").lower() in ADJ_PREP and min(
            (c for c in kids.get(gov, []) if c > gov and (by[c].deprel or "").split(":")[0] in ("obl", "nmod")
             and _case_word(c, by, kids)), default=None) in (u, k):
        # the adjective's selected complement - its first prepositional phrase (the engine's ADJ_PREP list, as
        # required_pp reads it, but whatever its slot: "subject / even unto death")
        r["verdict"] = "adjcomp"
    else:
        sl = slot_of(k, by, kids) or _slot_any(k, by, kids)
        filled = sl is not None and any(
            (by[c].deprel or "").split(":")[0] == "obl" and c != k and span[c][1] < span[u][0] and slot_of(c, by, kids) == sl
            for a in _ancestors(gov, by) for c in kids.get(a, []))
        if filled or even_same_role(k, gov, by, kids, span) is not None:
            r["verdict"] = "filled"
        elif sl is None:
            r["verdict"] = "unplaceable"
        else:
            r["verdict"] = "interrupting" if r["interrupts"] else "empty"
    return r


# w56 (framework fb622df): S-h's predicate is the clause's predicate head, a copular clause's adjective
# included; an adjective's OWN selected complement stays required ("full of", "desirous of") [ours]
ADJ_PREP = {"full", "desirous", "worthy", "unworthy", "mindful", "ashamed", "afraid", "sure", "guilty",
            "free", "subject", "like", "nigh", "near", "faithful", "diligent", "obedient", "acquainted",
            "fond", "jealous", "glad", "sorry", "weary", "partaker", "heir", "conscious", "aware", "capable",
            "fit", "ready", "slow", "quick", "swift", "zealous", "anxious", "careful", "grateful", "thankful"}


def required_pp(h, by, kids):
    """The token id of the prepositional complement a LISTED verb (or selecting adjective) requires:
    its first obl after it."""
    v = by.get(h)
    listed = (v.lemma or "").lower() in PREP_VERBS if v is not None else False
    if PREP_LIST and v is not None:
        listed = ((v.lemma or "").lower() in PREP_VERBS | PREP_LIST_ON) and (v.lemma or "").lower() not in PREP_LIST_OFF
    if v is None or (not listed and not (v.upos == "ADJ" and (v.lemma or "").lower() in ADJ_PREP)):
        return None
    # a passive verb's by-agent is an adjunct, never its required phrase ("had been spoken / by the mouth
    # of the holy prophets", Mosiah 18:19; atu-nlp-wiki sweep)
    # a time phrase is never the required place / goal / recipient phrase ("did hide himself / in the
    # daytime / from the searches of the king": the required phrase is of the verb's kind, wiki on a75ab27)
    post = sorted(c for c in kids.get(h, []) if c > h and (by[c].deprel or "").split(":")[0] == "obl"
                  and (by[c].deprel or "") != "obl:agent" and slot_of(c, by, kids) != "time"
                  and any((by[m].deprel or "") == "case" for m in kids.get(c, [])))
    # SEAM_PREP_LIST (framework l.42ff as amended, atu-method 84ea2d9 / 4f18eda, on atu-nlp-wiki's audited grading 767771f;
    # Quirk §10.9 (c)(i), §8.38, §16.3): come / go bar only their FIRST DIRECTION phrase, and none when a particle (forth,
    # out, in) carries the direction ("come out / in the fulness of his wrath", 2 Ne 1:17) or a finite verb is coordinated
    # with them ("came and stood"); "come to pass" is a chain - nothing after it is its required phrase ("came to pass /
    # because of their rebellion", Alma 57:33); "enter in" is complete
    if PREP_LIST:
        lem = (v.lemma or "").lower()
        ck = kids.get(h, [])
        if (lem == "pass" and v.head and int(v.head) in by and (by[int(v.head)].lemma or "").lower() == "come"
                and (v.deprel or "").startswith("xcomp")) or (lem == "come" and any(
                (by[c].lemma or "").lower() == "pass" and (by[c].deprel or "").startswith("xcomp") for c in ck)):
            return None
        # the particle is forth / out / in only (l.42ff): "go down / into the ship", "came up / upon the north" keep the bar
        if lem in ("come", "go", "enter") and any(c > h and (by[c].form or "").lower() in ("forth", "out", "in") and (
                (by[c].deprel or "") == "compound:prt" or (by[c].deprel or "").startswith("advmod")) for c in ck):
            return None
        if lem in ("come", "go"):
            # "came and stood": the coordinated verb comes before any phrase of come / go's own - not a later clause's
            # verb ("they had come to an agreement that they would not go", "and came to a place … and", "I come to that
            # faith …; and I will tell")
            obls = [c for c in ck if c > h and (by[c].deprel or "").split(":")[0] == "obl"]
            if any(c > h and (by[c].deprel or "").startswith("conj") and by[c].upos == "VERB"
                   and (not obls or c < min(obls)) for c in ck):
                return None
            post = [c for c in post if {(by[m].form or "").lower() for m in kids.get(c, [])
                                        if (by[m].deprel or "") in ("case", "fixed")} & DIRECTIONAL]
        # 3 Ne 28:12's idiom: "the three who should tarry" (4 Ne 1:14, Morm 9:22) - tarry in a relative clause stands bare
        if (v.form or "").lower().startswith("tarr") and (v.deprel or "").startswith("acl"):
            return None
    return post[0] if post else None


PREP_LIST = os.environ.get("SEAM_PREP_LIST", "0") == "1"
PREP_LIST_OFF = {"flee", "depart", "return", "arrive"}      # stand bare in their motion sense ("and fled", Mosiah 19:12)
PREP_LIST_ON = {"dwell", "tarry", "remain", "stay", "live"}  # a place or state fills the slot (Quirk §8.38 "lived in poverty");
#                                                             the parse lemmatizes every "tarry" as stay
# goal / source / path prepositions (Quirk §9.15-9.17); "in" / "on" / "at" are position, "with" accompaniment
DIRECTIONAL = {"to", "unto", "into", "onto", "upon", "toward", "towards", "from", "out", "through", "throughout",
               "over", "across", "along", "up", "down", "by", "before", "after", "forth", "away", "round", "around",
               "past", "beyond", "via", "against", "behind", "back"}


def slot_of(k, by, kids):
    """time / place / manner / extent of a prepositional phrase, from preposition + head noun."""
    preps = {(by[m].form or "").lower() for m in kids.get(k, []) if (by[m].deprel or "") == "case"}
    head = (by[k].lemma or by[k].form or "").lower()
    if preps & {"until", "till"} or head in SLOT_TIME:
        return "time"
    if head in SLOT_PLACE:
        return "place"
    if head in SLOT_MANNER:
        return "manner"
    if head in SLOT_EXTENT:
        return "extent"
    return None


def _ancestors(j, by):
    out = []
    while j in by and j not in out:          # a cycle in a repaired parse must not hang the run
        out.append(j)
        j = int(by[j].head) if by[j].head else 0
    return out


def _inside_subject_or_fronted_object(h, by):
    """Inside a subject still waiting for its verb, or a fronted object before its verb (seam.md: "inside
    a subject BEFORE ITS VERB"). A postposed subject ("there being near the water a thicket …, where he
    did hide …", Mosiah 18:5) waits for nothing (atu-nlp-wiki on a75ab27)."""
    for j in _ancestors(h, by):
        rel = (by[j].deprel or "").split(":")[0]
        if rel in ("nsubj", "csubj") and by[j].head and int(by[j].head) > j:
            return True
        if rel == "obj" and by[j].head and int(by[j].head) > j:
            return True
    return False


def extra_seams(x, k, by, kids, span):
    """Seam types the probe does not generate, at the phrase headed by token k (framework §2 step 1,
    m100, 85969a3; wiki w52, w53).
    S-h: before an adjunct phrase on its clause's predicate, after the predicate and all it requires
      (required = PREP_VERBS' first phrase), when the phrase has a dependent of its own (nmod, acl,
      nummod, compound; an adjective only if ADJ_COUNTS) - "being baptized in the name of the Lord,
      / as a witness before him" (Mosiah 18:10: the seam's typing only - Stan withdrew his break there, w152 (a), and
      the line joins under SEAM_W130). Not a bare phrase, not a phrase on a noun, not
      inside a subject or a fronted object whose verb is to come, not an absolute's predicate.
    S-c (w53): an even-phrase adding to a slot already filled - same closed slot (time, place,
      manner, extent; until/till = time) filled by an earlier phrase in its clause or a clause it
      sits in ("at all times …, / even until death", Mosiah 18:9). Never between yea and even; not
      inside a subject. A slot that cannot be placed opens nothing (v3/v4)."""
    rel = (x.deprel or "").split(":")[0]
    if rel != "obl" or not x.head or int(x.head) not in by:
        return []
    h = int(x.head); hv = by[h]
    if k < h or span[k][0] <= h:
        return []
    out = []
    lo = span[k][0]
    while lo in by and by[lo].upos == "PUNCT" and lo < span[k][1]:
        lo += 1                         # a comma the parse hangs on the phrase is not its first word (18:9)
    first = by.get(lo)
    fw = (first.form or "").lower() if first is not None else ""
    if fw == "even":
        prev = max((j for j in by if j < lo and by[j].upos != "PUNCT"), default=None)
        sl = slot_of(k, by, kids)
        if sl and not (prev and (by[prev].form or "").lower() == "yea") and not _inside_subject_or_fronted_object(h, by):
            filled = any((by[c].deprel or "").split(":")[0] == "obl" and c != k and span[c][1] < span[k][0]
                         and slot_of(c, by, kids) == sl for a in _ancestors(h, by) for c in kids.get(a, []))
            if filled:
                out.append("S-c")
        # SEAM_EVEN_SLOT: the same-role filler on the same predicate (Alma 16:2's "into … / even into", whose "borders"
        # the lemma lookup above never places)
        if EVEN_SLOT and not out and not (prev and (by[prev].form or "").lower() == "yea") \
                and not _inside_subject_or_fronted_object(h, by):
            c_ = even_same_role(k, h, by, kids, span)
            if c_ is not None:
                out.append("S-c")
                EVEN_SLOT_LOG.add((CURRENT_VERSE or "", by[k].form or "", by[c_].form or ""))
        # SEAM_W147 (w147 (a)): a range's second half opens no S-c, whatever filled it above; a direction particle fills
        # a goal or place phrase's slot (S-c); an extent / result phrase after a particle goes to review (no S-c)
        if W147 and not (prev and (by[prev].form or "").lower() == "yea") and not _inside_subject_or_fronted_object(h, by):
            ph_ = " ".join(by[j].form or "" for j in range(span[k][0], span[k][1] + 1) if j in by)[:60]
            if w147_range(k, by, kids, span):
                if out:
                    W147_LOG.add((CURRENT_VERSE or "", "range: its second half opens no S-c", ph_))
                out = [t_ for t_ in out if t_ != "S-c"]
            elif not out and w147_shape(k, by, kids, span) == "particle":
                if (CURRENT_VERSE, (by[k].form or "").lower()) in W147_EXTENT_REVIEW:
                    W147_LOG.add((CURRENT_VERSE or "", "review: extent / result after a particle (ruled, m41)", ph_))
                elif w147_particle_fills(k, by, kids, span):
                    out.append("S-c")
                    W147_LOG.add((CURRENT_VERSE or "", "particle fills the slot: S-c", ph_))
                else:
                    W147_LOG.add((CURRENT_VERSE or "", "no S-c: after a particle, not a goal / place phrase it fills", ph_))
        return out
    is_pred = lambda j: by[j].upos == "VERB" or any((by[c].deprel or "").split(":")[0] == "cop" for c in kids.get(j, []))
    predicate = is_pred(h)
    # SEAM_ELLIPSIS (Alma 46:40's drift hold): an elliptical conjunct stands in for its elided predicate - "--but not
    # so much so with fevers, / because of the excellent qualities" - so an adjunct on the remnant's head is on a
    # predicate when the conjunct it coordinates with is one (UD's promotion: the remnant heads the clause)
    if not predicate and ELLIPSIS and (hv.deprel or "").split(":")[0] == "conj" and hv.head and int(hv.head) in by \
            and is_pred(int(hv.head)) and hv.upos not in ("NOUN", "PROPN", "PRON"):
        predicate = True
        ELLIPSIS_LOG.add((CURRENT_VERSE, hv.form, x.form))
    # SEAM_L39 (framework l.39, group C verdict item 2): a possessive does not count, and an attributive adjective does
    # not count "until m84's redraft settles the count" - S-h's own switch, apart from m84's frozen ADJ_COUNTS
    l39 = L39 and CURRENT_VERSE not in L39_HELD
    kinds = SH_OWN + (("amod",) if ADJ_COUNTS and not l39 else ())
    counts = lambda c: (by[c].deprel or "").split(":")[0] in kinds and not (l39 and (by[c].deprel or "") == "nmod:poss")
    own = [c for c in kids.get(k, []) if counts(c)]
    # w55 (framework 08cfaef): a dependent anywhere inside the phrase counts, a coordinated member's
    # own included ("of their own free will and good desires towards God"); the coordination does not
    own += [d for c in kids.get(k, []) if (by[c].deprel or "").split(":")[0] == "conj"
            for d in kids.get(c, []) if counts(d)]
    if not (predicate and own) or _inside_subject_or_fronted_object(h, by):
        return out
    req = [c for c in kids.get(h, []) if (by[c].deprel or "").split(":")[0] in ("obj", "iobj", "xcomp", "ccomp")]
    if not all(span[c][1] < span[k][0] for c in req):
        return out
    if required_pp(h, by, kids) == k:
        SH_SUPPRESSED.add(" ".join(by[j].form for j in range(span[h][0], span[k][1] + 1) if j in by)[:120])
        return out
    # an ungoverned every/each + noun right before the phrase may be an absolute off the closed
    # distributive list: v3/v4, not opened
    p = max((j for j in by if j < span[k][0] and by[j].upos != "PUNCT"), default=None)
    if p is not None and by[p].upos in ("NOUN", "PRON") and (by[p].deprel or "").split(":")[0] not in ("obj", "iobj", "obl", "nmod")             and any((by[m].form or "").lower() in ("every", "each") for m in kids.get(p, []) + [p]):
        return out
    out.append("S-h")
    return out


CANDS = os.environ.get("SEAM_CANDS", "0") == "1"      # w75 group A: offer every seam the framework licenses
# measurement only: which parts of group A run (sent = across sentences, open = clause opener, restate = S-c restatement)
CANDS_PARTS = set(os.environ.get("SEAM_CANDS_PARTS", "sent,front,insomuch").split(","))
# SEAM_SA_DEFAULT (framework step 3, l.80; design 197edd3, approved by atu-method's §7.3 review 2026-12-03): at a
# licensed, guarded clause seam (S-a) the break is TAKEN unless a ratified join-default holds and its positive signs
# fall short - no weight, [ours] weight or counterforce joins there. Parts: over (lines past the band's span),
# under (lines at or under it, m87; cleared separately), sent (group A's cross-sentence candidates, l.79)
SA_DEFAULT = os.environ.get("SEAM_SA_DEFAULT", "0") == "1"
SA_PARTS = set(os.environ.get("SEAM_SA_PARTS", "over,sent").split(","))
SA_ON = lambda part: SA_DEFAULT and part in SA_PARTS
if SA_ON("sent") and not CANDS:
    CANDS, CANDS_PARTS = True, {"sent"}
SA_LOG = set()        # (verse, band, offset): an S-a break the default took that the threshold would have refused


def opener_seams(s):
    """w75 group A (2): a clause's seam is at its OWN opener - its first coordinator, subordinator or subject
    (with a subordinating adverb right before the subordinator: "insomuch that", "inasmuch as") - not where the
    parse's span begins. The parse often hangs the material before a clause on the clause's verb ("…in one body,
    and they did fear", 3 Ne 3:25: "in one body" hung on "fear"), so the span-start seam falls before that
    material and the clause's own edge is never offered. Returns [(token id, seam type)]: S-b for a conjunct, S-a
    otherwise. Only clauses (a verb, an auxiliary, or a head with its own copula); only openers after the
    clause's span start; the seams are offered, never forced - scoring and every bar still decide."""
    by, kids, span = sp._tree(s)
    out = []
    for h, t in by.items():
        if not (t.upos in ("VERB", "AUX") or any((by[k].deprel or "").split(":")[0] == "cop" for k in kids[h])):
            continue
        # the clause's own left edge: walk left from the verb over its dependents' subtrees while they belong to the
        # clause's core (subject, auxiliary, copula, subordinator, coordinator, adverb, discourse word, punctuation);
        # the first other phrase stops it ("…, and in one body, / and they did fear": "in one body" stops the walk,
        # so the edge is the second "and")
        core = ("nsubj", "expl", "aux", "cop", "mark", "cc", "advmod", "punct", "discourse")
        own_np = ("det", "amod", "nummod", "compound", "nmod:poss")     # a nominal predicate's own words
        left = sorted((k for k in kids[h] if k < h), reverse=True)
        o, any_core, seen = h, False, set()
        for k in left:
            d = by[k].deprel or ""
            if (d.split(":")[0] not in core and d not in own_np) or span[k][1] >= o:
                break
            role = d.split(":")[0]
            if role in ("nsubj", "cc", "mark") and role in seen:
                break                               # one subject, one coordinator, one subordinator per clause
            seen.add(role)
            if span[k][1] != o - 1 and any(j in by and by[j].upos != "PUNCT" for j in range(span[k][1] + 1, o)):
                break                                   # a word between belongs to something else
            o = span[k][0]
            any_core = any_core or (by[k].deprel or "").split(":")[0] in ("nsubj", "expl", "mark", "cc")
        # the edge must be the clause's own coordinator or subordinator: a walk that ends on the subject means the
        # material before it is the clause's own fronted adverbial, not stray material ("and in the morning he
        # arose" opens at "and"; that is the span start already) - measured: without this, 676 verses changed,
        # Skousen 324 toward / 494 away
        lead = o
        while lead in by and by[lead].upos == "PUNCT" and lead < h:
            lead += 1
        if not any_core or (by[lead].deprel or "").split(":")[0] not in ("cc", "mark") and                 (by[lead].form or "").lower() not in ("insomuch", "inasmuch"):
            continue
        while o in by and by[o].upos == "PUNCT" and o < h:
            o += 1
        # "insomuch that" / "inasmuch as" is one marker (BOFM-R27; as SEAM_INSOMUCH_MARK): the parse hangs the
        # adverb on the clause BEFORE (Alma 61:7, Hel 5:17), so the clause's opener reaches back over it
        if o - 1 in by and (by[o - 1].form or "").lower() in ("insomuch", "inasmuch") and \
                (by[o].form or "").lower() in ("that", "as"):
            o -= 1
            if "insomuch" in CANDS_PARTS:      # its own part (atu-method: the reach-back passed; the general opener is held)
                out.append((o, "S-a"))
            continue
        if o > span[h][0] and o > min(by) and "open" in CANDS_PARTS:
            out.append((o, "S-b" if (t.deprel or "").split(":")[0] == "conj"
                        and not (CONJ_CLAUSE and sp.clause_conjunct(h, by, kids)) else "S-a"))   # F1 (w83), the shared test
    # (2b) S-d after a fronted adverbial CLAUSE inside any clause, not only the sentence root (seam_probe's S-d is
    # root-only): "if ye will nourish the word …, / it shall take root" (Alma 32:41, a conjunct clause)
    if "front" in CANDS_PARTS:
        for h, t in by.items():
            if not (t.upos in ("VERB", "AUX") or any((by[k].deprel or "").split(":")[0] == "cop" for k in kids[h])):
                continue
            if (t.deprel or "") == "root":
                continue                                    # seam_probe already has it
            for k in kids[h]:
                if (by[k].deprel or "").split(":")[0] == "advcl" and span[k][1] < h and span[k][0] > span[h][0] - 1:
                    j = span[k][1] + 1
                    while j in by and by[j].upos == "PUNCT" and j < h:
                        j += 1
                    if j < h:
                        out.append((j, "S-d"))
        # (3) a prepositional phrase restating the one just before it with the same preposition ("between the
        # righteous and the wicked, / between him that serveth God", 3 Ne 24:18; Quirk §17.80 (c) p.1312) - S-c
    for k, t in by.items():
        if (t.deprel or "").split(":")[0] not in ("obl", "nmod"):
            continue
        cs = [c for c in kids[k] if (by[c].deprel or "") == "case"]
        lo_w = next((j for j in range(span[k][0], span[k][1] + 1) if j in by and by[j].upos != "PUNCT"), None)
        if not cs or lo_w != min(cs):               # the phrase opens on its preposition (a comma before it aside)
            continue
        prep = (by[min(cs)].form or "").lower()
        if prep == "of":
            continue                                # "of" chains are possession / partition, not restatement
        # the phrase it restates: the head of the nearest earlier same preposition, which is either k's own head
        # (the restatement hangs on it) or k's sister (both on one head), with no verb between them
        c0 = max((c for c in by if c < lo_w and (by[c].deprel or "") == "case"
                  and (by[c].form or "").lower() == prep), default=None)
        if c0 is None or not by[c0].head or int(by[c0].head) not in by:
            continue
        prev = int(by[c0].head)
        if any(by[j].upos == "VERB" for j in range(c0, lo_w) if j in by):
            continue
        # Quirk §17.80 (c): repetition and expansion - the restated phrase is a coordinated pair or series
        # ("between the righteous and the wicked, / between him that serveth God and him that serveth him not");
        # measured: without this, 406 verses changed, Skousen 97 toward / 431 away
        paired = any((by[c].deprel or "").split(":")[0] == "conj" and not (CONJ_CLAUSE and sp.clause_conjunct(c, by, kids))
                     for c in kids.get(prev, []))
        if paired and (int(t.head or 0) == prev or (by[prev].head and int(t.head or 0) == int(by[prev].head))):
            if "restate" in CANDS_PARTS:
                out.append((lo_w, "S-c"))
    return out




class Verse:
    """The published lines of one verse with every token placed at its alnum offset."""

    def __init__(self, lines, sents):
        self.lines, self.sents = lines, sents
        global CURRENT_SENTS
        CURRENT_SENTS = sents
        A = al(" ".join(lines))
        self.off, pos = {}, 0
        for s in sents:
            for t in s:
                f = al(t.form or "")
                if f:
                    j = A.find(f, pos)
                    if j >= 0:
                        self.off[id(t)] = j; pos = j + len(f)
        self.cands = []                 # (offset, types, sentence, token id)
        for s in sents:
            repair_frame_time(s)
            repair_save_clause(s)
            if WO_CLAUSE:
                repair_wo_clause(s)
            if WHERE_REL:
                repair_where_rel(s)
            if EXCEPT_BUT:
                repair_except_but(s)
            if LEAD_ON:
                repair_lead_on(s)
            repair_lemmas(s)        # m101 rev 3: irregular pasts the parse lemmatized as themselves
            if LEMMA_FIX:
                repair_malformed_lemmas(s)
            if VCONJ:
                repair_verb_conj(s)
            ss, by = sp.seams(s)
            _b, _k, _sp = sp._tree(s)
            for k, x in _b.items():
                for ty in extra_seams(x, k, _b, _k, _sp):
                    lo = _sp[k][0]
                    while lo in _b and _b[lo].upos == "PUNCT" and lo < max(_b):
                        lo += 1
                    if lo in _b and lo > min(_b):
                        ss.setdefault(lo, set()).add(ty)
            # SEAM_M119 R2: the reason clause's seam falls at its subordinator. When the parse hangs a vocative or an
            # inverted copula + subject on the clause ("We thank thee, O God, / for we are", Alma 31:28), the clause's
            # own seam opens before them; one is added at the subordinator itself
            if M119:
                for k, x in _b.items():
                    if (x.form or "").lower() in ("for", "because") and x.upos in ("SCONJ", "CCONJ") \
                            and (x.deprel or "").split(":")[0] in ("mark", "cc") and x.head and int(x.head) in _b \
                            and int(x.head) > k and _sp[int(x.head)][0] < k \
                            and all(_b[j].upos == "PUNCT" or (_b[j].deprel or "").split(":")[0] in (
                                "discourse", "vocative", "dislocated", "cop", "reparandum", "nsubj", "expl")
                                    or _b[j].upos == "INTJ"
                                    for j in range(_sp[int(x.head)][0], k) if j in _b):
                        # only address or inversion stands between the clause's start and its subordinator - never
                        # "and this / because" (Mosiah 25:13, R4: the break is before "and this")
                        ss.setdefault(k, set()).add("S-a")
            # SEAM_G4_ANAC: a topic resumed by a second subject of the same verb ("Ammon, being filled with the Spirit of God,
            # / therefore he perceived", Alma 18:16) - the seam before the resumption is S-f
            if G4_ANAC:
                for v_ in _b:
                    j = _anacoluthon(v_, _b, _k, _sp)
                    if j is not None:
                        ss.setdefault(j, set()).add("S-f")
            # SEAM_W105 (atu-method 2026-12-04): the resumption after a fronted w54 frame + nonrestrictive aside "stays licensed
            # and is weighed" - so it must exist: an S-f seam at the main clause's subject ("in this same year, yea, the thirtieth
            # year, / they did destroy", 3 Ne 7:1; "in the commencement of this, the thirtieth year, / they were", 3 Ne 6:17)
            if W105:
                for c_ in _b:
                    subj_ = [x for x in _k.get(c_, []) if (_b[x].deprel or "").split(":")[0] in ("nsubj", "expl")]
                    if not subj_:
                        continue
                    s0 = min(j for j in _sub_ids(subj_[0], _k) if j in _b and _b[j].upos != "PUNCT")
                    for F_ in _k.get(c_, []):
                        if (_b[F_].deprel or "").split(":")[0] in ("obl", "advmod") and _sp[F_][1] < s0 \
                                and _w54_slot(F_, _b, _k, _sp) and w105_aside(F_, s0, _b, _k, _sp):
                            ss.setdefault(s0, set()).add("S-f")
                            W105_LOG.add((CURRENT_VERSE, "seam", s0))
                            break
            # SEAM_W96: a reviewed-nonrestrictive that-clause after its main verb is a clause seam (S-a)
            if W96:
                for k_ in _b:
                    w96_ = w96_clause(k_, _b, _k)
                    if w96_:
                        lo_ = _sp[k_][0]
                        while lo_ in _b and _b[lo_].upos == "PUNCT":
                            lo_ += 1
                        if w96_ == "after":
                            ss.setdefault(lo_, set()).add("S-a")
                        else:
                            # fronted ("And now for this cause, / that ye may not be destroyed, / the Lord has sent", Alma
                            # 9:25): no clause default - the noun | that seam keeps the below-the-clause activation (S-c)
                            ss[lo_] = (ss.get(lo_, set()) - {"S-a"}) or {"S-c"}
            # SEAM_CONJ_PART (framework l.26): a supplementive participle the parse hangs as a conjunct takes S-a, not S-b
            if CONJ_PART:
                for k_ in _b:
                    lo_ = conj_part_unit(k_, _b, _k, _sp)
                    if lo_ is not None and lo_ > min(_b):
                        ss[lo_] = (ss.get(lo_, set()) - {"S-b"}) | {"S-a"}
            # an aside inside a subject is closed where it opens: its far edge, before the subject's
            # verb, is a resumption seam (S-f) - "the king, / having discovered a movement among the
            # people, / sent his servants" (Mosiah 18:32)
            _by, kids, span = sp._tree(s)
            for t in s:
                tid = int(t.id)
                if (t.deprel or "").split(":")[0] in ("acl", "appos") and t.head and int(t.head) in by:
                    subj = by[int(t.head)]
                    # m105 (Stan 2026-12-03, (a)): with S-g retired this is the only break after a subject,
                    # and only after a NONRESTRICTIVE aside - an apposition, a relative or participle on a
                    # name ("that Alma, who had fled from the servants of king Noah, / repented", 18:1;
                    # Quirk §17.5-17.6), or one both a70 readers judged describing. A defining relative
                    # is part of the subject ("the priests whom he had ordained / should labor", 18:24)
                    # w47 (ii): a perfective participle on a definite head describes ("the king, / having
                    # discovered a movement among the people, / sent", 18:32)
                    perfective_def = any((by[c].form or "").lower() == "having" and (by[c].deprel or "").startswith("aux")
                                         for c in kids[tid]) and (subj.upos == "PROPN" or any(
                        (by[c].form or "").lower() in ("the", "this", "that", "these", "those")
                        or (by[c].deprel or "") == "nmod:poss" for c in kids[int(subj.id)]))
                    if not SG and (t.deprel or "").split(":")[0] == "acl" and not (
                            _named(subj, by, kids, tid) or clause_key(by, kids, tid) in DESCRIBED or perfective_def):
                        continue
                    # m105's aside must carry content of its own (the relative of 18:1; a20 / a63's "X, even X"):
                    # a bare name in apposition ("I, Nephi,") is not one, and the subject does not end a line on
                    # it (1 Ne 16:1, Stan 2026-12-03; atu-nlp-wiki). Measured behind SEAM_M105_BARE.
                    if M105_BARE and (t.deprel or "") == "appos" and not any(
                            _by[c].upos != "PUNCT" for c in kids.get(tid, [])):
                        continue
                    if (subj.deprel or "").startswith("nsubj") and subj.head and int(subj.head) > span[tid][1]:
                        j = min((k for k in by if k > span[tid][1] and by[k].upos != "PUNCT"), default=None)
                        if j is not None and j == int(subj.head) and j not in ss:
                            ss[j] = {"S-f"}
            if CANDS:
                for i, ty in opener_seams(s):
                    ss.setdefault(i, {ty})
            # SEAM_COMPOUND_SUB repair (atu-method's verdict, 14b1dff): when the break after the first half is barred,
            # the clause seam is BEFORE the first half - the compound subordinator heads its clause wherever the parse
            # hangs it ("And he did minister unto them, / insomuch that his whole household", Alma 22:23; framework
            # l.25's "inasmuch as ye shall keep my commandments, / ye shall prosper", 1 Ne 2:20). Activation decides
            if COMPOUND_SUB:
                words_ = [t for t in s if t.upos != "PUNCT" and str(t.id).isdigit()]
                for a_, b_ in zip(words_, words_[1:]):
                    if (a_.form or "").lower() in COMPOUND_FIRST and (b_.form or "").lower() in ("as", "that"):
                        ss.setdefault(int(a_.id), set()).add("S-a")
            # SEAM_W157 (a): the seam before a restating corrective not-phrase is S-c (FW-SEAM-SC, w157 (b))
            if W157:
                for k_ in w157_sites(_b, _k):
                    if k_ > min(_b):
                        ss[k_] = {"S-c"}
            for i, tys in ss.items():
                if id(by[i]) in self.off and not sp.vetoed(by, i):
                    self.cands.append((self.off[id(by[i])], tys, s, i))
        if CANDS and "sent" in CANDS_PARTS:
            # w75 group A (1): the boundary between two parsed sentences of one verse is a clause seam. The parser
            # splits sentences at . ? ! (and some ;), and candidates were built inside each sentence only - so
            # sentence punctuation decided which clause boundaries existed, against the zero-force rule
            have = {o for o, *_ in self.cands}
            for s in sents[1:]:
                t0 = next((t for t in s if t.upos != "PUNCT" and str(t.id).isdigit()), None)
                if t0 is not None and id(t0) in self.off and self.off[id(t0)] not in have:
                    self.cands.append((self.off[id(t0)], {"S-a"}, s, int(t0.id)))

    def toks(self, a, b):
        return [t for s in self.sents for t in s if id(t) in self.off and a <= self.off[id(t)] < b]


def _unit_head(s, i):
    """The head of the largest phrase that begins at token i - begins at its first WORD: a comma the
    parse hangs on a conjunct ("…the dead, and the redemption") is not where the phrase starts."""
    by, kids, span = sp._tree(s)
    memo = {}

    def first_word(k, seen=()):
        if k not in memo:
            ids = [k] if by[k].upos != "PUNCT" else []
            for c in kids[k]:
                if c not in seen:
                    f = first_word(c, seen + (k,))
                    if f is not None:
                        ids.append(f)
            memo[k] = min(ids) if ids else None
        return memo[k]
    heads = [k for k in by if first_word(k) == i]
    h = min(heads, key=lambda k: span[k][0] - span[k][1]) if heads else i
    # when only a function word begins here (the parse hangs a second "that" on a verb that already
    # has one: Mosiah 2:21), it stands for the word it introduces
    while (by[h].deprel or "").split(":")[0] in ("mark", "cc", "case", "det", "advmod", "discourse", "aux", "cop") \
            and by[h].head and int(by[h].head) in by and int(by[h].head) > h:
        h = int(by[h].head)
    return h, by, kids, span


# Words that only ever introduce what follows them, whatever the parse calls them (tags are not
# reliable on these in EModE): a line ending on one leaves its slot open. Not "that", "so", "such"
# or "not": each can end a clause ("he did that", "and it was so", "they understood me not").
# Words that require what follows them, whatever the parse calls them (tags are unreliable on
# these in EModE): a line ending on one cuts a head from its requirement - grammar. Not "that",
# "so", "such" or "not": each can end a clause ("he did that", "and it was so").
SUBORDINATING_END = {"save", "except", "than", "whether", "if", "unless", "lest", "because"}
# Stranded coordinators and focusing words: barred by ruling (seam.md veto list), not by grammar
STRANDED_END = {"either", "neither", "both", "nor", "or", "but", "even", "also"}   # "also": atu-method m91 rev 2
DEGREE = {"as", "so", "such", "too", "more", "less", "better", "rather"}
# Quirk §9.58: the absolute (universal / negative) heads an exception attaches to - a closed class
DISTRIBUTIVE = ("every one", "each one", "every man", "every person")
FINITE_BE_HAVE = {"is", "was", "were", "be", "are", "hath", "had", "has", "have", "did", "doth", "do", "shall", "should", "will", "would"}
ABSOLUTE = {"nothing", "none", "no", "all", "any", "every", "naught", "nought", "nobody", "anything",
            "everything", "anybody", "everybody", "everyone", "whatsoever"}


def _named(gov, by, kids, i):
    """The noun is a name, or is given a name in its own phrase ("a place which was called Mormon"),
    with no demonstrative pointing ahead to what follows ("that God / who", "those / whom") - only
    then can a relative or participle after it do nothing but describe (m45 (ii); a name takes a nonrestrictive
    relative, Quirk §17.5 p.1241 - Hoek-2018 p.373 speaks of nonrestrictive relatives only, w75)
    [ours]. A name further inside the phrase does not identify the head: "the power of God / which
    is in us" still says which power (blind grammar audit, round 2, 2026-12-02)."""
    if any((by[k].form or "").lower() in ("that", "those", "such", "same", "this", "these") for k in kids[int(gov.id)]) \
            or (gov.form or "").lower() in ("those", "that", "these", "such"):
        return False
    if gov.upos == "PROPN":
        # a name inside an "of" phrase ("the power of God / which is in us"): the relative may belong
        # to the head noun instead - the parse cannot tell which, so it is not a describing case
        return (gov.deprel or "").split(":")[0] not in ("nmod", "obl")
    for k in kids[int(gov.id)]:
        if k < i and "relcl" in (by[k].deprel or "") and (by[k].lemma or "").lower() in ("call", "name") \
                and any(by[c].upos == "PROPN" for c in kids[k]):
            return True
    return False


from irregular_pasts import repair_lemmas  # noqa: E402
CLAUSAL_COMP = ("ccomp", "parataxis", "xcomp", "csubj")
MODAL_DO = {"will", "shall", "may", "might", "can", "could", "would", "should", "must", "do", "wilt", "shalt",
            "mayest", "mightest", "canst", "couldst", "wouldst", "shouldst"}
AUX_LEMMAS = MODAL_DO | {"have", "be"}
# m101 (framework §2 step 3, f0ac7f9): ONE closed table, every form -> its personal pronoun
PRON_NORM = {"i": "i", "me": "i", "my": "i", "mine": "i", "myself": "i",
             "we": "we", "us": "we", "our": "we", "ours": "we", "ourselves": "we",
             "thou": "thou", "thee": "thou", "thy": "thou", "thine": "thou", "thyself": "thou",
             "you": "you", "ye": "you", "your": "you", "yours": "you", "yourself": "you", "yourselves": "you",
             "he": "he", "him": "he", "his": "he", "himself": "he", "she": "she", "her": "she", "hers": "she",
             "herself": "she", "it": "it", "its": "it", "itself": "it", "they": "they", "them": "they",
             "their": "they", "theirs": "they", "themselves": "they"}
PRON_NUM = {"he": "s", "she": "s", "it": "s", "they": "p"}      # third person only agrees with a noun
OWN_DEP = ("obj", "iobj", "obl", "xcomp", "ccomp", "advcl", "advmod")


# reflexives are not tested: they bind to their own clause's subject ("and to make themselves merry")
BC_THIRD = {"he", "him", "his", "she", "her", "hers", "they", "them", "their", "theirs"}
BC_QUANT = {"many", "all", "none", "few", "some", "any", "whosoever", "whoso", "whoever", "both", "each"}
BC_NOMINAL = ("nsubj", "obj", "iobj", "obl", "nmod", "appos", "conj", "root", "vocative", "dislocated")
FIRST_SECOND = {"i", "me", "we", "us", "ye", "you", "thou", "thee"}


def _bc_nominal(x):
    return x.upos in ("NOUN", "PROPN") or (x.form or "").lower() in BC_QUANT or (
        x.upos in ("PRON", "ADJ", "NUM", "DET") and (x.deprel or "").split(":")[0] in BC_NOMINAL)


SECOND_PERSON = {"thee", "thou", "you", "ye"}


def _addressed(x, v):
    """An addressed noun is never a third-person pronoun's referent (atu-method on 560101a): a word in
    a vocative phrase ("O house of Israel"), or in apposition to thee / thou / you / ye."""
    s = next((s for s in v.sents if any(t is x for t in s)), None)
    if s is None:
        return False
    by = {int(t.id): t for t in s if str(t.id).isdigit()}
    j, seen = int(x.id), 0
    while j in by and seen < 40:
        t = by[j]; rel = (t.deprel or "").split(":")[0]
        if rel == "vocative":
            return True
        if rel == "appos" and t.head and int(t.head) in by and (by[int(t.head)].form or "").lower() in SECOND_PERSON:
            return True
        if t.upos in ("VERB", "AUX") or rel in ("root", "nsubj", "obj", "obl", "iobj"):
            return False
        j = int(t.head) if t.head else 0; seen += 1
    return False


def bc_fails(v, a, o, b):
    """m90 backward containment (framework §2 step 2 (b), [ours], reach 1): the new second line [o, b)
    has a third-person pronoun with no possible antecedent before it on its own line or on the line
    just before [a, o) - a noun, proper noun, or word in a nominal function (many, none), or a
    pronoun of the same person (chain-continuity). "it" is not tested (mostly non-referential here:
    as it were, save it were); a pronoun heading a relative ("they that …") introduces itself.
    2 Ne 7:4 "When ye are weary / he waketh morning by morning" fails."""
    L1, L2 = v.toks(a, o), v.toks(o, b)
    seen = any(_bc_nominal(x) and (x.form or "").lower() not in FIRST_SECOND and not _addressed(x, v) for x in L1)
    prons1 = {PRON_NORM.get((x.form or "").lower()) for x in L1 if x.upos == "PRON"}
    for k, x in enumerate(L2):
        f = (x.form or "").lower()
        if (x.upos in ("NOUN", "PROPN") or (_bc_nominal(x) and f not in BC_THIRD)) and not _addressed(x, v):
            seen = True
        if x.upos == "PRON" and f in BC_THIRD and (x.deprel or "") != "expl":
            nxt = (L2[k + 1].form or "").lower() if k + 1 < len(L2) else ""
            return not seen and PRON_NORM.get(f) not in prons1 and nxt not in ("that", "which", "who", "whom")
    return False


def pair_modal(t, tys, by, kids, clause_out=False):
    """m101 rev 2: the break between two verbs that are exactly a pair under ONE auxiliary token,
    neither bare, the second's object (or its possessor) a pronoun referring back to the first's
    object or oblique. Forms stand in for morphology the parse lacks: under a modal or do, both verbs
    are base forms (form == lemma); under have / be, past participles (form != lemma, not -ing)."""
    if CONJ_CLAUSE and sp.clause_conjunct(int(t.id), by, kids):
        return False                    # w83: a clause conjunct is no member of a pair under one auxiliary
    ti = int(t.id)
    if t.upos != "VERB" or not t.head or int(t.head) not in by:
        return False
    gv = by[int(t.head)]; gi = int(gv.id)
    rel_of = lambda k: (by[k].deprel or "").split(":")[0]
    tk, gk = kids.get(ti, []), kids.get(gi, [])
    if "S-a" in tys or any(rel_of(k) in ("nsubj", "mark") for k in tk):                       # (a)
        return False
    if (t.lemma or "").lower() in ("behold", "yea") or any(
            rel_of(k) == "ccomp" and any(rel_of(m) == "nsubj" for m in kids.get(k, [])) for k in tk):   # (b)
        return False
    if any(rel_of(k) in ("ccomp", "xcomp") or by[k].upos == "ADJ" for k in tk):              # rev 3: a predicate adjective too
        return False
    if (gv.deprel or "").startswith("conj") and not any(rel_of(k) == "nsubj" for k in gk):   # rev 3: middle member
        return False
    if gv.upos != "VERB":                                                                    # (f)
        return False
    if any(rel_of(k) == "aux" for k in tk) or ((t.lemma or "").lower() in AUX_LEMMAS
                                               and any(by[k].upos == "VERB" for k in tk)):   # (d)
        return False
    auxs = sorted(k for k in gk if rel_of(k) == "aux" and k < gi)
    if not auxs:
        return False
    al_ = (by[auxs[-1]].lemma or by[auxs[-1]].form or "").lower()                            # (c)
    base = lambda x: (x.form or "").lower() == (x.lemma or "").lower()
    part = lambda x: not base(x) and not (x.form or "").lower().endswith("ing")
    if al_ in MODAL_DO or (by[auxs[-1]].form or "").lower() in MODAL_DO:
        if not (base(t) and base(gv)):
            return False
    elif al_ in ("have", "be"):
        if not (part(t) and part(gv)):
            return False
    else:
        return False
    if any(rel_of(k) == "conj" for k in tk) or sum(1 for k in tk if rel_of(k) == "cc") != 1:  # (e)
        return False
    # F4: the pair's member count by w83 - a clause conjunct ("became", Mosiah 27:7) is no member
    # SEAM_W48_SERIES (B5): and whatever CONJ_CLAUSE says, a conjunct with its own subject (Mosiah 27:7 "and they became")
    if sum(1 for k in gk if rel_of(k) == "conj" and not (CONJ_CLAUSE and sp.clause_conjunct(k, by, kids))
           and not _series_clause(k, by, kids) and not (clause_out and _own_subject_raw(k, by, kids))) != 1 or (
            any(rel_of(k) == "cc" for k in gk) and not any(rel_of(k) == "nsubj" for k in gk)):
        return False
    g_own = [k for k in gk if gi < k < ti and rel_of(k) in OWN_DEP]                          # (g)
    t_own = [k for k in tk if k > ti and rel_of(k) in OWN_DEP]
    if not g_own or not t_own:
        return False
    tobj = [k for k in tk if rel_of(k) == "obj"]                                             # (h)
    cand = [k for k in tobj if by[k].upos == "PRON"] + [m for k in tobj for m in kids.get(k, [])
                                                         if (by[m].deprel or "") == "nmod:poss" and by[m].upos == "PRON"]
    refs = [k for k in g_own if rel_of(k) in ("obj", "obl")]
    # rev 3: the first object's possessor is a referent too ("lengthen out their days and increase
    # their seed", Hel 7:24); a pronoun repeating the first verb's SUBJECT pronoun is not a back-reference
    refs += [m for k in g_own if rel_of(k) == "obj" for m in kids.get(k, []) if (by[m].deprel or "") == "nmod:poss"]
    # SEAM_M107_SPLIT: a reflexive object is the subject's own referent, so a pronoun matching it maps to the subject and does
    # not count (the rule's 3 Ne 12:43 condition, read through the reflexive: "hell hath enlarged herself, and opened her
    # mouth", 2 Ne 15:14, where the subject is a noun the subject-pronoun test cannot see)
    if M107_SPLIT:
        refs = [k for k in refs if not (by[k].upos == "PRON" and (by[k].form or "").lower().endswith(("self", "selves")))]
    subj = [k for k in gk if rel_of(k) == "nsubj" and by[k].upos == "PRON"]
    if not subj and gv.head and int(gv.head) in by:
        subj = [k for k in kids.get(int(gv.head), []) if rel_of(k) == "nsubj" and by[k].upos == "PRON"]
    subj_norm = {PRON_NORM.get((by[k].form or "").lower(), (by[k].form or "").lower()) for k in subj}
    for c in cand:
        pn = PRON_NORM.get((by[c].form or "").lower())
        if pn is None or pn in subj_norm:
            continue
        for r in refs:
            rf = by[r]
            if rf.upos == "PRON" and PRON_NORM.get((rf.form or "").lower()) == pn:
                return True
            if rf.upos in ("NOUN", "PROPN"):
                num = "p" if ((rf.form or "").lower() != (rf.lemma or "").lower() and (rf.form or "").lower().endswith("s")) else "s"
                if PRON_NUM.get(pn) == num:
                    return True
    return False


def said_slot_filled(vh, w1, w2, by, kids):
    """A speech verb is no open frame when the slot for what is said is filled and no clausal
    complement follows it: "had spoken these words unto my brethren, / they were angry" (1 Ne 7:16).
    An addressee object with a content clause is still open: "commanded the people / that they should
    fall upon them" (Alma 44:17; Mosiah 19:9 is the same but parsed as a relative - a61) - atu-method on m99, 2026-12-02."""
    if by.get(int(vh.id)) is not vh:
        return False
    ks = kids.get(int(vh.id), [])
    filled = any((by[k].deprel or "").split(":")[0] == "obj" and by[k].upos in ("NOUN", "PROPN") for k in ks)
    clausal = any((by[k].deprel or "").split(":")[0] in CLAUSAL_COMP
                  or ((by[k].deprel or "").split(":")[0] == "advcl"
                      and any((by[m].form or "").lower() == "that" and (by[m].deprel or "") == "mark" for m in kids.get(k, [])))
                  for k in ks if k > int(vh.id))
    return filled and not clausal


A61_OVERLAY = Path(__file__).resolve().parents[2] / "data/text-files/v3-adjudication/a61-parse-overlay.json"
_A61 = None


def apply_a61(book, parsed):
    """a61 (aimed parse check): head / deprel corrections both line-blind readers agreed on, applied
    to the parse the SIMULATION reads (the live v0-cache waits for the shipping gates). Each entry:
    {"case": "mosiah 18:9", "sent": 0, "id": 52, "form": "death", "head": 27, "deprel": "obl"}."""
    global _A61
    if _A61 is None:
        _A61 = json.loads(A61_OVERLAY.read_text(encoding="utf-8"))["corrections"] if A61_OVERLAY.exists() else []
    n = 0
    for c in _A61:
        bk, cv = c["case"].split()
        if bk != book:
            continue
        cv = tuple(int(x) for x in cv.split(":"))
        sents = parsed.get(cv)
        if not sents or c["sent"] >= len(sents):
            continue
        tok = next((t for t in sents[c["sent"]] if int(t.id) == c["id"]), None)
        if tok is None or (tok.form or "") != c["form"]:
            raise AssertionError(f"a61 overlay does not match the parse at {c}")
        # the parse audit wins on a token it sets (atu-method's ruling on the fold, 2026-12-05): an a61 entry made on the
        # old tree steps aside there (Ether 1:43 'face': the audit's obl>be, not a61's obl>none) - audited_vs_a61.py lists them
        if (c["sent"], c["id"]) in {(r[0], r[1]) for r in (g._AUDITED or {}).get(book, {}).get(f"{cv[0]}:{cv[1]}", [])}:
            continue
        tok.head, tok.deprel = str(c["head"]), c["deprel"]; n += 1
    # m115 (a): a PROPOSED lever-2 overlay (same shape), read only when SEAM_L2_OVERLAY names it - for the
    # with / without line diff atu-method audits before anything enters v0-cache
    if os.environ.get("SEAM_L2_OVERLAY"):
        global _L2
        if _L2 is None:
            # one file, or several joined by the path separator and applied IN ORDER (atu-method 2026-12-05: the parse audit's
            # held re-collections are made on top of the deterministic repairs - their "old" is the value after the repair)
            _L2 = []
            for path_ in [x for x in os.environ["SEAM_L2_OVERLAY"].split(os.pathsep) if x.strip()]:
                doc_ = json.loads(Path(path_).read_text(encoding="utf-8"))
                # m115's proposal format ("corrections") or atu-method's collect.py output ("entries"; its "review" items are
                # held there and never applied, and its "failed" verses carry no entries)
                _L2 += doc_["corrections"] if "corrections" in doc_ else doc_["entries"]
        for c in _L2:
            bk, cv = c["case"].split()
            if bk != book:
                continue
            sents = parsed.get(tuple(int(x) for x in cv.split(":")))
            if not sents or c["sent"] >= len(sents):
                continue
            tok = next((t for t in sents[c["sent"]] if str(t.id).isdigit() and int(t.id) == c["id"]), None)
            if tok is None or (tok.form or "") != c["form"]:
                raise AssertionError(f"lever-2 overlay does not match the parse at {c}")
            # an audit entry states the value it corrects ("old"): where the live parse no longer carries it (the a61
            # overlay or an earlier fold already moved the token), the entry was made on another base - skipped and counted,
            # never applied blind
            old_ = c.get("old")
            if old_ and (str(old_.get("head")) != str(tok.head) or old_.get("deprel") != tok.deprel
                         or (old_.get("upos") and old_["upos"] != tok.upos)):
                L2_STALE.append(f"{c['case']} s{c['sent']} {c['id']} {c['form']}: parse {tok.head}/{tok.deprel}/{tok.upos}, "
                                f"entry's old {old_.get('head')}/{old_.get('deprel')}/{old_.get('upos')}")
                continue
            tok.head, tok.deprel = str(c["head"]), c["deprel"]; n += 1
            # atu-method's parse audit (2026-12-05) also corrects the word class: an entry may carry "upos"
            if c.get("upos"):
                tok.upos = c["upos"]
    return n


_L2 = None
L2_STALE = []      # overlay entries whose 'old' value the live parse no longer carries - skipped, reported


VCONJ = os.environ.get("SEAM_VCONJ", "0") == "1"
VCONJ_LOG = []


def repair_verb_conj(s):
    """m109 parse_repair class, tested on PPCHE gold before use (2-evidence/m109-ppche-stanza-measurement):
    a VERB conjunct that the parse hangs on a noun or pronoun is a conjunct of the nearest verb above that
    noun ("Iudge not according to the appearance, but iudge righteous iudgement", John 7:24 1611: the
    second "iudge" hung on "appearance"). On the gold it fixed 13 / broke 6 heads in the AV, 15 / 9 in
    Tyndale, 78 / 3 in Middle English. Behind SEAM_VCONJ (default off) until atu-method's audit."""
    by = {int(t.id): t for t in s if str(t.id).isdigit()}
    for t in s:
        if (t.deprel or "").split(":")[0] != "conj" or t.upos != "VERB" or not t.head:
            continue
        h = by.get(int(t.head))
        if h is None or h.upos not in ("NOUN", "PROPN", "PRON"):
            continue
        # the mis-tag guard (atu-method on 49a8cf1): a VERB tag alone is not enough - "to the poor, and the
        # needy, and the sick" (Alma 1:27) has "needy" tagged VERB. The conjunct must carry a verb's own
        # dependents
        vdeps = [k for k in s if k.head and str(k.head) == str(t.id)
                 and (k.deprel or "").split(":")[0] in ("obj", "obl", "aux", "nsubj", "xcomp", "ccomp", "advmod", "compound")]
        if not vdeps or any((k.deprel or "") == "det" and k.head and str(k.head) == str(t.id) for k in s):
            continue
        # a noun that heads its own clause (a copula or a subject on it) is a predicate: a conjunct on it is
        # a coordinated clause, rightly attached in UD ("their works are in the dark; and they say",
        # 2 Ne 27:27)
        if any(k.head and str(k.head) == str(h.id) and (k.deprel or "").split(":")[0] in ("cop", "nsubj", "expl")
               for k in s):
            continue
        j, n = int(h.head) if h.head else 0, 0
        while j and j in by and by[j].upos not in ("VERB", "AUX") and n < 10:
            j = int(by[j].head) if by[j].head else 0; n += 1
        if j and j in by and j < int(t.id):
            VCONJ_LOG.append(f"{t.form}: {h.form} -> {by[j].form}")
            t.head = str(j) if isinstance(t.head, str) else j


def repair_save_clause(s):
    """w50 as narrowed: "save it were repentance …" is a finite exception clause. The parse can hang
    "save it" on the noun before it ("nothing save it were", Mosiah 18:20), so the clause appears to
    open at "were"; re-attach "save" as its marker and the pronoun as its subject (simulation only;
    the live parse is a61's). 18:19's "save it were the things" is parsed so already."""
    by = {int(t.id): t for t in s if str(t.id).isdigit()}
    for j, t in by.items():
        if (t.form or "").lower() not in ("save", "except") or j + 2 not in by:
            continue
        pr, be = by[j + 1], by[j + 2]
        if pr.upos != "PRON" or (be.lemma or "").lower() != "be" or (be.deprel or "") not in ("cop", "aux") or not be.head:
            continue
        h = int(be.head)
        if h not in by or (t.head and int(t.head) == h):
            continue
        # never make a cycle: the clause head must not already sit under "save" or its pronoun
        # (2 Ne 2:8 hung the run when it did)
        anc, k = set(), h
        while k in by and k not in anc:
            anc.add(k); k = int(by[k].head) if by[k].head else 0
        if j in anc or (j + 1) in anc:
            continue
        t.head, t.deprel = str(h), "mark"
        pr.head, pr.deprel = str(h), "nsubj"


# SEAM_WHERE_REL (atu-method 2026-12-04, ledger WHERE_RELATIVE_MISPARSE; Stan's 1 Ne 5:8, "and given them power whereby
# they could accomplish …"): a relative adverb (whereby, wherein, wherewith, whereof, whereunto, whereon, whereupon, wherefrom,
# whereinto) right after a common noun opens a relative clause on that noun. The parse reads it as the mark of an adverbial
# clause on an earlier verb (2-evidence/where-relative-sweep-2026-12-04.md: 32 of 44 misread), so the seam before it looked
# like an ordinary clause seam. Re-attached as acl:relcl on the noun; then w47's cues decide (l.80 bars a defining one;
# open cases go to the a70 readers, published lines kept, m41). Not after a vocative (2 Ne 31:6 "my beloved brethren,
# wherein"), not in a question (3 Ne 12:13 "wherewith shall the earth be salted?")
WHERE_REL = os.environ.get("SEAM_WHERE_REL", "0") == "1"
WHERE_WORDS = ("whereby", "wherein", "wherewith", "whereof", "whereunto", "whereon", "whereupon", "wherefrom", "whereinto")
WHERE_REL_LOG = set()


# SEAM_EXCEPT_BUT (atu-method 2026-12-04, on w102's Mosiah 25:13 "conferred upon none but those who were descendants of
# Nephi"): after none / nothing / nobody / naught / no man / all, a "but" right after them means "except" - a preposition
# (UD case) with its noun phrase an nmod of the quantifier - not a coordinator. The parse made "those" a conjunct of "none",
# so the cut "none / but those" scored as a member seam and, past the bound, outscored R4's "/ and this because"
EXCEPT_BUT = os.environ.get("SEAM_EXCEPT_BUT", "0") == "1"
EXCEPT_HEADS = {"none", "nothing", "nobody", "naught", "nought", "all", "man", "one"}


def repair_except_but(s):
    """SEAM_EXCEPT_BUT: an exceptive 'but' becomes the case marker of its noun phrase, which hangs on the quantifier."""
    by = {int(t.id): t for t in s if str(t.id).isdigit()}
    for k, t in sorted(by.items()):
        if (t.form or "").lower() != "but" or (t.deprel or "") != "cc" or not t.head or int(t.head) not in by:
            continue
        x = by[int(t.head)]                              # the noun phrase after "but"
        if not (x.deprel or "").startswith("conj") or not x.head or int(x.head) not in by:
            continue
        q = by[int(x.head)]                              # the quantifier it was coordinated with
        ql = (q.form or "").lower()
        if ql not in EXCEPT_HEADS or int(q.id) != k - 1:
            continue                                     # right after the quantifier, nothing between
        if ql in ("man", "one") and not any((by[c].form or "").lower() == "no" for c in by if by[c].head and int(by[c].head) == int(q.id)):
            continue                                     # "no man / no one but", not any "man but"
        t.head, t.deprel = str(x.id), "case"
        t.upos = "ADP"
        x.deprel = "nmod"


# SEAM_LEAD_ON (atu-method 2026-12-04, Alma 4:11 "to lead those who were unbelievers on from one piece of iniquity to
# another"): an "on" the parse makes a preposition right before another preposition of the same noun is the verb's particle
# (lead on, go on, pass on) - compound:prt of the nearest verb before it; no seam then opens at "on"
LEAD_ON = os.environ.get("SEAM_LEAD_ON", "0") == "1"


def repair_lead_on(s):
    by = {int(x.id): x for x in s if str(x.id).isdigit()}
    for k, x in sorted(by.items()):
        if (x.form or "").lower() != "on" or (x.deprel or "") != "case" or k + 1 not in by:
            continue
        nx = by[k + 1]
        if (nx.deprel or "") != "case" or nx.upos != "ADP" or nx.head != x.head:
            continue
        v_ = max((j for j in by if j < k and by[j].upos == "VERB"), default=None)
        if v_ is None:
            continue
        x.head, x.deprel, x.upos = str(v_), "compound:prt", "ADP"


def repair_where_rel(s):
    """SEAM_WHERE_REL: hang a where-relative's clause on the common noun right before it (acl:relcl)."""
    by = {int(t.id): t for t in s if str(t.id).isdigit()}
    kids = {}
    for t in by.values():
        if t.head and int(t.head) in by:
            kids.setdefault(int(t.head), []).append(int(t.id))
    r_ = lambda k: (by[k].deprel or "").split(":")[0]
    for w, t in sorted(by.items()):
        if (t.form or "").lower() not in WHERE_WORDS or not t.head or int(t.head) not in by:
            continue
        prev = max((k for k in by if k < w and by[k].upos != "PUNCT"), default=None)
        if prev is None or by[prev].upos != "NOUN":
            continue                                    # a common noun right before it
        # the noun right before is a preposition's object ("nor name given under HEAVEN whereby", 2 Ne 31:21; "the night of
        # DARKNESS wherein", Alma 34:33): the relative's head is the nearest noun above that phrase - both a70 readers put
        # 2 Ne 31:21's on "name" (atu-method 2026-12-04)
        # Only where that phrase modifies a noun (nmod) or a participle on a noun (acl) - a phrase on the verb keeps its own
        # noun as the head ("stand fast in that liberty wherewith", Alma 61:21)
        if any(r_(c) == "case" for c in kids.get(prev, [])) and by[prev].head and int(by[prev].head) in by:
            h_ = int(by[prev].head)
            if r_(prev) == "nmod" and by[h_].upos == "NOUN":
                prev = h_
            elif r_(prev) == "obl" and r_(h_) in ("acl", "amod") and by[h_].head and int(by[h_].head) in by \
                    and by[int(by[h_].head)].upos == "NOUN":
                prev = int(by[h_].head)
        anc, k = set(), prev
        while k in by and k not in anc:
            anc.add(k); k = int(by[k].head) if by[k].head else 0
        if any(r_(a_) == "vocative" for a_ in anc):
            continue                                    # after a form of address (2 Ne 31:6)
        cl = int(t.head)                                # the clause the where-word opens
        # _in_sub(by, j, k): k is j or an ancestor of j
        if cl == prev or _in_sub(by, prev, cl) or int(by[cl].head or 0) == prev:
            continue                                    # already on the noun, or the noun sits inside the clause (a cycle)
        sub_ = {j for j in by if _in_sub(by, j, cl)}
        last = max(sub_)
        subj = [c for c in kids.get(cl, []) if r_(c) in ("nsubj", "expl")]
        aux_first = any(r_(c) in ("aux", "cop") and subj and c < min(subj) and c > w for c in kids.get(cl, []))
        if aux_first and any((by[j].form or "") == "?" for j in by if j > last - 1 and j <= last + 1):
            continue                                    # a question (3 Ne 12:13)
        by[cl].head, by[cl].deprel = str(prev), "acl:relcl"
        if r_(w) == "mark":
            t.deprel = "advmod"                         # the relative adverb inside its clause
        WHERE_REL_LOG.add((CURRENT_VERSE, (by[prev].form or "") + " " + (t.form or "")))


# SEAM_WO_CLAUSE (atu-method's ruling 2026-12-04 on the SA batch's 2 Ne 25:14 check; an application of CONJ_CLAUSE (6)
# and framework footnote 5's understood copula): "wo unto X" is a verbless clause, not a noun phrase
WO_CLAUSE = os.environ.get("SEAM_WO_CLAUSE", "0") == "1"


def repair_wo_clause(s):
    """"wo unto X" (the noun "wo" with an unto-phrase of its own) is a verbless clause with an understood "be": "wo" is
    its subject and the unto-phrase its predicate. Re-shape it as UD's verbless clause - the unto-phrase's nominal heads
    it, "wo" is its nsubj, and the subordinator / coordinator hung on "wo" moves to the head (a "for" tagged as a
    preposition becomes the mark). Simulation only; the live parse is a61's. The parse read 2 Ne 25:14 "; for wo unto
    them that fight against God" as a PP on "destroyed", so the reason clause was typed S-h."""
    by = {int(t.id): t for t in s if str(t.id).isdigit()}
    kids = {}
    for t in by.values():
        if t.head and int(t.head) in by:
            kids.setdefault(int(t.head), []).append(int(t.id))
    for w, t in sorted(by.items()):
        if (t.form or "").lower() != "wo" or t.upos not in ("NOUN", "INTJ", "PROPN"):
            continue
        pr = next((c for c in kids.get(w, []) if c > w and (by[c].deprel or "").split(":")[0] in ("nmod", "obl")
                   and any((by[m].form or "").lower() == "unto" and (by[m].deprel or "") == "case" for m in kids.get(c, []))), None)
        if pr is None:
            continue
        old_h, old_rel = t.head, (t.deprel or "")
        if old_h and int(old_h) in by and _in_sub(by, int(old_h), pr):
            continue                                    # never make a cycle
        rel0 = old_rel.split(":")[0]
        new_rel = old_rel if rel0 in ("root", "conj", "parataxis", "advcl", "ccomp", "acl") else "advcl"
        by[pr].head, by[pr].deprel = old_h, new_rel
        t.head, t.deprel = str(pr), "nsubj"
        # the unto-phrase keeps its own dependents (the ruling): a relative word right after its nominal belongs to it,
        # though the parse hung the relative clause further on ("wo unto them that fight against God", 2 Ne 25:14:
        # "that fight" read as a noun phrase on "destroyed") - the relative's head joins the nominal as acl:relcl
        rw = by.get(pr + 1)
        if rw is not None and (rw.form or "").lower() in ("that", "who", "whom", "which", "whoso", "whosoever") \
                and rw.head and int(rw.head) in by and int(rw.head) > pr + 1 and not _in_sub(by, int(rw.head), pr):
            rh = by[int(rw.head)]
            if not (rh.head and int(rh.head) in by and _in_sub(by, int(rh.head), pr)):     # hung outside the phrase
                rh.head, rh.deprel = str(pr), "acl:relcl"
                if (rw.deprel or "").split(":")[0] == "det":
                    rw.deprel = "nsubj"
        for c in kids.get(w, []):
            x = by[c]
            r_ = (x.deprel or "").split(":")[0]
            if c < w and r_ in ("case", "mark") and (x.form or "").lower() in ("for", "because"):
                x.head, x.deprel = str(pr), "mark"
            elif c < w and r_ == "cc":
                x.head = str(pr)


def repair_frame_time(s):
    """w54 (atu-nlp-wiki cda1397): in "it came to pass + a fronted time frame + clause" the parse hangs
    the frame on "came to pass", the frame-marker; the frame belongs to the clause it opens ("And it
    came to pass after many days there were a goodly number gathered", Mosiah 18:7). Re-attach it, in
    this simulation only (the live parse is a61's matter)."""
    by = {int(t.id): t for t in s if str(t.id).isdigit()}
    for t in s:
        if (t.lemma or "").lower() != "pass" or (t.deprel or "") != "xcomp" or not t.head or int(t.head) not in by:
            continue
        came = by[int(t.head)]
        if (came.lemma or "").lower() != "come":
            continue
        for k, x in sorted(by.items()):
            if k > int(t.id) and x.head and int(x.head) == int(t.id) and (x.deprel or "").split(":")[0] == "obl":
                end = max(j for j in by if _in_sub(by, j, k))
                cl = [j for j, y in by.items() if j > end and y.head and int(y.head) == int(came.id)
                      and (y.deprel or "").split(":")[0] in ("advcl", "ccomp", "parataxis")]
                if cl:
                    x.head = str(min(cl))


def _in_sub(by, j, k):
    seen = 0
    while j in by and seen < 60:
        if j == k:
            return True
        j = int(by[j].head) if by[j].head else 0; seen += 1
    return False


def _span_end(k, by, kids, seen=()):
    """The last non-punctuation token of k's subtree."""
    ends = [k] if by[k].upos != "PUNCT" else []
    for c in kids.get(k, []):
        if c not in seen:
            e = _span_end(c, by, kids, seen + (k,))
            if e:
                ends.append(e)
    return max(ends) if ends else 0


PERCEPTION = ("see", "behold", "hear", "perceive", "view", "feel", "find", "observe")


def participle_status(t, rel, gov, by, kids, i, use_v3=True):
    """w60 / framework §2 step 1: a participle clause after its verb. None if the unit is not one;
    "S-a" when all three [ours] supplementive tests hold; else "review". Punctuation is no test.
    (1) the verb takes no -ing / participle complement ("denied having met"; see / find + object + -ing);
    (2) no noun phrase the clause could postmodify stands directly before it, unless the clause opens
        with an auxiliary or "be" (Quirk §15.61: those "generally cannot be postmodifiers");
    (3) a simple -ing does not directly follow a position or motion verb (sat reading; §15.62)."""
    if gov is None or gov.upos not in ("VERB", "AUX") or int(gov.id) >= i or rel not in ("advcl", "xcomp"):
        return None
    ch = [by[k] for k in kids[int(t.id)]]
    if any((x.deprel or "").split(":")[0] in ("nsubj", "mark", "expl") for x in ch):
        return None                      # a finite clause, or marked (to / from / in …): not a bare participle
    # an auxiliary other than having / being makes it finite or a bare infinitive ("for such WERE
    # punished", "let … BE placed"): both readers of the first a70-style round flagged these as no participle
    if any((x.deprel or "").split(":")[0] in ("aux", "cop") and (x.form or "").lower() not in ("having", "being")
           for x in ch):
        return None
    first = by.get(i)
    aux_open = first is not None and (first.form or "").lower() in ("having", "being") \
        and (first.deprel or "").split(":")[0] in ("aux", "cop")
    form = (t.form or "").lower()
    if not (aux_open or form.endswith(("ing", "ed", "en")) or (t.lemma or "").lower() == "be" and form == "being"):
        return None
    if not any(x.upos != "PUNCT" and (x.deprel or "").split(":")[0] not in ("aux", "cop") for x in ch):
        return None                      # no dependent of its own: not an S-a clause
    g = (gov.lemma or "").lower()
    # test (1) by the complement's own pattern (Quirk's V + -ing and V + NP + -ing), not the verb alone:
    # "kept them waiting" is a complement, "kept them down by the seashore, / leaving men in every city"
    # and "sent unto Amalickiah, / desiring him" are not (atu-method m102 measurement, 27 joins read)
    between = [by[j] for j in range(int(gov.id) + 1, i) if j in by and by[j].upos != "PUNCT"]
    objs = [k for k in kids[int(gov.id)] if (by[k].deprel or "").split(":")[0] in ("obj", "iobj") and k < i]
    if g in CAT_OBJ_ING and objs and _span_end(max(objs), by, kids) == (int(between[-1].id) if between else 0):
        return "review:complement"
    if g in CAT_ING and all(x.upos in ("ADV", "PART") or (x.deprel or "").split(":")[0] in ("advmod", "compound") for x in between):
        return "review:complement"
    prev = next((by[j] for j in range(i - 1, 0, -1) if j in by and by[j].upos != "PUNCT"), None)
    np_before = prev is not None and prev.upos in ("NOUN", "PROPN", "PRON", "NUM")
    if np_before and PART_NP == "obj":
        # the noun phrase ending at prev is the governing verb's own object
        np_before = any((by[k].deprel or "").split(":")[0] in ("obj", "iobj") and _span_end(k, by, kids) == int(prev.id)
                        for k in kids[int(gov.id)])
    if np_before and not aux_open and (t.lemma or "").lower() != "be":
        # the define / supplement question, settled like a70's relatives: two line-blind readers on
        # stripped text; where both say supplementive, the clause is S-a (atu-nlp-wiki on 8839848)
        if use_v3 and clause_key(by, kids, int(t.id)) in SUPPLEMENT_V3:
            return "S-a"
        return "review:postmodifier"
    if not aux_open and form.endswith("ing") and prev is gov and g in POS_MOTION:
        return "review:motion"
    return "S-a"


PREPOSITIONS = {"in", "at", "on", "upon", "unto", "to", "into", "through", "from", "of", "with", "by", "for",
                "among", "against", "before", "after", "under", "over", "towards", "toward", "about", "concerning"}
AUX_FORMS = {"had", "hath", "has", "have", "hast", "hadst", "was", "were", "is", "are", "be", "been", "did", "do",
             "doth", "didst", "shall", "will", "would", "should", "may", "might", "can", "could", "must"}
FRONT_OBJ = os.environ.get("SEAM_M104", "1") == "1"
SG = os.environ.get("SEAM_SG", "0") == "1"
M105_BARE = os.environ.get("SEAM_M105_BARE", "0") == "1"   # a bare-name apposition opens no resumption seam      # m105: S-g retired; 1 = the pre-m105 engine, measurement only
FRONT_OBJ_LOG = Counter()


def fronted_object_cut(by, kids, i):
    """atu-method m104: '<object head> / <verb>' when a break before token i falls between a fronted
    object's end and its verb; else None."""
    if i not in by:
        return None
    for v in by.values():
        vi = int(v.id)
        if v.upos not in ("VERB", "AUX") or vi < i:
            continue
        ks = kids.get(vi, [])
        if any((by[k].deprel or "").split(":")[0] == "obj" and k > vi for k in ks):
            has_obj_after = True
        else:
            has_obj_after = False
        subj = [k for k in ks if (by[k].deprel or "").startswith(("nsubj", "expl"))]
        for k in ks:
            if k >= i:
                continue
            x = by[k]; r = (x.deprel or "").split(":")[0]
            if x.upos not in ("NOUN", "PROPN", "PRON", "ADJ", "NUM", "DET"):
                continue
            if any((by[c].deprel or "") == "case" for c in kids.get(k, [])):
                continue
            if _span_end(k, by, kids) >= i:
                continue                    # the break is inside it: m97's bar, not this one
            if (x.form or "").lower() in ("that", "which", "whom", "who", "what", "whatsoever", "whosoever"):
                continue                    # a relative or wh-word opens its own clause (m91 rev 3 bars it)
            later = [s2 for s2 in subj if s2 > k and s2 != k]
            # a pronoun after the verb's subject that takes up the fronted phrase ("as many as would hear
            # their words, unto them they did impart", Alma 16:14): a dislocated topic, not an object
            resumed = any(by[c].upos == "PRON" and c > vi and (by[c].deprel or "").split(":")[0] in ("obj", "obl", "iobj")
                          for c in ks)
            # subject-auxiliary inversion after the fronted phrase is EModE's mark of a fronted object
            # ("did he ordain", 18:18; "a prophet would the Lord God raise up"; "will I gather in") - a
            # subject named and taken up again by a pronoun does not invert ("I, Nephi, having been born
            # of goodly parents, / therefore I was taught")
            pre = [s2 for s2 in later if s2 < vi]
            inverted = any((by[a].deprel or "").split(":")[0] == "aux" and k < a < max(pre) for a in ks) if pre else False
            # the fronted phrase opens its clause: nothing of the verb's but a coordinator, discourse word
            # or adverb before it ("because he hath done this, my beloved brethren, / have miracles
            # ceased?" - an addressee, Moroni 7:29); never an addressed ye / thou ("O ye Gentiles, how can
            # ye stand", Mormon 5:22); and the verb has no clause for its object ("do ye suppose that …",
            # 1 Ne 17:33; "then shall ye know that …", Ether 4:15) - inversion there is a question or a
            # fronted adverb, not a fronted object
            opens = not any(c < k and (by[c].deprel or "").split(":")[0] not in ("cc", "discourse", "advmod", "punct", "mark", "obl")
                            for c in ks)
            clausal_obj = any((by[c].deprel or "").split(":")[0] == "ccomp" for c in ks)   # "ordain … to preach" keeps its object slot
            copular = any((by[c].deprel or "").split(":")[0] == "cop" for c in ks)   # "the thing … is, that …" (1 Ne 15:13)
            # the fronted object is the LAST nominal before the verb's own block: a list taken up again by
            # "all these" ("the city of Gadiandi, … Gimgimno, / all these have I caused to be sunk", 3 Ne
            # 9:8) is a topic, and "all these" the object
            xe = _span_end(k, by, kids)
            if any(xe < c < vi and c not in subj[-1:] and by[c].upos in ("NOUN", "PROPN", "PRON", "ADJ", "NUM", "DET")
                   and (by[c].deprel or "").split(":")[0] in ("nsubj", "obj", "iobj", "obl", "advmod", "dislocated")
                   and not any((by[d].deprel or "") == "case" for d in kids.get(c, []))
                   and not (c in pre and any((by[a].deprel or "").split(":")[0] == "aux" and a < c for a in ks)) for c in ks):
                continue
            if (x.form or "").lower() in SECOND_PERSON or not opens or copular:
                continue
            if r in ("obj", "iobj"):
                fronted = True
            elif r == "advmod" and x.upos in ("ADJ", "NUM", "DET", "PRON"):
                # a quantifier phrase ("as many as …") with the verb's own subject after it
                fronted = bool(later) and not has_obj_after and not resumed
            else:
                fronted = r in ("nsubj", "obl") and inverted and not has_obj_after and not resumed and not clausal_obj
            if fronted:
                FRONT_OBJ_LOG[r] += 1
                return f"{x.form} / {v.form}"
    return None


DO_AS_REACH, DO_AS_REVIEW = set(), set()     # fired sites; "do / according to" sites the rule leaves (for review)


def _do_as_bar(lastw, w2, by, kids):
    """SEAM_DO_AS's test (see grammar_bar): the line ends on an active, objectless main-verb "do" and the next opens on
    the as-clause (or "according to" phrase) that depends on it."""
    if (lastw.lemma or "").lower() != "do" or by.get(int(lastw.id)) is not lastw or (lastw.deprel or "").startswith("aux") \
            or not w2:
        return False
    k = int(lastw.id)
    ck = kids.get(k, [])
    ws = [(x.form or "").lower() for x in w2[:3]]
    j = 1 if ws[0] == "even" else 0
    if len(ws) <= j:
        return False
    according = ws[j] == "according" and len(ws) > j + 1 and ws[j + 1] == "to"
    if ws[j] != "as" and not according:
        return False
    # the phrase must depend on this "do": the as-clause's head is the do's advcl / the according-phrase its obl
    op = w2[j]
    dep = by.get(int(op.head)) if op.head else None
    if according:
        dep = by.get(int(dep.head)) if dep is not None and dep.head and int(dep.head) in by and (dep.deprel or "") == "fixed" else dep
        tgt = dep if dep is not None and int(dep.id) != k else None
        ok = tgt is not None and tgt.head and int(tgt.head) == k and (tgt.deprel or "").split(":")[0] == "obl"
    else:
        ok = dep is not None and dep.head and int(dep.head) == k
    if not ok:
        if according:
            DO_AS_REVIEW.add((CURRENT_VERSE, " ".join(x.form for x in w2[:4])))
        return False
    # passive: its own passive marks, a participle after a form of "be", or a conjoined passive head ("said and done")
    if any((by[c].deprel or "") in ("nsubj:pass", "aux:pass") for c in ck):
        return False
    hd = by.get(int(lastw.head)) if lastw.head else None
    if (lastw.deprel or "").startswith("conj") and hd is not None and any(
            (by[c].deprel or "") in ("nsubj:pass", "aux:pass") for c in kids.get(int(hd.id), [])):
        return False
    # objectless: no object of its own, nor so / it / that / the same
    if any((by[c].deprel or "").split(":")[0] in ("obj", "ccomp", "xcomp", "iobj") for c in ck) or any(
            (by[c].form or "").lower() in ("so", "it", "that", "same") and c > k for c in ck):
        return False
    # a "do" inside its own as-clause ("even as I have done, / even as I have broken bread", 3 Ne 18:6)
    if any((by[c].deprel or "") == "mark" and (by[c].form or "").lower() == "as" for c in ck):
        return False
    # a fronted object: an object before the do, or (the parse's form of it) a governor of the to-infinitive with two
    # subjects ("And this shall ye always observe to do", 3 Ne 18:6 - routed to a61)
    if any((by[c].deprel or "").split(":")[0] == "obj" and c < k for c in ck):
        return False
    if (lastw.deprel or "").startswith("xcomp") and hd is not None and sum(
            1 for c in kids.get(int(hd.id), []) if (by[c].deprel or "").startswith("nsubj")) >= 2:
        return False
    DO_AS_REACH.add((CURRENT_VERSE, " ".join(x.form for x in w2[:4])))
    return True


SPEECH_ADJ = os.environ.get("SEAM_SPEECH_ADJ", "0") == "1"
# Mosiah 15:6 "as a sheep / before the shearer is dumb": "before" is a preposition the parse tags SCONJ, so the break cuts
# the subject "a sheep" from "is dumb" (m105) - held, the parse case routed to a61 (atu-method 2026-12-04)
SPEECH_ADJ_HELD = {"mosiah 15:6"}
# silent only (atu-method 2026-12-04): the new break moves an old one - a knock-on join at a clause seam (l.80)
SPEECH_ADJ_HELD_BAND = {("alma 45:9", "silent"), ("helaman 8:10", "silent")}
# not "as" (after a speech verb it is mostly manner: "spake unto him / as if it had been Laban", "spake / as it were") nor "if"
# (after say / know it is mostly the content: "I say unto you, / if ye have come", "to know of his people / if they believed").
# So 1 Ne 9:1's temporal "speak, / as he dwelt" stays barred: the words cannot tell its "as" from the manner one
_ADV_MARKS = {"when", "while", "whilst", "because", "until", "till", "before", "after", "since", "though", "although",
              "lest", "whereas"}   # not except / unless: conditionals after a speech verb are its content, as "if" ("Thou also sayest, / except we repent")


def _adverbial_unit(t, by, kids):
    """SEAM_SPEECH_ADJ (Stan 2026-12-04 on 1 Ne 2:17 "And I spake unto Sam, / making known unto him …"; atu-method's
    speech-frame misfire class, 1 Ne 9:1 "and speak, / as he dwelt in a tent"): the line after a speech frame is not
    what the frame says when it is an ADVERBIAL clause - an advcl that is a bare -ing participle (no auxiliary; the a70
    readers both read 2:17's as supplementive: "what I did while speaking to Sam") or that opens on an adverbial
    subordinator (as, when, while, because ...). A that-clause, a quotation or a bare clause stays the frame's content."""
    if t is None or (t.deprel or "").split(":")[0] != "advcl" or CURRENT_VERSE in SPEECH_ADJ_HELD \
            or (CURRENT_VERSE, CURRENT_BAND) in SPEECH_ADJ_HELD_BAND:
        return False
    # a participle of "say" is the quotative frame itself (l.219), never after the frame: "commanded me, saying:" stays
    # on the frame line (Mosiah 11:20, 12:1; the corpus's "…unto me, saying:", 1 Ne 2:19)
    if (t.lemma or "").lower() == "say":
        return False
    ck = kids.get(int(t.id), [])
    marks = {(by[c].form or "").lower() for c in ck if (by[c].deprel or "") == "mark"}
    if marks & _ADV_MARKS and "as" not in marks:   # "as though" is manner ("I spake / as though I had authority")
        return True
    return not marks and (t.form or "").lower().endswith("ing") and not any(
        (by[c].deprel or "").split(":")[0] in ("aux", "cop", "nsubj") for c in ck)


_PERS3 = {"he", "she", "it", "they", "him", "her", "them"}


def _anacoluthon(v_, by, kids, span):
    """SEAM_G4_ANAC: the token opening the resumption when verb v_ has a dislocated topic resumed by its own subject -
    (a) a first nominal before the verb, (b) a contentful aside (a clause or participle of 3+ words, on the topic or on
    the verb) between the topic and the resumption, (c) a resumptive personal pronoun as the verb's later subject that
    agrees with the topic: the same pronoun ("I, Nephi, being grieved …, / therefore I spake", 1 Ne 7:8) or a third-person
    pronoun after a noun ("Ammon, being filled with the Spirit of God, / therefore he perceived", Alma 18:16). Vocatives,
    expletives and subjects the parse borrows from another clause have no such aside or agreement."""
    subs = sorted(c for c in kids.get(v_, []) if (by[c].deprel or "").startswith(("nsubj", "dislocated")))
    if len(subs) < 2 or subs[0] > v_ or subs[1] > v_:
        return None
    t1, t2 = by[subs[0]], by[subs[1]]
    f1, f2 = (t1.form or "").lower(), (t2.form or "").lower()
    if t2.upos != "PRON" or not ((t1.upos == "PRON" and f1 == f2) or (t1.upos in ("NOUN", "PROPN") and f2 in _PERS3)):
        return None
    # the lenses on the first build (2026-12-04): a resumed MAIN clause only - no subordinator on the verb (Ether 6:22
    # "desired of them / that they should", Ether 13:5's fronted "after" clause); the resumer outside the topic's own span
    # (Jacob 4:2 "whatsoever things we write"); a noun topic agreeing in number (Mosiah 11:11 "the seats … / he did ornament":
    # a fronted object, not a topic)
    # a subordinator BEFORE the topic introduces the whole construction ("it came to pass that Ammon, …, therefore he
    # perceived", Alma 18:16); one AFTER it puts the second subject in a subordinate clause (Ether 6:22)
    if any((by[c].deprel or "") == "mark" and c > subs[0] for c in kids.get(v_, [])):
        return None
    if span[subs[0]][0] <= subs[1] <= span[subs[0]][1]:
        return None
    # a "topic" opened by a subordinator other than the frame's "that" sits inside a subordinate clause ("--after it
    # should be destroyed / it should be built up again", Ether 13:5)
    j0 = span[subs[0]][0] - 1
    while j0 in by and by[j0].upos == "PUNCT":
        j0 -= 1
    if j0 in by and by[j0].upos == "SCONJ" and (by[j0].form or "").lower() != "that":
        return None
    if t1.upos in ("NOUN", "PROPN"):
        plural = (f1 != (t1.lemma or "").lower() and f1.endswith(("s", "en"))) or f1.endswith("ites")
        if plural != (f2 in ("they", "them")):
            return None
    hi1 = span[subs[0]][1]
    lo2 = span[subs[1]][0]
    aside = [k for k in by if hi1 < k < lo2 or (subs[0] < k <= hi1 and k != subs[0])]
    clauses = [k for k in aside if (by[k].deprel or "").split(":")[0] in ("acl", "advcl", "appos", "parataxis")
               and sum(1 for j in range(span[k][0], span[k][1] + 1) if j in by and by[j].upos != "PUNCT") >= 3]
    if not clauses:
        return None
    # the seam follows the last NONFINITE aside ("I, Nephi, being grieved …, / therefore I spake"); a finite subordinate
    # clause before the resumption belongs to the resumed clause ("the Jerusalem from whence Lehi should come-- / after it
    # should be destroyed it should be built up again", Ether 13:5), so without a nonfinite aside the seam follows the topic
    nonfin = [c for c in clauses if span[c][1] < lo2 and not any((by[m].deprel or "") == "mark" for m in kids.get(c, []))
              and not (span[subs[0]][0] <= c <= span[subs[0]][1])]
    j = (max(span[c][1] for c in nonfin) + 1) if nonfin else (hi1 + 1 if any(span[subs[0]][0] <= c <= hi1 for c in clauses) else None)
    while j is not None and j in by and by[j].upos == "PUNCT":
        j += 1
    return j if j is not None and j in by and j <= subs[1] else None


def grammar_bar(w1, w2, t, rel, gov, by, kids, i, wts=None):
    """Why a split here may not be made, tagged by KIND - the kinds are never blurred (Stan
    2026-12-02: "let's just make sure we are being VERY clear on what is 'ungrammatical'"):

      [grammar]    UNGRAMMATICAL: the break cuts a head from a word it requires INSIDE a
                   constituent, so the first line leaves that slot open - "say what?", "allow them
                   to what?", "as many as what?", "which God?", "into what?". A break BETWEEN a
                   clause's main parts (subject | predicate; Levelt-1989 pp.304-305) or around an
                   apposition (Quirk-1985 §17.80) is not ungrammatical - a subject waiting for its
                   verb is the clause's own division, not an open slot. Grammar decides where a
                   line MAY break, and nothing overrides it ("grammar and syntax ... can't be
                   broken", Stan 2026-12-02).
      [undecided]  grammatical either way, and the words alone cannot tell which (does a relative
                   define its noun or describe it?): no split, the case goes to v4 (m41). Not
                   ungrammatical - unknown.
      [ruling]     a method ruling, not grammar (the seam.md veto list, framework step 1's
                   interjection rule). It binds because it was ruled, and is reported as such.
      [ours]       m40's subject bar when SEAM_M40=bar: the framework's own rule, tested by the sheet.
      [no seam]    grammatical, but no seam type opens at this position (w51: inside a distributive
                   absolute, "every one / according to") - not a claim of ungrammaticality.

    Weights, not bars (w46 (a'), Stan 2026-12-02): m84, the m37 (c) / m39 bare member and, when
    SEAM_M40=weight, m40 - appended to `wts` as (delta, reason); the grammar checks below them still run.

    Not here at all: a short subject cut from its verb, a short line, a weak pause - grammatical,
    merely poor, and left to the weighing (score())."""
    if wts is None:
        wts = []
    if LINE_END:
        _r = line_end_reason(w1, w2, _by_of_factory(CURRENT_SENTS))
        if _r:
            return _r
    if LINEEND_LONE:                     # SEAM_LINEEND_LONE: the engine's own seams (lone_end_reason, by the line-end bar)
        _r = lone_end_reason(w1, w2, _by_of_factory(CURRENT_SENTS))
        if _r:
            return _r[0]
    last, first2 =(w1[-1].form or "").lower(), (w2[0].form or "").lower()
    lastw = w1[-1]
    # atu-method m104 (Stan 2026-12-03, Mosiah 18:3 "And as many as would hear his word / he did teach":
    # "two fails here: 1) grammar; 2) splitting the atu"): a fronted object waiting for its verb is never
    # a seam - the verb-object bar covers it. A fronted object: a nominal before its verb with no
    # preposition of its own, labelled obj / iobj, or mislabelled (nsubj, advmod, obl) while the verb has
    # another subject after it and no object of its own ("even one priest to every fifty of their number
    # / did he ordain", 18:18). A verb whose object slot is filled by a resumptive pronoun ("whatsoever
    # thou desirest of me, I will grant it") has a dislocated topic, not a fronted object.
    hit = fronted_object_cut(by, kids, i) if FRONT_OBJ else None
    if hit:
        return f"[grammar] a fronted object is cut from its verb (m104: {hit})"
    if FROM_OBJ:
        hit = w112e_bar(w1, w2, by, kids)
        if hit:
            return hit
    if W142:
        hit = w142_bar(w1, w2, by, kids)
        if hit:
            return hit
    if W164:
        hit = w164_bar(w1, w2, by, kids)
        if hit:
            return hit
    if W108:
        hit = w108_bar(w1, w2, by, kids)
        if hit:
            return hit
    if W108B:
        ids1_ = {int(x.id) for x in w1 if x.id and by.get(int(x.id)) is x}
        ids2_ = [int(x.id) for x in w2 if x.id and by.get(int(x.id)) is x and x.upos != "PUNCT"]
        sb_ = w108b_seam(min(ids2_), by, kids) if ids1_ and ids2_ else None
        if sb_ and sb_[0] == "before" and sb_[1][0] in ids1_:
            return ("[grammar] the break before an interrupting adjunct leaves the predicate at a line's end, its postponed "
                    "subject to come (w108 (b) (2), w50)")
    # SEAM_W119 (w119): 'liken' cut from its 'unto' / 'like unto' complement, at the seam that opens the complement - the
    # parse makes it an obl (case unto) or a clause (mark unto: 1 Ne 22:8 'likened / unto their being nourished')
    if W119 and gov is not None and (gov.lemma or "").lower() == "liken" and any(x is gov for x in w1) \
            and (w2[0].form or "").lower() in ("unto", "like") and any(
                (by[k].form or "").lower() == "unto" and (by[k].deprel or "") in ("case", "mark") for k in kids.get(int(t.id), [])):
        return "[grammar] an obligatory prepositional complement is cut from its verb (w119: likened / unto)"
    # atu-nlp-wiki 6bea26e (seam.md, "Not a seam"): grammar bars cut a head from a word it requires
    # inside a constituent; a stranded coordinator, a stranded negator and m40 are RULED bars; a
    # break between coordinated members - either ... or included - is a seam (S-b), and m84 decides
    # whether a member may take a line
    if lastw.upos in ("ADP", "DET", "AUX", "SCONJ") and lastw.head and int(lastw.head) >= i:
        return "[grammar] the line ends on a preposition, determiner, auxiliary or subordinator whose word is on the next line"
    # the same, where the parse hides it (found by the ship's per-violation set-diff, 2026-12-03):
    # a preposition sharing its object with the next line's coordinated member ("redemption cometh in /
    # and through the Holy Messiah", 2 Ne 2:6; "those who had come at / and were partaking of the
    # fruit", 1 Ne 8:27) ...
    # (two prepositions sharing one object; a verb particle - "broke through / and fled", "came over / and
    # dwelt" - needs nothing after it and stays free)
    if last in PREPOSITIONS and len(w2) > 1 and w2[0].upos == "CCONJ" and (w2[1].form or "").lower() in PREPOSITIONS:
        return "[grammar] a preposition is cut from the object it shares with the next member (in / and through)"
    # ... and an auxiliary whose verb follows past at most an adverb ("according as he had / before
    # done", Alma). Main-verb "did" / "had" stays free: "he did / according as the Lord had commanded
    # him", "if I had / I would give"
    if last in AUX_FORMS and (lastw.upos == "AUX" or (lastw.lemma or "").lower() in ("have", "be", "do")):
        for x in w2[:3]:
            if x.upos in ("ADV", "SCONJ", "PART"):  # "had / before done": the parse tags "before" SCONJ
                continue
            f_ = (x.form or "").lower()
            if x.upos == "VERB" and f_ != (x.lemma or "").lower() and not f_.endswith("ing"):
                return "[grammar] an auxiliary is cut from its verb (had / before done)"
            break
    # an auxiliary or copula on one line and its verb or predicate on the other, in either order:
    # "did my brother Laman / stir up" (inverted), "blessed / are ye" (the a64 blind read)
    # (token identity, not ids: a line can hold words of two sentences, whose ids repeat)
    ids1 = {id(x) for x in w1}; ids2 = {id(x) for x in w2}
    for x in w1 + w2:
        hd = by.get(int(x.head)) if x.head and by.get(int(x.id)) is x else None
        if hd is not None and (x.deprel or "").split(":")[0] in ("aux", "cop") and (
                (id(x) in ids1 and id(hd) in ids2) or (id(x) in ids2 and id(hd) in ids1)):
            return "[grammar] an auxiliary or copula is cut from its verb (did my brother Laman / stir up)"
        # a coordinator on this line whose member's head is on the next, an aside between them: the
        # stranded-coordinator bar (seam.md veto list) - "and also, as often as it was in their
        # power, / to assemble" (Mosiah 18:25, atu-nlp-wiki 2026-12-02)
        # A member that is a clause with its own subject is not stranded: the coordinator opens the
        # clause and a fronted frame may stand before it ("And after Alma had said these words, / both
        # Alma and Helam were buried", Mosiah 18:14; atu-nlp-wiki sweep 210840a)
        if hd is not None and (x.deprel or "") == "cc" and id(x) in ids1 and id(hd) in ids2 \
                and not any((by[k].deprel or "").startswith(("nsubj", "expl")) for k in kids.get(int(hd.id), [])) \
                and not (FRONT_NOT_ASIDE and _fronted_not_aside(x, hd, w1, w2, by, kids)):
            return "[ruling] a coordinator is cut from its member by an aside (and also, …, / to assemble)"
    if lastw.upos == "PART" and last == "to" and lastw.head and int(lastw.head) >= i:
        return "[grammar] the line ends on the infinitive 'to'"
    if last in SUBORDINATING_END:
        return "[grammar] the line ends on a word that requires what follows (save, except, than, if, lest …)"
    # a subordinator and a bare pronoun subject, with the clause's verb on the next line: the clause
    # is cut open ("save it / were repentance", Mosiah 18:20; the parse reads "save" as a verb there)
    if len(w1) >= 2 and (w1[-2].form or "").lower() in SUBORDINATING_END | {"when", "until", "till", "though", "although"} \
            and lastw.upos == "PRON":
        return "[grammar] a subordinate clause is cut after its subject (save it / were)"
    # a postposed "also" that ends its clause ("…the Lamanites also") is not stranded (m91 rev 3)
    if lastw.upos == "CCONJ" or (last in STRANDED_END and not (last == "also" and lastw.head and int(lastw.head) < i)):
        return "[ruling] a stranded coordinator or focusing word at the line's end (seam.md veto list)"
    # SEAM_G2 (framework l.25, l.66): a relative, infinitive or complement clause on a NOUN is never S-a - read from the
    # words, because the parse often hangs it on a verb (advcl / parataxis: "the power / to baptize", 3 Ne 12:1; "a
    # witness … / that I am God", 2 Ne 29:8; "many things / which we know not", Hel 16:20). It is a seam (S-c) only when
    # v3 classed it describing or its head is a singular name (w47); otherwise no seam, listed for v3 / v4. A plural
    # group name (Nephites, Lamanites) is no name cue (Hel 5:27)
    if G2 and lastw.upos in ("NOUN", "PROPN") and by.get(int(lastw.id)) is lastw:
        rel_w = first2 in ("which", "who", "whom", "whose", "whereby", "wherein", "whereof", "whereunto", "wherewith")
        inf_w = first2 == "to" and len(w2) > 1 and w2[1].upos in ("VERB", "AUX")
        that_w = first2 == "that" and gov is not None and gov.upos == "NOUN" and rel in ("advcl", "acl", "ccomp", "parataxis")
        if rel_w or inf_w or that_w:
            k0 = int(w2[0].head) if rel_w and w2[0].head and int(w2[0].head) in by else int(t.id)
            single_name = lastw.upos == "PROPN" and (lastw.form or "").lower() == (lastw.lemma or "").lower() \
                and (lastw.deprel or "").split(":")[0] not in ("nmod", "obl")
            if clause_key(by, kids, k0) not in DESCRIBED and not (rel_w and single_name):
                G2_LOG.add((CURRENT_VERSE, lastw.form, " ".join(x.form for x in w2[:4])))
                return "[undecided G2] a clause on a noun: no seam unless classed describing (v3 / v4)"
    # SEAM_G3 (framework l.61): the complement bar comes before the S-a label - a question or free relative after its
    # verb ("inquire / whether he was dead", Hel 9:12; "/ whither we shall go", Ether 1:38; "/ whatsoever your heart
    # desireth", Hel 13:27), a content clause of swear / promise / suppose / exhort / inquire ("/ that if they would
    # show them", Mosiah 23:36), and a fronted object cut from its verb (m104: "/ shall ye also do", 3 Ne 27:21;
    # "/ I know not", 3 Ne 28:17)
    if G3:
        verbs1 = [x for x in w1[-6:] if x.upos == "VERB" and by.get(int(x.id)) is x]
        if first2 in ("whether", "whither", "whence", "whatsoever", "whoso", "whosoever", "whomsoever", "what", "how") \
                and verbs1 and not any(x.upos == "VERB" for x in w1[w1.index(verbs1[-1]) + 1:]):
            return "[grammar G3] a question or free relative is cut from its verb (inquire / whether)"
        if first2 in ("that", "to") and verbs1 and (verbs1[-1].lemma or "").lower() in G3_VERBS \
                and not any(x.upos in ("VERB", "AUX") for x in w1[w1.index(verbs1[-1]) + 1:]):
            return "[grammar G3] a content clause is cut from its verb (swear / promise / suppose / exhort / inquire)"
        if t.upos in ("VERB", "AUX") and any((by[k].deprel or "").split(":")[0] in ("obj", "ccomp", "csubj") and k < i
                                            and k < int(t.id) for k in kids.get(int(t.id), [])):
            return "[grammar G3, m104] a fronted object is cut from its verb (… / shall ye also do)"
        # the parse may not hang the fronted object on its verb: an inverted "shall ye … do" opening the line, whose
        # transitive verb has no object of its own, has its object before the break (3 Ne 27:21)
        if len(w2) >= 3 and w2[0].upos == "AUX" and w2[1].upos == "PRON" and (w2[1].deprel or "").startswith("nsubj")                 and t.upos == "VERB" and transitive((t.lemma or "").lower())                 and not any((by[k].deprel or "").split(":")[0] in ("obj", "ccomp") for k in kids.get(int(t.id), [])):
            return "[grammar G3, m104] a fronted object is cut from its inverted verb (… / shall ye also do)"
    # SEAM_G6 (l.63): a correlative under inversion - a fronted degree head is not cut from its inverted clause
    # ("so great / were their afflictions that", Mosiah 24:10)
    if G6 and len(w1) >= 2 and (w1[-2].form or "").lower() in ("so", "such", "as") and w1[-1].upos in ("ADJ", "ADV") \
            and w2[0].upos in ("AUX", "VERB"):
        return "[grammar l.63, G6] a fronted degree head is cut from its inverted clause (so great / were)"
    # atu-method m91 rev 3: a relative or interrogative word cannot end a line when its clause is to
    # come ("Christ, whom / he has prepared"; "what / have you")
    if last in ("which", "whom", "whose", "what", "who") and lastw.head and int(lastw.head) >= i:
        return "[grammar] a relative or interrogative word is cut from its clause (whom / he has prepared)"
    # SEAM_COMPOUND_SUB (framework l.59, atu-method on 3f07e51): a line may not end on a subordinator whose clause is
    # still to come - nor on the first half of a compound one ("that inasmuch / as ye shall keep", Alma 36:30). The
    # closed class of such first halves; the parse hangs "inasmuch" as an adverb on the main verb, so it is named
    # SEAM_TITLE_NAME (framework l.28, restrictive apposition by form; atu-method's miss audit 2026-12-04): a title or
    # common noun is not cut from the bare name that restricts it - "the prophet / Samuel" (3 Ne 8:3), "king / Benjamin"
    # (W of M 1:16), "the river / Sidon". The name is the very next word, has no word of its own, and hangs on the noun.
    # w81's form - a possessor + father / mother + a personal name ("your mother / Sariah") - stays open (l.28)
    if TITLE_NAME and w2 and w2[0].id and int(w2[0].id) in by and by[int(w2[0].id)] is w2[0] and sp.title_name_unit(int(w2[0].id), by, kids) \
            and by.get(int(lastw.id)) is lastw and lastw.upos in ("NOUN", "PROPN") and w2[0].upos == "PROPN" \
            and w2[0].head and int(w2[0].head) == int(lastw.id) and int(w2[0].id) == int(lastw.id) + 1 \
            and (w2[0].deprel or "").split(":")[0] in ("appos", "flat", "compound", "nmod") \
            and not any(by[k].upos != "PUNCT" for k in kids.get(int(w2[0].id), [])) \
            and not ((lastw.lemma or "").lower() in ("father", "mother")
                     and any((by[k].deprel or "") == "nmod:poss" for k in kids.get(int(lastw.id), []))):
        TITLE_NAME_REACH.add((CURRENT_VERSE, f"{lastw.form} / {w2[0].form}"))
        return "[grammar l.28] a title or noun is cut from the bare name that restricts it (the prophet / Samuel)"
    # SEAM_INV_COP (framework l.60: never "separate an auxiliary or copula from its verb, even across the subject";
    # atu-method 2026-12-04 from 1 Ne 2:1 "and said unto him: Blessed / art thou Lehi"): a fronted predicate is not cut
    # from its inverted copula - the line ends on the predicate and the next opens on that predicate's own copula
    # read from the words as well as the relation: the parse often misreads the inversion ("Blessed art thou Lehi" with
    # "art" as the copula of "Lehi"). The line ends on an adjective or past participle; the next opens on a form of
    # "be" and its subject. A noun-final line ("… the souls of men / is the thing", Alma 40:9) is no fronted predicate
    if INV_COP and _inv_cop(lastw, w2):
        return "[grammar l.60] a fronted predicate is cut from its inverted copula (Blessed / art thou)"
    # SEAM_DO_AS (Stan 2026-12-04 on 1 Ne 2:3 "wherefore he did / as the Lord commanded him."; rebuilt on atu-nlp-wiki's
    # AUDITED grading, seam.md fn s87-s89, s92): an active, objectless main-verb "do" is not cut from the as-clause that
    # completes it. CLAUDE'S ANALYSIS on l.61's own definition (a verb with its required complement; Quirk §15.22 p.1074,
    # p.444: "do" without an object is completed by its comparison clause) - not a source finding. Mormon 3:16 "and I did
    # / even as the Lord had commanded me" is the same shape. Excluded: a passive (1 Ne 10:16 "were done / as"; a conjoined
    # passive head, 1 Ne 16:6 "said and done / as"); do so / it / that / the same; a bare "he did" (no as-clause follows);
    # a "do" inside its own as-clause; a fronted object (3 Ne 18:6, whose "this" the parse hangs on "observe" - a61); the
    # as-clause must depend on the "do" itself. The "according to" extension: only directly after an objectless "do", the
    # conformity sense (Jacob 5:10, 3 Ne 3:16); 1 Ne 19:8 "he cometh, / according to the words of the angel" is no "do"
    if DO_AS and _do_as_bar(lastw, w2, by, kids):
        return "[grammar] 'do' with no object of its own is cut from the as-clause that completes it (wherefore he did / as)"
    # with SEAM_INSOMUCH_MARK on, an "insomuch / as|that" break is not barred: MARK moves the word onto its clause after the
    # layout, so the break lands before "insomuch" - the bar instead DROPPED it (2 Ne 9:15 "…unto life, insomuch as they
    # have become immortal," as one 19-word line; atu-method 2026-12-04, the failure it rejected COMPOUND_SUB for at 03:12)
    if COMPOUND_SUB and last in COMPOUND_FIRST and first2 in ("as", "that") and not (INSOMUCH_MARK and last == "insomuch"):
        return "[grammar] a compound subordinator is cut in two (that inasmuch / as ye shall keep)"
    # a bare pronoun or demonstrative cannot stand as a fronted object ("And this / he said"), nor a
    # bare pronoun subject be left at the line's end ("and they, / having supposed")
    # SEAM_BARE_PRON (m105, l.26; m123's reiterated subject): a personal pronoun the parse tags vocative or dislocated
    # is the same bare subject ("And I, / behold, I will give", 2 Ne 3:18)
    if lastw.upos in ("PRON", "DET") and lastw.head and int(lastw.head) >= i and (
            (lastw.deprel or "").startswith(("obj", "nsubj", "expl"))
            or (_bp() and lastw.upos == "PRON" and (lastw.deprel or "").startswith(("vocative", "dislocated")))) and (
            len(w1) < 2 or (w1[-2].form or "").lower() in ("and", "but", "or", "yea", "now", "for")
            or w1[-2].upos in ("CCONJ", "PUNCT", "INTJ")):
        return "[grammar] a bare pronoun is left at the line's end before its verb (And this / he said)"
    # SEAM_M119 R4 (Alma 32:25 "for I verily / believe"): a bare pronoun subject followed only by adverbs on its verb is
    # still a bare subject left at the line's end (l.26). Behind M119, so the shipped output does not move without it
    if M119 and _bp() and len(w1) >= 2 and lastw.upos == "ADV" and lastw.head and int(lastw.head) >= i:
        k_ = len(w1) - 1
        while k_ > 0 and w1[k_].upos == "ADV" and w1[k_].head and int(w1[k_].head) >= i:
            k_ -= 1
        pw = w1[k_]
        if pw.upos == "PRON" and (pw.deprel or "").startswith("nsubj") and pw.head and int(pw.head) >= i and (
                k_ == 0 or (w1[k_ - 1].form or "").lower() in ("and", "but", "or", "yea", "now", "for")
                or w1[k_ - 1].upos in ("CCONJ", "PUNCT", "INTJ", "SCONJ")):
            M119_OUT["R4 bare pronoun + adverb barred"] += 1
            return "[grammar] a bare pronoun is left at the line's end before its verb, past an adverb (for I verily / believe)"
    # SEAM_BARE_PRON, m117 (framework l.26): a subject with only a bare name in apposition never ends a line - "I, Nephi,
    # / did make" (1 Ne 16:23), "my father, Lehi, / also found" (1 Ne 5:14); a pronoun with a bare name is a bare
    # pronoun subject. The name has no word of its own, so it is no aside with content to resume after (m105)
    if _bp() and (lastw.deprel or "") == "appos" and by.get(int(lastw.id)) is lastw and lastw.head and int(lastw.head) in by \
            and not any(by[k].upos != "PUNCT" for k in kids.get(int(lastw.id), [])):
        subj = by[int(lastw.head)]
        if (subj.deprel or "").startswith("nsubj") and subj.head and int(subj.head) >= i:
            return "[ruling m117] a subject with a bare name never ends a line (I, Nephi, / did make)"
    if last in ("behold", "yea"):
        return "[ruling] an interjection stays on the line it opens (framework §2 step 1)"
    # SEAM_W157 (c), NOT_LINE_BAR_TOO_WIDE: a restating corrective not-phrase is no stranded negator - it opens its own
    # constituent after a complete earlier sister (FW-SEAM-SC, w157 (b)); the ruling keeps every other not-initial line
    if first2 == "not" and not (W157 and str(w2[0].id).isdigit() and by.get(int(w2[0].id)) is w2[0]
                                and int(w2[0].id) in w157_sites(by, kids)):
        return "[ruling] a stranded negator: it belongs with the verb before it (understood me / not)"
    if first2 == "than":
        return "[grammar] a comparison is cut from its second term (better … / than)"
    # atu-nlp-wiki w51 (answering atu-method m98): "every one according to that which he had" is a
    # verbless absolute clause (Quirk §15.58, §15.60) - "every one" its subject, "according to …" its
    # predicate; with a governed "every man" (render to every man / according to his works) it is a
    # manner adjunct. No seam inside either way. Before "every one" is a seam (Mosiah 18:27)
    if first2 == "according" and len(w1) >= 2 and " ".join((x.form or "").lower() for x in w1[-2:]) in DISTRIBUTIVE:
        # NOT a grammar bar: subject | predicate is never ungrammatical; no seam type opens here (S-g
        # needs a heavy subject, and "he" is bound by "every one") - wiki 2026-12-02
        return "[no seam] inside a distributive absolute (every one / according to …; w51)"
    # atu-nlp-wiki w50: an exception is not split from its absolute head, even postponed to the
    # clause end (Quirk §9.58 pp.707-08) - "teach nothing / save it were the things" (Mosiah 18:19).
    # "except for …" used adverbially is a disjunct and stays a seam
    # w50 as narrowed (atu-nlp-wiki 58368cb): only an exception PHRASE is barred ("none is
    # acceptable before God, / save the meek", Moroni 7:44); a finite exceptive CLAUSE with its own
    # subject ("save it were the things", Quirk §15.44) is an adverbial clause and a seam. Told apart
    # from the WORDS, not the parse label (the parse reads "save" as a verb, Mosiah 18:20)
    # SEAM_BAR_SENT (atu-method, Jacob 4:13): a bar that looks for a word anywhere on the first side reads from the
    # sentence start, not the current sub-line's start - else an earlier break hides the trigger and evades the bar
    # ("and of things / as they really will be"). Bars that test the first side's last words, or that the governor
    # sits on it, stay line-local: an earlier break that cut a governor was judged when it was taken
    # (a seam at a sentence's start has no first side in its sentence: no word-anywhere trigger, as it should be)
    wide1 = [x for k, x in sorted(by.items()) if k < i and x.upos != "PUNCT"] if BAR_SENT else w1
    if first2 in ("save", "except") and not (len(w2) > 1 and (w2[1].form or "").lower() == "for") \
            and any((x.form or "").lower() in ABSOLUTE for x in wide1) \
            and not (len(w2) > 2 and (w2[1].form or "").lower() in ("it", "ye", "he", "she", "they", "we", "i", "thou", "there")):
        # a noun-subject clause ("save the Lord had …") the pronoun test misses: listed, not settled
        if any((x.form or "").lower() in FINITE_BE_HAVE or x.upos == "AUX" for x in w2[2:6]):
            return "[undecided] save/except + a noun and a finite verb: an exception clause or phrase? (w50, listed)"
        # grounding audit (atu-nlp-wiki 1dc31e0, framework f0e91e1): a save / except PHRASE after an
        # absolute head is not split and is LISTED for review, not barred
        if GROUND_OLD:
            return "[grammar] an exception phrase is cut from its absolute head (none … / save the meek; w50)"
        return "[undecided] a save / except phrase after an absolute head (none … / save the meek; w50 as re-grounded, listed)"
    # the hard bar stays only for "but" + a phrase after an absolute head ("none … / but the Lord")
    if not GROUND_OLD and first2 == "but" and any((x.form or "").lower() in ABSOLUTE for x in wide1) and len(w2) > 1 \
            and (w2[1].form or "").lower() not in ("it", "ye", "he", "she", "they", "we", "i", "thou", "there", "behold") \
            and not any(x.upos in ("VERB", "AUX") for x in w2[1:6]):
        return "[grammar] an exception phrase is cut from its absolute head (none … / but the Lord; w50)"
    low1 = [(x.form or "").lower() for x in wide1]
    # SEAM_BAR_SENT narrows the trigger too (atu-method; l.63's correlative pairs): only a DEGREE word heads the
    # as-clause - so / as before an adjective, adverb, numeral or quantifier ("as easy … / as it was", "as many of them
    # / as were expedient", "as well … / as"), or such. Read from the next word's class, because the parse tags the
    # first term's as three ways (case: as many; mark: as stiffnecked; advmod: as easy). An incidental as or so
    # earlier in the sentence ("as I said unto you, … / as it were"; "as though"; "even as the Lord") is no degree word
    def degree(n):
        f = (wide1[n].form or "").lower()
        if f == "such":
            return True
        nxt = wide1[n + 1] if n + 1 < len(wide1) else None
        return f in ("so", "as") and nxt is not None and (
            nxt.upos in ("ADJ", "ADV", "NUM") or (nxt.form or "").lower() in ("many", "much", "few", "great"))
    if first2 == "as" and BAR_SENT:
        if any(degree(n) for n in range(len(wide1) - 1)):
            return "[grammar] a comparison is cut from its second term (so many … / as)"
    elif first2 == "as" and any(low1[j] in ("so", "as", "such") for j in range(len(low1) - 1)):
        return "[grammar] a comparison is cut from its second term (so many … / as)"
    if first2 in ("when", "where", "whither", "whence") and w1[-1].upos in ("NOUN", "PROPN"):
        # grounding audit (1dc31e0): Quirk §17.24 gives ", where …" as non-defining too - review (m41)
        if GROUND_OLD:
            return "[grammar] a relative when / where defines the noun before it (a day / when)"
        return "[undecided] a when / where relative may define or describe its noun (w47 as re-grounded; v3)"
    verbs = [x for x in w1 if x.upos == "VERB"]
    if verbs and (verbs[-1].lemma or "").lower() in ("call", "name") and not any(
            int(x.head or 0) == int(verbs[-1].id) and (x.deprel or "").split(":")[0] in ("obj", "xcomp")
            and int(x.id) > int(verbs[-1].id) for x in w1):
        # read from the line, not the attachment: the parse hangs the names on "people" (Jacob 1:11)
        return "[grammar] a naming verb is cut from the name (were called by the people, / second Nephi)"
    if verbs and (verbs[-1].lemma or "").lower() in ("say", "testify", "declare", "tell", "swear", "know", "command", "speak") \
            and all(x.upos in ("ADP", "PRON", "PUNCT", "PROPN", "DET", "NOUN") for x in w1[w1.index(verbs[-1]) + 1:]) \
            and (OLD_BARS or not said_slot_filled(verbs[-1], w1, w2, by, kids))             and not direct_quote(verbs[-1], w1, w2, by, kids, wts=wts) \
            and not (SPEECH_ADJ and _adverbial_unit(t, by, kids)) and not _w121(verbs[-1], wts):
        return "[grammar] a speech frame is cut from what it says (I say unto you, / there are)"
    if first2 in ("as", "that", "than") and len(w1) >= 2 and ((w1[-2].form or "").lower() in DEGREE or last in DEGREE) \
            and not (W156 and first2 == "that" and w156_straddle(i, by, kids)):
        # SEAM_W156 (w156 (b)): a degree so / such … that read from the tree is a weight, not this bar (score)
        return "[grammar] a comparison is cut from its second term (as many / as)"
    bare = rel == "conj" and is_bare(t, by, kids)
    # atu-method m91 rev 2: a bare verb sharing the first verb's auxiliary is one predication (Quirk
    # §13.53 p.949; graded GRAMMAR by the guard audit) - "ye should live and move" (Mosiah 2:21)
    # m37 (c) as framework §2.1 words it: a series under one shared auxiliary or modal "in which any
    # member is bare" stays on one line, "bare" = "with no complement or adjunct of its own" - the
    # first member too: "have been kept / and preserved by his matchless power" (Mosiah 2:11; m99).
    # (atu-method read "bare" as "no auxiliary of its own", which would also bar "should observe the
    # sabbath day, / and keep it holy", Mosiah 18:23 - put back to atu-method, 2026-12-02; until it
    # rules, the framework's own definition stands)
    # its own dependents are those AFTER it and before the second member: a clause-opening "when"
    # before the verb is not its own, and an object after the second member is shared ("had read /
    # and seen many great and marvelous things", 1 Ne 1:14; m101 audit)
    gov_bare = rel == "conj" and gov is not None and not [k for k in kids[int(gov.id)]
                                                          if (BARE_OLD or int(gov.id) < k < int(t.id))
                                                          and (by[k].deprel or "").split(":")[0]
                                                          in ("obj", "iobj", "obl", "xcomp", "ccomp", "advcl", "advmod")]
    if (bare or gov_bare) and t.upos == "VERB" and gov is not None and gov.upos == "VERB" \
            and any((by[k].deprel or "").startswith("aux") for k in kids[int(gov.id)]) \
            and not any((by[k].deprel or "").startswith("aux") for k in kids[int(t.id)]):
        return "[grammar] a bare verb is cut from the auxiliary it shares (live / and move)"
    # Stan on 1 Ne 1:6 (atu-method approved; l.61, l.201 valency): "and he saw / and heard much" - a transitive
    # first conjunct with no object of its own, coordinated with a verb whose object follows, shares that object
    # (right-node coordination); the parse hangs "much" on "heard" alone. Transitivity is read from the corpus
    # parse itself (how often the lemma takes an object), never from a word list
    if SHARED_OBJ and rel == "conj" and t.upos == "VERB" and gov is not None and gov.upos == "VERB" \
            and w1 and w1[-1] is gov \
            and not any((by[k].deprel or "").split(":")[0] in ("obj", "iobj", "ccomp", "xcomp")
                        for k in kids[int(gov.id)]) \
            and any((by[k].deprel or "").split(":")[0] == "obj" and k > int(t.id) for k in kids[int(t.id)]) \
            and transitive(gov.lemma) \
            and not any((by[k].deprel or "").endswith(":pass") for k in kids[int(gov.id)]) \
            and not any((by[k].deprel or "") in ("acl", "ccomp") for o in kids[int(t.id)]
                        if (by[o].deprel or "").split(":")[0] == "obj" for k in kids[o]) \
            and CURRENT_VERSE not in SHARED_HELD:
        # not a passive first verb - no object slot ("graves shall be opened, / and shall yield up", Hel 14:25);
        # not when the second verb's object has a clause of its own - the light-verb idiom ("the disciples saw /
        # and did bear record that he ascended", 3 Ne 18:39: "saw record" is no shared object; atu-method's lenses)
        if _object_gap_above(gov, by, kids):
            OBJ_GAP_LOG.append(CURRENT_VERSE)       # measured: does a relativized object ever reach here?
        else:
            return "[grammar] a shared object is cut from its first verb (and he saw / and heard much)"
    # SEAM_NUM_BAR (atu-method, 2026-12-03): a compound numeral is one noun-phrase head, and F l.65 bars cutting a noun
    # phrase inside itself - "save it were twenty / and four of us" (Mormon 6:11), "three hundred and forty / and
    # sixth year" (Mormon 2:22, an ordinal tail). Every such cut is the simulation's own (v4-assembled has them
    # whole), so this is a selection bar. From the NUM tag and the ordinal's form (-th / first / second / third), no
    # word list; a line ending on a COMPLETE ordinal is not cut inside a number ("the thirty and ninth, / and forty
    # and first", 4 Ne 1:6: two numbered phrases)
    if NUM_BAR and w1 and len(w2) > 1 and w1[-1].upos == "NUM" and (w2[0].form or "").lower() == "and" \
            and (w2[1].upos == "NUM" or (w2[1].upos == "ADJ" and re.search(r"(th|first|second|third)$", (w2[1].form or "").lower()))):
        return "[grammar] a number is cut inside itself (twenty / and four)"
    # a perception verb and its participle complement are one clause (1 Ne 11:24: "I beheld … going forth")
    if gov is not None and (gov.lemma or "").lower() in PERCEPTION \
            and rel in ("xcomp", "advcl", "acl") and (t.form or "").lower().endswith("ing") and int(gov.id) < i \
            and not any((by[k].deprel or "").startswith(("nsubj", "mark")) for k in kids[int(t.id)]):
        return "[grammar] a perception verb is cut from its participle complement (beheld … / going forth)"
    # SEAM_PERC_ACL (atu-method, l.61 names 1 Ne 11:24): the participle the parse hangs on the perceived noun itself,
    # when that noun is the perception verb's object - "I beheld the Son of God / going forth" ("going" acl of "Son")
    if PERC_ACL and rel == "acl" and (t.form or "").lower().endswith("ing") and gov is not None \
            and (gov.deprel or "").split(":")[0] == "obj" and gov.head and int(gov.head) in by \
            and (by[int(gov.head)].lemma or "").lower() in PERCEPTION and int(gov.head) < i \
            and not any((by[k].deprel or "").startswith(("nsubj", "mark")) for k in kids[int(t.id)]):
        return "[grammar] a perception verb is cut from its participle complement, hung on the object (beheld the Son of God / going forth)"
    # the same guard when the parse hangs the -ing elsewhere: it stands directly after the object of a
    # perception verb (only punctuation between), with no subject or subordinator of its own
    if (t.form or "").lower().endswith("ing") and rel in ("xcomp", "advcl", "acl") \
            and not any((by[k].deprel or "").startswith(("nsubj", "mark")) for k in kids[int(t.id)]):
        prev_w = next((j for j in range(i - 1, 0, -1) if j in by and by[j].upos != "PUNCT"), None)
        for pv in by.values():
            if (pv.lemma or "").lower() in PERCEPTION and int(pv.id) < i and prev_w is not None and any(
                    (by[k].deprel or "").split(":")[0] == "obj" and _span_end(k, by, kids) == prev_w
                    for k in kids[int(pv.id)]):
                return "[grammar] a perception verb is cut from its participle complement, after its object (hear the voice … / saying)"
    # w75 F (m37): w46 (a') narrowed m37 (c) / m39 to LEXICALIZED or GIVEN pairs - read from the corpus (the same verb
    # pair coordinated 3+ times) or from the verse (the member's lemma already used before it); no word list
    if bare and not (F_ON("m37") and gov is not None and not (_pair_count(gov.lemma, t.lemma) >= 3 or _given(t, gov))):
        wts.append((W["bare"], f"[ours m37 (c)/m39] a bare coordinated word ({W['bare']})"))
    # a clause opened by a coordinator is a coordinated member, never a complement: the parse that
    # reads "and also, …, to assemble" as worship's complement (Mosiah 18:25) does not bar it
    coordinated = any((by[k].deprel or "") == "cc" for k in kids[int(t.id)])
    nonfinite = not coordinated and not any((by[k].deprel or "").startswith(("nsubj", "expl")) for k in kids[int(t.id)]) and (
        any((by[k].form or "").lower() in ("to", "about", "from", "of", "in") and (by[k].deprel or "") == "mark" for k in kids[int(t.id)])
        or (t.form or "").lower().endswith(("ing", "ed", "en")))
    # a participle clause the parse itself reads as advcl, set off from its verb by a comma, is a free
    # clause, not a complement: neither complement bar below holds it ("the army of the king returned,
    # / having searched in vain for the people of the Lord", Mosiah 19:1). A complement is never set off
    # by a comma; one with no comma ("go about spreading") keeps the bar
    # rev 2: the comma stands directly before the clause and is the only one after the verb - a pair
    # brackets an aside, and what follows it is still the complement ("were compelled, alone, / to
    # withstand"; "beat him, insomuch / that" is not set off at all)
    # w60 (framework §2 step 1, atu-method 1401c75): a participle clause after its verb is S-a when
    # supplementive - neither complement bar below holds it - and goes to review otherwise
    # SEAM_CONJ_PART: w60's tests run on a conjunct-hung supplementive as on an advcl (framework l.26 / l.25)
    cp_ = CONJ_PART and rel == "conj" and conj_part_unit(int(t.id), by, kids, None) is not None
    rel_ps = "advcl" if cp_ else rel
    ps = participle_status(t, rel_ps, _conj_part_gov(t, gov, by, kids) if cp_ else gov, by, kids, i) if SUPPLEMENTIVE else None
    if ps and ps.startswith("review"):
        # atu-method m102: listed for review whether or not it holds the break
        PART_REVIEW_LIST.add(f"{ps[7:]}\t{clause_key(by, kids, int(t.id))}")
    if ps and ps.startswith("review") and PART_REVIEW:
        return "[undecided] a participle clause after its verb: complement, postmodifier or free (w60 tests; review)"
    free = ps == "S-a"
    if gov is not None and nonfinite and not free and rel in ("advcl", "xcomp", "ccomp", "csubj") and int(gov.id) < i and all(
            by[j].upos in ("PART", "ADP", "SCONJ", "PUNCT") or (by[j].deprel or "") in ("compound:prt", "mark")
            for j in range(int(gov.id) + 1, i) if j in by):
        return "[grammar] a verb is cut from the verb it governs (brought to pass, go about spreading)"
    # The "to" branch is only for verbs that take an object plus an infinitive complement (OBJ_CONTROL,
    # [ours]); after any other verb a "to" infinitive is purpose, an S-a seam ("gather themselves
    # together / to teach the people", Mosiah 18:25; atu-nlp-wiki sweep 210840a)
    # a non-finite complement after the verb's own object or adverb is still the verb's complement:
    # "preserved them / from being destroyed", "set himself again the second time / to recover them"
    # SEAM_ADV_MARK (atu-method 2026-12-04, Moroni 9:9 "taken prisoners; / and after depriving them …"): a unit opened by an
    # adverbial subordinator is an adverbial clause (an S-a seam, l.25), never the verb's complement - the parse hung it on
    # "taken" because its main clause lies in the next verse, and hung its "and" elsewhere, so "coordinated" missed it
    # ("as" only where it opens a clause with its own subject: "as he was pouring" yes, "as yet concerning these things" no,
    # 1 Ne 22:29)
    adv_marked = ADV_MARK and any((by[k].deprel or "") == "mark" and (
        (by[k].form or "").lower() in ADV_SUBORD - {"as"} or ((by[k].form or "").lower() == "as" and any(
            (by[c].deprel or "").startswith("nsubj") for c in kids[int(t.id)]))) for k in kids[int(t.id)])
    # the verb's object phrase is the verb's own, whatever it holds - a coordinated object included (Stan 2026-12-04, 1 Ne 5:14
    # "that he might preserve his father, Jacob, and all his household / from perishing with famine": the conjuncts failed
    # the word test below and the bar stood down)
    # only for a "from" complement (preserve / keep / defend X from …-ing): widening the -ing and "to" branches past a long
    # object joined purpose and means clauses ("did make all manner of cloth … / to clothe their nakedness")
    obj_sub = set()
    if FROM_OBJ and gov is not None and any((by[k].form or "").lower() == "from" and (by[k].deprel or "") == "mark" for k in kids[int(t.id)]):
        for k_ in kids.get(int(gov.id), []):
            if (by[k_].deprel or "").split(":")[0] in ("obj", "iobj") and k_ < i:
                obj_sub |= {j_ for j_ in _sub_ids(k_, kids)}
    if gov is not None and not coordinated and not adv_marked and not free and rel in ("advcl", "xcomp") and int(gov.id) < i and gov.upos in ("VERB", "AUX") \
            and (t.upos in ("VERB", "AUX") and (t.form or "").lower().endswith("ing") or any(
                (by[k].form or "").lower() == "from" and (by[k].deprel or "") == "mark" for k in kids[int(t.id)]) or (
                (gov.lemma or "").lower() in OBJ_CONTROL and any(
                    (by[k].form or "").lower() == "to" and (by[k].deprel or "") == "mark" for k in kids[int(t.id)]))) \
            and all(by[j].upos in ("PART", "ADP", "SCONJ", "PUNCT", "PRON", "DET", "ADV", "ADJ", "NUM")
                    or (by[j].deprel or "").split(":")[0] in ("obj", "iobj", "expl", "advmod", "mark", "det", "amod", "compound")
                    or (by[j].form or "").lower() in bm.TIME_NOUNS or j in obj_sub
                    for j in range(int(gov.id) + 1, i) if j in by):
        return "[grammar] a verb is cut from the complement it takes after its object (preserved them / from being destroyed)"
    # (SEAM_ORPHAN_GAP: a gapped conjoin of the naming verb is an elliptical clause, not the name - 2 Ne 15:20 "call evil
    # good, / and good evil": the remnants "good" and "evil" are the clause's own object and complement)
    if gov is not None and (gov.lemma or "").lower() in ("call", "name") and rel in ("xcomp", "obj", "appos", "conj") and int(gov.id) < i \
            and not (rel == "conj" and _gap_clause(int(t.id), by, kids)):
        return "[grammar] a naming verb is cut from the name (were called … / second Nephi)"
    # a pair under one head stays whole unless both members carry a phrase of their own (m84 as
    # Stan ruled it, T3(b): "each member is an NP/PP with at least one dependent of its own"):
    # "all wisdom, / and all power" (Mosiah 4:9) stays; "the resurrection of the dead, / and the
    # redemption of the people" may split
    # m84 (Stan's ruling: T3(b)'s condition, "each member is an NP/PP with at least one dependent of
    # its own"), applied to every list, not only pairs (blind audit round 3: "retain all their oaths,
    # / and their covenants"). The questions m84's class-2 redraft has still to settle are switches
    # (MEMBER_TEST, ADJ_COUNTS, PAIR_RULE), run side by side - none is decided here:
    #   which members must qualify   "line-taker" (the member taking the line) | "every-member"
    #   does an adjective count      True | False (Alma 42:15 "a perfect, just God, / and a merciful
    #                                God also": both members qualify only through adjectives)
    #   a pair                       "as-list" | "whole" (a pair under one predicate stays whole)
    # A possessive or other determiner ("their", "his", "all") is never a phrase of its own: the
    # simulation's default, recorded for the redraft to state (atu-method, 2026-12-02).
    if rel == "conj" and t.upos in ("NOUN", "PROPN", "PRON") and gov is not None and not CLAUSE_CONJ_NOW:
        kinds = ("nmod", "acl", "nummod", "compound") + (("amod",) if ADJ_COUNTS else ())
        own = lambda n: any((by[k].deprel or "").split(":")[0] in kinds
                            and (by[k].deprel or "") != "nmod:poss" for k in kids[int(n.id)])
        members = [gov] + [by[k] for k in kids[int(gov.id)] if (by[k].deprel or "").startswith("conj")]
        if not own(t):
            wts.append((W["m84"], f"[tendency m84] a list member without a phrase of its own ({MEMBER_TEST}) ({W['m84']})"))
    if rel == "conj" and gov is not None and (gov.deprel or "").split(":")[0] in ("amod", "det", "nummod") and gov.head \
            and int(gov.head) > i:
        return "[grammar] a noun phrase is cut inside itself (the plain / and most precious parts)"
    # a series under ONE determiner is one noun phrase: "the power, and sufferings, / and death of
    # Christ" - "death" has no determiner of its own, so "the" governs it across the break. A member
    # with its own determiner starts a new phrase and may take a line ("…of Christ, / and his
    # resurrection", Stan's Mosiah 18:2; "all wisdom, / and all power" is m84's matter, not this)
    DETS = ("det", "nmod:poss") + (("det:predet", "nummod") if PAIR_BAR else ())
    NOUNS = ("NOUN", "PROPN") if PAIR_BAR else ("NOUN",)
    # SEAM_PAIR_BAR (atu-method on the PAIR proposal, 2026-12-03): the same bar for a proper-noun member ("the power
    # / and Spirit of God", 3 Ne 7:21) and with a quantifier or possessive as the shared determiner (l.65) - a
    # SELECTION bar: the sim picks another licensed seam (the forced split past the outer bound took this one)
    # PAIR_BAR's own reach is a bare two-member pair only: the first noun has exactly one conjunct, the second
    # member opens on its coordinator and has nothing else of its own (measured: wider, it joined lists - "Nephi, /
    # Jacob, and Joseph" - a misparsed apposition - "your mother / Sariah" - and members with phrases of their own)
    pair_ok = PAIR_BAR and CURRENT_VERSE not in PAIR_HELD and gov is not None and t is not None and \
        sum(1 for k in kids[int(gov.id)] if (by[k].deprel or "").split(":")[0] == "conj") == 1 and \
        any((by[k].deprel or "") == "cc" for k in kids[int(t.id)]) and \
        all((by[k].deprel or "") in ("cc", "punct", "det") for k in kids[int(t.id)])
    if pair_ok and rel == "conj" and t.upos in NOUNS and gov.upos in NOUNS and not any(
            (by[k].deprel or "") in DETS + ("case",) or (by[k].deprel or "").startswith("amod")
            for k in kids[int(t.id)] if k < int(t.id)):
        # the second member is bare; it shares what the first has before it: a quantifier ("so much afflictions / and
        # sorrow", Alma 7:5 - the quantifiers are a closed class, like the determiners), or the preposition when the
        # first member is bare too ("of heaven / and earth", Jacob 2:5)
        gk = [k for k in kids[int(gov.id)] if k < int(gov.id)]
        if any((by[k].deprel or "").startswith("amod") and (by[k].form or "").lower() in _QUANT for k in gk) or (
                any((by[k].deprel or "") == "case" for k in gk) and not any((by[k].deprel or "") in DETS for k in gk)):
            return "[grammar] a noun phrase is cut inside itself: the member shares the first one's quantifier or preposition (of heaven / and earth)"
    _N, _D = (NOUNS, DETS) if pair_ok else (("NOUN",), ("det", "nmod:poss"))    # the extension only on a bare pair
    if rel == "conj" and t.upos in _N and gov is not None and gov.upos in _N \
            and not (CONJ_CLAUSE and sp.clause_conjunct(int(t.id), by, kids)) \
            and any((by[k].deprel or "") in _D and k < int(gov.id) for k in kids[int(gov.id)]) \
            and not any((by[k].deprel or "") in _D for k in kids[int(t.id)] if k < int(t.id)):
        # an adjective is not a determiner: "their own free will / and good desires" (Mosiah 18:28)
        return "[grammar] a noun phrase is cut inside itself: the member shares the first one's determiner (the power, and sufferings, / and death of Christ)"
    # only when the governing word is on the line being split: a complement already parted from its
    # governor by an earlier line is not cut by this break ("And it came to pass / that I … did guide
    # the ship, / that we sailed", 1 Ne 18:22; atu-method m99 straddle classification)
    # SEAM_G7 (atu-method's lens verdict on BARE_PRON): the complement bar never takes the a73 frame's "pass" as a
    # governor - the frame "is not a verb with its complement" (framework l.35) - and fires only where the complement
    # itself begins at the break (Alma 9:31: the break before "behold" is inside the frame's complement, not its start)
    def _starts_here(k):
        sub, seen, stack = [], set(), [k]
        while stack:
            j = stack.pop()
            if j in seen:               # the loaded parse has a few cycles (2 Ne 1:12, Mosiah 4:11 …)
                continue
            seen.add(j)
            if by[j].upos != "PUNCT":
                sub.append(j)
            stack += kids.get(j, [])
        return min(sub) == i if sub else False
    # the frame is "come … to pass": the parse hangs the framed clause on "pass" or on "come" itself (1 Ne 1:12)
    frame_pass = gov is not None and (
        ((gov.lemma or "").lower() == "pass" and gov.head and int(gov.head) in by and (by[int(gov.head)].lemma or "").lower() == "come")
        or ((gov.lemma or "").lower() == "come" and any((by[c].lemma or "").lower() == "pass" and (by[c].deprel or "").startswith("xcomp")
                                                        for c in kids.get(int(gov.id), []))))
    # measured: the frame skip alone splits the frame from what it frames wherever no a73 rule guards it ("And it shall
    # come to pass / that", the future frames FRAME_FUTURE would hold), and the starts-here test over-fires where the
    # parse hangs a vocative inside the complement ("I would, my brethren, / that ye should know"). So: the frame's
    # verb is no governor only for a break further into what it frames - never right after the frame itself
    tail1 = [(x.form or "").lower() for x in w1[-2:]]
    right_after_frame = tail1[-1:] == ["pass"] or tail1 == ["pass", "that"]
    # SEAM_G7, narrow scope with 5(a) (atu-method's ruling 2026-12-04): the complement bar governs the framed clause as
    # a whole against "it came to pass that" (a73: no break after "that"); it was never a bar on the clause's interior
    # seams. Inside the framed clause, a fronted adverbial (advcl / obl) followed by the clause's own subject or verb is
    # an ordinary S-d frame seam (framework l.103: "The S-d seam after such a frame stays licensed"), so the bar lifts
    # exactly there: "And it came to pass after my father had made an end … which was in him, / he waxed old" (2 Ne
    # 4:12), "… / there were" (Ether 13:18). Nowhere else: not after a resuming "then" (an advmod), not before the
    # adverbial itself ("/ after Moroni"), not inside it
    g7_skip = False
    if G7 and frame_pass and t is not None and by.get(int(t.id)) is t:
        def _sub_min_max(k):
            seen, stack, ids = set(), [k], []
            while stack:
                j = stack.pop()
                if j in seen:
                    continue
                seen.add(j)
                if by[j].upos != "PUNCT":
                    ids.append(j)
                stack += kids.get(j, [])
            return (min(ids), max(ids)) if ids else (k, k)
        ti = int(t.id)
        ck = kids.get(ti, [])
        core = [ti] + [c for c in ck if (by[c].deprel or "").split(":")[0] in ("aux", "cop")] + \
            [_sub_min_max(c)[0] for c in ck if (by[c].deprel or "").startswith(("nsubj", "csubj", "expl"))]
        lw_ = [x for x in w1 if x.upos != "PUNCT" and x.id and by.get(int(x.id)) is x]
        if min(core) == i and lw_:
            last_id = int(lw_[-1].id)
            # the adverbial is the framed clause's own, or one the parse hangs on the frame verb between the frame and
            # the framed clause ("came to pass after my father … had spoken …, / he waxed old", 2 Ne 4:12: "after" -> pass)
            gi_ = int(gov.id)
            fronted = [c for c in ck if c < ti] + [c for c in kids.get(gi_, []) if gi_ < c < ti]
            for c in fronted:
                if (by[c].deprel or "").split(":")[0] in ("advcl", "obl") and not sp.right_bare_adverb(c, by, kids):
                    lo_c, hi_c = _sub_min_max(c)
                    if hi_c == last_id and lo_c < i:
                        g7_skip = True
                        break
    if rel in ("ccomp", "csubj", "xcomp") and gov is not None and not g7_skip and (OLD_BARS or any(x is gov for x in w1))             and not (rel == "ccomp" and (gov.lemma or "").lower() in SPEECH_VERBS and direct_quote(gov, w1, w2, by, kids, t, wts=wts)):
        # SEAM_QUOTE (atu-method, folded in): the parse makes a direct quotation the ccomp of its speech
        # verb; the same complement-vs-quote test that limits the speech-frame bar limits this one. SEAM_W121: a speech
        # verb's content clause is weighed, not barred (w121 (b)); xcomp / csubj and cognition frames stay barred
        if not (rel == "ccomp" and _w121(gov, wts)):
            return "[grammar] a complement is cut from what requires it (suffered themselves to be slain)"
    # framework §2 step 2 (a), m100: a listed verb's prepositional complement (PREP_VERBS)
    if rel == "obl" and gov is not None and any(x is gov for x in w1) and required_pp(int(gov.id), by, kids) == int(t.id):
        return "[grammar] an obligatory prepositional complement is cut from its verb (put it / into the hand)"
    # the framework's noun-phrase bar covers a member that shares the first member's postmodifier
    # ("a ruler / and a king over this people", Mosiah 2:11; m99). Whether a postmodifier on the
    # last member is shared the words cannot tell ("the feelings of his heart and the Spirit of the
    # Lord") - unsplit, listed (m41)
    if rel == "conj" and t.upos in ("NOUN", "PROPN") and gov is not None and gov.upos in ("NOUN", "PROPN") \
            and any(x is gov for x in w1) \
            and sum(1 for k in kids[int(gov.id)] if (by[k].deprel or "").startswith("conj")) == 1 \
            and any((by[k].deprel or "").split(":")[0] in ("nmod", "acl") and k > int(t.id) for k in kids[int(t.id)]) \
            and not any((by[k].deprel or "").split(":")[0] in ("nmod", "acl", "amod") and k > int(gov.id)
                        for k in kids[int(gov.id)] if not (by[k].deprel or "").startswith("conj")):
        return "[undecided] a postmodifier on the last member may be shared by the first (a ruler / and a king over this people; v4)"
    # w47: "to" + verb right after a common noun may complete the noun ("a covenant / to serve him")
    # or give a purpose ("…his word, / to hear him"); the words cannot tell - unsplit, listed
    # (only a noun that is itself a dependent of the infinitive's governor: "entered into a covenant /
    # to serve"; not "yieldeth himself … into the hands of wicked men, / to be lifted up", Stan's 1 Ne 19:10)
    if first2 == "to" and len(w2) > 1 and w2[1].upos in ("VERB", "AUX") and lastw.upos == "NOUN" \
            and rel in ("advcl", "acl", "xcomp") and gov is not None and lastw.head and int(lastw.head) == int(gov.id):
        # SEAM_W135 (c), recalibrated on Omni 1:2 (atu-method: the test yields - FW-SIZE-OUTER names "…with the sword / to
        # preserve my people" open past the bound): past the bound only, the w47 reading stands aside exactly where the
        # interim purpose test opens the seam - (iii)'s exception, a preposition's object before an infinitive the parse hangs
        # on the verb. Nowhere else: an acl infinitive on the noun ("with a determination / to conquer", Alma 58:12) and
        # every line within the bound keep w47's [undecided]
        if W135 and W135_PAST and rel == "advcl" and w135_purpose_open(t, by, kids) is None:
            W135_LOG.add((CURRENT_VERSE, CURRENT_BAND, i, "w47 stands aside (purpose test opens)", lastw.form or ""))
        else:
            return "[undecided] an infinitive after a noun may complete the noun or give a purpose (v4)"
    # an adjective's complement is "to"/"that" + clause or a clause with no subject of its own
    # ("desirous / to know"); a finite clause with its own subject and another opener is an adjunct
    # on the predicate, not a complement ("am no better than ye yourselves are; / for I am also of
    # the dust", Mosiah 2:26)
    if rel in ("advcl", "acl") and gov is not None and gov.upos == "ADJ" and (
            any((by[k].form or "").lower() in ("to", "that") and (by[k].deprel or "") == "mark" for k in kids[int(t.id)])
            or not any((by[k].deprel or "").startswith(("nsubj", "expl")) for k in kids[int(t.id)])):
        # SEAM_W156 (atu-method's ruling, 2026-12-06): a that-clause after so / such + adjective is the correlative's second
        # term, not the adjective's own complement (FW-BAR-CORREL, w156 (b); CGEL pp.967, 969: an "indirect complement",
        # licensed by the degree word, not by the adjective) - so here the bar stands aside wherever W156's pair test finds a
        # so / such degree word on the adjective governing that "that", and the pair's weight (W156_W) decides. A bare
        # adjective's complement ("sure / that", "glad that") keeps the bar; sufficient / enough keep w162 (b)'s bar (score).
        # Within the outer bound only, for now: past it the bar's verdict stands - Ether 14:21 (40 syllables) would move its
        # forced split from "/ and so long had been the scene" to "/ that the whole face", because the parse hangs the
        # result clause on the first conjunct "so great" rather than on "so long" (a lever-2 parse item; with the clause on
        # "long" the seam before "and so long" lies outside the pair and stays the neutral one). Raised to atu-method
        w156a_ = w156_straddle(i, by, kids) if W156 else None
        if w156a_ and w156a_[1] == int(t.id) and (by[w156a_[0]].form or "").lower() in ("so", "such") \
                and by[w156a_[1]].head and int(by[w156a_[1]].head) == int(gov.id) and within_bound([x.form for x in w1 + w2]):
            W156_ADJ_ASIDE.add((CURRENT_VERSE or "", CURRENT_BAND or "", f"{by[w156a_[0]].form} {gov.form} / that"))
        else:
            return "[grammar] an adjective is cut from its complement (desirous to know)"
    # SEAM_FRAME_ON_LINE (default off; the 1 Nephi fold's class 3, traced): the speech-frame bar cuts a FRAME from its content,
    # so the frame verb must be on the line being cut - on the corrected 1 Ne 15:11 the quoted "If ye will not harden your
    # hearts, … surely these things shall be made known" hangs as parataxis of "remember" two lines up, and the bar barred the
    # apodosis seam "/ surely these things" inside the quotation (as at 3 Ne 10:15)
    if rel == "parataxis" and gov is not None and (gov.lemma or "").lower() in SAYKNOW             and not direct_quote(gov, w1, w2, by, kids, t, wts=wts) \
            and not _w121(gov, wts) and (not FRAME_ON_LINE or any(x is gov for x in w1)):
        # SEAM_PARA_FRAME: a frame verb whose nominal object precedes the parataxis has its complement - no bar here
        if PARA_FRAME and para_slot_filled(gov, t, by, kids):
            PARA_FRAME_LOG.add((CURRENT_VERSE or "", gov.form or "", t.form or ""))
        else:
            return "[grammar] a speech frame is cut from what it says (I say unto you, / there are)"
    if rel in ("advcl", "acl") and gov is not None and (gov.lemma or "").lower() in SAYKNOW and any(
            (by[k].form or "").lower() == "that" and (by[k].deprel or "") == "mark" for k in kids[int(t.id)]) \
            and not (PURPOSE_EXEMPT and is_purpose_that(t, by, kids)) and not _w121(gov, wts, indirect=True):
        return "[grammar] a complement is cut from what requires it"
    # an amplifier opens an added elaboration, never a defining phrase ("which should be a sign …,
    # more especially given unto those …", 1 Ne 19:10; canon §F discourse-particle amplification)
    amplified = first2 in ("especially", "even", "yea", "namely") or " ".join(
        (x.form or "").lower() for x in w2[:2]) in ("more especially", "and especially")
    # atu-nlp-wiki w47 (2026-12-02): grammar's own cues classify the clause before the [undecided]
    # bar applies. DEFINES (a bar): a "that" relative (Quirk §17.22 p.1258). DESCRIBES (a seam): a
    # perfective participle on a noun (Quirk §17.28 p.1264: "the perfective aspect cannot usually be
    # expressed" in a postmodifier - "the land / having been infested"); a which/who/whom/whose
    # relative set off by a comma, weighted -1 and [ours] (Quirk §17.22: "typical rather than
    # obligatory"; the 1830 commas are the typesetter's). a70: two line-blind readers both judging
    # the clause (v3) outrank the comma cue either way.
    if gov is not None and rel == "acl" and not amplified:
        ck = clause_key(by, kids, int(t.id))
        if "relcl" in (t.deprel or "") and first2 == "that":
            return "[grammar] a that relative defines its noun (w47; Quirk §17.22)"
        # rev 4: a w47 defining cue is never overridden by a describes call - a head led by
        # that / those / such points ahead to the clause
        # w75 group B (SEAM_HEAD_WEIGHT): w47 names only that / those / such - "these" and "same" go - and an [ours]
        # cue is a weight, not a bar
        heads = ("those", "that", "such") if HEAD_WEIGHT else ("those", "that", "these", "such")
        dets = ("that", "those", "such") if HEAD_WEIGHT else ("that", "those", "such", "same", "these")
        if (gov.form or "").lower() in heads or any(
                (by[k].form or "").lower() in dets and (by[k].deprel or "") == "det"
                for k in kids[int(gov.id)]):
            if not HEAD_WEIGHT:
                return "[ours] a head led by that / those / such is defined by its clause (w47)"
            wts.append((-2, "[ours w47] a head led by that / those / such: defined by its clause (-2)"))
        if ck in IDENTIFIED:
            return "[grammar] a relative that defines its noun (v3: both readers, a70)"
        if any((by[k].form or "").lower() == "having" and (by[k].deprel or "").startswith("aux") for k in kids[int(t.id)]):
            definite = gov.upos == "PROPN" or any(
                (by[k].form or "").lower() in ("the", "this", "that", "these", "those") or (by[k].deprel or "") == "nmod:poss"
                for k in kids[int(gov.id)] if (by[k].deprel or "").split(":")[0] in ("det", "nmod"))
            if not definite and ck not in DESCRIBED and not GROUND_OLD:
                return "[undecided] a perfective participle on an indefinite head may define or describe (w47 as re-grounded; v3)"
            amplified = True; wts.append((0, "[w47 (ii)] a perfective participle describes (definite head)"))
        elif ck in DESCRIBED:
            amplified = True; wts.append((0, "[a70 v3] both readers: describes"))
        elif COMMA_CUE and first2 in ("which", "who", "whom", "whose") and (i - 1) in by \
                and (by[i - 1].form or "") == ",":
            amplified = True; wts.append((-1, "[ours w47 (iii)] a comma + which/who relative describes (-1)"))
    if "relcl" in (t.deprel or "") and gov is not None and not amplified:
        if any((by[k].lemma or "").lower() == "it" and (by[k].deprel or "").startswith(("nsubj", "expl")) for k in kids[int(gov.id)])                 and any((by[k].deprel or "") == "cop" for k in kids[int(gov.id)]):
            return "[grammar] a cleft (it is X that) is one statement"
        if first2 in ("when", "where", "whither", "whence") and GROUND_OLD:
            return "[grammar] a relative when / where defines its noun (a day / when)"
        if first2 in ("when", "where", "whither", "whence") and clause_key(by, kids, int(t.id)) not in DESCRIBED:
            return "[undecided] a when / where relative may define or describe its noun (w47 as re-grounded; v3)"
        if not _named(gov, by, kids, i) and clause_key(by, kids, int(t.id)) not in DESCRIBED:
            return "[undecided] a relative may define its noun or describe it - the words cannot tell (v4)"
    if rel == "acl" and gov is not None and gov.upos in ("NOUN", "PRON") and not amplified and not _named(gov, by, kids, i) \
            and clause_key(by, kids, int(t.id)) not in DESCRIBED:
        # the reason names what the clause is (atu-method 2026-12-04, 1 Ne 4:17 "for this cause-- / that I might obtain": a
        # finite that-clause on "cause", not a participle) - the review list must say which kind it holds. Text only
        finite_acl = any((by[k].deprel or "") == "mark" and (by[k].form or "").lower() == "that" for k in kids[int(t.id)]) or any(
            (by[k].deprel or "").startswith(("nsubj", "expl")) for k in kids[int(t.id)])
        w96_ = finite_acl and w96_clause(int(t.id), by, kids)
        if w96_:
            W96_LOG.add((CURRENT_VERSE, (gov.form or "").lower()))     # reviewed nonrestrictive: no bar (w96)
        elif not PART_WEIGHT:
            if finite_acl:
                return "[undecided] a finite clause on a noun (a that-clause: its content or a relative) may restrict it or not - the words cannot tell (v4)"
            return "[undecided] a participle may define its noun or describe it - the words cannot tell (v4)"
        # w75 group B (SEAM_PART_WEIGHT): where the words cannot decide, a weight, not a bar
        if not w96_:
            wts.append((-2, "[undecided w60] a participle may define its noun (-2)"))
    # a63 (a), Stan 2026-12-02: a reiterated subject with an apposition ("And I, / even I, whom ye
    # call your king, / am") is a named exception to m40 - the bar does not reach it
    reiterated = rel == "appos" and gov is not None and (gov.deprel or "").startswith("nsubj") and (
        (t.lemma or "").lower() == (gov.lemma or "").lower() or first2 == "even")
    # SEAM_BARE_PRON, m105 (framework l.26, l.74 as amended by atu-method 3b7e1ec): a subject never ends a line alone -
    # the break right after the subject's head, before its aside, is a RULED bar, not m40's weight ("that Alma, / who
    # had fled" is barred; the aside's resumption "…king Noah, / repented" is the break m105 licenses). a63 (a)'s
    # reiterated subject is the named exception. m40's weight keeps only the breaks further inside the subject
    if _bp() and not reiterated and rel in ("appos", "acl") and gov is not None \
            and (gov.deprel or "").startswith(("nsubj", "csubj")) and gov.head and int(gov.head) > i:
        return "[ruling m105] a subject never ends a line alone: no break before its aside (that Alma, / who had fled)"
    def first_word(k, seen=()):
        ws = [k] if by[k].upos != "PUNCT" else []
        ws += [f for c in kids[k] if c not in seen for f in [first_word(c, seen + (k,))] if f is not None]
        return min(ws) if ws else None
    anc, seen = (None if reiterated else t), set()
    while anc is not None and int(anc.id) not in seen:
        seen.add(int(anc.id))
        # INSIDE a subject: the subject begins before the break. A break before the subject's first
        # word is the clause's own edge ("…beheld the things …, / he did fear", 1 Ne 16:27), not m40
        # m97: a fronted object before its verb is treated as a subject is
        fronted_obj = (anc.deprel or "").startswith(("obj", "iobj")) and anc.head and int(anc.id) < int(anc.head)
        if ((anc.deprel or "").startswith(("nsubj", "csubj")) or fronted_obj) and anc.head and int(anc.head) > i \
                and (first_word(int(anc.id)) or i) < i \
                and not (M40_FINITE and (anc.deprel or "") == "nsubj:outer"
                         and nonfinite_head(by.get(int(anc.head)), by, kids)):
            # atu-method m93: inside a subject, the bar holds between two coordinated members and
            # before a bare member; it is the -2 weight only at an apposition, a relative w47 classes
            # as describing, and between members of a series of three or more (w48)
            series3 = rel == "conj" and gov is not None and sum(
                1 for k in kids[int(gov.id)] if (by[k].deprel or "").startswith("conj")) >= 2
            # SEAM_HEAVY_PAIR, m127 (Stan 2026-12-04, "M127 - yes it may"; framework l.32 exception + step 2 (c)): two
            # coordinated members of the subject itself, each carrying a clause of its own (a relative or participle
            # clause hung on it), may part before the second member - "the things which he saw and heard, / and also
            # the things which he read in the book" (1 Ne 1:19). A licensed seam the weights decide: neither m40's bar nor
            # its weight. Keyed to the members' clauses, never to "and also"; a pair with a bare member stays barred
            # (Jacob 6:9, 3 Ne 20:24); a series of three or more keeps m93's weight (Mosiah 2:40, Alma 35:14, 60:3);
            # m105's bar before the verb is a different seam and stands
            def _coord_before(k):
                j = k - 1
                while j in by and by[j].upos == "PUNCT":
                    j -= 1
                return j in by and by[j].upos == "CCONJ"

            def _own_clause(k):
                return any((by[c].deprel or "").split(":")[0] in ("acl",) for c in kids.get(k, []))
            if HEAVY_PAIR and rel == "conj" and anc is gov and not series3 \
                    and not any((by[k].deprel or "").startswith("conj") for k in kids.get(int(t.id), [])) \
                    and _own_clause(int(gov.id)) and _own_clause(int(t.id)) \
                    and not any((by[k].deprel or "").startswith(("nsubj", "csubj")) and k != int(gov.id)
                                for k in kids.get(int(gov.head), [])) \
                    and not _coord_before(first_word(int(gov.id)) or int(gov.id)):
                # (atu-method's verdict, 2026-12-04, Mosiah 15:22) the pair's first member must BE the verb's one
                # subject, and open the coordination: a verb with a second subject, or a coordinator just before the
                # first member, means the pair is the tail of a longer one ("the resurrection of all the prophets, /
                # and all those ..., / or all those ...", a three-member series inside the of-phrase - m93's site)
                HEAVY_PAIR_REACH.add((CURRENT_VERSE, f"{gov.form} … / {t.form}"))
                wts.append((0, "[ruling m127] a heavy subject pair: each member carries its own clause (licensed, weighed)"))
                break
            soft = rel == "appos" or (rel == "acl" and gov is not None and (
                _named(gov, by, kids, i) or clause_key(by, kids, int(t.id)) in DESCRIBED
                or any((by[k].form or "").lower() == "having" for k in kids[int(t.id)]))) or series3
            if M40_MODE == "bar" or (M40_MODE == "m93" and not soft):
                return "[ours m40] inside a subject whose verb is still to come"
            wts.append((W["m40"], f"[ours m40] inside a subject whose verb is still to come ({W['m40']})"))
            break
        anc = by.get(int(anc.head)) if anc.head else None
    return None


def _opener(k, by, kids, span):
    """(token id, word, role) of the first word of unit k, past punctuation and k's own coordinator.
    role is "head" when the unit opens on its head ("having …"), else the opener's relation."""
    lo, hi = span[k]
    for j in range(lo, hi + 1):
        x = by.get(j)
        if x is None or x.upos == "PUNCT":
            continue
        if (x.deprel or "").split(":")[0] == "cc" and x.head and int(x.head) == k:
            continue
        return j, (x.form or "").lower(), ("head" if j == k else (x.deprel or "").split(":")[0])
    return None


def parallel_member(v, a, o, h, rel, by, kids, span):
    """Matrix D4 (atu-nlp-wiki boundary-decision-matrix): "the second side repeats a head, subordinator
    or frame of the first in the same function". The unit opening at the seam and an earlier unit whose
    opener lies on the first side [a, o) must (1) be sisters in the same relation - same head, same
    deprel - so a word in two functions never matches (complement that / purpose that; sentence For /
    reason for), and (2) open with the same word in the same role: the unit's own head ("having … /
    having …"), its subordinator (mark) or its preposition (case). A coordinated pair is not its own
    parallel (m37 (c)): a member joined by and / or / nor is left to the series test above; an
    asyndetic member, held to its sister only by the repeated word, counts."""
    if rel in ("pred", "root") or not by[h].head or int(by[h].head) not in by:
        return None
    oh = _opener(h, by, kids, span)
    if not oh or oh[2] not in ("head", "mark", "case") or oh[1] in ("and", "but", "or", "nor"):
        return None
    if any((by[c].deprel or "").split(":")[0] == "cc" for c in kids[h]):
        return None
    g = int(by[h].head)
    if rel == "conj":
        sis = [g] + [k for k in kids[g] if k < h and (by[k].deprel or "").startswith("conj")]
    else:
        sis = [k for k in kids[g] if k < h and (by[k].deprel or "") == (by[h].deprel or "")]
    # w60 (i): the twin is the unit just before - B starts at the token after A ends, with nothing
    # between but punctuation, which decides nothing (framework: zero force); the two fill the same
    # slot (not "by night, / by the means of their cords") and both or neither name a participant
    # (not "contend with the Nephites / with great strength": opponent and manner are two functions)
    for k in sis:
        ok = _opener(k, by, kids, span)
        if not (ok and ok[1] == oh[1] and ok[2] == oh[2] and id(by[ok[0]]) in v.off
                and a <= v.off[id(by[ok[0]])] < o):
            continue
        last = max(j for j in range(span[k][0], span[k][1] + 1) if j in by and by[j].upos != "PUNCT")
        gap = [by[j] for j in range(last + 1, oh[0]) if j in by]
        if any(x.upos != "PUNCT" for x in gap):
            continue
        if slot_of(k, by, kids) != slot_of(h, by, kids):
            continue
        # [ours] (atu-nlp-wiki on 8839848: accepted inside the D4 row as a coarse proxy for "a shared
        # word in two functions is not a match"; two non-participant phrases of different roles -
        # manner vs instrument - will over-match: note them when seen)
        if oh[2] == "case" and bool(bm._participant(by[k])) != bool(bm._participant(by[h])):
            continue
        return oh[1]
    return None


D4_SAMEWORD = os.environ.get("SEAM_D4_SAMEWORD", "0") == "1"


W84_PARTS = set(os.environ.get("SEAM_W84_PARTS", "member").split(",")) if os.environ.get("SEAM_W84", "0") == "1" else set()


def _cat(x):
    """w84 membership: the category a conjoin shares with its fellow members - nominal, adjectival, verbal, else its tag."""
    u = x.upos or ""
    return "N" if u in ("NOUN", "PROPN", "PRON", "NUM") else "V" if u in ("VERB", "AUX") else u


def _w84_series(h, hh, by, kids):
    """The series the conj unit h belongs to (w84 (1), Quirk §13.82): the conjoins under hh of h's own category, hh itself
    when it shares it, and their own conj children of that category ("firm / and steadfast" under "firm") - never a
    conjoin of another category ("like unto this valley, firm and steadfast, and immovable": the noun is no member of the
    adjectives' series, 1 Ne 2:10)."""
    c = _cat(by[h])
    mem = [k for k in kids.get(hh, []) if (by[k].deprel or "").startswith("conj") and _cat(by[k]) == c]
    if _cat(by[hh]) == c:
        mem.append(hh)
    for k in list(mem):
        if k != hh:
            mem += [j for j in kids.get(k, []) if (by[j].deprel or "").startswith("conj") and _cat(by[j]) == c and j not in mem]
    mem = sorted(set(mem))
    # (retired 2026-12-04, atu-method / the wiki's w89-w90 third audit: the missing-determiner cut is rejected - a missing
    # determiner never closes a group. The audited group test - first member with a determiner, a run without, the run's
    # last member with a postmodifier, the next with its own determiner - is built only when atu-method relays it)
    return mem


def series_member(h, rel, by, kids, span):
    """w60 (ii): the unit at the seam is the third or later of a run of sister units of the same type
    (same head, same relation, same opener role and slot), each starting where the one before ends,
    with at most a coordinator between - coordinated or not. Not for conj, which the S-b series test
    above counts."""
    if rel in ("pred", "root", "conj") or not by[h].head or int(by[h].head) not in by:
        return False
    oh = _opener(h, by, kids, span)
    if not oh or oh[2] not in ("head", "mark", "case"):
        return False
    g = int(by[h].head)
    run = sorted(k for k in kids[g] if k <= h and (by[k].deprel or "") == (by[h].deprel or ""))
    chain, nxt = [h], h
    for k in reversed(run[:-1] if run and run[-1] == h else run):
        ok = _opener(k, by, kids, span)
        if not ok or ok[2] != oh[2] or slot_of(k, by, kids) != slot_of(h, by, kids):
            break
        # D4 "in the same function": members opened by a preposition or subordinator share that word;
        # a shared relation alone is not a match (Mosiah 18:28: impart "of their substance" / "of their
        # own free will" / "to those priests" are partitive, manner and recipient - atu-nlp-wiki on
        # w59). Measured behind SEAM_D4_SAMEWORD until atu-method's over-merge audit.
        if D4_SAMEWORD and oh[2] in ("mark", "case") and ok[1] != oh[1]:
            break
        last = max(j for j in range(span[k][0], span[k][1] + 1) if j in by and by[j].upos != "PUNCT")
        start = _opener(nxt, by, kids, span)[0]
        if any(by[j].upos != "PUNCT" and (by[j].deprel or "").split(":")[0] != "cc" for j in range(last + 1, start) if j in by):
            break
        chain.append(k); nxt = k
    return len(chain) >= 3


def d4w(t, pair=True):
    """D4's weight by register (matrix D4 row; m47, w37): +2 in a heightened speech span, else +1.
    atu-method m102: the +2 applies to a PAIR only; a series stays +1 under w48 (a weight, not a hold)."""
    return 2 if pair and D4_REGISTER and getattr(t, "register", None) == "HEIGHTENED" else 1


PAIR_N = int(os.environ.get("SEAM_PAIR_N", "0"))        # m106 (a): OFF after both audit lenses failed 35a8d00 (atu-method eae275f); 6 = the measured bound
PAIR_A67 = os.environ.get("SEAM_PAIR_A67", "1") == "1"   # m107 (open for Stan): 1 = two verbs that each carry their own complement do not join
PAIR_LOG = []
PAIR_N_SAVED = 0
# m108 design space, measurement only (default V0 = the audited rule): V1 the literature's closed class at
# any size, otherwise the size bound alone; V2 = V1 plus m107's forced split for both-complement pairs
PAIR_VARIANT = os.environ.get("SEAM_PAIR_VARIANT", "V0")
# the wiki's closed class (w63, wiki/seam.md): Hopper go / come / stand / sit / try; de Vos go / sit / come;
# the Hebrew grammars' return, add, hasten, rise (early)
PAIR_CLOSED = {"go", "come", "stand", "sit", "try", "return", "add", "hasten", "rise", "arise"}
# A default-off switch from the gate of 2026-12-06 (ledger GATE_20261206_ENGINE_MISREADS class (v)) reads FW-WT-PAIR (1): "a
# bare first verb from the closed pseudo-coordination list ..., with nothing between and and the second verb, at any size".
# (SEAM_PAIR_BARE, class (iv)'s stricter "bare", is retired: atu-method b1d7811 settled FW-WT-PAIR as "A first verb is bare
# when nothing of its own follows it but a particle or adverb, anywhere in its phrase (m108 V2 as ruled)" - the shipped V1 / V2
# test - so 1 Ne 8:22 "did come forth, and commence", Alma 8:32, 17:34 and 19:5 join; 3 Ne 19:31 stays split.)
#  SEAM_PSEUDO_COORD (atu-nlp-wiki w150 (a) + w151 (a), audited; atu-method build order 8): "inside a chain of three or
#      more verbs, a pseudo pair (m108 V2's bare closed-class first verb + the next verb) is one member of the chain: rule
#      (1) acts at that seam as for a pair, as a weight, not a bar (w65), and the other members are weighed alike with the
#      pair counted as one, as w144 (a) counts a nested group." pair_site (1) needs exactly two members, so a pseudo pair at
#      the head of a longer chain was left to the weights, and a67 / W48_CLAUSE (a) split it ("the servant went and did as
#      the Lord had commanded him, and brought other servants", Jacob 5:70). Under the switch: (a) at the pseudo pair's
#      seam the weight PSEUDO_W (the threshold itself: "at any size", so no pressure takes it unless the outer bound
#      forces the split) - the same weight at a two-member pseudo pair, whose shipped join acts only after the layout and
#      only where the joined line is the pair itself (3 Ne 25:6 "lest I come / and smite the earth with a curse" split
#      once the line before it changed). NOT BUILT: w150's "the other members are weighed alike with the pair counted as
#      one". Taking the pair's second verb out of the series count fed CONJ_CLAUSE class (a)'s "short pair a clause
#      conjunct has left" (-2) and split Jacob 5:7 "go and pluck the branches / from a wild olive tree" (measured); the
#      series count has to read the pair as one member (w144 (a)'s nested group), not as a member gone. The bare
#      test is m108 V2's (_closed_bare, pair_site's own); *arise* stays on PAIR_CLOSED (w151 (a): 1 Ne 17:7 "I arose and
#      went up into the mountain" is a closed-class pair).
PSEUDO_COORD = os.environ.get("SEAM_PSEUDO_COORD", "0") == "1"
PSEUDO_LOG = set()     # (verse, "first / second") - every pseudo-pair seam the weight reached
PSEUDO_W = THRESHOLD
#  SEAM_W156 (atu-nlp-wiki w156 (b) + w154 (a), carried at atu-method 9ef1cad in FW-BAR-CORREL: "For so … that and such … that
#      this is a weight, not a bar … below the outer bound the result clause joins its degree word by default, weighed by
#      length; past the bound the seam before that is open where both parts predicate and close (w134 (a)'s test). Hel 6:17
#      so long … / that they had not been stirred up (about 33 syllables) joins by default. … sufficient or enough + a result
#      or purpose that-clause is a correlative of the same kind, taking so … that's force: Mosiah 4:24 sufficient, that ye
#      remain from day to day stays on one line, Stan's line"; atu-method ledger CORREL_SO_ADV_MISS). The comparison bar in
#      grammar_bar read the degree word only right before the seam ("so great / that"), so "so long with the riches of the
#      world / that" (Hel 6:17) was no correlative at all and the 25-word proxy's forced split took it. Under the switch:
#      (1) the pair is read from the tree, not the line end (w156_site): the clause's governor IS the degree word, or the
#          degree word modifies it directly - so + a gradable head, such + its noun, sufficient / enough as the head or its
#          argument; an anaphoric or connective so ("if it so be that", "even so", "so I would that") is none, and a purpose
#          that-clause whose governor the degree word does not touch is none (Alma 49:4 "that they might take effect",
#          Ether 13:7);
#      (2) at such a seam - one that separates the degree word from its result clause, up to and including the seam before
#          "that"; a seam inside the result clause follows that clause's own rules (atu-method's ruling on 6903d9c) - the
#          comparison bar stands aside for the weight W156_W (sized by FW-KEEP-CEIL below: weighed by length, the band
#          pressure against it, so an average motivated seam overcomes it within the bound); a line within the bound (35 syllables, FW-SIZE-OUTER; 35 is within) that holds the pair
#          is not force-split by the 25-word proxy - it keeps the top pressure, as W102 has it, so its other seams are still
#          weighed (Hel 6:17, 29 words / 33 syllables, joins);
#      (3) past the bound the seam is open where outer_open finds both parts closed (w134 (a)), and the weight leans against
#          it there: it yields to a neutral open seam (FW-SIZE-OUTER, w102 (5), "a seam a weight leans against yields to a
#          neutral one"), as a join-default does.
#      sufficient / enough … that is no weight: w162 (b) (Stan 2026-12-06, "sufficent that/enough that feel unbreakable to
#      me"; FW-BAR-CORREL) keeps the comparison bar on it at any length, within the bound and past it (score).
#      The within-bound exemption from the 25-word proxy stays until the bound is reconciled (atu-method). The other
#      correlative pairs (so many … as, better … than) keep the bar.
W156 = os.environ.get("SEAM_W156", "0") == "1"
# FW-KEEP-CEIL (w114 (a), atu-method's ruling on 6903d9c: -5 against a threshold of 5 acts as a bar, w65). The engine's
# length cost is the band pressure (at most 3 below the bound; a W156 line within the bound keeps that top cost). An average
# motivated clause seam - the pair's own S-a seam (3) with one motivation (+1) - clears the threshold only where
# 4 - W + 3 >= 5, so W <= 2: at 5, 4 or 3 no length within 35 syllables overcomes the weight. At 2 the release point is the
# top length cost (read-aloud past 13 counted words, silent past 19). Measured on every W156 seam in the corpus (raw scores
# -1..4; the 8 motivated seam-scorings average 2.5, mostly phrase seams), no site is overcome at 2 in the layout (Alma 1:5's
# "/ that many did believe" is, scored on its input line alone, where D4's repeated opener fires; the layout joins the
# frame line first and the opener no longer repeats). At 1 the must-find Hel 6:17 breaks. The gold pilot sets the size (w113)
W156_W = int(os.environ.get("SEAM_W156_W", "2"))
W156_TAG = "[FW-BAR-CORREL, w156 (b)]"
W156_LOG = set()       # (verse, band, "degree … / that …", "below" | "past"): every w156 seam scored in a run's layout
W156_FREED = set()     # (verse, band): a line within the bound the proxy would have force-split, kept at the top pressure
W156_ADJ_ASIDE = set() # (verse, band, "so ADJ / that"): the adjective-complement bar stood aside for the pair's weight
_W156_DEG = {"so", "such", "sufficient", "enough"}


def _w156_gradable(g, by, kids):
    """A head so can grade: an adjective, adverb or numeral, a quantifier (many, much, few), or a participle used as one -
    passive or adjectival ("so hardened that they would not look", Alma 33:20) - never a finite verb ("so shine", 3 Ne
    12:16: so of manner)."""
    x = by[g]
    if x.upos in ("ADJ", "ADV", "NUM") or (x.form or "").lower() in ("many", "much", "few"):
        return True
    return x.upos == "VERB" and ("VerbForm=Part" in (getattr(x, "feats", "") or "") or any(
        (by[c].deprel or "") in ("aux:pass", "cop") for c in kids.get(g, [])))


def w156_site(i, by, kids):
    """SEAM_W156: does the seam at token i open the that-clause of a degree correlative (so / such / sufficient / enough
    … that; FW-BAR-CORREL, w156 (b), w154 (a))? (degree word id, clause head id) or None. The seam opens on the clause's
    mark "that" (adverbs before it allowed: "even that"). The clause is its governor G's adverbial, content or adnominal
    clause (advcl, ccomp, acl) - never its subject ("if it so be that": a csubj of so-be). The degree word D stands before
    the seam and IS G, or modifies G directly:
      so      - G's advmod, before G with nothing but adverbs between, G gradable ("so long … that", Hel 6:17; "so
                exceedingly astonished that", 3 Ne 1:17); so as G itself is anaphoric in this corpus ("so be that") and
                is no degree word;
      such    - G itself, or premodifying G, its noun (amod / det, only adjectives and adverbs between: "such exceedingly
                great speed that", Hel 1:19);
      sufficient / enough - G itself ("my grace is sufficient for the meek, that", Ether 12:26), or G's object, modifier
                or oblique ("have sufficient, that ye remain", Mosiah 4:24; "sufficient strength that", Ether 15:28)."""
    j = i
    while j in by and by[j].upos == "ADV" and (by[j].form or "").lower() != "that":
        j += 1
    m = by.get(j)
    if m is None or (m.form or "").lower() != "that" or (m.deprel or "") != "mark" or not m.head:
        return None
    c = int(m.head)
    if c not in by or (by[c].deprel or "").split(":")[0] not in ("advcl", "ccomp", "acl") or not by[c].head:
        return None
    g = int(by[c].head)
    if g not in by:
        return None
    for d in sorted(k for k in by if k < i):
        f = (by[d].form or "").lower()
        if f not in _W156_DEG:
            continue
        dh = int(by[d].head) if by[d].head and str(by[d].head).isdigit() else 0
        dr = (by[d].deprel or "").split(":")[0]
        between = [by[x] for x in range(d + 1, g) if x in by]
        if f == "so":
            ok = dh == g and dr == "advmod" and d < g and all(x.upos == "ADV" for x in between) \
                and _w156_gradable(g, by, kids)
        elif f == "such":
            ok = d == g or (dh == g and dr in ("amod", "det") and d < g and all(x.upos in ("ADJ", "ADV") for x in between))
        else:
            ok = d == g or (dh == g and dr in ("obj", "amod", "advmod", "obl", "nsubj"))
        if ok:
            return d, c
    return None


def w156_straddle(i, by, kids):
    """SEAM_W156: the degree correlative a seam at token i would divide - (degree word, clause head, mark) - or None. Only
    the seams that separate the degree word from its result clause carry the pair's weight: those after the degree word, up
    to and including the seam before the clause's mark (FW-BAR-CORREL: the first term separated from its second). So a
    coordinated degree member inside the first term is inside the pair - 1 Ne 7:8 "ye are so hard in your hearts, / and so
    blind in your minds, / that ye have need" (Stan 2026-12-06, one ATU: the clause hangs on "hard"; "so blind" is hard's
    conjunct, a second degree member of the same first term, not an interjection by structure). A seam INSIDE the result
    clause follows that clause's own rules (atu-method's ruling on 6903d9c), and a clause of the result clause's own keeps
    its seam (Alma 49:4 "/ that they might take effect")."""
    for m, x in by.items():
        if m < i or (x.form or "").lower() != "that" or (x.deprel or "") != "mark":
            continue
        r = w156_site(m, by, kids)
        if r and r[0] < i:
            return r[0], r[1], m
    return None


def _closed_bare(r, h, by, kids, shared=frozenset()):
    """m108 V2 (FW-WT-PAIR (1) as settled, atu-method b1d7811): r is a bare first verb of the closed class for its conjunct h -
    its lemma on PAIR_CLOSED, nothing of its own after it but a particle or adverb, anywhere in its phrase (the walk reads the
    verb's own dependents that follow it, whole - 3 Ne 19:31 "went again a little way off / and prayed" is not bare; its
    dependents before it by their own relation only), and nothing between h's coordinator and h. shared: advcls the pair
    shares (SEAM_V2_SHARED), left out of the first verb."""
    if (by[r].lemma or "").lower() not in PAIR_CLOSED:
        return False
    ccs = [c for c in kids.get(h, []) if (by[c].deprel or "") == "cc"]
    if not ccs:
        return False
    cc_h = min(ccs)
    ok_rel = ("nsubj", "aux", "cc", "punct", "compound", "advmod", "expl", "mark")
    # atu-method's batch-5 verdict: the walk reads the verb's OWN dependents that FOLLOW it - the subject's dependents
    # are not the verb's ("whole subtree" lost Alma 44:23 and Hel 16:1). Dependents before the verb are checked by
    # their own relation only
    pre = [c for c in kids.get(r, []) if c < r and (by[c].deprel or "").split(":")[0] != "conj" and c not in shared]
    sub, stack, seen_ = list(pre), [c for c in kids.get(r, []) if c > r and (by[c].deprel or "").split(":")[0] != "conj"
                                     and c not in shared], set()
    while stack:
        c = stack.pop()
        if c in seen_:
            continue
        seen_.add(c); sub.append(c)
        stack += [d for d in kids.get(c, []) if (by[d].deprel or "").split(":")[0] != "conj"]
    return not any((by[c].deprel or "").split(":")[0] not in ok_rel for c in sub) \
        and not any(j in by and by[j].upos != "PUNCT" for j in range(cc_h + 1, h))


def _pseudo_second(h, by, kids):
    """SEAM_PSEUDO_COORD: h is the second verb of a pseudo pair - the conjunct right after a bare closed-class first verb at
    the head of its chain (w150 (a)), in a chain of any length; (root, chain) or None."""
    if not PSEUDO_COORD or h not in by or not (by[h].deprel or "").startswith("conj") or by[h].upos not in ("VERB", "AUX"):
        return None
    r_, ch_ = _chain(h, by, kids)
    later_ = [m for m in ch_ if m != r_]
    if not later_ or later_[0] != h or by[r_].upos not in ("VERB", "AUX"):
        return None
    if any((by[c].deprel or "").split(":")[0] in ("nsubj", "csubj", "expl") for c in kids.get(h, [])):
        return None
    return (r_, ch_) if _closed_bare(r_, h, by, kids) else None


# SEAM_W157 (default off; atu-nlp-wiki w157 (b), entry audited 700721a; carried into atu-method's FW-SEAM-SC at 82ff93e;
# ledger CORRECTIVE_NOT_BUT_GAP and NOT_LINE_BAR_TOO_WIDE). FW-SEAM-SC: "A corrective *not X, but Y* that restates a
# constituent already in its clause is an S-c aside, and its two halves are one unit: the *but* seam inside it is held by a
# join weight below the outer bound, not a bar (w65) ... Past the bound w134 (a) holds unqualified and no seam opens before
# the aside". Additive "not … alone / only … but" and first-mention "not … but" keep their present typing.
#  The site (w157_sites): a "not" (advmod) before its head H, H nominal or adjectival and no clause of its own (no subject,
#  no copula: a phrase, not a predicate - "seek not to counsel", "rejoiceth not in iniquity" hang it on a verb, "I am not
#  angry, but do rejoice" (Alma 61:9) on a copular head; none is a site), H with a later conjunct C whose own
#  coordinator is "but" - the repudiatory pair (Quirk §13.32 p.935, §13.33 p.936). It RESTATES when an earlier sister phrase
#  stands before the "not" with the same relation, the same governor and the same preposition (Hel 3:33 "enter into the
#  church -- not into the church of God, but into the hearts …"; Alma 48:16 "glory in it; not in the shedding of blood";
#  Alma 36:4 "know of myself -- not of the temporal", and its second pair, conj on the first, "not of the carnal mind" after
#  "of the spiritual"). A verbless not-phrase the parse hangs as an apposition is a restatement by its relation (Quirk
#  §17.65): an appos restates its own governor, a parataxis an earlier nominal of its governor's with the same preposition
#  (3 Ne 3:7 "brethren … -- not our slaves" appos on "brethren"; 2 Ne 3:5 "raise up a righteous branch …; not the Messiah",
#  parataxis on "raise", restating the object). Additive (out): a restrictive focusing subjunct inside the not-phrase -
#  only, alone, merely, solely, simply, exclusively (Quirk §8.116: "not only … but") - Alma 26:28 "not upon the mercies of
#  the world alone", 2 Ne 3:11 "not to the bringing forth my word only". First-mention (out by the test): no earlier sister
#  (Hel 6:24 "tried, not according to the laws"; Alma 26:26 "into the wilderness not with the intent": another preposition).
#  Under the switch: (a) the seam before the "not" is typed S-c (it replaces S-h / S-a / S-b there); (b) the "but" seam
#  takes the join weight W157_W (the threshold) while the line being split is within the outer bound, 35 syllables (35
#  within; FW-SIZE-OUTER; the same count as OUTER_ATU's); past the bound no weight; (c) NOT_LINE_BAR_TOO_WIDE: grammar_bar's
#  stranded-negator ruling ("understood me / not", seam.md) stands aside at a restating site's "not" - the not-phrase opens
#  its own constituent after a complete earlier sister, so it is no negator stranded from its verb; past the bound the
#  seam before the aside stays closed (w134 (a): "no seam opens before the aside"). The bar is NOT narrowed elsewhere: at a
#  first-mention or postposed site nothing but punctuation tells "should be tried, not according to" (a constituent
#  negator) from "That thou appear not unto men" (a postposed verb negator the parse hangs on the noun), so the bar keeps
#  both (Jacob 4:10, Alma 60:36, Hel 6:24 and Alma 26:26 stay must-finds for it)
W157 = os.environ.get("SEAM_W157", "0") == "1"
W157_W = THRESHOLD
W157_LOG = set()       # (verse, band, part, text) - every seam the switch typed, weighed or freed
W157_NOMINAL = ("NOUN", "PROPN", "PRON", "ADJ", "NUM")
W157_RESTRICTIVE = {"only", "alone", "merely", "solely", "simply", "exclusively"}
W157_CORE = ("obj", "iobj", "obl", "nsubj", "nsubj:pass", "xcomp")


def w157_sites(by, kids):
    """SEAM_W157: {not id: (H, C, but id, restated sister id)} - every restating corrective not X, but Y in the tree."""
    out = {}
    for k, t in by.items():
        if (t.form or "").lower() != "not" or (t.deprel or "").split(":")[0] != "advmod" or not t.head:
            continue
        H = int(t.head)
        if H not in by or H < k or by[H].upos not in W157_NOMINAL:
            continue
        if any((by[c].deprel or "").split(":")[0] in ("nsubj", "csubj", "expl", "cop") for c in kids.get(H, [])):
            continue                                  # a clause of its own ("I am not angry, but do rejoice"): clausal negation
        cb = next(((c, b) for c in sorted(kids.get(H, [])) if c > H and (by[c].deprel or "").startswith("conj")
                   for b in kids.get(c, []) if (by[b].form or "").lower() == "but" and (by[b].deprel or "") == "cc"), None)
        if cb is None:
            continue
        C, B = cb
        if any(j in by and (by[j].lemma or by[j].form or "").lower() in W157_RESTRICTIVE for j in range(k + 1, B)):
            continue                                  # additive "not … only / alone … but" (Quirk §8.116)
        G = int(by[H].head) if by[H].head else 0
        cw = _case_word(H, by, kids)
        sis = [e for e in kids.get(G, []) if e != H and e < k and (by[e].deprel or "") == (by[H].deprel or "")
               and _case_word(e, by, kids) == cw]
        rel = (by[H].deprel or "").split(":")[0]
        if not sis and rel == "appos" and G in by and G < k and by[G].upos in W157_NOMINAL and _case_word(G, by, kids) == cw:
            sis = [G]
        if not sis and rel == "parataxis" and G in by:
            sis = [e for e in kids.get(G, []) if e < k and by[e].upos in W157_NOMINAL and (by[e].deprel or "") in W157_CORE
                   and _case_word(e, by, kids) == cw]
        if sis:
            out[k] = (H, C, B, max(sis))
    return out


PAIR_OUT = ("cc", "punct", "conj")


def _member_set(k, by, kids):
    """The token ids of a member: its head and all it governs, less its coordinator, punctuation and the
    pair's other member (a conj directly under it)."""
    out, stack = {k}, [c for c in kids.get(k, []) if (by[c].deprel or "").split(":")[0] not in PAIR_OUT]
    while stack:
        j = stack.pop(); out.add(j)
        stack += kids.get(j, [])
    return out


def _member_words(k, by, kids):
    """atu-method eae275f (3): a member's words are its head and everything it governs - subject,
    auxiliary, copula, subordinator included - less its coordinator and the pair's other member."""
    out, stack = {k}, [c for c in kids.get(k, []) if (by[c].deprel or "").split(":")[0] not in PAIR_OUT]
    while stack:
        j = stack.pop(); out.add(j)
        stack += [c for c in kids.get(j, []) if (by[c].deprel or "").split(":")[0] != "conj" or j != k]
    return sum(1 for j in out if by[j].upos != "PUNCT")


def _chain(k, by, kids):
    """The whole coordination k belongs to: its root (followed up through conj) and every conj below."""
    # a conjunct with a subject of its own is a new clause, not a member of this coordination ("and he
    # came / and stood before me": "came" opens its own clause, 1 Ne 8:5; "and also … they should give
    # thanks" is not a third member of "observe … and keep", 18:23)
    own_subj = lambda j: any((by[c].deprel or "").split(":")[0] in ("nsubj", "csubj", "expl") for c in kids.get(j, []))
    r = k
    while (by[r].deprel or "").split(":")[0] == "conj" and not own_subj(r) and by[r].head and int(by[r].head) in by:
        r = int(by[r].head)
    out, stack = [r], [r]
    while stack:
        j = stack.pop()
        for c in kids.get(j, []):
            if (by[c].deprel or "").split(":")[0] == "conj" and not own_subj(c):
                out.append(c); stack.append(c)
    return r, sorted(out)


_COMPL = ("obj", "iobj", "obl", "ccomp", "xcomp")


def pair_site(by, kids, span, i):
    """atu-method m106 as audited (eae275f): '<first> n1 / <second> n2' when a break before token i is
    the seam before the second member of a real pair; else None.
    (1) exactly two members in the whole conj chain - a series belongs to w48 (1 Ne 2:4);
    (2) the second has no subject of its own and is not a gapped clause (3 Ne 11:22 "and there shall be
        no disputations"; 2 Ne 13:5), and both are the same part of speech (1 Ne 22:24 reign / might);
    (3) both within PAIR_N words, counted whole;
    (4) only at the seam before the second member's first word (1 Ne 22:14);
    m107 guard (PAIR_A67): no join when both verbs carry an object, oblique or clausal complement,
    unless the first is a motion or posture verb ("came and stood before me", 1 Ne 8:5)."""
    if i not in by:
        return None
    h, _by, _kids, _span = _unit_head_of(i, by, kids, span)
    if h is None or (by[h].deprel or "").split(":")[0] != "conj":
        return None
    # SEAM_W131 (1): or / nor as and; a nested coordination is read by its coordinators (_coord_group)
    r, chain = _coord_group(h, by, kids)
    if len(chain) != 2 or chain[1] != h:
        return None
    if not any((by[c].form or "").lower() in (_PAIR_CC if W131 else ("and",)) and (by[c].deprel or "") == "cc"
               for c in kids.get(h, [])):
        return None
    first = min(j for j in range(span[h][0], span[h][1] + 1) if j in by and by[j].upos != "PUNCT")
    if first != i:
        return None
    if any((by[c].deprel or "").split(":")[0] in ("nsubj", "csubj", "expl", "orphan") or (by[c].form or "").lower() == "there"
           for c in kids.get(h, [])):
        return None
    pos = lambda x: "V" if x.upos in ("VERB", "AUX") else x.upos
    if pos(by[r]) != pos(by[h]):
        return None
    # eee01f6 (5): a misparse guard - "did so … / and filled" (3 Ne 18:9: "do" is the first member), and a
    # pair hung as xcomp / ccomp under a verb that is itself a likely member (2 Ne 13:12 err / cause;
    # 3 Ne 18:22 come / suffer)
    if (by[r].lemma or "").lower() == "do":
        return None
    g = by.get(int(by[r].head)) if by[r].head else None
    # F5 (w83 / FW-SEAM-SA: "every rule that reads the parse's coordination tests the conjunct's own subject"): with
    # SEAM_CONJ_CLAUSE a clause conjunct is no member, so neither the governor's own clause-conjunct label nor a clause
    # conjunct under it makes the governor "a likely member" (Alma 19:5: "and some say …" under "would")
    # SEAM_PAIR_HOST (B3, 3 Ne 6:4 traced) reads the same with the W48_CLAUSE (b) own-subject test, whatever CONJ_CLAUSE says
    # ("and the twenty and sixth … years passed away" is a clause, which does not make 'began' a member)
    is_mem = lambda k: (by[k].deprel or "").split(":")[0] == "conj" and not (CONJ_CLAUSE and sp.clause_conjunct(k, by, kids)) \
        and not (PAIR_HOST and _own_subject_raw(k, by, kids))
    if (by[r].deprel or "").split(":")[0] in ("xcomp", "ccomp") and g is not None and (
            is_mem(int(g.id)) or any(is_mem(c) for c in kids.get(int(g.id), []))):
        return None
    # (3): no finite subject anywhere in the second member ("but he awaketh and behold he is faint", 2 Ne 27:3)
    # SEAM_PAIR_OWN_SUBJ (B1): the conjunct's OWN subject only - a relative, purpose or content clause inside the member
    # keeps its subject ("went forth and began to preach … which the Lord had given them", Alma 8:32)
    if (_conj_own_subject(h, by, kids) if PAIR_OWN_SUBJ else
            any((by[j].deprel or "").split(":")[0] in ("nsubj", "csubj", "expl") for j in _member_set(h, by, kids) if j != h)):
        return None
    # (2): adjacency - the first member's own words end directly before the second's coordinator
    m1 = [j for j in _member_set(r, by, kids) if by[j].upos != "PUNCT"]
    cc_h = min(c for c in kids.get(h, []) if (by[c].deprel or "") == "cc")
    if not m1 or any(j in by and by[j].upos != "PUNCT" for j in range(max(m1) + 1, cc_h)):
        return None
    # m107 as ruled: "lay" with an object is not posture ("lay snares and catch fowls", Ether 2:2)
    motion = (by[r].lemma or "").lower() in PAIR_MOTION and not (
        (by[r].lemma or "").lower() == "lay" and any((by[c].deprel or "").split(":")[0] == "obj" for c in kids.get(r, [])))
    both_compl = pos(by[r]) == "V" and all(
        any((by[c].deprel or "").split(":")[0] in _COMPL for c in kids.get(m, [])) for m in (r, h))
    # SEAM_V2_SHARED (atu-method 2026-12-04, measurement): advcls on the first verb outside the pair's own span are the
    # pair's, not the first verb's (Alma 19:5: "if this is the case" before "go", "for he has been laid…" after "see")
    shared = set()
    if V2_SHARED:
        h_end = max(j for j in _member_set(h, by, kids) if by[j].upos != "PUNCT")
        for c in kids.get(r, []):
            if (by[c].deprel or "").split(":")[0] == "advcl" and (c < r or c > h_end):
                shared |= _sub_ids(c, kids)
    if PAIR_VARIANT in ("V1", "V2"):
        # m108 design space (atu-method 13c6e53; the wiki's w63 sweep, f7534ab): a BARE first verb of the
        # literature's closed class - nothing of its own but a particle or adverb ("come up and", "stand
        # there and"), nothing between "and" and the second verb - joins at any size
        # the first verb's WHOLE subtree is read, not only its children (atu-method 14b1dff: 3 Ne 19:31 "went again a
        # little way off / and prayed" - "a little way" hangs under the advmod "off"); the other member is left out
        bare = _closed_bare(r, h, by, kids, shared)
        if bare:
            return f"{by[r].form} / {by[h].form} (closed class)"
        # SEAM_W141 (w141 (a), FW-WT-PAIR): m107 does not act inside a purpose / lest / except frame - the size rule decides
        w141_ = W141 and both_compl and _w141_frame(r, h, by, kids)
        if PAIR_VARIANT == "V2" and both_compl and not w141_:
            return None                                 # m107's forced split, no motion exemption
    elif PAIR_A67 and both_compl and not motion and not (W141 and _w141_frame(r, h, by, kids)):
        return None
    if W131 or (W141 and both_compl and _w141_frame(r, h, by, kids)):
        # w131 (3): each member's own words, whole (FW-WT-PAIR "What the 6 words count"), never the UD subtree
        own1 = _own_word_ids(r, by, kids, True, h) - shared
        n1, n2 = len(own1), len(_own_word_ids(h, by, kids, False))
        if W144:
            # w144 (a): a nested group is one member at the higher pair, counted whole (Alma 32:19's "only believeth, or only
            # hath cause to believe" before "/ and falleth")
            # (the pair's own members are not nested under it: at the nested pair itself, believeth / hath, nothing is added)
            for x in _w144_nested(r, by, kids, False):
                if x not in chain:
                    n1 += len(_own_word_ids(x, by, kids, False) - own1)
            for x in _w144_nested(h, by, kids, False):
                if x not in chain:
                    n2 += len(_own_word_ids(x, by, kids, False))
    else:
        n1, n2 = _member_words(r, by, kids), _member_words(h, by, kids)
        if shared:
            n1 -= sum(1 for j in shared if j in by and by[j].upos != "PUNCT")
    if n1 <= PAIR_N and n2 <= PAIR_N:
        return f"{by[r].form} {n1} / {by[h].form} {n2}"
    return None


def _unit_head_of(i, by, kids, span):
    """The unit a line starting at token i opens: the highest head whose span starts at i (past its
    coordinator and punctuation)."""
    # i may be the unit's first word, its first word past punctuation (a comma the parse hangs on the
    # conjunct: ", and destroyeth", 1 Ne 17:37), or its first word past punctuation and its coordinator
    best = None
    for k in by:
        lo = span[k][0]
        starts = {lo}
        while lo in by and by[lo].upos == "PUNCT" and lo < span[k][1]:
            lo += 1
        starts.add(lo)
        while lo in by and (by[lo].upos == "PUNCT" or ((by[lo].deprel or "") == "cc" and by[lo].head and int(by[lo].head) == k)) \
                and lo < span[k][1]:
            lo += 1
        starts.add(lo)
        if i in starts and (best is None or span[k][1] - span[k][0] > span[best][1] - span[best][0]):
            best = k
    return best, by, kids, span


def pair_join(v, out):
    """The displacement veto (atu-method eae275f (5), [ours]): a pair join removes that one break and
    moves no other - the laid-out lines are kept and only the pair's seam is closed, when the joined
    line is not past the forced length."""
    if not PAIR_N:
        return out
    starts, acc = [], 0
    for ln in out:
        starts.append(acc); acc += len(al(ln))
    tok_at = {}
    for s_ in v.sents:
        for t in s_:
            if id(t) in v.off:
                tok_at.setdefault(v.off[id(t)], (t, s_))
    res = [out[0]]
    for j in range(1, len(out)):
        t_s = tok_at.get(starts[j])
        joined = res[-1] + " " + out[j]
        jw = re.findall(r"[\w'-]+", joined)
        nw = len(jw) - frame_words(jw)
        # m108 V2 as framework §2 step 3 carries it (atu-method 14b1dff): an [ours] weight never acts at a clause seam
        # (l.80) - 2 Ne 13:13 "standeth up to plead, / and standeth to judge" is S-a. 3 Ne 9:15's gapped conjoin (the
        # parse makes "the Father" a nominal conj) is held, not detected
        at_sa = PAIR_VARIANT in ("V1", "V2") and any("S-a" in ty for oo, ty, _s, _i in v.cands if oo == starts[j])
        if t_s is not None and res[-1] == out[j - 1] and not at_sa and CURRENT_VERSE not in V2_HELD:   # never chain joins
            t, s_ = t_s
            by, kids, span = sp._tree(s_)
            pr = pair_site(by, kids, span, int(t.id))
            tys_j = set().union(*(set(ty) for oo, ty, _s, _i in v.cands if oo == starts[j])) if pr else set()
            # _pair_guards on every V2 join (atu-method 2026-12-04: V2 ships alone, without PAIR_SCORE, with its guards)
            if pr and (not (PAIR_SCORE or PAIR_VARIANT == "V2") or _pair_guards(v, s_, by, kids, span, int(t.id), tys_j)) \
                    and nw <= OUTER and _line_is_pair(v, s_, by, kids, span, int(t.id), starts, j, acc):
                PAIR_LOG.append(pr)
                res[-1] = joined
                continue
        res.append(out[j])
    return res


_FRONT_OK = ("cc", "discourse", "advmod", "mark", "punct")


def _line_is_pair(v, s_, by, kids, span, i, starts, j, total):
    """atu-method eee01f6 (1): the joined line IS the pair - the host line holds the first member (after
    at most a fronting coordinator, discourse word, adverb, subordinator or "And it came to pass") and
    the moved line holds the coordinator and the second member, with nothing after it but a phrase with
    no verb of its own (1 Ne 1:6 "and he saw and heard much; and because of … he did quake" fused two
    clauses). (4) a second member opened by "and also" or "yea, and" stays apart, as m106 reads 18:25."""
    h, *_x = _unit_head_of(i, by, kids, span)
    r, _chain_ = _coord_group(h, by, kids)
    lo_host, lo_moved = starts[j - 1], starts[j]
    hi_moved = starts[j + 1] if j + 1 < len(starts) else total
    host = [t for t in v.toks(lo_host, lo_moved) if t.upos != "PUNCT"]
    moved = [t for t in v.toks(lo_moved, hi_moved) if t.upos != "PUNCT"]
    if any(not any(t is x for x in s_) for t in host + moved):
        return False                                        # another sentence shares a line
    m1, m2 = _member_set(r, by, kids), _member_set(h, by, kids)
    ccs = {c for c in kids.get(h, []) if (by[c].deprel or "") == "cc"}
    hw = [x.form.lower() for x in host]
    k = frame_words(hw)
    rest = host[k:]
    while rest and int(rest[0].id) not in m1 and (rest[0].deprel or "").split(":")[0] in _FRONT_OK:
        rest = rest[1:]
    if PAIR_HOST and rest:
        # SEAM_PAIR_HOST (B3): before the first member the host line may hold the pair's governor - r's ancestors and their
        # own non-clausal words before the pair ("And they began again / to prosper and to wax great", 3 Ne 6:4) - so the
        # joined line is the pair with its governor, no other clause
        lo_r = min(m1)
        anc, a_ = set(), r
        while by[a_].head and int(by[a_].head) in by:
            a_ = int(by[a_].head); anc.add(a_)
        gov_ok = set(anc)
        for g_ in anc:
            for c in kids.get(g_, []):
                if c < lo_r and c not in anc and c not in m1 and \
                        (by[c].deprel or "").split(":")[0] not in ("advcl", "ccomp", "csubj", "parataxis", "conj", "acl", "xcomp"):
                    gov_ok |= sp._subtree(c, by, kids)
        while rest and int(rest[0].id) not in m1 and int(rest[0].id) in gov_ok:
            rest = rest[1:]
    if not rest or any(int(x.id) not in m1 for x in rest):
        return False
    mw = [x.form.lower() for x in moved]
    if mw[:1] == ["yea"] or mw[:2] == ["and", "also"]:
        return False
    body = [x for x in moved if int(x.id) not in ccs]
    tail = []
    for x in body:
        if int(x.id) not in m2:
            tail.append(x)
        elif tail:
            return False                                    # the member resumes after something else
    if any(x.upos in ("VERB", "AUX") for x in tail):
        return False
    # atu-method 8e74ea9, hidden series: the line after the second member opens with a coordinator and a
    # verb with no subject of its own - a third member, wherever the parse hung it ("went forth and stood
    # before the king, / and said unto him", Mosiah 22:3)
    if j + 1 < len(starts):
        hi_next = starts[j + 2] if j + 2 < len(starts) else total
        nxt = [t for t in v.toks(hi_moved, hi_next) if t.upos != "PUNCT"]
        if nxt and nxt[0].upos == "CCONJ" and not _nested_cc(_cc_word(h, by, kids), nxt[0].form):
            for x in nxt[1:4]:
                if x.upos in ("VERB", "AUX"):
                    sx = next((s2 for s2 in v.sents if any(y is x for y in s2)), None)
                    hv = x
                    if (x.deprel or "").split(":")[0] in ("aux", "cop") and sx is not None:
                        hv = next((y for y in sx if int(y.id) == int(x.head)), x)
                    # SEAM_PAIR_HOST (B3, Alma 8:32 traced): a conjunct of a complement INSIDE the second member ("began to
                    # preach / and to prophesy": prophesy conj>preach, preach xcomp>began) is the member's own coordination,
                    # not a third member of the pair - one hung on the second verb itself still is (Mosiah 22:3)
                    inner = PAIR_HOST and sx is s_ and int(hv.id) in m2 and (hv.deprel or "").startswith("conj") \
                        and hv.head and int(hv.head) != h and int(hv.head) in m2
                    if sx is not None and not inner and not any(y.head and int(y.head) == int(hv.id) and
                                                                (y.deprel or "").split(":")[0] in ("nsubj", "csubj", "expl") for y in sx):
                        return False
                    break
                if x.upos not in ("ADV", "PART"):
                    break
    return True


def r7_site(h, rel, gov, ow, by, kids):
    """canon BOFM-R7: a trailing bare to + VERB purpose on a motion verb (R7_MOTION) joins it by default.
    Not when: it is fronted (a21 is about the trailing purpose); "as if" opens it (an aside: "as if to go
    into the land of Melek", Alma 45:18); or any LATER purpose infinitive follows in the same clause -
    a coordinated "and to …", a bare "and keep …" conjunct, a second advcl, "to" tagged case or mark
    alike (a21 (ii) / R29 Exclusion 1: "to teach the people, / and to worship", Mosiah 18:25; "to do his
    will, / and to be obedient", Mosiah 5:5; "to battle …, / to defend their lands", Alma 43:26)."""
    if "to" not in ow or rel != "advcl" or gov is None or gov.upos != "VERB" or h < int(gov.id):
        return False
    if (not (W57D != "0" and W57D_R7FOLD) and (gov.lemma or "").lower() not in R7_MOTION) or ow & {"as", "if"}:
        # w57 (d): BOFM-R7 folds into the purpose keep-reason - any governing verb, not the motion list
        return False
    # a coordinated member - a verb, or anything carrying its own "to" ("to mourn and to fast", Hel 9:10,
    # where the parse tags "fast" ADV and "to" case)
    if any((by[c].deprel or "").split(":")[0] == "conj" and (by[c].upos in ("VERB", "AUX") or any(
            (by[m].form or "").lower() == "to" for m in kids.get(c, []))) for c in kids.get(h, [])):
        return False
    own, st = {h}, list(kids.get(h, []))
    while st:
        d = st.pop(); own.add(d); st += kids.get(d, [])
    own_to = {k for k in kids.get(h, []) if (by[k].form or "").lower() == "to"}
    first = min(j for j in own if by[j].upos != "PUNCT")
    for j in sorted(k for k in by if k > first):
        x = by[j]
        if j not in own and (x.deprel or "").split(":")[0] in ("nsubj", "csubj", "expl"):
            break                                   # a clause with its own subject: the clause ends
        if (x.form or "").lower() == "to" and j not in own_to:
            nxt = by.get(j + 1)
            if nxt is not None and nxt.upos in ("VERB", "AUX"):
                return False
    return True


def r7_failures(v, out):
    """atu-method on 7f7b740: a hold is checked on the laid-out lines (the bc_failures shape). It is
    dropped when the governor ends on another line (a later split stranded it: "keeping the commandments
    of God, to teach …", Hel 5:14; R29 Exclusion 5), when a later clause with its own subject shares the
    joined line ("…; for thus were the twelve", 1 Ne 11:34), or when the line passes R7_CAP words."""
    if not R7_HELD:
        return []
    starts, acc = [], 0
    for ln in out:
        starts.append(acc); acc += len(al(ln))
    ends = starts[1:] + [acc]
    line_of = lambda off: max(k for k, st in enumerate(starts) if st <= off)
    bad = []
    for o, (s_, h, g) in R7_HELD.items():
        if o in starts:
            continue                                # the break was taken after all: nothing held
        by, kids, span = sp._tree(s_)
        gt = by.get(g)
        if gt is None or id(gt) not in v.off:
            continue
        k = line_of(o)
        if line_of(v.off[id(gt)]) != k:
            bad.append(o); continue
        # the infinitive's own words, less any conjunct the parse hangs inside it ("to battle, and great
        # and terrible was that day", Ether 15:17)
        has_subj = lambda c: any((by[x].deprel or "").split(":")[0] in ("nsubj", "csubj", "expl") for x in kids.get(c, []))
        own, st = {h}, [c for c in kids.get(h, []) if (by[c].deprel or "").split(":")[0] != "conj" and not has_subj(c)]
        while st:
            d = st.pop(); own.add(d); st += [c for c in kids.get(d, []) if not has_subj(c)]   # a clause of its own is not the infinitive's
        lo_k, hi_k = starts[k], ends[k]
        on_line = [x for x in v.toks(lo_k, hi_k) if x.upos != "PUNCT"]
        if any(not any(x is y for y in s_) for x in on_line if v.off[id(x)] > o):
            bad.append(o); continue                 # another sentence shares the line (1 Ne 11:34 "; for thus were the twelve")
        if any(lo_k <= v.off.get(id(x), -1) < hi_k and int(x.id) > h and int(x.id) not in own
               and (x.deprel or "").split(":")[0] in ("nsubj", "csubj", "expl") for x in s_):
            bad.append(o); continue
        # a clause coordinated with or set beside the governor or anything above it ("to battle, and great
        # and terrible was that day", Ether 15:17: "day" is a conj of "go", with a copula and no subject)
        above, a_ = {g}, g
        while by.get(a_) is not None and by[a_].head and int(by[a_].head) in by:
            a_ = int(by[a_].head); above.add(a_)
        if any(lo_k <= v.off.get(id(x), -1) < hi_k and int(x.id) > h and int(x.id) not in own and x.head
               and int(x.head) in above and (x.deprel or "").split(":")[0] in ("conj", "parataxis") for x in s_):
            bad.append(o); continue
        jw = re.findall(r"[\w'-]+", out[k])
        if len(jw) - frame_words(jw) > (W57D_CEIL if W57D != "0" else R7_CAP):
            bad.append(o)
    return bad


BARE_AUX = os.environ.get("SEAM_BARE_AUX", "0") == "1"
QUOTE = os.environ.get("SEAM_QUOTE", "0") == "1"
M119 = os.environ.get("SEAM_M119", "0") == "1"   # m119: a finite trailing reason clause is an ordinary clause seam
# SEAM_M119_BECAUSE (default off): the m119 site's verb-particle rule (R1) reads only "for" - "because" right after its verb
# is still a reason clause (3 Ne 10:15 "and were slain / because they testified"; must-not Mosiah 8:13 "look / for that")
M119_BECAUSE = os.environ.get("SEAM_M119_BECAUSE", "0") == "1"
# SEAM_M119_SITE (default off; diagnosis in the private for-reason-join review of 2026-12-06): _m119_site's three tests
# were broader than the rules they implement (atu-method's verdict on M119 + M123, R1-R3), so finite reason clauses kept
# a21's join-default and m119 never lifted it (1 Ne 8:4 "…because of you; for behold, methought I saw …" stayed one line):
#   R1 required an overt subject of the clause head, which refused every clause the parse heads on a predicate with its
#      subject elsewhere or inverted ("for behold, methought"). Under the switch no subject is required; refused are only
#      R1's own named non-clauses: an infinitival "to" with no FINITE auxiliary of the same head before it ("for to keep",
#      Mosiah 13:25; "for man to write", Mormon 4:11 - a finite auxiliary before it, "ought to", carries the tense), the
#      gerund and the absolute participle (Omni 1:12), as before.
#   R3 predicative read ANY be before the subordinator, the governor's copula included ("blessed are they, for …"). Under
#      the switch the be must belong to the reason clause itself - a dependent of its head (Alma 32:39 "neither is it /
#      because": the because-clause's own copula), or the governor with no complement of its own.
#   R3 interposed read ANY that-mark after the subordinator, inside the reason clause too (Moroni 7:37 "for it is by faith
#      that miracles are wrought"). Under the switch the that must lie after the reason clause's own span (Alma 41:10).
# JD_PURPOSE's "for … to" test (m122's purpose ceiling) read the same over-broad "to": under the switch "for ye ought to
# tremble" (Mosiah 15:26) is no purpose. Mosiah 26:17 "And blessed art thou because thou hast established a church among
# this people" is Stan's a19 line (m92): the fixed R3 reads "art" as the governor's copula and lifts the join, so the verse
# is held at its join (laid out with the old tests, M119_SITE_HELD) - an anchor, not a class exemption; and Alma 8:29,
# SEAM_M119's own R4 must-not, is held the same way until atu-method reads it (its refusal rested on a parse misread)
M119_SITE = os.environ.get("SEAM_M119_SITE", "0") == "1"
M119_SITE_HELD = {"mosiah 26:17",   # Stan's a19 line (m92): joined in both bands whatever the fixed tests read
                  "alma 8:29"}      # SEAM_M119's R4 must-not "for thus saith the Lord" (atu-method 2026-12-04): the old R1
#                                     refused it only because the parse reads "the Lord" as the object of "saith"; the fixed
#                                     R1 makes it a site - held at the old tests, the conflict raised to atu-method
M119_SITE_LOG = set()               # (verse, band, test): a verdict the fixed tests changed (old -> new), per seam
_FINITE_AUX = {"is", "are", "was", "were", "am", "art", "wast", "wert", "be", "shall", "will", "hath", "has", "have", "had",
               "did", "do", "doth", "does", "may", "might", "must", "should", "would", "could", "can", "shalt", "wilt",
               "hast", "hadst", "didst", "ought", "oughtest", "canst", "couldst", "wouldst", "shouldst", "mayest",
               "mightest", "dost"}


def _for_to_infinitive(c, by, kids):
    """SEAM_M119_SITE: the clause headed c is a for(-NP)-to infinitive - a "to" mark on c with no finite auxiliary or
    copula of c before it ("for to keep", "for man to write"; not "for ye ought to tremble", whose "ought" carries tense)"""
    ck = kids.get(c, [])
    to_ = [k for k in ck if (by[k].deprel or "") == "mark" and (by[k].form or "").lower() == "to"]
    if not to_:
        return False
    return not any((by[k].deprel or "").split(":")[0] in ("aux", "cop") and k < min(to_)
                   and (by[k].form or "").lower() in _FINITE_AUX for k in ck)
# SEAM_FRAME_ON_LINE (default off): the parataxis speech-frame bar fires only with the frame verb on the line being cut
FRAME_ON_LINE = os.environ.get("SEAM_FRAME_ON_LINE", "0") == "1"
# SEAM_W121 (default off): w121 (b) - indirect speech is a heavy join-default weighed by length, not a bar (FW-BAR-COMP,
# atu-method 6eec951; Croft-1995 Tables 12 and 17). Speech verbs only: a cognition frame's content clause is not ruled
W121 = os.environ.get("SEAM_W121", "0") == "1"
# SEAM_W118 (default off): w118 - an appositive right after a 1st / 2nd-person pronoun joins it (a join-default at S-c)
W118 = os.environ.get("SEAM_W118", "0") == "1"
W118_JD = -2
_PRON12 = {"i", "me", "we", "us", "thou", "thee", "ye", "you"}
# SEAM_W130 (default off): w130 / w126 - below the outer bound a trailing adjunct phrase that predicates nothing joins its
# line (a join, not a retype; FW-KEEP-SCOPE, atu-method 9a68c8c / 772986d)
W130 = os.environ.get("SEAM_W130", "0") == "1"
_W130_AMP = {"especially", "even", "yea", "namely"}   # the engine's own amplifier list (w53, a1): never joined by w130
W130_SYL_LOG = set()   # (verse, band, phrase): a w130 join on a span past the 25-word proxy but within 35 syllables (w152)
# w163 (a) (atu-nlp-wiki, audited 52be987; Stan 2026-12-06: "w163 - a"; carried in framework FW-MOT-REF, atu-method
# 1bc8731), built under SEAM_W130 (on with it): "{FW-MOT-REF} a new referent. A clause-level motivation only: a referent
# introduced and then talked about. Predicate and role nouns never count, and it never fires at the break before a trailing
# phrase below the outer bound (S-h) ... An a/an noun is no test (w75 removed that weight); the engine's any-a/an blocker
# and its patch retire. Mosiah 18:10 and w152 (a)'s class (Mosiah 18:13, 21:35, Alma 24:16, 30:41, 34:41, 44:11, 47:6,
# Hel 16:5) join below the bound with no patch. A simile's standard (even as a garment) is not a referent introduced and
# then talked about." So under SEAM_W130 w130's exclusion list has no FW-MOT-REF member below the bound (the old
# any-a/an stand-in and SEAM_W130_SHELL's content-clause-noun exemption, _w148_shell, are gone), and the engine's a/an
# "new referent" point is not scored at a trailing-phrase break within the bound. W163_LOG lists every w130 join the
# retired blocker would have refused (an a/an in the phrase's first four words)
W163_LOG = set()  # (verse, band, phrase): a w130 join the retired any-a/an blocker would have refused
W163_FLAGGED = {"mosiah 18:10", "mosiah 21:35", "alma 24:16", "alma 30:41", "alma 34:41", "alma 44:11", "alma 47:6",
                "mosiah 18:13", "helaman 16:5"}   # w163 (a)'s named verses: reach rows on them are marked w163
W163_SIMILES = (("2nephi", (27, 3), "even as unto a hungry man"), ("mosiah", (12, 3), "even as a garment"),
                ("mormon", (4, 18), "even as a dew"), ("ether", (15, 22), "even as a man who is drunken"))


def _w130_phrase(w2, h, by, kids):
    """The second side is exactly a trailing adjunct phrase that predicates nothing: every word of it lies in the subtree of
    the unit head h, h is an adjunct (obl / advmod / nmod) of a word on the first side, and nothing in it predicates - no
    verb or auxiliary, no clause relation (w9, as w115 (a) applies it: a complement that predicates nothing cannot stand)."""
    ids2 = [int(x.id) for x in w2 if x.upos != "PUNCT" and str(x.id).isdigit() and by.get(int(x.id)) is x]
    if not ids2 or h not in by:
        return False
    sub_, st_ = {h}, list(kids.get(h, []))
    while st_:
        d_ = st_.pop(); sub_.add(d_); st_ += kids.get(d_, [])
    if not set(ids2) <= sub_ or (by[h].deprel or "").split(":")[0] not in ("obl", "advmod", "nmod"):
        return False
    if not by[h].head or int(by[h].head) >= min(ids2):
        return False                    # it must hang on a word of the line before
    # w148 (a) (atu-nlp-wiki cb837f4, Stan 2026-12-06; w152 (a)): the phrase's head decides - a relative or content clause
    # inside its noun does not make the phrase predicate. That clause keeps its own seam (w87 (b); FW-SEAM-SC): only the
    # phrase's words outside it are tested below. A clause on a noun with a subject of its own (a relative, acl:relcl; a
    # finite content clause, "as a witness … that ye have entered", Mosiah 18:10) - never a participle or infinitive on the
    # noun (the -ing sites are not settled; an infinitive is not a content clause)
    inner_ = set()
    for j in sub_:
        rel_ = by[j].deprel or ""
        if j == h or j in inner_ or not by[j].head or int(by[j].head) not in sub_ \
                or by[int(by[j].head)].upos not in _W148_NOMINAL:
            continue
        if rel_ == "acl:relcl" or (rel_.split(":")[0] == "acl" and any(
                (by[c].deprel or "").split(":")[0] in ("nsubj", "csubj", "expl") for c in kids.get(j, []))):
            st2_ = [j]
            while st2_:
                d_ = st2_.pop(); inner_.add(d_); st2_ += kids.get(d_, [])
    return not any(by[j].upos in ("VERB", "AUX") or (by[j].deprel or "").split(":")[0] in (
        "nsubj", "csubj", "acl", "advcl", "ccomp", "xcomp", "parataxis", "cop") for j in sub_
        if j != h and j not in inner_ and not _w130_cprep(j, by, kids)) \
        and by[h].upos not in ("VERB", "AUX")


_W148_NOMINAL = {"NOUN", "PROPN", "PRON", "NUM", "DET"}


def _w148_content(n, by, kids):
    """The noun n takes a content clause of its own: an acl (not a relative) with a subject of its own."""
    return any((by[c].deprel or "").split(":")[0] == "acl" and (by[c].deprel or "") != "acl:relcl" and any(
        (by[d].deprel or "").split(":")[0] in ("nsubj", "csubj", "expl") for d in kids.get(c, [])) for c in kids.get(n, []))


def _w130_cprep(j, by, kids):
    """A complex preposition the parser tags VERB is the phrase's preposition, not a predicate (W130_TRAILING_ADJUNCT_JOIN:
    the 99 sites even_slot_reach.py found, "/ according to the word of the angel", 1 Ne 12:19): "according" with its
    fixed "to" (not "according as", which opens a clause); "concerning" as the case marker of a nominal ("concerning these
    things"). Read from the tree's shape, not the tag - the parse files are not edited."""
    f = (by[j].form or "").lower()
    if f == "according":
        return any((by[c].deprel or "") == "fixed" and (by[c].form or "").lower() == "to" for c in kids.get(j, []))
    if f == "concerning":
        return (by[j].deprel or "") == "case" and bool(by[j].head) and int(by[j].head) in by \
            and by[int(by[j].head)].upos in _W148_NOMINAL | {"ADJ"}
    return False


# SEAM_W119 (default off): w119 - 'liken … unto / like unto' is an obligatory prepositional complement (graded list)
W119 = os.environ.get("SEAM_W119", "0") == "1"
W121_JD = -3        # Croft-1995 Table 12 p.861: 91% (135 of 149) whole (atu-method 736d123); a calibration start
DQ_WHY = ["structural"]   # why direct_quote last refused: "indirect" (complementizer, backshift, addressee, no shift)


def _w121(verb, wts, indirect=None):
    """w121 (b): True (and the join-default recorded once) where a speech frame's content would have been barred AS
    INDIRECT SPEECH - by default, direct_quote's last verdict (DQ_WHY)."""
    if indirect is None:
        indirect = DQ_WHY[0] == "indirect"
    if not W121 or verb is None or wts is None or (verb.lemma or "").lower() not in SPEECH_VERBS:
        return False
    if not indirect:
        return False                    # a structural refusal (participial / relative frame, filled slot …) keeps its bar
    jd_ = f"join-default: indirect speech joins its frame (w121 (b), Croft-1995) ({W121_JD})"
    if not any(w_ == jd_ for _, w_ in wts):
        wts.append((W121_JD, jd_))
    return True
# SEAM_M122_WHOLE (Stan 2026-12-04 on 1 Ne 4:36, "that the Jews might not know concerning our flight into the wilderness, /
# lest they should pursue us and destroy us."): m122's ceiling is the length of the line the purpose join makes, and the
# join keeps the purpose clause with its main clause - so the clause counts whole. A held layout that breaks INSIDE the
# purpose clause ("lest they should pursue us / and destroy us") does not shorten the join's line under 17: that layout
# keeps only part of the clause it claims to keep. Other seams of the span (outside the clause) are still taken first
# (1 Ne 3:25)
M122_WHOLE = os.environ.get("SEAM_M122_WHOLE", "0") == "1"
# SEAM_D3B_FRONT (atu-method 2026-12-04 on the D3 frame-edge report; framework l.104: "A trailing time or place phrase or
# clause scores nothing under D3; only a fronted frame does"): D3b's frame must OPEN the second line (only connectives
# before it), and the clause it frames must open on that line too (nothing of that clause but connectives before the
# break) and be a predication. Refuses: a trailing phrase on an adverb (Jacob 6:7 "/ all the day long"), a trailing
# clause the parse made the root (3 Ne 28:1 "/ after that I am gone"), a phrase inside a predicate whose subject is
# before the break (2 Ne 30:18 "/ shall at that day be revealed"). Keeps: Mosiah 18:7 "/ after many days there were"
D3B_FRONT = os.environ.get("SEAM_D3B_FRONT", "0") == "1"
_D3B_CONNECT = ("cc", "mark", "punct", "discourse")
# SEAM_W99 (atu-nlp-wiki w99, audited ccbe020; framework l.79: "A measure is never cut from the before / after phrase or
# clause it measures" - a quantity of time units, or a nearness word, standing directly before before / after, with nothing
# and no comma between; a subject or object is never a measure. l.80: "A before / after phrase or clause that stands
# directly after a time noun and defines it takes this treatment by position: inside its clause it is barred (Hel 14:3);
# ending its clause, it is w87 (b)'s length-weighted seam with the defining lean"). The parse cannot place a measure (it
# hangs "many hundred years" and "soon" on the verb), so the measure is read by the canon's own surface test
W99 = os.environ.get("SEAM_W99", "0") == "1"
W99_NEAR = {"soon", "long", "shortly", "just", "right", "immediately"}
W99_QUANT = {"many", "few", "several", "some", "a", "an", "one"}
W99_LEAN = int(os.environ.get("SEAM_W99_LEAN", "2"))   # the defining lean at a clause-final seam ([ours] stand-in until w85 sizes w87 (b))


# SEAM_W104 (atu-nlp-wiki w104, audited aba8a76; framework l.75, bed03ac): a copular prepositional verb is never cut from
# its role phrase - a closed list (act as, count as, pass for, pose as, serve as / for, stand as / for, passive be set for /
# as), only where the noun names the subject's role ("as" can replace "for"): an indefinite or bare noun ("for an
# ensign", "as a testimony", "as witnesses"). A "for" of purpose or benefit, or a role phrase naming what an act is,
# is not on the list's verbs (Alma 37:14, Ether 2:7, Mosiah 21:35, Mosiah 18:10)
W104 = os.environ.get("SEAM_W104", "0") == "1"
W104_VERBS = {"act": {"as"}, "count": {"as"}, "pass": {"for"}, "pose": {"as"}, "serve": {"as", "for"},
              "stand": {"as", "for"}, "set": {"for", "as"}}


# W102 AT-1 bars (atu-method's ruling 2026-12-04; each a grammar bar, each behind its own switch):
# SEAM_BAR_COMP (l.75: "separate a verb from a complement it requires. That covers its object …, an obligatory prepositional
#   complement, a clausal object or subject"): a break after a verb whose obj / iobj / ccomp / xcomp / csubj begins past it
#   (the complement at the seam itself is the existing bars' case; a speech verb's content is the quote logic's); and a closed
#   [ours] list of obligatory prepositional complements Stanza gives as plain obl (confer … upon; grant / give / deliver … unto)
# SEAM_BAR_CPREP (l.73: a line never ends after a preposition whose phrase is still to come): the first word of a complex
#   preposition (previous to, prior to, according to, because of, instead of, owing to) is part of it
# SEAM_BAR_NAME (l.35: "a determiner or possessive + a common noun + a name with no indicator such as namely … opens no
#   seam"), extended to a coordinated title head ("our Lord and Savior / Jesus Christ"); l.35's exception kept: possessor +
#   father / mother + personal name keeps S-c
# SEAM_BAR_SHNAME (l.79: a member that shares the first member's postmodifier): a name after the second conjunct that UD hangs
#   on the FIRST conjunct (the coordination's shared dependent) - no break between the conjuncts
BAR_COMP = os.environ.get("SEAM_BAR_COMP", "0") == "1"
BAR_CPREP = os.environ.get("SEAM_BAR_CPREP", "0") == "1"
BAR_NAME = os.environ.get("SEAM_BAR_NAME", "0") == "1"
BAR_SHNAME = os.environ.get("SEAM_BAR_SHNAME", "0") == "1"
OBL_PREP = {"confer": {"upon"}, "grant": {"unto"}, "give": {"unto"}, "deliver": {"unto"}}
SPEECH_LEMMAS = {"say", "speak", "cry", "write", "answer", "declare", "tell", "ask", "pray", "testify", "prophesy",
                 "preach", "exhort", "shout", "call", "command", "reply", "sing"}
CPREP_FIRST = {"previous": ("to",), "prior": ("to",), "according": ("to",), "because": ("of",), "instead": ("of",),
               "owing": ("to",)}


def at1_bar(i, by, kids, span):
    """The confirmed AT-1 bars at the break before token i: a reason string, or None."""
    r_ = lambda k: (by[k].deprel or "").split(":")[0]
    first = next((k for k in sorted(by) if k >= i and by[k].upos != "PUNCT"), None)
    last = max((k for k in by if k < i and by[k].upos != "PUNCT"), default=None)
    if first is None or last is None:
        return None
    # a subtree's first WORD (a comma the parse hangs on the phrase is not its start: Alma 63:11 ", upon the son of Helaman")
    sub_lo = lambda k: min((j for j in _sub_ids(k, kids) if j in by and by[j].upos != "PUNCT"), default=k)
    if BAR_COMP:
        CLAUSAL = ("advcl", "ccomp", "xcomp", "csubj", "acl", "parataxis", "conj", "list", "dislocated")
        def in_own_clause(j, V):
            # j hangs under V through plain dependents only - no clause of its own between (a break AFTER the verb, in its
            # own clause; never a verb far back whose complement happens to come later)
            k_, seen = j, 0
            while k_ in by and k_ != V and seen < 40:
                if r_(k_) in CLAUSAL:
                    return False
                k_ = int(by[k_].head) if by[k_].head else 0; seen += 1
            return k_ == V
        for V in by:
            if V >= first or by[V].upos not in ("VERB", "AUX"):
                continue
            lem = (by[V].lemma or by[V].form or "").lower()
            # not the formula's verb ("it came / shall come to pass that …": its content is a73 / w98's), nor a verb with an
            # expletive "it" (an extraposed subject: w108, Stan's ruling, not built)
            if lem == "come" and any((by[c].form or "").lower() == "pass" for c in _sub_ids(V, kids) if c in by):
                continue
            if any(r_(c) == "expl" or (r_(c) == "nsubj" and (by[c].form or "").lower() == "it") for c in kids.get(V, [])) \
                    and any(r_(c) in ("ccomp", "csubj") for c in kids.get(V, [])):
                continue                              # "it was noised abroad … that …" (3 Ne 19:2): an anticipatory "it" (w108)
            if any(r_(c) == "expl" for c in kids.get(V, [])):
                continue
            if not all(in_own_clause(j, V) for j in by if V < j < first and by[j].upos != "PUNCT"):
                continue
            for c in kids.get(V, []):
                rc = r_(c)
                # the words between the break and the complement are the verb's own too - never another clause's core ("granted
                # him; / and this promise is unto all": "unto all" is no complement of "granted", Mormon 9:21)
                if not all(in_own_clause(j, V) for j in by if first <= j < c and by[j].upos != "PUNCT" and j not in _sub_ids(c, kids)) \
                        or (rc in ("obl", "obj", "iobj") and not all(in_own_clause(j, V) for j in _sub_ids(c, kids)
                                                                       if j in by and first <= j < c and r_(j) in ("nsubj", "cop", "conj"))):
                    continue
                if rc in ("obj", "iobj", "ccomp", "xcomp", "csubj") and sub_lo(c) > first:
                    if rc == "ccomp" and lem in SPEECH_LEMMAS:
                        continue
                    if any(r_(m) == "mark" and (by[m].form or "").lower() in ADV_SUBORD | {"insomuch", "lest", "so"} for m in kids.get(c, [])):
                        continue                      # a result / adverbial clause ("insomuch that I could not move") is no complement
                    # a purpose clause ("that ye may know", Ether 2:11; "lest …") is no complement - it joins through a21, or splits
                    # past m122's ceiling, never by this bar
                    # (the engine's own purpose call, is_purpose_that, takes an advcl only; the parse makes Ether 2:11's clause a
                    # ccomp of "cometh". A motion verb takes no that-clause object - POS_MOTION, the engine's list - so a "that …
                    # may" clause on it is a purpose; on "grant" it is the content: "may God grant unto you … that ye may begin")
                    if rc == "ccomp" and (any(r_(m) == "mark" and (by[m].form or "").lower() == "lest" for m in kids.get(c, [])) or (
                            (lem in POS_MOTION or is_purpose_that(by[c], by, kids))
                            and any(r_(m) == "mark" and (by[m].form or "").lower() == "that" for m in kids.get(c, [])))):
                        continue
                    if rc == "ccomp" and any(r_(m) == "advmod" and (by[m].form or "").lower() in ("insomuch", "so") for m in kids.get(V, [])):
                        continue                      # the parse hangs "insomuch" on the verb and the that-clause as its ccomp (1 Ne 18:12)
                    return f"[grammar l.75] a verb is cut from its {rc} still to come (and they granted / unto those robbers … lands)"
                if rc == "obl" and lem in OBL_PREP and sub_lo(c) >= first and not any(
                        r_(x) in ("nsubj", "cop", "expl") for x in kids.get(c, [])) and any(
                        r_(m) == "case" and (by[m].form or "").lower() in OBL_PREP[lem] for m in kids.get(c, [])):
                    return "[grammar l.75] a verb is cut from its obligatory prepositional complement (confer … / upon the son of Helaman)"
    if BAR_CPREP and (by[last].form or "").lower() in CPREP_FIRST and (by[first].form or "").lower() in CPREP_FIRST[(by[last].form or "").lower()]:
        return "[grammar l.73] a complex preposition is never cut (previous / to the time)"
    if BAR_NAME and by[first].upos == "PROPN" and r_(first) in ("appos", "flat") and by[first].head and int(by[first].head) in by:
        g_ = int(by[first].head)
        heads = [g_] + [c for c in kids.get(g_, []) if r_(c) == "conj" and c < first]
        has_det = any(r_(c) in ("det", "nmod") and ((by[c].deprel or "") == "nmod:poss" or r_(c) == "det") for c in kids.get(g_, []))
        kin = (by[g_].lemma or by[g_].form or "").lower() in ("father", "mother") and any((by[c].deprel or "") == "nmod:poss" for c in kids.get(g_, []))
        indicator = any((by[k].form or "").lower() in ("namely", "even", "yea") for k in range(g_ + 1, first) if k in by)
        # atu-method's lenses (2026-12-04): the head stands right before the name (only punctuation between, or the coordinated
        # title: "our Lord and Savior / Jesus Christ") - never a vocative after a pronoun ("… unto thee, / Nephi", 2 Ne 29:2) -
        # and the name has no conjunct of its own ("the line / Bountiful and the land Desolation", Alma 22:32)
        adjacent = all(by[k].upos == "PUNCT" or k in heads or any(j in heads for j in [int(by[k].head)] if by[k].head)
                       for k in range(max(heads) + 1, first) if k in by)
        has_conj = any((by[c].deprel or "").split(":")[0] == "conj" for c in kids.get(first, []))
        if has_det and not kin and not indicator and adjacent and not has_conj and all(by[h_].upos in ("NOUN", "PROPN") for h_ in heads):
            return "[grammar l.35] a name after a determiner or possessive + common noun is restrictive (the river / Sidon)"
    if BAR_SHNAME:
        for C2 in by:
            if r_(C2) != "conj" or not by[C2].head or int(by[C2].head) not in by:
                continue
            C1 = int(by[C2].head)
            # only a break BETWEEN the two members: after C1, at or before C2 itself (not any break near C2: 2 Ne 25:30 "/ until")
            if not (C1 < first <= C2) or by[C1].upos != "NOUN" or by[C2].upos != "NOUN":
                continue
            if any(by[n_].upos == "PROPN" and r_(n_) in ("appos", "flat", "nmod") and n_ > C2 for n_ in kids.get(C1, [])):
                return "[grammar l.79] a name the two members share is never cut between them (the land, / or the city, Bountiful)"
    return None


def w104_site(i, by, kids, span):
    """SEAM_W104: ('role', verb) when the break before token i cuts a listed verb from its role phrase, else None."""
    r_ = lambda k: (by[k].deprel or "").split(":")[0]
    first = next((k for k in sorted(by) if k >= i and by[k].upos != "PUNCT"), None)
    if first is None or (by[first].form or "").lower() not in ("as", "for") or r_(first) != "case" or not by[first].head:
        return None
    n = int(by[first].head)
    if n not in by or by[n].upos != "NOUN" or r_(n) != "obl" or not by[n].head or int(by[n].head) not in by:
        return None
    v_ = int(by[n].head)
    lem = (by[v_].lemma or by[v_].form or "").lower()
    if v_ >= first or lem not in W104_VERBS or (by[first].form or "").lower() not in W104_VERBS[lem]:
        return None
    if lem == "set" and not any((by[c].deprel or "") == "aux:pass" for c in kids.get(v_, [])):
        return None                            # "set" only in the passive
    dets = [(by[c].form or "").lower() for c in kids.get(n, []) if r_(c) == "det"]
    if any(d not in ("a", "an") for d in dets):
        return None                            # the role noun is indefinite or bare ("as" can replace "for")
    return "role", v_


def w99_site(i, by, kids, span):
    """SEAM_W99: ('measure' | 'inside' | 'final', prev) when the break before token i falls between a measure / time noun and
    the before / after it measures or that defines it, else None."""
    r_ = lambda k: (by[k].deprel or "").split(":")[0]
    first = next((k for k in sorted(by) if k >= i and by[k].upos != "PUNCT"), None)
    if first is None or (by[first].form or "").lower() not in ("before", "after"):
        return None
    if any(j in by and by[j].upos == "PUNCT" for j in range(first - 1, 0, -1) if j >= i - 1 and j < first):
        return None                            # a comma between: not "directly before"
    prev = max((k for k in by if k < first and by[k].upos != "PUNCT"), default=None)
    if prev is None or prev != first - 1:
        return None
    pf, pl = (by[prev].form or "").lower(), (by[prev].lemma or by[prev].form or "").lower()
    timeword = pl in SLOT_TIME or pl in bm.TIME_NOUNS
    if r_(prev) in ("nsubj", "obj", "iobj", "csubj"):
        return None                            # a subject or object is never a measure
    if pf in W99_NEAR or (timeword and any((by[c].deprel or "").split(":")[0] in ("nummod", "amod", "det")
                                           and ((by[c].form or "").lower() in W99_QUANT or by[c].upos == "NUM") for c in kids.get(prev, []))):
        return "measure", prev
    if timeword:
        # the time noun's clause: inside it, the before / after unit is followed by more of that clause
        unit = int(by[first].head) if by[first].head and int(by[first].head) in by else first
        c = prev
        while c in by and not (by[c].upos in ("VERB", "AUX") or any(r_(x) in ("cop", "nsubj") for x in kids.get(c, []))) \
                and by[c].head and int(by[c].head) in by:
            c = int(by[c].head)
        end_unit = max(k for k in range(span[unit][0], span[unit][1] + 1) if k in by and by[k].upos != "PUNCT")
        end_c = max((k for k in range(span[c][0], span[c][1] + 1) if k in by and by[k].upos != "PUNCT"), default=end_unit)
        return ("inside" if end_c > end_unit else "final"), prev
    return None
# SEAM_W96 (atu-nlp-wiki w96, audited 8876928 / 94073c3; framework l.100): a finite that-clause on a noun that the w93
# review's two blind readers both read NONRESTRICTIVE (2-evidence/w93-review-2026-12-04.md, the 21 agreed) is a clause
# boundary: after its main clause's verb it takes the clause default (S-a); fronted before its main clause ("for this cause,
# that …": 2 Ne 10:15, Alma 9:25, Hel 12:22) no default - its seams keep the below-the-clause activation. a21's purpose
# join-default reaches neither (l.250: a21 does not reach an appositive that-clause on a noun). Keyed by verse + head noun
W96 = os.environ.get("SEAM_W96", "0") == "1"
W96_NONRESTRICTIVE = {("1nephi 4:17", "cause"), ("1nephi 4:36", "cause"), ("2nephi 10:15", "cause"), ("2nephi 29:2", "promise"),
                      ("2nephi 31:17", "cause"), ("jacob 2:21", "end"), ("jacob 4:4", "intent"), ("enos 1:13", "desire"),
                      ("mosiah 5:8", "covenant"), ("alma 9:25", "cause"), ("alma 56:6", "covenant"), ("helaman 6:21", "covenant"),
                      ("helaman 6:21", "oath"), ("helaman 12:22", "cause"), ("helaman 14:11", "intent"), ("helaman 14:18", "condition"),
                      ("3nephi 12:19", "commandment"), ("3nephi 21:1", "thing"), ("3nephi 21:6", "cause"), ("mormon 3:20", "cause"),
                      ("ether 2:9", "decree")}
W96_LOG = set()


def w96_clause(k, by, kids):
    """SEAM_W96: token k heads a finite that-clause on a noun the w93 review read nonrestrictive here: 'after' (its main
    clause's verb precedes the noun), 'fronted', or None."""
    t = by[k]
    if not W96 or (t.deprel or "").split(":")[0] not in ("acl", "advcl", "ccomp", "parataxis"):
        return None
    if not any((by[c].deprel or "") == "mark" and (by[c].form or "").lower() == "that" for c in kids.get(k, [])):
        return None
    # the noun the clause stands on is the word right before it, whatever the parse attaches the clause to (1 Ne 4:36: the
    # parse hangs "that the Jews might not know" on "tarry" as an advcl; the review read it on "cause")
    lo = min(_sub_ids(k, kids))
    n = next((by[j] for j in range(lo - 1, 0, -1) if j in by and by[j].upos != "PUNCT"), None)
    if n is None or n.upos not in ("NOUN", "PROPN"):
        return None
    lem = (n.lemma or n.form or "").lower()
    if (CURRENT_VERSE, lem) not in W96_NONRESTRICTIVE and (CURRENT_VERSE, lem.rstrip("s")) not in W96_NONRESTRICTIVE:
        return None
    j = int(n.id)
    while j in by and by[j].upos not in ("VERB", "AUX") and not any((by[c].deprel or "") == "cop" for c in kids.get(j, [])) \
            and by[j].head and int(by[j].head) in by:
        j = int(by[j].head)
    return "after" if j < int(n.id) else "fronted"
# SEAM_CONJ_PART (atu-method 2026-12-04, from tracing Mosiah 29:45; framework l.26: "A coordinated participle clause that has
# dependents of its own and is not a complement takes the S-a seam before it, whatever its conj label"): a participle clause
# the parse hangs as a CONJUNCT with no coordinator opening it, on a FINITE governor ("his father died, / being eighty and
# two years old") is typed S-a, and w60's tests (l.25) run on it as on an advcl. A participle governor makes an asyndetic
# series of participles ("robbing, plundering, murdering, committing adultery"): real members, untouched.
# 2-evidence/conj-participle-gap-2026-12-04.md
CONJ_PART = os.environ.get("SEAM_CONJ_PART", "0") == "1"


def _finite_gov(g_, by, kids):
    """SEAM_CONJ_PART: the governor is a finite clause head, read from the tree (the parse carries no features)."""
    r_ = lambda k: (by[k].deprel or "").split(":")[0]
    if any(r_(c) in ("nsubj", "csubj", "expl") for c in kids[g_]):
        return True
    if any(r_(c) == "aux" and (by[c].form or "").lower() in AUX_FORMS for c in kids[g_]):
        return True
    f = (by[g_].form or "").lower()
    if f.endswith("ing") or (f.endswith(("ed", "en")) and r_(g_) in ("advcl", "acl", "xcomp", "conj", "amod")):
        return False
    return r_(g_) in ("root", "parataxis", "ccomp", "conj") and by[g_].upos in ("VERB", "AUX")


def conj_part_unit(k, by, kids, span):
    """SEAM_CONJ_PART: the first word of the participle clause headed by k (a conj with no opening coordinator, no subject,
    opened by having / being or headed by a participle form, dependents of its own, after a finite governor), else None."""
    t = by[k]
    r_ = lambda j: (by[j].deprel or "").split(":")[0]
    lo = min(_sub_ids(k, kids)) if span is None else span[k][0]
    if r_(k) != "conj" or not t.head or int(t.head) not in by or int(t.head) >= lo:
        return None
    g_ = int(t.head)
    if by[g_].upos not in ("VERB", "AUX") and not any(r_(c) == "cop" for c in kids[g_]):
        return None
    while lo in by and by[lo].upos == "PUNCT":
        lo += 1
    if lo not in by or r_(lo) == "cc" or any(r_(c) in ("nsubj", "csubj", "expl", "mark") for c in kids[k]):
        return None
    opener = (by[lo].form or "").lower() in ("having", "being") and r_(lo) in ("aux", "cop")
    part = t.upos == "VERB" and (t.form or "").lower().endswith(("ing", "ed", "en")) and lo == k \
        and (t.form or "").lower() != (t.lemma or "").lower()
    if not (opener or part):
        return None
    if not any(by[c].upos != "PUNCT" and r_(c) not in ("aux", "cop", "cc") for c in kids[k]):
        return None                       # l.26: dependents of its own
    # atu-method's read of the diff (2026-12-04), each an in-script must-not:
    # a form of address governs it (l.90: "O thou afflicted, / tossed with tempest", 3 Ne 22:11) - not a finite clause
    if any((by[c].form or "").lower() == "o" or r_(c) == "vocative" for c in kids[g_]):
        return None
    # a bare imperative governs an unopened verb: another imperative of the series ("Let him make speed, hasten his work",
    # 2 Ne 15:19), not a participle
    gf = (by[g_].form or "").lower()
    if not opener and not any(r_(c) in ("nsubj", "csubj", "expl", "aux") for c in kids[g_]) \
            and r_(g_) in ("root", "parataxis", "conj") and not gf.endswith(("ing", "ed", "en")):
        return None
    # a bare -ed / -en form after a subordinate clause may be that clause's matrix verb in the past ("the thing which John …,
    # before that I was lifted up by the Jews, desired of me", 3 Ne 28:6): unopened, it counts only on a main clause
    if not opener and (t.form or "").lower().endswith(("ed", "en")) and any(r_(c) == "mark" for c in kids[g_]):
        return None
    return lo if _finite_gov(g_, by, kids) else None


def _conj_part_gov(t, gov, by, kids):
    """SEAM_CONJ_PART: the governor w60's tests read. A copular adjective governor ("yet he was not dead, / having been
    wounded"; "as if he were dead, and also Aaron and his brethren / standing", Alma 22:19) is read through its copula, so
    the tests run (participle_status takes a verb or auxiliary governor)."""
    if gov is not None and gov.upos not in ("VERB", "AUX"):
        cop = next((by[c] for c in kids.get(int(gov.id), []) if (by[c].deprel or "").split(":")[0] == "cop"), None)
        return cop or gov
    return gov


# SEAM_D3_INSIDE (atu-nlp-wiki w97, audited 86c5e2e; framework l.105: "Every D3 point, (a) to (c), is scored at the break
# that opens its clause; where a fronted frame opens it, that is the break before the frame, never the break between the
# frame and the clause it opens"; "Where the frame is itself a clause, a change of subject between it and its main clause is
# not a D3 point at that seam"; "No D3 point ever moves to the frame-clause seam (Alma 1:2 …)"). At a frame edge - the
# line before ends a fronted frame (an obl / advmod phrase, or an advcl) of a clause that opens after the break with its own
# subject - D3a and D3b score nothing (the new-referent point stays live: l.114 lists it apart from D3; atu-nlp-wiki 21c1828),
# and at a time / place phrase frame w54's frame join-default holds the join. The point is not moved: where the break before
# the frame is barred or joined, it lapses. The edge test is d3_frame_breaks.py's calibrated detector (32f0fc1), widened to
# clause frames; never at an interruption seam (S-c / S-f) nor before a non-finite clause (1 Ne 1:4's parenthetical absolute)
D3_INSIDE = os.environ.get("SEAM_D3_INSIDE", "0") == "1"


# SEAM_W105 (atu-nlp-wiki w105, audited c69536e; framework l.183): "where the frame's last noun or pronoun carries a
# nonrestrictive aside of any S-c kind (l.35; a bare name in apposition is not one, m117) and the main clause follows the aside
# directly, the join-default is removed at that S-f seam, which is then weighed like any other (m123)". Reach report:
# 2-evidence/w105-reach-2026-12-04.md (3 Ne 7:1, 3 Ne 6:17 live candidates; review cases keep their lines)
W105 = os.environ.get("SEAM_W105", "0") == "1"
# SEAM_FROM_OBJ (default off): atu-nlp-wiki w112 (e), Stan 2026-12-05 ("w112 - e"); framework FW-BAR-COMP as amended
# (atu-method 6f63093): a verb is not separated "from its prepositional object" (Quirk Type II, §16.7, §16.56-58) "whether
# or not it can be omitted, so that preserve, save, deliver, defend, protect or keep with an object stays with its
# from-phrase, coordinated objects included". Ledger FROM_COMPLEMENT_FORCE_UNGROUNDED. Must-finds 1 Ne 5:14, Alma 58:8,
# Omni 1:6, Omni 1:2; Alma 9:10 stays barred; must-nots: a from-phrase on a verb off the list (2 Ne 10:8 "gathered in
# from their long dispersion, / from the isles"), a time from-phrase (2 Ne 1:24 "kept the commandments from the time")
FROM_OBJ = os.environ.get("SEAM_FROM_OBJ", "0") == "1"
W112E_VERBS = {"preserve", "save", "deliver", "defend", "protect", "keep"}
_W112E_TIME = {"time", "times", "day", "days", "year", "years", "hour", "henceforth", "thenceforth", "hence",
               "beginning", "generation", "generations", "age", "ages", "youth", "childhood", "infancy"}


def _w112e_from_ids(by, kids):
    """{from-token id: verb id} for each list verb that has an object and a from-phrase after it. The from-phrase is the
    verb's own (an obl with case from, or a clause with mark from), or - where the parse hangs it elsewhere - the one that
    opens right after the end of the verb's object phrase (Omni 1:2 \"to preserve my people, the Nephites, from falling\",
    parsed advcl>fought). A from-phrase naming a time is never the prepositional object."""
    out = {}
    for vid, v in by.items():
        if v.upos != "VERB" or (v.lemma or "").lower() not in W112E_VERBS:
            continue
        objs = [k for k in kids.get(vid, []) if k > vid and (by[k].deprel or "").split(":")[0] in ("obj", "iobj")]
        if not objs:
            continue
        obj_end = max(j for k in objs for j in _sub_ids(k, kids))
        cands = []
        for k in kids.get(vid, []):
            if k <= obj_end:
                continue
            for m in kids.get(k, []):
                if (by[m].form or "").lower() == "from" and (by[m].deprel or "") in ("case", "mark"):
                    cands.append((m, k))
        nxt = obj_end + 1
        while nxt in by and by[nxt].upos == "PUNCT":
            nxt += 1
        if nxt in by and (by[nxt].form or "").lower() == "from" and by[nxt].head and int(by[nxt].head) in by:
            cands.append((nxt, int(by[nxt].head)))
        for m, k in cands:
            words = {(by[j].form or "").lower() for j in _sub_ids(k, kids)} | {(by[k].form or "").lower()}
            if (by[k].form or "").lower() in _W112E_TIME or (by[k].upos in ("NOUN", "ADV") and words & _W112E_TIME
                                                                 and (by[k].form or "").lower() in _W112E_TIME):
                continue
            out.setdefault(m, vid)
    return out


# SEAM_W115A (default off): atu-nlp-wiki w115 (a), Stan 2026-12-05 ("w115 - a+b+c1"); FW-PERFORMATIVE as amended (atu-method
# 6f63093): a first-person performative frame "joins its content" by "a ratified join-default weighed by length, not a
# bar"; FW-QUOTE's moods gain interrogative. Must-find: Alma 5:9 "And again I ask, / were the bands of death broken" is
# no longer barred and carries the join-default weight. The indirect-speech bar stays (a complementizer, backshift)
W115A = os.environ.get("SEAM_W115A", "0") == "1"
W115A_JD = -2      # the join-default's weight, the size of the other ratified join-defaults (w54); a calibration start
_WH_Q = {"what", "who", "whom", "whose", "which", "why", "how", "where", "whither", "whence", "when",
         "wherein", "wherefore", "whereby", "whereunto"}   # archaic wh-words: a question only with inversion after


W115A_WISH_LOG = set()     # (verse, form) of every bare 'be' + plural subject the wish test catches - reported, not excluded
_SG3 = {"he", "she", "it"}


def _wish(qroot, by, kids):
    """w115 (a) as narrowed (FW-PERFORMATIVE, 817b24c: a direct question, command or wish): the formulaic subjunctive,
    Quirk §3.60 pp.157-158 - the content root, or its copula, is a bare-form verb (be; a lexical verb whose form is its lemma)
    with a subject before it, no auxiliary and no mark (\"wo be unto that man\", Mosiah 4:23; \"God save the Queen\"). The
    subject may be the nominal or interjection the parse hangs before the verb as reparandum / dislocated (\"wo\"). A lexical
    verb needs a third-person singular subject, so a plural present indicative is never a wish."""
    q = int(qroot.id)
    qk = kids.get(q, [])
    if any((by[k].deprel or "").split(":")[0] in ("mark", "aux") for k in qk):
        return False
    cop = [k for k in qk if (by[k].deprel or "").split(":")[0] == "cop"]
    v = cop[0] if cop else q
    vf, vl = (by[v].form or "").lower(), (by[v].lemma or "").lower()
    if by[v].upos not in ("VERB", "AUX") or vf != vl:
        return False
    # nsubj is the subject. reparandum / dislocated is a PARSE-TOLERANCE path only: the live parse reads 'wo' in 'wo be unto
    # that man' as INTJ/reparandum with 'be' the cop of 'man' (Mosiah 4:23, 12:26), a misparse the parse audit corrects to
    # nsubj of 'be', which the nsubj path then takes. expl is left out ([ours], atu-method 2026-12-05): BoFM's 'there be' is
    # the archaic plural indicative existential (Alma 7:7 'there be many things to come'); an existential's jussive takes
    # let ('let there be'; Quirk §3.60: the force 'may also be conveyed by let or may')
    subj = [k for k in qk if k < v and (by[k].deprel or "").split(":")[0] in ("nsubj", "reparandum", "dislocated")]
    if not subj:
        return False
    s = by[subj[0]]
    if vl == "be":
        if (s.form or "").lower() in ("they", "these", "those", "we", "ye", "you") or "Number=Plur" in (getattr(s, "feats", "") or ""):
            W115A_WISH_LOG.add((CURRENT_VERSE, " ".join((by[j].form or "") for j in sorted(kids.get(q, []) + [q])[:6])))
        return True
    return (s.form or "").lower() in _SG3 or "Number=Sing" in (getattr(s, "feats", "") or "") or s.upos == "PROPN"


def _interrogative(qroot, first_id, by, kids):
    """w115 (a) as Stan narrowed it (atu-method 817b24c): the content's own clause is a direct question - subject-operator
    inversion, an auxiliary / copula or the verb itself before the clause's subject, standing first or right after a
    fronted wh-word, and no mark or subordinator on the clause (\"were the bands of death broken\", \"what shall we do\",
    \"believest thou\"). Never the verb 'ask', never a question mark (FW-PUNCT): \"asked whether / if …\", \"asked that …\"
    and a declarative-order \"what they did\" are indirect and stay bound."""
    q = int(qroot.id)
    qk = kids.get(q, [])
    if any((by[k].deprel or "").split(":")[0] == "mark" for k in qk):
        return False
    subj = [k for k in qk if (by[k].deprel or "").startswith("nsubj")]
    if not subj:
        return False
    ops = [k for k in qk if (by[k].deprel or "").split(":")[0] in ("aux", "cop")] + [q]
    lead = min(ops)
    if lead > min(subj):
        return False
    # an inverted CONDITIONAL is no question (Quirk §15.36: "were it not for these things, Ammon … could not have
    # convinced", Alma 37:9; Mosiah 15:19): a finite clause with its own subject follows it in the sentence with no
    # coordinator, subordinator or relative word opening it - the apodosis. A question's following clause is coordinated
    # ("were the bands of death broken, and the chains …, were they loosed", Alma 5:9) or absent
    def _sub_(k):
        out_, st_ = {k}, list(kids.get(k, []))
        while st_:
            d_ = st_.pop(); out_.add(d_); st_ += kids.get(d_, [])
        return out_
    for c in sorted(by):
        if c <= q or (by[c].deprel or "").split(":")[0] in ("acl", "nsubj", "obj", "obl", "nmod", "appos", "conj") \
                or not any((by[k].deprel or "").startswith("nsubj") for k in kids.get(c, [])):
            continue
        first_c = min(j for j in _sub_(c) if by[j].upos != "PUNCT")
        if first_c <= q or c in _sub_(q) and (by[c].deprel or "").split(":")[0] in ("advcl", "ccomp", "csubj", "xcomp"):
            continue
        fw_ = by[first_c]
        if (fw_.deprel or "").split(":")[0] not in ("cc", "mark") and (fw_.form or "").lower() not in (
                "which", "who", "whom", "whose", "that", "what", "where", "when", "whither"):
            return False
    if lead == first_id:
        return True
    words = [j for j in range(first_id, lead) if j in by and by[j].upos != "PUNCT"]
    return len(words) == 1 and (by[words[0]].form or "").lower() in _WH_Q


def w112e_bar(w1, w2, by, kids):
    """The w112 (e) bar: the list verb is on the first line and the from of its prepositional object on the second."""
    ids1 = {int(x.id) for x in w1 if x.id and by.get(int(x.id)) is x}
    ids2 = {int(x.id) for x in w2 if x.id and by.get(int(x.id)) is x}
    for m, vid in _w112e_from_ids(by, kids).items():
        if vid in ids1 and m in ids2:
            return ("[grammar] a verb is cut from its prepositional object (w112 (e): preserve … his household / from "
                    "perishing)")
    return None


# SEAM_W142 (default off; ledger W142_WITH_OBJECT_BAR): atu-nlp-wiki w142 (b), audited cb837f4; Stan 2026-12-06: "All are
# approved", on his 1 Ne 6:6 "It feels to me like occupy can't be split from with" (m138). framework FW-BAR-COMP: "It covers
# a with-phrase after the object of a verb on a closed, hand-graded list, active voice only". The list is this hand list, by
# lemma, never computed from the parse (w142's option (d) refused). Tier 1, Quirk's listed with-verbs (§16.8 p.1159, Table
# 16.57 pp.1210-1211): provide, furnish, supply, ply, charge, compare. Serve (w142's feeding sense) is off the list
# (atu-method's ruling on ab8add3): the corpus has no feeding-sense site; its six "serve … with" sites are manner ("serve him
# with all your whole souls", Mosiah 2:21), graded unbarred and not sent to review. Tier 2, the
# fill-type set, the object the container or surface and "with" what fills or covers it: fill, cover, load, spray, plant,
# occupy (carrying the frame to occupy is the wiki's analysis). Instrument, manner and accompaniment "with" on any other verb
# stay unbarred ("smote him / with the sword"); a passive is never barred. Review, not barred (w142: "go to review when they
# arise"): arm, encircle, clothe, bless, entrust; a layout that breaks between such a verb's object and its with-phrase
# sends the verse to review (m41, published layout kept). Only the seam at the with is barred: a seam inside the with-phrase
# is the size rules' (1 Ne 6:6's "…not of worth / unto the children of men" was the 25-word proxy's forced split, a line of
# 35 syllables inside the bound - SEAM_SYLLABLE_BOUND)
W142 = os.environ.get("SEAM_W142", "0") == "1"
W142_TIER1 = {"provide", "furnish", "supply", "ply", "charge", "compare"}
W142_TIER2 = {"fill", "cover", "load", "spray", "plant", "occupy"}
W142_REVIEW_VERBS = {"arm", "encircle", "clothe", "bless", "entrust"}
W142_REACH = set()        # (verse, verb, with-phrase head): every seam the bar closed
W142_REVIEW = set()       # (verse, band): a layout breaking a review verb's object from its with-phrase - review
W142_REVIEW_SITES = set()   # (verse, verb, with-phrase head, "broken" | "joined", band): every review-verb site the layout met


def _w142_passive(vid, by, kids):
    """A passive verb: a passive subject or auxiliary, or a past participle hung on a noun or clause with neither a subject
    nor an auxiliary of its own ("a land filled with …")."""
    ks = kids.get(vid, [])
    if any((by[k].deprel or "") in ("aux:pass", "nsubj:pass", "csubj:pass") for k in ks):
        return True
    v = by[vid]
    return "VerbForm=Part" in (getattr(v, "feats", "") or "") and "Tense=Past" in (getattr(v, "feats", "") or "") \
        and (v.deprel or "").split(":")[0] in ("acl", "amod") \
        and not any((by[k].deprel or "").split(":")[0] in ("nsubj", "aux") for k in ks)


def _w142_with_ids(by, kids, verbs):
    """{with-token id: verb id} for each active verb whose lemma is in `verbs` with an object after it and a with-phrase after
    the object: the verb's own with-phrase (an obl with case "with") after the object's last word, or one the parse hangs on
    the object's head (nmod) - the with-phrase of these verbs whatever the parse attaches it to."""
    out = {}
    for vid, v in by.items():
        if v.upos != "VERB" or (v.lemma or "").lower() not in verbs or _w142_passive(vid, by, kids):
            continue
        objs = [k for k in kids.get(vid, []) if k > vid and (by[k].deprel or "").split(":")[0] in ("obj", "iobj")]
        if not objs:
            continue
        obj_end = max(j for ob in objs for j in _sub_ids(ob, kids))
        # the verb's own with-phrase after the whole object; or a with-phrase the parse hangs on the object's head after it
        hosts = [(k, obj_end) for k in kids.get(vid, []) if (by[k].deprel or "").split(":")[0] == "obl"] + \
            [(k, ob) for ob in objs for k in kids.get(ob, []) if (by[k].deprel or "").split(":")[0] == "nmod"]
        for k, after in hosts:
            for m in kids.get(k, []):
                if (by[m].form or "").lower() == "with" and (by[m].deprel or "") == "case" and m > after:
                    out.setdefault(m, vid)
    return out


def w142_bar(w1, w2, by, kids):
    """The w142 bar: a tier-1 or tier-2 verb's object is on the first line and the with of its with-phrase on the second."""
    ids1 = {int(x.id) for x in w1 if x.id and by.get(int(x.id)) is x}
    ids2 = {int(x.id) for x in w2 if x.id and by.get(int(x.id)) is x}
    for m, vid in _w142_with_ids(by, kids, W142_TIER1 | W142_TIER2).items():
        if vid in ids1 and m in ids2:
            W142_REACH.add((CURRENT_VERSE or "", by[vid].form or "", by[int(by[m].head)].form or ""))
            return ("[grammar] a verb's object is cut from its with-phrase (w142 (b): occupy these plates / with things)")
    return None


def w142_review_check(out, sents, band):
    """After layout: every review verb's with-phrase site (arm, encircle, clothe, bless, entrust, serve) on the laid-out lines -
    broken (a line end between the object and the with) sends the verse to review; joined is listed only."""
    if not sents:
        return
    v = Verse(list(out), sents)
    ends, acc = set(), 0
    for ln in out[:-1]:
        acc += len(al(ln)); ends.add(acc)
    for s in sents:
        by, kids, _ = sp._tree(s)
        for m, vid in _w142_with_ids(by, kids, W142_REVIEW_VERBS).items():
            if id(by[vid]) not in v.off or id(by[m]) not in v.off:
                continue
            lo, hi = v.off[id(by[vid])], v.off[id(by[m])]
            broken = any(lo < e <= hi for e in ends)
            W142_REVIEW_SITES.add((CURRENT_VERSE or "", (by[vid].lemma or "").lower(), by[int(by[m].head)].form or "",
                                   "broken" if broken else "joined", band))
            if broken:
                W142_REVIEW.add((CURRENT_VERSE, band))


# SEAM_W164 (default off; atu-nlp-wiki w164 (a), w167 (a), w165 (a), audited 52be987; carried in framework FW-BAR-COMP,
# atu-method 1bc8731): FW-BAR-COMP's prepositional-object list. The canon (FW-BAR-COMP, graded list): "Added by atu-nlp-wiki
# w164 (a) ... sourced, leave unto (2 Ne 4:9 ...), resolve upon (Alma 52:21, 54:3 ...), wait for (2 Ne 6:13 ...), and grant
# unto (Alma 12:9 ...), already listed by readers-bofm, now sourced; carried, the wiki's analysis, stand before (Alma 24:15,
# 3 Ne 28:31 ...), rejoice over (Alma 48:25 ...) and attain to (Jacob 4:12 ...). A join weight, not a bar: awake to, make
# unto/to, beg for, reign over, rest for, sorrow for, stand against. ... approach + its place phrase (towards, Alma 49:1;
# near, Alma 50:5) is a carried bar too (atu-nlp-wiki w167 (a) ...). The listed pairs are barred in the passive too
# (atu-nlp-wiki w165 (a) ...): deprive of (Alma 6:5), confine to (Alma 7:1), fill with (Alma 22:31, Moroni 7:48), cover with
# (Ether 14:21), and compare ... unto (1 Ne 10:12, 15:12) by w119's carry ... This lifts w142's active-only limit for these
# pairs only, not w112's passive. Unlisted passives (people with Mosiah 8:8, consign to Alma 42:1, raise to Alma 11:45,
# receive into Alma 40:12, rack with Mormon 9:3) stay in review."
# Site, as required_pp reads a listed verb (framework l.42ff): the verb's FIRST prepositional phrase after it (its own obl,
# not a by-agent, not a time phrase), when that phrase's preposition (its case / fixed word, by form: the parse lemmatizes
# "unto" as "to") is the listed one; the break falls anywhere between the verb and that preposition. The bar pairs hold in
# either voice ([ours]: w165's "the listed pairs are barred in the passive too"; for deprive of / confine to / compare unto
# the active is FW-BAR-COMP's list itself); fill with / cover with in the active stay W142's (object then with), so here they
# bar the passive only - w165's lift of w142's active-only limit, these pairs only. The weight pairs take a join weight of
# the join-default's size (-2, FW-KEEP-JD's magnitude; [ours]: the canon names no size) at the same site, either voice.
# Lemmas are the parse's: "begged" / "begging" are lemmatized "begg" (Mosiah 4:20), a parse gap (lever 2), not patched here
W164 = os.environ.get("SEAM_W164", "0") == "1"
W164_BAR = {"leave": {"unto"}, "resolve": {"upon"}, "wait": {"for"}, "grant": {"unto"}, "stand": {"before"},
            "rejoice": {"over"}, "attain": {"to"}, "approach": {"towards", "toward", "near"},
            "deprive": {"of"}, "confine": {"to"}, "compare": {"unto", "like"}, "fill": {"with"}, "cover": {"with"}}
W164_PASSIVE_ONLY = {"fill", "cover"}       # the active is W142's (object + with)
W164_WEIGHT = {"awake": {"to"}, "make": {"unto", "to"}, "beg": {"for"}, "reign": {"over"}, "rest": {"for"},
               "sorrow": {"for"}, "stand": {"against"}}
W164_W = 2
W164_LOG = set()          # (verse, band, kind, verb lemma, preposition): every bar / weight the list fired


def _w164_sites(by, kids, table, passive_only=frozenset()):
    """{preposition-token id: (verb id, lemma, preposition)} for each verb in `table` whose first prepositional phrase
    after it opens on a listed preposition"""
    out = {}
    for vid, v in by.items():
        lem = (v.lemma or "").lower()
        if v.upos not in ("VERB", "AUX") or lem not in table:
            continue
        if lem in passive_only and not _w142_passive(vid, by, kids):
            continue
        post = sorted(c for c in kids.get(vid, []) if c > vid and (by[c].deprel or "").split(":")[0] == "obl"
                      and (by[c].deprel or "") != "obl:agent" and slot_of(c, by, kids) != "time"
                      and any((by[m].deprel or "") in ("case", "fixed") for m in kids.get(c, [])))
        if not post:
            continue
        c = post[0]
        cs = sorted(m for m in kids.get(c, []) if (by[m].deprel or "") in ("case", "fixed") and m > vid)
        if cs and (by[cs[0]].form or "").lower() in table[lem]:
            out[cs[0]] = (vid, lem, (by[cs[0]].form or "").lower())
    return out


def w164_bar(w1, w2, by, kids):
    """The w164 / w165 / w167 bar: a listed verb on the first line, the listed preposition of its first phrase on the second."""
    ids1 = {int(x.id) for x in w1 if x.id and by.get(int(x.id)) is x}
    ids2 = {int(x.id) for x in w2 if x.id and by.get(int(x.id)) is x}
    for m, (vid, lem, prep) in _w164_sites(by, kids, W164_BAR, W164_PASSIVE_ONLY).items():
        if vid in ids1 and m in ids2:
            W164_LOG.add((CURRENT_VERSE or "", CURRENT_BAND or "", "bar", lem, prep))
            return (f"[grammar] a verb is cut from its prepositional object (FW-BAR-COMP, w164 (a) / w165 (a) / w167 (a): "
                    f"{lem} / {prep})")
    return None


def w164_weight(w1, w2, by, kids):
    """The w164 (a) join weight pairs at the same site: (lemma, preposition) or None."""
    ids1 = {int(x.id) for x in w1 if x.id and by.get(int(x.id)) is x}
    ids2 = {int(x.id) for x in w2 if x.id and by.get(int(x.id)) is x}
    for m, (vid, lem, prep) in _w164_sites(by, kids, W164_WEIGHT).items():
        if vid in ids1 and m in ids2:
            return lem, prep
    return None


# SEAM_W108 (default off): FW-BAR-COMP "reaches an extraposed subject next to its predicate" (atu-nlp-wiki w108 (b), audited
# b13d4bc; Stan 2026-12-05: "'it is expedient' or whatever, to me, doesn't pass the 'i am an ATU' bar"): "it is expedient /
# that …" never breaks, for a that-, to- or if-clause after anticipatory 'it' (Quirk p.89; §18.33 p.1391 "the POSTPONED
# SUBJECT"). "And it came to pass that" stays w66's. A participant phrase between (a passive's by-agent, an experiencer /
# beneficiary 'for me', a recipient 'unto me') does not part them (3 Ne 12:27 stays joined); an interrupting adjunct does -
# that seam is w108 (b) (2)'s, not this bar's. W108_IT: which 'it' is anticipatory - "expl" (the parser's or the audit's
# label) or "expl+nsubj" (also a subject 'it' whose predicate has no other subject; measured, not ruled)
W108 = os.environ.get("SEAM_W108", "0") == "1"
W108_IT = os.environ.get("SEAM_W108_IT", "expl")
W108_MARKS = ("that", "to", "if")
W108_CLAUSE_RELS = ("csubj", "advcl", "ccomp", "acl", "xcomp")


def w108_site(f, by, kids):
    """The extraposed-subject construction a clause opened at token f belongs to: (P, C, it, why-not) - P the predicate, C the
    clause's head, 'it' the anticipatory pronoun; None when f opens no such clause."""
    t = by.get(f)
    if t is None or (t.deprel or "") != "mark" or (t.form or "").lower() not in W108_MARKS or not t.head:
        return None
    C = int(t.head)
    if C not in by or (by[C].deprel or "").split(":")[0] not in W108_CLAUSE_RELS or not by[C].head:
        return None
    # the clause opens at its mark: nothing of the clause stands before f
    if any(k < f and by[k].upos != "PUNCT" for k in _sub_ids(C, kids)):
        return None
    P = int(by[C].head)
    if P not in by or P > f:
        return None
    rels = lambda k: [(by[c].deprel or "").split(":")[0] for c in kids.get(k, [])]
    its = [c for c in kids.get(P, []) if (by[c].form or "").lower() == "it" and c < P
           and ((by[c].deprel or "") == "expl"
                or (W108_IT == "expl+nsubj" and (by[c].deprel or "").split(":")[0] == "nsubj"
                    and sum(1 for r in rels(P) if r in ("nsubj", "csubj")) == 1))]
    if not its:
        return None
    # a cleft is no extraposition (atu-method 0bce994: "a cleft's that-clause is not a postponed subject"): Mormon 4:4 "it was
    # because the armies … went up … that they began" - the parse has no cleft analysis (ledger PARSE_IT_CLEFT), but its
    # signature is a subordinator standing between 'it' and the predicate (an extraposition inside a subordinate clause has
    # its mark before 'it': "if it be expedient that …")
    if any((by[c].deprel or "") == "mark" and its[0] < c < P for c in kids.get(P, [])):
        return None
    # "it came to pass that" / "it shall come to pass that" stays w66's
    if (by[P].lemma or "").lower() in ("come", "pass") and ((by[C].form or "").lower() == "pass"
                                                          or any((by[k].form or "").lower() == "pass" for k in range(P, f))):
        return None
    return P, C, its[0]


def _sub_ids(h, kids):
    out, st = {h}, list(kids.get(h, []))
    while st:
        d = st.pop(); out.add(d); st += kids.get(d, [])
    return out


def _w108_chain(P, by, kids):
    """The predicate's verb chain: P and its open complements (xcomp with no subject or mark of its own - "it is made / known
    unto you", Alma 7:20; FW-BAR-COMP's verb chain)."""
    out, st = [P], [P]
    while st:
        h = st.pop()
        for c in kids.get(h, []):
            if (by[c].deprel or "").split(":")[0] == "xcomp" and not any(
                    (by[k].deprel or "").split(":")[0] in ("mark", "nsubj") for k in kids.get(c, [])):
                out.append(c); st.append(c)
    return out


def w108_between(P, f, by, kids):
    """What stands between the predicate P and the clause opening at f: None if a word there is not the predicate's own or a
    clause of the predicate's own stands there (no postponed-subject construction at all); else the list of interrupting
    adjuncts' ids (empty: nothing interrupts). A participant - a by-agent, an obl on for / unto / to - is not an adjunct."""
    sub = _sub_ids(P, kids)
    for j in range(P + 1, f):
        if j not in by or by[j].upos == "PUNCT":
            continue
        if j not in sub:
            return None
    chain = _w108_chain(P, by, kids)
    adj = []
    for c in [c for h in chain for c in kids.get(h, [])]:
        if not (P < c < f) or c in chain:
            continue
        r = by[c].deprel or ""
        # (a clause: verbal, or with its own mark / subject - not a nominal predicative the parser calls xcomp, "it seemeth
        # a pity unto me", 3 Ne 3:3; a relative on the predicate noun is part of its phrase, 2 Ne 9:16)
        if r.split(":")[0] in ("acl", "ccomp", "csubj", "xcomp", "parataxis") and r != "acl:relcl" \
                and (by[c].upos in ("VERB", "AUX") or any((by[k].deprel or "").split(":")[0] in ("mark", "nsubj")
                                                          for k in kids.get(c, []))):
            return None
        # a vocative between interrupts too (atu-method 0bce994: 3 Ne 3:3 "a pity unto me, most noble Lachoneus, that …"
        # is a part 2 review candidate, its published lines kept - not barred)
        if r.split(":")[0] in ("advmod", "advcl", "obl", "vocative") and r != "obl:agent":
            if r.split(":")[0] == "advmod" and by[c].upos == "PART":
                continue                    # negation is the predicate's polarity, no adjunct ("it mattereth not that", 1 Ne 6:3)
            cases = [(by[k].form or "").lower() for k in kids.get(c, []) if (by[k].deprel or "") == "case"]
            if r.split(":")[0] == "obl" and any(x in ("for", "unto", "to") for x in cases):
                continue
            adj.append(c)
    return adj


def w108_adjacent(P, f, by, kids):
    """Nothing interrupts between the predicate P and the clause opening at f (w108_between: the predicate's own material,
    participants allowed, no adjunct, no clause of its own)."""
    return w108_between(P, f, by, kids) == []



# SEAM_W108B (default off): w108 (b) (2), narrowed (atu-nlp-wiki; atu-method 60e0fe5) - an adjunct interrupting the predicate
# and its postponed subject. The break BEFORE it, which leaves the predicate at a line's end, stays barred (w50). The break
# AFTER it is the S-f resumption, licensed only where Stan read the piece as an aside ("i'd allow it here, but only because
# i'm reading 'according to...' as an interjection"): Alma 41:2. "Nothing structural tells an aside from an integrated
# adjunct", so every other candidate goes to review, its published lines kept (m41). A candidate is an adjunct of the
# predicate (w108_between: not required, not a participant - a by-agent, a for / unto / to phrase) before the clause.
W108B = os.environ.get("SEAM_W108B", "0") == "1"
W108B_LICENSED = {"alma 41:2"}        # Stan's ruling, verse by verse (FW-SEAM-SC); not a structural class
# named for review by FW-SEAM-SC whatever its label (atu-method 0cebecc): Alma 7:20 "made known unto you, by the testimony
# of his word, that …" - obl:agent or instrument, UD does not decide (u/dep/obl-agent); never barred by part 1, held for review
W108B_REVIEW_NAMED = {"alma 7:20"}
W108B_REVIEW = set()                   # (verse, band): structural candidates sent to review


def w108_interrupted(f, by, kids):
    """(P, C, it, f, adjunct ids) for a postponed subject clause at mark f whose predicate is interrupted by an adjunct."""
    st = w108_site(f, by, kids)
    if not st:
        return None
    adj = w108_between(st[0], f, by, kids)
    return st + (f, adj) if adj else None


def w108b_seam(x, by, kids):
    """Where a seam before token x falls in an interrupted construction: ("before", site) between the predicate and the
    first adjunct; ("after", site) between the last adjunct word and the mark; ("inside", site) within the adjuncts."""
    for f in sorted(by):
        if f < x or (by[f].deprel or "") != "mark" or (by[f].form or "").lower() not in W108_MARKS:
            continue
        it = w108_interrupted(f, by, kids)
        if it and it[0] < x:
            lo = min(k for a in it[4] for k in _sub_ids(a, kids))
            hi = max(k for a in it[4] for k in _sub_ids(a, kids))
            return ("before" if x <= lo else "after" if x > hi else "inside"), it
    return None


def w108b_candidates(sents):
    """The verse's interrupted constructions (any layout) - the structural review candidates."""
    out = []
    for s in sents:
        by = {int(t.id): t for t in s if str(t.id).isdigit()}
        kids = {}
        for t in s:
            if t.head and int(t.head) in by:
                kids.setdefault(int(t.head), []).append(int(t.id))
        for f in sorted(by):
            if (by[f].deprel or "") == "mark" and (by[f].form or "").lower() in W108_MARKS:
                it = w108_interrupted(f, by, kids)
                if it:
                    out.append((by[it[0]].form, [by[a].form for a in it[4]], by[f].form))
    return out


def w108_cut(x, by, kids):
    """The construction a seam before token x cuts: a postponed subject clause (opening at its mark f >= x) whose predicate P
    stands before x, with nothing but P's own non-adjunct material between - so the seam is at the mark itself or inside a
    participant phrase before it (1 Ne 7:1 "it was not meet for him, / Lehi, that he should take": "the break before it,
    which leaves the predicate at a line's end, stays barred", FW-BAR-COMP). (P, C, it, f) or None."""
    for f in sorted(by):
        if f < x or (by[f].deprel or "") != "mark" or (by[f].form or "").lower() not in W108_MARKS:
            continue
        st = w108_site(f, by, kids)
        if st and st[0] < x and w108_adjacent(st[0], f, by, kids):
            return st + (f,)
    return None


def w108_bar(w1, w2, by, kids):
    """The w108 (b) bar: line 1 holds the predicate (after anticipatory 'it') and line 2 its postponed subject clause, with
    nothing interrupting between (w108_cut)."""
    ids1 = {int(x.id) for x in w1 if x.id and by.get(int(x.id)) is x}
    ids2 = [int(x.id) for x in w2 if x.id and by.get(int(x.id)) is x and x.upos != "PUNCT"]
    if not ids1 or not ids2:
        return None
    if CURRENT_VERSE in W108B_REVIEW_NAMED:
        return None                        # review's, not the bar's (FW-SEAM-SC names it; atu-method 0cebecc)
    site = w108_cut(min(ids2), by, kids)
    if site is None or site[0] not in ids1:
        return None
    return ("[grammar] an extraposed subject is cut from its predicate (w108 (b): it may suffice / if I only say; "
            "Quirk §18.33 the postponed subject)")
# SEAM_ADV_MARK: an adverbially-marked participle clause is no complement (Moroni 9:9; atu-method 2026-12-04)
ADV_MARK = os.environ.get("SEAM_ADV_MARK", "0") == "1"
ADV_SUBORD = {"after", "before", "when", "while", "until", "till", "since", "as", "if", "though", "although", "because", "whilst"}
W105_LOG = set()


def w105_aside(F, i, by, kids, span):
    """SEAM_W105: the line before the break (at token i) ends a nonrestrictive aside on the frame F's last noun - an
    appositive (not a bare name), a which / who relative on a named or reviewed-describing head, or a yea / even restatement
    of the frame (F itself, a bare noun phrase after yea / even: "in this same year, yea, the thirtieth year, / they", 3 Ne
    7:1). A that- or zero relative defines (no aside); other relatives and participles are review cases (no lift)."""
    r_ = lambda k: (by[k].deprel or "").split(":")[0]
    last = max((k for k in by if k < i and by[k].upos != "PUNCT"), default=None)
    if last is None:
        return False
    # the yea / even restatement: F has no preposition and a yea / even stands right before it
    lo = min(ss_ for ss_ in range(span[F][0], span[F][1] + 1) if ss_ in by and by[ss_].upos != "PUNCT")
    before = max((k for k in by if k < lo and by[k].upos != "PUNCT"), default=None)
    # a bare noun phrase: F is nominal and the phrase does not open on a preposition (its own first word, not F's case
    # children - a misattached preposition escapes those: 4 Ne 1:35 "yea, in the two hundred … year", "in" on "hundred")
    bare_np = by[F].upos in ("NOUN", "PROPN", "NUM") and by[lo].upos != "ADP" \
        and not any(r_(c) == "case" for c in kids.get(F, []))
    if before is not None and (by[before].form or "").lower() in ("yea", "even") and bare_np:
        return True
    # ... or an appositive restatement with no marker: a bare noun phrase right after a sister frame ending on a pronoun or noun
    # ("in the commencement of this, the thirtieth year, / they were", 3 Ne 6:17 - the parse hangs "the thirtieth year" on the
    # clause beside the frame)
    if before is not None and by[before].upos in ("PRON", "NOUN", "PROPN") and bare_np \
            and F in by and by[F].head and int(by[F].head) in by:
        for S0 in kids.get(int(by[F].head), []):
            if S0 != F and r_(S0) in ("obl", "advmod") and S0 < F and max(
                    (k for k in _sub_ids(S0, kids) if k in by and by[k].upos != "PUNCT"), default=None) == before:
                return True
    for A in by:
        if r_(A) not in ("appos", "acl") or not by[A].head or not (span[F][0] <= int(by[A].head) <= span[F][1]):
            continue
        if max(k for k in range(span[A][0], span[A][1] + 1) if k in by and by[k].upos != "PUNCT") != last:
            continue
        n = int(by[A].head)
        if r_(A) == "appos":
            return not (by[A].upos == "PROPN" and not any(by[k].upos != "PUNCT" for k in kids.get(A, [])))
        rw = [k for k in range(span[A][0], span[A][1] + 1) if k in by and (by[k].form or "").lower() in ("which", "who", "whom", "whose")]
        if rw and (by[n].upos == "PROPN" or clause_key(by, kids, A) in DESCRIBED):
            return True
        return False
    return False


def _w54_slot(F, by, kids, span):
    """SEAM_D3_INSIDE: the phrase frame F is a time or place frame (its slot, or a time / place word heading it or the
    noun it measures: "in the commencement of the twenty and ninth year")."""
    if slot_of(F, by, kids) in ("time", "place"):
        return True
    TP = set(SLOT_TIME) | set(SLOT_PLACE) | set(bm.TIME_NOUNS) | set(bm.PLACE_NOUNS) | {"then", "now", "there", "thence", "hence"}
    lem = lambda j: (by[j].lemma or by[j].form or "").lower()
    if lem(F) in TP:
        return True
    # the head only measures a time noun it governs ("in the commencement of the twenty and ninth year") - never any word
    # deeper in the phrase ("because of the glory of the WORLD" is a cause frame, 2 Ne 27:16)
    return lem(F) in ("commencement", "beginning", "end", "close", "space", "course", "midst", "middle") and any(
        (by[c].deprel or "").split(":")[0] == "nmod" and lem(c) in TP for c in kids.get(F, []))


def frame_edge_at(i, by, kids, span):
    """SEAM_D3_INSIDE: the fronted frame (its token id) when the break before token i falls between it and the clause it
    opens, else None."""
    r_ = lambda k: (by[k].deprel or "").split(":")[0]
    before = [k for k in sorted(by) if k < i and by[k].upos != "PUNCT"]
    after = [k for k in sorted(by) if k >= i and by[k].upos != "PUNCT"]
    if not before or not after:
        return None
    last, first = before[-1], after[0]
    # a clause inside: a subordinator, or a predicate with a subject of its own - a verb, or a non-verb with its copula
    # ("because of their cursing which was upon them", 2 Ne 5:24; "the people that were in the land", Alma 15:15)
    clausal = lambda k: any(j in by and (r_(j) == "mark" or ((by[j].upos in ("VERB", "AUX") or any(r_(x) == "cop" for x in kids.get(j, [])))
                                                         and any(r_(x) in ("nsubj", "csubj") for x in kids.get(j, []))))
                            for j in range(span[k][0], span[k][1] + 1))
    for F in by:
        if r_(F) not in ("obl", "advmod", "advcl") or not by[F].head or int(by[F].head) not in by:
            continue
        lo, hi = span[F]
        if max((k for k in range(lo, hi + 1) if k in by and by[k].upos != "PUNCT"), default=None) != last:
            continue
        if r_(F) != "advcl" and clausal(F):
            continue                       # a phrase frame has no clause inside it
        # a clause frame is a circumstance (when, if, as, after, because …), never a purpose or complement clause the parse
        # fronted by mistake ("To turn away … / that widows may be their prey", 2 Ne 20:2; "that your days shall not be
        # prolonged in the land, / for the Lamanites", Alma 9:18)
        if r_(F) == "advcl" and any(r_(m) == "mark" and (by[m].form or "").lower() in ("to", "that", "lest") for m in kids.get(F, [])):
            continue
        c = int(by[F].head)
        # the clause it opens is finite: not a participle or infinitive clause ("my father, Lehi, having dwelt at Jerusalem
        # in all his days", 1 Ne 1:4 - a parenthetical absolute the parse hangs "commencement" on)
        if any(r_(x) in ("aux", "cop", "mark") and (by[x].form or "").lower() in ("having", "being", "to") for x in kids.get(c, [])):
            continue
        if c < first or not any(r_(x) in ("nsubj", "csubj", "expl") and span[x][0] >= first for x in kids[c]):
            continue
        if any(r_(x) == "mark" and x >= first for x in kids[c]):
            continue                       # the clause's own subordinator follows the break: what precedes it is outside
            # the clause, not its frame ("if ye persist …, / for the Lamanites shall be sent", Alma 9:18)
        if any(x != F and span[x][0] < first and r_(x) not in _D3B_CONNECT
               and not (r_(x) in ("obl", "advmod", "advcl") and (r_(x) == "advcl" or not clausal(x))) for x in kids[c]):
            continue                       # the clause began before the frame
        # the word after the break belongs to the clause itself (its subject, auxiliary, verb or a connective of it), not to a
        # second stacked frame: "because of the glory of the world / and to get gain / will they say" (2 Ne 27:16) and
        # "after three days, / having counseled with his priests, / he caused" (Mosiah 17:6) break between frames
        x0 = next((x for x in kids[c] if span[x][0] <= first <= span[x][1]), c)
        if x0 != c and r_(x0) not in ("nsubj", "csubj", "expl", "aux", "cop", "cc", "mark", "discourse", "punct"):
            continue
        return F
    return None


# SEAM_FRAME_JOIN (default off; atu-method ledger W98_FRAME_JOIN_NOT_BUILT + W101_FRONTED_FRAMES_JOIN, one mechanism; framework
# FW-KEEP-JD, FW-MOT-D3 / w98 (f), w106 (f), w100 (a), w101 (a), w137 (b), w138 (c), w139 (a), FW-KEEP-CEIL, FW-SIZE-OUTER):
# EVERY fronted frame clause joins its main clause by default below the outer bound, given or new - no content release, and
# length never releases it below the bound (the join-default's threshold is not lowered on a long line, FW-KEEP-CEIL).
# Reached, by the frame's own subordinator (a closed grammatical class, stated once in _FJ_MARK): temporal (w98 (1) as
# w106 (f) widened it), conditional (if, inasmuch as; a subject-auxiliary inverted conditional, "had we remained", "were it
# not for"), causal (because), concessive (though, although, notwithstanding), proportional and every other fronted "as"
# (a27's correlative "as (much as) … (even) so", w101 (a); the oath formula "as the Lord liveth", w137 (b); a temporal as,
# w98), whether (w137 (b)), the free-choice frame (w137 (b): its pronoun, _FJ_FREE) and fronted purpose (to, lest, that +
# may / might: w139 (a)). After "And it came to pass" / "And it shall come to pass" (the future form where SEAM_FRAME_FUTURE
# applies), ANY circumstance of the clause the formula introduces, phrase or clause, joins it (w98 (2), w100 (a)). Not
# reached: fronted where / save / since clauses (FW-KEEP-JD: "not ruled"; except / unless are read with save, insomuch as
# with since - its 'since' reading, framework l.127) and every other fronted clause (a participle, by + -ing, for), unless
# the formula introduces it. A frame joins its FIRST main clause whatever its scope (w138 (c)): the site is the seam
# between the frame and the predicate it hangs on, wherever that seam falls between them. Trailing clauses are unchanged
# (w57; m119 still lifts a trailing reason join): a frame must stand wholly before its predicate, with nothing of its
# clause before it but connectives and other frames. Not at a seam inside the frame (a27's site, atu-method on 98b2327),
# nor across an interrupting piece the class does not reach (2 Ne 9:16: an interposed for-clause between oath formula and
# oath, FW-KEEP-JD). w97: no D3 point scores at the site. Past the bound OUTER_ATU's rule governs (a frame never leaves its
# main clause: outer_open (3)) - not duplicated here. The input's own breaks at a site join (frame_input_join)
FRAME_JOIN = os.environ.get("SEAM_FRAME_JOIN", "0") == "1"
SYLLABLE_BOUND = os.environ.get("SEAM_SYLLABLE_BOUND", "0") == "1"   # the outer bound in syllables (split_line)


def within_bound(words):
    """FW-SIZE-OUTER under SEAM_SYLLABLE_BOUND (atu-method's OUTER_BOUND_WORD_PROXY; its definition, 2026-12-06): is a line of
    these words within the outer bound - at most 35 syllables (W102_SYL), the frame-marker not counted (line_syllables),
    exactly 35 within; nothing else, and no word count is an alternative test either way (3 Ne 2:18's 24-word line of 43
    syllables is past it; Mosiah 18:10's 26-word line of 35 and Alma 19:11's 35 are within). THE one bound test: the three
    branches that each carried a copy (frame-batch's split_line test and _fj_past_bound, w135-w142's _past_bound_words and
    split_line fix, w148-trail's within_bound) were reconciled into it on integration; split_line's forced-split test under
    the switch, SEAM_FRAME_JOIN's displacement veto and SEAM_W130's span test all read it. Punctuation-only words are
    dropped, so it takes a line's .split() or a span's token forms alike."""
    return line_syllables([x for x in words if re.sub(r"[^A-Za-z]", "", x)]) <= W102_SYL
FRAME_JOIN_LOG = set()      # (verse, band, kind, frame words, main-clause words): a seam the frame join held (scored)
FRAME_JOIN_INPUT = set()    # (verse, kind, break shown): an input break joined at a frame site
FRAME_JD_TAG = "FRAME_JD"   # marks the frame join-default in a seam's reasons (no length-lowered threshold)
# the closed class of fronted-frame subordinators, by the frame type the canon rules (FW-KEEP-JD); a word not listed is
# not reached (_FJ_NOT, named for the report)
FRAME_WHETHER = set()      # (verse, band, head lemma): a whether-clause the parse hangs as an advcl - ruling (6), review
_FJ_MARK = {"when": "temporal", "whenever": "temporal", "whensoever": "temporal", "while": "temporal", "whilst": "temporal",
            "after": "temporal", "before": "temporal", "until": "temporal", "till": "temporal", "ere": "temporal",
            "as": "as", "if": "conditional", "inasmuch": "conditional", "because": "causal",
            "though": "concessive", "although": "concessive", "notwithstanding": "concessive", "albeit": "concessive",
            "whether": "whether", "lest": "purpose", "to": "purpose"}
_FJ_NOT = {"since", "where", "whereas", "wheresoever", "whither", "whithersoever", "save", "except", "unless", "insomuch",
           "for", "by", "without", "instead", "that"}
_FJ_FREE = {"whoso", "whosoever", "whomsoever", "whatsoever", "whatever", "whoever", "however", "howsoever"}
_FJ_MODAL = {"may", "might", "mayest", "mightest"}


def frame_kind(F, by, kids, span):
    """SEAM_FRAME_JOIN: (kind, reached) of the fronted frame F - its own subordinator read in _FJ_MARK, else the free-choice
    pronoun opening it, else a subject-auxiliary inversion (an inverted conditional), else "as much as" heading a clausal
    phrase; anything else is not reached (a participle, a phrase, by + -ing ...)."""
    r_ = lambda k: (by[k].deprel or "").split(":")[0]
    f_ = lambda k: (by[k].form or "").lower()
    subs = sorted(k for k in kids.get(F, []) if k < F and r_(k) in ("mark", "advmod") and (f_(k) in _FJ_MARK or f_(k) in _FJ_NOT))
    if subs:
        w = f_(subs[0])
        if w == "that" or (w == "in" and any(f_(k) == "order" for k in kids.get(F, []))):
            # a finite purpose clause: that + may / might (a21's form), fronted (w139 (a)); any other fronted that-clause
            # ("now that", a result) is not reached
            if any(r_(k) == "aux" and f_(k) in _FJ_MODAL for k in kids.get(F, [])):
                return "purpose", True
            return "that", False
        if w == "for" and any(r_(k) == "mark" and f_(k) == "to" for k in kids.get(F, [])):
            return "purpose", True
        if w in ("unless", "except") and any(r_(k) in ("nsubj", "expl") for k in kids.get(F, [])) and (
                by[F].upos in ("VERB", "AUX") or any(r_(k) in ("cop", "aux") for k in kids.get(F, []))):
            return "conditional", True       # (ruling (4)): w101 (a)'s conditional frame, not save's ("except ye repent")
        if w == "insomuch" and f_(subs[0] + 1) == "as" if subs[0] + 1 in by else False:
            return "causal", True            # (ruling (4)): "insomuch as" ('since', framework l.127) read as causal (2 Ne 9:15)
        if w in _FJ_MARK:
            return _FJ_MARK[w], True
        return w, False
    toks = [k for k in range(span[F][0], span[F][1] + 1) if k in by and by[k].upos != "PUNCT"
            and not (r_(k) in ("cc", "discourse") and k < F)]
    if toks and f_(toks[0]) in _FJ_FREE:
        return "free-choice", True
    subj = [k for k in kids.get(F, []) if r_(k) in ("nsubj", "expl")]
    if toks and subj and (r_(toks[0]) in ("aux", "cop") and by[toks[0]].head and int(by[toks[0]].head) == F
                          or toks[0] == F and by[F].upos == "AUX") and toks[0] < min(subj):
        return "conditional", True       # "had we remained in Jerusalem", "were it not for him", "should he be cut off"
    if toks and f_(toks[0]) == "as" and any(r_(k) == "advcl" and any(r_(m) == "mark" and f_(m) == "as" for m in kids.get(k, []))
                                           for k in kids.get(F, [])):
        return "as", True                # "as much as ye shall put your trust in God" (Alma 38:5)
    if r_(F) == "dislocated":
        return "dislocated", False
    if r_(F) in ("obl", "advmod"):
        return "phrase", False
    if any(r_(k) in ("aux", "cop", "mark") and f_(k) in ("having", "being") for k in kids.get(F, [])) \
            or (by[F].upos == "VERB" and f_(F).endswith("ing")):
        return "participle", False
    return "other", False


def _fj_formula(c, by, kids):
    """SEAM_FRAME_JOIN, w98 (2): c is the clause "And it came to pass" (or, where SEAM_FRAME_FUTURE applies, "And it shall
    come to pass") introduces - its governor is the formula's "pass" or its "came" (expletive it + to pass)."""
    f_ = lambda k: (by[k].form or "").lower()
    h = int(by[c].head) if by[c].head else 0
    for _ in range(2):
        if h not in by:
            return False
        ks = kids.get(h, [])
        if f_(h) == "pass" and by[h].head and int(by[h].head) in by:
            h = int(by[h].head); continue
        if f_(h) in ("came", "come", "cometh") and any((by[k].deprel or "") == "expl" and f_(k) == "it" for k in ks) \
                and any(f_(k) == "pass" for k in ks):
            fut = any((by[k].deprel or "").startswith("aux") and f_(k) in ("shall", "will") for k in ks)
            return (not fut) or _future_on()
        return False
    return False


def frame_join_site(i, by, kids, span):
    """SEAM_FRAME_JOIN: (frame F, kind, after-the-formula) when the break before token i falls between a fronted frame the
    canon joins and the predicate it hangs on, else None. The frame stands wholly before the break; its predicate follows
    it and is finite; nothing of the clause precedes the frame but connectives and other frames; and between the frame's end
    and its predicate stand only the clause's subject, auxiliaries, connectives, adverbs, an address, phrase frames and
    other reached frames - an interposed clause the class does not reach (2 Ne 9:16's for-clause) is an interrupting piece,
    and the seams around it are weighed as any other."""
    r_ = lambda k: (by[k].deprel or "").split(":")[0]
    f_ = lambda k: (by[k].form or "").lower()
    before = [k for k in sorted(by) if k < i and by[k].upos != "PUNCT"]
    if not before or not any(k >= i and by[k].upos != "PUNCT" for k in by):
        return None
    best = None
    for F in sorted(by, reverse=True):
        if r_(F) not in ("advcl", "dislocated", "obl", "advmod") or not by[F].head or int(by[F].head) not in by:
            continue
        lo, hi = span[F]
        last_ = max((k for k in range(lo, hi + 1) if k in by and by[k].upos != "PUNCT"), default=None)
        if last_ is None or last_ >= i:
            continue
        # (atu-method's ruling on the frame batch, 2026-12-06, (1): w98, w101 (a) and w106 (f) join a frame to its main
        # clause; they do not freeze the frame's own seams - inside a frame each seam follows its own rule, S-a's clause
        # default, w130 for phrases, m107 and w84 as usual. Mosiah 2:33 "if he listeth to obey him, / and remaineth" is a
        # must-not)
        c = int(by[F].head)
        if c < i:
            continue                       # the predicate is on the line before: no frame seam here
        if not (by[c].upos in ("VERB", "AUX") or any(r_(x) in ("cop", "nsubj") for x in kids.get(c, []))):
            continue
        if any(r_(x) in ("aux", "cop", "mark") and f_(x) in ("having", "being", "to") for x in kids.get(c, [])) \
                or (by[c].upos == "VERB" and f_(c).endswith("ing") and not any(r_(x) in ("aux", "cop") for x in kids.get(c, []))):
            continue                       # a non-finite clause (1 Ne 1:4's parenthetical absolute)
        if any(r_(x) == "mark" and x >= i for x in kids[c]):
            continue                       # the clause's own subordinator follows the break (Alma 9:18; 2 Ne 20:2)
        aictp = _fj_formula(c, by, kids)
        kind, reached = frame_kind(F, by, kids, span)
        if kind == "whether":
            # (ruling (6)): a whether-clause that is a verb's object or subject is no frame - FW-BAR-COMP governs it; the
            # parse hanging it as an advcl is a parse class (logged), and its verse goes to review, published lines kept
            FRAME_WHETHER.add((CURRENT_VERSE or "", CURRENT_BAND or "", (by[c].lemma or by[c].form or "").lower()))
            continue
        if not reached and not aictp:
            continue
        clausal = lambda k: any(r_(j) in ("advcl", "acl", "ccomp", "csubj", "parataxis") or r_(j) == "mark"
                                for j in range(span[k][0], span[k][1] + 1) if j in by and j != k) or by[k].upos in ("VERB", "AUX")
        ok = True
        for x in kids[c]:
            if x == F:
                continue
            xlo = span[x][0]
            if xlo < lo:
                # before the frame: connectives, an address and other frames only (the clause began before the frame: an
                # interposed, not a fronted, frame)
                if r_(x) in _D3B_CONNECT or r_(x) in ("vocative", "obl", "advmod", "advcl", "dislocated"):
                    if r_(x) == "dislocated" and not frame_kind(x, by, kids, span)[1]:
                        ok = False
                    continue
                ok = False
            elif xlo > hi and x < c:
                # between the frame and its predicate
                if r_(x) in _D3B_CONNECT or r_(x) in ("nsubj", "csubj", "expl", "aux", "cop", "vocative"):
                    continue
                if r_(x) in ("obl", "advmod") and not clausal(x):
                    continue
                if r_(x) in ("advcl", "dislocated", "obl", "advmod") and (frame_kind(x, by, kids, span)[1] or aictp):
                    continue
                ok = False                 # an interrupting piece (2 Ne 9:16)
            if not ok:
                break
        if not ok:
            continue
        # the tokens between the frame and the break all belong to the clause (none to another structure)
        if any(k in by and by[k].upos != "PUNCT" and not (c in _ancestors(k, by) or k == c) for k in range(hi + 1, i)):
            continue
        cand = (F, (f"w98 (2) {kind}" if aictp and not reached else kind), aictp, last_)
        if best is None or cand[3] > best[3]:
            best = cand
    return best[:3] if best else None


def frame_input_join(lines, sents):
    """SEAM_FRAME_JOIN for the INPUT's own breaks (the engine only adds breaks): a break at a frame site joins the two
    lines; the joined line is then laid out like any other, where the frame join holds below the bound and OUTER_ATU's
    rule governs past it (a complete-ATU seam elsewhere, else review with the published layout kept)."""
    if len(lines) < 2:
        return lines
    v = Verse(lines, sents)
    out, acc = [lines[0]], len(al(lines[0]))
    for ln in lines[1:]:
        hit = None
        for s in sents:
            tok = next((x for x in s if id(x) in v.off and v.off[id(x)] == acc and x.upos != "PUNCT"), None)
            if tok is not None:
                by, kids, span = sp._tree(s)
                if any(id(x) in v.off and v.off[id(x)] < acc for x in s):
                    hit = frame_join_site(int(tok.id), by, kids, span)
                break
        acc += len(al(ln))
        if hit:
            FRAME_JOIN_INPUT.add((CURRENT_VERSE, hit[1], out[-1][-40:] + " / " + ln[:40]))
            out[-1] = out[-1] + " " + ln
        else:
            out.append(ln)
    return out


def _d3b_fronted(f_lo, c, i, by, kids, span):
    """SEAM_D3B_FRONT: the frame whose first token is f_lo opens the line at i, and its clause c opens there too."""
    rel = lambda k: (by[k].deprel or "").split(":")[0]
    if c not in by or not (by[c].upos in ("VERB", "AUX") or any(rel(k) in ("nsubj", "cop", "expl") for k in kids[c])):
        return False
    if any(j in by and by[j].upos != "PUNCT" and rel(j) not in _D3B_CONNECT for j in range(i, f_lo)):
        return False
    return all(rel(k) in _D3B_CONNECT for k in kids[c] if span[k][0] < i)
# atu-method's verdict on M119 + M123 (2026-12-04): held at A, per band. Oral: 1 Ne 16:35 (the "saying" belongs to the line
# before), Mosiah 16:2 and Mormon 4:13 (verbless "and this because", l.203's copula default). Silent, while SA_DEFAULT is
# off: the knock-on joins at clause seams (l.80's gap - a join at a clause seam is never an acceptable side effect)
# plus the R1-R4 cases the rules do not clear (held, oral): 3 Ne 13:34 "take thought / for the things" (l.61, a prepositional
# verb - no structural sign without a word list) and 3 Ne 9:13 "O all ye that are spared / because" (l.76, an address-only line)
M119_HELD = {(v_, "oral") for v_ in ("1nephi 16:35", "mosiah 16:2", "mormon 4:13", "3nephi 13:34", "3nephi 9:13")} | {(v_, "silent") for v_ in (
    "alma 51:6", "2nephi 12:3", "1nephi 17:12", "mosiah 13:3", "alma 39:9", "3nephi 13:5", "ether 5:1", "moroni 10:25",
    "2nephi 26:24", "3nephi 27:30", "1nephi 17:41", "ether 3:15", "mosiah 14:9")}
INSOMUCH_SPLIT = os.environ.get("SEAM_INSOMUCH_SPLIT", "0") == "1"   # F l.127, BOFM-R27 (w67 (a)): insomuch that splits by default
INSOMUCH_HELD = {("1nephi 16:39", "silent")}   # over-merge lens exclusion; release at the THRESHOLD refit (w75 step 4)
_DEIXIS = {"i", "me", "my", "mine", "myself", "we", "us", "our", "ours", "thou", "thee", "thy", "thine", "ye", "you",
           "your", "yours", "here", "now"}
SPEECH_VERBS = {"say", "speak", "cry", "answer", "declare", "testify", "tell", "command", "ask", "swear", "pray",
                "call", "write", "read", "reply", "preach", "prophesy", "exclaim", "proclaim"}
_QUOTE_OPEN = {"o", "behold", "wo", "woe", "lo", "hear", "hearken", "verily", "yea", "nay", "alas"}


_FIRST = {"i", "me", "my", "mine", "myself", "we", "us", "our", "ours", "ourselves"}
_SECOND = {"thou", "thee", "thy", "thine", "thyself", "ye", "you", "your", "yours", "yourselves"}
_BACKSHIFT = {"would", "should", "could", "might", "had", "wouldst", "shouldst", "couldst", "hadst"}
_CLAUSE_RELS = ("advcl", "acl", "ccomp", "csubj", "xcomp", "parataxis", "conj")
_BE = {"be", "is", "are", "was", "were", "been", "being", "am", "art", "wast", "wert"}
_PAST_SPEECH = {"said", "spake", "spoke", "cried", "answered", "told", "commanded", "asked", "prayed", "wrote",
                "declared", "testified", "preached", "prophesied", "exclaimed", "proclaimed", "replied", "called"}
_PRESENT_AUX = {"am", "is", "are", "art", "will", "shall", "wilt", "shalt", "do", "doth", "dost", "have", "hath",
                "hast", "has", "can", "canst", "may", "mayest", "must"}


CURRENT_SENTS = []    # the verse's sentences, set by Verse (for tests that look across the verse)
SHARED_OBJ = os.environ.get("SEAM_SHARED_OBJ", "0") == "1"   # Stan on 1 Ne 1:6
# held (both lenses, 2026-12-03): Alma 49:13 "For they knew not that Moroni had fortified, / or had built forts of
# security" - "fortified" is used without an object (nobody fortifies forts), which the parse cannot show; the verse
# keeps its v5 lines. Release: when an absolute use of a transitive verb can be detected
SHARED_HELD = {"alma 49:13"}
OBJ_GAP_LOG = []      # verses where a relativized object (not the shared one) stopped the bar - reported per run
_TRANS = None


def _object_gap_above(v, by, kids):
    """Is v inside a relative clause - its own or one above it - whose relative word is NOT that clause's subject?
    Then the relativized noun can be v's object, and nothing after the next verb is shared: "even one half of all we
    have or possess the king of the Lamanites doth exact" (Mosiah 7:22, the calibration case; the parse makes "the
    king" the object of "possess"). Each corpus run logs where it stops the bar (OBJ_GAP_LOG)."""
    x, seen = v, set()
    while x is not None and int(x.id) not in seen:
        seen.add(int(x.id))
        if (x.deprel or "").startswith("acl"):
            rel = [k for k in kids.get(int(x.id), []) if (by[k].form or "").lower() in ("which", "whom", "that", "who")
                   and by[k].upos == "PRON"]
            subj_rel = any((by[k].deprel or "").startswith("nsubj") for k in rel)
            if not subj_rel:
                return True
        x = by.get(int(x.head)) if x.head and int(x.head) in by else None
    return False


def transitive(lemma, share=0.5, min_n=5):
    """Is this verb lemma transitive in THIS text? Read from the whole corpus parse: the share of its uses that
    carry an object (obj / ccomp; not xcomp, which "came to pass" gives "come"). No word list; a lemma seen fewer than min_n times is not called
    transitive (in doubt, the shared-object bar does not fire)."""
    global _TRANS
    if _TRANS is None:
        n, o = Counter(), Counter()
        with contextlib.redirect_stderr(io.StringIO()):
            for book in g.BOOKFILE:
                for sents in g.parse_book(book).values():
                    for s in sents:
                        by, kids, _sp = sp._tree(s)
                        for i, t in by.items():
                            if t.upos == "VERB":
                                l = (t.lemma or "").lower(); n[l] += 1
                                if any((by[k].deprel or "").split(":")[0] in ("obj", "ccomp") for k in kids[i]):   # not xcomp: "came to pass"
                                    o[l] += 1
        _TRANS = {l: (o[l] / n[l], n[l]) for l in n}
    r, c = _TRANS.get((lemma or "").lower(), (0, 0))
    return c >= min_n and r >= share
# Stan 2026-12-03 on 1 Ne 1:1 (atu-method approved): the coordinator-and-aside bar counts only S-c parentheticals as
# asides, never S-d fronted adverbial material
FRONT_NOT_ASIDE = os.environ.get("SEAM_FRONT_NOT_ASIDE", "0") == "1"


def _fronted_not_aside(cc, hd, w1, w2, by, kids):
    """The words between a coordinator and its member's head are the member's own FRONTED adverbial (S-d), not an
    inserted aside: everything between the coordinator and the break is one advcl / obl dependent of the member,
    and the next line opens on the member's own connective (an advmod / discourse dependent of it), so the
    member resumes after its fronted part - "and having seen many afflictions in the course of my days, /
    nevertheless, having been highly favored" (1 Ne 1:1). Mosiah 18:25 "and also, as often as it was in their
    power, / to assemble" is not: its next line opens on the infinitive's "to", no connective of the member."""
    hk = kids.get(int(hd.id), [])
    # a patch for one misparse, not a finiteness test: it refuses only a member with an auxiliary (a finite simple
    # verb - cometh, fulfilleth, nourish - has none and passes). It stops Moroni 7:26 "And after that he came men /
    # also were saved", where the parse hangs the subject "men" on "came" (atu-method's lenses, 2026-12-03)
    if any((by[k].deprel or "").startswith("aux") for k in hk) and not nonfinite_head(hd, by, kids):
        return False
    mid = [t for t in w1 if int(t.id) > int(cc.id) and t.upos != "PUNCT" and by.get(int(t.id)) is t]
    if not mid:
        return False
    fr = [k for k in hk if (by[k].deprel or "").split(":")[0] in ("advcl", "obl") and k < int(hd.id)]
    def sub(k):
        out, st = {k}, list(kids.get(k, []))
        while st:
            d = st.pop(); out.add(d); st += kids.get(d, [])
        return out
    if not any({int(t.id) for t in mid} <= sub(k) for k in fr):
        return False
    first = next((t for t in w2 if t.upos != "PUNCT"), None)
    return first is not None and int(first.head or 0) == int(hd.id) and \
        (first.deprel or "").split(":")[0] in ("advmod", "discourse")    # a coordinator is no connective of the member (Mormon 7:10)


def _inside_quotation(verb, by):
    """Is this speech frame itself inside someone's quoted words? It descends from an earlier speech verb, or a
    speech verb comes before it in the verse (an a17 quote split leaves the quotation in a later sentence)."""
    k, seen = verb, set()
    while k is not None and k.head and int(k.head) in by and int(k.id) not in seen:
        seen.add(int(k.id)); k = by[int(k.head)]
        if (k.lemma or "").lower() in SPEECH_VERBS and k.upos == "VERB":
            return True
    for s in CURRENT_SENTS:
        for t in s:
            if t is verb:
                return False
            if t.upos == "VERB" and (t.lemma or "").lower() in SPEECH_VERBS:
                return True
    return False


def _present_anchored(q, by, kids):
    """The quote's first verb is not backshifted: a present auxiliary, or a bare / -eth / -est / -s form
    (no morphology in the live parse, so read from the form; "know", "loveth", "knowest")."""
    aux = [(by[k].form or "").lower() for k in kids.get(int(q.id), []) if (by[k].deprel or "").startswith(("aux", "cop"))]
    if aux:
        return aux[0] in _PRESENT_AUX
    f, l = (q.form or "").lower(), (q.lemma or "").lower()
    return f == l or f.endswith(("eth", "est")) or (f == l + "s")


LIFTS = {}          # (verse, frame verb id, quote root id) -> (frame form, quote root deprel); every True verdict


def _performative_frame(verb, sform):
    """direct_quote's (7): a first-person non-past speech frame is performative ("I say unto you"); sform is the frame's
    subject, lower-cased (SEAM_W146's exclusion (2) reads the same test)."""
    feats = getattr(verb, "feats", "") or ""
    return sform in ("i", "we") and "Tense=Past" not in feats and (verb.form or "").lower() not in (
        "said", "spake", "spoke", "cried", "answered", "told", "commanded", "asked", "prayed", "wrote", "declared")


def direct_quote(verb, w1, w2, by=None, kids=None, qroot=None, wts=None):
    """framework §2.1 complement-vs-quote (step 2 (a)'s limit; m33): the speech-frame bar binds a content
    clause - "I say unto you that …", indirect speech, a first-person performative - but a quotative frame
    before DISTINCT direct discourse stands, when a deictic shift shows the quote has its OWN speaker (person,
    address, mood, "here" / "now"), "never by a first- or second-person form that belongs to the frame speaker
    himself" (l.214). Never reads punctuation. In doubt the BoFM reads indirect (a42): binds.
    v2 (8 classes): (6) speech verbs only; (2) a relative-clause frame binds; (8) a parenthetical frame
    (saith the Lord, said he) does not lift; (7) a first-person non-past speech frame is performative and
    binds; (4) lift only at the quote's own first word; (3) a complementizer binds; (1) the shift is read in the
    quote's FIRST clause, and a backshifted modal / perfect marks indirect speech; (5) O / behold is no opener.
    v3 (atu-method's two-lens verdict on v2): (9) the quote root is a ccomp, parataxis or obj of the frame -
    an obl only when it opens on a quote opener (1 Ne 1:13 "Wo"), never advcl / conj / xcomp (Hel 9:2
    "commanded him / to prophesy"); (10) the frame verb stands before the break (Alma 5:50); (1') person is
    read against the SPEAKER: under a thou / ye subject the first person is the speaker's own (Alma 21:6),
    and a person form inside the frame itself ("spoken unto me") belongs to the frame; (3') a complementizer
    on ANY clausal dependent of the frame after the break binds (Ether 8:24 "that ye shall awake"); (4') an
    interjection the parse hangs on the frame just before the quote ("Lo", 2 Ne 16:7) is the quote's first
    word."""
    DQ_WHY[0] = "structural"
    if not QUOTE or by is None:
        return False
    if (verb.lemma or "").lower() not in SPEECH_VERBS:                       # (6)
        return False
    if not any(x is verb for x in w1):                                       # (10) the frame precedes the break
        return False
    # (13) a passive frame names no speaker ("were written and sent forth …, / save", Alma 63:12). v3.1 (N2): only
    # with a form of BE - an inverted active perfect is tagged nsubj:pass too ("thus hath the angel spoken",
    # Hel 14:26; "thus hath the Lord commanded me", Hel 14:9): have + participle with no be is active
    _vk = kids.get(int(verb.id), [])
    if any((by[k].deprel or "").split(":")[-1] == "pass" for k in _vk) and any(
            (by[k].deprel or "").startswith("aux") and (by[k].form or "").lower() in _BE for k in _vk):
        return False
    vid, vk = int(verb.id), kids.get(int(verb.id), [])
    vrel = (verb.deprel or "")
    if vrel.startswith("acl") or any(by[k].upos == "PRON" and (by[k].form or "").lower() in (
            "which", "whom", "whose", "who", "that") and k < vid for k in vk):  # (2)
        return False
    subj = [by[k] for k in vk if (by[k].deprel or "").startswith("nsubj")]
    if subj and int(subj[0].id) > vid:                                       # (8) saith the Lord, said he
        return False
    sform = (subj[0].form or "").lower() if subj else ""
    feats = getattr(verb, "feats", "") or ""
    performative = _performative_frame(verb, sform)
    if performative and not W115A:
        DQ_WHY[0] = "indirect"              # w121 (b): "I say unto you [that] …" is the canon's own indirect-speech case
        return False                                                         # (7) performative binds
    w2w = [x for x in w2 if x.upos != "PUNCT"]
    w1w = [x for x in w1 if x.upos != "PUNCT"]
    if not w2w:
        return False
    b0 = int(w2w[0].id)                                                      # the first word after the break

    def sub(k):
        out, st = {k}, list(kids.get(k, []))
        while st:
            d = st.pop(); out.add(d); st += kids.get(d, [])
        return out
    # (3') a complementizer on any clausal dependent of the frame after the break binds
    for k in vk:
        if k >= b0 and (by[k].deprel or "").split(":")[0] in _CLAUSE_RELS and any(
                (by[j].deprel or "") == "mark" and (by[j].form or "").lower() in ("that", "whether", "if")
                for j in kids.get(k, [])):
            DQ_WHY[0] = "indirect"
            return False
    if qroot is None:
        cands = [by[k] for k in vk if k > vid and b0 in sub(k)]
        # SEAM_W115A: the parse may hang a performative frame on its own content ("for I say unto you, there are many",
        # Alma 60:12: say advcl>are) - the content's root is then the frame's head, after the frame
        if not cands and W115A and performative and verb.head and int(verb.head) > vid and int(verb.head) in by \
                and b0 in sub(int(verb.head)):
            cands = [by[int(verb.head)]]
        if not cands:
            return False
        qroot = cands[0]
    qrel = (qroot.deprel or "").split(":")[0]
    span = sub(int(qroot.id))
    if verb.head and int(verb.head) == int(qroot.id):
        span -= sub(vid)            # SEAM_W115A's inverted parse: the frame is not part of its content
        qrel = "ccomp"              # ... and the content stands to the frame as its complement, whatever its own label
    # (4') an interjection or quote opener between the frame and the quote root, wherever the parse hangs it,
    # is the quote's first word: "said: Lo, / this has touched" (2 Ne 16:7, "Lo" hung on "laid") - unless it is
    # the frame's own material
    frame_own = {vid}
    for k in vk:
        if k not in span:
            frame_own |= sub(k)
    while True:
        j = min(span) - 1
        while j > vid and j in by and by[j].upos == "PUNCT":
            j -= 1
        if j <= vid or j not in by or j in frame_own or not (
                (by[j].form or "").lower() in _QUOTE_OPEN or by[j].upos == "INTJ"
                or (by[j].deprel or "").split(":")[0] in ("discourse", "vocative")):
            break
        span |= {j} | {m for m in kids.get(j, []) if by[m].upos == "PUNCT"}
    words = sorted(j for j in span if by[j].upos != "PUNCT")
    if not words:
        return False
    first_form = (by[words[0]].form or "").lower()
    # (3) before (9): a that / whether / if clause after the speech verb is its content - indirect speech - whatever label the
    # parse gives it (Alma 9:18 "I say unto you / that if ye persist …": the clause hangs on "say" as advcl)
    # the content's first word is a complementizer, whichever clause inside it the parse hangs it on (Alma 9:18: "that" mark>sent)
    if (by[words[0]].deprel or "") == "mark" and first_form in ("that", "whether", "if"):
        DQ_WHY[0] = "indirect"
        return False
    if qrel not in ("ccomp", "parataxis", "obj") and not (qrel == "obl" and first_form in _QUOTE_OPEN):
        return False                                                         # (9)
    if any((by[k].deprel or "") == "mark" and (by[k].form or "").lower() in ("that", "whether", "if")
           for k in kids.get(int(qroot.id), [])):                            # (3)
        DQ_WHY[0] = "indirect"
        return False
    # (11) the frame's slot for what is said is already filled before the break - a content clause ("he saith
    # that all is well, / then ye will not find fault", Hel 13:28, where the parse hangs the main clause on the
    # frame) or a noun object ("had spoken these words") - so what follows is not its quote
    for k in vk:
        if k < b0 and k not in span:
            r = (by[k].deprel or "").split(":")[0]
            if r in ("ccomp", "csubj") or (r == "obj" and by[k].upos in ("NOUN", "PROPN")) or (
                    r in _CLAUSE_RELS and any((by[j].deprel or "") == "mark" and (by[j].form or "").lower() in (
                        "that", "whether", "if") for j in kids.get(k, []))):
                return False
    if b0 != words[0] or (w1w and int(w1w[-1].id) in span):                 # (4)
        return False
    # (1) the quote's first clause: its root and dependents, nested clauses left out
    first = {int(qroot.id)}
    st = [k for k in kids.get(int(qroot.id), []) if (by[k].deprel or "").split(":")[0] not in _CLAUSE_RELS]
    while st:
        d = st.pop(); first.add(d)
        st += [k for k in kids.get(d, []) if (by[k].deprel or "").split(":")[0] not in _CLAUSE_RELS]
    fw = [(by[j].form or "").lower() for j in sorted(first) if by[j].upos != "PUNCT"]
    # (1') the speaker's own person: the frame subject's, the first person under a thou / ye subject, and any
    # person form inside the frame itself (outside the quote)
    own = set()
    if sform in ("i", "we", "me", "us"):
        own |= _FIRST
    if sform in _SECOND:
        own |= _FIRST
    frame_forms = {(by[j].form or "").lower() for k in vk if k not in span and k < b0 for j in sub(k)}
    if frame_forms & _FIRST:
        own |= _FIRST
    if frame_forms & _SECOND:
        own |= _SECOND
    # (14) v3.1, framework l.214's own exception: a narrator quoting his own earlier words is a separate speech
    # event - under a PAST first-person frame, an un-backshifted (present-anchored) quote's first person is the
    # quoted self, not the frame's ("And I said unto him: / I know that he loveth his children", 1 Ne 11:17)
    # v3.2 (atu-method on Jacob 5:22): only in the NARRATOR's voice - not when the frame is itself inside a
    # quotation ("And the Lord of the vineyard said unto him: … wherefore, I said unto thee, / I have nourished
    # it", Jacob 5:22): the frame descends from an earlier speech verb, or a speech verb comes before it in the verse
    past_frame = "Tense=Past" in feats or (verb.form or "").lower() in _PAST_SPEECH
    if sform in ("i", "we") and past_frame and _present_anchored(qroot, by, kids) and not _inside_quotation(verb, by):
        own -= _FIRST
    if any(w in _BACKSHIFT for w in fw) and any(w in _FIRST or w in ("he", "she", "they") for w in fw):
        DQ_WHY[0] = "indirect"
        return False                                                         # backshifted: indirect speech
    # (1'') v3.1: backshift ANYWHERE in the reported words (l.214), clause by clause: a backshifted modal or
    # perfect with a first- or third-person subject in the same clause marks indirect speech. A may / might in a
    # "that" purpose clause is not a backshift marker - it follows present main clauses throughout the text
    # ("Let there be a famine, that the pestilence of the sword might cease", Hel 11:14)
    for c in sorted(span):
        x = by[c]
        if c != int(qroot.id) and (x.deprel or "").split(":")[0] not in _CLAUSE_RELS:
            continue
        ck = kids.get(c, [])
        auxf = {(by[k].form or "").lower() for k in ck if (by[k].deprel or "").startswith("aux")}
        purpose = any((by[k].deprel or "") == "mark" and (by[k].form or "").lower() == "that" for k in ck) and \
            auxf & {"may", "might", "mayest", "mightest"}
        subjf = {(by[k].form or "").lower() for k in ck if (by[k].deprel or "").startswith("nsubj")}
        if not purpose and auxf & _BACKSHIFT and subjf & (_FIRST | {"he", "she", "they"}) - own:
            DQ_WHY[0] = "indirect"
            return False
    # the addressee spoken of in the third person ("said unto him … he should"): indirect
    addressee = {(by[j].form or "").lower() for k in vk if k not in span and k < b0
                 and (by[k].deprel or "").split(":")[0] in ("obl", "iobj") for j in sub(k)} & {"him", "her", "them"}
    if addressee:
        third = {"him": {"he"}, "her": {"she"}, "them": {"they"}}
        want = set().union(*(third[a] for a in addressee))
        if any((by[k].deprel or "").startswith("nsubj") and (by[k].form or "").lower() in want
               for c in span for k in kids.get(c, []) if k in span) and \
                any(w in _BACKSHIFT for w in ((by[j].form or "").lower() for j in span)):
            DQ_WHY[0] = "indirect"
            return False
    lift = (any((w in _FIRST or w in _SECOND or w in ("here", "now")) and w not in own for w in fw)
            or (fw and fw[0] in (_QUOTE_OPEN - {"o", "behold"}))            # (5)
            or "Mood=Imp" in (getattr(qroot, "feats", "") or "")
            # (12) the live parse carries no mood: an imperative read from structure - the quote opens on its
            # root verb, bare (its form is its lemma), with no subject, auxiliary or subordinator ("Will ye say, /
            # Show unto me a sign", Alma 30:44)
            or (qroot.upos == "VERB" and int(qroot.id) == words[0]
                and (qroot.form or "").lower() not in ("o", "behold", "lo")   # v3.1 N1: never the opener that proves it (5)
                and (qroot.form or "").lower() == (qroot.lemma or "").lower()
                and not any((by[k].deprel or "").split(":")[0] in ("nsubj", "expl", "aux", "mark", "cop")
                            for k in kids.get(int(qroot.id), []))))
    # SEAM_W115A: under a performative frame the quote never opens on a preposition - that is the frame's own addressee
    # the parse hung on the quote's verb (Alma 7:15 "Yea, I say / unto you come and fear not")
    if performative and W115A and by[words[0]].upos == "ADP":
        return False
    if W115A and performative:
        # w115 (a), FW-PERFORMATIVE (atu-method 98d03f5): under a first-person frame a change of MOOD in the content is the
        # detector - imperative (the parse's mood, or (12)'s structure), a vocative opening, or a question. Its ground is
        # w115 (a)'s principle (content that predicates something can be a complete part), not quote status: at Alma 5:9
        # the asker is the frame speaker. With it, the break is a clause seam taken by default; without it, the frame's
        # join is a ratified join-default weighed by length (FW-CALIB). A caller that cannot carry the weight keeps the bar
        # a leading answer particle (an INTJ / discourse word on the content root, before it) is skipped: the clause
        # proper begins after it (Alma 24:13 "Nay, let us retain our swords")
        def _subtree_(k):
            out_, st_ = {k}, list(kids.get(k, []))
            while st_:
                d_ = st_.pop(); out_.add(d_); st_ += kids.get(d_, [])
            return out_
        w0 = words[0]
        while True:
            # an answer particle (INTJ / discourse on the content root) is skipped (Alma 24:13 'Nay, let us retain')
            if w0 != int(qroot.id) and w0 in by and (by[w0].upos == "INTJ" or (by[w0].deprel or "").split(":")[0] == "discourse") \
                    and by[w0].head and int(by[w0].head) == int(qroot.id):
                w0 = min((j for j in words if j > w0), default=w0); continue
            # an address opening the content sits in frame position (Mosiah 1:5 'I say unto you, my sons, were it not …',
            # as Alma 5:6): skipped, and the mood is read on the clause after it
            voc_ = next((c for c in kids.get(int(qroot.id), []) if (by[c].deprel or "").split(":")[0] == "vocative"
                         and min(j for j in _subtree_(c) if by[j].upos != "PUNCT") == w0), None)
            if voc_ is not None:
                w0 = min((j for j in words if j > max(_subtree_(voc_))), default=w0); continue
            break
        imperative = "Mood=Imp" in (getattr(qroot, "feats", "") or "") or (
            qroot.upos == "VERB" and int(qroot.id) == w0 and (qroot.form or "").lower() not in ("o", "behold", "lo")
            and (qroot.form or "").lower() == (qroot.lemma or "").lower()
            and not any((by[k].deprel or "").split(":")[0] in ("nsubj", "expl", "aux", "mark", "cop")
                        for k in kids.get(int(qroot.id), [])))
        def _subtree_(k):
            out_, st_ = {k}, list(kids.get(k, []))
            while st_:
                d_ = st_.pop(); out_.add(d_); st_ += kids.get(d_, [])
            return out_
        vocative = False      # an opening address is skipped above (frame position), never a mood of its own
        wish = _wish(qroot, by, kids)
        # FW-PERFORMATIVE l.245 'a quoted Farewell' (atu-method 2026-12-05, option (ii)): an interjection that carries its
        # own clause predicates ('Farewell until that great day shall come', 2 Ne 33:13); a bare one ('Nay') does not
        intj_pred = qroot.upos == "INTJ" and any((by[k].deprel or "").split(":")[0] in ("advcl", "ccomp", "csubj")
                                                for k in kids.get(int(qroot.id), []))
        if imperative or vocative or wish or intj_pred or _interrogative(qroot, w0, by, kids):
            LIFTS[(CURRENT_VERSE, vid, int(qroot.id))] = (verb.form, qrel)
            return True
        if wts is None:
            return False
        jd_ = f"join-default: a first-person performative frame joins its content (w115 (a)) ({W115A_JD})"
        if not any(w_ == jd_ for _, w_ in wts):
            wts.append((W115A_JD, jd_))
        return True
    if not lift and (W121 or W115A):
        # FW-QUOTE: a shift by MOOD or ADDRESS shows the content has its own speaker - tested before the a42 in-doubt
        # default, for every frame (Alma 11:28 'said: / Is there more than one God?'; Enos 1:7 'said: / Lord, how is it
        # done?'). A leading answer particle or address is passed over to reach the clause
        def _st_(k):
            out_, st_ = {k}, list(kids.get(k, []))
            while st_:
                d_ = st_.pop(); out_.add(d_); st_ += kids.get(d_, [])
            return out_
        q_ = int(qroot.id)
        addressed = any((by[c].deprel or "").split(":")[0] == "vocative" and min(j for j in _st_(c) if by[j].upos != "PUNCT")
                        == words[0] for c in kids.get(q_, []))
        w0_ = words[0]
        while w0_ != q_ and w0_ in by and by[w0_].head and int(by[w0_].head) == q_ and (
                by[w0_].upos == "INTJ" or (by[w0_].deprel or "").split(":")[0] in ("discourse", "vocative")):
            w0_ = min((j for j in words if j > max(_st_(w0_))), default=w0_)
        imper_ = qroot.upos == "VERB" and q_ == w0_ and (qroot.form or "").lower() == (qroot.lemma or "").lower() \
            and (qroot.form or "").lower() not in ("o", "behold", "lo") and not any(
                (by[k].deprel or "").split(":")[0] in ("nsubj", "expl", "aux", "mark", "cop") for k in kids.get(q_, []))
        lift = addressed or imper_ or _wish(qroot, by, kids) or _interrogative(qroot, w0_, by, kids)
    if lift:
        LIFTS[(CURRENT_VERSE, vid, int(qroot.id))] = (verb.form, qrel)
    else:
        DQ_WHY[0] = "indirect"                                              # no deictic shift: in doubt, indirect (a42)
    return bool(lift)


def is_bare(t, by, kids):
    """framework §2.1: a bare member has "no complement or adjunct of its own". With SEAM_BARE_AUX (atu-method,
    2026-12-03, mode (a)) an auxiliary, copula or subordinator is neither, so "and did rejoice" is bare;
    without it, the shipped test (only punct / cc / case / det ignored)."""
    ignore = ("punct", "cc", "case", "det") + (("aux", "cop", "mark") if BARE_AUX else ())
    return not [k for k in kids[int(t.id)] if (by[k].deprel or "").split(":")[0] not in ignore]


W99_JOINED = set()        # SEAM_W99: input breaks joined at a w99 site
D3_INSIDE_LOG = set()     # SEAM_D3_INSIDE: frame-edge seams whose D3 points were withheld
M119_OUT = Counter()      # why a for / because seam stayed a join under M119 (R1-R4), counted per run


def _m119_site(h, w2, by, kids):
    """m119's site (atu-method's verdict on M119 + M123, 2026-12-04, R1-R4): the seam OPENS on the subordinator
    (for / because; past a coordinator) of a FINITE clause with its own subject, the clause TRAILS its governor, and
    no existing bar's form is at the seam. Anything else keeps a21's join-default.
      R1 "for" + NP / "for to" + infinitive / "for" + gerund / "because of" are no m119 clause (Jacob 5:37, Mosiah
         13:25, 4:22, Alma 20:29); a "for" the parse tags a preposition is a verb's particle (Mosiah 8:13 "look / for
         that he ought not", l.61).
      R2 the break falls AT the subordinator: a vocative or an inverted copula + subject the parse hangs inside the
         clause stays on the main clause's line (Alma 31:28 "We thank thee, O God, / for we are").
      R3 a fronted or interposed because is outside m119 (Alma 8:26; Alma 41:10 "Do not suppose, because …, that
         ye shall"), and so is a predicative one ("neither is it / because", Alma 32:39: the copula's complement).
      R4 "and (all) this because": the because-clause is the predicate of a verbless clause on the demonstrative;
         the break goes before "and this", never after it (Mosiah 20:21, Alma 31:38)."""
    k0 = 1 if len(w2) > 1 and w2[0].upos == "CCONJ" else 0
    if not w2 or (w2[k0].form or "").lower() not in ("for", "because"):
        M119_OUT["R2 not at the subordinator"] += 1; return False
    op = w2[k0]
    if op.upos not in ("SCONJ", "CCONJ", "ADP") or (op.deprel or "").split(":")[0] not in ("mark", "cc") \
            or not op.head or int(op.head) not in by or int(op.head) <= int(op.id):
        M119_OUT["R1 not a subordinator"] += 1; return False
    ch = int(op.head)
    if any((by[k].deprel or "") == "fixed" for k in kids.get(int(op.id), [])):
        M119_OUT["R1 because of"] += 1; return False
    ck = kids.get(ch, [])
    nonfin_ = nonfinite_head(by[ch], by, kids) \
        or ((by[ch].form or "").lower().endswith("ing") and not any((by[k].deprel or "").split(":")[0] in ("aux", "cop") for k in ck))
    if M119_SITE:
        # R1 as written: only the named non-clauses - for (NP) to + infinitive, the gerund, the absolute participle
        old_ = not any((by[k].deprel or "").startswith(("nsubj", "csubj", "expl")) for k in ck) \
            or any((by[k].deprel or "") == "mark" and (by[k].form or "").lower() == "to" for k in ck) or nonfin_
        new_ = _for_to_infinitive(ch, by, kids) or nonfin_
        if old_ != new_:
            M119_SITE_LOG.add((CURRENT_VERSE or "", CURRENT_BAND or "", f"R1 {'refused' if old_ else 'site'} -> "
                               f"{'refused' if new_ else 'site'}", (op.form or "").lower()))
        if new_:
            M119_OUT["R1 for-to infinitive / gerund / absolute"] += 1; return False
    elif not any((by[k].deprel or "").startswith(("nsubj", "csubj", "expl")) for k in ck) \
            or any((by[k].deprel or "") == "mark" and (by[k].form or "").lower() == "to" for k in ck) or nonfin_:
        M119_OUT["R1 not finite with its own subject"] += 1; return False
    gid = int(by[ch].head) if by[ch].head else 0
    if gid and int(op.id) - 1 == gid and not (M119_BECAUSE and (op.form or "").lower() == "because"):
        # nothing at all between the governing verb and "for": the verb's own particle ("lest he should look / for that
        # he ought not", Mosiah 8:13; l.61), not a reason clause after a complete one. SEAM_M119_BECAUSE (default off;
        # the over-merge lens on SEAM_W115A, 3 Ne 10:15 "and were slain / because they testified"): "because" is never a
        # verb's particle, so the test is for "for" alone
        M119_OUT["R1 the verb's particle"] += 1; return False
    if gid and gid > ch:
        M119_OUT["R3 fronted"] += 1; return False
    gv = by.get(gid)
    # interposed: either the parse gives the governor no complement (the old misparse this test was written on), or - on a
    # correct tree (the parse audit's staged fold, Alma 41:10 "Do not suppose, because …, that ye shall be restored": the
    # that-clause ccomp of suppose) - the governor's complement clause begins after the because-clause
    if gv is not None and (gv.lemma or "").lower() in SAYKNOW \
            and (not any((by[k].deprel or "").split(":")[0] in ("ccomp", "obj", "xcomp") for k in kids.get(gid, []))
                 or any((by[k].deprel or "").split(":")[0] in ("ccomp", "xcomp") and k > ch for k in kids.get(gid, []))) \
            and any((by[k].form or "").lower() == "that" and (by[k].deprel or "") == "mark"
                    for k in by if k > (max(_sub_ids(ch, kids)) if M119_SITE and any(
                        (by[c].deprel or "").split(":")[0] in ("ccomp", "obj", "xcomp") for c in kids.get(gid, []))
                        else int(op.id))):
        # SEAM_M119_SITE: on a tree that gives the governor its complement, the that-clause must lie after the reason
        # clause's own span (Alma 41:10 corrected), never inside it; on the misparse the test was written for (the governor
        # with no complement: the that-clause hung inside the because-clause, Alma 41:10's frozen fixture) the old test stands
        M119_OUT["R3 interposed before its governor's complement"] += 1; return False
    j = int(op.id) - 1
    while j in by and by[j].upos == "PUNCT":
        j -= 1
    prev = by.get(j)
    own_ = set(_sub_ids(ch, kids))

    def be_(x):
        """R3 predicative's be; under SEAM_M119_SITE only a be of the reason clause itself - its dependent, or the
        governor with no complement of its own ("neither is it / because", Alma 32:39) - never the governor's copula
        ("blessed are they, for …")"""
        if x is None or (x.lemma or "").lower() != "be":
            return False
        if not M119_SITE:
            return True
        if int(x.id) in own_:
            new_ = True
        elif int(x.id) == gid and (x.deprel or "").split(":")[0] != "cop":
            new_ = not [k for k in kids.get(gid, []) if k != ch and (by[k].deprel or "").split(":")[0] not in (
                "nsubj", "expl", "punct", "aux", "cc", "mark", "discourse", "vocative")
                and not ((by[k].deprel or "") == "advmod" and (by[k].form or "").lower() in ("not", "never"))]
        else:
            new_ = False
        if not new_:
            M119_SITE_LOG.add((CURRENT_VERSE or "", CURRENT_BAND or "", "R3 predicative refused -> site",
                               (op.form or "").lower()))
        return new_
    if be_(prev):
        M119_OUT["R3 predicative"] += 1; return False
    if prev is not None and prev.upos == "PRON":
        j2 = j - 1
        while j2 in by and by[j2].upos == "PUNCT":
            j2 -= 1
        if be_(by.get(j2)):
            M119_OUT["R3 predicative"] += 1; return False
        if (prev.form or "").lower() in ("this", "that"):
            M119_OUT["R4 and this because"] += 1; return False
    return True


def score(v, a, o, b, tys, s, i):
    """(score or None if barred, rank, reasons) for a split of the line span [a, b) at offset o."""
    first, second = v.toks(a, o), v.toks(o, b)
    w1 = [t for t in first if t.upos != "PUNCT"]; w2 = [t for t in second if t.upos != "PUNCT"]
    short_side = len(w1) < MIN_SIDE or len(w2) < MIN_SIDE
    # w75 group B (SEAM_MIN_WEIGHT): the 3-word floor becomes a weight - its citation (Nasselqvist p.130) counts
    # Greek syllables of a comma, and Marschall pp.146-147 rejects any floor; an empty side is still refused
    # SEAM_G1 (framework l.76, step 1's form-of-address paragraph; atu-method's lens verdict on SA_DEFAULT): a line
    # that is only conjuncts, interjections or behold / O, and a vocative never stands alone, at any length ("And now
    # my brethren, /", "O my brethren, /", "Farewell, my son, /", "O then, /"). m33 / m65's whole-turn address (the
    # side is its whole sentence) is exempt
    if G1:
        for side in (w1, w2):
            if side and (all(_address_like(x, v) for x in side) or (G1_NP and _np_address_side(side, v))) \
                    and not _whole_sentence(side, v) and not (W115C and _address_member_side(side, v)):
                return None, 0, ["[ruling l.76] an address, interjection or conjunct never stands alone (And now my brethren, / if ye)"]
    # w79 (1) (part conj): a lone conjunct opening its clause joins the line it opens - a ruled [ours] bar on a closed
    # per-corpus list (w79; Chafe-1994 pp.63-64, such markers "may also be expressed as parts of larger units"). The
    # list: the conjunctive adverbs the corpus run found standing alone (lone-words, SEAM_LONE_WORD), and no other word.
    # Tested before the floor, so the more specific ruling is the one named
    if _w79("conj") and w1 and len(w1) <= 2 and any((x.form or "").lower() in LONE_CONJ for x in w1) \
            and all((x.form or "").lower() in LONE_CONJ or x.upos == "CCONJ" for x in w1):
        return None, 0, ["[ruling w79] a lone conjunct joins the line it opens (Wherefore, / after my father)"]
    # w79 (2) (SEAM_W79, part floor): under the weighted floor, a one- or two-word CLAUSE side stays barred ("Look, /",
    # "Repent ye, /") - [ours], until Stan's gold lines test it
    if short_side and (not MIN_WEIGHT or not w1 or not w2 or (_w79("floor") and "S-a" in tys)):
        return None, 0, ["a side under 3 words"]
    # SEAM_LONE_WORD (l.76): a side that is only interjections, discourse words, forms of address or bare function
    # words never stands alone ("O then, / why", Jacob 4:9). A lone conjunctive adverb ("Wherefore, /") or a one-word
    # verb ("Look, /") is not clearly l.76's - logged for atu-method, not barred
    if LONE_WORD:
        for side in (w1, w2):
            if not side or len(side) > 2:
                continue
            fn = lambda x: x.upos in ("INTJ", "CCONJ", "SCONJ", "ADP", "DET", "PART", "AUX") or \
                (x.deprel or "").split(":")[0] in ("discourse", "vocative")
            intj = lambda x: x.upos == "INTJ" or (x.deprel or "").split(":")[0] in ("discourse", "vocative")
            if all(fn(x) for x in side) or (any(intj(x) for x in side) and all(fn(x) or x.upos == "ADV" for x in side)):
                return None, 0, ["[l.76] an interjection, address or bare function word stands alone"]
            if all(fn(x) or x.upos in ("ADV", "VERB") for x in side):
                LONE_LOG.add((CURRENT_VERSE, " ".join(x.form for x in side)))
    h, by, kids, span = _unit_head(s, i)
    t = by[h]
    rel = (t.deprel or "").split(":")[0]
    gov = by.get(int(t.head)) if t.head else None
    # SEAM_CONJ_CLAUSE (Stan 2026-12-03 on 1 Ne 1:6: "and he saw and heard much / and because of the things which he
    # saw and heard he did quake"): a conjunct with a subject of its own opening at this seam is a new clause, not a list
    # member - S-a, and the list weights stay off it (the pair rule's _chain already reads it so)
    global CLAUSE_CONJ_NOW
    CLAUSE_CONJ_NOW = (CONJ_CLAUSE and _clause_conj_at(by, kids, span, i)) or (ORPHAN_GAP and _clause_conj_at(by, kids, span, i, _gap_clause))
    if CLAUSE_CONJ_NOW:
        tys = set(tys) | {"S-a"}
    # SEAM_CONJ_CLAUSE (c), the gate of 2026-12-06 (ledger GATE_20261206_ENGINE_MISREADS class (vi), Alma 48:15 "God would
    # prosper them in the land, / or in other words, / if they were faithful"): the seam CONJ_CLAUSE types S-a opens the
    # clause conjunct's line, and that line must hold the clause's own predicate - FW-TEST-FWD, the line "grammatically
    # complete on its own terms"; FW-BAR-LINEEND, a coordinator is not left with its clause still to come. Where the line
    # being split ends before the conjunct's head, the seam would open a line of the coordinator and the clause's fronted
    # words alone ("or in other words,"), so it is barred there; the clause's own interior seams are untouched (W105's
    # "but in this same year, yea, the thirtieth year, / they did destroy", 3 Ne 7:1)
    if CLAUSE_CONJ_NOW and CONJ_CLAUSE:
        k_cc = _clause_conj_at(by, kids, span, i, want_head=True)
        # (a line holding a fronted clause of the conjunct's own - "or rather, if he believed in God / it was his privilege",
        # Alma 30:9, CONJ_CLAUSE's must-not - predicates and stays open: the bar is for a line with no verb at all)
        # (only where the line end b is the engine's own cut: a fragment the INPUT's break makes is no new line of the
        # engine's - barring its opening would only move it to the end of the line before, Hel 9:7 "judgment-seat--and
        # behold, to their astonishment / they saw")
        in_ends_ = set()
        acc_ = 0
        for ln_ in v.lines:
            acc_ += len(al(ln_)); in_ends_.add(acc_)
        if k_cc is not None and id(by[k_cc]) not in {id(x) for x in second} and b not in in_ends_ \
                and not any(x.upos in ("VERB", "AUX") for x in second):
            return None, 0, ["[grammar FW-TEST-FWD] a clause conjunct's line never stops before its predicate (or in other words, / if)"]
    # SEAM_CONJ_CLAUSE (c), the same class from the other side (main e7b2db5's calibration failure, Alma 48:15 once OUTER_ATU's
    # forced split lands at "/ or in other words"): the bar above reads only the seam that OPENS the clause conjunct's line.
    # A seam INSIDE that line cuts it as surely: "or in other words, / if they were faithful" leaves the coordinator and the
    # fronted words with no predicate of their own. So no seam may end a line that opens on a clause conjunct (its coordinator
    # first) before the conjunct's predicate when the line holds no verb at all (FW-TEST-FWD; FW-BAR-LINEEND). A line with a
    # verb of its own (Alma 30:9 "or rather, if he believed in God / it was his privilege", the must-not) stays open, and so
    # does W105's S-f resumption after a frame and its aside ("but in this same year, yea, the thirtieth year, / they did
    # destroy", 3 Ne 7:1), the line W105 licenses (framework l.183)
    if CONJ_CLAUSE and "S-f" not in tys and first and not any(x.upos in ("VERB", "AUX") for x in first):
        f0_ = first[0]
        try:
            j0_ = int(f0_.id)
        except (TypeError, ValueError):
            j0_ = None
        if j0_ is not None and j0_ in by and by[j0_] is f0_:
            k0_ = _clause_conj_at(by, kids, span, j0_, want_head=True)
            if k0_ is not None and id(by[k0_]) not in {id(x) for x in first}:
                return None, 0, ["[grammar FW-TEST-FWD] a clause conjunct's line never stops before its predicate (or in other words, / if)"]
    # SEAM_ORPHAN_GAP, the same from inside the line (atu-method ledger ORPHAN_GAP_REMNANT_TEST, 2 Ne 21:6 "and the calf / and
    # the young lion and fatling together"): a line that opens on a gapped conjoin keeps at least two of its remnants -
    # FW-TEST-FWD "at least two remnants of the gapped clause stay on it". A seam inside it that leaves one remnant (or none)
    # on the opening line is barred; GAP_FLOOR reads the seam that opens such a line, this the seam that would close it
    if ORPHAN_GAP and first:
        f0_ = first[0]
        try:
            j0_ = int(f0_.id)
        except (TypeError, ValueError):
            j0_ = None
        if j0_ is not None and j0_ in by and by[j0_] is f0_:
            kg_ = _clause_conj_at(by, kids, span, j0_, _gap_clause, want_head=True)
            if kg_ is not None:
                on_ = {id(x) for x in first}
                rems_ = [kg_] + [c for c in kids.get(kg_, []) if (by[c].deprel or "").split(":")[0] == "orphan"]
                if sum(1 for r_ in rems_ if id(by[r_]) in on_) < 2:
                    return None, 0, ["[grammar FW-TEST-FWD m37 (b)] a gapped conjoin's line keeps two remnants (and the calf / and the young lion)"]
    # w79 (3) (part tail): a two-word tail with no dependent of its own ("/ to battle", Mosiah 9:16) is no seam, neither
    # S-a nor S-h (S-h w52 needs a dependent; the weak tendency of w77) - so it is no candidate. A tail with a word of
    # its own ("/ having faith", Jacob 4:11) is not bare: it falls under the floor (part floor)
    if _w79("tail") and 0 < len(w2) <= 2 and tys & {"S-a", "S-h"} and not any(
            by[k].upos != "PUNCT" and (by[k].deprel or "").split(":")[0] not in ("case", "det", "cc", "mark", "fixed")
            for k in kids.get(h, [])):
        return None, 0, ["[w79] a bare two-word tail is no seam (/ to battle)"]
    # no phrase begins here: the break falls INSIDE the clause headed by t, between its subject and
    # its verb - not between t and whatever governs t, so t's own relation (ccomp …) says nothing
    if span[h][0] < i and any((by[k].deprel or "").startswith("nsubj") and k < i for k in kids[h]):
        rel, gov = "pred", None
    # SEAM_G4 (framework l.26, l.74, l.61): a subject never ends a line alone - no break between a subject (clausal,
    # conjoined or inverted ones too) and its predicate unless a contentful aside on the subject stands between them,
    # and then it is that aside's resumption ("…king Noah, / repented", Mosiah 18:1). "Amalickiah and his brethren /
    # were angry" (Alma 51:4), "did my father, Lehi, / comfort" (1 Ne 5:6) are barred
    # the unit at the break may be the copula or auxiliary ("/ were angry", Alma 51:4): the subject hangs on the predicate
    ph = int(by[h].head) if (by[h].deprel or "").split(":")[0] in ("cop", "aux") and by[h].head and int(by[h].head) in by else h
    if G4 and (by[ph].upos in ("VERB", "AUX") or any((by[k].deprel or "").split(":")[0] == "cop" for k in kids[ph])):
        for k in kids[ph]:
            if (by[k].deprel or "").startswith(("nsubj", "csubj")) and k < i and int(ph) >= i:
                # SEAM_G4_ANAC: a first nominal resumed by a second subject of the same predicate is a dislocated topic,
                # not this clause's subject - the break before the resumption is S-f, not a subject cut
                if G4_ANAC and any((by[c].deprel or "").startswith("nsubj") and c > k for c in kids[ph]):
                    continue
                lo_k, hi_k = span[k]
                # the subject's OWN words (its subtree), not its span's range: a comma the parse hangs on the subject from
                # far off stretches the range over a whole fronted clause ("my beloved brethren, seeing that … things, /
                # let us remember him", 2 Ne 10:20: the vocative parsed nsubj of "let", the comma after "things" on it) -
                # atu-method's G4 verdict (b)
                own_k = _sub_ids(k, kids)
                if G4_OWN and any(j in by and by[j].upos != "PUNCT" and j not in own_k for j in range(lo_k, i) if j > k):
                    continue                        # something else stands between the subject and the break
                if not G4_OWN and any(j in by and by[j].upos != "PUNCT" for j in range(hi_k + 1, i)):
                    continue                        # something else stands between the subject and the break
                last_dep = max((c for c in kids[k] if by[c].upos != "PUNCT"), default=None)
                hi_w = max((j for j in (own_k if G4_OWN else range(lo_k, hi_k + 1)) if j in by and by[j].upos != "PUNCT"), default=hi_k)
                aside = last_dep is not None and span[last_dep][1] >= hi_w and (
                    (by[last_dep].deprel or "").split(":")[0] in ("acl", "advcl", "appos", "parataxis")
                    or by[last_dep].upos in ("VERB", "AUX")) and any(by[c].upos != "PUNCT" for c in kids[last_dep])
                # a relative or participle on the subject is an aside only when it describes - its head a name, or
                # v3 classed it describing; "those who were desirous ... / were angry" (Alma 51:4) and "he that is
                # found faithful ... /" (Ether 4:19) define their head
                if aside and (by[last_dep].deprel or "").split(":")[0] == "acl" \
                        and not (_named(by[k], by, kids, i) or clause_key(by, kids, last_dep) in DESCRIBED):
                    aside = False
                if not aside:
                    return None, 0, ["[ruling l.26, G4] a subject never ends a line alone (Amalickiah and his brethren / were)"]
    wts = []
    bar = grammar_bar(w1, w2, t, rel, gov, by, kids, i, wts)
    if bar:
        return None, 0, [bar]
    # SEAM_W157 (FW-SEAM-SC, w157 (b)): within the outer bound (35 syllables, the line being split) the "but" seam of a
    # restating corrective not X, but Y is held by a join weight; past it no weight, w134 (a) unqualified, and no seam opens
    # before the aside
    if W157 and w2 and str(w2[0].id).isdigit() and by.get(int(w2[0].id)) is w2[0]:
        w157_ = w157_sites(by, kids)
        j_ = int(w2[0].id)
        but_ = next((k_ for k_, r_ in w157_.items() if r_[2] == j_), None)
        if j_ in w157_ or but_ is not None:
            syl_ = line_syllables([x.form for x in v.toks(a, b) if x.upos != "PUNCT"])
            txt_ = " ".join(x.form or "" for x in w2[:8])
            if j_ in w157_ and syl_ > W102_SYL:
                W157_LOG.add((CURRENT_VERSE or "", CURRENT_BAND or "", "closed past the bound", txt_))
                return None, 0, ["[w157 (b), w134 (a)] past the outer bound no seam opens before a restating corrective "
                                 f"aside ({syl_} syllables)"]
            if j_ in w157_:
                W157_LOG.add((CURRENT_VERSE or "", CURRENT_BAND or "", "S-c open (stranded-negator bar stood aside)", txt_))
            elif syl_ <= W102_SYL:
                W157_LOG.add((CURRENT_VERSE or "", CURRENT_BAND or "", "but held (weight)", txt_))
                wts.append((-W157_W, f"[FW-SEAM-SC, w157 (b)] a restating corrective not X, but Y is one unit within the "
                                     f"outer bound ({syl_} syllables): a join weight at its but seam (-{W157_W})"))
            else:
                W157_LOG.add((CURRENT_VERSE or "", CURRENT_BAND or "", "but past the bound (no weight)", txt_))
    # SEAM_W164 (w164 (a)): a W-graded verb's first prepositional phrase takes a join weight, not a bar
    if W164:
        wp_ = w164_weight(w1, w2, by, kids)
        if wp_:
            W164_LOG.add((CURRENT_VERSE or "", CURRENT_BAND or "", "weight", wp_[0], wp_[1]))
            wts.append((-W164_W, f"[FW-BAR-COMP, w164 (a)] {wp_[0]} … {wp_[1]}: a join weight, not a bar (-{W164_W})"))
    # SEAM_GAP_FLOOR (FW-TEST-FWD, m37 (b); FW-BAR-CLOSURE): no line opens on a single remnant of a gapped clause
    if GAP_FLOOR:
        gk_ = gap_single_remnant(h, by, kids, {id(x) for x in second})
        if gk_:
            GAP_FLOOR_LOG.add((CURRENT_VERSE or "", t.form or "", gk_))
            return None, 0, ["[grammar FW-TEST-FWD m37 (b)] a single remnant of a gapped clause is a coordinated phrase, not a "
                             "closed clause (and also the sword girded about my loins)"]
    # SEAM_PSEUDO_COORD (w150 (a)): at a pseudo pair's seam rule (1) acts as a weight (applied at the end of scoring)
    pseudo_ = "S-b" in tys and "S-a" not in tys and span[h][0] <= i and _pseudo_second(h, by, kids)
    # SEAM_W99 (l.79 / l.80): a measure is never cut from its before / after; a defining before / after on a time noun is
    # barred inside its clause, and leans to join where it ends its clause
    # W102 AT-1 bars (atu-method 2026-12-04): l.75 complement, l.73 complex preposition, l.35 restrictive name, l.79 shared name
    if BAR_COMP or BAR_CPREP or BAR_NAME or BAR_SHNAME:
        ab_ = at1_bar(i, by, kids, span)
        if ab_:
            return None, 0, [ab_]
    # SEAM_W104 (l.75): a listed copular prepositional verb is never cut from its role phrase
    if W104 and w104_site(i, by, kids, span):
        return None, 0, ["[grammar w104] a copular prepositional verb is never cut from its role phrase (stand / for an ensign)"]
    w99_ = w99_site(i, by, kids, span) if W99 else None
    if w99_ and w99_[0] == "measure":
        return None, 0, ["[grammar w99] a measure is never cut from the before / after it measures (many hundred years / before)"]
    if w99_ and w99_[0] == "inside":
        return None, 0, ["[grammar w99] a before / after defining a time noun is never cut off inside its clause (in the night / before he cometh)"]
    rank = max(RANK.get(x, 1) for x in tys)
    sc, why = max(rank, 1), [f"{'/'.join(sorted(tys))} rank {rank}"]
    if w99_ and w99_[0] == "final":
        sc -= W99_LEAN; why.append(f"[w99 / w87 (b)] a before / after defining a time noun, ending its clause: the defining lean (-{W99_LEAN})")
    # SEAM_W130 (w130 / w126): below the outer bound, a trailing adjunct phrase that predicates nothing is not broken off
    # on length or seam typing alone - unless a motivation of its own fires there (D4, D5, S-f, S-c; FW-MOT-REF never does
    # here since w163 (a))
    # w152 (a) / w145 (a) (OUTER_BOUND_WORD_PROXY; atu-method's hold of 80e4b70, fix 2): "below the outer bound" is counted in
    # SYLLABLES only - FW-SIZE-OUTER's 35, the frame-marker not counted, exactly 35 within - read through within_bound, the
    # test SEAM_SYLLABLE_BOUND's forced-split exemption reads (one implementation). Within: Mosiah 18:10's joined line (26
    # words / 35 syllables), 1 Ne 7:12's (27 / 33), Mosiah 18:13's "having authority from the Almighty God, as a testimony
    # that …" (19 / 32). Past it, whatever its words: 3 Ne 2:18's 24-word line (43 syllables). A span past the 25-word proxy
    # but within 35 syllables escapes the proxy's forced split only under SEAM_SYLLABLE_BOUND: SEAM_W130 is meant to run with it
    w130_n_ = len([x for x in v.toks(a, b) if x.upos != "PUNCT"]) if W130 else 0
    if W130 and within_bound([x.form for x in v.toks(a, b) if x.upos != "PUNCT"]) \
            and _w130_phrase(w2, h, by, kids):
        w0_ = (w2[0].form or "").lower()
        # SEAM_EVEN_SLOT: "even" leaves the amplifier exclusion - w53's filled slot is typed S-c (excluded just below); the
        # shapes w147 holds open (a direction particle, a from … to range) stay excluded until the wiki rules
        amp_ = _W130_AMP
        if EVEN_SLOT and w0_ == "even":
            amp_ = _W130_AMP - {"even"}
            sh_ = w147_shape(h, by, kids, span) if not (tys & {"S-c", "S-f"}) else None
            if sh_:
                amp_ = _W130_AMP
                W147_HELD_LOG.add((CURRENT_VERSE or "", sh_, " ".join(x.form or "" for x in w2)[:80]))
        # SEAM_W147 / SEAM_W149 (w147 (a), w149 (c)): the even-phrase leaves the amplifier exclusion where the rulings join
        # it below the bound - a verb-hung range's second half (W147), a clause-final empty-slot even (W149); an
        # interrupting one keeps a2's marker (D5) and stays excluded, as does everything else
        if (W147 or W149) and w0_ == "even" and int(w2[0].id) in by and by[int(w2[0].id)] is w2[0]:
            rd_ = even_reading(int(w2[0].id), by, kids, span)
            vd_ = rd_["verdict"] if rd_ else None
            amp_ = _W130_AMP - {"even"} if ((W147 and vd_ == "range-verb") or (W149 and vd_ in ("empty", "simile"))) \
                else _W130_AMP
        excl_ = (tys & {"S-c", "S-f"}) or w0_ in amp_ or " ".join((x.form or "").lower() for x in w2[:2]) == "or rather" \
            or (w0_ not in ("and", "but", "or") and w0_ == (w1[0].form or "").lower())
        # w163 (a): FW-MOT-REF never fires here - no a/an stand-in, no exemption patch (W163_LOG: the joins the retired
        # blocker would have refused)
        arts_ = [x for x in w2[:4] if (x.form or "").lower() in ("a", "an") and (x.deprel or "") == "det"]
        if not excl_:
            if arts_:
                W163_LOG.add((CURRENT_VERSE or "", CURRENT_BAND or "", " ".join(x.form or "" for x in w2)[:80]))
            if w130_n_ > OUTER:
                W130_SYL_LOG.add((CURRENT_VERSE or "", CURRENT_BAND or "", " ".join(x.form or "" for x in w2)[:80]))
            return None, 0, ["[w130] a trailing adjunct phrase that predicates nothing joins its line (below the outer bound)"]
    for d, r in wts:
        sc += d; why.append(r)
    if short_side:
        sc -= MIN_PEN; why.append(f"[w75 B] a side under 3 words (-{MIN_PEN})")
    # a63: an appositive to a subject ("And I, / even I, whom ye call your king") - its own unit
    # w75 F (a63): the appositive has a determiner or a dependent of its own - an [ours] stand-in for Quirk §17.68's
    # nonrestrictive apposition (w80). It misses a bare-name nonrestrictive appositive such as "The President of the
    # company, Mrs Louise Parsons"
    if rel == "appos" and gov is not None and (gov.deprel or "").startswith("nsubj") and not (
            F_ON("a63") and not any((by[k].deprel or "").split(":")[0] not in ("punct", "cc") for k in kids[h])):
        sc += W["a63"]; why.append(f"[tendency a63] appositive to a subject (+{W['a63']})")
    first_lemmas = {(x.lemma or "").lower() for x in first}
    subj = [by[k] for k in kids[h] if (by[k].deprel or "").startswith("nsubj")]
    # SEAM_D3_INSIDE (w97, l.105): no D3 point at the break between a fronted frame and its clause
    # never at an interruption seam: "king of Judah, / (my father, Lehi, having dwelt …)" is S-f (1 Ne 1:4)
    d3_frame = frame_edge_at(i, by, kids, span) if D3_INSIDE and not (tys & {"S-c", "S-f"}) else None
    d3_edge = d3_frame is not None
    if d3_edge:
        D3_INSIDE_LOG.add((CURRENT_VERSE, i))
    # SEAM_FRAME_JOIN: a fronted frame's seam with its predicate (frame_join_site) - w97, no D3 point scores there either
    fj_ = frame_join_site(i, by, kids, span) if FRAME_JOIN else None
    if fj_ is not None:
        d3_edge = True
    if subj and not any((by[k].deprel or "") == "expl" for k in kids[h]) and bm._participant(subj[0]) \
            and not bm._ambiguous(subj[0]) and (subj[0].lemma or "").lower() not in first_lemmas and not d3_edge:
        sc += 1; why.append("new participant (D3a)")
    # w54 (atu-nlp-wiki cda1397): the time-frame point scores only the break BEFORE the frame - the
    # frame must open the second line (k >= i), never sit on the first ("after many days / there were")
    # framework ca366ba: a fronted PLACE frame is a point of departure too, scored the same way
    # A time word that is the unit's OWN marker or preposition ("even until death", "until you are
    # dead") makes the unit itself the frame: it is a point of departure only when it comes BEFORE the
    # clause it belongs to. A trailing time phrase or clause scores nothing (atu-nlp-wiki on eb4dec1).
    own_marker = lambda k: (by[k].deprel or "").split(":")[0] in ("case", "mark")
    unit_fronted = bool(t.head) and int(t.head) in by and int(t.head) > h
    # SEAM_D3B_FRONT: the frame k (or, where k is the unit's own marker, the unit itself) and the clause it opens
    fr = lambda k: (not D3B_FRONT) or (_d3b_fronted(span[h][0], int(t.head), i, by, kids, span) if (unit_fronted and own_marker(k))
                                       else _d3b_fronted(span[k][0], h, i, by, kids, span))
    if not d3_edge and any((by[k].form or "").lower() in bm.TIME and i <= int(k) < h and (unit_fronted or not own_marker(k)) and fr(k)
           for k in kids[h]) or any(
            (by[k].deprel or "").split(":")[0] == "obl" and (by[k].form or "").lower() in bm.TIME_NOUNS and i <= int(k) < h and fr(k)
            for k in kids[h]):
        sc += 1; why.append("fronted time frame (D3b)")
    elif not d3_edge and any((by[k].deprel or "").split(":")[0] in ("obl", "advmod") and i <= int(k) < h
             and ((by[k].form or "").lower() in bm.PLACE_NOUNS or (by[k].form or "").lower() in ("there", "thither", "thence", "hither"))
             and fr(k) for k in kids[h]):
        # w75 C (place): Levinsohn §17.2.2 - a place change is "not independent evidence" without a change of cast
        # or time; the time frame is the branch above, so here it needs a new participant (D3a)
        if not (C_ON("place") and "new participant (D3a)" not in why):
            sc += 1; why.append("fronted place frame (D3b, ca366ba)")
    # SEAM_PAIR_MODAL: atu-method m101 rev 2 (4-process/proposal-m101-pair-weight-2026-12-02.md,
    # 1ba79b2) - Stan's 18:10 "that ye will serve him and keep his commandments" as a criterion
    # SEAM_PAIR_SCORE (m106 / m108 V2 as framework §2 step 3 carries it, atu-method 14b1dff: "an [ours] weight"): at the
    # seam INSIDE a short pair under one governor the weight acts in the scoring, so the layout does not choose that
    # seam - not only the after-the-fact join, which acts only when the joined line is the pair itself. Stan 2026-12-03
    # on 1 Ne 1:8 "… in the attitude of singing / and praising their God.": "too short". Never at S-a (l.80)
    if PAIR_SCORE and PAIR_SCORE_LIVE and PAIR_N and "S-b" in tys and "S-a" not in tys and pair_site(by, kids, span, i) \
            and _pair_guards(v, s, by, kids, span, i, tys):
        sc -= PAIR_PEN; why.append(f"[ours m106 / V2] a short pair under one governor stays on one line (-{PAIR_PEN})")
    if PAIR_MODAL and "S-b" in tys and rel == "conj" and pair_modal(t, tys, by, kids):
        sc -= 1; why.append("[m101 rev 2] a pair under one auxiliary, the second refers back (-1)")
    # w52: BOFM-EP-1 is the weight on an S-h "according to" seam (manner binds) [ours]
    if "S-h" in tys and len(tys) == 1 and w2 and (w2[0].form or "").lower() == "according" and not C_ON("ep1"):
        # w75 C (ep1): off - "ground first" (w67 (a)); the canon calls it a REVIEW tiebreaker (C l.2329)
        sc -= 1; why.append("[ours BOFM-EP-1] according to: manner binds (-1)")
    # F3 (atu-method's lens verdict): at a clause conjunct only the list holds drop (m84's -2, w48's hold, the series
    # weights); the positives the seam earned stay - the own-dependent +1 (Alma 38:8 "; and never,", Jacob 7:6, ...)
    if "S-b" in tys:
        hh = int(t.head) if t.head else None
        # SEAM_W48_SERIES (B5): a conjunct with its own subject is no member, whatever CONJ_CLAUSE says (FW-SEAM-SA);
        # SEAM_W131: a nested coordination counts only the conjuncts that share the seam's coordinator (_coord_group)
        grp_ = None
        if W131 and (by[h].deprel or "").startswith("conj"):
            f_, g_ = _coord_group(h, by, kids)
            grp_ = (f_, set(g_)) if set(g_) != set(_chain(h, by, kids)[1]) else None
        is_member = lambda k: (by[k].deprel or "").startswith("conj") and not (CONJ_CLAUSE and sp.clause_conjunct(k, by, kids)) \
            and not _series_clause(k, by, kids) and not _gap_clause(k, by, kids) and (grp_ is None or k in grp_[1])
        w84m = "member" in W84_PARTS and hh in by and (by[h].deprel or "").startswith("conj")
        ser = _w84_series(h, hh, by, kids) if w84m else None
        # a nested group counts its own members, its first one included wherever the parse hung it (members beyond the first)
        n_ser = (sum(1 for k in grp_[1] if k != grp_[0] and is_member(k))) if grp_ is not None else \
            (sum(1 for k in kids[hh] if is_member(k)) if hh in by else 0)
        series_ = hh in by and ((len(ser) >= 3) if w84m else n_ser >= 2)
        chain_pool = None
        # SEAM_CONJ_CLAUSE class (a), the gate of 2026-12-06 (ledger GATE_20261206_ENGINE_MISREADS, class (iii), 3 Ne 19:27
        # "and he turned from them again, / and went a little way off / and bowed himself to the earth; / and he prayed"): the
        # count above reads the governor's own conjuncts, so a member the parse hangs on its sister ("bowed" conj>went) is
        # missed. With the clause conjunct ("and he prayed") counted, that never showed; once it leaves, the series of three
        # read as a pair (class (a)'s "short pair a clause conjunct has left", -2) and its first seam joined while the second
        # broke - members unlike (FW-SERIES-W48). Where a clause conjunct has left, the series is read on the whole
        # coordination (_chain: the root and every conjunct below it, the nested ones included)
        if CONJ_CLAUSE and not w84m and not series_ and grp_ is None and hh in by and (by[h].deprel or "").startswith("conj") \
                and any((by[k].deprel or "").startswith("conj") and not is_member(k) for k in kids[hh]):
            r_ch, ch_ = _chain(h, by, kids)
            if sum(1 for k in ch_ if k != r_ch and is_member(k)) >= 2:
                series_ = True
                chain_pool = [k for k in ch_ if k != r_ch and is_member(k)]
        # SEAM_CONJ_CLAUSE class (a) (atu-method's gate 2026-12-05, ledger CONJ_CLAUSE_SUBJECTLESS_BREAK; FW-SEAM-SA: "A
        # conjunct without its own subject stays under the member rules"). With the switch off, a clause conjunct sat in the
        # coordination's w48 pool, and its own shortness held its subjectless sisters by proxy; with the switch on it leaves
        # (right: it is no member), and the hold went with it. What the member rules then say, at a subjectless member's seam
        # in a coordination a clause conjunct has left (cc_left):
        #  - a series of three or more phrase members: w48's all-or-none is read on the phrase members, the member being
        #    broken off included ("and went over", Ether 7:4: a phrasal verb's particle (compound:prt) is part of its verb,
        #    no phrase of the member's own - [ours], on this path only; the shipped test counts it under "compound"). A
        #    verbal member's clausal content counts as its own (FW-WT-PAIR's "object, oblique or clausal complement";
        #    atu-method's SEAM_W48_CLAUSE (a) ruling): Omni 1:26 "and continue in fasting and praying" can stand as a line;
        #  - a pair (the clause conjunct "never counts toward a series' three", so two phrase members are left): FW-WT-PAIR,
        #    weighed in the scoring as SEAM_PAIR_SCORE weighs it (PAIR_PEN) - each member within the bound, counted whole,
        #    not both verbs with a complement (m107): 1 Ne 17:52 "they were confounded / and could not contend against me".
        #    The post-layout pair join misses it (pair_site's same-part-of-speech test: "confounded" is a copular ADJ)
        cc_left = CONJ_CLAUSE and not CLAUSE_CONJ_NOW and not w84m and not W48_MEMBER and hh in by and is_member(h) \
            and any((by[k].deprel or "").startswith("conj") and not is_member(k) for k in kids[hh])
        if cc_left and not series_ and _cc_pair_holds(hh, h, by, kids):
            sc -= PAIR_PEN; why.append(f"[ours m106 / V2, w83] a short pair a clause conjunct has left stays on one line (-{PAIR_PEN})")
        # SEAM_W146 part pair (w140 (a): a complement conjunct's seam is S-b, "and FW-WT-PAIR applies"): a conjunct with a
        # subject of its own that w146 reads as a complement conjunct, the governor's only conjunct - the pair holds as class
        # (a)'s does, each member counted whole (w144 (a)): 1 Ne 3:25 "saw our property, and that it was exceedingly great"
        # (2 + 5) holds; 1 Ne 4:28's "and that he had slain me and had sought …" (13) and Jacob 7:26's first member (7) do not
        elif W146 and "pair" in W146_PARTS and hh in by and (by[h].deprel or "").startswith("conj") \
                and sp.clause_conjunct_subject(h, by, kids) and sp.complement_conjunct(h, by, kids) \
                and [k for k in kids[hh] if (by[k].deprel or "").startswith("conj")] == [h] \
                and _cc_pair_holds(hh, h, by, kids, whole=True):
            sc -= PAIR_PEN; why.append(f"[ours m106 / V2, w140 / w146] a short complement pair stays on one line (-{PAIR_PEN})")
            W146_LOG.add((CURRENT_VERSE, f"{by[h].form}/{h}", "pair hold (FW-WT-PAIR, members whole)"))
        if not CLAUSE_CONJ_NOW and series_:
            sc += d4w(t, False); why.append("[ours] series of three or more (D4; the N=3+ cliff, w46) (+1)")
            if (id(s), hh, _cat(by[h])) in BROKEN_SERIES if w84m else (id(s), hh) in BROKEN_SERIES:
                sc += W48; why.append(f"[ours w48] the series is already broken: members alike (+{W48})")
            # w48's other half: all or none. A member that cannot stand as a line (under 3 words:
            # "and redemption,") holds the whole series; members sharing the first one's determiner
            # belong to the first unit ("the power, and sufferings, and death of Christ", Mosiah 18:2)
            # [ours] calibration on Stan's Mosiah 18:9 (w78); Levelt p.386 points the other way (listing intonation,
            # one phrase per member); a weight, never more without a source
            DETS = ("det", "nmod:poss")
            first_det = any((by[k].deprel or "") in DETS for k in kids[hh])

            def words(k, seen=()):
                return (by[k].upos != "PUNCT") + sum(words(c, seen + (k,)) for c in kids[k] if c not in seen)
            # SEAM_W48_NP (w77, audited): the phrase test only for a NOUN or PREPOSITIONAL member - Marschall T3(b)
            # speaks only of cola below the clause; SEAM_W48_MEMBER (w77): the hold weighs only the member being
            # broken off, not any short member anywhere in the series
            def np_member(k):
                return by[k].upos in ("NOUN", "PROPN", "PRON", "NUM") or any((by[c].deprel or "") == "case" for c in kids[k])
            pool = [h] if (W48_MEMBER and (by[h].deprel or "").startswith("conj") and int(by[h].head or 0) == hh) else \
                ([] if W48_MEMBER else [k for k in (ser if w84m else kids[hh]) if (w84m or is_member(k)) and k != h])
            if chain_pool is not None:      # F3: the members the governor's own conjuncts missed (nested on a sister)
                pool = [k for k in chain_pool if k != h]
            if cc_left:      # class (a): the member being broken off is read too
                pool = pool + [h]
            pool = [k for k in pool if not _own_subject(k, by, kids)]
            short = [k for k in pool
                     if not (first_det and not any((by[c].deprel or "") in DETS for c in kids[k]))
                     and (words(k) < MIN_SIDE or (W48_PHRASE and (not W48_NP or np_member(k)) and not any(
                         (by[c].deprel or "").split(":")[0] in ("nmod", "amod", "acl", "obl", "obj", "nummod", "compound")
                         and not (W84_PARTS & {"c", "cn", "poss"} and (by[c].deprel or "") == "nmod:poss")
                         and not (cc_left and (by[c].deprel or "") == "compound:prt" and not (chain_pool is not None and any(
                             by[d].upos != "PUNCT" for d in kids.get(c, []))))
                         for c in kids[k]) and not _clausal_content(k, by, kids)
                         and not (cc_left and _verb_clausal(k, by, kids))))]
            # SEAM_W48_PHRASE (on by default): a member with no phrase of its own cannot take a line either ("and in
            # all things", Mosiah 18:9, Stan's line). [ours] calibration on Stan's Mosiah 18:9 (w78); Levelt p.386
            # points the other way (listing intonation, one phrase per member); a weight, never more without a source
            if short and cc_left:
                sc -= 2; why.append("[ours w48 / w83] all or none, read on the phrase members a clause conjunct left "
                                    "(the member broken off included): a member cannot stand as a line (-2)")
            elif short:
                sc -= 2; why.append("[ours w48] all or none: a member cannot stand as a line (-2)")
        # a member with a dependent of its own carries a separate idea unit: Marschall-2024 pp.153-154 (phrase-cola
        # "qualified by dependents" can "stand on their own as cola"; Hoek p.363 was the wrong citation - its ex. (7)
        # refuses exactly this case). Held at 0 for the gold pilot (w75) under SEAM_GROUP_C
        # SEAM_W84 part c (atu-method 2026-12-04): w75 set this weight to 0 until the gold pilot (the ruled state), and
        # framework l.45: "What does not count: … a determiner, a possessive" - "and our silver" has no dependent of its own
        if any((by[k].deprel or "").split(":")[0] in ("nmod", "amod", "acl", "obl", "obj", "nummod", "compound")
               and not (W84_PARTS & {"c", "cn", "poss"} and (by[k].deprel or "") == "nmod:poss")
               for k in kids[h]) or _clausal_content(h, by, kids, {id(x) for x in second}):
            if C_ON("owndep") or "c" in W84_PARTS or ("cn" in W84_PARTS and _cat(by[h]) == "N"):   # cn: nominal members only (the lenses on c: verbal / clausal members lean on this +1 until CONJ_CLAUSE, PART_CONJ and m107 ship)
                why.append("member with its own dependent (0, held for the gold pilot, w75)")
            else:
                sc += 1; why.append("member with its own dependent")
    w0 = (w2[0].form or "").lower()
    # SEAM_W115A (atomicity lens, Mosiah 5:12, Alma 32:29): at a first-person performative frame's content seam, the frame's
    # own subject repeated is no D4 parallel, and an answer yea / nay opening the content is no D5 amplifier
    perf_seam = W115A and any(w.startswith("join-default: a first-person performative") for w in why)
    if w0 not in ("and", "but", "or") and w0 == (w1[0].form or "").lower() and not perf_seam:
        sc += d4w(t); why.append(f"repeated opener (D4) (+{d4w(t)})")
    elif D4_SISTER:
        pm = parallel_member(v, a, o, h, rel, by, kids, span)
        if pm:
            sc += d4w(t); why.append(f"parallel member: repeats '{pm}' in the same function (D4 i) (+{d4w(t)})")
            D4_LOG.append(pm)
        elif series_member(h, rel, by, kids, span):
            sc += d4w(t, False); why.append("series of three or more of the same type (D4 ii) (+1)")
    low2 = " ".join((x.form or "").lower() for x in w2[:2])
    if (w0 == "yea" and not perf_seam) or low2 == "or rather":
        sc += 1; why.append("marker (D5)")
    if tys & {"S-c", "S-f"}:
        sc += 1; why.append("interruption")
    # SEAM_W118 (w118): a nonrestrictive appositive directly after a 1st / 2nd-person personal pronoun joins it - a
    # join-default weighed by length (FW-MOT-SCSF), not a bar (Mormon 3:18 'yea, unto you, / twelve tribes of Israel').
    # Not a 3rd-person pronoun, a noun or a vocative
    if W118 and "S-c" in tys and rel == "appos" and gov is not None and gov.upos == "PRON" \
            and (gov.form or "").lower() in _PRON12 and h > int(gov.id) \
            and all(by[j].upos == "PUNCT" for j in range(int(gov.id) + 1, span[h][0]) if j in by) \
            and not any((by[k].form or "").lower() in ("my", "our", "thy", "thine", "your", "mine")
                        and (by[k].deprel or "").startswith("nmod:poss") for k in kids.get(h, [])):
        # (an appositive carrying a 1st / 2nd-person possessive is no apposition on the pronoun: the speaker's address
        # "exhort you, my brethren" (Alma 34:39, Moroni 10:8, 10:18 - FW-ADDRESS's, not w118's), or a possession, not the
        # person: "thee--thy desolation and destruction" (2 Ne 8:19))
        sc += W118_JD; why.append(f"join-default: an appositive joins its 1st / 2nd-person pronoun (w118) ({W118_JD})")
    # (SEAM_D3_INSIDE leaves the new-referent point alone: l.114 lists it apart from D3, and w97 reaches D3 (a)-(c) only)
    if any((x.form or "").lower() in ("a", "an") and (x.deprel or "") == "det" for x in w2[:4]) and not C_ON("newref") \
            and not (W130 and within_bound([x.form for x in v.toks(a, b) if x.upos != "PUNCT"]) and _w130_phrase(w2, h, by, kids)):
        # (SEAM_W130 with w163 (a): FW-MOT-REF is clause-level only - no new-referent point at a trailing phrase within the bound)
        # w75 C (newref): off - no ruling or citation; Lambrecht pp.184-186 speak of the clause, not the line
        sc += 1; why.append("new referent")
    if ("relcl" in (t.deprel or "") or rel == "acl") and gov is not None:
        why.append("describes a named noun (0)")
    if rel == "conj" and t.upos in ("VERB", "AUX") and not subj:
        # a67 (w46 (a')): a shared-subject verb carrying its own complement is a new idea, weighted
        # toward its own line; one without stays a continuation (D6)
        if any((by[k].deprel or "").split(":")[0] in ("obj", "iobj", "obl", "ccomp", "xcomp", "parataxis")
               for k in kids[h]) or _clausal_content(h, by, kids, {id(x) for x in second}):
            sc += W["a67"]; why.append(f"[tendency a67] shared subject, own complement (+{W['a67']})")
        else:
            sc -= 1; why.append("same subject continues (D6 -1)")
    # a ratified join-default holds here (readers-bofm a21-a23 reason / purpose, a27 fronted if):
    # w37 weighs it, it does not repeal it
    # SEAM_D3_INSIDE + w54's frame join-default (framework l.101: "w54's frame join-default is time and place only"; l.105:
    # "The S-d seam after such a frame stays licensed and is taken only on size or another motivation"): at the edge of a
    # fronted time / place PHRASE frame the join holds unless the positive signs (l.149: a shift of vantage, parallelism, an
    # author marker - not a new referent) reach the threshold. A clause frame keeps S-a's default
    if d3_frame is not None and (by[d3_frame].deprel or "").split(":")[0] in ("obl", "advmod") and _w54_slot(d3_frame, by, kids, span):
        if W105 and w105_aside(d3_frame, i, by, kids, span):
            # w105 (framework l.183): a nonrestrictive aside on the frame's last noun lifts the frame join at this S-f
            # resumption, which is then weighed like any other (m123); w97's bar still holds (no D3 here)
            W105_LOG.add((CURRENT_VERSE, i))
            why.append("[w105] an aside on the frame's last noun lifts its join at the resumption (weighed)")
        else:
            sc -= 2; why.append("join-default: time / place frame (w54) (-2)")
    opener = [by[k] for k in kids[h] if int(k) < h and (by[k].deprel or "").split(":")[0] in ("mark", "advmod", "cc")]
    ow = {(x.form or "").lower() for x in opener}
    aux = {(by[k].form or "").lower() for k in kids[h] if (by[k].deprel or "").startswith("aux")}
    # a TRAILING purpose (a21's scope): the infinitive follows its verb ("Wherefore, I, Nephi, to be
    # obedient … , went" is fronted and stays out)
    r7inf = R7INF and o not in R7_NO and r7_site(h, rel, gov, ow, by, kids)
    if r7inf:
        R7_HELD[o] = (s, h, int(gov.id))
        R7_EVER.add(o)
    # m119 (atu-method 68d7135; Stan: "for m119, let's follow the literature and split in a more nuanced
    # fashion"): a FINITE trailing REASON clause (for, because; a22's in-sentence reason-for with it) is an
    # ordinary clause seam - a21's join lifted for it, as a72 did for a27. Purpose (that + may/might, lest)
    # and the infinitival purpose keep a21's join at ordinary seams. Behind SEAM_M119.
    join_openers = {"lest", "insomuch"} if (M119 and ow & {"because", "for"} and _m119_site(h, w2, by, kids)) \
        else {"because", "for", "lest", "insomuch"}
    # framework l.127 / BOFM-R27 (w67 (a)): "insomuch THAT" (result) is a split default; "insomuch as" ('since',
    # 2 Ne 9:15, where the parse also gives the clause the frame's own "that") is not - "that" must follow it
    # v2 (atu-method's verdict on 57c940a): only at the seam that OPENS on "insomuch that" - not at every seam
    # whose unit head the marker modifies (v1 reached Alma 30:53's interior "verily" seam and Alma 12:13's "then")
    # held: 1 Ne 16:39 (silent) - the insomuch seam wins the forced split and "food, / that we did not perish" is
    # lost (over-merge lens, atu-method 2026-12-03); released at the THRESHOLD refit (w75 step 4)
    # SEAM_COMPOUND_SUB moves the insomuch seam before "insomuch" - w67 (a)'s split default goes with it
    if (INSOMUCH_SPLIT or COMPOUND_SUB) and (CURRENT_VERSE, CURRENT_BAND) not in INSOMUCH_HELD \
            and i in by and (by[i].form or "").lower() == "insomuch" and i + 1 in by \
            and (by[i + 1].form or "").lower() == "that" and any(x is by[i] for x in opener):
        join_openers = join_openers - {"insomuch"}
    # SEAM_W96: a21 does not reach an appositive that-clause on a noun (l.250) - no purpose join-default at its seam
    w96_seam = W96 and w96_clause(h, by, kids) is not None
    # SEAM_FRAME_JOIN: at a frame seam inside a reason / purpose clause, the clause's own subordinator stands before the frame
    # (on the line before) - a21's join belongs to the seam that opens on it, not to this one (Alma 38:2 "for as you have
    # commenced …, / even so I hope": the join there is the frame's, w101 (a))
    fj_a21_off = fj_ is not None and not any(id(x) in {id(y) for y in second} for x in opener
                                            if (x.form or "").lower() in join_openers | {"that"})
    if not w96_seam and not fj_a21_off and (ow & join_openers or ("that" in ow and aux & {"may", "might", "mayest", "mightest"}) or r7inf):
        # SEAM_W135 (a): a same-subject infinitive of purpose (R7's site, or "for to" + infinitive, with no subject of its own)
        # carries the heavier infinitival keep weight; a finite purpose or a reason clause keeps -2
        inf_ = W135 and (r7inf or ("for" in ow and any((by[k].deprel or "") == "mark" and (by[k].form or "").lower() == "to"
                                                        for k in kids[h]))) \
            and "lest" not in ow and not ("that" in ow and aux & {"may", "might", "mayest", "mightest"}) \
            and not any((by[k].deprel or "").startswith(("nsubj", "csubj", "expl")) for k in kids[h])
        if inf_:
            sc += W135_INF_JD
            why.append(f"join-default: purpose infinitive, same subject (w135 (a)) ({W135_INF_JD:g})"
                       + (" [R7: to + VERB on a motion verb]" if r7inf else ""))
            why.append("JD_PURPOSE_INF")
            W135_LOG.add((CURRENT_VERSE, CURRENT_BAND, o, "weight"))
        else:
            sc -= 2; why.append("join-default: reason / purpose (-2)" + (" [R7: to + VERB on a motion verb]" if r7inf else ""))
        # m122's ceiling is the PURPOSE join's (SEAM_M119 R5): lest, that + may / might, the infinitival purpose
        # (R7's, and "for to" + infinitive) - not a reason clause that keeps a21's join
        if any((by[k].deprel or "") == "cop" and k < h for k in kids[h]):
            pass                    # a predicative that-clause ("intent / is that I may persuade", 1 Ne 6:4) is no purpose
        elif "lest" in ow or ("that" in ow and aux & {"may", "might", "mayest", "mightest"}) or r7inf or (
                "for" in ow and (_for_to_infinitive(h, by, kids) if M119_SITE else any(
                    (by[k].deprel or "") == "mark" and (by[k].form or "").lower() == "to" for k in kids[h]))):
            # SEAM_M119_SITE: "for … to" is a purpose only as a for (NP) to-infinitive - "for ye ought to tremble" is a
            # finite reason clause (Mosiah 15:26)
            why.append("JD_PURPOSE")
        if JD_LOW:
            why.append("JD_SITE")
    # SEAM_A27=0: measurement only - what lifting a27's fronted-if join-default would change (Stan
    # 2026-12-03: "less convinced that if-then constructs need to be on a single line")
    if A27 and a27_site(s, i, w1):
        sc -= 2; why.append("join-default: fronted if (-2)")
    if pseudo_ and i == min(j for j in range(span[h][0], span[h][1] + 1) if j in by and by[j].upos != "PUNCT"):
        PSEUDO_LOG.add((CURRENT_VERSE or "", f"{by[pseudo_[0]].form} / {t.form}"))
        sc -= PSEUDO_W
        why.append(f"[FW-WT-PAIR (1), w150 (a)] a pseudo pair stays one predicate, at any size - a weight (-{PSEUDO_W})")
    # SEAM_FRAME_JOIN (FW-KEEP-JD; w98 / w106 (f), w100 (a), w101 (a), w137 (b), w138 (c), w139 (a)): the frame joins its main
    # clause; the join stands unless the positive signs reach the threshold (FW-CALIB), and length never lowers it
    if fj_ is not None:
        if not any(w.startswith("join-default: time / place frame (w54)") for w in why):
            sc -= 2
        why.append(f"join-default: a fronted frame joins its main clause ({fj_[1]}; FW-KEEP-JD) (-2)")
        why.append(FRAME_JD_TAG)
        FRAME_JOIN_LOG.add((CURRENT_VERSE or "", CURRENT_BAND, fj_[1],
                            " ".join(by[k].form or "" for k in range(span[fj_[0]][0], span[fj_[0]][1] + 1) if k in by)[:60],
                            " ".join(x.form or "" for x in w2[:6])))
    # SEAM_W156 (w156 (b), w154 (a)): a seam inside a degree correlative - before its that-clause or anywhere between the
    # degree word and it - takes the join weight; below the bound no length pressure takes it, past it it leans (split_line)
    w156_ = w156_straddle(i, by, kids) if W156 else None
    if w156_:
        syl_ = line_syllables([x.form for x in v.toks(a, b) if x.upos != "PUNCT"])
        bar_ = (by[w156_[0]].form or "").lower() in ("sufficient", "enough")
        W156_LOG.add((CURRENT_VERSE or "", CURRENT_BAND or "", f"{by[w156_[0]].form} … / {' '.join(x.form for x in w2[:4])}",
                      ("bar, " if bar_ else "") + ("below" if syl_ <= W102_SYL else "past")))
        if bar_:
            # w162 (b) (Stan 2026-12-06: "sufficent that/enough that feel unbreakable to me"; FW-BAR-CORREL): sufficient /
            # enough … that keeps the comparison bar at any length, within the bound and past it; only so / such … that
            # is the weight
            return None, 0, ["[grammar FW-BAR-CORREL, w162 (b)] sufficient / enough is never cut from its that-clause "
                             "(have sufficient, / that ye remain)"]
        sc -= W156_W
        why.append(f"{W156_TAG} the result clause joins its degree word ({by[w156_[0]].form} … that) - a weight (-{W156_W}); "
                   f"the line {syl_} syllables, {'within' if syl_ <= W102_SYL else 'past'} the bound")
    return sc, rank, why


def a27_site(s, i, w1):
    """a27's one seam: the end of an if-clause placed BEFORE its main clause, where the main clause
    begins - the if-clause (advcl marked "if") ends on the first line's last word and its head verb
    comes after the seam. A seam inside the if-part ("if he listeth to obey him, and remaineth /
    and dieth in his sins", Mosiah 2:33) is not a27's site (atu-method on 98b2327: an engine defect
    against a27's own text; the line-start "if" test held both)."""
    by, kids, span = sp._tree(s)
    last = next((x for x in reversed(w1) if any(x is y for y in s)), None)
    if last is None:
        return False
    for k, x in by.items():
        if (x.deprel or "").startswith("advcl") and k < i and x.head and int(x.head) >= i                 and any((by[m].form or "").lower() == "if" and (by[m].deprel or "") == "mark" for m in kids[k]):
            end = max(j for j in range(span[k][0], span[k][1] + 1) if j in by and by[j].upos != "PUNCT")
            if end == int(last.id):
                return True
    return False


ASIDE_LOG = {"closed": 0, "refused": 0}
FORCE_CLOSE = os.environ.get("SEAM_FORCE_CLOSE", "0") == "1"


def aside_end(v, s, i, b):
    """If the seam at token i OPENS an aside (an S-c seam, or a participle / apposition / describing
    relative) that does not end its sentence, the offset where the aside ends within [.., b)."""
    h, by, kids, span = _unit_head(s, i)
    t = by[h]
    if (t.deprel or "").split(":")[0] not in ("acl", "appos") and not (h == i and (t.deprel or "").startswith("vocative")):
        return None
    end = span[h][1]
    j = min((k for k in by if k > end and by[k].upos != "PUNCT"), default=None)
    # w51: a distributive "every one according to …" is one verbless clause - the aside runs to the
    # end of the "according to" phrase, whatever the parse hangs it on
    last_two = " ".join((by[k].form or "").lower() for k in (end - 1, end) if k in by)
    if j is not None and (by[j].form or "").lower() == "according" and last_two in DISTRIBUTIVE:
        hd = int(by[j].head) if by[j].head else j
        end = max(span.get(hd, (j, j))[1], j)
        j = min((k for k in by if k > end and by[k].upos != "PUNCT"), default=None)
    if j is None or id(by[j]) not in v.off:
        return None                      # the aside ends its sentence
    e = v.off[id(by[j])]
    return e if e < b else None


def licensed(v, a, o, b, s, i):
    """Grammar allows a break at o in the span [a, b): no [grammar], [ruling], [ours] or [undecided]
    bar (the side-length floor is not part of the licence)."""
    first, second = v.toks(a, o), v.toks(o, b)
    w1 = [t for t in first if t.upos != "PUNCT"]; w2 = [t for t in second if t.upos != "PUNCT"]
    if not w1 or not w2:
        return False
    h, by, kids, span = _unit_head(s, i)
    t = by[h]
    rel = (t.deprel or "").split(":")[0]
    gov = by.get(int(t.head)) if t.head else None
    return grammar_bar(w1, w2, t, rel, gov, by, kids, i, []) is None


AICTP_JOIN = os.environ.get("SEAM_AICTP", "1") == "1"
# atu-nlp-wiki w57 (d) (Stan 2026-12-03 "w57 - d"), narrowed by w59 (a) ("on w59 - 18:5, 18:28 both look
# correct in their longer form"); framework §2 size, atu-method 08b55dd / 1564290. MEASUREMENT behind
# SEAM_W57D until Stan sees which of his marked joins change. Length is a cost on keeping a line whole,
# never a reason to split, and acts at clause seams (S-a) only:
#   - past the strong point (W57D_STRONG words, frame formulas not counted) a clause seam is taken unless a
#     named keep-reason holds it, and a keep-reason holds only up to its word ceiling (W57D_CEIL);
#   - a seam below the clause keeps w37 (5): it still needs a motivation, and past the outer bound it is
#     not forced (w59 (a): "length pressure alone never reaches it");
#   - V1: the keep-reasons are the ratified join-defaults only (a21 purpose / reason, BOFM-R7 folded in:
#     any matrix verb, finite or not); V2: every named counterforce in the score is a keep-reason too.
# With it: BOFM-R7's motion list goes (any governing verb), its cap is the purpose ceiling; the no-count
# rule covers the closed frame list (a lone "behold", w62; speech and performative frames); and a73 is a
# strong default (w66 (1)): a line ending on the frame is penalized A73_PEN, not barred.
W57D = os.environ.get("SEAM_W57D", "0")          # "0" off | "V1" | "V2"
W57D_STRONG = int(os.environ.get("SEAM_W57D_STRONG", "13"))   # w40's strong point, about 13 words
W57D_CEIL = int(os.environ.get("SEAM_W57D_CEIL", "25"))       # a keep-reason's ceiling; 25 = the outer bound
# m122 (Stan 2026-12-03, "m122 - a"; atu-method 738fe0b): the purpose join's own ceiling is 17 - calibrated on Stan's
# 18:32 (17 words, joined) against his pilot splits (18, 20); Mosiah 18:12 and 18:26 split before "that"
W57D_PURPOSE_CEIL = int(os.environ.get("SEAM_W57D_PURPOSE_CEIL", "17"))   # m119 item 2: the purpose join's own
# SEAM_W135 (default off; ledger PURPOSE_INFINITIVAL_VS_FINITE): atu-nlp-wiki w135 (a) and (c), audited cb837f4; Stan
# 2026-12-06: "All are approved". framework FW-KEEP-R7 ("There are two purpose keep-reasons, not one"), FW-KEEP-CEIL,
# FW-SIZE-OUTER ("A trailing purpose infinitive is a complete part, so past the bound the seam before it is open").
#  (a) a same-subject infinitive of purpose (a trailing "to V" / "for to V" with no subject of its own) keeps its line more
#      strongly than a finite purpose clause ("that he might …", "lest …"): its join-default weight is the finite one times
#      W135_RATIO, and so is m122's oral ceiling (17), the length at which the purpose join yields (FW-KEEP-CEIL: a former
#      ceiling is a calibration point of the keep weight). Lehmann-1988 pp.214-215; Givon-2001a p.338; Croft-1995 pp.861-862.
#      The detector is unchanged: the engine's infinitival purpose call is still R7's interim motion-verb test and "for to"
#      (FW-KEEP-GOLD) - W135 changes the weight at the sites it already finds, not which sites it finds.
#  (c) past the outer bound the seam before a trailing purpose infinitive is open: outer_open's w135 hold is lifted - for
#      purpose only, by an interim test (atu-method's rulings on ab8add3 and on the Omni 1:2 conflict; w135_purpose_open):
#      the to-infinitive's head is the verb of the clause it trails, no object stands between them that could control it
#      ("led them … / to perish", 1 Ne 2:11, an object-controlled result), and no noun stands directly before it unless that
#      noun is a preposition's object and the infinitive hangs on the verb (Omni 1:2 "with the sword / to preserve"). The w47
#      [undecided] reading of "noun / to V" stands aside past the bound only where the test opens the seam. A line that loses
#      its seam this way goes to review, its published layout kept (FW-REVIEW).
#      Mormon 4:1's "to battle" is "to" + the noun (w134 (a), w135 (c)): no seam there, the line stays in review.
# W135_RATIO: no ratio ships - the gold pilot sets it (FW-KEEP-R7; atu-method's ruling on ab8add3). It stays 1.0, so the
# infinitival weight and ceiling equal the finite ones (-2, 17) and only the reason is tagged; SEAM_W135_RATIO is for
# measurement only (ab8add3 measured 1.25: -2.5 and 21, which joins Stan's 1 Ne 5:6 and R7's audited 1 Ne 11:34 alike)
W135 = os.environ.get("SEAM_W135", "0") == "1"
W135_RATIO = float(os.environ.get("SEAM_W135_RATIO", "1.0"))
W135_INF_JD = -2 * W135_RATIO                         # the infinitival purpose join-default weight (finite: -2)
W135_INF_JD = int(W135_INF_JD) if W135_INF_JD == int(W135_INF_JD) else W135_INF_JD
W135_INF_CEIL = int(W57D_PURPOSE_CEIL * W135_RATIO)   # the infinitival purpose join's oral ceiling (finite: m122's 17)
W135_LOG = set()          # (verse, band, offset, what): every seam W135 changed - the weight, the ceiling, an opened seam
W135_PAST = False         # split_line sets it while scoring a line past the outer bound (OUTER_ATU's outer_past)
A73_PEN = int(os.environ.get("SEAM_A73_PEN", "4"))
W59_STRICT = os.environ.get("SEAM_W59_STRICT", "0") == "1"   # below the clause, no size pressure at all
W59_OUTER = os.environ.get("SEAM_W59_OUTER", "0") == "1"     # below the clause, no pressure past the outer bound
# BOFM-R7's fold to ANY governing verb waits on its detector: the parse's purpose call is 56% precise on
# the AV gold, R7's motion test 80% (2-evidence/w57d-purpose-call-on-gold, d643946), and Stan's m112 on
# the unreliable call is open. Measured behind SEAM_W57D_R7FOLD; off, R7 keeps its motion test.
W57D_R7FOLD = os.environ.get("SEAM_W57D_R7FOLD", "0") == "1"
W57D_LOG = Counter()
_SPEECH_FRAMES = (("verily", "i", "say", "unto", "you"), ("verily", "verily", "i", "say", "unto", "you"),
                  ("i", "say", "unto", "you"), ("i", "say", "unto", "thee"), ("verily", "i", "say", "unto", "thee"),
                  ("thus", "saith", "the", "lord", "god"), ("thus", "saith", "the", "lord"),
                  ("saith", "the", "lord", "god"), ("saith", "the", "lord"))
_FRAME_LEAD = ("and", "but", "now", "thus")
# a73 future form (atu-method, 2026-12-03): "it shall come to pass" is the same construction as "it came to pass" -
# extraposed it, come to pass, the framed clause - only the tense differs (2 Ne 24:4 "And it shall come to pass /")
FRAME_FUTURE = os.environ.get("SEAM_FRAME_FUTURE", "0") == "1"
# held at flag-off output (both lenses, 2026-12-03): the no-count rule lowers the size pressure and a split elsewhere
# is no longer taken - 2 Ne 10:8 and 24:3 (a three-member series broken unevenly, w48), Mosiah 12:8 (an S-a break
# lost; the engine takes S-a on size where l.80 says by default - Open-Work). Release with the THRESHOLD refit
FRAME_FUTURE_HELD = {("2nephi 10:8", "silent"), ("2nephi 24:3", "silent"), ("mosiah 12:8", "silent")}


def _future_on():
    return FRAME_FUTURE and (CURRENT_VERSE, CURRENT_BAND) not in FRAME_FUTURE_HELD


_FRAME_PAST = re.compile(r"^\W*(?:(?:and|but|now|thus)[\s,]+)*it\s+came\s+to\s+pass\W*$", re.I)
_FRAME_ALL = re.compile(r"^\W*(?:(?:and|but|now|thus)[\s,]+)*it\s+(?:came|shall\s+come|will\s+come)\s+to\s+pass\W*$", re.I)


class _FrameRe:
    """The frame-line pattern; the future form only where SEAM_FRAME_FUTURE applies to this verse and band."""
    def match(self, line):
        return (_FRAME_ALL if _future_on() else _FRAME_PAST).match(line)


_FRAME = _FrameRe()


def _frames_nothing(v, a, o):
    """v2: the future form whose sentence ends right after "pass" frames nothing - a referential "it" ("…, it shall
    come to pass.", Hel 10:10)."""
    toks = [x for x in v.toks(a, o) if x.upos != "PUNCT"]
    p = next((x for x in reversed(toks) if (x.form or "").lower() == "pass"), None)
    if p is None:
        return False
    s = next((sn for sn in v.sents if any(x is p for x in sn)), None)
    return s is not None and not any(x.upos != "PUNCT" and str(x.id).isdigit() and int(x.id) > int(p.id) for x in s)


def frame_len(ws):
    """Words of the a73 frame at the start of ws (lower-case words, no punctuation): 4 for "it came to pass",
    5 for the future "it shall / will come to pass" (SEAM_FRAME_FUTURE), else 0."""
    if ws[:4] == ["it", "came", "to", "pass"]:
        return 4
    if _future_on() and len(ws) >= 5 and ws[0] == "it" and ws[1] in ("shall", "will") and ws[2:5] == ["come", "to", "pass"]:
        return 5
    return 0


def frame_tail(ws):
    """Do the words end with the a73 frame?"""
    # v2: a referential "it" after a complementizer is no frame ("I know that it shall come to pass;", 2 Ne 26:10)
    return ws[-4:] == ["it", "came", "to", "pass"] or (_future_on() and len(ws) >= 5 and ws[-5] == "it"
                                                      and ws[-4] in ("shall", "will") and ws[-3:] == ["come", "to", "pass"]
                                                      and not (len(ws) >= 6 and ws[-6] == "that"))


# SEAM_W102 (atu-nlp-wiki w102, audited c69536e; framework l.161 / l.160: "Past the outer bound (Marschall L2, 35 syllables
# …)"): the bound is counted in SYLLABLES, the frame-marker words ("And it came to pass") not counted; a line of exactly 35
# is within it. Past it the forced split takes the seam the weights score highest (rank only breaks ties) - the rank-first
# key below the bound is untouched. Syllables: the CMU Pronouncing Dictionary (package `pronouncing`, installed with Stan's
# OK 2026-12-04), the LOWER count where it gives two ("trials" 1 / 2: the generous reading for the bound); words it lacks
# (names, archaic forms: Zarahemla, wherewith, hath-forms) by the stated fallback, a vowel-group count with silent -e and
# -ed / -es adjustments. W102_FALLBACK logs every fallback word
W102 = os.environ.get("SEAM_W102", "0") == "1"
W102_SYL = int(os.environ.get("SEAM_W102_SYL", "35"))
W102_FALLBACK = Counter()
W102_MULTI = {}           # words the CMU lists with more than one syllable count (first-listed taken)
W102_REVIEW_BROAD = set()  # diagnostic: verses the verse-wide key would hold
W102_REVIEW = set()       # w102 (2): verses past the bound in an "it came to pass" sentence, kept for review (not force-split)
# SEAM_OUTER_ATU (default off; the fold re-gate's held verses Mormon 3:4 and Alma 52:19, 2-evidence/fold-regate-held-traces-
# 2026-12-05.md): FW-SIZE-OUTER as w103 (d) / w134 (a) amended it - past the bound the line splits "only at a licensed, guarded
# seam where both parts predicate and close, each a complete ATU"; "where no such seam exists, the line stays long and goes to
# review with its published layout kept (m41)". The engine's forced split took ANY licensed seam past the bound: a cut inside a
# subject series (Alma 52:19 "…, Moroni and Teancum / and many of the chief captains held") and, with none left, a long line
# published without review (Mormon 3:4, 27 words / 38 syllables). Past the bound means past the engine's forced length (the
# 25-word proxy) AND past the canon's 35 syllables (the frame-marker not counted): a line between the two keeps the proxy's
# forced split, as W102 (B) does (Stan's Mosiah 18:9 line holds so). A trailing to-infinitive adjunct is not open until w135
# rules whether a trailing infinitive of purpose is a complete part (FW-SIZE-OUTER: Omni 1:2, Mormon 4:1 wait on w135)
OUTER_ATU = os.environ.get("SEAM_OUTER_ATU", "0") == "1"
OUTER_REVIEW = set()      # (verse, band): a line past the bound with no complete-ATU seam - review, published layout kept
OUTER_SHUT = set()        # (verse, band, offset): a licensed seam past the bound that is not open (diagnostic)
OUTER_WHY = {}            # (verse, band, offset) -> why outer_open shut it: the first failing test (diagnostic)


def w135_purpose_open(x, by, kids, v=None):
    """SEAM_W135 (c), the interim purpose test, as atu-method recalibrated it on the Omni 1:2 conflict (the test yields:
    FW-SIZE-OUTER names Omni 1:2's split): None when the trailing to-infinitive x reads as the purpose of the clause it trails,
    else why not.
      (i) its head is the verb of the clause it TRAILS (a verb before it), not the matrix root ("preserve" advcl of "fought",
          which is itself ccomp of "know", Omni 1:2);
      (ii) no object of that verb stands between them that could control it ("led them … / to perish", 1 Ne 2:11: an
          object-controlled result);
      (iii) no noun stands directly before it, punctuation passed over - UNLESS both: that noun is a preposition's object (obl
          with its own case word, "with the sword", Omni 1:2) AND the parse hangs the infinitive on the verb (advcl), not on
          the noun (acl: "with a determination / to conquer our enemies", Alma 58:12, fails (i) and stays w47's)."""
    k = int(x.id)
    g = int(x.head) if x.head and str(x.head).isdigit() else 0
    gov = by.get(g)
    if gov is None or gov.upos != "VERB":
        return "(i) its head is no verb"
    first = min(j for j in _sub_ids(k, kids) if by.get(j) is not None and by[j].upos != "PUNCT")
    if g > first:
        return f"(i) its head '{gov.form}' does not stand before it (no clause it trails)"
    if any(g < c < first and (by[c].deprel or "").split(":")[0] in ("obj", "iobj") for c in kids.get(g, [])):
        return f"(ii) an object of '{gov.form}' stands between them"
    j = first - 1
    while j in by and by[j].upos == "PUNCT":
        j -= 1
    if j in by and by[j].upos in ("NOUN", "PROPN"):
        pobj_ = (by[j].deprel or "").split(":")[0] == "obl" and any((by[c].deprel or "") == "case" for c in kids.get(j, []))
        if not (pobj_ and (x.deprel or "").split(":")[0] == "advcl"):
            return f"(iii) a noun directly before it ('{by[j].form}')"
    return None


def outer_open(v, a, o, b, s, i):
    """SEAM_OUTER_ATU: past the outer bound, is the seam at offset o open - does each part predicate AND close, a complete
    ATU (FW-SIZE-OUTER as w103 (d) / w134 (a) amended it)? A part's TOPS are its words whose head stands outside it (or is
    the root); the a73 frame-marker's verb, a coordinator, a discourse word and punctuation are not counted. Each part must
    hold a predicate among its tops - a verb, a main-verb auxiliary, a head with its own copula, or a verbless clause's
    nominal head with its own subject - and EVERY top must be
    a clause the part closes:
      (1) no top that predicates nothing hung on a word across the seam - a trailing adjunct
          phrase ("great / in the sight of God", 2 Ne 3:24; "the poor / and the needy", Mormon 8:37: FW-KEEP-SCOPE w130,
          w122 (a)), a member of a noun pair or series cut from its sisters ("the Father, and of the Son, / and of the Holy
          Ghost", 2 Ne 31:21), a single remnant of a gapped clause, a fronted frame phrase cut from its clause ("in that day
          that he shall suffer death / the sun shall be darkened", Helaman 14:20: w98, w101), a subject cut from its verb;
      (2) a predicate top hung across the seam only by a clause relation - a conjunct, a parataxis, an
          adverbial clause, a content clause, a clause on a noun; never as a nominal ("unto the bringing to pass", an -ing
          as a prepositional object) and never a complement its verb requires (xcomp, a clausal subject: FW-BAR-COMP);
      (3) the first part holds no clause that depends on the second: a fronted adverbial clause is a frame and never leaves
          its main clause ("if we do not improve our time … / then cometh the night", Alma 34:33; 1 Ne 15:11: w101 (a));
          a fronted parataxis is a clause of its own and may stand;
      (4) a verb conjunct in the second part without a subject of its own (w83 / SEAM_CONJ_CLAUSE's clause conjunct, read
          by sp.clause_conjunct; a gapped conjoin with a second remnant is FW-TEST-FWD's closed elliptical clause) is a
          member of a predicate pair or series: a BARE member - nothing of its own but a coordinator, auxiliary, copula,
          subordinator or adverb - does not close apart from its sister (m37 (c) / m39, a bare coordinated word): "whom
          they saw / and heard" (Mormon 3:21), "to mourn / and to fast" (Helaman 9:10). A member whose subject is a relative
          pronoun is a member of a relative series on a noun, inside that noun's phrase, and is not cut from its sisters
          ("nothing is cut inside a constituent"): "of those that have been, and who are, / and who shall be, even until the
          resurrection of Christ" (Mosiah 15:21). Nor is a seam open that FW-WT-PAIR keeps closed - a real pair of two
          members each within its word bound, m107 not acting (pair_site, the engine's own reading): "than he that only
          believeth, / or only hath cause to believe" (Alma 32:19, w131's must-join). Any other member with its own
          complement or adjunct closes, and the weights choose among the open seams ("and shall be brought and be
          arraigned before the bar …", Alma 11:44).
    A second part whose top predicates are all to-infinitives with no subject is not open while w135 asks whether a
    trailing infinitive of purpose is a complete part (an advcl infinitive; a coordinated one is a member).
    A top hung on a word outside the line (an earlier line's phrase the input layout already set apart: Alma 40:2's "until
    after the coming of Christ" after its dashed aside) is the line's own state, not the seam's doing: it is not judged here,
    and it is no predicate of its part."""
    trees = {}
    for s_ in v.sents:
        by_, kids_, _sp = sp._tree(s_)
        for y in s_:
            trees[id(y)] = (by_, kids_)
    pos = {id(x): n for n, x in enumerate(v.toks(a, b))}
    n_left = len(v.toks(a, o))

    def side(x):
        # 0: first part, 1: second part, None: outside the line (or the root)
        n = pos.get(id(x))
        return None if n is None else (0 if n < n_left else 1)

    def bare(k, by_, kids_):
        # (4): a relative-series member, or nothing of the member's own but function words
        ks = kids_.get(k, [])
        if any((by_[c].deprel or "").startswith("nsubj") and (by_[c].form or "").lower() in sp.REL_PRON for c in ks):
            return True
        return not any((by_[c].deprel or "").split(":")[0] not in ("cc", "aux", "cop", "mark", "punct", "discourse", "advmod")
                       for c in ks)

    def part(toks, which):
        """(predicate tops, why-not or None) for one part."""
        ids = {id(x) for x in toks}
        preds = []
        for x in toks:
            if x.upos == "PUNCT" or id(x) not in trees:
                continue
            by_, kids_ = trees[id(x)]
            r_ = (x.deprel or "").split(":")[0]
            k_ = int(x.id) if str(x.id).isdigit() else None
            if k_ is None:
                continue
            hd = by_.get(int(x.head)) if x.head and str(x.head).isdigit() and int(x.head) != k_ else None
            # a verbless clause predicates too: a nominal head with a subject of its own ("for wo unto them that fight
            # against God", 2 Ne 25:14, as repair_wo_clause shapes it - atu-method's CONJ_CLAUSE (6), SEAM_WO_CLAUSE)
            pred = x.upos == "VERB" or (x.upos == "AUX" and r_ not in ("aux", "cop")) or any(
                (by_[c].deprel or "").split(":")[0] == "cop" for c in kids_.get(k_, [])) or (
                x.upos in ("NOUN", "PROPN", "PRON") and r_ not in ("nsubj", "obj", "iobj", "obl", "nmod", "appos", "conj")
                and any((by_[c].deprel or "").startswith("nsubj") for c in kids_.get(k_, [])))
            if pred and _frame_verb(x, by_, kids_):
                continue                # the a73 frame-marker predicates nothing of its own (FW-SIZE-FRAMECOUNT)
            if r_ == "orphan":
                pred = False            # a remnant of a gapped clause, not a clause head ("to be of the devil", Moroni 7:14)
            gap2 = False
            if not pred and r_ == "conj" and hd is not None and hd.upos in ("VERB", "AUX") and any(
                    (by_[c].deprel or "").split(":")[0] in _GAP_TWO for c in kids_.get(k_, [])):
                pred = gap2 = True      # a gapped conjoin with a second remnant: closed by ellipsis restoration (FW-TEST-FWD)
            # the clause a frame-marker frames is the top of its part ("And it came to pass that I beheld …", 1 Ne 11:25)
            top = hd is None or id(hd) not in ids or (pred and _frame_verb(hd, by_, kids_))
            if not top:
                continue
            if r_ in ("punct", "cc", "discourse"):
                continue
            hside = side(hd) if hd is not None else None
            if hd is not None and hside is None and not _frame_verb(hd, by_, kids_):
                if pred:
                    preds.append((x, by_, kids_))   # a clause of the line, hung outside it ("and do …" on "to work")
                continue
            if not pred:
                return preds, f"(1) a top that predicates nothing: '{x.form}' {x.deprel}"
            if r_ not in ("root", "conj", "parataxis", "advcl", "ccomp", "acl", "list") and not (hd is not None and _frame_verb(hd, by_, kids_)):
                return preds, f"(2) a predicate hung as {x.deprel}: '{x.form}'"
            if which == 0 and hside == 1 and r_ != "parataxis":
                return preds, f"(3) the first part's '{x.form}' ({x.deprel}) depends on the second"
            if which == 1 and hside == 0 and r_ == "conj" and not gap2 and not sp.clause_conjunct(k_, by_, kids_) \
                    and bare(k_, by_, kids_):
                return preds, f"(4) a bare or relative-series member cut from its sister: '{hd.form}' / '{x.form}'"
            preds.append((x, by_, kids_))
        return preds, (None if preds else "no predicate")
    left, why_l = part(v.toks(a, o), 0)
    right, why_r = part(v.toks(o, b), 1)
    if why_l or why_r:
        OUTER_WHY[(CURRENT_VERSE, CURRENT_BAND, o)] = why_l or why_r
        return False
    by_s, kids_s, span_s = sp._tree(s)
    if PAIR_N and pair_site(by_s, kids_s, span_s, i):
        OUTER_WHY[(CURRENT_VERSE, CURRENT_BAND, o)] = "(4) a pair FW-WT-PAIR keeps on one line"
        return False

    def infinitive(x, by_, kids_):
        # a trailing infinitive ADJUNCT (advcl: purpose) - not a coordinated infinitive member ("and to stand as witnesses",
        # Mosiah 18:9, conj) nor a complement (xcomp, barred anyway)
        ks = kids_.get(int(x.id), [])
        return (x.deprel or "").split(":")[0] == "advcl" and any((by_[k].form or "").lower() == "to" and (by_[k].deprel or "").split(":")[0] == "mark" for k in ks)             and not any((by_[k].deprel or "").split(":")[0] in ("nsubj", "expl") for k in ks)
    if all(infinitive(*r) for r in right):
        if W135:
            # SEAM_W135 (c): a trailing PURPOSE infinitive is a complete part - the seam before it is open past the bound,
            # by the interim purpose test (w135_purpose_open); any other trailing infinitive keeps the hold
            why_ = next((w for w in (w135_purpose_open(x, by_, kids_, v) for x, by_, kids_ in right) if w), None)
            if why_ is None:
                W135_LOG.add((CURRENT_VERSE, CURRENT_BAND, o, "opened past the bound"))
                return True
            W135_LOG.add((CURRENT_VERSE, CURRENT_BAND, o, f"kept shut {why_.split(' ')[0]}", why_))
            OUTER_WHY[(CURRENT_VERSE, CURRENT_BAND, o)] = f"w135 (c) interim purpose test: {why_}"
            return False
        OUTER_WHY[(CURRENT_VERSE, CURRENT_BAND, o)] = "w135: a trailing infinitive of purpose"
        return False
    return True


def _frame_verb(x, by_, kids_):
    """SEAM_OUTER_ATU: x is the a73 frame-marker's verb - "(it) came / shall come (to pass)", the verb with an expletive "it"
    and a "to pass" complement, or that "pass" - which frames the clause after it and predicates nothing of its own, so a part
    holding only the frame and a fronted frame phrase does not predicate ("a frame never leaves its main clause",
    FW-SIZE-OUTER; Alma 1:2's D3_INSIDE must-join)."""
    def is_frame(k):
        ks = kids_.get(k, [])
        return any((by_[c].deprel or "") == "expl" and (by_[c].form or "").lower() == "it" for c in ks)             and any((by_[c].deprel or "").split(":")[0] == "xcomp" and (by_[c].lemma or "").lower() == "pass" for c in ks)
    k_ = int(x.id)
    if is_frame(k_):
        return True
    return (x.lemma or "").lower() == "pass" and (x.deprel or "").split(":")[0] == "xcomp" and x.head         and int(x.head) in by_ and is_frame(int(x.head))


# SEAM_GAP_FLOOR (default off; the fold re-gate's held verses 4 Ne 1:14 and 1 Ne 19:24): FW-TEST-FWD's gapping floor (m37 (b))
# as a closure bar (FW-BAR-CLOSURE: "gapping restoration" is a closure test that bars). A conjunct that is a single remnant
# of a gapped clause "is a coordinated phrase, not a closed clause" (1 Ne 4:21 "and also the sword girded about my loins"), so
# no line opens on it: the parse audit's corrected trees hang such a remnant as a non-clausal conj (i) directly on the verb
# whose clause it continues (UD's promotion of the remnant: 4 Ne 1:14 "the seventy and first year passed away, / and also the
# seventy and second year", year conj>passed), or (ii) on an argument of a predicate that stands between them (1 Ne 19:24
# "that ye may have hope / as well as your brethren from whom ye have been broken off", brethren conj>ye, with "have"
# between). A conjunct with an orphan dependent has two remnants and is FW-TEST-FWD's closed elliptical clause (SEAM_ORPHAN_GAP's).
# The exception stays: the remnant AND its parallel member each carry a clause of their own (Mosiah 18:2); a remnant heavy only
# because a clause trails off it still joins (1 Ne 15:14)
# SEAM_PARA_FRAME (default off; the fold re-gate's held 1 Ne 19:24): the speech-frame bar's parataxis branch (grammar_bar)
# reads any parataxis under a speech / perception / knowing verb as what the verb says. The parse audit relabels asyndetic
# clause conjuncts conj -> parataxis (PARSE_ASYNDETIC_CLAUSE_CONJ), so a clause set beside a frame verb whose object slot is
# already filled now reads as its content: 1 Ne 19:24 "Hear ye the words of the prophet, ye who are …, a branch …; / hear ye
# the words of the prophet, …" (hear parataxis>Hear, the first verb's object 'words' before it) was barred, and with it every
# seam of a 40-word line. FW-BAR-COMP bars a cut between a verb and "a complement it requires": a verb whose object (a noun)
# stands before the parataxis has its complement, as said_slot_filled reads a ccomp-less frame (1 Ne 7:16)
PARA_FRAME = os.environ.get("SEAM_PARA_FRAME", "0") == "1"
PARA_FRAME_LOG = set()     # (verse, frame verb, parataxis verb)


def para_slot_filled(gov, t, by, kids):
    """SEAM_PARA_FRAME: the frame verb gov has its complement - a nominal object, or a content clause (ccomp) - standing
    between it and the parataxis t ("ye also know that an angel hath spoken unto you; / wherefore can ye doubt?", 1 Ne 4:3)."""
    g_ = int(gov.id)
    return any(((by[k].deprel or "").split(":")[0] == "obj" and by[k].upos in ("NOUN", "PROPN")
                or (by[k].deprel or "").split(":")[0] == "ccomp") and g_ < k < int(t.id) for k in kids.get(g_, []))


GAP_FLOOR = os.environ.get("SEAM_GAP_FLOOR", "0") == "1"
GAP_FLOOR_LOG = set()     # (verse, conjunct form, kind)
_GAP_TWO = ("cop", "nsubj", "csubj", "expl", "aux", "orphan", "advcl", "obl", "obj", "iobj", "xcomp", "ccomp")


def gap_single_remnant(h, by, kids, on=None):
    """SEAM_GAP_FLOOR: 'i' / 'ii' when token h is a conjunct that is a single remnant of a gapped clause (see above), else None.
    on: the ids (id()) of the tokens on the line the seam opens - FW-TEST-FWD's floor reads the line: "at least two remnants
    of the gapped clause stay on it". A second remnant the layout has put on a later line leaves this line a single remnant
    (the gate of 2026-12-06, ledger GATE_20261206_ENGINE_MISREADS class (vi): Mosiah 10:13 "after they had crossed the sea,
    / and all this / because that Nephi was more faithful": the because-clause, the orphan of "this", on the next line)."""
    t = by.get(h)
    rel_ = lambda k: (by[k].deprel or "").split(":")[0]
    if t is None or rel_(h) != "conj" or not t.head or int(t.head) not in by or t.upos in ("VERB", "AUX"):
        return None
    # a clause of its own (copula, subject, auxiliary), or a second remnant: UD's orphan, or a dependent only a predicate takes
    # hung on the remnant (an adverbial clause or adjunct, an object, a clausal complement: "and this / because they would not
    # hearken", Mosiah 16:2; "yea, how quick to do iniquity", Alma 46:8) - FW-TEST-FWD's closed elliptical clause
    if any(rel_(c) in _GAP_TWO and (on is None or id(by[c]) in on) for c in kids.get(h, [])):
        return None
    gv = by[int(t.head)]
    g_ = int(gv.id)
    if gv.upos in ("VERB", "AUX") and g_ < h:
        kind, par = "i", [c for c in kids.get(g_, []) if rel_(c) in ("nsubj", "obj", "iobj", "obl") and c < h]
    elif rel_(g_) in ("nsubj", "obj", "iobj") and gv.head and int(gv.head) in by and g_ < int(gv.head) < h \
            and by[int(gv.head)].upos in ("VERB", "AUX"):
        kind, par = "ii", [g_]
    else:
        return None

    def clause_of_own(k):
        return any(rel_(c) in ("acl", "parataxis") for c in kids.get(k, []))
    if clause_of_own(h) and any(clause_of_own(k) for k in par):
        return None                     # two parallel heavy members (Mosiah 18:2)
    return kind


_SYL_CACHE = {}


def _syl_fallback(w):
    w = re.sub(r"[^a-z]", "", w.lower())
    if not w:
        return 0
    n = len(re.findall(r"[aeiouy]+", w))
    if w.endswith("e") and not w.endswith(("le", "ee", "ye")) and n > 1:
        n -= 1                                     # silent final e ("wherefore")
    if w.endswith("ed") and not w.endswith(("ted", "ded")) and n > 1:
        n -= 1                                     # -ed after a non-t/d ("called")
    if re.match(r"(where|there|here)[a-z]", w):
        n -= 1                                     # the silent e of where- / there- / here- compounds: where-with, there-fore
    if re.search(r"[aeiouy](eth|est)$", w):
        n += 1                                     # a vowel + -eth / -est is its own syllable: cri-eth, go-eth, see-eth, pray-eth
    elif w.endswith("es") and not re.search(r"(s|x|z|ch|sh|ce|ge)es$", w) and n > 1:
        n -= 1
    return max(n, 1)


def syllables(word):
    """SEAM_W102: syllables of one word - the CMU dictionary's lower count, else the stated fallback."""
    w = re.sub(r"[^A-Za-z']", "", word).lower().strip("'")
    if not w:
        return 0
    if w in _SYL_CACHE:
        return _SYL_CACHE[w]
    import pronouncing
    ph = pronouncing.phones_for_word(w)
    if ph:
        # the CMU's FIRST-listed pronunciation (atu-method's lens 2026-12-04: the lowest count was generous to the bound, and
        # over-merge is the red line); words where the choice moves a line across the bound are reported (W102_MULTI)
        n = pronouncing.syllable_count(ph[0])
        alt = {pronouncing.syllable_count(x) for x in ph}
        if len(alt) > 1:
            W102_MULTI[w] = sorted(alt)
    else:
        n = _syl_fallback(w); W102_FALLBACK[w] += 1
    _SYL_CACHE[w] = n
    return n


def line_syllables(words):
    """SEAM_W102: a line's syllables, its "And it came to pass" frame not counted (m103 / a73)."""
    words = [w for w in words if re.sub(r"[^A-Za-z]", "", w)]
    k = frame_words(words)
    return sum(syllables(w) for x in words[k:] for w in re.split(r"[-–—]+", x) if w)


def frame_words(words):
    """a73: how many of these words (no punctuation) are the "And it came to pass" frame at their start."""
    k = 0
    while k < len(words) and words[k].lower() in _FRAME_LEAD:
        k += 1
    m = frame_len([w.lower() for w in words[k:k + 5]])
    if m:
        return k + m
    return 0


def frame_words_tok(toks):
    """w57 (d)'s closed frame list, counted at a line's start: a73's frame; a lone "behold" (one followed
    by punctuation, w62); a speech or performative frame (_SPEECH_FRAMES). Leading and / but / now / for /
    yea / o count with the frame they open. Returns the number of words not to count."""
    ws = [(x.form or "").lower() for x in toks]
    punct = [x.upos == "PUNCT" for x in toks]
    n, k, words = 0, 0, 0
    while True:
        while k < len(ws) and punct[k]:
            k += 1
        j, lead = k, 0
        while j < len(ws) and (ws[j] in ("and", "but", "now", "for", "yea", "o") or punct[j]):
            lead += not punct[j]; j += 1
        m = frame_len([w for w, p in zip(ws[j:j + 5], punct[j:j + 5]) if not p])
        if m:
            n += lead + m; k = j + m; continue
        if j < len(ws) and ws[j] == "behold" and j + 1 < len(ws) and punct[j + 1]:
            n += lead + 1; k = j + 1; continue
        f = next((f for f in _SPEECH_FRAMES if tuple(w for w, p in zip(ws[j:j + 12], punct[j:j + 12]) if not p)[:len(f)] == f), None)
        if f:
            m, c = j, 0
            while c < len(f):
                c += not punct[m]; m += 1
            n += lead + len(f); k = m; continue
        return n


def aictp_join(lines):
    """a73 (Stan 2026-12-03: "the AICTP breaks are wrong; they're breaking something that is
    intrinsically a temporal framer; they should get special consideration and not be part of the word
    count; this IS a grammar thing"; reverses a55): a published line that is the frame alone joins the
    line it frames. a51's other half - a frame opening a new sentence starts a line - stands."""
    out = []
    for n, ln in enumerate(lines):
        if out and _FRAME.match(out[-1]) and not _FRAME.match(ln):
            out[-1] = out[-1] + " " + ln
        else:
            out.append(ln)
    return out


def w57d_keeps(why):
    """The named keep-reasons a seam's reasons carry (w57 (d)). V1: the ratified join-defaults only (a21,
    with BOFM-R7 folded in) and a73's frame default. V2: also every named counterforce (a negative weight)."""
    ks = [w for w in why if w.startswith("join-default:") or w == "W57D_KEEP"]
    # w77 (b), as atu-method ruled (2026-12-03): R7's hold is a join default, not a long-line keep-reason, until R7 or
    # C5 passes w74 (b)'s 0.90 per opener. SHIP CONDITION: W57D cannot ship until then, or Stan's 18:32 splits.
    ks = [w for w in ks if "[R7:" not in w or R7_PASSED_W74]
    if W57D == "V2":
        ks += [w for w in why if re.search(r"\(-\d", w) and not w.startswith("join-default:")]
    return ks


def w57d_decide(sc, p, why, tys, n, band):
    """'take' | 'skip' | 'score' for the best seam of a line of n counted words (w57 (d), w59 (a))."""
    clause = "S-a" in tys
    if not clause and W59_STRICT:
        # the strict reading of w59 (a), measured: below the clause size adds nothing at all - the seam's
        # own motivations must reach the threshold
        return "take" if (sc >= THRESHOLD and not any(w.startswith("join-default:") for w in why)) else "skip"
    if not clause:
        # w59 (a): below the clause, w37 (5) stands - a motivation is needed and length never forces it
        if p is None:
            last = 0 if W59_OUTER else BANDS[band][-1][1]
            if sc + last < THRESHOLD:
                W57D_LOG["phrase seam not forced past the outer bound"] += 1
                return "skip"
            return "take"
        return "score"
    if n <= W57D_STRONG:
        return "score"
    keeps = w57d_keeps(why)
    if not keeps:
        return "take"
    # m119 item 2: the purpose keep-reason (a join-default) has its own ceiling, calibrated on Stan's lines
    ceil = W57D_PURPOSE_CEIL if all(k.startswith("join-default:") for k in keeps) else W57D_CEIL
    if n > ceil or p is None:
        W57D_LOG["keep-reason past its ceiling"] += 1
        return "take"
    W57D_LOG["held by a keep-reason"] += 1
    return "score"           # held: the ordinary decision (a join-default's positive signs; the threshold)


def _line_words(v, a, b):
    """Counted words of the line [a, b), as split_line counts them (the frame not counted)."""
    w = [x.form for x in v.toks(a, b) if x.upos != "PUNCT"]
    n = len(" ".join(w).split())
    if W57D != "0":
        n -= frame_words_tok(v.toks(a, b))
    elif AICTP_JOIN:
        n -= frame_words(w)
    return n


def _opens_purpose(v, o, b):
    """The line after offset o opens on a purpose subordinator: that / lest / in order that / so that / for to / to."""
    w = [(x.form or "").lower() for x in v.toks(o, b) if x.upos != "PUNCT"][:3]
    if w and w[0] in ("and", "or", "but", "yea"):
        w = w[1:]
    return bool(w) and (w[0] in ("that", "lest", "to") or w[:2] in (["for", "to"], ["so", "that"], ["in", "order"]))


def split_line(v, a, b, band, depth=0, skip=frozenset()):
    """[(start, end, strength-of-the-break-before or None)] for the line span [a, b)."""
    span_words = [x.form for x in v.toks(a, b) if x.upos != "PUNCT"]
    text_words = len(" ".join(span_words).split())
    if W57D != "0":
        text_words -= frame_words_tok(v.toks(a, b))  # w57 (d): the closed frame list is not counted
    elif AICTP_JOIN:
        text_words -= frame_words(span_words)        # a73: the frame is not part of the word count
    p = pressure(band, text_words)
    # SEAM_SYLLABLE_BOUND (atu-method's OUTER_BOUND_WORD_PROXY; FW-SIZE-OUTER: "35 syllables; about 25 English words is our
    # proxy"): the bound is the canon's 35 syllables (the frame-marker not counted; exactly 35 is within it, w102 (4)), so a
    # line past the 25-word proxy but within 35 syllables keeps the top pressure and is never FORCED to split - the interim
    # departure from w59 (a) below (W102 (B), OUTER_ATU's proxy band) is retired under the switch. Ordinary scoring may still
    # split such a line (w37 (5)); past 35 syllables p stays None (forced; OUTER_ATU's complete-ATU rule)
    # Within the bound means 35 syllables or fewer ONLY (atu-method 2026-12-06), read through within_bound - the one test
    # frame-batch, w135-w142 and w148-trail each carried a copy of: no word count triggers the forced split either way - a
    # 24-word line of 43 syllables is past the bound (3 Ne 2:18), a 26-word line of 35 within it (Mosiah 18:10)
    if SYLLABLE_BOUND:
        if not within_bound(span_words):
            p = None
        elif p is None:
            p = BANDS[band][-1][1]
    # SEAM_W102: past the bound only above 35 syllables; a line within it keeps the top pressure, never a forced split
    w102_review = False
    w102_past = False
    if W102:
        syl_ = line_syllables(span_words)
        if syl_ > W102_SYL:
            # w102 (2) (framework l.161): past the bound, a line holding an "it came to pass" + circumstance frame is not
            # force-split - review, its layout kept until Stan rules w103. The key is the LINE that holds the formula's end
            # (or begins right after it), wherever the formula falls in the verse (AT-4: Ether 9:1 "Therefore, behold, it came
            # to pass that …"); the engine keeps its present behaviour there and only flags the verse - publish_edition
            # holds it (review-held.txt). W102_REVIEW_BROAD counts verses with the formula anywhere
            J = " ".join(v.lines)
            fes = [len(al(J[:m.end()])) for m in re.finditer(r"\bit\s+(?:came|cometh|shall\s+come|will\s+come)\s+to\s+pass\b(?:\s+that\b)?", J, re.I)]
            if fes:
                W102_REVIEW_BROAD.add((CURRENT_VERSE, CURRENT_BAND))
            if any(a <= fe < b for fe in fes):
                W102_REVIEW.add((CURRENT_VERSE, CURRENT_BAND))
                w102_review = True
            else:
                p = None
                w102_past = True
        # (B) a line WITHIN 35 syllables keeps the word proxy's behaviour, its forced split included - an interim departure
        # from w59 (a) (atu-method 2026-12-04), retired when the in-bound classes ship (A21_JD_ON_CORRELATIVE,
        # CLAUSE_FRAME_TYPED_SD, A21_EXCEPTIONS_NOT_BUILT, the M119 "for I know" gap, CONJ_CLAUSE, G4's own-content aside):
        # the lenses found those joins only because the proxy had been hiding them
    # SEAM_OUTER_ATU: the canon's bound is 35 syllables (FW-SIZE-OUTER; the frame-marker not counted); a line past the 25-word
    # proxy but within 35 syllables keeps the proxy's forced split (the interim W102 (B) departure - Stan's Mosiah 18:9 line,
    # 26 words / 31 syllables, splits "…ye may be in, / even until death" only so)
    outer_past = OUTER_ATU and p is None and line_syllables(span_words) > W102_SYL
    # SEAM_W156 (w156 (b)): a line within the bound (35 syllables) that holds a degree correlative - its degree word and a
    # seam inside the pair both in the line - is not force-split by the 25-word proxy: it keeps the top pressure, so the
    # pair's join weight holds and the line's other seams are still weighed (Hel 6:17, 29 words / 33 syllables)
    # (redundant once SEAM_SYLLABLE_BOUND is on: within_bound already gives every line within 35 syllables the top pressure
    # above; kept, as the integration batch was told, so SEAM_W156 stands alone)
    if W156 and p is None and depth <= 12 and line_syllables(span_words) <= W102_SYL:
        for o_, _t, s_, i_ in v.cands:
            if not (a < o_ < b):
                continue
            by_, kids_, _sp_ = sp._tree(s_)
            st_ = w156_straddle(i_, by_, kids_)
            if st_ and a <= v.off.get(id(by_[st_[0]]), -1) < o_:
                p = BANDS[band][-1][1]
                W156_FREED.add((CURRENT_VERSE, CURRENT_BAND))
                break
    sa_under = SA_ON("under") and p == 0          # m87: under the span only clause seams are tried
    if (p == 0 and not sa_under) or depth > 12:
        return [(a, b, None)]
    best = None
    entries = []
    global W135_PAST
    W135_PAST = outer_past    # SEAM_W135 (c): grammar_bar's w47 reading past the bound reads it; reset after the loop
    for o, tys, s, i in v.cands:
        if not (a < o < b) or o in skip or o in FORBID:
            continue
        if sa_under and "S-a" not in tys:
            continue
        frame_end = False
        if AICTP_JOIN:
            left_w = [x.form.lower() for x in v.toks(a, o) if x.upos != "PUNCT"]
            if left_w and left_w[-1] == "that":
                left_w = left_w[:-1]     # "And it came to pass that / before the dawn" (Alma 56:39) too
            if frame_tail(left_w) and not (left_w[-4] in ("shall", "will") and _frames_nothing(v, a, o)):
                if W57D == "0":
                    continue    # a73 [grammar]: the frame is never cut from the clause it frames
                frame_end = True    # w66 (1): a strong default - heavily penalized, not barred
        # (atu-method m98, 2026-12-02: a resumption break taken without its opening is tested like
        # any seam - licensed, guarded, scored; the blanket refusal that stood here is dropped)
        sc, rank, why = score(v, a, o, b, tys, s, i)
        if sc is None:
            continue
        # SEAM_OUTER_ATU (FW-SIZE-OUTER, w134 (a)): past the bound only a seam where both parts predicate and close is open
        if outer_past and not outer_open(v, a, o, b, s, i):
            OUTER_SHUT.add((CURRENT_VERSE, CURRENT_BAND, o))
            continue
        if frame_end:
            sc -= A73_PEN; why = why + [f"[default a73, w66 (1)] the line ends on the frame (-{A73_PEN})", "W57D_KEEP"]
        n1 = len([x for x in v.toks(a, o) if x.upos != "PUNCT"]); n2 = len([x for x in v.toks(o, b) if x.upos != "PUNCT"])
        # rank first (a clause end before a phrase end: ours, after Levelt-1989 pp.304-305's qualitative
        # order, which has no numeric rank - w75), then the score, then
        # balance, then the earlier seam: a weak seam is never taken while a clause seam in the same
        # line goes unused (blind reading audit, 2026-12-02)
        key = (rank, sc, -abs(n1 - n2), -o)
        if W102 and w102_past:
            # w102 (l.161): past the bound, "the licensed, guarded seam the weights score highest"; rank only breaks ties
            key = (sc, rank, -abs(n1 - n2), -o)
        if FRAME_JOIN and p is None and not outer_past:
            # SEAM_FRAME_JOIN in the word proxy's band (past 25 words, within 35 syllables - below the canon's bound): the
            # forced split yields from a frame-join seam to any other (a frame never leaves its main clause, FW-SIZE-OUTER)
            key = (0 if FRAME_JD_TAG in why else 1,) + key
        if outer_past:
            # SEAM_OUTER_ATU (FW-SIZE-OUTER, w102 (5)): "a seam a weight leans against yields to a neutral one" - past the bound
            # a ratified join-default no longer holds its seam (p is None), but it still leans against it: an open seam no
            # join-default holds is taken first (2 Ne 27:22: "/ until I shall see fit" before the purpose join "/ that I may
            # preserve the words", M119 R5's must-not)
            # (SEAM_W156: the correlative's join weight leans so too - w102 (5); the tag is present only under the switch)
            key = (0 if any(w.startswith("join-default:") or w.startswith(W156_TAG) for w in why) else 1,) + key
        if REL_END:
            entries.append((key, o, sc, why, s, i, tys))
        elif best is None or key > best[0]:
            best = (key, o, sc, why, s, i, tys)
    W135_PAST = False
    if REL_END and entries:
        # SEAM_REL_END (atu-method, the Ether 1:43 drift hold): a relative clause's end outranks a seam inside that
        # relative - when the line offers a licensed seam right after the relative, a seam inside it drops below
        # every seam of its rank ("the nation which I will raise up unto me / of thy seed" loses to "... of thy
        # seed, / upon all the face of the earth"). Rank still comes first: a clause seam is never passed over
        ends = {(id(e[4]), r) for e in entries for r in _rel_pos(e[4], e[5])[1]}
        inside = lambda e: any((id(e[4]), r) in ends for r in _rel_pos(e[4], e[5])[0])
        plain = max(entries, key=lambda e: e[0])
        best = max(entries, key=lambda e: (e[0][0], -1 if inside(e) else 0) + e[0][1:])
        if best[1] != plain[1]:
            REL_END_LOG.add((CURRENT_VERSE, CURRENT_BAND))
    if best is None:
        if outer_past:
            OUTER_REVIEW.add((CURRENT_VERSE, CURRENT_BAND))   # FW-SIZE-OUTER: no complete-ATU seam - review, layout kept
        return [(a, b, None)]
    (_k, o, sc, why, s, i, tys) = best
    d57 = w57d_decide(sc, p, why, tys, text_words, band) if W57D != "0" else "score"
    if d57 == "skip":
        return split_line(v, a, b, band, depth, skip | {o})
    if d57 == "take":
        why = why + ["w57 (d): no keep-reason holds past the strong point"]
        W57D_LOG["taken"] += 1
    # d57 == "score": the ordinary decision below
    # atu-method m91 rev 2 (proposal, measured behind SEAM_JD_LOW): at a join-default site in a line
    # past the oral span, the threshold is 1
    # framework §2 step 3 (atu-method on 05a652c): at a site a ratified join-default holds, "the join
    # stands unless the positive signs - a shift of vantage, parallelism weighted by register (m47), an
    # author marker - reach the threshold": 2, or 1 inside a line past the calibrated onset (w36/w37).
    # Seam rank, weights and size pressure do not count there. A held join leaves the line's other
    # seams to be tried.
    jd = any(w.startswith("join-default:") for w in why)
    sa_take = "S-a" in tys and not jd and SA_ON("under" if p == 0 else "over") and not (G6 and _g6_not_sa(s, i)) \
        and not any(w.startswith("[w99") for w in why)   # SEAM_W99 (l.80): the clause-final site is w87 (b)'s seam "in place of S-a"
    # SEAM_W156: the S-a default does not take a seam inside a degree correlative - the pair's join weight stands there
    sa_take = sa_take and not any(w.startswith(W156_TAG) for w in why)
    if sa_take and (p == 0 or (p is not None and sc + p < THRESHOLD)):
        SA_LOG.add((CURRENT_VERSE, CURRENT_BAND, o))
    if d57 == "take" or sa_take:
        pass
    elif jd:
        positive = sum(1 for w in why if any(m in w for m in POSITIVE_SIGNS))
        need = 1 if (JD_LOW and text_words > JD_ONSET) else 2
        if FRAME_JD_TAG in why:
            need = 2        # SEAM_FRAME_JOIN: below the outer bound length never releases a frame join (FW-KEEP-JD, FW-KEEP-CEIL)
        if positive < need and p is not None:
            held = split_line(v, a, b, band, depth, skip | {o})
            # SEAM_M119 R5 (m122, Stan: "default to be set to 17"; atu-method's read of the batch, 2026-12-04): the purpose
            # join's own ceiling holds with M119 itself. It is the length of the LINE the join makes - the span's other
            # seams taken first - not of the span being split (that released 13-word joins: 1 Ne 3:25 "to slay us, / that
            # he might obtain"). Only at a seam that opens on the purpose subordinator
            # (b), atu-method 2026-12-04: m122 is calibrated on Stan's oral lines - its scope is the oral band; in silent the
            # purpose join yields only to silent's own line limit
            if M119 and W57D == "0" and band == "oral" and "JD_PURPOSE" in why and _opens_purpose(v, o, b):
                piece = next(((pa, pb) for pa, pb, _ in held if pa < o < pb), None)
                if M122_WHOLE and piece is not None:
                    hh_, by_, _k_, sp_ = _unit_head(s, i)
                    last_ = max((j for j in range(sp_[hh_][0], sp_[hh_][1] + 1) if j in by_ and by_[j].upos != "PUNCT"
                                 and id(by_[j]) in v.off), default=None)
                    if last_ is not None:
                        end_ = min(b, v.off[id(by_[last_])] + len(al(by_[last_].form or "")))
                        if end_ > piece[1]:
                            M119_OUT["M122_WHOLE the purpose clause counted whole"] += 1
                            piece = (piece[0], end_)
                # SEAM_W135 (a): the same-subject purpose infinitive's ceiling is m122's times W135_RATIO (FW-KEEP-CEIL)
                ceil_ = W135_INF_CEIL if (W135 and "JD_PURPOSE_INF" in why) else W57D_PURPOSE_CEIL
                if W135 and "JD_PURPOSE_INF" in why and piece is not None \
                        and W57D_PURPOSE_CEIL < _line_words(v, *piece) <= W135_INF_CEIL:
                    W135_LOG.add((CURRENT_VERSE, CURRENT_BAND, o, "ceiling holds"))
                if piece is not None and _line_words(v, *piece) > ceil_:
                    M119_OUT["R5 the purpose join's line passes 17"] += 1
                    why = why + ([f"[m122, w135 (a)] the purpose infinitive's line passes its ceiling ({ceil_})"]
                                 if ceil_ != W57D_PURPOSE_CEIL else ["[m122] the purpose join's line passes its ceiling (17)"])
                else:
                    return held
            else:
                return held
    elif p is not None and sc + p < THRESHOLD and not RETRY_OLD:
        # the best-ranked seam failing does not hold the line: its other seams are tried (m101 audit,
        # Ether 4:6 "until the day"), as at a held join-default
        return split_line(v, a, b, band, depth, skip | {o})
    elif p is not None and sc + p < THRESHOLD:
        return [(a, b, None)]
    h, by, _kids, _span = _unit_head(s, i)
    if (by[h].deprel or "").startswith("conj") and by[h].head:
        if "member" in W84_PARTS:
            # w84 (1): broken only by a line end BETWEEN two of the series' own members - not before its first member
            # ("this valley, / firm and steadfast, and immovable" breaks no series, 1 Ne 2:10)
            if int(by[h].head) in by and any(k < h for k in _w84_series(h, int(by[h].head), by, _kids)):
                BROKEN_SERIES.add((id(s), int(by[h].head), _cat(by[h])))
        elif not (CONJ_CLAUSE and sp.clause_conjunct(h, by, _kids)):
            # SEAM_CONJ_CLAUSE class (a): a line end before a clause conjunct breaks no series - it is no member (FW-SEAM-SA:
            # w48's series hold never applies to it; FW-MOT-D4 w84: a series is broken only by a line end between two of its
            # own members), so it gives its subjectless sisters no "members alike" weight
            BROKEN_SERIES.add((id(s), int(by[h].head)))
    left = split_line(v, a, o, band, depth + 1)
    right = split_line(v, o, b, band, depth + 1)
    # atu-method m91 rev 4, class 1 (vii): an aside broken off before it is broken off after it,
    # unless it ends its sentence - "the king, / having discovered …, / sent" (Mosiah 18:32), never
    # "the king, / having discovered …, sent". Close it at its far edge if grammar allows; else the
    # opening break is not taken and the next-best seam is tried
    # atu-method m80 / framework §2.1 as ratified (c80cf37): the break after the aside must be
    # LICENSED (grammar allows it) whether or not it is taken - step 3's score decides. FORCE_CLOSE
    # keeps the earlier stricter reading (rev 4: always take it) for comparison
    e = aside_end(v, s, i, b)
    if e is not None and o < e and e not in [pc[0] for pc in right]:
        k = next(n for n, pc in enumerate(right) if pc[0] < e < pc[1])
        pa, pb, inf = right[k]
        cj = [(tys2, s2, i2) for o2, tys2, s2, i2 in v.cands if o2 == e]
        sc2 = score(v, pa, e, pb, cj[0][0], cj[0][1], cj[0][2]) if cj else (None, 0, [])
        # licensed = grammar allows it; the 3-word floor is step 3's, not the licence (m80: "whether
        # or not step 3 takes that break")
        if not cj or not licensed(v, pa, e, pb, cj[0][1], cj[0][2]):
            ASIDE_LOG["refused"] += 1
            return split_line(v, a, b, band, depth, skip | {o})
        if FORCE_CLOSE:
            ASIDE_LOG["closed"] += 1
            right[k:k + 1] = [(pa, e, inf), (e, pb, (sc2[0], "", sc2[2] + ["aside closed (class 1 vii)"]))]
        else:
            ASIDE_LOG["licensed"] = ASIDE_LOG.get("licensed", 0) + 1
    strength = sc + (p if p is not None else 0)
    right[0] = (right[0][0], right[0][1], (strength, "forced" if p is None else "", why))
    return left + right


INSOMUCH_MARK = os.environ.get("SEAM_INSOMUCH_MARK", "0") == "1"


def insomuch_mark(out):
    """BOFM-R27 ("the break MUST be inserted before the *insomuch that* mark") and framework l.59 (a
    subordinator never ends a line with its clause still to come): "insomuch that" / "insomuch as" is one
    marker. The parse hangs "insomuch" as an advmod on the word before it, so the clause seam opens at
    "that" and 49 published lines end on a bare "insomuch" (atu-method, 2026-12-03). A line ending on
    "insomuch" whose next line opens with "that" / "as" gives the word to the next line - a pure move of one
    word, no break added or removed (a line that held nothing else disappears into its clause)."""
    out = list(out)
    for k in range(len(out) - 1, 0, -1):
        prev, cur = out[k - 1].rstrip(), out[k].lstrip()
        if re.search(r"(?:^|\s)insomuch$", prev, re.I) and re.match(r"(that|as)\b", cur, re.I):
            out[k] = prev[-len("insomuch"):] + " " + cur
            rest = prev[:-len("insomuch")].rstrip()
            if rest:
                out[k - 1] = rest
            else:
                del out[k - 1]
    return out


GEN_MOVE = os.environ.get("SEAM_GEN_MOVE", "0") == "1"   # w75 group A part 2
GEN_MOVED = []        # (verse, from offset, to offset) - reported per run


def _split_text_at(text, k):
    """Split text where its k-th alphanumeric character begins a word (punctuation stays on the left line)."""
    n = 0
    for pos, ch in enumerate(text):
        if n == k and ch.isalnum():
            ws = pos
            while ws > 0 and not text[ws - 1].isspace() and not text[ws - 1].isalnum() and text[ws - 1] in "([\"'‘“":
                ws -= 1
            return text[:ws].rstrip(), text[ws:].lstrip()
        if ch.isalnum():
            n += 1
    return text, ""


def move_gen_breaks(lines, sents):
    """w75 group A part 2 (atu-nlp-wiki's no-seam sort, group 3): a break the GENERATOR made where the engine opens
    no seam, but a licensed seam (offered, and not barred in the two-line window) lies within two words, moves
    there - instead of being dropped or kept where no seam is. Nearest first; a tie goes forward. A break with no
    licensed seam within two words is left as it is (testing every generator break comes later, w75 step 3).
    Text is unchanged: the two lines are re-split at the new place."""
    lines = list(lines)
    k = 1
    while k < len(lines):
        v = Verse(lines, sents)
        starts, acc = [], 0
        for ln in lines:
            starts.append(acc); acc += len(al(ln))
        starts.append(acc)
        a, o, b = starts[k - 1], starts[k], starts[k + 1]
        cand = {}
        for oo, tys, s, i in v.cands:
            cand.setdefault(oo, (tys, s, i))
        # a frame line ("And it came to pass") is the AICTP join's business, not a misplaced break (Alma 56:39)
        if o not in cand and not _FRAME.match(lines[k - 1]):
            words = sorted({v.off[id(t)] for s in sents for t in s if id(t) in v.off and t.upos != "PUNCT"})
            if o in words:
                idx = words.index(o)
                best = None
                for d in (1, -1, 2, -2):
                    j = idx + d
                    if not (0 <= j < len(words)):
                        continue
                    c = words[j]
                    if not (a < c < b) or c not in cand:
                        continue
                    sc, rank, why = score(v, a, c, b, *cand[c])
                    # the selection loop's own checks, which score() does not make: a73 (the frame never ends a
                    # line; Alma 56:39 is the calibration case)
                    left_w = [(t.form or "").lower() for t in v.toks(a, c) if t.upos != "PUNCT"]
                    if sc is not None and left_w[-4:] != ["it", "came", "to", "pass"] \
                            and left_w[-5:] != ["it", "shall", "come", "to", "pass"]:
                        best = c; break
                if best is not None:
                    left, right = _split_text_at(lines[k - 1] + " " + lines[k], best - a)
                    if left and right and al(left + right) == al(lines[k - 1] + lines[k]):
                        GEN_MOVED.append((CURRENT_VERSE, o, best))
                        lines[k - 1], lines[k] = left, right
        k += 1
    return lines


NUM_BAR = os.environ.get("SEAM_NUM_BAR", "0") == "1"   # a compound numeral is one noun-phrase head (F l.65)
PAIR_BAR = os.environ.get("SEAM_PAIR_BAR", "0") == "1"   # the NP bar over proper nouns and quantifiers (PAIR)
# held at v5 (atu-method's lenses wanted these MOVED to a clause seam, not joined): with the pair barred, the engine has
# no licensed seam to move to and joins into a 37-48-word run-on - release when group A's opener rework offers the
# clause seam (1 Ne 18:6 before "we did go down", Jacob 2:5 before "I can tell you", Ether 11:7 before "insomuch")
PAIR_HELD = {"1nephi 18:6", "jacob 2:5", "ether 11:7"}
PAIR_SCORE = os.environ.get("SEAM_PAIR_SCORE", "0") == "1"   # the V2 pair weight in the scoring (1 Ne 1:8)
STAN_OV = os.environ.get("SEAM_STAN_OV", "0") == "1"          # Stan's hand-set overrides are never split inside
_SOV = Path(__file__).resolve().parent / "stan-overrides.json"
STAN_OV_VERSES = set(json.loads(_SOV.read_text(encoding="utf-8"))["verses"]) if _SOV.exists() else set()
PAIR_SCORE_LIVE = True


def _pair_guards(v, s, by, kids, span, i, tys):
    """The guards the audited V2 join depends on, shared by the score weight and pair_join (atu-method on 5998b34):
    V2_HELD; no S-a, a non-finite member with dependents of its own counting as S-a (l.25: Mormon 1:15, 2 Ne 9:7);
    no "and also" / "yea" member (m106 round 2); no hidden third member - a later coordinator and a verb with no subject
    (Mosiah 22:3); and the misparse guard - the second member does not open a subordinate or relative clause its
    partner is outside of (Mosiah 4:22, Alma 30:39)."""
    if CURRENT_VERSE in V2_HELD or "S-a" in tys:
        return False
    h, *_x = _unit_head_of(i, by, kids, span)
    if h is None:
        return False
    r, _c = _coord_group(h, by, kids)
    # SEAM_PAIR_HOST (B3): the pair is a complement its governor requires ("began again to prosper and to wax great", 3 Ne
    # 6:4; "authority to preach or to teach", Mosiah 23:17) - its non-finite member is no S-a clause (l.25)
    complement_pair = PAIR_HOST and ((by[r].deprel or "").split(":")[0] in ("xcomp", "ccomp", "csubj")
                                     or (by[r].deprel or "") == "acl")
    words = [by[k] for k in sorted(by) if k >= i and by[k].upos != "PUNCT"]
    if [(x.form or "").lower() for x in words[:2]] == ["and", "also"] or (words[:1] and (words[0].form or "").lower() == "yea"):
        return False
    # class 1 (iii): a gerund governed by a preposition is no clause seam ("in the attitude of singing and praising their
    # God", 1 Ne 1:8) - only a free participle or infinitive clause is (Mormon 1:15, 2 Ne 9:7)
    # (the parse tags the gerund's "of" SCONJ / mark, so the preposition is read from the word)
    prep_gerund = any((by[c].deprel or "").split(":")[0] in ("case", "mark") and (by[c].upos == "ADP" or (by[c].form or "").lower() in (
        "of", "in", "by", "with", "for", "from", "without", "upon", "unto", "on", "at", "through", "after", "before"))
        for c in kids.get(r, []))
    for m in (r, h):
        if prep_gerund:
            break
        nonfinite = any((by[c].form or "").lower() == "to" and (by[c].deprel or "") == "mark" for c in kids.get(m, [])) \
            or ((by[m].form or "").lower().endswith("ing") and not any((by[c].deprel or "").startswith("aux") for c in kids.get(m, [])))
        if nonfinite and any((by[c].deprel or "").split(":")[0] in ("obj", "obl", "advmod", "xcomp", "ccomp") for c in kids.get(m, [])) \
                and by[m].upos == "VERB" and m == h and not complement_pair:
            return False
        # a participle clause on a copula or auxiliary ("and being somewhat of a sober mind", Mormon 1:15): S-a (l.25)
        if m == h and any((by[c].deprel or "").split(":")[0] in ("cop", "aux") and (by[c].form or "").lower().endswith("ing")
                          for c in kids.get(m, [])):
            return False
    sub = lambda m: any((by[c].deprel or "") == "mark" or ((by[c].form or "").lower() in ("which", "who", "whom", "whose")
                                                             and (by[c].deprel or "").startswith(("nsubj", "obj")))
                        for c in kids.get(m, []))
    if sub(h) and not sub(r):
        return False
    # a misparsed pair: the second member's object pronoun matches the first member's subject pronoun, so the two cannot
    # share that subject (a plain pronoun cannot refer to its own clause's subject): Mosiah 4:22 "that he perish not,
    # and condemn him" - "condemn" belongs with "judge" outside the relative, not with "perish"
    subj_r = next((by[c] for c in kids.get(r, []) if (by[c].deprel or "").startswith("nsubj") and by[c].upos == "PRON"), None)
    obj_h = next((by[c] for c in kids.get(h, []) if (by[c].deprel or "").split(":")[0] == "obj" and by[c].upos == "PRON"), None)
    if subj_r is not None and obj_h is not None and (subj_r.lemma or "").lower() == (obj_h.lemma or "").lower() \
            and (obj_h.form or "").lower() not in ("himself", "herself", "themselves", "myself", "ourselves", "yourselves", "thyself", "itself"):
        return False
    hi = span[h][1]
    after = [by[k] for k in sorted(by) if k > hi and by[k].upos != "PUNCT"]
    if after and after[0].upos == "CCONJ" and not _nested_cc(_cc_word(h, by, kids), after[0].form):
        for x in after[1:4]:
            if x.upos in ("VERB", "AUX"):
                hv = by.get(int(x.head)) if (x.deprel or "").split(":")[0] in ("aux", "cop") and x.head else x
                if hv is not None and not any((by[c].deprel or "").startswith(("nsubj", "csubj", "expl"))
                                              for c in kids.get(int(hv.id), [])):
                    return False
                break
            if x.upos not in ("ADV", "PART"):
                break
    return True
PAIR_PEN = 2
V2_HELD = {"3nephi 9:15"}   # m108 V2: a gapped conjoin is S-a; the parse makes "the Father" a nominal conj (held, not detected)
_QUANT = {"much", "many", "few", "more", "most", "all", "both", "every", "each", "several", "some", "any", "no"}  # a closed class


CURRENT_BAND = None   # the band simulate is laying out (for band-specific held cases)


def g1_join(lines, sents):
    """SEAM_G1 for the INPUT's own lines (atu-method's verdict on NUM_BAR + LONE_WORD): l.76 bars a lone line wherever
    it came from - an input line of only conjuncts, interjections or an address ("Nevertheless,", 2 Ne 11:3; "O
    Lord,", Ether 12:29) joins the line of the clause it opens. A whole-sentence address (m33 / m65) stands."""
    if len(lines) < 2:
        return lines
    v = Verse(lines, sents)
    out, acc, k = [], 0, 0
    spans_ = []
    for ln in lines:
        spans_.append((acc, acc + len(al(ln)))); acc += len(al(ln))
    while k < len(lines):
        a, b = spans_[k]
        w = [x for x in v.toks(a, b) if x.upos != "PUNCT"]
        np_ = G1_NP and w and not all(_address_like(x, v) for x in w) and _np_address_side(w, v)
        if k + 1 < len(lines) and w and (all(_address_like(x, v) for x in w) or np_) and not _whole_sentence(w, v):
            G1_JOINED.add((CURRENT_VERSE, lines[k]))
            if np_:
                G1_NP_LOG.add((CURRENT_VERSE, lines[k]))
            lines = lines[:k] + [lines[k] + " " + lines[k + 1]] + lines[k + 2:]
            spans_ = spans_[:k] + [(a, spans_[k + 1][1])] + spans_[k + 2:]
            continue
        out.append(lines[k]); k += 1
    return out


G1_JOINED = set()


# SEAM_LINE_END (framework l.73 / l.74; atu-method's build ruling 2026-12-04 on the reach report, ledger LINE_END_BAR_NOT_BUILT)
LINE_END = os.environ.get("SEAM_LINE_END", "0") == "1"
LINE_END_JOINED = set()
_L73_REL = {"which", "whom", "whose", "what", "who", "whosoever", "whither", "wherein", "whoso", "whatsoever", "whence"}
# complex subordinators with no seam inside ([ours], atu-method 2026-12-04): purpose / conditional / result
_L73_COMPLEX = [(("to", "the", "intent"), "that"), (("on", "condition"), "that"), (("on", "conditions"), "that"),
                (("if", "it", "so", "be"), "that"), (("insomuch",), "that")]   # inasmuch / forasmuch: COMPOUND_SUB


def line_end_reason(w1, w2, by_of):
    """Why a break between token lists w1 | w2 is barred by framework l.73 / l.74, or None. by_of(t) gives (by, kids) for
    t's sentence. l.73: the line may not end on a preposition, determiner, auxiliary, subordinator, relative word on its
    own, coordinator, focusing word (also / even), lone behold or infinitive "to" whose word is still to come (its head
    after the break, same sentence); exceptions as written - a stranded preposition or postposed "also" ending its clause
    (their head is before), a33's citing complementizer before a quotation (the next word capitalised, or ":"), and a
    "that" followed by a comma is a pronoun (Alma 7:17). A complex subordinator is never cut inside (Hel 14:29 "to the
    intent / that"; "if it so be / that"). l.74: an auxiliary or copula is never cut from its verb, even across the
    subject - same clause only: no other verb, auxiliary of another verb or subordinator between them (3 Ne 16:4's
    "it so be that …", 1 Ne 15:13 are parse-led and stay out)."""
    c1 = [x for x in w1 if x.upos != "PUNCT"]
    c2 = [x for x in w2 if x.upos != "PUNCT"]
    if not c1 or not c2:
        return None
    x, nxt = c1[-1], c2[0]
    words1 = [(t.form or "").lower() for t in c1]
    for pre, second in _L73_COMPLEX:
        if pre == ("insomuch",) and INSOMUCH_MARK:
            continue                                 # INSOMUCH_MARK breaks there and moves "insomuch" down itself
        if tuple(words1[-len(pre):]) == pre and (nxt.form or "").lower() == second:
            return "[grammar l.73] a complex subordinator is cut inside (to the intent / that)"
    bx, kx = by_of(x)
    if bx is None or by_of(nxt)[0] is not bx:
        return None                                  # a sentence edge: nothing of x's waits on the next line
    bpos = int(nxt.id)
    after = lambda k: k is not None and k >= bpos
    f, up, rel = (x.form or "").lower(), x.upos, (x.deprel or "").split(":")[0]
    h = int(x.head) if x.head and int(x.head) in bx else None
    i_x = int(x.id)
    nx = bx.get(i_x + 1)                             # the token right after x (punctuation included)
    punct_after = nx is not None and nx.upos == "PUNCT" and (nx.form or "") in (",", ";", ":", ".", "?", "!", "--", "-", "—")
    nxt_raw = nx
    # a citation frame (a33): the clause hangs on "write" ("it is written …, that"), or on "say" whose subject is not a
    # personal pronoun ("which saith that / God", Alma 12:21) - its citing complementizer stays on the frame line
    gov = bx.get(h) if h else None
    gg = bx.get(int(gov.head)) if gov is not None and gov.head and int(gov.head) in bx else None
    def _citing():
        if gg is None or (gov.deprel or "").split(":")[0] != "ccomp":
            return False
        lem = (gg.lemma or "").lower()
        if lem == "write":
            return True
        subj = [bx[c] for c in kx.get(int(gg.id), []) if (bx[c].deprel or "").startswith("nsubj")]
        return lem in ("say", "saith") and any((t.form or "").lower() not in ("i", "we", "ye", "you", "thou", "he", "she", "they")
                                              for t in subj)
    cls = None
    if f in ("also", "even") and rel == "advmod" and after(h):
        cls = "a focusing word"
    elif f == "behold" and (after(h) or any(after(c) for c in kx.get(i_x, []))):
        cls = "a lone behold"
    elif f == "to" and up == "PART" and after(h):
        cls = "the infinitive to"
    elif f in _L73_REL and up in ("PRON", "DET", "ADV") and after(h):
        cls = "a relative word on its own"
    elif up == "ADP" and rel in ("case", "mark") and after(h) and not punct_after:
        cls = "a preposition"                        # a stranded word / particle before punctuation ends its clause
    elif up == "DET" and rel.startswith("det") and after(h):
        cls = "a determiner"
    elif (up == "SCONJ" or rel == "mark") and after(h):
        a33 = f == "that" and ((nxt.form or "")[:1].isupper() or (nxt_raw is not None and (nxt_raw.form or "") == ":") or _citing())
        pron = f == "that" and nxt_raw is not None and (nxt_raw.form or "") in (",", ";")
        # a "subordinator" whose head is a noun is a preposition ("construct it after / the manner", 2 Ne 5:16)
        noun_head = f != "that" and nxt.upos in ("DET", "NOUN", "PROPN", "NUM")
        cls = None if (a33 or pron) else ("a preposition" if noun_head else "a subordinator")
    elif (up == "CCONJ" or rel == "cc") and after(h):
        cls = "a coordinator"
    # the last word of a multiword subordinator the parse labels "fixed" ("so that / when …", Alma 55:22: "that" fixed
    # under "so", "so" the mark of a later verb)
    if not cls and rel == "fixed" and h is not None and ((bx[h].deprel or "") == "mark" or bx[h].upos == "SCONJ") \
            and bx[h].head and after(int(bx[h].head)):
        cls = "a subordinator"
    if cls:
        return f"[grammar l.73] a line ends on {cls} whose word is still to come"
    # a "be" ending the line with nothing of its own after it while its sentence goes on: a copula cut from its
    # predicate, whatever the parse calls it ("as much as it was / in their power", Alma 52:13: "was" parsed a head)
    # only when its subject or its predicate lies after the break (atu-method 2026-12-04): "how merciful the Lord had been
    # / in warning us" (2 Ne 1:3) has both before it - "in warning us" is an adjunct - and is no cut
    if f in ("is", "are", "was", "were", "be", "been", "am", "art", "wast", "wert") and up in ("AUX", "VERB") and not punct_after:
        pred = h if rel in ("cop", "aux") and h is not None else i_x
        subj = [c for c in kx.get(pred, []) if (bx[c].deprel or "").startswith(("nsubj", "expl", "csubj"))]
        bare_head = pred == i_x and not any(bx[c].upos != "PUNCT" and c > i_x for c in kx.get(i_x, []))
        # a predicate before the break with no subject before it: its (postposed) subject is still to come ("cursed is /
        # he that putteth", 2 Ne 4:34 - the parse hangs "he" on "putteth")
        subj_to_come = pred != i_x and not after(pred) and not any(not after(c) for c in subj)
        if any(after(c) for c in subj) or (pred != i_x and after(pred)) or bare_head or subj_to_come:
            return "[grammar l.74] a copula is cut from its subject or predicate (as much as it was / in their power)"
    # l.74: an aux / copula before the break, its verb after it, in the same clause
    for a_ in c1:
        if by_of(a_)[0] is not bx or not a_.head:
            continue
        # the parse can tag the inverted "do" a main verb ("And after this manner did / my brother Laman stir up", 1 Ne
        # 16:38: "did" advcl of "stir") - a bare do-form with nothing of its own, its head a verb further on, is the aux
        do_aux = (a_.form or "").lower() in ("did", "do", "doth", "dost", "didst") and int(a_.head) in bx \
            and int(a_.head) > int(a_.id) and bx[int(a_.head)].upos == "VERB" \
            and not any(bx[c].upos != "PUNCT" and c > int(a_.id) for c in kx.get(int(a_.id), [])) \
            and not (int(a_.id) + 1 in bx and bx[int(a_.id) + 1].upos == "PUNCT")
        # (not the pro-verb "do" ending its own clause: "for if ye do, / ye will revile", 2 Ne 9:40 - punctuation follows
        # it; the inverted aux runs straight into its subject: "did my brother Laman")
        if (a_.deprel or "").split(":")[0] not in ("aux", "cop") and not do_aux:
            continue
        hd = int(a_.head)
        if hd not in bx or not after(hd):
            continue
        ia = int(a_.id)
        # words of ANOTHER clause between them block it; the head's own mark / subject do not ("priestcrafts are / that
        # men preach", 2 Ne 26:29: "that" is the mark of "preach" itself)
        between = [bx[k] for k in range(ia + 1, hd) if k in bx and int(bx[k].head or 0) != hd]
        if any(t.upos == "VERB" or (t.upos == "AUX" and int(t.head or 0) != hd) or (t.deprel or "") == "mark" for t in between):
            continue                                 # another clause stands between: parse-led, not one clause
        return "[grammar l.74] an auxiliary or copula is cut from its verb (did my brother Laman / stir up)"
    return None


def _by_of_factory(sents):
    memo = {}
    for s in sents:
        by = {int(t.id): t for t in s if str(t.id).isdigit()}
        kids = {}
        for t in by.values():
            if t.head and int(t.head) in by:
                kids.setdefault(int(t.head), []).append(int(t.id))
        for t in s:
            memo[id(t)] = (by, kids)
    return lambda t: memo.get(id(t), (None, None))


def line_end_join(lines, sents):
    """SEAM_LINE_END for the INPUT's own breaks: a break l.73 / l.74 bars joins the two lines; the merged line is checked
    against the next, so a word joins the line its partner is on ("the beauty thereof was / far / beyond, yea, exceeding
    of all beauty;" -> one line, 1 Ne 11:8)."""
    if len(lines) < 2:
        return lines
    v = Verse(lines, sents)
    by_of = _by_of_factory(sents)
    total = len(al(" ".join(lines)))
    out, acc = [lines[0]], len(al(lines[0]))
    for ln in lines[1:]:
        prev = v.toks(acc - len(al(out[-1])), acc)
        rest = v.toks(acc, total)
        acc += len(al(ln))
        r = line_end_reason(prev, rest, by_of)
        if r:
            LINE_END_JOINED.add((CURRENT_VERSE, out[-1][-30:] + " / " + ln[:30], r))
            out[-1] = out[-1] + " " + ln
        else:
            out.append(ln)
    return out


# SEAM_LINEEND_LONE (default off; FW-BAR-LINEEND "a relative or interrogative word on its own … when its … clause is still
# to come", and FW-SEAM-SE "a stand-alone yea … stays on the line of the clause it opens"). SEAM_LINE_END reads the first
# from a word list (_L73_REL: which / whom / whose / what / who / whosoever / whither / wherein / whoso / whatsoever /
# whence), so a line still ends on how / why / whithersoever (2 Ne 30:4 "know concerning us, how / that we came out", Alma
# 58:34 "know why / we have not received", Moroni 1:3 "I wander whithersoever / I can"); and the input break after a
# stand-alone yea is never re-examined (2 Ne 28:21 "All is well in Zion; yea, / Zion prospereth" - grammar_bar's
# interjection ruling bars only the engine's own seams). Read structurally, from the tree only - no word list, no
# punctuation: the line's last word has no word of its own, its head lies after the break in the same sentence, and no
# other word of its head's subtree is on that line but a coordinator ("and how / that it was his object", Hel 2:8). Then
#   (a) an adverb (advmod) whose head opens a dependent clause - a subordinate relation (ccomp, csubj, advcl, acl, xcomp)
#       or a subordinator of its own ("how that we came") - is a relative or interrogative word cut from its clause: the
#       two lines are joined and the engine lays the line out again (as SEAM_LINE_END does);
#   (b) an interjection (INTJ, discourse) is the S-e word: it moves to the head of the next line, the clause it opens.
# A conjunctive adverb whose head is a main clause ("therefore, / of what have ye to boast?", Mosiah 2:24) is not (a): it
# opens no dependent clause. A word whose head is before the break ends its clause and is never barred.
LINEEND_LONE = os.environ.get("SEAM_LINEEND_LONE", "0") == "1"
LINEEND_LONE_LOG = set()          # (verse, "… word / next …", "join" | "move") - the input breaks the switch changed
_LONE_SUBCLAUSE = ("ccomp", "csubj", "advcl", "acl", "xcomp")


def lone_end_reason(w1, w2, by_of):
    """(reason, move) when the break w1 | w2 leaves a lone relative / interrogative word or a stand-alone interjection at
    the end of w1 with its clause still to come (SEAM_LINEEND_LONE), else None. move: the word goes down to the clause it
    opens (S-e) rather than the lines being joined."""
    c1 = [x for x in w1 if x.upos != "PUNCT"]
    c2 = [x for x in w2 if x.upos != "PUNCT"]
    if not c1 or not c2:
        return None
    x, nxt = c1[-1], c2[0]
    bx, kx = by_of(x)
    if bx is None or by_of(nxt)[0] is not bx or bx.get(int(x.id)) is not x or not x.head or int(x.head) not in bx:
        return None
    h, ix = int(x.head), int(x.id)
    if h < int(nxt.id):
        return None                                  # its head is on this line or before: its clause is not still to come
    if any(bx[c].upos != "PUNCT" for c in kx.get(ix, [])):
        return None                                  # not on its own
    sub = _sub_ids(h, kx)
    on_line = [int(t.id) for t in c1 if by_of(t)[0] is bx and bx.get(int(t.id)) is t]
    if any(k in sub and k != ix and (bx[k].deprel or "").split(":")[0] != "cc" for k in on_line):
        return None                                  # another word of its clause is on the line: the word is not alone
    rel = (x.deprel or "").split(":")[0]
    if rel == "discourse" and x.upos == "INTJ":
        return ("[grammar FW-SEAM-SE] a stand-alone interjection ends a line before the clause it opens (yea, / Zion "
                "prospereth)", True)
    hrel = (bx[h].deprel or "").split(":")[0]
    if rel == "advmod" and (hrel in _LONE_SUBCLAUSE or any((bx[c].deprel or "") == "mark" for c in kx.get(h, []))):
        return ("[grammar l.73] a line ends on a relative or interrogative word on its own, its clause still to come "
                "(whither / they had fled)", False)
    return None


def lone_end_join(lines, sents):
    """SEAM_LINEEND_LONE for the INPUT's own breaks: (a) joins the two lines; (b) moves the interjection (with what is
    attached to it on the line) to the head of the next line - a pure move, no break added or removed (a line that held
    nothing else disappears into its clause, as insomuch_mark)."""
    if len(lines) < 2:
        return lines
    v = Verse(lines, sents)
    by_of = _by_of_factory(sents)
    total = len(al(" ".join(lines)))
    out, acc = [lines[0]], len(al(lines[0]))
    for ln in lines[1:]:
        prev = v.toks(acc - len(al(out[-1])), acc)
        rest = v.toks(acc, total)
        acc += len(al(ln))
        r = lone_end_reason(prev, rest, by_of)
        if not r:
            out.append(ln)
            continue
        word = [x for x in prev if x.upos != "PUNCT"][-1]
        parts = out[-1].rstrip().split(" ")
        if r[1] and al(parts[-1]) == al(word.form or "") and al(parts[-1]):
            LINEEND_LONE_LOG.add((CURRENT_VERSE, out[-1][-30:] + " / " + ln[:30], "move"))
            head_ = " ".join(parts[:-1]).rstrip()
            moved = parts[-1] + " " + ln.lstrip()
            if head_:
                out[-1] = head_
                out.append(moved)
            else:
                out[-1] = moved
        else:
            LINEEND_LONE_LOG.add((CURRENT_VERSE, out[-1][-30:] + " / " + ln[:30], "join"))
            out[-1] = out[-1] + " " + ln
    return out


def w99_join(lines, sents):
    """SEAM_W99 for the INPUT's own breaks: a break at a w99 site (a measure / before, a time noun / its defining before or
    after) joins the two lines; at a clause-final site the merged line is re-split by the score, where the defining lean
    weighs against that seam (Jacob 4:4 "many hundred years / before his coming", Hel 14:4 "the night / before he is born")."""
    if len(lines) < 2:
        return lines
    v = Verse(lines, sents)
    out, acc = [lines[0]], len(al(lines[0]))
    for ln in lines[1:]:
        hit = None
        for s in sents:
            tok = next((x for x in s if id(x) in v.off and v.off[id(x)] == acc and x.upos != "PUNCT"), None)
            if tok is not None:
                by, kids, span = sp._tree(s)
                if any(id(x) in v.off and v.off[id(x)] < acc for x in s):
                    hit = (w99_site(int(tok.id), by, kids, span) if W99 else None) or \
                          (w104_site(int(tok.id), by, kids, span) if W104 else None)
                break
        acc += len(al(ln))
        if hit:
            W99_JOINED.add((CURRENT_VERSE, out[-1][-30:] + " / " + ln[:30], hit[0]))
            out[-1] = out[-1] + " " + ln
        else:
            out.append(ln)
    return out


def inv_cop_join(lines, sents):
    """SEAM_INV_COP for the INPUT's own breaks: the generator's "Blessed / art thou Lehi" (1 Ne 2:1) is the same l.60
    cut, and the engine only adds breaks - so an input break between a fronted predicate (an adjective or past
    participle ending the line) and its inverted copula + subject opening the next joins the two lines."""
    if len(lines) < 2:
        return lines
    v = Verse(lines, sents)
    out, acc = [lines[0]], len(al(lines[0]))
    for ln in lines[1:]:
        prev = [x for x in v.toks(acc - len(al(out[-1])), acc) if x.upos != "PUNCT"]
        nxt = [x for x in v.toks(acc, acc + len(al(ln))) if x.upos != "PUNCT"]
        acc += len(al(ln))
        if prev and _inv_cop(prev[-1], nxt):
            INV_COP_JOINED.add((CURRENT_VERSE, out[-1][-30:] + " / " + ln[:30]))
            out[-1] = out[-1] + " " + ln
        else:
            out.append(ln)
    return out


INV_COP_JOINED = set()
FINITE_BE = ("art", "is", "are", "was", "were", "wast", "wert")


def _inv_cop(lastw, w2):
    """A fronted predicate (an adjective or past participle ending the first side) before its inverted FINITE copula and
    its SUBJECT, all in one sentence: "Blessed / art thou Lehi", "how cursed / are they who". Not a sentence edge
    ("…thou hast spoken. / Art thou sent", Alma 18:33), not the noun "being" (Hel 6:28), not an imperative "Be thou"
    (Hel 12:16), not a predicate nominal after the copula ("which, being interpreted, / is the holy stand", Alma 31:21),
    not a "being …" participle aside."""
    if len(w2) < 2 or (w2[0].form or "").lower() not in FINITE_BE:
        return False
    if not (lastw.upos == "ADJ" or (lastw.upos == "VERB" and (lastw.form or "").lower().endswith(("ed", "en")))):
        return False
    s1 = next((s for s in CURRENT_SENTS if any(x is lastw for x in s)), None)
    if s1 is None or not any(x is w2[0] for x in s1):
        return False
    by_ = {int(x.id): x for x in s1}
    if any((x.form or "").lower() == "being" and x.head and int(x.head) == int(lastw.id) for x in s1):
        return False
    subj = w2[1]
    is_subj = (subj.deprel or "").startswith("nsubj") or (
        (subj.deprel or "").split(":")[0] in ("det", "amod", "nmod") and subj.head and int(subj.head) in by_
        and (by_[int(subj.head)].deprel or "").startswith("nsubj"))
    return is_subj


# SEAM_INPUT_GUARD (the input-break guard; design 2-evidence/input-break-guard-design-2026-12-05.md, revision 2 e18df85;
# atu-method's §7.3 re-audit, 4-process/records/audit-input-break-guard-2026-12-06.md: SUBJ cleared to build, PASS-WITH-
# CHANGES). The passes above re-examine an input break for one bar each; every other bar judges only the engine's own
# candidate seams, so an input break with NO seam at all goes through to the published text. The guard judges the INPUT
# lines (the generator's v4-assembled lines as they stand after w99_join), each input break once, on its own two input
# lines - never the published v5 lines. Tags (comma list, default empty):
#   SUBJ   no candidate seam at the break, and a subject cut from its predicate (FW-RBAR-SUBJ, m105: "the break right
#          after the subject's head before its aside" is barred; a subject alone never ends a line)
# TRAIL_BARE is BLOCKED (atu-method N1 / N3, w149 with Stan) and TRAIL_DEP is out of the design: neither is built, and
# naming either here refuses the run. A kept join is laid out by the normal splitter (no new splitting logic); it is kept
# only if the displacement veto V0-V6 (guard_veto) passes. A vetoed join keeps the published lines (the engine simply does
# not join) and the site goes to the v3/v4 queue (m41): input-guard-review.txt, beside review-held.txt in the run folder.
#   TRAIL_BARE  (w149 (c), w147 (a); atu-method's build order 6) no candidate at the break, and the next line is a bare
#          even-phrase (no dependent of its own, nothing predicating) hung back on the line before, whose slot is placed and
#          EMPTY and which ends its clause (even_reading's 'empty'). A labelled join-default (w65, w130): it acts only where
#          the line the join makes is within 35 syllables, under V5's subset rule. N1 is settled by w149 (c): a2 reaches
#          only an interrupting even (no join); N2: an adjective's selected complement is refiled ('adjcomp', Mosiah 15:7);
#          N3: the slot test is calibrated in calibrate_input_guard (Mosiah 18:9 filled, Alma 27:27 empty, particle, review)
#   RANGE  (w147 (a), w122 (a)) no candidate at the break, and the next line is the second half of a from … to range hung
#          on a verb ('range-verb'): one construction, joined below the bound - a join-default as TRAIL_BARE
# Both need SEAM_W147 (the slot by class; a range's half without S-c) and TRAIL_BARE needs SEAM_W149; TRAIL_DEP (a phrase
# with dependents of its own) is not built.
INPUT_GUARD = {t for t in os.environ.get("SEAM_INPUT_GUARD", "").split(",") if t}
GUARD_JOIN_DEFAULT = {"TRAIL_BARE", "RANGE"}
if INPUT_GUARD - {"SUBJ", "TRAIL_BARE", "RANGE"}:
    raise SystemExit(f"SEAM_INPUT_GUARD: {sorted(INPUT_GUARD - {'SUBJ', 'TRAIL_BARE', 'RANGE'})} refused - built: SUBJ, "
                     "TRAIL_BARE, RANGE (TRAIL_DEP is out of the design)")
if (INPUT_GUARD & GUARD_JOIN_DEFAULT and not W147) or ("TRAIL_BARE" in INPUT_GUARD and not W149):
    raise SystemExit("SEAM_INPUT_GUARD: TRAIL_BARE needs SEAM_W147=1 and SEAM_W149=1, RANGE needs SEAM_W147=1 (the slot by "
                     "class, a range's second half without S-c)")
GUARD_EVEN_LOG = set()    # (verse, 'end / start', reading): every no-candidate input break opening on a focusing even
GUARD_TRIAL = False       # re-entrancy: a guard trial lays the verse out with the guard OFF (no pass inside a trial)
INPUT_GUARD_LOG = []      # every detector site: (verse, band, tag, 'end / start', verdict, before, after)
_GUARD_PROT = None        # V0's protection lists, read once


def _breaks(lines):
    """the alnum offset of every break between `lines`"""
    out, acc = [], 0
    for ln in lines[:-1]:
        acc += len(al(ln)); out.append(acc)
    return out


def _guard_sent_of(v, x):
    return next((s_ for s_ in v.sents if any(y is x for y in s_)), None)


def subj_cut(v, o, pw, nw):
    """SUBJ's structural test at the input break at offset o (pw / nw: the words of the line before / after it): the last
    word before the break lies inside a subject (nsubj / csubj) whose subtree is wholly before the break and whose predicate
    head is after it, in one parser sentence. Runs ONLY where the break is no candidate seam: called at a candidate it
    raises (atu-method's re-audit, tactical N4 / N5: the assert sits inside the detector, and calibrate_new plants a call that proves it
    fires). The head chain is walked up from the last word, so a relative or an aside inside the subject is found."""
    if any(oo == o for oo, *_ in v.cands):
        raise AssertionError(f"subj_cut: called at a candidate seam ({CURRENT_VERSE} @{o}) - SUBJ judges no-seam breaks only")
    return _subj_shape(v, o, pw, nw)


def _subj_shape(v, o, pw, nw):
    """subj_cut's shape alone, wherever the break is (calibration and reach only: the detector is subj_cut)"""
    x = pw[-1]
    s = _guard_sent_of(v, x)
    if s is None or not any(y is nw[0] for y in s):
        return False
    by, kids, span = sp._tree(s)
    k, seen = int(x.id), set()
    while k in by and k not in seen:
        seen.add(k)
        t = by[k]
        if (t.deprel or "").startswith(("nsubj", "csubj")) and t.head and int(t.head) in by:
            h = by[int(t.head)]
            sub = [j for j in range(span[k][0], span[k][1] + 1) if j in by and by[j].upos != "PUNCT"]
            if id(h) in v.off and v.off[id(h)] >= o and all(id(by[j]) in v.off and v.off[id(by[j])] < o for j in sub):
                return True
        if not t.head or int(t.head) == 0:
            break
        k = int(t.head)
    return False


def input_guard_sites(lines, sents):
    """[(k, o, tag)]: the input breaks of `lines` a built tag detects - k the index of the line after the break, o its
    offset. A break that is a candidate seam is never passed to a detector."""
    if len(lines) < 2:
        return []
    v = Verse(lines, sents)
    have = {oo for oo, *_ in v.cands}
    out, acc = [], 0
    for k in range(1, len(lines)):
        a, acc = acc, acc + len(al(lines[k - 1]))
        if acc in have:
            continue
        pw = [x for x in v.toks(a, acc) if x.upos != "PUNCT"]
        nw = [x for x in v.toks(acc, acc + len(al(lines[k]))) if x.upos != "PUNCT"]
        if pw and nw and "SUBJ" in INPUT_GUARD and subj_cut(v, acc, pw, nw):
            out.append((k, acc, "SUBJ"))
        elif pw and nw and INPUT_GUARD & GUARD_JOIN_DEFAULT and (nw[0].form or "").lower() == "even":
            tag = even_trail_cut(v, acc, pw, nw, lines[k - 1][-40:] + " / " + lines[k][:40])
            if tag in INPUT_GUARD:
                out.append((k, acc, tag))
    return out


def even_trail_cut(v, o, pw, nw, at=""):
    """TRAIL_BARE's and RANGE's test at the no-candidate input break at offset o, whose next line (nw) opens on a focusing
    even: 'TRAIL_BARE', 'RANGE', or None. The next line must be the even-phrase itself (every word in its unit), hung back on
    a word of the line before. Every reading is logged (GUARD_EVEN_LOG; review cases there are the v3/v4 queue's). Raises at a
    candidate seam, as subj_cut does."""
    if any(oo == o for oo, *_ in v.cands):
        raise AssertionError(f"even_trail_cut: called at a candidate seam ({CURRENT_VERSE} @{o}) - the tags judge no-seam breaks only")
    e = nw[0]
    s = _guard_sent_of(v, e)
    if s is None:
        return None
    by, kids, span = sp._tree(s)
    rd = even_reading(int(e.id), by, kids, span)
    if rd is None:
        return None
    unit = _sub_ids(rd["u"], kids)
    whole = all(any(t is by.get(j) for j in unit) for t in nw)
    back = id(by[rd["gov"]]) in v.off and v.off[id(by[rd["gov"]])] < o
    vd = rd["verdict"]
    tag = None
    if whole and back and not _inside_subject_or_fronted_object(rd["gov"], by):
        if (vd == "empty" and rd["bare"]) or vd == "simile":     # w155 (a): a simile joins as w149 (c)'s empty slot
            tag = "TRAIL_BARE"
        elif vd == "range-verb":
            tag = "RANGE"
    GUARD_EVEN_LOG.add((CURRENT_VERSE or "", at, f"{vd}{', its predicate goes on after it' if rd['interrupts'] and vd != 'interrupting' else ''}"
                        f"{'' if rd['bare'] else ', has a dependent'}"
                        f"{'' if whole else ', line runs past the phrase'}{'' if back else ', not hung back'}"
                        f"{' -> ' + tag if tag else ''}"))
    return tag


def _guard_protections():
    """V0 (design §4): every list that protects a verse's lines. Pins, Stan's overrides and overrides.json; the edition's
    holds (edition-flags.json), ud-fold-held.txt, switch-gate-held.txt, DASH_HELD, publish_edition's DRIFT_HELD; and every
    seam_sim *_HELD set ('book c:v', or (verse, band) for the band it names). The frozen pre-guard review list is the verse's
    own guard-off layout (guard_trial's review flag), checked per verse in input_guard_join."""
    global _GUARD_PROT
    if _GUARD_PROT is None:
        S = Path(__file__).resolve().parent
        R = S.parents[1]

        def listfile(p):
            return {k.strip() for k in p.read_text(encoding="utf-8").splitlines()
                    if k.strip() and not k.startswith("#")} if p.exists() else set()
        import publish_edition as _pe
        prot = {
            "pin": set(json.loads(_PINS_FILE.read_text(encoding="utf-8"))["pins"]) if _PINS_FILE.exists() else set(),
            "stan-override": set(STAN_OV_VERSES),
            "override": set(json.loads((R / "data/text-files/v4-editorial/overrides.json").read_text(encoding="utf-8"))),
            "edition-flags hold": set(json.loads((S / "edition-flags.json").read_text(encoding="utf-8")).get("holds", {})),
            "ud-fold-held": listfile(S / "ud-fold-held.txt"),
            "switch-gate-held": listfile(S / "switch-gate-held.txt"),
            "DASH_HELD": set(DASH_HELD),
            "DRIFT_HELD": set(_pe.DRIFT_HELD),
        }
        for n, x in list(globals().items()):
            if n.endswith("_HELD") and n not in ("DASH_HELD",) and isinstance(x, (set, dict)):
                for e in x:
                    if isinstance(e, str) and re.fullmatch(r"\S+ \d+:\d+", e):
                        prot.setdefault(n, set()).add(e)
                    elif isinstance(e, tuple) and len(e) == 2 and isinstance(e[0], str) and e[1] in BANDS:
                        prot.setdefault(n, set()).add(e)
        _GUARD_PROT = prot
    return _GUARD_PROT


def guard_protected(verse, band, lines):
    """V0: the names of the protections that hold this verse (empty: unprotected). A line holding a verse marker (a
    cross-verse line, cross-verse-merges.json) is never joined."""
    hit = [n for n, S in _guard_protections().items() if verse in S or (verse, band) in S]
    if any(re.search(r"[¹²³⁰-⁹]", ln) for ln in lines):
        hit.append("cross-verse line")
    return hit


# every module-level log, list, set and dict of the engine and of seam_probe is restored after a trial: a trial is a layout
# that never happened (atu-method's re-audit: OUTER_REVIEW leaks into review-held.txt via split_line; SPLIT_DROPS,
# DO_AS_REVIEW, PART_REVIEW_LIST and W99_JOINED take rows from vetoed trials). The scalar state simulate() and Verse() move
# is restored too (PAIR_SCORE_LIVE, M119, R7INF, CURRENT_BAND, CURRENT_SENTS) - a trial never goes through simulate(), so
# simulate's own finally (which sets PAIR_SCORE_LIVE back to True) cannot fire inside an enclosing pair-score round
_GUARD_SCALARS = ("PAIR_SCORE_LIVE", "M119", "R7INF", "CURRENT_BAND", "CURRENT_SENTS", "CURRENT_VERSE")


def _guard_snapshot():
    snap = []
    for mod in (globals(), vars(sp)):
        for n, x in list(mod.items()):
            if not n.isupper() or n.startswith("_"):
                continue
            if isinstance(x, dict):
                snap.append((x, {k: (set(y) if isinstance(y, set) else list(y) if isinstance(y, list) else
                                     dict(y) if isinstance(y, dict) else y) for k, y in x.items()}))
            elif isinstance(x, (set, list)):
                snap.append((x, list(x)))
    return snap, {n: globals()[n] for n in _GUARD_SCALARS}


def _guard_restore(state):
    snap, scal = state
    for x, saved in snap:
        if isinstance(x, list):
            x[:] = saved
        else:
            x.clear(); x.update(saved)
    globals().update(scal)


def _layout_tail(lines, sents, band):
    """_simulate_inner after its input passes: GEN_MOVE, the layout, the insomuch mark"""
    if GEN_MOVE:
        lines = move_gen_breaks(lines, sents)
    out, added = _simulate_all(lines, sents, band)
    return (insomuch_mark(out) if INSOMUCH_MARK else out), added


def guard_trial(lines, sents, band, k=None):
    """(out, added, review): the engine's own layout of `lines` (the input after w99_join) with the input break before
    line k joined (k=None: no join), everything it logs undone afterwards. `review` - the trial put the verse on
    OUTER_REVIEW or W102_REVIEW for this band."""
    global GUARD_TRIAL
    L = list(lines) if k is None else lines[:k - 1] + [lines[k - 1] + " " + lines[k]] + lines[k + 1:]
    state = _guard_snapshot()
    GUARD_TRIAL = True
    try:
        OUTER_REVIEW.clear(); W102_REVIEW.clear()
        out, added = _layout_tail(L, sents, band)
        rev = (CURRENT_VERSE, band) in (OUTER_REVIEW | W102_REVIEW)
    finally:
        GUARD_TRIAL = False
        _guard_restore(state)
    return out, added, rev


def _is_indep(k, by, kids, seen=()):
    """an independent clause head (design §3 V6): a root, or a conj / parataxis with its own subject whose head is one"""
    x = by[k]
    r = (x.deprel or "").split(":")[0]
    if r == "root" or not x.head or int(x.head) == 0:
        return True
    if r in ("conj", "parataxis") and k not in seen and int(x.head) in by \
            and any((by[c].deprel or "").startswith(("nsubj", "expl")) for c in kids.get(k, [])):
        return _is_indep(int(x.head), by, kids, seen + (k,))
    return False


def _indep_clause(t, by, kids):
    """the head id of the independent clause token t belongs to: the first independent clause head on its head chain
    (itself included). None if the chain breaks (the caller's key then falls back to the parser sentence)."""
    k, seen = int(t.id), set()
    while k in by and k not in seen:
        seen.add(k)
        if _is_indep(k, by, kids):
            return k
        k = int(by[k].head)
    return None


def _clause_ids(v, a, b):
    """{clause key} for the words in [a, b): (sentence index, independent clause head); the parser sentence is the floor
    (a chain that breaks keys on its sentence alone), so two parser sentences never share a key"""
    out = set()
    for si, s in enumerate(v.sents):
        by, kids, _span = sp._tree(s)
        for t in s:
            if t.upos != "PUNCT" and id(t) in v.off and a <= v.off[id(t)] < b:
                out.add((si, _indep_clause(t, by, kids)))
    return out


def guard_veto(lines, sents, k, o, out0, outj, revj, join_default=False):
    """The displacement veto (design §3, revision 2, with the re-audit's fixes) for the join of the input break at o (before
    line k of `lines`): out0 / outj are the guard-off layout and the layout with this join alone. Returns (verdict, detail);
    a verdict starting 'pass' keeps the join.
      V1 locality   every out0 break outside the joined span is unchanged
      V2 span       every out0 break inside the span, other than o, survives in outj
      V3 window     every break outj adds inside the span is a candidate seam and passes score() on its own two outj lines
                    (live flags only: SEAM_G4 is NOT applied - the re-audit's choice (a): G4 is uncleared, its calibration
                    never runs in a trial, and its one V3 fire, Alma 20:23, was a false veto)
      V4 bound      the trial puts the verse on OUTER_REVIEW / W102_REVIEW, or leaves a line in the span past W102_SYL (35)
                    syllables: review, published lines kept
      V4b proxy     the join adds a break with no S-a type while the joined span is over OUTER (25) counted words and within
                    35 syllables (a proxy-forced split inside the bound); an S-a break is exempt (FW-ACT takes it by
                    default; Hel 9:36 is the must-not)
      V5 subset     a join-default tag only (join_default=True; no built tag is one): outj's breaks are a subset of out0's
      V6 clauses    no line of outj in the span holds two independent clauses the input kept on different lines (each word
                    mapped to its independent clause through its head chain, the parser sentence as a floor: 1 Ne 4:35
                    'which I spake. / Now Zoram' must not join)"""
    st = [0] + _breaks(lines) + [len(al(" ".join(lines)))]
    lo, hi = st[k - 1], st[k + 1]
    B0, B1 = set(_breaks(out0)), set(_breaks(outj))
    inside = lambda x: lo < x < hi
    if o in B1:
        return "no-op", "the break came back"
    if {x for x in B0 if not inside(x)} != {x for x in B1 if not inside(x)}:
        return "VETO V1", "a break outside the joined span moved"
    in0, in1 = {x for x in B0 if inside(x)}, {x for x in B1 if inside(x)}
    lost = sorted((in0 - in1) - {o})
    if lost:
        return "VETO V2", f"span breaks lost at {lost}"
    add = sorted(in1 - in0)
    v = Verse([" ".join(outj)], sents)
    nst = [0] + _breaks(outj) + [len(al(" ".join(outj)))]
    state = _guard_snapshot()           # score() logs (DO_AS_REVIEW, PART_REVIEW_LIST ...): undone below
    try:
        bad, nosa = [], []
        for x in add:
            j = nst.index(x)
            a_, b_ = nst[j - 1], nst[j + 1]
            c = [(tys, s_, i_) for oo, tys, s_, i_ in v.cands if oo == x]
            if not c:
                bad.append(f"@{x} no candidate")
                nosa.append(x)
                continue
            FORBID.clear()
            sc_, _r, why = score(v, a_, x, b_, *c[0])
            if sc_ is None:
                bad.append(f"@{x} barred: {(why[0] if why else '')[:80]}")
            if "S-a" not in c[0][0]:
                nosa.append(x)
        jt = [t.form for t in v.toks(lo, hi) if t.upos != "PUNCT"]
        jsyl = line_syllables(jt)
        jw = len(" ".join(jt).split()) - frame_words(jt)
        long_ = [(a_, b_) for a_, b_ in zip(nst, nst[1:]) if lo <= a_ and b_ <= hi
                 and line_syllables([t.form for t in v.toks(a_, b_) if t.upos != "PUNCT"]) > W102_SYL]
        seg_ = next(((a_, b_) for a_, b_ in zip(nst, nst[1:]) if a_ < o < b_), None)
        lsyl = line_syllables([t.form for t in v.toks(*seg_) if t.upos != "PUNCT"]) if seg_ else 0
        # V6: clause keys per INPUT line, and per output line of the span
        # (offsets do not depend on where the lines break: one Verse serves the input lines and outj)
        kept_apart = lambda c1, c2: not any(c1 in S and c2 in S for S in (
            _clause_ids(v, st[n], st[n + 1]) for n in range(len(st) - 1)))
        v6 = []
        for a_, b_ in zip(nst, nst[1:]):
            if b_ <= lo or a_ >= hi:
                continue
            before, after = _clause_ids(v, max(a_, lo), o), _clause_ids(v, o, min(b_, hi))
            v6 += [(c1, c2) for c1 in before for c2 in after if c1 != c2 and kept_apart(c1, c2)]
    finally:
        _guard_restore(state)
    if bad:
        return "VETO V3", "; ".join(bad)
    if revj or long_:
        return "REVIEW V4", "the trial goes on the review list" if revj else f"a span line past {W102_SYL} syllables"
    if nosa and jw > OUTER and jsyl <= W102_SYL:
        return "VETO V4b", f"an added break with no S-a type, span {jw} words / {jsyl} syllables"
    if join_default and lsyl > W102_SYL:
        return "OUT OF SCOPE", f"a join-default acts below the outer bound only: the joined line has {lsyl} syllables"
    if join_default and not B1 <= B0:
        return "VETO V5", "a join-default join may only remove breaks"
    if v6:
        return "VETO V6", f"independent clauses kept apart in the input share a line ({len(v6)} pairs)"
    return ("pass: join + re-split" if add else "pass: pure join"), f"span {jw} words / {jsyl} syllables"


def guard_judge(lines, sents, band, k, out0=None, join_default=False):
    """(verdict, detail, out0, outj): the trial join of the input break before line k of `lines` (the input after the
    input passes) judged by guard_veto - V0 not applied (the caller's; the calibration fixtures call this directly)"""
    if out0 is None:
        out0 = guard_trial(lines, sents, band)[0]
    outj, _aj, revj = guard_trial(lines, sents, band, k)
    o = _breaks(lines)[k - 1]
    verdict, why = guard_veto(lines, sents, k, o, out0, outj, revj, join_default=join_default)
    return verdict, why, out0, outj


def input_guard_join(lines, sents, band):
    """SEAM_INPUT_GUARD's pass (after w99_join, before GEN_MOVE): each detected input break is judged once, on its own two
    input lines, and vetoed against the guard-off layout alone. Accepted joins are applied together only if no two are
    adjacent (a run of three or more input lines goes to review) and the combined layout equals each join's own; else the
    verse goes to review with no join."""
    if not INPUT_GUARD or GUARD_TRIAL or len(lines) < 2:
        return lines
    sites = input_guard_sites(lines, sents)
    if not sites:
        return lines
    at = lambda k: lines[k - 1][-40:] + " / " + lines[k][:40]
    log = lambda k, tag, verdict, after=None: INPUT_GUARD_LOG.append(
        (CURRENT_VERSE, band, tag, at(k), verdict, " / ".join(lines), " / ".join(after) if after else ""))
    prot = guard_protected(CURRENT_VERSE, band, lines)
    if prot:
        for k, o, tag in sites:
            log(k, tag, "V0 protected: " + ", ".join(prot))
        return lines
    out0, _a0, rev0 = guard_trial(lines, sents, band)
    if rev0:                       # the frozen pre-guard review list: the verse's own guard-off layout is on review
        for k, o, tag in sites:
            log(k, tag, "V0 protected: pre-guard review list")
        return lines
    ok = []
    for k, o, tag in sites:
        verdict, why, _o0, outj = guard_judge(lines, sents, band, k, out0=out0, join_default=tag in GUARD_JOIN_DEFAULT)
        log(k, tag, f"{verdict} ({why})", outj)
        if verdict.startswith("pass"):
            ok.append((k, o, outj, tag))
    if not ok:
        return lines
    ks = sorted(k for k, _o, _j, _t in ok)
    if any(b_ - a_ == 1 for a_, b_ in zip(ks, ks[1:])):
        for k, _o, _j, tag in ok:
            log(k, tag, "REVIEW several: the joins would merge three or more input lines")
        return lines
    L = list(lines)
    for k in sorted(ks, reverse=True):
        L = L[:k - 1] + [L[k - 1] + " " + L[k]] + L[k + 1:]
    if len(ok) > 1:
        st = [0] + _breaks(lines) + [len(al(" ".join(lines)))]
        outc, _ac, _rc = guard_trial(L, sents, band)
        Bc = set(_breaks(outc))
        want = set(_breaks(out0))
        for k, o, outj, _t in ok:
            lo, hi = st[k - 1], st[k + 1]
            want = {x for x in want if not lo < x < hi} | {x for x in _breaks(outj) if lo < x < hi}
        if Bc != want:
            for k, _o, _j, tag in ok:
                log(k, tag, "REVIEW several: the joins are not separable")
            return lines
    return L


FRAME_DISPLACED = set()     # (verse, band): the frame join's own layout moved a break below the bound; closed-only layout used


def _fj_past_bound(line):
    """SEAM_FRAME_JOIN's displacement veto: is this line past the outer bound - within_bound's 35 syllables, nothing else
    (the frame-marker not counted)."""
    return not within_bound(line.split())


def simulate(lines, sents, band):
    """[ours] SEAM_FRAME_JOIN's displacement veto - m106's carry (accepted by atu-method's ruling (2), 2026-12-06): the frame
    join closes the breaks between a fronted frame and its clause; below the bound it never moves a break elsewhere. The
    layout with the switch is used when its breaks are a subset of the layout without it; otherwise the layout without it
    is taken with only its frame-site breaks closed (frame_input_join on it) - unless a line so closed is past the bound,
    where the switch's own layout stands (OUTER_ATU's complete-ATU split, else review). Ether 7:4 (the longer line would
    break the series "rebelled …, / and went over / and dwelt", CONJ_CLAUSE class (a)'s must-not) and Mosiah 2:22 ("he
    doth bless you / and prosper you") are the cases."""
    global FRAME_JOIN
    if not FRAME_JOIN:
        return _simulate_fj(lines, sents, band)
    FRAME_JOIN = False
    try:
        out0, added0 = _simulate_fj(lines, sents, band)
    finally:
        FRAME_JOIN = True
    rv_ = set(OUTER_REVIEW)
    out1, added1 = _simulate_fj(lines, sents, band)
    bnd = lambda ls: {sum(len(al(x)) for x in ls[:k + 1]) for k in range(len(ls) - 1)}
    if bnd(out1) <= bnd(out0):
        return out1, added1
    out2 = frame_input_join(list(out0), sents)
    if any(_fj_past_bound(x) for x in out2):
        return out1, added1
    FRAME_DISPLACED.add((CURRENT_VERSE, band))
    OUTER_REVIEW.intersection_update(rv_ | {x for x in OUTER_REVIEW if x != (CURRENT_VERSE, band)})
    return out2, added0


def _simulate_fj(lines, sents, band):
    """SEAM_PAIR_SCORE takes m106's displacement veto: the layout with the pair weight is used only when its breaks are a
    subset of the layout without it - the weight may close a pair's break, never move one elsewhere."""
    global PAIR_SCORE_LIVE, M119
    # SEAM_M119's holds (atu-method's verdict, per band): the held verse is laid out with M119 off - at A
    if M119 and (CURRENT_VERSE, band) in M119_HELD:
        M119 = False
        try:
            return simulate(lines, sents, band)
        finally:
            M119 = True
    global M119_SITE
    if M119_SITE and CURRENT_VERSE in M119_SITE_HELD:
        # SEAM_M119_SITE's one hold: Stan's a19 line (Mosiah 26:17, m92) is laid out with the old tests - joined
        M119_SITE = False
        try:
            return simulate(lines, sents, band)
        finally:
            M119_SITE = True
    # SEAM_STAN_OV (atu-method's miss audit, 2026-12-04, priority 1): Stan's hand-set overrides (override_provenance's
    # "stan" class, stan-overrides.json) are protected like final pins - the engine splits nothing inside them. It was
    # re-splitting six of them live (Alma 12:15 "…stand before him in his glory, and in his power, …" as three lines)
    if STAN_OV and CURRENT_VERSE in STAN_OV_VERSES:
        return list(lines), []
    if not PAIR_SCORE:
        return _simulate_inner(lines, sents, band)
    PAIR_SCORE_LIVE = False
    try:
        out0, added0 = _simulate_inner(lines, sents, band)
    finally:
        PAIR_SCORE_LIVE = True
    out1, added1 = _simulate_inner(lines, sents, band)
    bnd = lambda ls: {sum(len(al(x)) for x in ls[:k + 1]) for k in range(len(ls) - 1)}
    return (out1, added1) if bnd(out1) <= bnd(out0) else (out0, added0)


def _simulate_inner(lines, sents, band):
    global CURRENT_BAND
    CURRENT_BAND = band
    lines = _input_passes(lines, sents)
    if INPUT_GUARD:
        lines = input_guard_join(lines, sents, band)   # SEAM_INPUT_GUARD: no-seam input breaks (off inside a guard trial)
    return _layout_tail(lines, sents, band)


def _input_passes(lines, sents):
    """the passes that re-examine the INPUT's own breaks, each for one bar (the guard runs after them)"""
    if G1:
        lines = g1_join(lines, sents)
    if INV_COP:
        lines = inv_cop_join(lines, sents)
    if LINE_END:
        lines = line_end_join(lines, sents)
    if LINEEND_LONE:
        lines = lone_end_join(lines, sents)
    if W99 or W104:
        lines = w99_join(lines, sents)     # SEAM_W99 / SEAM_W104 input breaks
    if FRAME_JOIN:
        lines = frame_input_join(lines, sents)   # SEAM_FRAME_JOIN: an input break between a fronted frame and its clause
    return lines


def _simulate_all(lines, sents, band):
    """The verse's lines after the simulation, and the breaks it added with their strength. m90's
    guard is checked on the laid-out lines (reach counts OUTPUT lines, atu-method on aaebb10): a break
    whose new line fails it is refused and the verse is laid out again.
    R7 holds take the displacement veto (as m106's pair pass): a verse whose holds would move a break
    rather than only close one keeps the layout it has without them (silent band, 1 Ne 5:6, Mosiah 18:32)."""
    global R7INF
    if not R7INF:
        return _simulate_r7(lines, sents, band)
    out1, added1 = _simulate_r7(lines, sents, band)
    if not R7_EVER:
        return out1, added1
    R7INF = False
    try:
        out0, added0 = _simulate_r7(lines, sents, band)
    finally:
        R7INF = True

    def bnd(ls):
        acc, b = 0, set()
        for ln in ls[:-1]:
            acc += len(al(ln)); b.add(acc)
        return b
    if bnd(out1) <= bnd(out0):
        return out1, added1
    # SEAM_VETO_FRAME (atu-method on silent Mosiah 18:32, Stan's anchor): the veto may not keep a layout that splits
    # a fronted frame and runs the frame's tail into the main clause - "Therefore on the day that they were
    # assembling themselves together / to hear the word of the Lord they were discovered unto the king" (the tail is
    # not contained, §2.1) - when the hold's own layout does not
    if VETO_FRAME and _frame_tail_runs_on(out0, sents) and not _frame_tail_runs_on(out1, sents):
        return out1, added1
    return out0, added0


VETO_FRAME = os.environ.get("SEAM_VETO_FRAME", "0") == "1"
GROUP_F = os.environ.get("SEAM_GROUP_F", "0") == "1"   # w75 group F: detector narrowing
F_PARTS = set(os.environ.get("SEAM_F_PARTS", "a63,m37").split(","))
# a63's nonrestrictive test is the DEFAULT (atu-method on cd0c3c6: 0 verses change in either band, and it is the
# cited form of the weight); SEAM_F_A63=0 restores the old reading. m37's narrowing stays behind SEAM_GROUP_F
# (not recommended: it cuts fixed pairs; the wiki is asked for a structural test)
F_A63 = os.environ.get("SEAM_F_A63", "1") == "1"
REL_END = os.environ.get("SEAM_REL_END", "0") == "1"   # the Ether 1:43 drift hold: a relative's end outranks inside
REL_END_LOG = set()
_w79 = sp._w79          # SEAM_W79 with SEAM_W79_PARTS (conj, floor, tail, appos): atu-nlp-wiki w79, audited 5707a3f
# w79 (1): the closed per-corpus list of lone conjuncts - those the corpus run logged standing alone on a line
LONE_CONJ = {"wherefore", "therefore", "now", "nevertheless", "thus", "again", "then"}
G1 = os.environ.get("SEAM_G1", "0") == "1"   # l.76: an address / interjection / conjunct line never stands alone


def _sent_of(x, v):
    for s in v.sents:
        if any(y is x for y in s):
            return s
    return None


def _address_like(x, v):
    """A word of an address line: a coordinator, a lone conjunct, an interjection (O, behold, yea, farewell), a
    discourse word, or any word inside a vocative phrase."""
    f = (x.form or "").lower()
    if x.upos in ("CCONJ", "INTJ") or f in LONE_CONJ | {"o", "behold", "yea", "farewell"} \
            or (x.deprel or "").split(":")[0] in ("discourse", "vocative", "dislocated"):
        return True
    s = _sent_of(x, v)
    if s is None:
        return False
    # a verbless sentence headed by a noun or name is an address by its structure: the parse makes "O Lord," a sentence
    # of its own with "Lord" as root (Ether 12:29)
    if not any(t.upos in ("VERB", "AUX") for t in s) and (x.deprel or "") == "root" and x.upos in ("NOUN", "PROPN"):
        return True
    if x.upos in ("VERB", "AUX"):
        return False                    # a verb is never part of an address line
    by_ = {int(t.id): t for t in s}
    # the vocative particle O marks its head as an address whatever relation the parse gives it ("O Lord, / thy
    # righteous will be done", Ether 12:29: "O" as case, "Lord" as the subject of "be done") - when the head is a name,
    # "ye" / "thou", or a noun without a definite or demonstrative determiner: "O the wisdom of God" is an
    # exclamation, not an address (2 Ne 9:8)
    has_o = lambda k: any((t.form or "").lower() == "o" and t.head and int(t.head) == k for t in s)
    no_def = lambda k: not any((t.form or "").lower() in ("the", "this", "that", "these", "those") and t.head
                               and int(t.head) == k for t in s)
    seen, a = set(), x
    while a is not None and int(a.id) not in seen:
        seen.add(int(a.id))
        if a is not x and a.upos in ("VERB", "AUX"):
            return False                # the climb stops at a verb: a clause hung under an address is no address
        if has_o(int(a.id)) and (a.upos == "PROPN" or (a.form or "").lower() in ("ye", "thou")
                                 or (a.upos == "NOUN" and no_def(int(a.id)))):
            return True
        # the parse often tags an address "dislocated" ("And now my brethren, / if ye were", 1 Ne 16:3)
        if (a.deprel or "").split(":")[0] in ("vocative", "dislocated"):
            return True
        a = by_.get(int(a.head)) if a.head else None
    return False


# SEAM_G1_NP (atu-method 2026-12-04 on the Rule 15 rewrite; framework l.69 / l.90): G1 trusts the parse's "vocative", and the
# parse reads many addresses as a subject ("And now, my beloved brethren, / seeing that", 2 Ne 10:20), behold's object ("But
# behold my brethren, / the Lamanites", Hel 15:4) or an apposition ("exhort you, / my beloved brethren, / that ye", Moroni 10:18).
# A line that is only an address joins its clause whatever the label - and were the phrase a subject, m105 joins it the same way.
G1_NP = os.environ.get("SEAM_G1_NP", "0") == "1"
# SEAM_W115C (default off): w115 (c2) - a member of a multi-member address may stand as its own line (FW-ADDRESS, df33f38)
W115C = os.environ.get("SEAM_W115C", "0") == "1"
W115C_LAYOUT = {}    # the calibration's 2 Ne 33:13 layout per band, reported


def _address_member_side(side, v):
    """w115 (c2): the side's address words are whole member(s) of an address with two or more members - a vocative and
    its appos / conj members (2 Ne 33:13 'my beloved brethren, / all those who are of the house of Israel, / and all ye
    ends of the earth'). Words outside the address may only be what _address_like already allows (a coordinator, a lone
    conjunct, a discourse word: 'And now,')."""
    s = _sent_of(side[0], v)
    if s is None:
        return False
    by_ = {int(t_.id): t_ for t_ in s if str(t_.id).isdigit()}
    kids_ = {}
    for t_ in by_.values():
        if t_.head and int(t_.head) in by_:
            kids_.setdefault(int(t_.head), []).append(int(t_.id))
    def sub_(k):
        out_, st_ = {k}, list(kids_.get(k, []))
        while st_:
            d_ = st_.pop(); out_.add(d_); st_ += kids_.get(d_, [])
        return out_
    ids = {int(x.id) for x in side if str(x.id).isdigit() and by_.get(int(x.id)) is x}
    for vk, vt in by_.items():
        if (vt.deprel or "").split(":")[0] != "vocative":
            continue
        extra = [c for c in kids_.get(vk, []) if (by_[c].deprel or "").split(":")[0] in ("appos", "conj")]
        if not extra:
            continue                                   # a single address: l.76 holds
        members = [sub_(vk) - set().union(*(sub_(c) for c in extra))] + [sub_(c) for c in extra]
        content = lambda m: {j for j in m if by_[j].upos != "PUNCT" and (by_[j].deprel or "").split(":")[0] != "cc"}
        whole = [m for m in members if content(m) and content(m) <= ids]
        # the address must actually be split BETWEEN its members: some member stays off this line. A whole address on a
        # line of its own is still the address leaving its clause (m65: 1 Ne 8:4 "But behold, Laman and Lemuel, /"; Alma
        # 38:5 "And now my son, Shiblon, /")
        outside = [m for m in members if content(m) and not (content(m) & ids)]
        inside = set().union(*members)
        if whole and outside and all(j in inside or _address_like(by_[j], v) for j in ids):
            return True
    return False
G1_NP_LOG = set()
_G1_LEAD = {"and", "but", "or", "now", "yea", "behold", "o", "wherefore", "therefore", "then", "nevertheless", "thus", "again"}
# the common-noun forms of address (the same closed class validate_rule_15_vocative reads; [ours]): "my" marks an address
# only on these - "for my sake", "all my days", "my little band" are no address
_G1_ADDR = {"brethren", "brother", "brothers", "son", "sons", "daughter", "daughters", "children", "people", "friends",
            "kindred", "servants", "laborers", "men"}


def _np_address_side(side, v):
    """SEAM_G1_NP: the side (a line's words, punctuation dropped) is opening particles (conjuncts, O, behold, yea; a
    sentence-opening "For"; "ye" after O) and then ONE noun phrase with no verb of its own, marked as an address by "my" on
    its head or by a leading O / ye. Not an address: a phrase that is an argument of a word on an earlier line (object,
    oblique, conjunct - "I spake unto / my brethren,", "and / my sons,"), and a phrase whose own dependents run on past the
    line ("Behold my Beloved Son, / in whom I am well pleased", 3 Ne 11:7: behold's object with its relative)."""
    if not side:
        return False
    s = _sent_of(side[0], v)
    if s is None or not all(any(y is x for y in s) for x in side):
        return False
    by_ = {int(x.id): x for x in s if str(x.id).isdigit()}
    first_word = min((k for k, x in by_.items() if x.upos != "PUNCT"), default=None)
    k, lead = 0, []
    while k < len(side):
        x = side[k]; f = (x.form or "").lower()
        if f in _G1_LEAD or x.upos in ("CCONJ", "INTJ") or (f == "for" and int(x.id) == first_word) \
                or (f == "ye" and lead and lead[-1] == "o"):
            lead.append(f); k += 1
        else:
            break
    rest = side[k:]
    if not rest:
        return False
    ids = {int(x.id) for x in rest}
    heads = [x for x in rest if not x.head or int(x.head) not in ids]
    if len(heads) != 1:
        return False
    n = heads[0]
    vocal = "o" in lead or "ye" in lead
    if any(x.upos == "AUX" for x in rest) or any(x.upos == "VERB" and not (x is n and vocal) for x in rest):
        return False
    kids_ = lambda j: [x for x in s if x.head and int(x.head) == j]
    if not vocal and not ((n.form or "").lower() in _G1_ADDR and any((c.form or "").lower() == "my" for c in kids_(int(n.id)))):
        return False
    # "O the wisdom of God", "O how great the holiness": an exclamation, not an address (as _address_like: 2 Ne 9:8)
    if any((c.form or "").lower() in ("the", "this", "that", "these", "those", "how") for c in rest):
        return False
    lo = min(int(x.id) for x in side)
    rel = (n.deprel or "").split(":")[0]
    if rel in ("obj", "obl", "iobj", "nmod", "conj") and n.head and 0 < int(n.head) < lo:
        return False
    # an apposition on an earlier word is an address only on a second-person pronoun ("exhort you, / my beloved brethren,");
    # otherwise it restates ("yea, even all my people,")
    if rel == "appos" and n.head and 0 < int(n.head) < lo and (by_[int(n.head)].form or "").lower() not in ("you", "ye", "thee", "thou"):
        return False
    # a line that ends its sentence joins no next line: a join never crosses two sentences (m37 (e))
    if not any(int(x.id) > max(int(y.id) for y in side) and x.upos != "PUNCT" for x in s if str(x.id).isdigit()):
        return False
    hi = max(int(x.id) for x in side)
    if any(int(c.id) > hi and (c.deprel or "").split(":")[0] not in ("conj", "cc", "punct") for c in kids_(int(n.id))):
        return False
    return True


def _whole_sentence(side, v):
    """m33 / m65: the side is a whole-turn ADDRESS - every word of the one sentence it lies in, with an addressee in it.
    A lone conjunct or interjection the parse makes a sentence of its own ("Nevertheless,", 2 Ne 11:3; "Hosanna!") is
    no address and is not exempt."""
    # framework l.55 (m33): "a form of address that is the quoted speaker's whole turn" - the whole quotation; inside a
    # longer turn it stays with its clause (m65). Read here as: a whole-sentence address with nothing after it in the
    # verse ("O Lord," at Ether 12:29 opens a longer prayer and is not exempt)
    s = _sent_of(side[0], v)
    return s is not None and all(any(y is x for y in s) for x in side) and \
        len(side) == sum(1 for t in s if t.upos != "PUNCT") and any(x.upos in ("NOUN", "PROPN", "PRON") for x in side) \
        and s is v.sents[-1]


CONJ_CLAUSE = os.environ.get("SEAM_CONJ_CLAUSE", "0") == "1"   # a conjunct with its own subject is a clause (1 Ne 1:6)
CLAUSE_CONJ_NOW = False


def _clause_conj_at(by, kids, span, i, test=None, want_head=False):
    """A conjunct whose span opens at token i (past its coordinator and punctuation) and has a subject of its own (or meets
    `test`: _gap_clause, the elliptical clause of SEAM_ORPHAN_GAP). want_head: the conjunct's id, or None."""
    test = test or sp.clause_conjunct
    for k, t in by.items():
        if not (t.deprel or "").startswith("conj"):
            continue
        lo = span[k][0]
        while lo in by and (by[lo].upos == "PUNCT" or ((by[lo].deprel or "") == "cc" and by[lo].head and int(by[lo].head) == k)) \
                and lo < span[k][1]:
            if lo == i:
                break
            lo += 1
        if lo == i and test(k, by, kids):          # F1 / F2 (atu-method's lens verdict)
            return k if want_head else True
    return None if want_head else False


# SEAM_ORPHAN_GAP (default off; seam_probe types the seam S-a): UD writes gapping with orphan, so a conjunct carrying an orphan
# remnant has at least two remnants - FW-TEST-FWD's closed elliptical clause, which FW-SEAM-SA counts as a clause ("A later
# conjoin whose verb is gapped from the conjoin before it is an elliptical clause and counts", m37 (a)). The gate of
# 2026-12-06 (ledger GATE_20261206_ENGINE_MISREADS, class (ii)) found the S-a typing alone not enough: m84's member weight and
# the series and pair weights still read the conjunct as a phrase member (Alma 14:22 "and water that they might thirst",
# Mosiah 21:9 "and the brothers for their brethren"). As for w83's clause conjunct (FW-SEAM-SA: "m84's member weight and
# w48's series hold never apply to it, and it never counts toward a series' three"; FW-WT-PAIR "never acts at a clause seam
# (S-a), a gapped conjoin included"), the elliptical clause is no member: CLAUSE_CONJ_NOW holds at its seam, and the series
# count leaves it out.
ORPHAN_GAP = os.environ.get("SEAM_ORPHAN_GAP", "0") == "1"


def _gap_clause(k, by, kids):
    """SEAM_ORPHAN_GAP: the conjunct k is a gapped conjoin with two remnants contrasting with two counterparts of the conjoin
    before it (seam_probe.gapped_conjoin, FW-TEST-FWD m37 (b); atu-method ledger ORPHAN_GAP_REMNANT_TEST) - an elliptical
    clause. A UD orphan alone was not enough: it fired with one contrasting counterpart (2 Ne 20:25, Mosiah 12:12, Ether 3:14,
    1 Ne 15:13) and on a noun's coordination (Hel 11:13, Alma 5:1)."""
    return ORPHAN_GAP and sp.gapped_conjoin(k, by, kids)


G2 = os.environ.get("SEAM_G2", "0") == "1"   # l.25 / l.66: a clause on a noun is no S-a
G3 = os.environ.get("SEAM_G3", "0") == "1"   # l.61: the complement bar before the S-a label
G4 = os.environ.get("SEAM_G4", "0") == "1"   # l.26: no subject -> predicate break without an aside
G4_ANAC = os.environ.get("SEAM_G4_ANAC", "0") == "1"   # G4's anacoluthon exception (atu-method 2026-12-04 03:43)
# G4's subject reach by its own words, not its span's range (atu-method's G4 verdict (b), 2026-12-04, 2 Ne 10:20)
G4_OWN = os.environ.get("SEAM_G4_OWN", "0") == "1"
# m108 V2 read with shared clause-level advcls left out of the first member (atu-method 2026-12-04; measurement, Alma 19:5)
V2_SHARED = os.environ.get("SEAM_V2_SHARED", "0") == "1"


def _sub_ids(k, kids):
    """the token ids of k's subtree (cycle-safe)"""
    seen, stack = set(), [k]
    while stack:
        j = stack.pop()
        if j in seen:
            continue
        seen.add(j)
        stack += kids.get(j, [])
    return seen
G6 = os.environ.get("SEAM_G6", "0") == "1"   # not S-a at all: the S-a default does not force these
G2_LOG = set()
# G3's content-clause verbs (atu-method's verdict: swear / promise / suppose / exhort / inquire, and their kin)
G3_VERBS = {"swear", "promise", "suppose", "exhort", "inquire", "covenant", "command", "beseech", "entreat", "persuade",
            "charge", "desire", "ask"}


def _g6_not_sa(s, i):
    """G6: seams the engine types S-a that are none - (a) a prepositional phrase with no clause ("because of your
    afflictions"); (b) a coordinated required complement (S-b by l.61: "began to dance, / and to sing", 1 Ne 18:9);
    (c) a conjunct sharing its modal (l.73: "must repent, / and be born again", Alma 7:14); (d) a simple -ing after a
    motion verb (l.25, Quirk §15.62: "came forth / rejoicing", Mosiah 18:14)."""
    h, by, kids, span = _unit_head(s, i)
    t = by[h]
    ch = [by[k] for k in kids[h]]
    is_clause = t.upos in ("VERB", "AUX") or any((c.deprel or "").split(":")[0] in ("cop", "aux", "nsubj") for c in ch)
    # (a) fixed (atu-method 2026-12-04, from the SA lens): the unit at the seam may be the clause's own subject, expletive,
    # adverb or oblique ("being grieved … / I cried unto the Lord", 1 Ne 2:18) - test the clause it opens, not that first
    # word. Framework l.103: "A frame that is a clause keeps S-a's default"; a phrase frame's S-d "stays licensed and is
    # taken only on size or another motivation". So: S-a when nothing of the clause is fronted before the seam or a
    # fronted part is a clause; not S-a (S-d) when only phrases are fronted
    if not is_clause and t.head and int(t.head) in by and int(t.head) > h \
            and (t.deprel or "").split(":")[0] in ("nsubj", "csubj", "expl", "advmod", "obl", "discourse"):
        v = by[int(t.head)]
        vk = kids.get(int(v.id), [])
        if v.upos in ("VERB", "AUX") or any((by[c].deprel or "").split(":")[0] in ("cop", "aux") for c in vk):
            fronted = [c for c in vk if c < i and (by[c].deprel or "").split(":")[0] not in ("cc", "punct", "mark", "discourse")]
            if any((by[c].deprel or "").split(":")[0] in ("advcl", "csubj", "ccomp") for c in fronted):
                return False                # a clause frame: S-a's default
            return bool(fronted)            # a phrase frame: S-d on size; nothing fronted: the clause's own start, S-a
    if not is_clause:
        return True
    gov = by.get(int(t.head)) if t.head else None
    if (t.deprel or "").startswith("conj") and gov is not None:
        if (gov.deprel or "").split(":")[0] in ("ccomp", "xcomp"):
            return True
        if not any((c.deprel or "").startswith("aux") for c in ch) and any(
                (by[k].deprel or "").startswith("aux") and (by[k].lemma or "").lower() in MODAL_DO for k in kids[int(gov.id)]):
            return True
    if (t.form or "").lower().endswith("ing") and gov is not None and (gov.lemma or "").lower() in PAIR_MOTION \
            and not any((c.deprel or "").split(":")[0] in ("obj", "obl", "ccomp", "xcomp") for c in ch):
        return True
    return False


G7 = os.environ.get("SEAM_G7", "0") == "1"   # the complement bar: not the a73 frame's pass; only at the complement's start
COMPOUND_SUB = os.environ.get("SEAM_COMPOUND_SUB", "0") == "1"   # l.59: "inasmuch / as" is a subordinator cut in two
COMPOUND_FIRST = ("inasmuch", "insomuch", "forasmuch")
TITLE_NAME = os.environ.get("SEAM_TITLE_NAME", "0") == "1"   # l.28: "the prophet / Samuel" is no seam
TITLE_NAME_REACH = set()
HEAVY_PAIR = os.environ.get("SEAM_HEAVY_PAIR", "0") == "1"   # m127: a subject pair whose members each carry a clause may part
HEAVY_PAIR_REACH = set()
LEMMA_FIX = os.environ.get("SEAM_LEMMA_FIX", "0") == "1"   # malformed irregular-past lemmas ("dwelt" -> "dwele")
_CORPUS_FORMS = None


def repair_malformed_lemmas(sent):
    """atu-method 2026-12-04 (miss audit): every "dwelt" is lemmatized "dwele" and every "fled" "flead", so the PREP_VERBS
    bars on dwell / flee never fire ("as he dwelt / in a tent", 1 Ne 9:1). An irregular past VERB / AUX whose lemma is
    neither its form nor its base, and is no word the corpus ever uses ("dwele", "flead", "wring", "goot", "knolt"), gets
    its base. A real word the parse chose instead ("beheld" -> "see", "smote" -> "strike", "begat" -> "father") is kept:
    rules read those lemmas on purpose. Returns the count."""
    global _CORPUS_FORMS
    from irregular_pasts import PAST_TO_BASE
    if _CORPUS_FORMS is None:
        _CORPUS_FORMS = set()
        with contextlib.redirect_stderr(io.StringIO()):
            for book in g.BOOKFILE:
                for sents_ in g.parse_book(book).values():
                    for s_ in sents_:
                        _CORPUS_FORMS.update((t.form or "").lower() for t in s_)
    n = 0
    for t in sent:
        f, l = (t.form or "").lower(), (t.lemma or "").lower()
        if t.upos in ("VERB", "AUX") and f in PAST_TO_BASE and l not in (f, PAST_TO_BASE[f]) and l not in _CORPUS_FORMS:
            t.lemma = PAST_TO_BASE[f]; n += 1
    return n


INV_COP = os.environ.get("SEAM_INV_COP", "0") == "1"   # l.60: a fronted predicate is not cut from its inverted copula
DO_AS = os.environ.get("SEAM_DO_AS", "0") == "1"   # Stan on 1 Ne 2:3: "did / as the Lord commanded" is no seam
PREP_MANIFEST = os.environ.get("SEAM_PREP_MANIFEST", "0") == "1"
if PREP_MANIFEST:
    # Stan 2026-12-04 on 1 Ne 1:19 "manifested plainly / of the coming of a Messiah": "manifest of" = testify of, a
    # required prepositional complement like "testify of" already on the list (l.43: "the fix is to add the verb")
    PREP_VERBS.add("manifest")
if COMPOUND_SUB:
    # atu-method's verdict on the COMPOUND_SUB audit (l.43: "the fix is to add the verb"): rob X of Y (Alma 54:17)
    PREP_VERBS.add("rob")
L39 = os.environ.get("SEAM_L39", "0") == "1"   # framework l.39: S-h's own-dependent count drops possessives, adjectives
# atu-method's two-lens verdict on SEAM_L39 (2026-12-03): these keep their default output (m41)
L39_HELD = {"2nephi 1:14": "a fronted time frame pulled onto the previous sentence's line (l.79)",
            "mosiah 1:15": "a knock-on drops the S-a break after the fronted after-clause",
            "3nephi 28:31": "'the great and coming day when …' has a relative - outside l.39; misparse (advcl)",
            "2nephi 25:6": "'mention … concerning' (a noun's complement) and the resumed 'unto my children'",
            "3nephi 5:25": "is 'restore … unto' a required goal? undecided - not PREP_VERBS on one verse"}
BAR_SENT = os.environ.get("SEAM_BAR_SENT", "0") == "1"   # Jacob 4:13: a word-anywhere bar reads from the sentence start
ELLIPSIS = os.environ.get("SEAM_ELLIPSIS", "0") == "1"   # the Alma 46:40 drift hold: an elliptical conjunct's adjunct
ELLIPSIS_LOG = set()


def _rel_pos(s, i):
    """(relatives the seam before token i falls strictly inside, relatives it closes): ids of acl:relcl heads.
    Inside: the relative began before i and runs past it. Closes: only punctuation lies between the relative's last
    token and i."""
    by, kids, span = sp._tree(s)
    ins, ends = [], []
    for k, t in by.items():
        if (t.deprel or "") != "acl:relcl":
            continue
        lo, hi = span[k]
        # the relative's span may open on its comma: the seam before its first WORD ("…, / which") is its opening
        # edge, not inside it (atu-method's audit of f0b07c3: 9 of 15 rel-end verses)
        while lo in by and by[lo].upos == "PUNCT" and lo < hi:
            lo += 1
        if lo < i <= hi:
            ins.append(k)
        elif hi < i and all(by[m].upos == "PUNCT" for m in range(hi + 1, i) if m in by):
            ends.append(k)
    return ins, ends
F_ON = lambda part: (F_A63 if part == "a63" else GROUP_F and part in F_PARTS)
_PAIRS = None


def _pair_count(l1, l2):
    """How often the corpus parse coordinates these two lemmas (either order, any part of speech) - lexicalized
    pairs recur ("gold and silver" 27, "saw and heard" 40)."""
    global _PAIRS
    if _PAIRS is None:
        _PAIRS = Counter()
        with contextlib.redirect_stderr(io.StringIO()):
            for book in g.BOOKFILE:
                for sents in g.parse_book(book).values():
                    for s_ in sents:
                        by_, kids_, _sp_ = sp._tree(s_)
                        for k, x in by_.items():
                            if (x.deprel or "").startswith("conj") and x.head and int(x.head) in by_:
                                a_, b_ = (by_[int(x.head)].lemma or "").lower(), (x.lemma or "").lower()
                                _PAIRS[tuple(sorted((a_, b_)))] += 1
    return _PAIRS[tuple(sorted(((l1 or "").lower(), (l2 or "").lower())))]


def _given(t, gov):
    """Is the member's lemma already used earlier in the verse, before the first member?"""
    lem = (t.lemma or "").lower()
    for s_ in CURRENT_SENTS:
        for x in s_:
            if x is gov:
                return False
            if (x.lemma or "").lower() == lem and x.upos in ("VERB", "NOUN", "ADJ"):
                return True
    return False
GROUP_C = os.environ.get("SEAM_GROUP_C", "0") == "1"   # w75 group C: weights re-graded
C_PARTS = set(os.environ.get("SEAM_C_PARTS", "place,owndep,ep1,newref").split(","))
C_ON = lambda part: GROUP_C and part in C_PARTS
MIN_WEIGHT = os.environ.get("SEAM_MIN_WEIGHT", "0") == "1"   # w75 group B: the 3-word floor as a weight
PERC_ACL = os.environ.get("SEAM_PERC_ACL", "0") == "1"   # l.61: a participle hung on the perceived object
BARE_PRON = os.environ.get("SEAM_BARE_PRON", "0") == "1"   # m105: a vocative / dislocated bare pronoun subject
# atu-method's two-lens verdict on SEAM_BARE_PRON (2026-12-03): these keep their default output (m41) until their class is
# fixed. 2 Ne 4:12, Alma 9:31 and 1 Ne 18:22 were released by SEAM_G7
BP_HELD = {"1nephi 5:6": "'did my father, Lehi, / comfort' - m117 misses it (w81 keeps 'my mother, Sariah' open)",
           "2nephi 17:1": "a subject conjunct before its aside - m105 keys on nsubj only (G4)",
           "2nephi 31:1": "'my beloved brethren.' alone (l.76)",
           "mosiah 2:30": "a member sharing a postmodifier (l.65)",
           "mosiah 3:5": "an extraposed relative (l.66, v3/v4)",
           "helaman 13:2": "a zero relative defines (l.66)"}
# the three SEAM_G7 releases hold again while G7 is off (its atomicity lens rejected it as built, 2026-12-03)
BP_HELD_NO_G7 = {"2nephi 4:12": "the frame's 'pass' read as a complement governor (G7)",
                 "alma 9:31": "the frame's 'pass' read as a complement governor (G7)",
                 "1nephi 18:22": "the frame's 'pass' read as a complement governor (G7)"}
# the narrow G7 (atu-method's ruling 2026-12-04: drop a hold only where the narrow G7 resolves it) resolves 2 Ne 4:12 only:
# "… which was in him, / he waxed old". Alma 9:31 still loses the w62 edge before "behold" and 1 Ne 18:22 "/ that we sailed"
G7_RESOLVES = {"2nephi 4:12"}
_bp = lambda: BARE_PRON and CURRENT_VERSE not in BP_HELD and (
    CURRENT_VERSE not in BP_HELD_NO_G7 or (G7 and CURRENT_VERSE in G7_RESOLVES))
LONE_WORD = os.environ.get("SEAM_LONE_WORD", "0") == "1"   # l.76: a lone interjection / address / function word
LONE_LOG = set()        # lone conjunctive adverbs and one-word verbs, logged for atu-method
HEAD_WEIGHT = os.environ.get("SEAM_HEAD_WEIGHT", "0") == "1"   # w75 group B: the those/such head as a weight
PART_WEIGHT = os.environ.get("SEAM_PART_WEIGHT", "0") == "1"   # w75 group B: the undecided participle as a weight
MIN_PEN = int(os.environ.get("SEAM_MIN_PEN", "3"))              # its size: a starting value [ours]
R7_PASSED_W74 = False   # set True only when R7 (or C5) passes w74 (b)'s 0.90 per opener
W48_NP = os.environ.get("SEAM_W48_NP", "0") == "1"           # w77: the phrase test for noun / PP members only
W48_MEMBER = os.environ.get("SEAM_W48_MEMBER", "0") == "1"   # w77: the hold weighs only the member broken off
# SEAM_W48_CLAUSE (default off; atu-method 2026-12-05, Omni 1:26): (a) a verbal member's clausal dependent is its own
# content in the w48 phrase test, the own-dependent +1 and a67; (b) a conjunct with its own subject leaves the w48 pool
W48_CLAUSE = os.environ.get("SEAM_W48_CLAUSE", "0") == "1"
_CLAUSAL_CONTENT = ("advcl", "xcomp", "ccomp")


def _nominal_coordination(k, by, kids):
    """The coordination k belongs to is nominal: its first conjunct is no verb, or is governed by a preposition (a gerund
    pair in a PP, "caught him in his lying and deceiving to destroy him", Alma 12:1; FW-SEAM-SA-SERIES: "a gerund in a PP
    is no member", Ether 12:3)."""
    r = k
    while (by[r].deprel or "").startswith("conj") and by[r].head and int(by[r].head) in by:
        r = int(by[r].head)
    return by[r].upos not in ("VERB", "AUX") or any(
        (by[c].deprel or "").split(":")[0] == "case" and by[c].upos == "ADP" for c in kids.get(r, []))


def _clausal_content(k, by, kids, on=None):
    """SEAM_W48_CLAUSE (a): a verbal member k has a clausal dependent of its own. Not a verb coordinated with a noun or
    inside a prepositional phrase: there the member is a gerund, a noun-phrase member, and has no clause of its own to
    carry (the gate's Alma 12:1 bar, 2026-12-05). on: the ids (id()) of the tokens on the line the member opens - a clausal
    dependent the layout has already given its own line (a participle clause's S-a seam) is not content the member's line
    carries (the gate of 2026-12-06, ledger GATE_20261206_ENGINE_MISREADS class (v): Hel 9:6 "and the servants ran / and told
    the people, / raising the cry of murder among them" - the +1 for "raising" split a 3 + 3 pair)."""
    return W48_CLAUSE and by[k].upos in ("VERB", "AUX") and not _nominal_coordination(k, by, kids) and any(
        (by[c].deprel or "").split(":")[0] in _CLAUSAL_CONTENT and (on is None or id(by[c]) in on) for c in kids.get(k, []))


def _verb_clausal(k, by, kids):
    """SEAM_CONJ_CLAUSE class (a): a verbal member k has a clausal dependent of its own (advcl / xcomp / ccomp) - its own
    content in w48's phrase test where a clause conjunct has left the coordination (_clausal_content's reading, not gated
    on SEAM_W48_CLAUSE there; Omni 1:26 "and continue in fasting and praying")."""
    return by[k].upos in ("VERB", "AUX") and any(
        (by[c].deprel or "").split(":")[0] in _CLAUSAL_CONTENT for c in kids.get(k, []))


def _cc_pair_holds(r, h, by, kids, whole=False):
    """SEAM_CONJ_CLAUSE class (a): FW-WT-PAIR (2) on the pair (r, h) a clause conjunct's leaving has left - each member
    within the bound (SEAM_PAIR_N, the shipped 6), counted whole (_member_words: subject, auxiliary, copula, subordinator
    included, the coordinator left out), and not two verbs that each carry an object, oblique or clausal complement (m107,
    V2: no motion exemption). whole (SEAM_W146's complement pair): each member counted by w131 (3) with w144 (a) - its own
    words, and every member nested under it, whole (_w144_whole_words: 1 Ne 4:28's second member is 13 words)."""
    bound = PAIR_N or 6
    verbal = lambda k: by[k].upos in ("VERB", "AUX") or any((by[c].deprel or "").split(":")[0] == "cop" for c in kids.get(k, []))
    both_compl = verbal(r) and verbal(h) and all(
        any((by[c].deprel or "").split(":")[0] in _COMPL for c in kids.get(m, [])) for m in (r, h))
    if whole:
        return not both_compl and _w144_whole_words(r, by, kids, h, False) <= bound and _w144_whole_words(h, by, kids) <= bound
    return not both_compl and _member_words(r, by, kids) <= bound and _member_words(h, by, kids) <= bound


# SEAM_W146 (default off): atu-nlp-wiki w146 (a), Stan 2026-12-06 "All are approved" (wiki session ae6672c8, verified by
# atu-method; audited cb837f4), carried into FW-SEAM-SA; ledger W140_COMPLEMENT_CONJUNCT, note of 2026-12-06. What a complement
# conjunct (w140 (a)) is: a conjunct inside a verb's object or indirect content (a that-, whether- or if-clause, an indirect
# request, a thought verb's content clause), with or without a repeated subordinator; a conjunct wholly inside one content
# clause counts. Two kinds stay clause conjuncts (S-a, w83): (1) an appended "and this / that" (+ be) + an adverbial (1 Ne 3:29,
# Mosiah 12:12, Mormon 5:15; Quirk §13.10 Note p.923); (2) a clause inside direct speech after a quotative frame, and a
# performative's content once the conjunct carries a direct-speech mark (behold, a vocative, an imperative, interrogative
# inversion, an interjection; Quirk §14.29 pp.1022-1023). Must-finds: Alma 60:12 S-a; Jacob 7:26, 3 Ne 18:32, 3 Ne 18:8
# complement conjuncts, their S-b breaks licensed on size.
# Parts (SEAM_W146_PARTS): def - the w146 reading of the complement conjunct (seam_probe.complement_conjunct's hook); app -
# exclusion (1)'s appended clause typed S-a, a clause conjunct (seam_probe.appended_clause, the one detector the remnant test
# shares; atu-method's sites Mosiah 10:13, 25:13, 25:18, Alma 7:11, 31:38, 49:27, 3 Ne 20:26, Ether 3:18); pair -
# FW-WT-PAIR at a complement conjunct's seam (w140 (a): "That seam is S-b ... and FW-WT-PAIR applies"), weighed as CONJ_CLAUSE
# class (a) weighs its pair (_cc_pair_holds, PAIR_PEN), each member counted whole (w144 (a))
W146 = os.environ.get("SEAM_W146", "0") == "1"
W146_PARTS = set(os.environ.get("SEAM_W146_PARTS", "def,app,pair").split(","))
W146_LOG = set()        # (verse, conjunct, reading)
W146_REMNANT_SKIP = set()   # (verse, band, line): an appended-clause line the remnant floor passed over (w166 (a))


def _w146_marked(k, by, kids):
    """w146 exclusion (2): the conjunct k carries a direct-speech mark - behold, a vocative, an imperative, interrogative
    inversion (_interrogative), an interjection (Quirk §14.29 pp.1022-1023; behold added by the wiki's analysis)."""
    ck = kids.get(k, [])
    if (by[k].lemma or "").lower() == "behold" or any(
            c < k and ((by[c].lemma or "").lower() == "behold" or by[c].upos == "INTJ") for c in ck):
        return True
    if any((by[c].deprel or "").split(":")[0] == "vocative" for c in ck):
        return True
    if "Mood=Imp" in (getattr(by[k], "feats", "") or ""):
        return True
    own = [c for c in ck if c < k and (by[c].deprel or "").split(":")[0] not in ("cc", "punct", "discourse")] + [k]
    return by[k].upos in ("VERB", "AUX") and _interrogative(by[k], min(own), by, kids)


def _w146_complement(k, by, kids):
    """SEAM_W146 part def (w146 (a)): the conjunct k is a complement conjunct - its coordination stands inside a verb's
    object or indirect content (the coordination's first member is the verb's object or complement clause, w140 (a), or the
    coordination is wholly inside such a clause); not an appended "and this" clause (exclusion (1)), not a clause inside
    direct speech after a quotative frame, not a performative's content carrying a direct-speech mark (exclusion (2)).
    a73's "it came to pass (that)" is no verb with its complement (as w140 (a) reads it)."""
    r = k
    while (by[r].deprel or "").startswith("conj") and by[r].head and int(by[r].head) in by:
        r = int(by[r].head)
    if r == k:
        return False
    tag = f"{by[k].form}/{k}"
    if sp.appended_clause(k, by, kids):
        W146_LOG.add((CURRENT_VERSE, tag, "exclusion (1): appended 'and this / that'"))
        return False
    c, seen = r, set()
    while True:
        if c in seen or not by[c].head or int(by[c].head) not in by:
            return False
        seen.add(c)
        g = int(by[c].head)
        rel = (by[c].deprel or "").split(":")[0]
        clausal = by[c].upos in ("VERB", "AUX") or any((by[j].deprel or "").split(":")[0] in ("cop", "mark", "nsubj")
                                                       for j in kids.get(c, []))
        # an xcomp is indirect content only as an indirect request - its verb has an object of its own ("commanded them to
        # …"); a catenative's xcomp ("began to come in upon his people, …, and while they were tending their flocks", Mosiah
        # 11:16) is no object or content clause, and the reading climbs past it (atu-method's W146 gate, 2026-12-06)
        request = rel == "xcomp" and any((by[j].deprel or "").split(":")[0] in ("obj", "iobj") for j in kids.get(g, []))
        if (rel == "ccomp" or request or (rel == "obj" and (c == r or clausal))) and by[g].upos in ("VERB", "AUX") \
                and not sp.frame_verb(g, by, kids):
            break
        c = g
    gv = by[g]
    subj = [by[j] for j in kids.get(g, []) if (by[j].deprel or "").startswith("nsubj") and int(by[j].id) < g]
    perf = (gv.lemma or "").lower() in SPEECH_VERBS and _performative_frame(gv, (subj[0].form or "").lower() if subj else "")
    if (gv.lemma or "").lower() in SPEECH_VERBS and not perf and _quote_root(c, by, kids):
        W146_LOG.add((CURRENT_VERSE, tag, f"exclusion (2): direct speech after '{gv.form}'"))
        return False
    if perf and _w146_marked(k, by, kids):
        W146_LOG.add((CURRENT_VERSE, tag, f"exclusion (2): a direct-speech mark in a performative's content ('{gv.form}')"))
        return False
    W146_LOG.add((CURRENT_VERSE, tag, f"complement conjunct ({by[c].deprel} of '{gv.form}')"))
    return True


# the running module sets the hook; a second import of this file (bar_audit, matrix_pass import seam_sim during calibration)
# leaves it, so the run's own CURRENT_VERSE tags the log
if W146 and "def" in W146_PARTS and sp.COMPLEMENT_W146 is None:
    sp.COMPLEMENT_W146 = _w146_complement
if W146 and "app" in W146_PARTS:
    sp.APPENDED_S_A = True


# The W48_CLAUSE re-gate (atu-method's two-lens gate, defect_classes_owed W48_CLAUSE_REACH B1-B5 and W131_PAIR_OR_NOR_COUNT,
# 2026-12-05), each default off:
# SEAM_PAIR_OWN_SUBJ (B1): the pair's guard (3) reads only the second conjunct's OWN subject (through a lone "behold", 2 Ne
#   27:3), not a subject inside a relative, purpose or content clause it carries ('went forth and began to preach … which the
#   Lord had given them', Alma 8:32; 17:34; 47:27). FW-SEAM-SA: "Every rule that reads the parse's coordination tests the
#   conjunct's own subject".
# SEAM_W131 (w131 (1)-(3), framework FW-WT-PAIR; B2): the pair rule takes or / nor as it takes and; whether … or is a pair (no
#   correlative bar exists in the engine for it, so (2) needs only (1)); the 6-word bound counts each member's own words.
# SEAM_PAIR_HOST (B3): the joined line may hold the pair's governor (3 Ne 6:4 'And they began again to prosper and to wax
#   great'), and a non-finite member of a complement pair is no S-a clause (l.25: "not a complement its verb ... requires").
# SEAM_W48_SERIES (B5): a conjunct with its own subject counts toward no series' three (FW-SEAM-SA, w83) and is no member of
#   FW-WT-SHAREDAUX's pair - independent of CONJ_CLAUSE, which still owns the S-a typing of the clause conjunct's own seam.
# SEAM_REMNANT_SIM (the gate's m37 (b) bars): the generator's single-remnant floor (bofm_decisions.remnant_join) applied to the
#   simulation's own lines, which re-split the generator's output without it (4 Ne 1:14 '/ and also the seventy and second
#   year').
PAIR_OWN_SUBJ = os.environ.get("SEAM_PAIR_OWN_SUBJ", "0") == "1"
W131 = os.environ.get("SEAM_W131", "0") == "1"
PAIR_HOST = os.environ.get("SEAM_PAIR_HOST", "0") == "1"
W48_SERIES = os.environ.get("SEAM_W48_SERIES", "0") == "1"
REMNANT_SIM = os.environ.get("SEAM_REMNANT_SIM", "0") == "1"
_PAIR_CC = ("and", "or", "nor")


def _subj_of(k, by, kids):
    return any((by[c].deprel or "").split(":")[0] in ("nsubj", "csubj", "expl") for c in kids.get(k, []))


def _conj_own_subject(h, by, kids):
    """SEAM_PAIR_OWN_SUBJ: the conjunct h has a subject of its own - on h, or on the clause a lone 'behold' carries
    ("but he awaketh and behold he is faint", 2 Ne 27:3; seam_probe.clause_conjunct's behold-through)."""
    if _subj_of(h, by, kids):
        return True
    if (by[h].lemma or "").lower() == "behold" and not any(
            (by[c].deprel or "").startswith(("nsubj", "obj")) for c in kids.get(h, [])):
        return any((by[c].deprel or "").split(":")[0] in ("parataxis", "ccomp", "conj", "advcl") and _subj_of(c, by, kids)
                   for c in kids.get(h, []))
    return False


def _cc_word(k, by, kids):
    """The coordinator (and / or / nor) a conjunct carries, else None."""
    for c in sorted(kids.get(k, [])):
        if (by[c].deprel or "") == "cc" and (by[c].form or "").lower() in _PAIR_CC:
            return (by[c].form or "").lower()
    return None


def _coord_group(h, by, kids):
    """SEAM_W131: the coordination h belongs to, read by its coordinators. One coordination repeats one coordinator; where
    every later conjunct carries its own and / or / nor and they differ, the conjuncts nest ("he that only believeth, or only
    hath cause to believe, and falleth into transgression", Alma 32:19: [believeth or hath] and falleth). The coordinator the
    chain carries most often spans it (its group is the first conjunct and every conjunct carrying it); a less frequent one
    nests: its run of adjacent conjuncts groups with the conjunct just before the run ("to speak …, and to establish …, and to
    explain things beyond, or to unfold the scriptures", Alma 12:1: or-group explain / unfold, and-group speak / establish /
    explain; "in sorceries, and in idolatry or idleness, and in babblings, and in envyings", Alma 1:32). On a tie the later
    coordinator spans and the earlier nests (Alma 32:19). `[ours]`: the nesting is read off the coordinators alone.
    Otherwise the whole chain (_chain).
    SEAM_W144 (w144 (a)) replaces the frequency-and-tie reading with nesting by cue (_w144_nest); a mixed chain no cue
    nests is read whole, so the pair rule does not fire across it, and it goes to review (W144_REVIEW)."""
    r, chain = _chain(h, by, kids)
    if not W131 or h == r:
        return r, chain
    later = [m for m in chain if m != r]
    words = [_cc_word(m, by, kids) for m in later]
    if W144 and len({w for w in words if w}) > 1 and h in later:
        if not all(words):          # an asyndetic member: no coordinator to nest by - read whole, listed for review
            W144_REVIEW.add((CURRENT_VERSE, "asyndetic", " ".join(by[m].form for m in chain)))
            return r, chain
        cue, nests = _w144_nest(r, chain, by, kids)
        if cue is None:
            W144_REVIEW.add((CURRENT_VERSE, "no cue", " ".join(by[m].form for m in chain)))
            return r, chain
        W144_LOG.add((CURRENT_VERSE, cue, "; ".join(" / ".join(by[m].form for m in g_) for _l, g_ in sorted(nests.items()))))
        for lead, grp in nests.items():
            if h in grp[1:]:
                return lead, grp
        nested = {m for grp in nests.values() for m in grp[1:]}
        return r, [m for m in chain if m not in nested]
    if not W144 and all(words) and len(set(words)) > 1 and h in later:
        cnt = {w: words.count(w) for w in words}
        top = max(cnt.values())
        major = next(w for w in reversed(words) if cnt[w] == top)
        n = later.index(h)
        w = words[n]
        if w == major:
            return r, [r] + [m for m, x in zip(later, words) if x == major]
        lo = n
        while lo > 0 and words[lo - 1] == w:
            lo -= 1
        hi = n
        while hi + 1 < len(later) and words[hi + 1] == w:
            hi += 1
        first = later[lo - 1] if lo > 0 else r
        return first, [first] + later[lo:hi + 1]
    return r, chain


# SEAM_W144 (default off; behind SEAM_W131): atu-nlp-wiki w144 (a), Stan 2026-12-06 "All are approved" (wiki session ae6672c8,
# verified by atu-method; audited cb837f4), carried into FW-WT-PAIR; ledger W131_PAIR_OR_NOR_COUNT, note of 2026-12-06. When and
# and or (or nor) mix in one chain, the nested group is one member, counted whole, nested by cue - a weight that is ours (w65).
# Cues, in order: (1) a correlative marks its coordination's left edge; (2) a repeated subordinator, preposition, "to", "where"
# or subject of its own opens a major conjoin, and a conjoin that shares it nests; (3) a restatement "or" nests with what it
# restates; (4) no cue: the pair rule does not fire across the chain, and the case goes to review. The frequency-and-tie
# heuristic is dropped. A member that m107 splits still counts whole at the higher pair (1 Ne 4:28: 13 words, no join).
# Cue (2) and cue (3)'s detection are the wiki's analysis; cue (3)'s precision is measured in 2-evidence/w144-w146-2026-12-06.md
W144 = os.environ.get("SEAM_W144", "0") == "1"
W144_REVIEW = set()     # (verse, why, chain): mixed chains no cue nests - read whole, the pair rule silent across them
W144_LOG = set()        # (verse, cue, groups): every mixed chain a cue nested
_CORREL = {"both": "and", "either": "or", "neither": "nor"}                  # Quirk §13.33-13.38: the correlative pairs
_RESTATE_OPEN = (("rather",), ("in", "other", "words"), ("that", "is"))       # Quirk §13.29 p.933, the reformulatory "or"
_CONTENT_POS = ("NOUN", "PROPN", "VERB", "ADJ")


def _w144_opener(m, by, kids):
    """w144 cue (2): what the conjoin m opens with, read on m's own dependents before its head - its first subordinator or
    "to" (mark), preposition (case) or "where"; else a subject of its own; None when it has none of them. The subordinator is
    read before the subject ("that they should easily overpower"), and a subject the parse hangs on the head from outside the
    conjoin (a copular frame's, "is the meaning of the word restoration to take …", Alma 41:12) does not hide it."""
    pre = [c for c in sorted(kids.get(m, [])) if c < m]
    for c in pre:
        rel, f = (by[c].deprel or "").split(":")[0], (by[c].form or "").lower()
        if rel in ("mark", "case") or (rel == "advmod" and f == "where"):
            return f
    if any((by[c].deprel or "").split(":")[0] in ("nsubj", "csubj", "expl") for c in pre):
        return "(subject)"
    return None


def _w144_restates(m, p, by, kids):
    """w144 cue (3): the "or" conjoin m restates p, the conjoin before it - its coordinator is followed by a reformulatory
    marker ("or rather", "or in other words", "or that is"; Quirk §13.29 p.933), the two heads share a lemma, or m's own words
    repeat a content word (noun, proper noun, verb, adjective) of p's own words (Alma 32:19 "only believeth, or only hath
    cause to believe"; "the land of Manti, or the city of Manti", Alma 56:14). The detection is the wiki's analysis, measured
    before use (2-evidence/w144-w146-2026-12-06.md): it misses a restatement with no shared word (Alma 12:1, Alma 37:42), and
    a parallel alternative that repeats its words reads as one ("what ye shall eat, or what ye shall drink")."""
    cc = next((c for c in sorted(kids.get(m, [])) if (by[c].deprel or "") == "cc"), None)
    if cc is not None:
        nxt = [(by[j].form or "").lower() for j in sorted(by) if j > cc and by[j].upos != "PUNCT"][:3]
        if any(tuple(nxt[:len(x)]) == x for x in _RESTATE_OPEN):
            return True
    if (by[m].lemma or "").lower() == (by[p].lemma or "").lower():
        return True
    content = lambda ids: {(by[j].lemma or "").lower() for j in ids if by[j].upos in _CONTENT_POS}
    return bool(content(_own_word_ids(m, by, kids, False)) & content(_own_word_ids(p, by, kids, False)))


def _w144_nest(r, chain, by, kids):
    """w144 (a): the nesting of a mixed and / or / nor chain (root r, members in text order) by the first cue that reads it -
    (cue, {lead: [lead, nested members ...]}), or (None, {}) when no cue does (cue (4): review)."""
    if not chain or chain[0] != r:
        return None, {}
    later = chain[1:]
    words = {m: _cc_word(m, by, kids) for m in later}
    # (1) a correlative (both / either / neither) marks its coordination's left edge: the members from it that carry its
    # coordinator are one group ("both of the Nephites and of the Lamanites, or of all them who …", 3 Ne 3:14)
    for x in chain:
        cor = next(((by[c].form or "").lower() for c in sorted(kids.get(x, [])) if c < x
                    and (by[c].deprel or "").startswith("cc") and (by[c].form or "").lower() in _CORREL), None)
        if cor is None:
            continue
        grp = [x]
        for m in chain[chain.index(x) + 1:]:
            if words.get(m) != _CORREL[cor]:
                break
            grp.append(m)
        if 2 <= len(grp) < len(chain):
            return "correlative", {x: grp}
    # (2) the first conjoin's opener, repeated, opens a major conjoin; a conjoin without it shares it and nests with the major
    # conjoin before it ("in sorceries, and in idolatry or idleness, and in babblings", Alma 1:32; "upon them, or upon the
    # king and his house", Alma 19:19). Only where the opener tells members apart: some repeat it, some do not, none opens
    # with another
    op_r = _w144_opener(r, by, kids)
    if op_r is not None:
        ops = {m: _w144_opener(m, by, kids) for m in later}
        rep = [m for m in later if ops[m] == op_r]
        if rep and len(rep) < len(later) and all(ops[m] in (None, op_r) for m in later):
            nests, lead = {}, r
            for m in later:
                if ops[m] == op_r:
                    lead = m
                else:
                    nests.setdefault(lead, [lead]).append(m)
            return "opener", nests
    # (3) every "or" conjoin restates the conjoin before it, and nests with it (Alma 32:19 "only believeth, or only hath
    # cause to believe, / and falleth")
    ors = [m for m in later if words[m] == "or"]
    if ors and all(_w144_restates(m, chain[chain.index(m) - 1], by, kids) for m in ors):
        nests, lead_of = {}, {}
        for m in ors:
            p = chain[chain.index(m) - 1]
            ld = lead_of.get(p, p)
            nests.setdefault(ld, [ld]).append(m)
            lead_of[m] = ld
        return "restatement", nests
    return None, {}


def _w144_nested(m, by, kids, outer=True):
    """w144 (a): the members nested under m, counted with it as one member at the higher pair - m's group in a mixed chain a
    cue nests, or (outer: m's own pair is above its coordination), for a conjunct with a subject of its own, the coordination
    it heads ("and that he had slain me and had sought to take away their lives also", 1 Ne 4:28: a member m107 splits
    counts whole)."""
    r, chain = _chain(m, by, kids)
    if r == m and outer and (by[m].deprel or "").startswith("conj"):
        return [x for x in chain if x != m]
    words = [_cc_word(x, by, kids) for x in chain if x != r]
    if len(chain) >= 3 and all(words) and len(set(words)) > 1:
        return _w144_nest(r, chain, by, kids)[1].get(m, [m])[1:]
    return []


def _w144_whole_words(m, by, kids, h=None, outer=True):
    """w144 (a) with w131 (3): a member's own words, whole, with every member nested under it (_w144_nested); h: the pair's
    second member, when m is the first (a dependent after it is shared, not m's own)."""
    own = _own_word_ids(m, by, kids, h is not None, h)
    for x in _w144_nested(m, by, kids, outer):
        if h is not None and x >= h:            # the pair's second member, or past it: not the first member's own
            continue
        own |= _own_word_ids(x, by, kids, False)
    return len(own)


def _nested_cc(pair_cc, nxt):
    """SEAM_W131: a later coordinator other than the pair's own (and / or / nor) opens the next level, not a hidden third
    member of the pair (Alma 32:19's '/ and falleth' after 'believeth, or only hath cause to believe')."""
    return W131 and pair_cc in _PAIR_CC and (nxt or "").lower() in _PAIR_CC and (nxt or "").lower() != pair_cc


def _quote_root(c, by, kids):
    """A direct quote hung on a speech verb: a ccomp / parataxis / obj clause with no complementizer (that, whether, if) -
    direct_quote's (3') complementizer test, read without its layout conditions."""
    return (by[c].deprel or "").split(":")[0] in ("ccomp", "parataxis", "obj") and (
        by[c].upos in ("VERB", "AUX") or any((by[j].deprel or "").split(":")[0] in ("cop", "aux", "nsubj") for j in kids.get(c, []))) \
        and not any((by[j].deprel or "") == "mark" and (by[j].form or "").lower() in ("that", "whether", "if")
                    for j in kids.get(c, []))


def _own_word_ids(m, by, kids, first, h=None):
    """SEAM_W131 (3) (framework FW-WT-PAIR, "What the 6 words count"): a member's own words, whole - subject, auxiliary,
    copula, subordinator included - never the parser's whole subtree. Left out: the coordinator (and any coordinator or
    discourse word hung on the member's head), the other members, a clause of its own the member carries (an adverbial or
    paratactic clause with a subject of its own: "shall look pale, / even as if death had come upon him", Hel 9:33), and a
    direct quote after a speech verb ("and cried, saying:" counts 2 words, Alma 31:26). For the first member, a dependent
    after the second member is shared, not its own. A shared subject hung on the first member counts there."""
    skip_rel = ("cc", "punct", "conj", "discourse")
    out, stack = {m}, [c for c in kids.get(m, []) if (by[c].deprel or "").split(":")[0] not in skip_rel
                       and not (first and h is not None and c > h)]
    while stack:
        j = stack.pop()
        rel = (by[j].deprel or "").split(":")[0]
        g = int(by[j].head) if by[j].head else None
        if rel == "parataxis" or (rel == "advcl" and _subj_of(j, by, kids)):
            continue
        if g in by and (by[g].lemma or "").lower() in SPEECH_VERBS and _quote_root(j, by, kids):
            continue
        out.add(j)
        stack += [c for c in kids.get(j, []) if (by[c].deprel or "").split(":")[0] not in ("punct",)
                  and not ((by[c].deprel or "").split(":")[0] == "conj" and j == m)]
    return {j for j in out if by[j].upos != "PUNCT"}


def _own_subject_raw(k, by, kids):
    """The test under _own_subject, without its switch (SEAM_W48_SERIES reads it too)."""
    r = k
    while (by[r].deprel or "").startswith("conj") and by[r].head and int(by[r].head) in by:
        r = int(by[r].head)
    in_rel = (by[r].deprel or "").split(":")[0] == "acl"
    def opens_member(c):
        before = [j for j in by if j < c and by[j].upos != "PUNCT" and by[j].head and int(by[j].head) == k
                  and (by[j].deprel or "").split(":")[0] != "cc"]
        return not before
    for c in kids.get(k, []):
        if (by[c].deprel or "").split(":")[0] in ("nsubj", "expl"):
            if in_rel and by[c].upos == "PRON" and opens_member(c):
                continue
            return True
    return False


def _own_subject(k, by, kids):
    """SEAM_W48_CLAUSE (b): a conjunct with its own subject is a clause conjunct, not a series member. A relative clause's
    conjunct is not: its subject is the relative word that opens it (\"any who were naked, or that were hungry\", Alma
    1:30) - the coordination's first conjunct is an adnominal clause (acl) and the subject is a pronoun opening the member."""
    return W48_CLAUSE and _own_subject_raw(k, by, kids)


def _series_clause(k, by, kids):
    """SEAM_W48_SERIES (B5): a conjunct with its own subject counts toward no series' three and is no member of a pair under
    one auxiliary (FW-SEAM-SA, w83), read whatever CONJ_CLAUSE says. The test is w83's own (seam_probe.clause_conjunct: a
    real, finite subject opening the conjunct; w140 (a)'s complement conjuncts and class (a)'s shared-argument conjuncts are
    no clause conjuncts) - FW-SEAM-SA: "Every rule that reads the parse's coordination tests the conjunct's own subject". The
    gate of 2026-12-06 (ledger GATE_20261206_ENGINE_MISREADS) found the raw own-subject test (_own_subject_raw) taking out of
    the series conjuncts CONJ_CLAUSE does not type S-a, so the seam lost the series weight and stayed a phrase seam: a series
    of complement clauses joined unlike (Alma 31:37 "what they should eat, / or what they should drink, or what they should
    put on"; 3 Ne 19:2's three that-clauses), and a gapped conjoin's sister series lost (2 Ne 17:8 "and the head of Damascus,
    Rezin", Mosiah 21:9 "and the brothers for their brethren" joined)."""
    return W48_SERIES and sp.clause_conjunct(k, by, kids)


_NOT_REMNANT = {"also", "even"}   # FW-TEST-FWD's own words: "an additive or focusing particle (also, even ...) ... are not remnants"


def _two_remnants_sim(t, s):
    """bofm_decisions.remnant_join's _two_remnants, on the simulation's tokens: a bare noun phrase carrying its own
    prepositional phrase (not an of-genitive) or adverb is two remnants of a gapped clause (Moroni 9:8). UD's orphan is
    a second remnant by definition (Moroni 9:8 on the live parse: flesh orphan>children). An additive or focusing particle
    or a negator is no remnant (FW-TEST-FWD; "and also the seventy and second year", 4 Ne 1:14)."""
    ks = [x for x in s if x.head and int(x.head) == int(t.id)]
    # a subject, object or orphan of its own is a second remnant whatever else the conjunct carries ("and their queens thy
    # nursing mothers", 2 Ne 6:7; the verbless "and this because of the hardness of their hearts", Mosiah 13:32)
    if any((x.deprel or "").split(":")[0] in ("orphan", "nsubj", "csubj", "expl", "obj", "iobj", "xcomp") for x in ks):
        return True
    if any((x.deprel or "") == "case" for x in ks):
        return False
    for x in ks:
        if (x.deprel or "").startswith("advmod") and ((x.form or "").lower() in _NOT_REMNANT or x.upos == "PART"):
            continue
        if (x.deprel or "").split(":")[0] in ("nmod", "obl", "advmod"):
            cs = [c for c in s if c.head and int(c.head) == int(x.id) and (c.deprel or "") == "case"]
            if (x.deprel or "").startswith("advmod") or (cs and (cs[0].form or "").lower() != "of"):
                return True
    return False


def _gapped_remnant(t, s):
    """The conjunct t is the remnant of a gapped clause, not a member of a phrase coordination: UD promotes the remnant to a
    conjunct of the verb itself ("passed away, and also the seventy and second year", 4 Ne 1:14), or the verb of the first
    conjunct's clause stands between that conjunct and t ("many women and children had been slain with the sword, and also
    many of their flocks", Alma 3:2). A conjunct of a phrase with no verb between ("he beheld the garments and also the
    sword", 1 Ne 4:21; Mosiah 18:2), or of a copular predicate, is a phrase member, left to m84 and w48."""
    by_ = {int(x.id): x for x in s}
    r0 = int(t.id)
    # up through conjuncts that are no clause of their own (a run of remnants), stopping at one with a subject, copula or
    # auxiliary ("but it shall be for the sending forth of oxen, and the treading", 2 Ne 17:25: treading is sending's)
    own_clause = lambda k: any(x.head and int(x.head) == k and (x.deprel or "").split(":")[0] in ("nsubj", "expl", "cop", "aux")
                               for x in s)
    while (by_[r0].deprel or "").startswith("conj") and by_[r0].head and int(by_[r0].head) in by_ and \
            (r0 == int(t.id) or not own_clause(r0)):
        r0 = int(by_[r0].head)
        if own_clause(r0):
            break
    # (a copular predicate's conjunct is a coordinated predicate phrase - "were in a lost / and in a fallen state", 1 Ne
    # 10:6 - left to the member rules like any phrase)
    # the verb heads a clause of its own - a subject or an auxiliary - not a gerund or participle phrase whose noun conjunct
    # is a list member ("for the sending forth of oxen, and the treading of lesser cattle", 2 Ne 17:25; "persecuting, lying,
    # …, and murdering, and all manner of wickedness", Alma 1:32)
    def clause_verb(k):
        # finite: a subject, or a finite auxiliary (not "being lifted up", Alma 1:32)
        return by_[k].upos == "VERB" and any(x.head and int(x.head) == k and (
            (x.deprel or "").split(":")[0] in ("nsubj", "expl")
            or ((x.deprel or "").split(":")[0] == "aux" and (x.form or "").lower() in sp.FINITE_AUX)) for x in s) \
            and not any(x.head and int(x.head) == k and (x.deprel or "").split(":")[0] == "cop" for x in s)
    if clause_verb(r0):
        return True
    g0 = int(by_[r0].head) if by_[r0].head else 0
    return g0 in by_ and r0 < g0 < int(t.id) and clause_verb(g0)


def remnant_floor(v, out):
    """SEAM_REMNANT_SIM - framework FW-TEST-FWD / m37 (b): "a single remnant is a coordinated phrase, not a closed clause"
    (1 Ne 4:21 "and also the sword girded about my loins"). The generator joins such a line (bofm_decisions.remnant_join);
    the simulation re-splits the generator's lines and never applied it. Same test: a line that opens with and / or / nor,
    has no verb of its own, and hangs on the verse only by conjuncts of words on earlier lines, not two remnants, joins the
    line before (4 Ne 1:14 "passed away, / and also the seventy and second year"). Additive particles (also, even) are no
    remnants (they hang inside the line)."""
    if len(out) < 2:
        return out
    starts, acc = [], 0
    for ln in out:
        starts.append(acc); acc += len(al(ln))
    sent_of = {id(t): s for s in v.sents for t in s}
    L, S = list(out), list(starts)
    li = len(L) - 1
    while li >= 1:
        a = S[li]
        b = S[li + 1] if li + 1 < len(S) else acc
        lt = v.toks(a, b)
        words = [t for t in lt if t.upos != "PUNCT"]
        ok = bool(words) and (words[0].form or "").lower() in _PAIR_CC and not any(
            t.upos in ("VERB", "AUX") and (t.deprel or "").split(":")[0] not in ("case", "mark", "fixed") for t in lt)
        if ok:
            ids = {id(t) for t in lt}
            tops = []
            for t in words:
                s = sent_of[id(t)]
                by_ = {int(x.id): x for x in s}
                hd = by_.get(int(t.head)) if t.head else None
                if (hd is None or id(hd) not in ids) and (t.deprel or "").split(":")[0] not in ("cc", "punct", "discourse"):
                    tops.append((t, hd, s))
            # SEAM_W146 (w166 (a), FW-TEST-FWD: "It is not gapping, so the remnant rule neither admits nor bars it"): a line
            # that is a w146-typed appended clause ("and that eternally,", Ether 3:14) is no remnant line - the remnant count
            # never runs on it; FW-RBAR-FLOOR and the ordinary weights decide its seam
            if W146 and "app" in W146_PARTS and tops and any(
                    sp.appended_clause(int(t.id), *sp._tree(s)[:2]) for t, hd, s in tops if t.id and str(t.id).isdigit()):
                W146_REMNANT_SKIP.add((CURRENT_VERSE, CURRENT_BAND, L[li].strip()))
                tops = []
            if tops and all((t.deprel or "").split(":")[0] == "conj" and hd is not None and id(hd) in v.off and v.off[id(hd)] < a
                            and _gapped_remnant(t, s) and not _two_remnants_sim(t, s) for t, hd, s in tops):
                REMNANT_SIM_LOG.add((CURRENT_VERSE, L[li]))
                L[li - 1:li + 1] = [L[li - 1].rstrip() + " " + L[li].lstrip()]
                del S[li]
        li -= 1
    return L


REMNANT_SIM_LOG = set()

# SEAM_M107_SPLIT (default off; atu-method's CONJ_CLAUSE gate 2026-12-05, class (b): "m107's split is missing from the pair
# weight's path"). FW-WT-PAIR: "Two verbs that each carry an object, oblique or clausal complement still split (m107, Stan's
# reading; Mosiah 18:16)" and "m107 splits whatever the coordinator". The engine enforced it only as pair_site's refusal to
# JOIN; a pair the layout's own scoring left on one line (below the threshold, e.g. once CONJ_CLAUSE takes a clause conjunct
# out of the series and its +1 goes) stayed joined. This pass splits it after the layout, where the seam is licensed and no
# bar or floor refuses it (score is not None). Not where FW-WT-SHAREDAUX's pair holds (Stan's Mosiah 18:10 "that ye will
# serve him and keep his commandments", known-good).
M107_SPLIT = os.environ.get("SEAM_M107_SPLIT", "0") in ("1", "both")
# the read-aloud band by default: m107 is Stan's reading of read-aloud lines (Mosiah 18:16), and the silent band joins such
# pairs by design (measured: in silent the split reaches 450 verses, +464 breaks); SEAM_M107_SPLIT=both measures it there too
M107_BANDS = {"oral", "silent"} if os.environ.get("SEAM_M107_SPLIT") == "both" else {"oral"}
M107_LOG = set()
_M107_CC = ("and", "or", "nor", "but")


def _m107_site(by, kids, span, i, tys):
    """The seam before i opens the second member of an m107 pair: exactly two verbal members under one coordination (a
    conjunct with its own subject is a clause, no member), joined by and / or / nor / but, each carrying its own object,
    oblique or clausal complement; a copular predicate counts as verbal ("thou didst hear my cries, / and wast angry with
    mine enemies", Alma 33:10)."""
    if i not in by:
        return False
    h = _unit_head_of(i, by, kids, span)[0]
    if h is None or not (by[h].deprel or "").startswith("conj") or _subj_of(h, by, kids):
        return False
    if not any((by[c].deprel or "") == "cc" and (by[c].form or "").lower() in _M107_CC for c in kids.get(h, [])):
        return False
    first = min(j for j in range(span[h][0], span[h][1] + 1) if j in by and by[j].upos != "PUNCT")
    if first != i:
        return False
    r, chain = _chain(h, by, kids)
    chain = [m for m in chain if not (CONJ_CLAUSE and m != r and sp.clause_conjunct(m, by, kids))]
    if len(chain) != 2 or chain[1] != h:
        return False
    verbal = lambda m: by[m].upos in ("VERB", "AUX") or any((by[c].deprel or "").split(":")[0] == "cop" for c in kids.get(m, []))
    if not (verbal(r) and verbal(h)):
        return False
    lo_h = min(span[h][0], i)
    compl = lambda m, lim: any((by[c].deprel or "").split(":")[0] in _COMPL and c < lim for c in kids.get(m, []))
    if not (compl(r, lo_h) and compl(h, 10 ** 6)):
        return False
    if CURRENT_VERSE in V2_HELD:
        return False
    # w141 (a) (FW-WT-PAIR, m131 ruled 2026-12-05): inside a purpose / lest / except frame m107 does not act - the size rule
    # (2) decides, on the members' own words: split only when a member is past the bound. Read before SHAREDAUX: in the frame
    # the size rule decides (Alma 58:15 8+2 and Mormon 5:24 16+4 split, though each is a shared-modal pair with a back-reference)
    if _w141_frame(r, h, by, kids):
        n1 = len(_own_word_ids(r, by, kids, True, h))
        n2 = len(_own_word_ids(h, by, kids, False))
        return n1 > (PAIR_N or 6) or n2 > (PAIR_N or 6)
    # FW-WT-SHAREDAUX's pair keeps its join (Stan's Mosiah 18:10), its member count read with clause conjuncts out (the
    # w83 count; Mosiah 27:7 "did visit them and prosper them, and they became")
    if pair_modal(by[h], tys, by, kids, clause_out=True):
        return False
    return True


W141 = os.environ.get("SEAM_W141", "0") == "1"   # W141_PURPOSE_PAIR_JOIN: in the frame, the pair join's size rule decides
_W141_SIX = {"can", "could", "may", "might", "should", "would", "canst", "couldst", "mayest", "mightest", "shouldst", "wouldst"}
_W141_FUT = {"will", "shall", "wilt", "shalt"}
_W141_OPERATOR = (set(sp.FINITE_AUX) - {"be"}) | set(MODAL_DO)


# (book, (c, v), second member's form, in the w141 frame, an m107 site) - Mosiah 2:4's "rejoice" carries no complement, so
# it is no m107 site at all; it splits on size through the pair rule declining (4+8)
W141_ANCHORS = (("1nephi", (4, 36), "destroy", True, False), ("alma", (26, 25), "destroy", True, False),
                ("mormon", (5, 22), "turn", True, False), ("mosiah", (2, 4), "filled", True, False),
                ("alma", (58, 15), "kill", True, True), ("alma", (44, 14), "depart", True, True),
                ("mormon", (5, 24), "tear", True, True), ("mosiah", (19, 29), "seek", False, True),
                ("mosiah", (18, 16), "filled", False, True))


def w141_sites_(get, bk, cv, second):
    """(in the w141 frame, an m107 site, pair_site) for the pair whose second member is `second` (calibration)."""
    for s_ in get(bk, cv)[1]:
        by_, kids_, span_ = sp._tree(s_)
        for k_, t_ in sorted(by_.items()):
            if (t_.deprel or "") == "cc" and t_.head and int(t_.head) in by_ and (by_[int(t_.head)].form or "") == second:
                h_ = int(t_.head)
                r_ = _chain(h_, by_, kids_)[0]
                globals()["CURRENT_VERSE"] = f"{bk} {cv[0]}:{cv[1]}"
                try:
                    return (_w141_frame(r_, h_, by_, kids_), _m107_site(by_, kids_, span_, k_, {"S-b"}),
                            pair_site(by_, kids_, span_, k_))
                finally:
                    globals()["CURRENT_VERSE"] = None
    raise AssertionError(f"calibration: w141 - {bk} {cv}: no pair onto '{second}'")


def _w141_frame(r, h, by, kids):
    """w141 (a) (FW-WT-PAIR; atu-nlp-wiki, Stan 2026-12-05; m131): the pair r / h stands in a that, so that, in order that,
    lest, except or for fear that clause (that-forms only as an adverbial clause, the purpose clause), or a purpose to-clause
    with one to; the clause has a modal from {can, could, may, might, should, would} - lest, except and for fear that also
    take will, shall, wilt, shalt (w141 row amended, Quirk p.1108) - or none; and the second member repeats no subject or
    operator, has no negation of its own and keeps its tense. Read from the clause's own mark (with its fixed / advmod
    words) and aux. 1 Ne 4:36 "lest they should pursue us and destroy us"; Alma 58:15 "except they should come out …"."""
    k = r
    while k in by:
        ks = kids.get(k, [])
        rel = lambda c: (by[c].deprel or "").split(":")[0]
        marks = [c for c in ks if rel(c) == "mark"]
        words = set()
        for m in marks:
            words.add((by[m].form or "").lower())
            words |= {(by[x].form or "").lower() for x in kids.get(m, []) if rel(x) in ("fixed", "advmod", "case")}
        words |= {(by[c].form or "").lower() for c in ks if rel(c) == "advmod" and (by[c].form or "").lower() == "so"
                  and any(c < m for m in marks)}
        subj = any(rel(c) in ("nsubj", "csubj", "expl") for c in ks)
        if marks or subj:
            break
        # the gate of 2026-12-06 (ledger GATE_20261206_ENGINE_MISREADS class (vii), Mosiah 23:14 "except he be a man of God,
        # walking in his ways / and keeping his commandments"): the frame's modal governs the frame clause's own predicate, or a
        # verb it requires (xcomp); a participle or relative clause on a word of the frame clause (acl / advcl) is a clause of
        # its own - w86's participle seam - and its pair is no pair of the frame (FW-WT-PAIR "never acts at a clause seam")
        if rel(k) in ("acl", "advcl"):
            return False
        if not by[k].head or int(by[k].head) not in by:
            return False
        k = int(by[k].head)
    else:
        return False
    adverbial = (by[k].deprel or "").split(":")[0] == "advcl"
    if words & {"lest", "except"} or {"for", "fear", "that"} <= words:
        allowed = _W141_SIX | _W141_FUT
    elif "that" in words and adverbial:
        allowed = _W141_SIX
    elif "to" in words and adverbial and not subj:
        allowed = _W141_SIX
        if any((by[c].deprel or "") == "mark" and (by[c].form or "").lower() == "to" for c in kids.get(h, [])):
            return False                                          # a second "to": two purposes, not one
    else:
        return False
    mods = [(by[c].form or "").lower() for c in kids.get(k, []) if (by[c].deprel or "").split(":")[0] == "aux"
            and (by[c].form or "").lower() in (MODAL_DO | _W141_FUT) - {"do"}]
    if any(m not in allowed for m in mods):
        return False
    hk = kids.get(h, [])
    if any((by[c].deprel or "").split(":")[0] in ("nsubj", "csubj", "expl") for c in hk):
        return False                                              # repeats a subject
    if any((by[c].deprel or "").split(":")[0] == "aux" and (by[c].form or "").lower() in _W141_OPERATOR for c in hk):
        return False                                              # repeats an operator
    if any((by[c].form or "").lower() in ("not", "never") or ((by[c].deprel or "") == "advmod" and by[c].upos == "PART")
           for c in hk) or any((by[c].form or "").lower() == "nor" for c in hk):
        return False                                              # a negation of its own
    base = lambda x: (x.form or "").lower() == (x.lemma or "").lower()
    ing = lambda x: (x.form or "").lower().endswith("ing")
    if (base(by[r]) != base(by[h]) or ing(by[r]) != ing(by[h])) and not any(
            (by[c].deprel or "") == "aux:pass" for c in hk):
        return False                                              # changes its tense (a passive "be filled" keeps it)
    return True


def m107_split(v, out):
    """SEAM_M107_SPLIT: split each line at an m107 site inside it, where the seam is licensed and not barred."""
    res, acc = [], 0
    for ln in out:
        a, b = acc, acc + len(al(ln)); acc = b
        cur, base = ln, a
        for o, tys, s, i in sorted(v.cands, key=lambda c: c[0]):
            if not (base < o < b) or "S-a" in tys:
                continue
            by, kids, span = sp._tree(s)
            if not _m107_site(by, kids, span, i, tys):
                continue
            if score(v, base, o, b, tys, s, i)[0] is None:
                continue
            spl = sp_split(cur, o - base)
            if spl is None:
                continue
            res.append(spl[0]); cur, base = spl[1], o
            M107_LOG.add((CURRENT_VERSE, CURRENT_BAND, o))
        res.append(cur)
    return res


def _frame_tail_runs_on(out, sents):
    """Does a line hold the tail of a fronted frame (an obl / advcl before its clause's verb, begun on an earlier
    line) together with the start of that clause's own core (its subject or verb)?"""
    v = Verse(out, sents)
    starts, acc = [], 0
    for ln in out:
        starts.append(acc); acc += len(al(ln))
    line_of = lambda t: max(k for k in range(len(out)) if starts[k] <= v.off[id(t)])
    for s in sents:
        by, kids, span = sp._tree(s)
        for h, t in by.items():
            if id(t) not in v.off:
                continue
            core = [t] + [by[k] for k in kids[h] if (by[k].deprel or "").startswith(("nsubj", "aux"))]
            for f in kids[h]:
                if (by[f].deprel or "").split(":")[0] not in ("obl", "advcl") or span[f][1] >= h:
                    continue
                ws = [by[j] for j in range(span[f][0], span[f][1] + 1) if j in by and id(by[j]) in v.off and by[j].upos != "PUNCT"]
                if not ws:
                    continue
                first, last = line_of(ws[0]), line_of(ws[-1])
                core_lines = {line_of(c) for c in core if id(c) in v.off}
                if first < last and last in core_lines:
                    return True
    return False


R7_EVER = set()


def _simulate_r7(lines, sents, band):
    if AICTP_JOIN:
        lines = aictp_join(lines)
    v = Verse(lines, sents)
    forbid = set()
    R7_NO.clear()
    R7_EVER.clear()
    for _round in range(8):
        R7_HELD.clear()
        out, added, offs = _simulate_once(v, lines, band, forbid)
        r7bad = r7_failures(v, out) if R7INF else []
        if r7bad:
            R7_NO.update(r7bad)
            continue
        bad = bc_failures(v, out, offs) if BC else []
        if not bad:
            res_ = w84_alike(v, pair_join(v, m107_split(v, out) if (M107_SPLIT and band in M107_BANDS) else out))
            return (remnant_floor(v, res_) if REMNANT_SIM else res_), added
        BC_LOG.extend(bad); forbid |= set(bad)
    return out, added


W84_COORD = os.environ.get("SEAM_W84_COORD", "0") == "1"   # w84 (2)'s measured coordinator weight
W84_JOIN_ONLY = os.environ.get("SEAM_W84_JOIN_ONLY", "0") == "1"   # measured: alike only ever joins (the split choice ran Skousen 215/403)
W84_ALIKE_LOG = []


def _w84_short(m, by, kids):
    """A member that cannot take a line of its own (w48's all-or-none, with l.45's count): under 3 words, or a nominal
    member with no phrase of its own (a possessive or determiner is none)."""
    def words(k, seen=()):
        return (by[k].upos != "PUNCT") + sum(words(c, seen + (k,)) for c in kids.get(k, []) if c not in seen
                                             and (by[c].deprel or "").split(":")[0] != "conj")
    if words(m) < MIN_SIDE:
        return True
    nominal = by[m].upos in ("NOUN", "PROPN", "PRON", "NUM") or any((by[c].deprel or "") == "case" for c in kids.get(m, []))
    return nominal and not any((by[c].deprel or "").split(":")[0] in ("nmod", "amod", "acl", "obl", "obj", "nummod", "compound")
                               and (by[c].deprel or "") != "nmod:poss" for c in kids.get(m, []))


def w84_alike(v, out):
    """SEAM_W84 part alike (w84 (2); framework D4, atu-method 2f00e34): a series of three or more is laid out alike - a
    line per member (the first member staying with its head) or the whole list on one line, never a partial split
    (1 Ne 3:22 "our gold, / and our silver, / and our precious things" against 2:4, 2:11, 3:24's other layouts). The size
    weights and w48's all-or-none choose: a member that cannot take a line (_w84_short) keeps the whole list on one line;
    otherwise every member seam is taken, only where licensed and unbarred (else the list joins). SEAM_W84_COORD: "and"
    before every member leans to one line, asyndeton to a line each (measured beside)."""
    if "alike" not in W84_PARTS or len(out) < 2:
        return out
    out = list(out)
    for s_ in v.sents:
        by, kids, span = sp._tree(s_)
        seen = set()
        for hh in sorted(by):
            for c in kids.get(hh, []):
                if not (by[c].deprel or "").startswith("conj"):
                    continue
                ser = _w84_series(c, hh, by, kids)
                if len(ser) < 3 or tuple(ser) in seen:
                    continue
                seen.add(tuple(ser))
                seams = []
                for m in ser[1:]:
                    toks = [j for j in range(span[m][0], span[m][1] + 1) if j in by and by[j].upos != "PUNCT"]
                    if toks and id(by[toks[0]]) in v.off:
                        seams.append((v.off[id(by[toks[0]])], m))
                if len(seams) != len(ser) - 1:
                    continue
                starts, acc = [], 0
                for ln in out:
                    starts.append(acc); acc += len(al(ln))
                broken = [o in starts for o, _m in seams]
                if not any(broken):
                    continue
                short = any(_w84_short(m, by, kids) for m in ser)
                poly = all(any((by[x].deprel or "") == "cc" for x in kids.get(m, [])) for m in ser[1:])
                join = poly if W84_COORD else short
                if all(broken):
                    # a line per member is alike too - but w48's all-or-none: a member that cannot take a line holds the
                    # whole list (1 Ne 3:24 "our gold, / and our silver, / and all our precious things")
                    if not join:
                        continue
                    new = _w84_apply(v, out, starts, acc, seams, True, s_)
                elif W84_JOIN_ONLY:
                    new = _w84_apply(v, out, starts, acc, seams, True, s_) if join else None
                else:
                    new = _w84_apply(v, out, starts, acc, seams, join, s_) or _w84_apply(v, out, starts, acc, seams, not join, s_)
                if new:
                    W84_ALIKE_LOG.append((CURRENT_VERSE, CURRENT_BAND, "join" if new[1] else "split"))
                    out = new[0]
    return out


def _w84_apply(v, out, starts, total, seams, join, s_):
    """Join every member seam (no joined line past OUTER) or split at every member seam (each licensed, unbarred);
    (new lines, join) or None when it cannot be done."""
    if join:
        res = list(out)
        for o, _m in sorted(seams, reverse=True):
            if o in starts:
                j = starts.index(o)
                res[j - 1:j + 1] = [res[j - 1] + " " + res[j]]
                starts = starts[:j] + starts[j + 1:]
        if any(len(re.findall(r"[\w'-]+", ln)) > OUTER for ln in res):
            return None
        return res, True
    res, st = list(out), list(starts)
    for o, _m in sorted(seams, reverse=True):
        if o in st:
            continue
        j = max(k for k, x in enumerate(st) if x < o)
        a = st[j]; b = st[j + 1] if j + 1 < len(st) else total
        c = [(ty, s2, i2) for oo, ty, s2, i2 in v.cands if oo == o]
        if not c or score(v, a, o, b, *c[0])[0] is None:
            return None
        left, right = _split_text_at(res[j], o - a)
        if not left or not right:
            return None
        res[j:j + 1] = [left, right]
        st = st[:j + 1] + [o] + st[j + 1:]
    return res, False


def bc_failures(v, out, offs):
    """Offsets of ADDED breaks whose new line fails backward containment at reach BC_REACH."""
    starts, acc = [], 0
    for ln in out:
        starts.append(acc); acc += len(al(ln))
    ends = starts[1:] + [acc]
    bad = []
    for j in range(1, len(out)):
        if starts[j] not in offs:
            continue
        k0 = j - BC_REACH
        if k0 < 0:
            continue                    # the reach runs past the verse start: the context is not here
        if bc_fails(v, starts[k0], starts[j], ends[j]):
            bad.append(starts[j])
    return bad


def _simulate_once(v, lines, band, forbid):
    BROKEN_SERIES.clear()
    out, added, acc, offs = [], [], 0, set()
    for ln in lines:
        a, b = acc, acc + len(al(ln)); acc = b
        FORBID.clear(); FORBID.update(forbid)
        pieces = split_line(v, a, b, band)
        cur, base = ln, a
        for (pa, pb, info) in pieces[1:]:
            spl = sp_split(cur, pa - base)
            if spl is None:
                if (CURRENT_VERSE, cur, pa - base) not in SPLIT_DROPS:   # unique: a re-layout round re-finds it
                    SPLIT_DROPS.append((CURRENT_VERSE, cur, pa - base))     # A1: never silent - counted and reported
                continue
            out.append(spl[0]); cur, base = spl[1], pa
            added.append((spl[1].split(" ")[0], info)); offs.add(pa)
        out.append(cur)
    return out, added, offs


SPLIT_DROPS = []      # A1 (atu-method, a68 over-merge audit): chosen breaks the layout could not take
DASH_SPLIT = os.environ.get("SEAM_DASH_SPLIT", "0") == "1"
CURRENT_VERSE = None  # "book c:v" while the main loop lays a verse out (None in probes)
# atu-method's two-lens verdict on SEAM_DASH_SPLIT (2026-12-03): these verses keep their published lines (m41)
# until their class is fixed or ruled - each released when its class is. Listed in the build report.
DASH_HELD = {
    "alma 32:26": "barred fragment hidden by a misparse (indirect 'that it was' cut from 'said')",
    "alma 42:19": "barred fragment hidden by a misparse ('law' cut from its content)",
    "alma 42:1": "open relative / participle the engine must not split (l.66); typed S-h, bypassing the check",
    "enos 1:23": "open relative / participle the engine must not split (l.66)",
    "alma 11:25": "inherited: isolates a line whose other edge is a published barred break (m104 fronted object)",
    "alma 22:27": "inherited: isolates a line whose other edge is a published barred break (m40 subject cut)",
    "3nephi 6:17": "inherited: isolates a line whose other edge is a published barred break (headless free relative)",
    "alma 52:19": "wiki, class C",
    "2nephi 29:1": "trailing PP given D3b by a misparse (w54)",
}
# Released as wiki-ruled REVIEWED CASES (atu-nlp-wiki 1082a79, Quirk §17.26 / §17.68 / App. III.26), not by a
# rule - "already identified head" is not a detector; a general class-C release waits on one scored under w74:
#   jacob 3:5, jacob 6:1, enos 1:13 - class C: a nonrestrictive appositive clause after an identified head (S-c)
#   alma 47:32, alma 56:3          - class F: an anacoluthon's hanging subject has no verb for m105 to bind


def sp_split(line, rel):
    """Split a line at alnum offset rel on a word boundary. With SEAM_DASH_SPLIT (A1), a break chosen inside a
    dash-joined token ("saying--Repent", Alma 8:29) splits at the dash, the dash ending the first line as the
    edition writes it ("borne--"). Returns None only where neither is possible."""
    import matrix_pass as mp
    r = mp._split_at(line, rel)
    if r is not None or not DASH_SPLIT or CURRENT_VERSE in DASH_HELD:
        return r
    acc = 0
    for m in re.finditer(r"\S+", line):
        w = m.group(); wl = len(al(w))
        if acc < rel < acc + wl and "--" in w:
            parts, off = w.split("--"), acc
            for k, part in enumerate(parts[:-1]):
                off += len(al(part))
                if off == rel:
                    cut = m.start() + len("--".join(parts[:k + 1])) + 2
                    return line[:cut].rstrip(), line[cut:].lstrip()
        acc += wl
    return None


# Stan's own lines (atu-nlp-wiki session ae6672c8; readers-bofm a19 sheet; this repo's sessions)
# Stan's own lines, as the OPENING WORDS of each line he starts inside the published line (matched
# on those words, not on a first word alone: "and death of Christ" is not "and his resurrection" -
# a first-word match overstated Mosiah 18:2 as 2 of 3, corrected 2026-12-02)
ANCHORS_SPLIT = {("1nephi", (19, 10)): [
                     ["according to the words of the angel", "as a man", "to be lifted up", "and to be crucified",
                      "and to be buried", "which he spake", "which should be a sign", "more especially given"],
                     ["according to the words of the angel", "as a man", "to be lifted up",
                      "according to the words of zenock", "and to be crucified", "according to the words of neum",
                      "and to be buried", "according to the words of zenos", "which he spake",
                      "which should be a sign", "more especially given"]],
                 ("mosiah", (18, 2)): [["and the redemption", "which was to be brought", "and his resurrection"]],
                 ("mosiah", (18, 4)): [["having received its name", "being in the borders", "having been infested"]],
                 # a63 (a), Stan's own layout: "And I, / even I, whom ye call your king, / am no better ..."
                 ("mosiah", (2, 26)): [["am no better"]],
                 # Stan's own lines, 2026-12-02: "... in all places that ye may be in, / even until death,"
                 ("mosiah", (18, 9)): [["even until death"]],
                 # his 2026-12-02 break "... being baptized in the name of the Lord, / as a witness before him ..." is
                 # WITHDRAWN (w152 (a), Stan 2026-12-06: "what have you against being baptized in the name of the Lord, as a
                 # witness before him that ye have entered into a covenant with him, - that feels like the ATU to me"): no
                 # longer an m92 anchor but a must-join (SEAM_W130's calibration); his two that-clause breaks stand
                 ("mosiah", (18, 10)): [["that ye will serve him", "that he may pour"]],
                 # Stan, 2026-12-02: "but that they should look forward with one eye, / having one faith and one
                 # baptism, / having their hearts knit together in unity and in love one towards another."
                 ("mosiah", (18, 21)): [["having one faith", "having their hearts"]],
                 # atu-method c8dbb19 / m105: the aside on a name is its own unit wedged into the clause
                 ("mosiah", (18, 1)): [["repented of his sins"]],
                 # m106 (Stan 2026-12-03: "yes, this looks much better"), exactly as given
                 ("mosiah", (18, 25)): [["that they should gather", "to teach the people", "and also"]],
                 # m107 (a), Stan 2026-12-03: "a happened, and resultant b happened"
                 ("mosiah", (18, 16)): [["and were filled with the grace"]]}
A19_JOINS = [("mosiah", (2, 21), "that ye may live"), ("mosiah", (2, 21), "yet ye would be"),
             ("mosiah", (12, 33), "if ye keep the commandments"), ("mosiah", (2, 40), "that ye might understand"),
             ("mosiah", (26, 17), "because thou hast established"), ("mosiah", (1, 6), "because we have them"),
             ("mosiah", (29, 13), "that ye should always have kings")]
A19_REASON = {("mosiah", (26, 17)), ("mosiah", (1, 6))}   # the two reason-clause (because) joins, out under M119
# (book, cv, a line may not start with this, unless that line also holds this): a series under one
# head stays whole - m37 (c); the m84 audit's members (2 Ne 2:11, Alma 34:21) - and a restrictive
# relative stays with its pronoun
MUST_NOT = [("mosiah", (2, 21), "and move", None), ("1nephi", (21, 26), "that oppress thee", None),
            ("2nephi", (2, 11), "neither wickedness", "neither holiness"),
            # Alma 34:21: no exemption - "both morning, / mid-day, and evening" kept "evening" on the cut line and
            # reported kept (atu-nlp-wiki's w90 audit, 86227c5)
            ("alma", (34, 21), "mid-day", None), ("mosiah", (18, 2), "to pass", None),
            # grammar breaks found by Stan (Alma 27:3) and by the blind audit of 2026-12-02
            ("alma", (27, 3), "to be slain", None), ("mosiah", (28, 12), "to know concerning", None),
            ("alma", (60, 12), "there are many", None), ("mormon", (4, 5), "that stir up", None),
            ("alma", (55, 17), "as were able", None), ("helaman", (16, 22), "about spreading", None),
            ("2nephi", (27, 12), "it be that", None), ("3nephi", (15, 23), "not that the gentiles", None),
            ("2nephi", (24, 29), "is broken", None),
            # Stan 2026-12-03 via atu-method: "why would that not be one line? ... OSV" (fronted object)
            ("mosiah", (18, 3), "he did teach", None),
            # m104: Stan's published line keeps the fronted object with its verb
            ("mosiah", (18, 18), "did he ordain", None),
            # m105 (Stan 2026-12-03): a subject never ends a line alone; 18:1 no break inside "that Alma, who"
            ("mosiah", (18, 1), "who had fled", None), ("mosiah", (18, 24), "should labor", None),
            ("mosiah", (18, 34), "were apprised", None),
            ("mosiah", (18, 25), "and to worship", None),   # m106: the short pair stays whole
            ("alma", (3, 1), "were not numbered", None), ("3nephi", (12, 30), "than that ye should", None),
            ("mosiah", (25, 2), "as there were", None), ("mormon", (8, 27), "when the blood", None),
            # blind grammar audit, round 2 (2026-12-02)
            ("mosiah", (2, 20), "who has created you", None),
            # w90 (atu-nlp-wiki, audited f1c5c2f): a member with a dependent of its own - must-nots added on the audit
            ("mosiah", (18, 28), "and to those priests that stood in need", None), ("ether", (6, 11), "and forty and four days", None),
            ("alma", (14, 10), "which is in us", None), ("1nephi", (13, 32), "and most precious parts", None),
            ("2nephi", (6, 14), "to recover them", None), ("alma", (49, 23), "were slain", None),
            ("alma", (49, 23), "which was slain", None), ("alma", (9, 10), "from being destroyed", None),
            ("mosiah", (7, 19), "who brought the children", None), ("jacob", (1, 11), "second nephi", None),
            # blind audit round 3 (2026-12-02): one grammar break, the rest m84 or weighing
            ("helaman", (8, 26), "and your fornication", None),
            # one determiner over a series (Stan's Mosiah 18:2 layout breaks at "and his resurrection")
            ("mosiah", (18, 2), "and death of christ", None),
            # Stan's sampling chapter, read verse by verse (2026-12-02)
            ("mosiah", (18, 20), "were repentance", None), ("mosiah", (18, 28), "and good desires", None),
            # w51: no seam inside a distributive verbless clause (the detector's known case)
            ("mosiah", (18, 27), "according to that which he had", None),
            # m100 gate: no break before "according to his works" (w51 distributive, bare S-h phrase)
            ("mosiah", (3, 24), "according to his works", None),
            # Stan's lines, 2026-12-02: the series stays on one line (18:9 "at all times and in all
            # things, and in all places" - Stan's line + w48 all-or-none, not m37 (c)); a pair under one modal stays whole (18:10 "that ye will serve
            # him and keep his commandments"); a short time frame stays with its clause (18:7 "after
            # many days there were ...", Stan: "feels like it should be attached, but maybe not?")
            ("mosiah", (18, 9), "and in all things", None),
            ("mosiah", (18, 9), "and in all places", None),     # same line of Stan's: the series stays whole
            ("mosiah", (18, 21), "and one baptism", None),      # Stan's line, 2026-12-02: "/ having one faith and one baptism, /"
            ("mosiah", (18, 10), "and keep his commandments", None),
            ("mosiah", (18, 7), "there were a goodly number", None)]
# (Mosiah 18:19 "save it were the things" left this list when the wiki narrowed w50 to exception
# phrases, 58368cb: a finite exceptive clause is a seam)


# Not rule failures: cases a reviewer judged poor that no grammar bar or ruling forbids, reported
# so a reader can weigh them (atu-nlp-wiki 6bea26e: either ... or is coordination, a seam, and m84
# decides the member). 1 Ne 14:7 "on the other" has no phrase of its own, so m84 would hold it, but
# the parse does not see the pair at all (a61). Alma 52:31 "the men of Lehi" carries its own phrase:
# m84 allows the split, and the reading audit rated it the same as published.
# Alma 37:27 "and their covenants" was a must-not while m84 was a hard ruling (blind audit round 3:
# one member split off its list). w46 (a') made m84 a weight and w48 breaks a broken series' members
# alike, which now gives "all their oaths, / and their covenants, / and their agreements …" - the
# objection was to one member alone, so it is watched, not forbidden (2026-12-02).
# seams that qualify but Stan has not ruled on - shown on the chapter sheet; step 3 decides (atu-method, m100)
NAMED_ROWS = [("mosiah", (18, 10), "in the name of the Lord", "S-h before an adjunct of *being baptized* (w52)")]
# Alma 56:51 "…being confused because of the fall of their leaders, / began to give way" was a blind-
# audit must-not (round 3). It held only through a parse error ("and" hung on "began"). atu-method on
# eb4dec1: the break is licensed and guarded (S-g after a heavy subject; m93/m96 make m40 a weight at
# a describing participle; m98 weighs the resumption), and m92 takes Stan's lines first, then the finer
# setting - so it stands, watched, not forbidden (2026-12-03)
WATCH = [("1nephi", (14, 7), "or on the other"), ("alma", (52, 31), "and the men of lehi on the other"),
         ("alma", (37, 27), "and their covenants"), ("alma", (56, 51), "began to give way"),
         # moved from MUST_NOT (atu-method 2026-12-04, on audited w87 (b) + w88): a clause-final relative is a length-weighted
         # seam, no longer a bar
         ("1nephi", (1, 20), "whom he hath chosen")]


def anchor_report(get):
    rep = []
    for (book, cv), layouts in ANCHORS_SPLIT.items():
        for band in BANDS:
            lines, sents = get(book, cv)
            out, _a = simulate(lines, sents, band)
            # a hit is any line - published or added - that begins where Stan begins one: a break
            # already shipped (Mosiah 18:4 "having received its name", a57) is not a miss. "more"
            # counts only ADDED lines that are not his
            every = [al(ln) for ln in out]
            starts = [al(ln) for ln in out if not any(al(pub).startswith(al(ln)) for pub in lines)]
            def found(L):
                return [x for x in L if any(st.startswith(al(x)) for st in every)]
            best = max(layouts, key=lambda L: len(found(L)))
            hit = found(best)
            extra = [st for st in starts if not any(st.startswith(al(x)) for x in best)]
            missed = [x for x in best if x not in hit]
            rep.append(f"{book} {cv[0]}:{cv[1]} {band}: {len(hit)}/{len(best)} of Stan's breaks, {len(extra)} more"
                       + (f"; missed: {'; '.join(missed)}" if missed else ""))
    # m121 (a): a reason-clause join made under a21 is no must-hold once m119 lifts it (atu-method's review of 197edd3)
    a19 = [c for c in A19_JOINS if not (M119 and (c[0], c[1]) in A19_REASON)]
    for kind, cases in (("a19 join", [c + (None,) for c in a19]), ("must-not", MUST_NOT)):
        for book, cv, phrase, also in cases:
            for band in BANDS:
                lines, sents = get(book, cv)
                out, _a = simulate(lines, sents, band)
                new = [ln for ln in out if al(ln).startswith(al(phrase)) and ln not in lines]
                cut = any(also is None or al(also) not in al(ln) for ln in new)
                rep.append(f"{kind} {book} {cv[0]}:{cv[1]} '{phrase}' {band}: {'SPLIT (wrong)' if cut else 'kept'}")
    for book, cv, phrase in WATCH:
        for band in BANDS:
            lines, sents = get(book, cv)
            out, _a = simulate(lines, sents, band)
            cut = any(al(ln).startswith(al(phrase)) and ln not in lines for ln in out)
            rep.append(f"watch {book} {cv[0]}:{cv[1]} '{phrase}' {band}: {'split' if cut else 'kept'} (not a rule failure)")
    # MUST_JOIN, ungated (atu-method 2026-12-04): Stan's lines that must stay one line, reported on every anchor run
    # whatever switch is on - the engine's own output, before any final pin
    pins = set(json.loads(_PINS_FILE.read_text(encoding="utf-8"))["pins"]) if _PINS_FILE.exists() else set()
    for book, cv, parts, why in MUST_JOIN:
        for band in BANDS:
            lines, sents = get(book, cv)
            out, _a = simulate(lines, sents, band)
            joined = any(all(al(x) in al(ln) for x in parts) for ln in out)
            held = f"{book} {cv[0]}:{cv[1]}" in pins
            rep.append(f"must-join {book} {cv[0]}:{cv[1]} {band}: " + ("joined" if joined else
                       "SPLIT by the engine" + (" (held at Stan's line by a final pin)" if held else " - LIVE DEFECT")) + f" [{why}]")
    # class check, report only (atu-method 2026-12-04): any LIVE cut between a fronted predicate and its inverted copula +
    # subject in the published v5 lines (INV_COP's own detection). Pre-filtered on the text: a line opening on a finite
    # "be" after another line
    v5 = Path(__file__).resolve().parents[2] / "data/text-files/v5-published"
    live = []
    for f in sorted(v5.glob("*-v5.txt")):
        stem = re.sub(r"^\d+-|-2020.*$", "", f.stem)
        book = next((b for b, src in g.BOOKFILE.items() if Path(src).stem.lower() == stem), None)
        cur, verses = None, {}
        for ln in f.read_text(encoding="utf-8").split("\n"):
            m = re.fullmatch(r"(\d+):(\d+)", ln.strip())
            if m:
                cur = (int(m.group(1)), int(m.group(2))); verses[cur] = []
            elif ln.strip() and cur:
                verses[cur].append(ln.strip())
        for cv, L in verses.items():
            if not any((b.split()[0].lower().strip(",;:") in FINITE_BE) for b in L[1:] if b.split()):
                continue
            _lines, sents = get(book, cv)
            globals()["CURRENT_VERSE"] = f"{book} {cv[0]}:{cv[1]}"
            INV_COP_JOINED.clear()
            if inv_cop_join(list(L), sents) != list(L):
                live += [f"{book} {cv[0]}:{cv[1]} '{c}'" for _, c in sorted(INV_COP_JOINED)]
    globals()["CURRENT_VERSE"] = None
    rep.append(f"class check INV_COP (live v5 cuts, fronted predicate / inverted copula): {len(live)}" +
               (" - " + "; ".join(live) if live else ""))
    return rep


# Stan's must-join lines, always reported (not gated on any switch). Each: the parts that must share one line, the ruling
_PINS_FILE = Path(__file__).resolve().parents[2] / "data/text-files/v4-editorial/final-pins.json"
MUST_JOIN = [("1nephi", (2, 10), ("firm and steadfast", "and immovable in keeping"),
              "w84 / framework l.109: 1 Ne 2:10's trio on one line (Stan 2026-12-04)"),
             # moved here from asserts gated on unshipped parts (atu-method 2026-12-04): W84 alike's 1 Ne 3:22 trinomial
             # (Stan 2026-12-04), R7INF's Mosiah 18:32 join (Stan's 18:32 line)
             ("1nephi", (3, 22), ("our gold", "and our silver", "and our precious things"),
              "Stan 2026-12-04: the gold / silver / precious things trinomial is one unit (W84 alike assert is gated)"),
             ("mosiah", (18, 32), ("assembling themselves together", "to hear the word of the lord"),
              "Stan's Mosiah 18:32 line (R7INF's must-join is gated)")]


def settings_block():
    """The engine's current rulings and switches, read from the live values - every reading sheet
    prints this in its header, so a sheet can never describe an engine it was not made by."""
    on = lambda b: "on" if b else "off"
    return [
        "**Engine settings (read from `seam_sim.py` when this sheet was made).**", "",
        f"- Bands: read-aloud {BANDS['oral']} (governs, wiki w40; m92's 0/2/3 curve), silent {BANDS['silent']}; "
        f"threshold {THRESHOLD}; forced past {OUTER} words; a side under {MIN_SIDE} words never stands.",
        "- Bars: only grammar bars a break (w46 (a′)); [ours] rulings keep force until tested; [undecided] cases "
        "are not split and are listed for review (m41).",
        f"- m40: {M40_MODE} (a bar inside a subject; a weight at an apposition, a describing relative, a 3+ series).",
        f"- Join-defaults (a21-a23, a27): only the positive signs (D3, D4, D5) split one, against 2, or 1 past "
        f"{JD_ONSET} words (framework §2 step 3); lowered threshold {on(JD_LOW)}.",
        "- Seams S-a to S-h (framework §2 step 1; w52 S-h by the closed PREP_VERBS list, w53 even-phrase on a "
        "filled slot, w55, w56); D3(b) only for a fronted frame (w54, ca366ba).",
        f"- w60 participle clause after its verb: S-a when its three [ours] supplementive tests hold: {on(SUPPLEMENTIVE)}; "
        f"a clause failing a test goes to review: {on(PART_REVIEW)} (off: left as the engine had it); test (2)'s noun: {PART_NP}; a test-(2) case both a70-style readers judged supplementive is S-a ({len(SUPPLEMENT_V3)} on record).",
        f"- w60 D4: (i) a pair, the twin directly before with no coordinator; (ii) a series of three or more of the same type: {on(D4_SISTER)}; "
        f"weighted by register (+2 on a pair in a heightened speech span, else +1; a series stays +1, m102): {on(D4_REGISTER)}. No punctuation test in either.",
        f"- m101 pair under one auxiliary: {on(PAIR_MODAL)}. w48 all-or-none counting a member with no phrase "
        f"of its own: {on(W48_PHRASE)}. m90 backward containment: {on(BC)}, reach {BC_REACH}.",
        f"- Describe / identify (a70 v3): {len(DESCRIBED)} describes, {len(IDENTIFIED)} identifies on record; "
        "grounding audit 1dc31e0 (when/where and indefinite-head perfective participles go to review).",
        "- Parse: the a61 overlay (`data/text-files/v3-adjudication/a61-parse-overlay.json`), the irregular-past "
        "lemma map, and the w54 / save-clause repairs are read by the simulation only; the live parse is "
        "unchanged until the shipping gates.",
        "",
    ]


# Calibration fixtures (atu-method's ruling on the staged fold, 2026-12-05): a must-find written on a parse shape the parse
# audit has since corrected is not dropped - it asserts on a frozen copy of the verse's OLD tree (calibration-fixtures.json,
# written by calib_fixture_freeze.py), and the live verse is logged with the shape it has now
CALIB_FIXTURE_DOC = None
CALIB_ON_FIXTURE = set()          # (book, (c, v)) read from the fixture by calibrate_new's get while listed


def calib_fixture(bk, cv):
    global CALIB_FIXTURE_DOC
    if CALIB_FIXTURE_DOC is None:
        CALIB_FIXTURE_DOC = json.loads((Path(__file__).resolve().parent / "calibration-fixtures.json").read_text(encoding="utf-8"))
    v = CALIB_FIXTURE_DOC["verses"][f"{bk} {cv[0]}:{cv[1]}"]
    sents = []
    for s in v["sents"]:
        row = []
        for r in s:
            t = g.Tok.from_dict(r[:8])
            t.register = r[8]
            row.append(t)
        sents.append(row)
    return list(v["lines"]), sents


@contextlib.contextmanager
def calib_on_fixture(bk, cv):
    CALIB_ON_FIXTURE.add((bk, tuple(cv)))
    try:
        yield
    finally:
        CALIB_ON_FIXTURE.discard((bk, tuple(cv)))


def calib_shape_note(get, bk, cv, form, check):
    """The live verse of a fixture-anchored must-find: print the shape the corrected parse gives the key token."""
    def toks(sents):
        return [(x, {int(y.id): y.form for y in s_}) for s_ in sents for x in s_ if (x.form or "") == form]
    live, old = toks(get(bk, cv)[1]), toks(calib_fixture(bk, cv)[1])
    def sh(xs):
        return ", ".join(f"{x.deprel}>{f_.get(int(x.head), 'root')}" for x, f_ in xs) or "absent"
    if sh(live) != sh(old):
        print(f"calibration note: {check} - {bk} {cv[0]}:{cv[1]} asserted on its frozen fixture ('{form}' {sh(old)}); "
              f"the live parse now has '{form}' {sh(live)}")


def calibrate_new(get):
    """m23: each detector added on 2026-12-02 finds its known case and leaves its known non-case."""
    _live_get = get

    def get(bk, cv):            # every helper below reads through this: a fixture-anchored verse comes from its frozen tree
        if (bk, tuple(cv)) in CALIB_ON_FIXTURE:
            return calib_fixture(bk, cv)
        return _live_get(bk, cv)
    # SEAM_W121 (w121 (b)): a speech frame's content is weighed under a heavy join-default; a cognition frame stays barred
    if W121:
        def w121_at(bk, cv, before, at):
            lines_, sents_ = get(bk, cv)
            j_ = " ".join(lines_)
            globals()["CURRENT_VERSE"] = f"{bk} {cv[0]}:{cv[1]}"
            v_ = Verse([j_], sents_)
            o_ = len(al(j_[:j_.index(before + at) + len(before)]))
            r_ = [score(v_, 0, o, len(al(j_)), ty, s_, i_) for o, ty, s_, i_ in v_.cands if o == o_]
            globals()["CURRENT_VERSE"] = None
            return r_
        for bk_, cv_, before_, at__ in (("ether", (13, 20), "prophesy unto Coriantumr ", "that, if he would repent"),
                                       ("1nephi", (3, 5), "saying ", "it is a hard thing")):
            r_ = w121_at(bk_, cv_, before_, at__)
            assert r_ and all(x[0] is not None and any("(w121 (b)" in w for w in x[2]) for x in r_), \
                f"calibration: SEAM_W121 - {bk_} {cv_} '/ {at__}' must be weighed under the indirect-speech join-default ({r_})"
        # 1 Ne 3:5: a SHORT content clause joins under w121 (b), and its witness (Skousen) joins "saying it is a hard thing …".
        # The published "saying /" break is the generator's INPUT break, which the engine never re-examines
        # (UNLICENSED_INPUT_BREAK's mechanism), so W121 weighs the seam (asserted above) but cannot join the line: the join
        # waits on that class, not on this switch. No layout assertion here (it would test the input, not W121)
        # FW-QUOTE mood / address before a42 (the re-weigh gate's item 4): a third-person or narrator frame's direct question
        # or address is a quotation - not weighed as indirect
        for bk_, cv_, before_, at__ in (("alma", (11, 28), "Now Zeezrom said: ", "Is there more than one God?"),
                                       ("enos", (1, 7), "And I said: ", "Lord, how is it done?")):
            r_ = w121_at(bk_, cv_, before_, at__)
            assert r_ and all(x[0] is not None and not any("(w121 (b)" in w for w in x[2]) for x in r_), \
                f"calibration: SEAM_W121 - {bk_} {cv_} '/ {at__}' is direct speech, not weighed as indirect ({r_})"
        r_ = w121_at("alma", (7, 17), "I know ", "that ye believe them")
        assert r_ and all(x[0] is None for x in r_), f"calibration: SEAM_W121 - Alma 7:17 'I know / that' (cognition) must stay barred ({r_})"
    # SEAM_W119: 1 Ne 22:8 'it is likened / unto their being nourished' barred; Jacob 5:3's address seam is not W119's
    if W119:
        def w119_at(bk, cv, before, at):
            lines_, sents_ = get(bk, cv)
            j_ = " ".join(lines_)
            globals()["CURRENT_VERSE"] = f"{bk} {cv[0]}:{cv[1]}"
            v_ = Verse([j_], sents_)
            o_ = len(al(j_[:j_.index(before + at) + len(before)]))
            r_ = [score(v_, 0, o, len(al(j_)), ty, s_, i_) for o, ty, s_, i_ in v_.cands if o == o_]
            globals()["CURRENT_VERSE"] = None
            return r_
        r_ = w119_at("1nephi", (22, 8), "it is likened ", "unto their being nourished")
        assert r_ and all(x[0] is None and "w119" in x[2][0] for x in r_), f"calibration: SEAM_W119 - 1 Ne 22:8 must be barred ({r_})"
        r_ = w119_at("jacob", (5, 3), "I will liken thee, ", "O house of Israel")
        assert not any("w119" in " ".join(x[2]) for x in r_), f"calibration: SEAM_W119 - Jacob 5:3's address seam is FW-ADDRESS's ({r_})"
    # SEAM_W118: Mormon 3:18 '/ twelve tribes of Israel' carries the join-default; 1 Ne 20:17 (3rd person) does not
    if W118:
        # the live parse hangs 'tribes' as appos of 'ends' (10), not of 'you' (18) - a misparse routed to the parse audit; the
        # anchor is asserted on the corrected tree, in memory
        import copy as _copy
        lines_, sents_ = get("mormon", (3, 18))
        sents_ = _copy.deepcopy(sents_)
        by_ = {int(x.id): x for x in sents_[0] if str(x.id).isdigit()}
        assert (by_[18].form, by_[21].form) == ("you", "tribes"), "calibration: SEAM_W118 - Mormon 3:18 token ids moved"
        by_[21].head = "18"
        j_ = " ".join(lines_)
        globals()["CURRENT_VERSE"] = "mormon 3:18"
        v_ = Verse([j_], sents_)
        o_ = len(al(j_[:j_.index("twelve tribes of Israel")]))
        r_ = [score(v_, 0, o, len(al(j_)), ty, s_, i_) for o, ty, s_, i_ in v_.cands if o == o_]
        assert r_ and all(any("(w118)" in w for w in x[2]) for x in r_), f"calibration: SEAM_W118 - Mormon 3:18 must carry the join-default ({r_})"
        # the whole sentence is 30 words, past the outer bound, where the forced split ignores join-defaults and today ranks
        # seams first (FORCED_SPLIT_RANK_FIRST; SEAM_W102's 'best by weight' fixes it) - so the join is asserted where w118
        # governs, below the bound: on 'yea, unto you, twelve tribes of Israel, who shall be judged according to your works'
        a_ = len(al(j_[:j_.index("yea, unto you")])); b_ = len(al(j_[:j_.index("according to your works") + len("according to your works")]))
        o_tw = len(al(j_[:j_.index("twelve tribes of Israel")]))
        for band_ in BANDS:
            globals()["CURRENT_BAND"] = band_
            pieces_ = split_line(v_, a_, b_, band_)
            assert not any(pa == o_tw for pa, pb, _ in pieces_[1:]), \
                f"calibration: SEAM_W118 - Mormon 3:18 'unto you, / twelve tribes' must join below the bound ({band_}: {pieces_})"
        # must-not: an address the parse tags appos ('I also exhort you, / my brethren', Alma 34:39) is not w118's
        lines_, sents_ = get("alma", (34, 39))
        j_ = " ".join(lines_)
        globals()["CURRENT_VERSE"] = "alma 34:39"
        v_ = Verse([j_], sents_)
        o_ = len(al(j_[:j_.index("my brethren, that ye be watchful")]))
        r_ = [score(v_, 0, o, len(al(j_)), ty, s_, i_) for o, ty, s_, i_ in v_.cands if o == o_]
        assert not any("(w118)" in w for x in r_ for w in x[2]), f"calibration: SEAM_W118 - Alma 34:39's address is not w118's ({r_})"
        globals()["CURRENT_VERSE"] = None
        for s_ in get("1nephi", (20, 17))[1]:
            by_, kids_, _ = sp._tree(s_)
            for k_, x_ in by_.items():
                g_ = by_.get(int(x_.head)) if x_.head else None
                if (x_.deprel or "") == "appos" and g_ is not None and g_.upos == "PRON":
                    assert (g_.form or "").lower() not in _PRON12, "calibration: SEAM_W118 - 1 Ne 20:17's appositive is on a 3rd-person head"
    # SEAM_EVEN_SLOT (w53, atu-nlp-wiki 2655cc6): the same-role filler on the same predicate types the even-phrase S-c
    if EVEN_SLOT:
        import copy as _copy

        def even_types(bk, cv, at, sents=None):
            lines_, sents_ = get(bk, cv)
            if sents is not None:
                sents_ = sents
            j_ = " ".join(lines_)
            globals()["CURRENT_VERSE"] = f"{bk} {cv[0]}:{cv[1]}"
            v_ = Verse([j_], sents_)
            globals()["CURRENT_VERSE"] = None
            o_ = len(al(j_[:j_.index(at)]))
            return set().union(*[ty for o, ty, _s, _i in v_.cands if o == o_] or [set()])
        # must-finds: Alma 16:2 (goal: into … into, "borders" placed by its form), Ether 14:23 (upon … upon, the head restated)
        # and Alma 50:9 (into … to: different prepositions, one role - goal, PREP_ROLE)
        for bk_, cv_, at_ in (("alma", (16, 2), "even into the city of Ammonihah"),
                              ("ether", (14, 23), "even upon all the face of the land"),
                              ("alma", (50, 9), "even to the borders by the seashore")):
            assert "S-c" in even_types(bk_, cv_, at_), f"calibration: SEAM_EVEN_SLOT - {bk_} {cv_} '/ {at_}' must be S-c (w53 filled slot)"
            assert any(r_[0] == f"{bk_} {cv_[0]}:{cv_[1]}" for r_ in EVEN_SLOT_LOG), \
                f"calibration: SEAM_EVEN_SLOT - {bk_} {cv_}'s S-c must come from the same-role test"
        # must-not: Mormon 9:25 'unto him … / even unto the ends of the earth' - a recipient, then an extent: no filled slot
        assert "S-c" not in even_types("mormon", (9, 25), "even unto the ends of the earth"), \
            "calibration: SEAM_EVEN_SLOT - Mormon 9:25 is no filled slot (recipient then extent; the repeated 'unto' is a cue only)"
        # Hel 3:31: the live parse hangs both place phrases on nouns (rejoicing / regions: nmod), so the phrase is on no
        # predicate and nothing opens - a parse item, not patched here. With the two phrases hung on the existential verb
        # (a copy, the shape the w53 test is owed), the test must find it
        sents_ = get("helaman", (3, 31))[1]
        live_ = even_types("helaman", (3, 31), "even in all the land which")
        cp_ = [[_copy.copy(t_) for t_ in s_] for s_ in sents_]
        for s_ in cp_:
            by_, kids_, _ = sp._tree(s_)
            ev_ = next((k_ for k_, x_ in by_.items() if (x_.form or "").lower() == "even"), None)
            if ev_ is None:
                continue
            k_ = int(by_[ev_].head)
            p_ = _case_word(k_, by_, kids_)
            c_ = min(j_ for j_, x_ in by_.items() if j_ < ev_ and (x_.deprel or "") == "case" and (x_.form or "").lower() == p_
                     and (by_[int(x_.head)].deprel or "").startswith("nmod"))     # the misattached one, not "in this year"
            root_ = next(j_ for j_, x_ in by_.items() if (x_.deprel or "") == "root")
            for n_ in (int(by_[c_].head), k_):
                by_[n_].head, by_[n_].deprel = root_, "obl"
        assert "S-c" in even_types("helaman", (3, 31), "even in all the land which", cp_), \
            "calibration: SEAM_EVEN_SLOT - Hel 3:31 with its place phrases on the verb must be S-c (in … in, land / land)"
        if "S-c" not in live_:
            print("calibration note: SEAM_EVEN_SLOT - Hel 3:31's live parse hangs 'in the land of Zarahemla' on 'rejoicing' and "
                  "'even in all the land' on 'regions' (nmod): no S-c until the parse puts them on 'was' (parse item)")
        # the shapes w147 holds open (kept out of w130's join under this switch): Ether 2:7 / Ether 14:26 particle,
        # Hel 4:7 / Hel 6:29 range; Mormon 9:25's "unto the ends" is neither (no from-phrase, no direction adverb)
        def shape_at(bk, cv, head_form):
            for s_ in get(bk, cv)[1]:
                by_, kids_, span_ = sp._tree(s_)
                for e_, x_ in by_.items():
                    if (x_.form or "").lower() == "even" and x_.head:
                        k_ = int(x_.head)
                        under_ = min((c for c in kids_.get(k_, []) if _case_word(c, by_, kids_)), default=k_)
                        if head_form in ((by_[k_].form or ""), (by_[under_].form or "")):
                            return w147_shape(k_, by_, kids_, span_)     # Hel 6:29: k_ is "down", the unit head
            raise AssertionError(f"calibration: SEAM_EVEN_SLOT - {bk} {cv} has no even-phrase on '{head_form}'")
        for bk_, cv_, hf_, want_ in (("ether", (2, 7), "land", "particle"), ("ether", (14, 26), "borders", "particle"),
                                     ("helaman", (4, 7), "east", "range"), ("helaman", (6, 29), "time", "range"),
                                     ("mormon", (9, 25), "ends", None)):
            got_ = shape_at(bk_, cv_, hf_)
            assert got_ == want_, f"calibration: SEAM_EVEN_SLOT - {bk_} {cv_} '{hf_}' must be w147 shape {want_} (got {got_})"
        # w130 x w53: with SEAM_W130 on, the w53 must-finds stay out of w130's join (their S-c excludes them)
        w130_was = W130
        globals()["W130"] = True
        try:
            for bk_, cv_, at_ in (("alma", (16, 2), "even into the city of Ammonihah"),
                                  ("ether", (14, 23), "even upon all the face of the land"),
                                  ("alma", (50, 9), "even to the borders by the seashore")):
                lines_, sents_ = get(bk_, cv_)
                i_ = next(n for n, l_ in enumerate(lines_) if l_.startswith(at_))
                a_, o_, b_ = (len(al(" ".join(lines_[:n]))) for n in (i_ - 1, i_, i_ + 1))
                globals()["CURRENT_VERSE"] = f"{bk_} {cv_[0]}:{cv_[1]}"; globals()["CURRENT_BAND"] = "oral"
                v_ = Verse([" ".join(lines_)], sents_)
                r_ = [score(v_, a_, o, b_, ty, s_, t_) for o, ty, s_, t_ in v_.cands if o == o_]
                globals()["CURRENT_VERSE"] = None
                assert r_ and not any(any("[w130]" in w for w in x[2]) for x in r_), \
                    f"calibration: SEAM_EVEN_SLOT - {bk_} {cv_} '/ {at_}' is w53's S-c: w130 must not join it ({r_})"
        finally:
            globals()["W130"] = w130_was
        EVEN_SLOT_LOG.clear()
    # SEAM_W130: 1 Ne 3:24 'engraven / upon the plates of brass' and Alma 50:39 '/ in the stead of his father' joined; no
    # ANCHORS_SPLIT break lost (both bands)
    if W130:
        # 1 Ne 3:24's line is 32 words, past the outer bound, where w130 does not act (the forced split picks there,
        # FORCED_SPLIT_RANK_FIRST / W102): its w126 join is asserted below the bound, on the 19-word span it heads
        lines_, sents_ = get("1nephi", (3, 24))
        j_ = " ".join(lines_)
        globals()["CURRENT_VERSE"] = "1nephi 3:24"; globals()["CURRENT_BAND"] = "oral"
        v_ = Verse([j_], sents_)
        a_ = len(al(j_[:j_.index("and desired him")])); b_ = len(al(j_[:j_.index("plates of brass,") + len("plates of brass,")]))
        o_up = len(al(j_[:j_.index("upon the plates of brass")]))
        pieces_ = split_line(v_, a_, b_, "oral")
        globals()["CURRENT_VERSE"] = None
        assert not any(pa == o_up for pa, pb, _ in pieces_[1:]), f"calibration: SEAM_W130 - 1 Ne 3:24 'engraven / upon' must join below the bound ({pieces_})"
        for bk_, cv_, phrase_ in (("alma", (50, 39), "in the stead of his father"),):
            globals()["CURRENT_VERSE"] = f"{bk_} {cv_[0]}:{cv_[1]}"; globals()["CURRENT_BAND"] = "oral"
            out_ = [x.strip() for x in simulate(*get(bk_, cv_), "oral")[0]]
            globals()["CURRENT_VERSE"] = None
            assert not any(al(x).startswith(al(phrase_)) for x in out_), \
                f"calibration: SEAM_W130 - {bk_} {cv_} '/ {phrase_}' must join (oral: {out_})"
        for (bk_, cv_), layouts_ in ANCHORS_SPLIT.items():
            for band_ in BANDS:
                globals()["CURRENT_VERSE"] = f"{bk_} {cv_[0]}:{cv_[1]}"; globals()["CURRENT_BAND"] = band_
                on_ = [al(x) for x in simulate(*get(bk_, cv_), band_)[0]]
                globals()["W130"] = False
                try:
                    off_ = [al(x) for x in simulate(*get(bk_, cv_), band_)[0]]
                finally:
                    globals()["W130"] = True
                globals()["CURRENT_VERSE"] = None
                for ph_ in {p for L_ in layouts_ for p in L_}:
                    if any(x.startswith(al(ph_)) for x in off_):
                        assert any(x.startswith(al(ph_)) for x in on_), \
                            f"calibration: SEAM_W130 - the anchor break '/ {ph_}' at {bk_} {cv_} must stay ({band_})"

        # w148 (a) + w152 (a) + w145 (a) (W130_TRAILING_ADJUNCT_JOIN, atu-nlp-wiki cb837f4; Stan 2026-12-06)
        def w130_lines_(bk, cv, band, on=True):
            globals()["CURRENT_VERSE"] = f"{bk} {cv[0]}:{cv[1]}"; globals()["CURRENT_BAND"] = band
            globals()["W130"] = on
            try:
                return [al(x) for x in simulate(*get(bk, cv), band)[0]]
            finally:
                globals()["W130"] = True; globals()["CURRENT_VERSE"] = None
        # the bound is syllables only (FW-SIZE-OUTER; atu-method's hold of 80e4b70, fix 2), by the engine's one counter
        for words_, want_, past_ in (
                ("what have you against being baptized in the name of the Lord, as a witness before him that ye have "
                 "entered into a covenant with him,", 35, False),                                   # Mosiah 18:10
                ("having authority from the Almighty God, as a testimony that ye have entered into a covenant to serve "
                 "him", None, False),                                                               # Mosiah 18:13
                ("and because of the wickedness of the people of Nephi, and their many contentions and dissensions, the "
                 "Gadianton robbers did gain many advantages over them.", 43, True)):               # 3 Ne 2:18, 24 words
            n_ = line_syllables(words_.split())
            assert (want_ is None or n_ == want_) and (n_ > W102_SYL) == past_, \
                f"calibration: SEAM_W130 - '{words_[:40]}…' is {n_} syllables (want {want_}, past the bound {past_})"
        # Mosiah 18:13: its input line (32 words) is past the bound, and so is the 23-word span "Helam, I baptize thee, …
        # serve him" (38 syllables), where w130 does not act; its w148 join is asserted within the bound, on the 19-word,
        # 32-syllable span it heads (as 1 Ne 3:24's below) - both bands
        if True:   # w163 (a): no patch needed (SEAM_W130_SHELL retired)
            lines_, sents_ = get("mosiah", (18, 13))
            j_ = " ".join(lines_)
            a_ = len(al(j_[:j_.index("having authority")])); b_ = len(al(j_[:j_.index("serve him") + len("serve him")]))
            o_t = len(al(j_[:j_.index("as a testimony")]))
            for band_ in BANDS:
                globals()["CURRENT_VERSE"] = "mosiah 18:13"; globals()["CURRENT_BAND"] = band_
                pieces_ = split_line(Verse([j_], sents_), a_, b_, band_)
                globals()["CURRENT_VERSE"] = None
                assert not any(pa == o_t for pa, pb, _ in pieces_[1:]), \
                    f"calibration: SEAM_W130 / w148 - Mosiah 18:13 'God, / as a testimony' must join within the bound ({band_}: {pieces_})"
        # must-join (w152 (a), Stan's withdrawn 2026-12-02 break): Mosiah 18:10's phrase stays on its line - 26 words / 35
        # syllables, past the 25-word proxy, within the bound; the w148 releases (a content clause inside the noun) and w145's
        # 1 Ne 7:12 "according to his will, / for the children of men" (27 words / 33 syllables) join, both bands. Hel 16:5
        # "/ to the intent that they might believe" was already joined in the build: it must stay so. Since w163 (a) the
        # content-clause sites with an "a / an" join with no exemption patch (FW-MOT-REF never fires there): flagged w163
        w148_finds_ = (("mosiah", (18, 10), "as a witness before him that ye have entered",
                        "being baptized in the name of the lord as a witness before him that ye have entered into a covenant with him"),
                       ("mosiah", (21, 35), "as a witness and a testimony that", None),
                       ("alma", (24, 16), "as a testimony that we have never used them", None),
                       ("alma", (30, 41), "as a testimony that these things are true", None),
                       ("alma", (30, 41), "as a testimony unto you that they are true", None),
                       ("alma", (34, 41), "with a firm hope that ye shall one day rest", None),
                       ("alma", (44, 11), "with an oath that ye will not return", None),
                       ("alma", (47, 6), "with a determined resolution that they would not", None),
                       ("helaman", (16, 5), "to the intent that they might believe", None),
                       ("1nephi", (7, 12), "for the children of men", "according to his will for the children of men"))
        assert {f"{b_} {c_[0]}:{c_[1]}" for b_, c_, *_r in w148_finds_} - {"1nephi 7:12"} <= W163_FLAGGED, \
            "calibration: SEAM_W130 / w163 - every w152 content-clause must-join is a w163-flagged verse"
        for bk_, cv_, phrase_, whole_ in w148_finds_:
            for band_ in BANDS:
                on_ = w130_lines_(bk_, cv_, band_)
                assert not any(x.startswith(al(phrase_)) for x in on_), \
                    f"calibration: SEAM_W130 / w148 - {bk_} {cv_} '/ {phrase_}' must join ({band_}: {on_})"
                assert whole_ is None or any(al(whole_) in x for x in on_), \
                    f"calibration: SEAM_W130 / w152 - {bk_} {cv_} must hold '{whole_}' on one line ({band_}: {on_})"
        # w163 (a): "A simile's standard (even as a garment) is not a referent introduced and then talked about" - the four
        # even-as similes stay joined in both bands
        for bk_, cv_, phrase_ in W163_SIMILES:
            for band_ in BANDS:
                on_ = w130_lines_(bk_, cv_, band_)
                assert not any(x.startswith(al(phrase_)) for x in on_), \
                    f"calibration: SEAM_W130 / w163 - {bk_} {cv_} '/ {phrase_}' must stay joined ({band_}: {on_})"
        # must-not (w145 (a)): Alma 41:2 stays the only "according to" aside - w130 leaves its layout as built; and the w147
        # particle-extent sites go to review, nothing built on them (Alma 10:18, 27:17, 29:16, 54:9, Hel 3:34)
        for bk_, cv_ in (("alma", (41, 2)), ("alma", (10, 18)), ("alma", (27, 17)), ("alma", (29, 16)), ("alma", (54, 9)),
                         ("helaman", (3, 34))):
            for band_ in BANDS:
                assert w130_lines_(bk_, cv_, band_) == w130_lines_(bk_, cv_, band_, False), \
                    f"calibration: SEAM_W130 must leave {bk_} {cv_} as built ({band_})"
        # the complex-preposition reading (the 99 sites even_slot_reach.py found): "according" + its fixed "to" and
        # "concerning" marking a nominal are prepositions to w130; "according as" opens a clause and is not one
        def cprep_at_(bk, cv, form, nxt):
            for s_ in get(bk, cv)[1]:
                by_, kids_, _sp = sp._tree(s_)
                for k_, x_ in by_.items():
                    if (x_.form or "").lower() == form and k_ + 1 in by_ and (by_[k_ + 1].form or "").lower() == nxt:
                        return _w130_cprep(k_, by_, kids_)
            raise AssertionError(f"calibration: SEAM_W130 - {bk} {cv} '{form} {nxt}' not found")
        assert cprep_at_("1nephi", (12, 19), "according", "to"), "calibration: SEAM_W130 - 1 Ne 12:19 'according to' is a preposition"
        assert cprep_at_("2nephi", (10, 1), "concerning", "this"), "calibration: SEAM_W130 - 2 Ne 10:1 'concerning this' is a preposition"
        assert not cprep_at_("2nephi", (28, 1), "according", "as"), "calibration: SEAM_W130 - 2 Ne 28:1 'according as' opens a clause"
        W130_SYL_LOG.clear()
    # SEAM_M119_BECAUSE: 3 Ne 10:15 '/ because they testified' is an m119 site; Mosiah 8:13 'look / for that' stays a particle
    if M119_BECAUSE:
        def site_(bk, cv, word, prev_form):
            for s_ in get(bk, cv)[1]:
                by_, kids_, _ = sp._tree(s_)
                for k_, x_ in by_.items():
                    if (x_.form or "").lower() == word and k_ - 1 in by_ and (by_[k_ - 1].form or "").lower() == prev_form:
                        return _m119_site(k_, [by_[j] for j in sorted(by_) if j >= k_], by_, kids_)
            raise AssertionError(f"calibration: SEAM_M119_BECAUSE - {bk} {cv} '{prev_form} {word}' not found")
        assert site_("3nephi", (10, 15), "because", "slain"), "calibration: SEAM_M119_BECAUSE - 3 Ne 10:15 must be an m119 site"
        assert not site_("mosiah", (8, 13), "for", "look"), "calibration: SEAM_M119_BECAUSE - Mosiah 8:13 'look / for' is a particle"
    # SEAM_W115C (w115 (c2)): on the parse audit's adjudicated 2 Ne 33:13 (brethren vocative, ends NOUN conj>brethren with its
    # determiners, Farewell INTJ, 'come' advcl>Farewell; applied in memory), 'my beloved brethren, / all those …' splits
    if W115C:
        import copy as _copy
        lines_, sents_ = get("2nephi", (33, 13))
        sents_ = _copy.deepcopy(sents_)
        by_ = {int(x.id): x for x in sents_[0] if str(x.id).isdigit()}
        for id_, form_, head_, rel_, upos_ in ((6, "brethren", 27, "vocative", "NOUN"), (21, "ends", 6, "conj", "NOUN"),
                                               (20, "ye", 21, "det", "PRON"), (19, "all", 21, "det:predet", "DET"),
                                               (24, "earth", 21, "nmod", "NOUN"), (34, "one", 32, "nmod", "PRON"),
                                               (40, "Farewell", 27, "parataxis", "INTJ"),
                                               (46, "come", 40, "advcl", "VERB")):
            assert by_[id_].form == form_, f"calibration: SEAM_W115C - 2 Ne 33:13 token {id_} moved"
            by_[id_].head, by_[id_].deprel, by_[id_].upos = str(head_), rel_, upos_
        for band_ in BANDS:
            globals()["CURRENT_VERSE"] = "2nephi 33:13"; globals()["CURRENT_BAND"] = band_
            out_ = [x.strip() for x in simulate(lines_, sents_, band_)[0]]
            globals()["CURRENT_VERSE"] = None
            # the read-aloud band governs (FW-SIZE-BAND); the silent band keeps a 13-word address line whole by length
            assert band_ != "oral" or (any(x.endswith("my beloved brethren,") for x in out_)
                                       and any(x.startswith("all those who are") for x in out_)), \
                f"calibration: SEAM_W115C - 2 Ne 33:13 must split 'my beloved brethren, / all those' ({band_}: {out_})"
            W115C_LAYOUT[band_] = out_
        # must-not: a WHOLE address alone is still the address leaving its clause (m65): 1 Ne 8:4 'But behold, Laman and
        # Lemuel, / I fear exceedingly' stays barred
        lines_, sents_ = get("1nephi", (8, 4))
        j_ = " ".join(lines_)
        globals()["CURRENT_VERSE"] = "1nephi 8:4"
        v_ = Verse([j_], sents_)
        o_ = len(al(j_[:j_.index("I fear exceedingly")]))
        r_ = [score(v_, 0, o, len(al(j_)), ty, s_, i_) for o, ty, s_, i_ in v_.cands if o == o_]
        globals()["CURRENT_VERSE"] = None
        assert all(x[0] is None for x in r_), f"calibration: SEAM_W115C - 1 Ne 8:4 'Laman and Lemuel, /' must stay barred ({r_})"
    # SEAM_W48_CLAUSE (atu-method 2026-12-05): Omni 1:26 takes '/ and continue', not '/ as an offering' (oral); Mosiah 2:21's
    # bare members under one modal stay one line (m37 (c)); FW-WT-PAIR's Mosiah 18:16 pair still splits (m107)
    if W48_CLAUSE:
        def sim_(bk, cv, band):
            lines_, sents_ = get(bk, cv)
            globals()["CURRENT_VERSE"] = f"{bk} {cv[0]}:{cv[1]}"; globals()["CURRENT_BAND"] = band
            BROKEN_SERIES.clear()
            out_ = simulate(lines_, sents_, band)
            globals()["CURRENT_VERSE"] = None
            return [x.strip() for x in (out_[0] if isinstance(out_, tuple) else out_)]
        L_ = sim_("omni", (1, 26), "oral")
        assert any(x.startswith("and continue in fasting") for x in L_) and not any(x.startswith("as an offering") for x in L_), \
            f"calibration: SEAM_W48_CLAUSE - Omni 1:26 must take '/ and continue', not '/ as an offering' ({L_})"
        for band_ in BANDS:
            L_ = sim_("mosiah", (2, 21), band_)
            assert any("may live and move and do according to your own will" in x for x in L_), \
                f"calibration: SEAM_W48_CLAUSE - Mosiah 2:21 'may live and move and do …' must stay one line ({band_}: {L_})"
        # must-not (over-merge lens): a relative clause's conjuncts keep their place in the series pool - Alma 1:30 "any who
        # were naked, or that were hungry, or that were athirst, or that were sick" ('that' opens each member)
        # the live parse hangs 'hungry', 'athirst', 'sick' as conj of the main verb 'send' (a misparse, routed to the parse
        # audit; no engine workaround); the must-not is asserted on the corrected tree - conj of the relative 'naked' - in memory
        import copy as _copy
        rel_members = 0
        sents_ = _copy.deepcopy(get("alma", (1, 30))[1])
        for t_ in sents_[0]:
            if t_.form in ("hungry", "athirst", "sick") and (t_.deprel or "").startswith("conj"):
                t_.head = next(str(x.id) for x in sents_[0] if x.form == "naked")
        for s_ in sents_:
            by_, kids_, _ = sp._tree(s_)
            for k_, x_ in by_.items():
                if (x_.deprel or "").startswith("conj") and any((by_[c].form or "").lower() == "that"
                                                                 and (by_[c].deprel or "").startswith("nsubj") for c in kids_.get(k_, [])):
                    rel_members += 1
                    assert not _own_subject(k_, by_, kids_), f"calibration: SEAM_W48_CLAUSE - Alma 1:30 member {x_.form} is no clause conjunct"
        assert rel_members >= 3, f"calibration: SEAM_W48_CLAUSE - Alma 1:30's relative members not found ({rel_members})"
        # must-not: Alma 22:19 (a perception verb's predicative participle, l.75) as without the switch, both bands, under the
        # shipped CONJ_PART
        for band_ in BANDS:
            on_ = sim_("alma", (22, 19), band_)
            globals()["W48_CLAUSE"] = False
            try:
                off_ = sim_("alma", (22, 19), band_)
            finally:
                globals()["W48_CLAUSE"] = True
            assert on_ == off_, f"calibration: SEAM_W48_CLAUSE must leave Alma 22:19 ({band_}) as without it ({on_})"
        # FW-WT-PAIR's own case, Stan's read-aloud line (m107); the silent band joins it with the switch off too
        L_ = sim_("mosiah", (18, 16), "oral")
        assert any(x.startswith("and were filled with the grace of God") for x in L_), \
            f"calibration: SEAM_W48_CLAUSE - Mosiah 18:16 '/ and were filled' must still split (oral: {L_})"
        # the gate's Alma 12:1 bar: a gerund pair in a PP has no clausal content ("in his lying and deceiving to destroy him")
        for band_ in BANDS:
            L_ = sim_("alma", (12, 1), band_)
            assert any("in his lying and deceiving to destroy him" in x for x in L_), \
                f"calibration: SEAM_W48_CLAUSE - Alma 12:1's gerund pair in a PP must stay whole ({band_}: {L_})"
    # the W48_CLAUSE re-gate switches (atu-method's gate 2026-12-05, W48_CLAUSE_REACH B1-B5, W131_PAIR_OR_NOR_COUNT)
    if PAIR_OWN_SUBJ or W131 or PAIR_HOST or W48_SERIES or REMNANT_SIM:
        def sim2_(bk, cv, band):
            lines_, sents_ = get(bk, cv)
            globals()["CURRENT_VERSE"] = f"{bk} {cv[0]}:{cv[1]}"; globals()["CURRENT_BAND"] = band
            BROKEN_SERIES.clear()
            try:
                out_ = simulate(lines_, sents_, band)
            finally:
                globals()["CURRENT_VERSE"] = None
            return [x.strip() for x in (out_[0] if isinstance(out_, tuple) else out_)]

        def at_(bk, cv, before, word, nth=0):
            """(by, kids, span, i) at the nth token `word` directly after the token `before`."""
            hits_ = []
            for s_ in get(bk, cv)[1]:
                by_, kids_, span_ = sp._tree(s_)
                ws_ = [k for k in sorted(by_) if by_[k].upos != "PUNCT"]
                for a_, b_ in zip(ws_, ws_[1:]):
                    if (by_[a_].form or "").lower() == before and (by_[b_].form or "").lower() == word:
                        hits_.append((by_, kids_, span_, b_))
            if len(hits_) <= nth:
                raise AssertionError(f"calibration: '{before} {word}' ({nth}) not found in {bk} {cv}")
            return hits_[nth]

        def joined_(bk, cv, band, phrase):
            return any(phrase in x for x in sim2_(bk, cv, band))
    if PAIR_OWN_SUBJ:
        # B1 must-finds: 'go forth and V' with a relative / purpose subject inside the second member joins (closed class)
        assert joined_("alma", (8, 32), "oral", "they went forth and began to preach"), \
            f"calibration: SEAM_PAIR_OWN_SUBJ - Alma 8:32 'went forth and began to preach' ({sim2_('alma', (8, 32), 'oral')})"
        assert joined_("alma", (17, 34), "oral", "and he went forth and stood to contend"), \
            "calibration: SEAM_PAIR_OWN_SUBJ - Alma 17:34 'went forth and stood to contend'"
        # must-not: a subject of the conjunct's own, through a lone behold, still stops the pair (2 Ne 27:3)
        by_, kids_, span_, i_ = at_("2nephi", (27, 3), "awaketh", "and", 1)
        assert [by_[k].form for k in sorted(by_) if i_ <= k <= i_ + 2] == ["and", "behold", "he"] and \
            pair_site(by_, kids_, span_, i_) is None, "calibration: SEAM_PAIR_OWN_SUBJ - 2 Ne 27:3 'and behold he is faint' is no pair"
    if W131:
        # (3) the count: Alma 22:17's first member is 8 words (splits); Alma 31:26 'and cried, saying:' is 2
        by_, kids_, span_, i_ = at_("alma", (22, 17), "earth", "and")
        h_ = _unit_head_of(i_, by_, kids_, span_)[0]
        r_ = _coord_group(h_, by_, kids_)[0]
        n1_ = len(_own_word_ids(r_, by_, kids_, True, h_))
        assert n1_ == 8 and pair_site(by_, kids_, span_, i_) is None, f"calibration: SEAM_W131 - Alma 22:17 first member 8 words ({n1_})"
        by_, kids_, span_, i_ = at_("alma", (31, 26), "heaven", "and")
        h_ = _unit_head_of(i_, by_, kids_, span_)[0]
        n2_ = len(_own_word_ids(h_, by_, kids_, False))
        assert n2_ == 2, f"calibration: SEAM_W131 - Alma 31:26 'and cried, saying:' counts 2 words ({n2_})"
        # (1) / (2) must split (m107: both verbs carry a complement): Mosiah 19:29 nor, Alma 12:31 whether ... or
        for bk_, cv_, b_, w_ in (("mosiah", (19, 29), "them", "nor"), ("alma", (12, 31), "evil", "or")):
            by_, kids_, span_, i_ = at_(bk_, cv_, b_, w_)
            assert pair_site(by_, kids_, span_, i_) is None, f"calibration: SEAM_W131 - {bk_} {cv_} '{b_} / {w_}' must split (m107)"
        # must join within the bound: Mosiah 23:17 'to preach or to teach' (a pair), Alma 32:19 (oral)
        by_, kids_, span_, i_ = at_("mosiah", (23, 17), "preach", "or")
        assert pair_site(by_, kids_, span_, i_), "calibration: SEAM_W131 - Mosiah 23:17 'to preach or to teach' is a pair"
        for band_ in BANDS:
            assert joined_("mosiah", (23, 17), band_, "authority to preach or to teach"), f"calibration: SEAM_W131 - Mosiah 23:17 ({band_})"
        # (the join is the pair join's, so it needs SEAM_PAIR_HOST: the host line 'and doeth it not, than he that' is all inside
        # the governor's own clause - the subject's relative and the comparative - and W131's nesting alone leaves the seam
        # weighed at 6)
        assert not PAIR_HOST or joined_("alma", (32, 19), "oral", "only believeth, or only hath cause to believe"), \
            f"calibration: SEAM_W131 - Alma 32:19 must join 'only believeth, or only hath cause to believe' ({sim2_('alma', (32, 19), 'oral')})"
        # the nesting: Alma 32:19's or-group is believeth / hath, and '/ and falleth' is no hidden third member of it
        by_, kids_, span_, i_ = at_("alma", (32, 19), "believeth", "or")
        h_ = _unit_head_of(i_, by_, kids_, span_)[0]
        f_, g_ = _coord_group(h_, by_, kids_)
        assert [by_[k].form for k in g_] == ["believeth", "hath"], f"calibration: SEAM_W131 - Alma 32:19 group ({[by_[k].form for k in g_]})"
    if W131 and W144:
        # w144 (a): each cue on its case. nest_(...) = (cue, {lead: group}) for the chain the token after `before word` is in
        def nest_(bk, cv, before, word, nth=0):
            by_, kids_, span_, i_ = at_(bk, cv, before, word, nth)
            h_ = _unit_head_of(i_, by_, kids_, span_)[0]
            r_, ch_ = _chain(h_, by_, kids_)
            cue_, ns_ = _w144_nest(r_, ch_, by_, kids_)
            return cue_, {by_[a].form: [by_[k].form for k in g] for a, g in ns_.items()}, (by_, kids_, span_, i_)
        # (1) a correlative's left edge: "both of the Nephites and of the Lamanites, / or of all them who were numbered" (3 Ne 3:14)
        c_, n_, _x = nest_("3nephi", (3, 14), "lamanites", "or")
        assert c_ == "correlative" and n_ == {"Nephites": ["Nephites", "Lamanites"]}, f"calibration: SEAM_W144 - 3 Ne 3:14 ({c_}, {n_})"
        # (2) a repeated preposition opens a major conjoin: "in sorceries, and in idolatry or idleness, and in babblings, and in
        # envyings and strife" (Alma 1:32); "upon them, or upon the king and his house" (Alma 19:19)
        c_, n_, _x = nest_("alma", (1, 32), "idolatry", "or")
        assert c_ == "opener" and n_ == {"idolatry": ["idolatry", "idleness"], "envyings": ["envyings", "strife"]}, \
            f"calibration: SEAM_W144 - Alma 1:32 ({c_}, {n_})"
        c_, n_, _x = nest_("alma", (19, 19), "them", "or")
        assert c_ == "opener" and n_ == {"king": ["king", "house"]}, f"calibration: SEAM_W144 - Alma 19:19 ({c_}, {n_})"
        # (3) a restatement "or" nests with what it restates: Alma 32:19 (above, by this cue). The detector's measured miss:
        # Alma 12:1 "to explain things beyond, or to unfold the scriptures beyond" shares no content word (its "beyond" is an
        # adverb, then a preposition), so it has no cue and is read whole - either way the pair rule does not join it (its
        # second member is past the bound; Skousen splits it)
        c_, n_, _x = nest_("alma", (32, 19), "believeth", "or")
        assert c_ == "restatement" and n_ == {"believeth": ["believeth", "hath"]}, f"calibration: SEAM_W144 - Alma 32:19 ({c_}, {n_})"
        c_, n_, x_ = nest_("alma", (12, 1), "beyond", "or")
        assert c_ is None and pair_site(*x_) is None, f"calibration: SEAM_W144 - Alma 12:1 ({c_}, {n_})"
        # Alma 41:12 by cue (2), the subordinator read before the frame's subject: "to take a thing … and place it …, / or to
        # place it in a state opposite to its nature"
        c_, n_, _x = nest_("alma", (41, 12), "state", "or")
        assert c_ == "opener" and n_ == {"take": ["take", "place"]}, f"calibration: SEAM_W144 - Alma 41:12 ({c_}, {n_})"
        # (4) no cue: "easily overpower and subject their brethren …, or slay and massacre them" (Alma 49:7) - read whole,
        # the pair rule silent across it, listed for review
        c_, n_, x_ = nest_("alma", (49, 7), "bondage", "or")
        assert c_ is None and pair_site(*x_) is None, f"calibration: SEAM_W144 - Alma 49:7 has no cue ({c_}, {n_})"
        # the higher pair counts the nested group whole: Alma 32:19's first member at "/ and falleth" is the or-group
        by_, kids_, span_, i_ = at_("alma", (32, 19), "believe", "and")
        h_ = _unit_head_of(i_, by_, kids_, span_)[0]
        r_ = _coord_group(h_, by_, kids_)[0]
        assert [by_[k].form for k in _w144_nested(r_, by_, kids_, False)] == ["hath"], \
            f"calibration: SEAM_W144 - Alma 32:19's first member at '/ and falleth' nests 'hath'"
    if W146:
        def tok_(bk, cv, form, nth=0):
            """(by, kids, id) of the nth token `form` in the verse."""
            hits_ = []
            for s_ in get(bk, cv)[1]:
                by_, kids_, span_ = sp._tree(s_)
                hits_ += [(by_, kids_, k) for k in sorted(by_) if (by_[k].form or "") == form]
            assert len(hits_) > nth, f"calibration: SEAM_W146 - '{form}' ({nth}) not found in {bk} {cv}"
            return hits_[nth]
        if "def" in W146_PARTS:
            # must-finds (ledger W140_COMPLEMENT_CONJUNCT, note of 2026-12-06): Alma 60:12 "for I say unto you, … ; and behold it
            # is to your condemnation" is S-a (a performative's content, the conjunct marked by behold); Jacob 7:26 "by saying
            # that the time passed away with us, and also our lives passed away", 3 Ne 18:32 "ye know not but what they will
            # return …, and I shall heal them; and ye shall be the means …" and 3 Ne 18:8 "commanded … that they should take …,
            # and that they should also give" are complement conjuncts
            by_, kids_, k_ = tok_("alma", (60, 12), "condemnation")
            assert sp.clause_conjunct(k_, by_, kids_), "calibration: SEAM_W146 - Alma 60:12 'and behold it is to your condemnation' is S-a"
            for bk_, cv_, f_, n_ in (("jacob", (7, 26), "passed", 1), ("3nephi", (18, 32), "heal", 0),
                                     ("3nephi", (18, 32), "means", 0), ("3nephi", (18, 8), "give", 0)):
                by_, kids_, k_ = tok_(bk_, cv_, f_, n_)
                assert sp.complement_conjunct(k_, by_, kids_) and not sp.clause_conjunct(k_, by_, kids_), \
                    f"calibration: SEAM_W146 - {bk_} {cv_} '{f_}' is a complement conjunct"
            # must-not (atu-method's W146 gate, 2026-12-06): Mosiah 11:16 "and while they were tending their flocks" is a clause
            # with its own subject and verb (S-a) - no join-default reaches a trailing clause (w57). The parse hangs it on
            # "fields" inside "began"'s xcomp, a catenative's complement, no content clause: it stays a clause conjunct, and
            # its line stands in both bands
            by_, kids_, k_ = tok_("mosiah", (11, 16), "tending")
            assert not sp.complement_conjunct(k_, by_, kids_) and sp.clause_conjunct(k_, by_, kids_), \
                "calibration: SEAM_W146 - Mosiah 11:16 'and while they were tending their flocks' is a clause conjunct"
            for band_ in BANDS:
                lines_, sents_ = get("mosiah", (11, 16))
                globals()["CURRENT_VERSE"] = "mosiah 11:16"
                try:
                    out_ = simulate(lines_, sents_, band_)[0]
                finally:
                    globals()["CURRENT_VERSE"] = None
                assert "and while they were tending their flocks." in [x.strip() for x in out_], \
                    f"calibration: SEAM_W146 - Mosiah 11:16 must keep 'and while they were tending their flocks.' ({band_}: {out_})"
            # exclusion (1): the appended "and this because of your iniquities" (1 Ne 3:29, Mosiah 12:12) is no complement
            # conjunct, and stays a clause conjunct
            for bk_, cv_, f_ in (("1nephi", (3, 29), "iniquities"), ("mosiah", (12, 12), "this")):
                by_, kids_, k_ = tok_(bk_, cv_, f_, 1 if (bk_, f_) == ("mosiah", "this") else 0)
                assert sp.appended_clause(k_, by_, kids_) and not sp.complement_conjunct(k_, by_, kids_) \
                    and sp.clause_conjunct(k_, by_, kids_), \
                    f"calibration: SEAM_W146 - {bk_} {cv_} 'and this because …' is an appended clause (S-a)"
        if "app" in W146_PARTS:
            # exclusion (1)'s clause typed S-a (atu-method's eight sites): each is an appended clause and a clause conjunct.
            # Six carry "because" / "for" and were S-a already (clause_conjunct's (6)); the must-finds are the two that were
            # not - Alma 7:11 "and this that the word might be fulfilled" (S-a / S-b, a list member, before) and Ether 3:18
            # "and all this, that this man might know that he was God"
            for bk_, cv_, n_ in (("mosiah", (10, 13), 0), ("mosiah", (25, 13), 0), ("mosiah", (25, 18), 0), ("alma", (7, 11), 0),
                                 ("alma", (31, 38), 1), ("alma", (49, 27), 0), ("3nephi", (20, 26), 0), ("ether", (3, 18), 0)):
                hits_ = []
                for s_ in get(bk_, cv_)[1]:
                    by_, kids_, span_ = sp._tree(s_)
                    hits_ += [(by_, kids_, k) for k in sorted(by_) if (by_[k].form or "") == "this"
                              and (by_[k].deprel or "").startswith("conj")]
                assert hits_, f"calibration: SEAM_W146 app - {bk_} {cv_}: no conjunct 'this'"
                by_, kids_, k_ = hits_[0]
                assert sp.appended_clause(k_, by_, kids_) and sp.clause_conjunct(k_, by_, kids_), \
                    f"calibration: SEAM_W146 app - {bk_} {cv_} '{by_[k_].form}/{k_}' is an appended clause, S-a"
            # w166 (a) / w168 (a)'s frame, each kind of adverbial (framework FW-TEST-FWD, atu-method 1bc8731): reason (Mosiah
            # 25:13 a because-clause, 1 Ne 3:29 a because-phrase), purpose (Alma 7:11), condition (Mosiah 27:16 "and this even
            # if"), accordance (Alma 3:27), an "as" role phrase (3 Ne 7:25), an adverb (Ether 3:14), "all this" (Mosiah 10:13).
            # Must-nots: "be" makes an ordinary clause (1 Ne 22:23 "and this is according"), a relative "that" (Mosiah 13:19
            # "and all that in them is"), a particle then a verb (Hel 14:5 "and this also shall be"), the complementizer
            # (Alma 22:12 "and that because of transgression, man had fallen")
            def dem_after_(bk, cv, lead):
                for s_ in get(bk, cv)[1]:
                    by_ = {int(x.id): x for x in s_}
                    ws_ = [k for k in sorted(by_) if by_[k].upos != "PUNCT"]
                    for n_ in range(len(ws_)):
                        if [(by_[k].form or "").lower() for k in ws_[n_:n_ + len(lead)]] == lead:
                            # the demonstrative: the first this / that of the lead
                            return by_, next(k for k in ws_[n_:n_ + len(lead)] if (by_[k].form or "").lower() in ("this", "that"))
                raise AssertionError(f"calibration: SEAM_W146 app - '{' '.join(lead)}' not found in {bk} {cv}")
            for bk_, cv_, lead_, want_ in (
                    ("mosiah", (25, 13), ["and", "this", "because"], True), ("1nephi", (3, 29), ["and", "this", "because"], True),
                    ("alma", (7, 11), ["and", "this", "that"], True), ("mosiah", (27, 16), ["and", "this", "even"], True),
                    ("alma", (3, 27), ["and", "this", "according"], True), ("3nephi", (7, 25), ["and", "this", "as"], True),
                    ("ether", (3, 14), ["and", "that", "eternally"], True), ("mosiah", (10, 13), ["and", "all", "this"], True),
                    ("1nephi", (22, 23), ["and", "this", "is"], False), ("mosiah", (13, 19), ["and", "all", "that"], False),
                    ("helaman", (14, 5), ["and", "this", "also"], False), ("alma", (22, 12), ["and", "that", "because"], False)):
                by_, d_ = dem_after_(bk_, cv_, lead_)
                assert sp.appended_dem(d_, by_) == want_, \
                    f"calibration: SEAM_W146 app - {bk_} {cv_[0]}:{cv_[1]} '{' '.join(lead_)}' {'is' if want_ else 'is not'} the w166 frame"
            # Ether 3:14 "In me shall all mankind have life, / and that eternally," - the mechanism (w166 (a), FW-TEST-FWD: "It
            # is not gapping, so the remnant rule neither admits nor bars it … a short line … is left to the floor and join
            # rules"; atu-method's correction of a22f38b): (1) the seam is the appended clause's S-a; (2) FW-RBAR-FLOOR does
            # not bar it - the side is three words; (3) the weights: S-a rank 3, nothing else, on a 10-word line - read-aloud
            # pressure 2 (3 + 2 = the threshold, and the S-a clause default past the onset takes it), silent pressure 0
            # (3 < the threshold: joined); (4) the remnant floor never counts its remnants - it passes the line over
            lines_, sents_ = get("ether", (3, 14))
            ln5_ = next(x for x in lines_ if "and that eternally" in x)
            j_ = " ".join(lines_)
            globals()["CURRENT_VERSE"] = "ether 3:14"
            try:
                vv_ = Verse([j_], sents_)
                a_ = len(al(j_[:j_.index(ln5_)]))
                b_ = a_ + len(al(ln5_))
                o_ = len(al(j_[:j_.index(" and that eternally")]))
                c_ = [(ty, s__, i__) for oo, ty, s__, i__ in vv_.cands if oo == o_]
                assert c_ and set(c_[0][0]) == {"S-a"}, f"calibration: SEAM_W146 app - Ether 3:14's seam is S-a ({c_})"
                r_ = score(vv_, a_, o_, b_, *c_[0])
            finally:
                globals()["CURRENT_VERSE"] = None
            nw_ = len(ln5_.split())
            assert r_[0] == 3 and r_[2] == ["S-a rank 3"] and nw_ == 10 and pressure("oral", nw_) == 2 \
                and pressure("silent", nw_) == 0 and THRESHOLD == 5, \
                f"calibration: SEAM_W146 app - Ether 3:14's seam is weighed, not barred: score {r_[0]} {r_[2]}, {nw_} words"
            W146_REMNANT_SKIP.clear()
            for band_, want_ in (("oral", ["In me shall all mankind have life,", "and that eternally,"]),
                                 ("silent", ["In me shall all mankind have life, and that eternally,"])):
                globals()["CURRENT_VERSE"] = "ether 3:14"
                try:
                    out_ = [x.strip() for x in simulate(lines_, sents_, band_)[0]]
                finally:
                    globals()["CURRENT_VERSE"] = None
                assert all(w in out_ for w in want_), f"calibration: SEAM_W146 app - Ether 3:14 ({band_}: {out_})"
            assert not REMNANT_SIM or ("ether 3:14", "oral", "and that eternally,") in W146_REMNANT_SKIP, \
                f"calibration: SEAM_W146 app - the remnant floor must pass Ether 3:14's appended clause over ({W146_REMNANT_SKIP})"
            W146_REMNANT_SKIP.clear()
            for bk_, cv_, before_ in (("alma", (7, 11), " and this that the word"), ("ether", (3, 18), " and all this, that")):
                lines_, sents_ = get(bk_, cv_)
                j_ = " ".join(lines_)
                globals()["CURRENT_VERSE"] = f"{bk_} {cv_[0]}:{cv_[1]}"
                try:
                    vv_ = Verse([j_], sents_)
                finally:
                    globals()["CURRENT_VERSE"] = None
                o_ = len(al(j_[:j_.index(before_)]))
                tys_ = set().union(*(set(ty) for oo, ty, _s, _i in vv_.cands if oo == o_))
                assert "S-a" in tys_ and "S-b" not in tys_, \
                    f"calibration: SEAM_W146 app - {bk_} {cv_[0]}:{cv_[1]} '/{before_}' must be typed S-a ({sorted(tys_)})"
        if "pair" in W146_PARTS:
            # FW-WT-PAIR at a complement conjunct's seam, members whole: 1 Ne 3:25 (2 + 5) holds; Jacob 7:26's first member
            # ("that the time passed away with us", 7) does not - its S-b break is licensed on size
            by_, kids_, k_ = tok_("1nephi", (3, 25), "great")
            assert _cc_pair_holds(int(by_[k_].head), k_, by_, kids_, whole=True), "calibration: SEAM_W146 - 1 Ne 3:25's pair holds"
            by_, kids_, k_ = tok_("jacob", (7, 26), "passed", 1)
            assert not _cc_pair_holds(int(by_[k_].head), k_, by_, kids_, whole=True), \
                "calibration: SEAM_W146 - Jacob 7:26's complement pair is past the bound"
    if PAIR_HOST:
        assert joined_("3nephi", (6, 4), "oral", "And they began again to prosper and to wax great;"), \
            f"calibration: SEAM_PAIR_HOST - 3 Ne 6:4 ({sim2_('3nephi', (6, 4), 'oral')})"
        # must-not: a third member hung on the second verb is still a hidden series (Mosiah 22:3, 8e74ea9)
        assert not joined_("mosiah", (22, 3), "oral", "went forth and stood before the king, and said"), \
            "calibration: SEAM_PAIR_HOST - Mosiah 22:3's hidden series must stay apart"
    if W48_SERIES:
        # B5: the clause conjunct 'and they became' is no member - FW-WT-SHAREDAUX's -1 applies, no series +1
        assert joined_("mosiah", (27, 7), "oral", "And the Lord did visit them and prosper them,"), \
            f"calibration: SEAM_W48_SERIES - Mosiah 27:7 ({sim2_('mosiah', (27, 7), 'oral')})"
        assert joined_("3nephi", (15, 24), "oral", "ye have both heard my voice, and seen me;"), \
            f"calibration: SEAM_W48_SERIES - 3 Ne 15:24 ({sim2_('3nephi', (15, 24), 'oral')})"
        # must-not: Mosiah 18:16's pair still splits (m107, Stan's line)
        assert joined_("mosiah", (18, 16), "oral", "and were filled with the grace of God") and not joined_(
            "mosiah", (18, 16), "oral", "Mormon, and were filled"), "calibration: SEAM_W48_SERIES - Mosiah 18:16 must split"
    if REMNANT_SIM:
        assert joined_("4nephi", (1, 14), "oral", "passed away, and also the seventy and second year,"), \
            f"calibration: SEAM_REMNANT_SIM - 4 Ne 1:14 ({sim2_('4nephi', (1, 14), 'oral')})"
        # must-nots: two remnants stand (Moroni 9:8, orphan); a phrase member is m84's (Mosiah 18:2, Stan's line)
        assert any(x.startswith("and the children upon the flesh of their fathers") for x in sim2_("moroni", (9, 8), "oral")), \
            "calibration: SEAM_REMNANT_SIM - Moroni 9:8's two remnants stand"
        assert any(x.startswith("and also concerning the resurrection of the dead") for x in sim2_("mosiah", (18, 2), "oral")), \
            "calibration: SEAM_REMNANT_SIM - Mosiah 18:2 keeps '/ and also concerning the resurrection'"
        # must-nots, as laid out without the floor: two remnants with a subject of their own (2 Ne 6:7, Mosiah 13:32's verbless
        # this-because clause) and a copular predicate's conjunct, a phrase member (1 Ne 10:6)
        # and a gerund phrase's noun conjunct, a list member (2 Ne 17:25 "the sending forth of oxen, / and the treading")
        for bk_, cv_ in (("2nephi", (6, 7)), ("mosiah", (13, 32)), ("1nephi", (10, 6)), ("2nephi", (17, 25))):
            on_ = sim2_(bk_, cv_, "oral")
            globals()["REMNANT_SIM"] = False
            try:
                off_ = sim2_(bk_, cv_, "oral")
            finally:
                globals()["REMNANT_SIM"] = True
            assert on_ == off_, f"calibration: SEAM_REMNANT_SIM must leave {bk_} {cv_} as laid out ({on_})"
    if M107_SPLIT:
        def sim3_(bk, cv, band):
            lines_, sents_ = get(bk, cv)
            globals()["CURRENT_VERSE"] = f"{bk} {cv[0]}:{cv[1]}"; globals()["CURRENT_BAND"] = band
            BROKEN_SERIES.clear()
            try:
                out_ = simulate(lines_, sents_, band)
            finally:
                globals()["CURRENT_VERSE"] = None
            return [x.strip() for x in (out_[0] if isinstance(out_, tuple) else out_)]
        # must-finds (atu-method's CONJ_CLAUSE gate, class (b)): reported-event pairs, each verb with its own complement,
        # split before the second verb, in the switch's bands (oral by default), with or without CONJ_CLAUSE
        for bk_, cv_, start_ in (("2nephi", (15, 14), "and opened her mouth without measure"),
                                 ("2nephi", (28, 22), "and telleth them there is no hell"),
                                 ("mosiah", (19, 6), "and was about to get upon the tower"),
                                 ("alma", (33, 10), "and wast angry with mine enemies"),
                                 ("jacob", (3, 6), "but will be merciful unto them")):
            for band_ in sorted(M107_BANDS):
                L_ = sim3_(bk_, cv_, band_)
                assert any(x.startswith(start_) for x in L_), f"calibration: SEAM_M107_SPLIT must split {bk_} {cv_} '/ {start_}' ({band_}: {L_})"
        # w141 (a) (m131 ruled): inside a purpose / lest / except frame m107 does not act and the size rule decides - in-frame
        # pairs within the bound are no m107 site; those past it are (on size); outside the frame m107 acts
        for bk_, cv_, second_, frame_, site_ in W141_ANCHORS:
            got_ = w141_sites_(get, bk_, cv_, second_)
            assert got_[:2] == (frame_, site_), f"calibration: SEAM_M107_SPLIT / w141 - {bk_} {cv_} '/ {second_}' (frame, m107 site) {got_[:2]}"
        # the splits the frame's size rule leaves to m107, in the switch's bands
        for bk_, cv_, start_ in (("alma", (58, 15), "and kill us"), ("alma", (44, 14), "and depart with a covenant of peace"),
                                 ("mormon", (5, 24), "and tear you in pieces")):
            for band_ in sorted(M107_BANDS):
                L_ = sim3_(bk_, cv_, band_)
                assert any(x.startswith(start_) for x in L_), f"calibration: SEAM_M107_SPLIT / w141 - {bk_} {cv_} must split on size '/ {start_}' ({band_}: {L_})"
        # FW-WT-SHAREDAUX's pairs keep their join, the switch on or off (Mosiah 18:10 Stan's, Mosiah 27:7)
        for bk_, cv_ in (("mosiah", (18, 10)), ("mosiah", (27, 7))):
            for band_ in BANDS:
                on_ = sim3_(bk_, cv_, band_)
                globals()["M107_SPLIT"] = False
                try:
                    off_ = sim3_(bk_, cv_, band_)
                finally:
                    globals()["M107_SPLIT"] = True
                assert on_ == off_, f"calibration: SEAM_M107_SPLIT must leave {bk_} {cv_} ({band_}) as built ({on_})"
    if W141:
        # W141_PURPOSE_PAIR_JOIN (w141 (a)): in the frame the pair join's size rule decides - must-join 1 Ne 4:36 (5+2, Stan's line),
        # Alma 26:25 (4+2), Mormon 5:22 (4+5); must-split on size Mosiah 2:4 (4+8), Alma 58:15 (8+2), Alma 44:14, Mormon 5:24;
        # outside the frame (m107 still splits) Mosiah 19:29, Mosiah 18:16
        for bk_, cv_, second_, frame_, site_ in W141_ANCHORS:
            got_ = w141_sites_(get, bk_, cv_, second_)
            want_ = (bk_, cv_) in (("1nephi", (4, 36)), ("alma", (26, 25)), ("mormon", (5, 22)))
            assert bool(got_[2]) == want_, f"calibration: SEAM_W141 - {bk_} {cv_} '/ {second_}' pair join {got_[2]} (want {want_})"
        # the lines: the pair join can rejoin a split pair only where its host line is the pair (or, with SEAM_PAIR_HOST, the pair
        # and its governor's clause). On base d8e4007 the default layout already splits 1 Ne 4:36 and Alma 26:25 with "that the
        # Jews might not know …" / "that we destroy them …" on the host line, so the must-join lines need PAIR_HOST
        for bk_, cv_, phrase_ in ((("1nephi", (4, 36), "lest they should pursue us and destroy us."),
                                   ("alma", (26, 25), "lest they overrun us and destroy us.")) if PAIR_HOST else ()):
            for band_ in BANDS:
                lines_, sents_ = get(bk_, cv_)
                globals()["CURRENT_VERSE"] = f"{bk_} {cv_[0]}:{cv_[1]}"; globals()["CURRENT_BAND"] = band_
                BROKEN_SERIES.clear()
                try:
                    L_ = [x.strip() for x in simulate(lines_, sents_, band_)[0]]
                finally:
                    globals()["CURRENT_VERSE"] = None
                assert any(phrase_ in x for x in L_), f"calibration: SEAM_W141 must join {bk_} {cv_} '{phrase_}' ({band_}: {L_})"
    if (PAIR_OWN_SUBJ or W131 or PAIR_HOST or W48_SERIES or REMNANT_SIM) and W48_CLAUSE:
        # the whole set: Omni 1:26 (Stan's three predications) and Mosiah 2:21 unchanged, both bands
        L_ = sim2_("omni", (1, 26), "oral")
        assert "and offer your whole souls as an offering unto him," in L_ and "and continue in fasting and praying," in L_ \
            and any(x.startswith("and endure to the end") for x in L_), f"calibration: W48_CLAUSE set - Omni 1:26 ({L_})"
        for band_ in BANDS:
            assert any("may live and move and do according to your own will" in x for x in sim2_("mosiah", (2, 21), band_)), \
                f"calibration: W48_CLAUSE set - Mosiah 2:21 ({band_})"
    # SEAM_W115A: Alma 5:9 'And again I ask, / were the bands of death broken' is weighed with the join-default; a
    # performative frame + a that content clause stays barred (Alma 5:9's own 'And I say unto you / that they are saved')
    if W115A:
        lines_, sents_ = get("alma", (5, 9))
        j_ = " ".join(lines_)
        globals()["CURRENT_VERSE"] = "alma 5:9"
        v_ = Verse([j_], sents_)
        def at_(before, at):
            o_ = len(al(j_[:j_.index(before + at) + len(before)]))
            return [score(v_, 0, o, len(al(j_)), ty, s_, i_) for o, ty, s_, i_ in v_.cands if o == o_]
        r_ = at_("And again I ask, ", "were the bands")
        assert r_ and all(x[0] is not None and not any("join-default" in w for w in x[2]) for x in r_), \
            f"calibration: SEAM_W115A - Alma 5:9 '/ were the bands' must be a quotation by mood (no join-default) ({r_})"
        r_ = at_("And I say unto you ", "that they are saved")
        # bound as indirect speech: barred, or under SEAM_W121 (w121 (b)) weighed under its heavy join-default - never a mood seam
        bound_ = lambda x: x[0] is None or (W121 and any("(w121 (b)" in w for w in x[2]))
        assert r_ and all(bound_(x) for x in r_), f"calibration: SEAM_W115A - '/ that they are saved' must stay barred ({r_})"
        globals()["CURRENT_VERSE"] = None
        globals()["CURRENT_VERSE"] = None
        # must-find, imperative mood: 3 Ne 12:44 'But behold I say unto you, / love your enemies' - a quotation, no join-default
        lines_, sents_ = get("3nephi", (12, 44))
        j_ = " ".join(lines_)
        globals()["CURRENT_VERSE"] = "3nephi 12:44"
        v_ = Verse([j_], sents_)
        r_ = at_("But behold I say unto you, ", "love your enemies")
        assert r_ and all(x[0] is not None and not any("join-default" in w for w in x[2]) for x in r_), \
            f"calibration: SEAM_W115A - 3 Ne 12:44 '/ love your enemies' must be a quotation by mood ({r_})"
        # must-not: the frame is never cut from its own addressee (Alma 7:15 'Yea, I say / unto you come and fear not')
        lines_, sents_ = get("alma", (7, 15))
        j_ = " ".join(lines_)
        globals()["CURRENT_VERSE"] = "alma 7:15"
        v_ = Verse([j_], sents_)
        r_ = at_("Yea, I say ", "unto you come")
        assert all(x[0] is None for x in r_), f"calibration: SEAM_W115A - Alma 7:15 '/ unto you' must stay barred ({r_})"
        globals()["CURRENT_VERSE"] = None
        # must-nots (Stan's narrowing): an if-question and a that-request stay bound under the indirect-speech bar
        for bk_, cv_, before_, at__ in (("2nephi", (31, 19), "I would ask ", "if all is done"),
                                       ("mosiah", (4, 10), "ask in sincerity of heart ", "that he would forgive you")):
            lines_, sents_ = get(bk_, cv_)
            j_ = " ".join(lines_)
            globals()["CURRENT_VERSE"] = f"{bk_} {cv_[0]}:{cv_[1]}"
            v_ = Verse([j_], sents_)
            r_ = at_(before_, at__)
            assert r_ and all(bound_(x) for x in r_), \
                f"calibration: SEAM_W115A - {bk_} {cv_} '/ {at__}' (indirect) must stay bound ({r_})"
        # w115 (a) wish (Quirk §3.60): Mosiah 4:23 and 12:26 'I say unto you, / wo be unto …' are a change of mood
        for bk_, cv_, before_, at__ in (("mosiah", (4, 23), "I say unto you, ", "wo be unto that man"),
                                       ("mosiah", (12, 26), "I say unto you, ", "wo be unto you")):
            lines_, sents_ = get(bk_, cv_)
            j_ = " ".join(lines_)
            globals()["CURRENT_VERSE"] = f"{bk_} {cv_[0]}:{cv_[1]}"
            v_ = Verse([j_], sents_)
            r_ = at_(before_, at__)
            assert r_ and all(x[0] is not None and not any("join-default" in w for w in x[2]) for x in r_), \
                f"calibration: SEAM_W115A - {bk_} {cv_} '/ {at__}' must be a change of mood (wish / address) ({r_})"
        # must-not: a mandative 'that … be' has a mark - never a wish (2 Ne 2:? 'that ye be cut off' found at run time)
        hit_ = False
        for s_ in get("2nephi", (1, 17))[1] + get("2nephi", (1, 21))[1] + get("2nephi", (1, 22))[1]:
            by_, kids_, _ = sp._tree(s_)
            for k_, x_ in by_.items():
                if (x_.form or "").lower() == "be" and x_.head and int(x_.head) in by_ and any(
                        (by_[m].form or "").lower() == "that" and (by_[m].deprel or "") == "mark" for m in kids_.get(int(x_.head), [])):
                    hit_ = True
                    assert not _wish(by_[int(x_.head)], by_, kids_), "calibration: SEAM_W115A - a mandative 'that … be' is no wish"
        assert hit_, "calibration: SEAM_W115A - the mandative must-not (2 Ne 1:17 'that ye be cut off') was not found"
        # must-find (over-merge lens): a leading answer particle is skipped - Alma 24:13 'Behold, I say unto you, / Nay, let us
        # retain our swords' is a command
        lines_, sents_ = get("alma", (24, 13))
        j_ = " ".join(lines_)
        globals()["CURRENT_VERSE"] = "alma 24:13"
        v_ = Verse([j_], sents_)
        r_ = at_("I say unto you, ", "Nay, let us retain")
        assert r_ and all(x[0] is not None and not any("join-default" in w for w in x[2]) for x in r_), \
            f"calibration: SEAM_W115A - Alma 24:13 '/ Nay, let us retain' must be a command ({r_})"
        # must-not: 'there be' is no wish (Alma 7:7); a bare 'Nay' is no predicating content (Alma 11:24): both join-default
        import copy as _copy
        for bk_, cv_, before_, at__ in (("alma", (7, 7), "I say unto you ", "there be many things"),
                                       ("mosiah", (1, 5), "I say unto you, ", "my sons"),
                                       ("alma", (11, 24), "I say unto you, ", "Nay, thou knowest")):
            lines_, sents_ = get(bk_, cv_)
            if cv_ == (1, 5):
                # Mosiah 1:5 on the corrected tree (the live parse hangs the main clause 'our fathers would have dwindled'
                # as ccomp deep inside the conditional; routed to the parse audit): 'were it not for these things' is the
                # conditional (advcl) of 'dwindled', which is the content (ccomp) of 'say'. The address sits in frame position
                sents_ = _copy.deepcopy(sents_)
                by_ = {int(x.id): x for x in sents_[0] if str(x.id).isdigit()}
                assert (by_[14].form, by_[53].form, by_[2].form) == ("things", "dwindled", "say"), "calibration: Mosiah 1:5 ids moved"
                by_[53].head, by_[53].deprel = "2", "ccomp"
                by_[14].head, by_[14].deprel = "53", "advcl"
            j_ = " ".join(lines_)
            globals()["CURRENT_VERSE"] = f"{bk_} {cv_[0]}:{cv_[1]}"
            v_ = Verse([j_], sents_)
            r_ = at_(before_, at__)
            # the performative's join-default, or - for a that-clause content under SEAM_W121 - indirect speech's: a join-default
            # either way, never the mood's clause seam
            # (or, with SEAM_W121 off, the indirect-speech bar a that-clause content still carries)
            assert r_ and all(x[0] is None or any(w.startswith("join-default:") for w in x[2]) for x in r_), \
                f"calibration: SEAM_W115A - {bk_} {cv_} '/ {at__}' must carry the join-default, not a change of mood ({r_})"
        # must-find: 2 Ne 33:13 '/ Farewell until that great day shall come' on the parse audit's adjudicated tree (atu-method
        # 2-evidence/parse-audit/runs/pilot-2026-12-05-confirmed.json: Farewell INTJ, 'come' advcl>Farewell), applied in memory
        import copy as _copy
        lines_, sents_ = get("2nephi", (33, 13))
        sents_ = _copy.deepcopy(sents_)
        by_ = {int(x.id): x for x in sents_[0] if str(x.id).isdigit()}
        assert (by_[40].form, by_[46].form) == ("Farewell", "come"), "calibration: SEAM_W115A - 2 Ne 33:13 token ids moved"
        assert by_[6].form == "brethren", "calibration: SEAM_W115A - 2 Ne 33:13 token ids moved"
        by_[40].upos = "INTJ"; by_[46].head = "40"; by_[6].deprel = "vocative"   # the audit: brethren nsubj -> vocative
        j_ = " ".join(lines_)
        globals()["CURRENT_VERSE"] = "2nephi 33:13"
        v_ = Verse([j_], sents_)
        r_ = at_("from the dust: ", "Farewell until")
        assert r_ and all(x[0] is not None and not any("join-default" in w for w in x[2]) for x in r_), \
            f"calibration: SEAM_W115A - 2 Ne 33:13 '/ Farewell until' must be predicating content ({r_})"
        # must-not: Alma 5:6's address hangs on the frame ('my brethren' appos>you): the break after the address stays
        lines_, sents_ = get("alma", (5, 6))
        j_ = " ".join(lines_)
        globals()["CURRENT_VERSE"] = "alma 5:6"
        v_ = Verse([j_], sents_)
        r_ = at_("I say unto you, ", "my brethren")
        assert not any(x[0] is not None and not any("join-default" in w for w in x[2]) for x in r_), \
            f"calibration: SEAM_W115A - Alma 5:6 '/ my brethren' must not open as the content's address ({r_})"
        globals()["CURRENT_VERSE"] = None
        # must-not: an inverted CONDITIONAL is no change of mood - Alma 37:9 'Yea, I say unto you, / were it not for these
        # things, … Ammon … could not have convinced' carries the join-default (weighed), not the mood's clause seam
        lines_, sents_ = get("alma", (37, 9))
        j_ = " ".join(lines_)
        globals()["CURRENT_VERSE"] = "alma 37:9"
        v_ = Verse([j_], sents_)
        r_ = at_("Yea, I say unto you, ", "were it not for these things")
        assert r_ and all(any("join-default: a first-person performative" in w for w in x[2]) for x in r_), \
            f"calibration: SEAM_W115A - Alma 37:9 '/ were it not' is a conditional, not a question ({r_})"
        globals()["CURRENT_VERSE"] = None
    # SEAM_FROM_OBJ, w112 (e): must-finds barred at the from-phrase, must-nots not barred by this bar
    if FROM_OBJ:
        def w112e_at(bk, cv, before, at):
            lines_, sents_ = get(bk, cv)
            j_ = " ".join(lines_)
            globals()["CURRENT_VERSE"] = f"{bk} {cv[0]}:{cv[1]}"
            v_ = Verse([j_], sents_)
            o_ = len(al(j_[:j_.index(before + at) + len(before)]))
            r_ = [score(v_, 0, o, len(al(j_)), ty, s_, i_) for o, ty, s_, i_ in v_.cands if o == o_]
            globals()["CURRENT_VERSE"] = None
            return r_
        for bk, cv, before, at in (("1nephi", (5, 14), "household ", "from perishing"),
                                   ("alma", (58, 8), "country ", "from falling"),
                                   ("omni", (1, 6), "preserved them ", "from falling"),
                                   ("omni", (1, 2), "the Nephites, ", "from falling"),
                                   ("alma", (9, 10), "preserved them ", "from being destroyed")):
            r_ = w112e_at(bk, cv, before, at)
            assert r_ and all(x[0] is None and "w112 (e)" in " ".join(x[2]) for x in r_), \
                f"calibration: w112 (e) - {bk} {cv} '/ {at}' must be barred by w112 (e) ({r_})"
        # must-finds on the parse: every one has its from-phrase found (the scored seam may not exist where the line is short)
        for bk, cv, vb in (("1nephi", (5, 14), "preserve"), ("alma", (58, 8), "defend"), ("omni", (1, 6), "kept"),
                           ("omni", (1, 2), "preserve")):
            _, sents_ = get(bk, cv)
            assert any(any((sp._tree(s)[0][vid].form or "") == vb for vid in _w112e_from_ids(*sp._tree(s)[:2]).values())
                       for s in sents_), f"calibration: w112 (e) - {bk} {cv}: no from-phrase found on '{vb}'"
        # must-nots: a verb off the list (2 Ne 10:8 gathered … from), a time from-phrase (2 Ne 1:24 kept … from the time)
        for bk, cv, word in (("2nephi", (10, 8), "gathered"), ("2nephi", (1, 24), "kept")):
            _, sents_ = get(bk, cv)
            for s in sents_:
                by_, kids_, _ = sp._tree(s)
                assert not any((by_[vid].form or "") == word for vid in _w112e_from_ids(by_, kids_).values()), \
                    f"calibration: w112 (e) must not reach {bk} {cv} '{word} … from'"

    def sim_(bk, cv, band):
        """The verse laid out in one band, and whether it went to review past the outer bound (OUTER_REVIEW)."""
        globals()["CURRENT_VERSE"] = sp.VERSE_TAG = f"{bk} {cv[0]}:{cv[1]}"
        OUTER_REVIEW.discard((CURRENT_VERSE, band))
        out_, _a = simulate(*get(bk, cv), band)
        rv_ = (CURRENT_VERSE, band) in OUTER_REVIEW
        globals()["CURRENT_VERSE"] = None
        return out_, rv_

    def seam_why(bk, cv, before, at):
        """score()'s reasons at the seam before `at` (the whole verse as one line), one list per candidate there."""
        lines_, sents_ = get(bk, cv)
        j_ = " ".join(lines_)
        globals()["CURRENT_VERSE"] = f"{bk} {cv[0]}:{cv[1]}"
        v_ = Verse([j_], sents_)
        o_ = len(al(j_[:j_.index(before + at) + len(before)]))
        r_ = [score(v_, 0, o, len(al(j_)), ty, s_, i_) for o, ty, s_, i_ in v_.cands if o == o_]
        globals()["CURRENT_VERSE"] = None
        return r_
    # SEAM_W135 (w135 (a) and (c); ledger PURPOSE_INFINITIVAL_VS_FINITE; atu-method's ruling on ab8add3)
    if W135:
        # (c) must-find, Omni 1:2 under SEAM_FROM_OBJ's gate (w112 (e)'s from-bar on: "/ from falling" barred, its canonical
        # review state): FW-SIZE-OUTER names "…I fought much with the sword / to preserve my people …" open past the bound.
        # atu-method's recalibration (the test yields): "preserve" is advcl of "fought", the verb of the clause it trails (i);
        # "sword" is a preposition's object and the infinitive hangs on the verb, (iii)'s exception. Without W135 it is in review
        fo_ = FROM_OBJ
        try:
            globals()["FROM_OBJ"] = True
            for band_ in BANDS:
                globals()["W135"] = False
                out_, rv_ = sim_("omni", (1, 2), band_)
                assert rv_, f"calibration: SEAM_W135 - Omni 1:2 ({band_}) must be in review without w135 (c) ({out_})"
                globals()["W135"] = True
                out_, rv_ = sim_("omni", (1, 2), band_)
                assert not rv_ and any(ln.endswith("I fought much with the sword") for ln in out_) \
                    and any(ln.startswith("to preserve my people") for ln in out_), \
                    f"calibration: SEAM_W135 + FROM_OBJ - Omni 1:2 ({band_}) must split '…with the sword / to preserve' ({out_})"
        finally:
            globals()["FROM_OBJ"] = fo_
            globals()["W135"] = True
        _l, sents_ = get("omni", (1, 2))
        hit_ = [w135_purpose_open(x, *sp._tree(s)[:2]) for s in sents_ for x in s if (x.form or "") == "preserve"]
        assert hit_ == [None], f"calibration: SEAM_W135 - Omni 1:2 'to preserve' must pass the purpose test ({hit_})"
        # must-not: a noun complement inside a PP, the infinitive acl of the noun - Alma 58:12 "fixed with a determination /
        # to conquer our enemies": the test refuses it, and past the bound the w47 [undecided] reading still holds the seam
        _l, sents_ = get("alma", (58, 12))
        hit_ = [w135_purpose_open(x, *sp._tree(s)[:2]) for s in sents_ for x in s
                if (x.form or "") == "conquer" and (x.deprel or "").startswith("acl")]
        assert hit_ and all(hit_), f"calibration: SEAM_W135 - Alma 58:12 'to conquer' (acl of the noun) must fail the test ({hit_})"
        try:
            globals()["W135_PAST"] = True
            r_ = seam_why("alma", (58, 12), "determination ", "to conquer")
        finally:
            globals()["W135_PAST"] = False
        assert r_ and all(x[0] is None and "[undecided]" in " ".join(x[2]) for x in r_), \
            f"calibration: SEAM_W135 - Alma 58:12 '/ to conquer' must stay w47's [undecided] past the bound ({r_})"
        # (c) must-not: Mormon 4:1's "to battle" is "to" + the noun (w134 (a)) - the line stays long, in review
        for band_ in BANDS:
            out_, rv_ = sim_("mormon", (4, 1), band_)
            assert rv_ and any("the Nephites did go up with their armies to battle against the Lamanites" in ln for ln in out_), \
                f"calibration: SEAM_W135 - Mormon 4:1 ({band_}) must stay long, in review ({out_})"
        # (c) must-not: 1 Ne 2:11 "had led them out of the land of Jerusalem, … / to perish in the wilderness" - an
        # object-controlled result, not the main clause's purpose (test (ii)); the seam stays shut in both bands
        for band_ in BANDS:
            out_, rv_ = sim_("1nephi", (2, 11), band_)
            assert not any(ln.startswith("to perish in the wilderness") for ln in out_), \
                f"calibration: SEAM_W135 - 1 Ne 2:11 '/ to perish' must not open ({band_}: {out_})"
        _l, sents_ = get("1nephi", (2, 11))
        hit_ = [w135_purpose_open(x, *sp._tree(s)[:2]) for s in sents_ for x in s
                if (x.form or "") in ("perish", "leave") and (x.deprel or "").startswith("advcl")]
        # ("led" now passes (i), the verb of the clause the infinitive trails; its object "them" shuts both seams at (ii))
        assert len(hit_) == 2 and all(h_ and h_.startswith("(ii)") for h_ in hit_), \
            f"calibration: SEAM_W135 - 1 Ne 2:11 'to leave' / 'to perish' must fail the purpose test at (ii) ({hit_})"
        # (a) the two keep weights, ratio unset (no ratio ships; the gold pilot sets it, FW-KEEP-R7): the infinitival purpose
        # site carries its own reason; at ratio 1 its weight and ceiling equal the finite ones
        r_ = seam_why("mosiah", (18, 32), "together ", "to hear the word")
        assert r_ and all(x[0] is not None and any(w.startswith("join-default: purpose infinitive") for w in x[2]) for x in r_), \
            f"calibration: SEAM_W135 - Mosiah 18:32 '/ to hear' must carry the infinitival purpose weight ({r_})"
        r_ = seam_why("mosiah", (18, 10), "commandments, ", "that he may pour out")
        assert r_ and all(any(w == "join-default: reason / purpose (-2)" for w in x[2]) for x in r_), \
            f"calibration: SEAM_W135 - Mosiah 18:10 '/ that he may pour out' must keep the finite purpose weight ({r_})"
        if W135_RATIO == 1.0:
            assert (W135_INF_JD, W135_INF_CEIL) == (-2, W57D_PURPOSE_CEIL), \
                f"calibration: SEAM_W135 - at ratio 1 the infinitival weight and ceiling are the finite ones ({W135_INF_JD}, {W135_INF_CEIL})"
        out_, _r = sim_("mosiah", (18, 10), "oral")
        assert "that he may pour out his Spirit more abundantly upon you?" in out_, \
            f"calibration: SEAM_W135 - Mosiah 18:10 must keep its finite purpose break ({out_})"
        out_, _r = sim_("mosiah", (18, 32), "oral")
        assert any(ln.startswith("Therefore on the day that they were assembling themselves together to hear the word") for ln in out_), \
            f"calibration: SEAM_W135 - Mosiah 18:32 must keep its join ({out_})"
    # SEAM_SYLLABLE_BOUND (frame-batch 07b52a4; ledger OUTER_BOUND_WORD_PROXY), atu-method's definition: within the bound is
    # at most 35 syllables ONLY (35 within, the frame-marker not counted) - never "within 25 words or within 35 syllables".
    # Added to frame-batch's own calibration (1 Ne 7:12, 1 Ne 6:6, Ether 1:43): Alma 19:11 and Mosiah 18:10 count 35 and
    # are within; 3 Ne 2:18's 24-word, 43-syllable line is past the bound though under 25 words
    if SYLLABLE_BOUND:
        n_ = line_syllables("what have you against being baptized in the name of the Lord, as a witness before him that ye "
                            "have entered into a covenant with him,".split())
        assert n_ == 35, f"calibration: SEAM_SYLLABLE_BOUND - Mosiah 18:10's line must count 35 syllables ({n_})"
        # the one helper (within_bound): 35 is within, whatever the word count (Mosiah 18:10 is 26 words)
        assert within_bound("what have you against being baptized in the name of the Lord, as a witness before him that ye "
                            "have entered into a covenant with him,".split()), \
            "calibration: SEAM_SYLLABLE_BOUND - Mosiah 18:10's 35-syllable line must be within the bound (within_bound)"
        for band_ in BANDS:
            out_, _r = sim_("1nephi", (6, 6), band_)
            assert len(out_) == 1, f"calibration: SEAM_SYLLABLE_BOUND - 1 Ne 6:6 ({band_}) must keep its one line ({out_})"
        # must-not: Alma 19:11 (35 syllables) laid out as one line is not force-split "she watched / over the bed"
        lines_, sents_ = get("alma", (19, 11))
        assert line_syllables(" ".join(lines_).split()) == 35, \
            f"calibration: SEAM_SYLLABLE_BOUND - Alma 19:11 must count 35 ({line_syllables(' '.join(lines_).split())})"
        for band_ in BANDS:
            globals()["CURRENT_VERSE"] = "alma 19:11"
            out_, _a = simulate([" ".join(lines_)], sents_, band_)
            globals()["CURRENT_VERSE"] = None
            assert not any(ln.endswith("she watched") for ln in out_), \
                f"calibration: SEAM_SYLLABLE_BOUND - Alma 19:11 ({band_}) must not be cut 'she watched / over the bed' ({out_})"
        # must-find: 3 Ne 2:18's 24-word line counts 43 syllables - past the bound under the syllable reading, so split_line
        # treats it as past (forced / OUTER_ATU), not as within the 25-word proxy
        # (the engine's input line "and because of the wickedness … did gain many advantages over them.")
        hit_ = [ln for ln in get("3nephi", (2, 18))[0] if ln.startswith("and because of the wickedness")]
        assert hit_ and all(line_syllables(ln.split()) == 43 for ln in hit_), \
            f"calibration: SEAM_SYLLABLE_BOUND - 3 Ne 2:18's 24-word line must count 43 ({[(ln, line_syllables(ln.split())) for ln in hit_]})"
        assert not within_bound(hit_[0].split()), "calibration: SEAM_SYLLABLE_BOUND - 3 Ne 2:18's 24-word line must be past the bound"
        for band_ in BANDS:     # laid out past the bound: split at a complete-ATU seam, or to review (OUTER_ATU) - never kept as within
            out_, rv_ = sim_("3nephi", (2, 18), band_)
            assert rv_ or hit_[0] not in out_, f"calibration: SEAM_SYLLABLE_BOUND - 3 Ne 2:18 ({band_}) kept whole outside review ({out_})"
        assert within_bound("Wherefore, I shall give commandment unto my seed, that they shall not occupy these plates with "
                                     "things which are not of worth unto the children of men.".split()), \
            "calibration: SEAM_SYLLABLE_BOUND - 1 Ne 6:6 (26 words, 35 syllables) must be within the bound"
    # SEAM_W164 (w164 (a), w167 (a), w165 (a); FW-BAR-COMP's prepositional-object list)
    if W164:
        def w164_at_(bk, cv, end, start):
            """(candidates at the seam end / start, the w164 reasons among them) - the whole verse as one line"""
            r_ = seam_why(bk, cv, end + " ", start)
            return r_, [x for x in r_ if any("w164" in w or "w165" in w or "w167" in w for w in x[2])]
        # must-finds (bars): Stan's Alma 48:25 "rejoice / over" (w164 (a)) and Alma 50:5 "approach / near" (w167 (a)); the
        # sourced and carried pairs at their graded sites; the passives w165 (a) lists. Every candidate there is barred by
        # the list (a site with no candidate cannot break: nothing to bar)
        for bk_, cv_, end_, start_ in (("alma", (48, 25), "should rejoice", "over"), ("alma", (50, 5), "approach", "near"),
                                       ("alma", (49, 1), "approaching", "towards"),
                                       ("2nephi", (4, 9), "I leave", "unto"), ("alma", (52, 21), "resolved", "upon"),
                                       ("2nephi", (6, 13), "who wait", "for"), ("alma", (24, 15), "stand", "before"),
                                       ("jacob", (4, 12), "and attain", "to"),
                                       ("alma", (6, 5), "deprived", "of"), ("alma", (7, 1), "confined", "to"),
                                       ("alma", (22, 31), "filled", "with"), ("moroni", (7, 48), "filled", "with"),
                                       ("ether", (14, 21), "covered", "with"), ("1nephi", (10, 12), "compared", "like"),
                                       ("1nephi", (15, 12), "compared", "unto")):
            r_, hit_ = w164_at_(bk_, cv_, end_, start_)
            assert all(x[0] is None for x in r_) and (not r_ or hit_), \
                f"calibration: SEAM_W164 must-find {bk_} {cv_} '{end_} / {start_}' must be barred by the list ({r_})"
        # Alma 48:25's published break (an engine break) is gone in both bands
        for band_ in BANDS:
            out_, _rv = sim_("alma", (48, 25), band_)
            assert not any(a_.rstrip(",;:").endswith("rejoice") and b_.startswith("over") for a_, b_ in zip(out_, out_[1:])), \
                f"calibration: SEAM_W164 - Alma 48:25 ({band_}) must not break 'rejoice / over' ({out_})"
        # weights, not bars: the W rows score a join weight and stay licensed (Alma 21:21 "reign / over", Mormon 5:11
        # "sorrow / for", 3 Ne 3:3 "stand / against")
        for bk_, cv_, end_, start_ in (("alma", (21, 21), "reign", "over"), ("mormon", (5, 11), "sorrow", "for"),
                                       ("3nephi", (3, 3), "stand", "against")):
            r_ = seam_why(bk_, cv_, end_ + " ", start_)
            assert r_ and all(x[0] is not None and any("w164 (a)" in w and "join weight" in w for w in x[2]) for x in r_), \
                f"calibration: SEAM_W164 weight {bk_} {cv_} '{end_} / {start_}' must be a join weight, not a bar ({r_})"
        # must-nots: the unlisted passives stay in review, no bar (w165 (a)): Mosiah 8:8 "peopled / with", Alma 42:1
        # "consigned / to"; and an active fill / cover with stays W142's, not this list's (1 Ne 6:6 occupy is W142's too)
        for bk_, cv_, end_, start_ in (("mosiah", (8, 8), "peopled", "with"), ("alma", (42, 1), "consigned", "to")):
            r_, hit_ = w164_at_(bk_, cv_, end_, start_)
            assert not hit_, f"calibration: SEAM_W164 must-not {bk_} {cv_} '{end_} / {start_}' is unlisted ({r_})"
        W164_LOG.clear()
    # SEAM_M119_SITE (the three tests fixed; JD_PURPOSE's "to" the same way): must-find 1 Ne 8:4; must-nots; Mosiah 26:17 held
    if M119_SITE and M119:
        def sites_(bk, cv):
            """[(subordinator, prev word, old verdict, new verdict)] for every for / because in the verse"""
            out_ = []
            for s_ in get(bk, cv)[1]:
                by_, kids_, _ = sp._tree(s_)
                for k_, x_ in sorted(by_.items()):
                    if (x_.form or "").lower() in ("for", "because"):
                        w2_ = [by_[j] for j in sorted(by_) if j >= k_]
                        globals()["M119_SITE"] = False
                        old_ = _m119_site(k_, w2_, by_, kids_)
                        globals()["M119_SITE"] = True
                        new_ = _m119_site(k_, w2_, by_, kids_)
                        out_.append(((x_.form or "").lower(), (by_[k_ - 1].form or "").lower() if k_ - 1 in by_ else "",
                                     old_, new_))
            return out_
        # must-find: 1 Ne 8:4 "…because of you; for behold, methought I saw" - the for-clause is an m119 site and breaks
        assert any(f_ == "for" and not o_ and n_ for f_, _p, o_, n_ in sites_("1nephi", (8, 4))), \
            f"calibration: SEAM_M119_SITE - 1 Ne 8:4's for-clause must become an m119 site ({sites_('1nephi', (8, 4))})"
        out_, _rv = sim_("1nephi", (8, 4), "oral")
        assert any(x.startswith("for behold, methought") for x in out_), \
            f"calibration: SEAM_M119_SITE - 1 Ne 8:4 (oral) must break before 'for behold, methought' ({out_})"
        # must-nots: no for / because in these verses becomes a site (Alma 32:39 the because-clause's own copula; Alma 41:10
        # interposed; Mosiah 13:25, Alma 12:4 "for to"; Mormon 4:11 "for man to write"; Omni 1:12 the absolute participle)
        for bk_, cv_ in (("alma", (32, 39)), ("alma", (41, 10)), ("mosiah", (13, 25)), ("alma", (12, 4)), ("mormon", (4, 11)),
                         ("omni", (1, 12))):
            fl_ = [x for x in sites_(bk_, cv_) if not x[2] and x[3]]
            assert not fl_, f"calibration: SEAM_M119_SITE must-not - {bk_} {cv_} must not gain an m119 site ({fl_})"
        # must-not (JD_PURPOSE's "to"): "for ye ought to tremble" (Mosiah 15:26) is no purpose; a for-to infinitive and a
        # that + may purpose keep it (Mosiah 13:25 "for to keep"; 1 Ne 3:25 "that we might obtain")
        r_ = seam_why("mosiah", (15, 26), "before God, ", "for ye ought")
        assert r_ and not any("JD_PURPOSE" in x[2] for x in r_), \
            f"calibration: SEAM_M119_SITE - Mosiah 15:26 'for ye ought to tremble' must not be read as a purpose ({r_})"
        r_ = seam_why("mosiah", (13, 25), "all these things ", "for to keep")
        assert r_ and all("JD_PURPOSE" in x[2] for x in r_ if x[0] is not None), \
            f"calibration: SEAM_M119_SITE - Mosiah 13:25 'for to keep' stays a purpose ({r_})"
        # MUST-HOLD: Mosiah 26:17 (Stan's a19 line, m92) stays joined in both bands; the fix flips its because (R3: "art"
        # is the governor's copula), so the hold carries it
        assert any(f_ == "because" and not o_ and n_ for f_, _p, o_, n_ in sites_("mosiah", (26, 17))), \
            "calibration: SEAM_M119_SITE - the fix flips Mosiah 26:17's because (the hold's premise; drop the hold if not)"
        for band_ in BANDS:
            out_, _rv = sim_("mosiah", (26, 17), band_)
            assert any("blessed art thou because thou hast established" in x for x in out_), \
                f"calibration: SEAM_M119_SITE - Mosiah 26:17 ({band_}) must stay joined (a19, m92) ({out_})"
        globals()["M119_SITE"] = True
        M119_SITE_LOG.clear()
    # SEAM_W142 (w142 (b); ledger W142_WITH_OBJECT_BAR)
    if W142:
        # must-find: 1 Ne 6:6 (pinned in final-pins.json; seam_sim never reads the pins) - "/ with things" barred; with
        # SEAM_SYLLABLE_BOUND (no forced split within 35 syllables) the verse keeps its one line in both bands
        r_ = seam_why("1nephi", (6, 6), "plates ", "with things")
        assert r_ and all(x[0] is None and "w142 (b)" in " ".join(x[2]) for x in r_), \
            f"calibration: SEAM_W142 - 1 Ne 6:6 '/ with things' must be barred by w142 (b) ({r_})"
        sb_ = SYLLABLE_BOUND
        try:
            globals()["SYLLABLE_BOUND"] = True
            for band_ in BANDS:
                out_, _r = sim_("1nephi", (6, 6), band_)
                assert any("occupy these plates with things which are not of worth unto the children of men" in ln for ln in out_), \
                    f"calibration: SEAM_W142 + SYLLABLE_BOUND - 1 Ne 6:6 ({band_}) must keep the with-phrase on its verb's line ({out_})"
        finally:
            globals()["SYLLABLE_BOUND"] = sb_
        # must-nots: an instrument with on a verb off the list (Alma 60:30 "smite you with the sword"); a passive list verb
        # (Moroni 8:17 "filled with charity", Alma 49:22 "were filled up in a measure with their dead"); serve, off the list
        # and not a review verb (Mosiah 2:21 "serve him with all your whole souls", manner); a review verb is found but never
        # barred (Alma 2:14 "arm his men / with all manner of weapons")
        for bk, cv in (("alma", (60, 30)), ("moroni", (8, 17)), ("alma", (49, 22)), ("mosiah", (2, 21))):
            _l, sents_ = get(bk, cv)
            assert not any(_w142_with_ids(*sp._tree(s)[:2], W142_TIER1 | W142_TIER2 | W142_REVIEW_VERBS) for s in sents_), \
                f"calibration: SEAM_W142 must not reach {bk} {cv}"
        r_ = seam_why("alma", (60, 30), "smite you ", "with the sword")
        assert not any("w142" in " ".join(x[2]) for x in r_), f"calibration: SEAM_W142 must not bar Alma 60:30 '/ with the sword' ({r_})"
        _l, sents_ = get("alma", (2, 14))
        assert any(_w142_with_ids(*sp._tree(s)[:2], W142_REVIEW_VERBS) for s in sents_), \
            "calibration: SEAM_W142 - Alma 2:14 'arm his men with' must be found as a review site"
        r_ = seam_why("alma", (2, 14), "his men ", "with all manner")
        assert not any("w142" in " ".join(x[2]) for x in r_), f"calibration: SEAM_W142 must not bar Alma 2:14's review verb ({r_})"
        # only the seam at the with is barred: a clause inside the with-phrase stays open (Mosiah 2:38 "…and anguish, / which")
        r_ = seam_why("mosiah", (2, 38), "anguish, ", "which is like")
        assert not any("w142" in " ".join(x[2]) for x in r_), f"calibration: SEAM_W142 must not bar Mosiah 2:38 '/ which is like' ({r_})"
    # SEAM_W105 (atu-method 2026-12-04): the resumption after a frame + its aside is an S-f seam whose join is lifted
    if W105:
        def w105_scored(bk, cv):
            lines_, sents_ = get(bk, cv)
            j_ = " ".join(lines_)
            tag_ = f"{bk} {cv[0]}:{cv[1]}"
            globals()["CURRENT_VERSE"] = tag_
            v_ = Verse([j_], sents_)
            n_ = len(al(j_))
            return j_, tag_, {o: (ty, score(v_, 0, o, n_, ty, s_, i_)) for o, ty, s_, i_ in v_.cands}
        for bk, cv, pre in (("3nephi", (7, 1), "yea, the thirtieth year, "),
                            ("3nephi", (6, 17), "of this, the thirtieth year, ")):
            j_, tag_, c_ = w105_scored(bk, cv)
            o_ = len(al(j_[:j_.index(pre) + len(pre)]))
            # the seam must exist, be W105's, and be weighed (not barred); no frame join applies at an S-f, so none is lifted
            assert o_ in c_ and "S-f" in c_[o_][0] and c_[o_][1][0] is not None \
                and any(e[0] == tag_ and e[1] == "seam" for e in W105_LOG), \
                f"calibration: SEAM_W105 - {tag_} has no weighed W105 S-f seam after {pre!r}"
        for bk, cv in (("mosiah", (9, 14)), ("alma", (34, 33))):
            j_, tag_, c_ = w105_scored(bk, cv)
            assert not any(e[0] == tag_ for e in W105_LOG), f"calibration: SEAM_W105 - {tag_} must not be reached"
        globals()["CURRENT_VERSE"] = None
    # W102 AT-1 bars and the particle repair (atu-method 2026-12-04): each finds its anchor and leaves its non-case
    if BAR_COMP or BAR_CPREP or BAR_NAME or BAR_SHNAME or LEAD_ON:
        def bar_at(bk, cv, phrase):
            lines_, sents_ = get(bk, cv)
            j_ = " ".join(lines_)
            globals()["CURRENT_VERSE"] = f"{bk} {cv[0]}:{cv[1]}"
            v_ = Verse([j_], sents_)
            o_ = len(al(j_[:j_.index(phrase)]))
            for s_ in sents_:
                tok = next((x for x in s_ if id(x) in v_.off and v_.off[id(x)] == o_), None)
                if tok is not None:
                    by_, k_, sp_ = sp._tree(s_)
                    return at1_bar(int(tok.id), by_, k_, sp_)
            raise AssertionError(f"calibration: no token at {bk} {cv} {phrase!r}")
        if BAR_COMP:
            assert bar_at("3nephi", (6, 3), "unto those robbers"), "calibration: SEAM_BAR_COMP - 3 Ne 6:3 'granted / unto'"
            assert bar_at("alma", (63, 11), "upon the son of Helaman"), "calibration: SEAM_BAR_COMP - Alma 63:11 'confer … / upon'"
            assert not bar_at("alma", (24, 1), "to anger"), "calibration: SEAM_BAR_COMP - Alma 24:1 'stirred up / to anger' is no bar"
        if BAR_CPREP:
            assert bar_at("alma", (18, 9), "to the time"), "calibration: SEAM_BAR_CPREP - Alma 18:9 'previous / to'"
            assert not bar_at("mosiah", (18, 7), "to hear the words"), "calibration: SEAM_BAR_CPREP - Mosiah 18:7 '/ to hear'"
        if BAR_NAME:
            assert bar_at("alma", (43, 22), "Sidon"), "calibration: SEAM_BAR_NAME - Alma 43:22 'the river / Sidon'"
            assert bar_at("mormon", (3, 14), "Jesus Christ"), "calibration: SEAM_BAR_NAME - Mormon 3:14 'our Lord and Savior / Jesus Christ'"
            assert not bar_at("1nephi", (5, 6), "Lehi"), "calibration: SEAM_BAR_NAME - 1 Ne 5:6 'my father, / Lehi' keeps S-c (l.35's exception)"
            assert not bar_at("2nephi", (29, 2), "Nephi"), "calibration: SEAM_BAR_NAME - 2 Ne 29:2 '… unto thee, / Nephi' (a vocative, not the head's name)"
            assert not bar_at("alma", (22, 32), "Bountiful and the land"), "calibration: SEAM_BAR_NAME - Alma 22:32 (a name with its own conjunct)"
        if BAR_SHNAME:
            assert bar_at("1nephi", (17, 22), "and judgments"), "calibration: SEAM_BAR_SHNAME - 1 Ne 17:22 'statutes / and judgments of the Lord'"
            assert not bar_at("1nephi", (4, 38), "and the servant of Laban"), "calibration: SEAM_BAR_SHNAME - 1 Ne 4:38 (the name is the second member's)"
        if LEAD_ON:
            lines_, sents_ = get("alma", (4, 11))
            Verse(lines_, sents_)
            on_ = next(x for s_ in sents_ for x in s_ if (x.form or "").lower() == "on")
            assert (on_.deprel or "") == "compound:prt", f"calibration: SEAM_LEAD_ON - Alma 4:11 'lead … on' ({on_.deprel})"
        globals()["CURRENT_VERSE"] = None
    # SEAM_ADV_MARK (atu-method 2026-12-04): Moroni 9:9's "/ and after depriving them" is no complement of "taken" (S-a, not
    # barred); 2 Ne 6:14's "set himself again the second time / to recover them" stays barred (the bar's own anchor)
    if ADV_MARK:
        def why_at(bk, cv, phrase):
            lines_, sents_ = get(bk, cv)
            j_ = " ".join(lines_)
            globals()["CURRENT_VERSE"] = f"{bk} {cv[0]}:{cv[1]}"
            v_ = Verse([j_], sents_)
            o_ = len(al(j_[:j_.index(phrase)]))
            ty_, s_, i_ = next((ty, s0, i0) for oo, ty, s0, i0 in v_.cands if oo == o_)
            return score(v_, 0, o_, len(al(j_)), ty_, s_, i_)
        r_ = why_at("moroni", (9, 9), "and after depriving")
        assert r_[0] is not None, f"calibration: SEAM_ADV_MARK - Moroni 9:9 '/ and after depriving' must not be barred ({r_[2]})"
        r_ = why_at("2nephi", (6, 14), "to recover them")
        assert r_[0] is None and "complement it takes after its object" in r_[2][0], f"calibration: SEAM_ADV_MARK - 2 Ne 6:14 must stay barred ({r_[2]})"
        globals()["CURRENT_VERSE"] = None
    # SEAM_LINE_END (framework l.73 / l.74; atu-method 2026-12-04): must-finds change their lines as expected; must-nots
    # (l.73's exceptions, a33, parse-led copulas) come out exactly as without the switch, in both bands
    if LINE_END:
        def le_run(bk, cv, band, on):
            globals()["LINE_END"] = on
            globals()["CURRENT_VERSE"] = f"{bk} {cv[0]}:{cv[1]}"
            try:
                return [x.strip() for x in simulate(*get(bk, cv), band)[0]]
            finally:
                globals()["LINE_END"] = True
        out_ = le_run("1nephi", (11, 8), "oral", True)
        assert "and the beauty thereof was far beyond, yea, exceeding of all beauty;" in out_, f"calibration: SEAM_LINE_END 1 Ne 11:8 ({out_})"
        out_ = le_run("helaman", (14, 29), "oral", True)
        assert not any(x.endswith("to the intent") for x in out_), f"calibration: SEAM_LINE_END Hel 14:29 ({out_})"
        out_ = le_run("mormon", (6, 21), "oral", True)
        assert not any(x.endswith("if it so be") for x in out_), f"calibration: SEAM_LINE_END Mormon 6:21 ({out_})"
        out_ = le_run("1nephi", (16, 38), "silent", True)
        assert not any(x.endswith(" did") for x in out_), f"calibration: SEAM_LINE_END 1 Ne 16:38 'did / my brother Laman' ({out_})"
        for bk, cv in (("alma", (31, 28)), ("1nephi", (8, 33)), ("3nephi", (12, 27)), ("3nephi", (16, 4)), ("1nephi", (15, 13)),
                       ("alma", (43, 52))):
            # 3 Ne 12:27: the parse audit's staged fold reads 'it' expl and the that-clause csubj:pass (an extraposed
            # subject); LINE_END's a33 exception is keyed to ccomp, so on the corrected tree it joins the verse. Asserted on
            # the frozen pre-fold tree; the live verse is a known gap (atu-method ledger, fcc2124), held
            fx_ = (bk, cv) == ("3nephi", (12, 27))
            for band in BANDS:
                with (calib_on_fixture(bk, cv) if fx_ else contextlib.nullcontext()):
                    assert le_run(bk, cv, band, True) == le_run(bk, cv, band, False), \
                        f"calibration: SEAM_LINE_END must leave {bk} {cv} ({band}) as laid out without it"
            if fx_:
                calib_shape_note(get, bk, cv, "commit", "SEAM_LINE_END's must-not (known gap)")
        globals()["CURRENT_VERSE"] = None
    # the fold re-gate's held verses (2-evidence/fold-regate-held-traces-2026-12-05.md): one helper for the three switches -
    # the read-aloud / silent layout of a verse with one switch set on or off, the others as the run has them
    def fr_run(bk, cv, band, name, on):
        was = globals()[name]
        globals()[name] = on
        globals()["CURRENT_VERSE"] = f"{bk} {cv[0]}:{cv[1]}"
        try:
            return [x.strip() for x in simulate(*get(bk, cv), band)[0]]
        finally:
            globals()[name] = was
            globals()["CURRENT_VERSE"] = None

    def fr_seam(bk, cv, before):
        """(types, score result) of every candidate seam right before `before` (the verse as one line)"""
        lines_, sents_ = get(bk, cv)
        j_ = " ".join(lines_)
        globals()["CURRENT_VERSE"] = f"{bk} {cv[0]}:{cv[1]}"
        try:
            v_ = Verse([j_], sents_)
            o_ = len(al(j_[:j_.index(before)]))
            return [(ty, score(v_, 0, o, len(al(j_)), ty, s_, i_)) for o, ty, s_, i_ in v_.cands if o == o_]
        finally:
            globals()["CURRENT_VERSE"] = None
    # SEAM_OUTER_ATU (FW-SIZE-OUTER, w134 (a)). Must-find: Alma 52:19 - past the bound the forced split no longer cuts the subject
    # series ("…, Moroni and Teancum / and many of the chief captains held"); with no complete-ATU seam left the verse goes to
    # review. Mormon 3:4 - its 27-word / 38-syllable line has no open seam (the relative's seam is [undecided]) and goes to review.
    # Must-not: a past-bound seam with a predicate on each side stays open - Alma 52:19's 51-word input line still splits first
    # at "/ or that they might by some means flatter them" (S-a, *held* and *flatter* each predicate), as without the switch;
    # and Mosiah 7:1 still "splits at its clause seam" (FW-SIZE-OUTER's own example). That seam is "/ for his people had heard
    # nothing" - outside the frame: "A line with a seam outside the frame splits there only if each part is a complete ATU
    # (Mosiah 7:1, at a clause seam)" (atu-nlp-wiki boundary-decision-matrix, the outer bound, item 2; w103 (d), w106 (f): the
    # frame never leaves its main clause), so "after king Mosiah had had continual peace … / he was desirous to know" is not
    # cut (this calibration asserted that cut until the OUTER_ATU_SPLIT_NOT_COMPLETE fix). Stan's Mosiah 18:9 must-keep
    # ("…ye may be in, / even until death") holds: its 26-word line is 31 syllables, within the bound.
    # OUTER_ATU_SPLIT_NOT_COMPLETE (atu-method's gate of D, 2026-12-06, bofm-gates-2026-12-05.md section 5): each part must
    # predicate AND close. Must-find, each to review with no such split: 2 Ne 3:24 "great / in the sight of God" and Alma
    # 35:15 "/ among all the people in every city" (before a trailing phrase), Helaman 9:10 "to mourn / and to fast" and Mormon
    # 2:8 "there was blood / and carnage" (inside a pair), 1 Ne 15:11 "If ye will not harden your hearts, … / surely these
    # things" and Alma 34:33 "if we do not improve our time … / then cometh the night" (a fronted frame from its clause).
    # Must-not, three verses the gate cleared keep their lines: Mosiah 25:13 "/ and this because the kingdom", Alma 51:6
    # "/ and thus was the division among them", Mormon 9:20 "And the reason why he ceaseth … is because that they dwindle in
    # unbelief," (its subject kept with its verb)
    # (2-evidence/outer-atu-split-complete-2026-12-06.md)
    if OUTER_ATU:
        for band in BANDS:
            out_ = fr_run("alma", (52, 19), band, "OUTER_ATU", True)
            assert not any(x.endswith("Moroni and Teancum") for x in out_), \
                f"calibration: SEAM_OUTER_ATU - Alma 52:19 must not cut its subject series past the bound ({band}: {out_})"
            assert any(x.startswith("or that they might by some means flatter them") for x in out_), \
                f"calibration: SEAM_OUTER_ATU - Alma 52:19 must keep its open clause seam '/ or that they might' ({band}: {out_})"
            assert ("alma 52:19", band) in OUTER_REVIEW, f"calibration: SEAM_OUTER_ATU - Alma 52:19 ({band}) must go to review"
            fr_run("mormon", (3, 4), band, "OUTER_ATU", True)
            assert ("mormon 3:4", band) in OUTER_REVIEW, f"calibration: SEAM_OUTER_ATU - Mormon 3:4 ({band}) must go to review"
            # a gapped conjoin with two remnants predicates by ellipsis restoration (UD orphan): Moroni 7:14 opens on "or that
            # which is good … to be of the devil" whole, never on the orphan's "/ and of God to be of the devil" (a first build)
            out_ = fr_run("moroni", (7, 14), band, "OUTER_ATU", True)
            assert not any(x.startswith("and of God to be of the devil") for x in out_), \
                f"calibration: SEAM_OUTER_ATU - Moroni 7:14 ({band}) must not open a line on a gapped clause's remnant ({out_})"
            out_ = fr_run("mosiah", (7, 1), band, "OUTER_ATU", True)
            assert any(x.startswith("for his people had heard nothing") for x in out_), \
                f"calibration: SEAM_OUTER_ATU - Mosiah 7:1 ({band}) must split at its clause seam ({out_})"
            assert not any(x.startswith("he was desirous to know") for x in out_), \
                f"calibration: SEAM_OUTER_ATU - Mosiah 7:1 ({band}) must not cut its frame from its clause ({out_})"
            for bk_, cv_, bad_ in (("2nephi", (3, 24), lambda x: x.startswith("in the sight of God")),
                                   ("alma", (35, 15), lambda x: x.startswith("among all the people in every city")),
                                   ("helaman", (9, 10), lambda x: x.startswith("and to fast")),
                                   ("mormon", (2, 8), lambda x: x.endswith("there was blood")),
                                   ("1nephi", (15, 11), lambda x: x.startswith("surely these things shall be made known")),
                                   ("alma", (34, 33), lambda x: x.startswith("then cometh the night of darkness"))):
                out_ = fr_run(bk_, cv_, band, "OUTER_ATU", True)
                ref_ = f"{bk_} {cv_[0]}:{cv_[1]}"
                assert not any(bad_(x) for x in out_), \
                    f"calibration: SEAM_OUTER_ATU - {ref_} ({band}) must not split where a part does not close ({out_})"
                assert (ref_, band) in OUTER_REVIEW, f"calibration: SEAM_OUTER_ATU - {ref_} ({band}) must go to review"
            for bk_, cv_, start_ in (("mosiah", (25, 13), "and this because the kingdom"),
                                     ("alma", (51, 6), "and thus was the division among them"),
                                     ("mormon", (9, 20), "And the reason why he ceaseth to do miracles among the children of men is because")):
                out_ = fr_run(bk_, cv_, band, "OUTER_ATU", True)
                assert any(x.startswith(start_) for x in out_), \
                    f"calibration: SEAM_OUTER_ATU - {bk_} {cv_[0]}:{cv_[1]} ({band}) must keep its cleared line '/ {start_}' ({out_})"
        for x in [x for x in OUTER_REVIEW if x[0] in ("alma 52:19", "mormon 3:4", "mosiah 7:1", "moroni 7:14", "2nephi 3:24",
                                                      "alma 35:15", "helaman 9:10", "mormon 2:8", "1nephi 15:11", "alma 34:33",
                                                      "mosiah 25:13", "alma 51:6", "mormon 9:20")]:
            OUTER_REVIEW.discard(x)      # calibration probes leave no review rows
        OUTER_SHUT.clear()
        OUTER_WHY.clear()
    # SEAM_GAP_FLOOR (FW-TEST-FWD m37 (b)). Must-find: 4 Ne 1:14 "and also the seventy and second year" (one remnant, year
    # conj>passed) opens no line; 1 Ne 19:24 "as well as your brethren from whom ye have been broken off" (one remnant, brethren
    # conj>ye past "have"; heavy only by its trailing relative) opens no line. Must-not: 2 Ne 15:20's gapped conjoins with two
    # remnants ("and sweet for bitter") keep their licence - no GAP_FLOOR bar there
    if GAP_FLOOR:
        for bk, cv, before in (("4nephi", (1, 14), "and also the seventy and second year"),
                               ("1nephi", (19, 24), "as well as your brethren")):
            r_ = fr_seam(bk, cv, before)
            assert r_ and all(x[1][0] is None and "single remnant" in x[1][2][0] for x in r_), \
                f"calibration: SEAM_GAP_FLOOR must bar {bk} {cv} '/ {before}' ({r_})"
            for band in BANDS:
                out_ = fr_run(bk, cv, band, "GAP_FLOOR", True)
                assert not any(x.startswith(before) for x in out_), \
                    f"calibration: SEAM_GAP_FLOOR - {bk} {cv} ({band}) must not open a line on '{before}' ({out_})"
        r_ = fr_seam("2nephi", (15, 20), " and sweet for bitter")
        assert r_ and not any(x[1][0] is None and "single remnant" in " ".join(x[1][2]) for x in r_), \
            f"calibration: SEAM_GAP_FLOOR - 2 Ne 15:20's two-remnant gapped conjoin keeps its licence ({r_})"
        GAP_FLOOR_LOG.clear()
    # SEAM_PARA_FRAME (FW-BAR-COMP). Must-find: 1 Ne 19:24 "/ hear ye the words of the prophet, which were written" - the first
    # "Hear" has its object ('the words of the prophet') before the parataxis, so the seam is not barred, and the read-aloud
    # layout opens a line there. Must-not (planted): the same tree with the first verb's object taken away ('words' re-hung as an
    # obl) leaves the frame's slot open, and the bar holds on its parataxis
    if PARA_FRAME:
        r_ = fr_seam("1nephi", (19, 24), "hear ye the words of the prophet, which")
        assert r_ and all(x[1][0] is not None for x in r_), \
            f"calibration: SEAM_PARA_FRAME - 1 Ne 19:24 '/ hear ye the words of the prophet' must not be barred ({r_})"
        out_ = fr_run("1nephi", (19, 24), "oral", "PARA_FRAME", True)
        assert any(x.startswith("hear ye the words of the prophet, which") for x in out_), \
            f"calibration: SEAM_PARA_FRAME - 1 Ne 19:24 must open a line on 'hear ye the words of the prophet' ({out_})"
        import copy as _copy
        lines_, sents_ = get("1nephi", (19, 24))
        sents_ = _copy.deepcopy(sents_)
        by_ = {int(x.id): x for x in sents_[0] if str(x.id).isdigit()}
        assert (by_[9].form, by_[12].form, by_[36].form) == ("Hear", "words", "hear") and by_[12].deprel == "obj" \
            and int(by_[36].head) == 9, "calibration: SEAM_PARA_FRAME - 1 Ne 19:24's tree moved (re-anchor the planted must-not)"
        by_[12].deprel = "obl"
        j_ = " ".join(lines_)
        globals()["CURRENT_VERSE"] = "1nephi 19:24"
        v_ = Verse([j_], sents_)
        o_ = len(al(j_[:j_.index("hear ye the words of the prophet, which")]))
        r_ = [score(v_, 0, o, len(al(j_)), ty, s_, i_) for o, ty, s_, i_ in v_.cands if o == o_]
        globals()["CURRENT_VERSE"] = None
        assert r_ and all(x[0] is None and "speech frame" in x[2][0] for x in r_), \
            f"calibration: SEAM_PARA_FRAME - planted: a frame verb with no object keeps the bar on its parataxis ({r_})"
        PARA_FRAME_LOG.clear()
    # SEAM_W157 (FW-SEAM-SC, w157 (b); ledger CORRECTIVE_NOT_BUT_GAP, NOT_LINE_BAR_TOO_WIDE). The detector finds the restating
    # class the wiki read and no other not ... but: Hel 3:33, Alma 48:16, Alma 36:4 (two sites), 2 Ne 3:5, 3 Ne 3:7 - and not
    # the additive Alma 26:28, 2 Ne 3:11 or the first-mention Hel 6:24, Hel 16:20, Alma 26:26.
    # Must-finds, the engine's own output (Hel 3:33 is pinned to Stan's line in final-pins.json; the pin is not read here):
    #  - within the bound, the pair whole on one line: Alma 48:16 (its 27-syllable input line; oral split it at "/ but in
    #    doing good" before), Alma 36:4 (35 syllables, within: both pairs whole - the forced split, 27 words, moves from
    #    "/ but of the spiritual" to the S-c seam "/ not of the carnal mind"), 3 Ne 3:7 (33 syllables: whole);
    #  - past the bound, w134 (a) unqualified: Hel 3:33 (its line 42 syllables) and 2 Ne 3:5 (51) - no line opens on the
    #    aside, the pair stays on its line, and with no complete-ATU seam the verse goes to review (OUTER_ATU).
    # Must-nots, unchanged by the switch (both bands): additive Alma 26:28, 2 Ne 3:11; first-mention Hel 6:24, Hel 16:20,
    # Alma 26:26. The stranded-negator bar stays where the not is no restating site (each a seam with a candidate): Jacob 4:10
    # "seek / not to counsel", Alma 60:36 "I seek / not for honor of the world" (a postposed negator the parse hangs on the
    # noun), Hel 6:24 "should be tried, / not according to", Alma 26:26 "into the wilderness / not with the intent"
    # (first-mention: told from the postposed one by punctuation alone, so the bar keeps both)
    if W157:
        found_ = set()
        for bk, cv in (("helaman", (3, 33)), ("alma", (48, 16)), ("alma", (36, 4)), ("2nephi", (3, 5)), ("3nephi", (3, 7)),
                       ("alma", (26, 28)), ("2nephi", (3, 11)), ("helaman", (6, 24)), ("helaman", (16, 20)), ("alma", (26, 26))):
            for s_ in get(bk, cv)[1]:
                by_, kids_, _sp_ = sp._tree(s_)
                for k_, r_ in w157_sites(by_, kids_).items():
                    found_.add((bk, cv, " ".join([by_[j].form for j in sorted(by_) if j >= k_ and by_[j].upos != "PUNCT"][:5])))
        want_ = {("helaman", (3, 33), "not into the church of"), ("alma", (48, 16), "not in the shedding of"),
                 ("alma", (36, 4), "not of the temporal but"), ("alma", (36, 4), "not of the carnal mind"),
                 ("2nephi", (3, 5), "not the Messiah but a"), ("3nephi", (3, 7), "not our slaves but our")}
        assert found_ == want_, f"calibration: SEAM_W157 - the restating sites found ({sorted(found_)}) are not the class " \
                                f"({sorted(want_)})"
        for band in BANDS:
            for bk, cv, pair_ in (("alma", (48, 16), "not in the shedding of blood but in doing good,"),
                                  ("alma", (36, 4), "not of the temporal but of the spiritual,"),
                                  ("alma", (36, 4), "not of the carnal mind but of God."),
                                  ("3nephi", (3, 7), "not our slaves, but our brethren and partners of all our substance.")):
                out_ = fr_run(bk, cv, band, "W157", True)
                assert any(pair_ in x for x in out_), \
                    f"calibration: SEAM_W157 - {bk} {cv} ({band}) must keep '{pair_}' on one line within the bound ({out_})"
                assert all(line_syllables(x.split()) <= W102_SYL for x in out_ if pair_ in x), \
                    f"calibration: SEAM_W157 - {bk} {cv} ({band}): the pair's line is past the bound ({out_})"
            for bk, cv, not_, but_ in (("helaman", (3, 33), "not into the church of God", "but into the hearts"),
                                       ("2nephi", (3, 5), "not the Messiah", "but a branch which")):
                out_ = fr_run(bk, cv, band, "W157", True)
                hold_ = [x for x in out_ if not_ in x]
                assert hold_ and line_syllables(hold_[0].split()) > W102_SYL and but_ in hold_[0] \
                    and not any(x.startswith((not_, but_)) for x in out_), \
                    f"calibration: SEAM_W157 - {bk} {cv} ({band}) is past the bound: w134 (a), no line on the aside ({out_})"
                if OUTER_ATU:
                    assert (f"{bk} {cv[0]}:{cv[1]}", band) in OUTER_REVIEW, \
                        f"calibration: SEAM_W157 - {bk} {cv} ({band}) has no complete-ATU seam past the bound: review"
            for bk, cv in (("alma", (26, 28)), ("2nephi", (3, 11)), ("helaman", (6, 24)), ("helaman", (16, 20)), ("alma", (26, 26))):
                assert fr_run(bk, cv, band, "W157", True) == fr_run(bk, cv, band, "W157", False), \
                    f"calibration: SEAM_W157 must leave {bk} {cv} ({band}) as laid out without it"
        for bk, cv, before in (("jacob", (4, 10), "not to counsel the Lord"), ("alma", (60, 36), "not for honor of the world"),
                               ("helaman", (6, 24), "not according to the laws"), ("alma", (26, 26), "not with the intent")):
            r_ = fr_seam(bk, cv, before)
            assert r_ and all(x[1][0] is None and "stranded negator" in x[1][2][0] for x in r_), \
                f"calibration: SEAM_W157 - {bk} {cv} '/ {before}' keeps the stranded-negator bar ({r_})"
        # 3 Ne 3:7: the seam before the aside is S-c (fr_seam reads the verse as one 62-syllable line: past the bound, closed by
        # w134 (a), not by the stranded-negator ruling); within the bound its 33-syllable line opens on the aside
        r_ = fr_seam("3nephi", (3, 7), "not our slaves")
        assert r_ and all(x[0] == {"S-c"} and x[1][0] is None and "w134 (a)" in x[1][2][0] for x in r_), \
            f"calibration: SEAM_W157 - 3 Ne 3:7 '/ not our slaves' is S-c, closed past the bound by w134 (a) only ({r_})"
        for band in BANDS:
            out_ = fr_run("3nephi", (3, 7), band, "W157", True)
            assert any(x.startswith("not our slaves, but our brethren") for x in out_), \
                f"calibration: SEAM_W157 - 3 Ne 3:7 ({band}) opens its S-c line on the aside within the bound ({out_})"
        print("calibration: SEAM_W157 passed - 6 restating sites found, no other; within the bound Alma 48:16, Alma 36:4 (both "
              "pairs), 3 Ne 3:7 whole; past the bound Hel 3:33, 2 Ne 3:5 w134 (a), review; must-nots Alma 26:28, 2 Ne 3:11, "
              "Hel 6:24, Hel 16:20, Alma 26:26 unchanged; stranded-negator bar kept at Jacob 4:10, Alma 60:36, Hel 6:24, Alma 26:26")
        W157_LOG.clear()
    # The gate of 2026-12-06's engine misreads (atu-method ledger GATE_20261206_ENGINE_MISREADS; the trace and the fixes:
    # 2-evidence/gate-20261206-misreads-2026-12-06.md). With all twelve gated switches on, each rejected verse's class is
    # read: must-finds are the lines the lenses asked for (most of them the published lines); must-nots are verses the gate
    # cleared in the same class, frozen at their twelve-on lines before the fixes (readers-bofm e65c9a6)
    if all((CONJ_CLAUSE, M107_SPLIT, W141, W48_CLAUSE, PAIR_OWN_SUBJ, W131, PAIR_HOST, W48_SERIES, REMNANT_SIM, OUTER_ATU,
            PARA_FRAME, GAP_FLOOR)):
        def gm_(bk, cv):
            return fr_run(bk, cv, "oral", "CONJ_CLAUSE", True)

        def gm_opens(cls, bk, cv, start):
            L_ = gm_(bk, cv)
            assert any(x.startswith(start) for x in L_), \
                f"calibration: GATE_20261206 {cls} - {bk} {cv} must open a line on '{start}' ({L_})"

        def gm_holds(cls, bk, cv, phrase):
            L_ = gm_(bk, cv)
            assert any(phrase in x for x in L_), f"calibration: GATE_20261206 {cls} - {bk} {cv} must keep '{phrase}' on one line ({L_})"

        def gm_never(cls, bk, cv, line):
            L_ = gm_(bk, cv)
            assert line not in L_, f"calibration: GATE_20261206 {cls} - {bk} {cv} must not stand '{line}' as a line ({L_})"
        # (i) a clause conjunct with its own subject opens its line (FW-SEAM-SA w83): Ether 13:11 by CONJ_CLAUSE's F1 (a
        # dislocated topic, a subject-complement inversion); the four B-set rejects hold their published clause seams
        gm_opens("(i)", "ether", (13, 11), "and the inhabitants thereof, blessed are they")
        for bk, cv, start in (("helaman", (11, 21), "and they did have exceedingly great peace"),
                              ("3nephi", (20, 35), "and the Father and I are one"),
                              ("ether", (2, 22), "and behold there is no light in them"), ("moroni", (7, 36), "or the earth shall stand")):
            gm_opens("(i)", bk, cv, start)
        # (ii) a gapped conjoin with two remnants is an elliptical clause (m37 (a)): W48_SERIES's own test (2 Ne 17:8, Mosiah
        # 21:9); with SEAM_ORPHAN_GAP the elliptical clause is no member either (Alma 41:5, Alma 14:22)
        gm_opens("(ii)", "2nephi", (17, 8), "and the head of Damascus, Rezin")
        gm_opens("(ii)", "mosiah", (21, 9), "and the brothers for their brethren")
        if ORPHAN_GAP:
            gm_opens("(ii)", "alma", (41, 5), "and the other to evil")
            gm_opens("(ii)", "alma", (14, 22), "and water that they might thirst")
            # the remnant test (atu-method ledger ORPHAN_GAP_REMNANT_TEST; FW-TEST-FWD m37 (b)): must-finds - 2 Ne 15:20's three
            # gapped conjoins each open a line ("and good evil" was joined under a naming-verb bar that read the conjoin as
            # the name), and 2 Ne 21:6's gapped conjoin keeps both its remnants on its line (not "and the calf" alone)
            for start_ in ("and good evil", "and light for darkness", "and sweet for bitter"):
                gm_opens("(ii)", "2nephi", (15, 20), start_)
            gm_opens("(ii)", "2nephi", (21, 6), "and the calf and the young lion and fatling together")
            gm_never("(ii)", "2nephi", (21, 6), "and the calf")

            def gm_gap(bk, cv, start):
                hits_ = []
                for s_ in get(bk, cv)[1]:
                    by_, kids_, span_ = sp._tree(s_)
                    for k_, t_ in by_.items():
                        if (t_.deprel or "").startswith("conj") and any((by_[c].deprel or "").startswith("orphan") for c in kids_[k_]):
                            txt_ = " ".join(by_[j].form for j in range(span_[k_][0], span_[k_][1] + 1)
                                            if j in by_ and by_[j].upos != "PUNCT")
                            if txt_.startswith(start):
                                hits_.append(_gap_clause(k_, by_, kids_))
                assert hits_, f"calibration: SEAM_ORPHAN_GAP - no orphan conjunct '{start}' in {bk} {cv}"
                return hits_[0]
            for bk, cv, start_ in (("2nephi", (15, 20), "and good evil"), ("2nephi", (21, 6), "and the calf"),
                                   ("alma", (41, 5), "and the other to evil"), ("alma", (14, 22), "and water")):
                assert gm_gap(bk, cv, start_), f"calibration: SEAM_ORPHAN_GAP must find {bk} {cv} '{start_}' a gapped conjoin"
            # must-nots: one contrasting counterpart only (1 Ne 15:13, 2 Ne 20:25, Mosiah 12:12 and Ether 3:14 - w146's
            # appended clause -, Hel 11:13), and an adjunct pair with no gapped verb (Alma 5:1)
            for bk, cv, start_ in (("1nephi", (15, 13), "and from the Gentiles"), ("2nephi", (20, 25), "and mine anger"),
                                   ("mosiah", (12, 12), "and this because"), ("ether", (3, 14), "and that eternally"),
                                   ("helaman", (11, 13), "and her grain"), ("alma", (5, 1), "and from thence")):
                assert not gm_gap(bk, cv, start_), f"calibration: SEAM_ORPHAN_GAP must not type {bk} {cv} '{start_}' a gapped conjoin"
        # (iii) a series of three breaks alike (FW-SERIES-W48): complement clauses stay members (w140 (a)); a member hung on
        # its sister counts (3 Ne 19:27)
        gm_opens("(iii)", "alma", (31, 37), "or what they should put on")
        gm_opens("(iii)", "alma", (31, 37), "or what they should drink")
        gm_opens("(iii)", "3nephi", (19, 2), "and that he had ministered unto them")
        gm_opens("(iii)", "3nephi", (19, 27), "and went a little way off")
        gm_opens("(iii)", "3nephi", (19, 27), "and bowed himself to the earth")
        # (iv) a bare first verb may take a particle or adverb (FW-WT-PAIR, atu-method b1d7811: m108 V2 as ruled) - 1 Ne 8:22
        # 'did come forth, and commence' joins; 3 Ne 19:31 (a phrase under 'off') stays split (GM_KEEP below)
        gm_holds("(iv)", "1nephi", (8, 22), "they did come forth, and commence in the path")
        # (v) pseudo-coordination opening a longer coordination (SEAM_PSEUDO_COORD); a 3 + 3 pair whose participle clause has
        # its own line (W48_CLAUSE (a) on the line)
        if PSEUDO_COORD:
            gm_holds("(v)", "jacob", (5, 70), "and the servant went and did as the Lord had commanded him")
            gm_holds("(v)", "mosiah", (1, 18), "Mosiah went and did as his father had commanded him")
            # w150 (a)'s cases (atu-method build order 8): a pseudo pair inside a longer chain stays one predicate - a weight;
            # 1 Ne 17:7 by w151 (a) (arise on the closed list)
            for bk, cv, ph in (("1nephi", (1, 11), "and the first came and stood before my father"),
                               ("1nephi", (17, 7), "I arose and went up into the mountain"),
                               ("3nephi", (27, 2), "and Jesus came and stood in the midst of them"),
                               ("alma", (7, 15), "come and fear not"), ("alma", (7, 15), "come and go forth"),
                               ("jacob", (5, 7), "go and pluck the branches")):
                gm_holds("(v)", bk, cv, ph)
            # must-not (ledger ORPHAN_GAP_REMNANT_TEST): the closed-class pair "come and smite" stays whole in 3 Ne 25:6 once
            # the gapped conjoin before it opens its own line
            gm_holds("(v)", "3nephi", (25, 6), "lest I come and smite the earth with a curse")
        gm_holds("(v)", "helaman", (9, 6), "and the servants ran and told the people")
        # (vi) no lone fragment line: a single remnant on its line (GAP_FLOOR on the line), a clause conjunct's line stopping
        # before its predicate (CONJ_CLAUSE (c))
        gm_never("(vi)", "mosiah", (10, 13), "and all this")
        gm_never("(vi)", "alma", (48, 15), "or in other words,")
        # the same bar from inside the line (main e7b2db5, OUTER_ATU's forced split at "/ or"): the conjunct's line keeps its
        # fronted clause with its coordinator (published v5's line)
        gm_holds("(vi)", "alma", (48, 15), "or in other words, if they were faithful in keeping the commandments of God")
        # (vii) w141's frame does not reach a participle clause's pair (w86)
        gm_opens("(vii)", "mosiah", (23, 14), "and keeping his commandments")
        # must-nots: verses the gate cleared in these classes keep their lines; and each fix's own must-not (Alma 11:39 for
        # CONJ_CLAUSE's F1, Mosiah 16:2 for GAP_FLOOR on the line, 3 Ne 19:31 and 1 Ne 8:5 for the pseudo-coordination)
        GM_KEEP = {
            ("1nephi", (1, 6)): ["And it came to pass as he prayed unto the Lord,",
                                 "there came a pillar of fire and dwelt upon a rock before him;", "and he saw and heard much;",
                                 "and because of the things which he saw and heard he did quake and tremble exceedingly."],
            ("omni", (1, 26)): ["And now, my beloved brethren, I would that ye should come unto Christ, who is the Holy One of Israel,",
                                "and partake of his salvation, and the power of his redemption.", "Yea, come unto him,",
                                "and offer your whole souls as an offering unto him,", "and continue in fasting and praying,",
                                "and endure to the end;", "and as the Lord liveth", "ye will be saved."],
            ("mosiah", (2, 24)): ["And secondly, he doth require that ye should do as he hath commanded you;", "for which if ye do,",
                                  "he doth immediately bless you;", "and therefore he hath paid you.", "And ye are still indebted unto him,",
                                  "and are, and will be, forever and ever;", "therefore, of what have ye to boast?"],
            ("1nephi", (4, 36)): ["Now we were desirous that he should tarry with us for this cause,",
                                  "that the Jews might not know concerning our flight into the wilderness, lest they should pursue us and destroy us."],
            ("alma", (26, 25)): ["And moreover they did say:", "Let us take up arms against them,",
                                 "that we destroy them and their iniquity out of the land, lest they overrun us and destroy us."],
            ("alma", (11, 39)): ["And Amulek said unto him:",
                                 "Yea, he is the very Eternal Father of heaven and of earth, and all things which in them are;",
                                 "he is the beginning and the end, the first and the last;"],
            ("mosiah", (16, 2)): ["And then shall the wicked be cast out,", "and they shall have cause to howl, and weep, and wail,",
                                  "and gnash their teeth; and this because they would not hearken unto the voice of the Lord;",
                                  "therefore the Lord redeemeth them not."],
            ("3nephi", (19, 31)): ["And it came to pass that he went again a little way off", "and prayed unto the Father;"],
            ("1nephi", (8, 5)): ["And it came to pass that I saw a man,", "and he was dressed in a white robe;",
                                 "and he came and stood before me."],
            # W105's frame + aside line and its S-f resumption (CONJ_CLAUSE (c) from inside the line leaves it open)
            ("3nephi", (7, 1)): ["Now behold, I will show unto you that they did not establish a king over the land;",
                                 "but in this same year,", "yea, the thirtieth year, they did destroy upon the judgment-seat,",
                                 "yea, did murder the chief judge of the land."],
        }
        for (bk, cv), want_ in GM_KEEP.items():
            got_ = gm_(bk, cv)
            if FRAME_JOIN:
                # SEAM_FRAME_JOIN: the gate's lines with every frame-clause break joined (FW-KEEP-JD; Omni 1:26 "and as the
                # Lord liveth / ye will be saved" is w137 (b)'s oath formula, Mosiah 2:24 "for which if ye do, / he doth
                # immediately bless you" a fronted conditional) - the rest of each verse keeps the gate's lines
                globals()["CURRENT_VERSE"] = f"{bk} {cv[0]}:{cv[1]}"
                want_ = frame_input_join(list(want_), get(bk, cv)[1])
                globals()["CURRENT_VERSE"] = None
            assert got_ == want_, f"calibration: GATE_20261206 must-not - {bk} {cv} must keep its lines ({got_})"
        PSEUDO_LOG.clear()

    def unit_at(bk, cv, phrase):
        """(h, by, kids, span, i) of the unit opening at the first token of `phrase` (word forms, punctuation skipped)."""
        want_ = phrase.split()
        for s_ in get(bk, cv)[1]:
            by_, kids_, span_ = sp._tree(s_)
            ids_ = [k for k in sorted(by_) if by_[k].upos != "PUNCT"]
            for n_ in range(len(ids_) - len(want_) + 1):
                if [by_[ids_[n_ + q]].form for q in range(len(want_))] == want_:
                    h_, by2_, kids2_, sp2_ = _unit_head(s_, ids_[n_])
                    return h_, by2_, kids2_, sp2_, ids_[n_]
        raise AssertionError(f"calibration: no '{phrase}' in {bk} {cv} (re-anchor)")
    # SEAM_W156 (FW-BAR-CORREL, w156 (b) + w154 (a), atu-method 9ef1cad; ledger CORREL_SO_ADV_MISS). The detector reads the
    # pair from the tree: must-finds - Hel 6:17's "so long … / that" (so + an adverb, the clause on "long": the miss), Mosiah
    # 4:24's "sufficient, / that" (w154), Alma 49:4's "so high / that the Lamanites could not cast", and 1 Ne 7:8 (Stan
    # 2026-12-06, one ATU) at both seams inside the pair: "/ and so blind in your minds" (a second degree member) and "/ that
    # ye have need". Must-nots - a seam inside the result clause, which follows the clause's own rules (1 Ne 7:8 "/ should
    # speak unto you"; atu-method's ruling on 6903d9c), a purpose that whose governor the degree word does not touch (Alma
    # 49:4 "that they might take effect", Ether 13:7's two, after an "even so"), an anaphoric "if it so be that" (1 Ne 2:24),
    # a connective "so I would that" (Mosiah 4:11). Layouts, both bands: Hel 6:17 joins (33 syllables, within the bound) and
    # 1 Ne 7:8 keeps its pair on one line; Alma 49:4 keeps "/ that they might take effect". FW-KEEP-CEIL (w114 (a); w65: a
    # weight, not a bar): an average motivated clause seam (S-a 3 + one motivation) overcomes the weight at each band's top
    # length cost, within the bound (asserted on the engine's constants; no corpus site is overcome at W156_W = 2)
    if W156:
        w156_was_ = W156
        try:
            def w156_at(bk, cv, phrase):
                h_, by_, kids_, sp_, i_ = unit_at(bk, cv, phrase)
                return w156_straddle(i_, by_, kids_)
            for bk, cv, ph in (("helaman", (6, 17), "that they had not been stirred"), ("mosiah", (4, 24), "that ye remain"),
                               ("alma", (49, 4), "that the Lamanites could not cast"), ("1nephi", (7, 8), "and so blind in your minds"),
                               ("1nephi", (7, 8), "that ye have need")):
                assert w156_at(bk, cv, ph), f"calibration: SEAM_W156 must find the degree correlative at {bk} {cv} '/ {ph}'"
            for bk, cv, ph in (("alma", (49, 4), "that they might take effect"), ("ether", (13, 7), "that he might be merciful"),
                               ("ether", (13, 7), "that they should perish not"), ("1nephi", (2, 24), "that they rebel against me"),
                               ("mosiah", (4, 11), "that ye should remember"), ("1nephi", (7, 8), "should speak unto you")):
                assert not w156_at(bk, cv, ph), f"calibration: SEAM_W156 must not read a degree correlative at {bk} {cv} '/ {ph}'"
            for band_ in BANDS:
                for bk, cv, ln_ in (("helaman", (6, 17), "so long with the riches of the world that they had not been stirred up to "
                                                         "anger, to wars, nor to bloodshed;"),
                                    ("1nephi", (7, 8), "so hard in your hearts, and so blind in your minds, that ye have need")):
                    out_ = fr_run(bk, cv, band_, "W156", True)
                    assert any(ln_ in x for x in out_), f"calibration: SEAM_W156 - {bk} {cv} ({band_}) must join '{ln_}' ({out_})"
                out_ = fr_run("alma", (49, 4), band_, "W156", True)
                assert any(x.startswith("that they might take effect") for x in out_), \
                    f"calibration: SEAM_W156 - Alma 49:4 ({band_}) keeps '/ that they might take effect' ({out_})"
            # FW-KEEP-CEIL: an average motivated clause seam (S-a + one motivation) clears the threshold against the weight at
            # the top length cost of each band, within the bound - the weight is a weight, not a bar (w65)
            avg_ = RANK["S-a"] + 1 - W156_W
            assert all(avg_ + BANDS[b_][-1][1] >= THRESHOLD for b_ in BANDS), \
                f"calibration: SEAM_W156 (FW-KEEP-CEIL) - W156_W={W156_W} acts as a bar: no length within the bound overcomes it"
            # Mosiah 4:24 (w154 (a), w162 (b): "sufficent that/enough that feel unbreakable to me", Stan 2026-12-06): the pair is
            # barred at any length, so the engine keeps "have sufficient, that ye remain from day to day" on one line in both
            # bands, though its line holding the pair runs past the bound (the break before "I mean" is barred by the
            # speech-frame bar, W115 unbuilt; the verse is pinned to Stan's line anyway)
            for band_ in BANDS:
                out_ = fr_run("mosiah", (4, 24), band_, "W156", True)
                assert any("have sufficient, that ye remain from day to day" in x for x in out_), \
                    f"calibration: SEAM_W156 (w162 (b)) - Mosiah 4:24 ({band_}) must keep 'sufficient, that ye remain' ({out_})"
            # must-not: a so … that past the bound still opens where both parts close (w134 (a)) - Ether 14:21's 40-syllable
            # line "so great and lasting had been the war, / and so long had been the scene of bloodshed and carnage, that …"
            for band_ in BANDS:
                out_ = fr_run("ether", (14, 21), band_, "W156", True)
                assert any(x.startswith("and so long had been the scene of bloodshed") for x in out_), \
                    f"calibration: SEAM_W156 - Ether 14:21 ({band_}): a so … that past the bound opens where both parts close ({out_})"
            # the adjective-complement bar stands aside for so / such + adjective … that (atu-method's ruling; CGEL pp.967,
            # 969): must-find Mosiah 27:19 "so great / that he became dumb" - weighed by the pair, not barred; must-nots, a
            # bare adjective's complement keeps its bar: 1 Ne 4:13 "better / that one man", Alma 32:31 "sure / that this is",
            # Alma 55:9 "glad / that ye have"
            globals()["W156"] = True
            lines_, sents_ = get("mosiah", (27, 19))
            k_ = next(n for n, x in enumerate(lines_) if "so great that he became dumb" in x)
            v_ = Verse(lines_, sents_)
            a_ = sum(len(al(x)) for x in lines_[:k_]); b_ = a_ + len(al(lines_[k_]))
            o_ = a_ + len(al(lines_[k_][:lines_[k_].index("that he became dumb")]))
            globals()["CURRENT_VERSE"] = "mosiah 27:19"
            r_ = [score(v_, a_, o, b_, ty, s_, i_) for o, ty, s_, i_ in v_.cands if o == o_]   # on its own input line
            globals()["CURRENT_VERSE"] = None
            assert r_ and all(x[0] is not None and any(W156_TAG in w for w in x[2]) for x in r_), \
                f"calibration: SEAM_W156 - Mosiah 27:19 'so great / that' must be the pair's weight, not the adjective bar ({r_})"
            for bk_, cv_, end_, start_ in (("1nephi", (4, 13), "better ", "that one man"), ("alma", (32, 31), "sure ", "that this is"),
                                           ("alma", (55, 9), "glad ", "that ye have")):
                r_ = seam_why(bk_, cv_, end_, start_)
                assert all(x[0] is None for x in r_), \
                    f"calibration: SEAM_W156 must-not - {bk_} {cv_} '{end_}/ {start_}' keeps its bar (a bare adjective) ({r_})"
            W156_ADJ_ASIDE.clear()
        finally:
            globals()["W156"] = w156_was_
            globals()["CURRENT_VERSE"] = None
        W156_LOG.clear(); W156_FREED.clear()
    # (w155 (a)'s similes: calibrated in calibrate_w147, beside w149 (c)'s join they ride on)
    # SEAM_LINEEND_LONE: the detector fires at each must-find's input break (the 13 published lines of
    # class_size_asyndetic_conj.py part (2), and Hel 2:8 "and how / that", the same class behind a coordinator), and with
    # the switch on no line of the verse ends on the word, in either band; 2 Ne 28:21's yea moves down to "yea, Zion
    # prospereth". Must-nots: a conjunctive adverb opening a main clause (Mosiah 2:24 "therefore, / of what have ye to
    # boast?" - no dependent clause; Stan's flag there is the parse's, class_size_asyndetic_conj.py part (1)); an
    # interjection that ends its clause ("I say unto you, Nay; /", 2 Ne 26:25, Alma 5:25); planted: a wh-adverb whose head
    # is before the break, and an adverb whose clause has begun on the line (Alma 37:12's tree, "if I only / say")
    if LINEEND_LONE:
        def ll_run(bk, cv, band, on):
            globals()["LINEEND_LONE"] = on
            globals()["CURRENT_VERSE"] = f"{bk} {cv[0]}:{cv[1]}"
            try:
                return [x.strip() for x in simulate(*get(bk, cv), band)[0]]
            finally:
                globals()["LINEEND_LONE"] = True
                globals()["CURRENT_VERSE"] = None

        def ll_at(lines_, sents_, k_):
            """lone_end_reason at the break after the k_-th line of lines_ (the input's own break)"""
            v_ = Verse(lines_, sents_)
            a_ = sum(len(al(x)) for x in lines_[:k_ + 1])
            return lone_end_reason(v_.toks(a_ - len(al(lines_[k_])), a_), v_.toks(a_, len(al(" ".join(lines_)))),
                                   _by_of_factory(sents_))
        last_ = lambda ln: al(ln.split()[-1]) if ln.split() else ""
        for bk, cv, w in (("1nephi", (15, 14), "how"), ("2nephi", (7, 4), "how"), ("2nephi", (28, 21), "yea"),
                          ("2nephi", (30, 4), "how"), ("mosiah", (21, 31), "whither"), ("alma", (7, 12), "how"),
                          ("alma", (39, 17), "why"), ("alma", (58, 34), "why"), ("helaman", (10, 4), "how"),
                          ("3nephi", (6, 17), "whithersoever"), ("3nephi", (14, 11), "how"), ("3nephi", (16, 1), "whither"),
                          ("moroni", (1, 3), "whithersoever"), ("helaman", (2, 8), "how")):
            # the detector is checked at the PUBLISHED break (v5; seven of the fourteen are generator input breaks, the
            # rest the published lines the UD-fold hold keeps), the layout on the engine's input
            sents_ = get(bk, cv)[1]
            # the published lines BEFORE this switch shipped (d8e4007 removed these breaks from v5): frozen in
            # calibration-published-lines.json (calib_freeze_published.py, from 28e00f7), so the check survives its own ship
            fz_ = json.loads((Path(__file__).resolve().parent / "calibration-published-lines.json").read_text(encoding="utf-8"))
            lines_ = list(fz_["verses"][f"{bk} {cv[0]}:{cv[1]}"]["lines"])
            ks_ = [k for k, x in enumerate(lines_[:-1]) if last_(x) == w]
            assert ks_, f"calibration: SEAM_LINEEND_LONE - {bk} {cv}: the frozen published lines do not end a line on '{w}'"
            r_ = ll_at(lines_, sents_, ks_[0])
            assert r_ and r_[1] == (w == "yea"), f"calibration: SEAM_LINEEND_LONE must find {bk} {cv} '{w} /' ({r_})"
            for band in BANDS:
                out_ = ll_run(bk, cv, band, True)
                assert not any(last_(x) == w for x in out_[:-1]), \
                    f"calibration: SEAM_LINEEND_LONE - {bk} {cv} ({band}) still ends a line on '{w}' ({out_})"
                if (bk, cv) == ("2nephi", (28, 21)):
                    assert "All is well in Zion;" in out_ and any(x.startswith("yea, Zion prospereth") for x in out_), \
                        f"calibration: SEAM_LINEEND_LONE - 2 Ne 28:21 ({band}): yea moves to the clause it opens ({out_})"
        # must-not (real): Mosiah 2:24 "therefore, / of what have ye to boast?" - the switch leaves it in both bands
        lines_, sents_ = get("mosiah", (2, 24))
        j_ = " ".join(lines_)
        k_ = j_.index("therefore, of what") + len("therefore,")
        assert ll_at([j_[:k_], j_[k_:].strip()], sents_, 0) is None, "calibration: SEAM_LINEEND_LONE must not bar Mosiah 2:24 'therefore, /'"
        for band in BANDS:
            assert ll_run("mosiah", (2, 24), band, True) == ll_run("mosiah", (2, 24), band, False), \
                f"calibration: SEAM_LINEEND_LONE must leave Mosiah 2:24 ({band}) as laid out without it"
        # must-not (real): an interjection that ends its clause - the answer "Nay" on "say" - keeps its line end (2 Ne 26:25
        # "Behold, I say unto you, Nay; / but he hath given it free for all men"; Alma 5:25 "I say unto you, Nay; / except")
        for bk, cv, at_ in (("2nephi", (26, 25), "unto you, Nay;"), ("alma", (5, 25), "unto you, Nay;")):
            lines_, sents_ = get(bk, cv)
            j_ = " ".join(lines_)
            k_ = j_.index(at_) + len(at_)
            assert ll_at([j_[:k_], j_[k_:].strip()], sents_, 0) is None, f"calibration: SEAM_LINEEND_LONE must not bar {bk} {cv} 'Nay; /'"
            for band in BANDS:
                # (the engine's own layout of Alma 5:25 joins "Nay; except …" - the published line end is the UD-fold
                # hold's; the detector check above is the must-not there)
                on_ = ll_run(bk, cv, band, True)
                assert on_ == ll_run(bk, cv, band, False), \
                    f"calibration: SEAM_LINEEND_LONE must leave {bk} {cv} ({band}) as laid out without it ({on_})"
        # planted: "they knew not whither , / and they went" (whither on knew: its clause has ended) and "whither they /
        # went" (its subject already on the line)
        class _T:
            def __init__(s, i, f, h, r, u):
                s.id, s.form, s.head, s.deprel, s.upos, s.lemma = str(i), f, str(h), r, u, f
        pl_ = [_T(1, "they", 2, "nsubj", "PRON"), _T(2, "knew", 0, "root", "VERB"), _T(3, "not", 2, "advmod", "PART"),
               _T(4, "whither", 2, "advmod", "ADV"), _T(5, "and", 7, "cc", "CCONJ"), _T(6, "they", 7, "nsubj", "PRON"),
               _T(7, "went", 2, "conj", "VERB")]
        bof_ = _by_of_factory([pl_])
        assert lone_end_reason(pl_[:4], pl_[4:], bof_) is None, "calibration: SEAM_LINEEND_LONE - planted 'whither /' with its head before"
        pl2_ = [_T(1, "they", 2, "nsubj", "PRON"), _T(2, "knew", 0, "root", "VERB"), _T(3, "not", 2, "advmod", "PART"),
                _T(4, "whither", 7, "advmod", "ADV"), _T(5, "they", 7, "nsubj", "PRON"), _T(6, "had", 7, "aux", "AUX"),
                _T(7, "fled", 2, "ccomp", "VERB")]
        bof2_ = _by_of_factory([pl2_])
        assert lone_end_reason(pl2_[:4], pl2_[4:], bof2_), "calibration: SEAM_LINEEND_LONE - planted control 'whither / they had fled'"
        # an adverb with its clause already begun on the line is not alone: Alma 37:12's tree, a break planted at "if I only
        # / say" ("only" on "say", an if-clause, its subject "I" on the line)
        lines_, sents_ = get("alma", (37, 12))
        j_ = " ".join(lines_)
        k_ = j_.index("if I only say") + len("if I only")
        assert ll_at([j_[:k_], j_[k_:].strip()], sents_, 0) is None, "calibration: SEAM_LINEEND_LONE - Alma 37:12 'if I only / say'"
    # SEAM_W96 (atu-method 2026-12-04): 1 Ne 4:17 breaks before "that I might obtain" (Stan's v4 layout is protected at
    # publish, m132); 1 Ne 4:36's "/ that the Jews" takes no purpose join-default; a restrictive or unreviewed that-clause
    # keeps its bar (outside the set by construction)
    if W96:
        globals()["CURRENT_VERSE"] = "1nephi 4:17"
        out_ = [x.strip() for x in simulate(*get("1nephi", (4, 17)), "oral")[0]]
        assert any(x.startswith("that I might obtain the records") for x in out_), f"calibration: SEAM_W96 1 Ne 4:17 ({out_})"
        lines_, sents_ = get("1nephi", (4, 36))
        j_ = " ".join(lines_)
        globals()["CURRENT_VERSE"] = "1nephi 4:36"
        v_ = Verse([j_], sents_)
        o_ = len(al(j_[:j_.index("that the Jews")]))
        ty_, s_, i_ = next((ty, s0, i0) for oo, ty, s0, i0 in v_.cands if oo == o_)
        w_ = score(v_, 0, o_, len(al(j_)), ty_, s_, i_)[2]
        assert not any(x.startswith("join-default") for x in w_), f"calibration: SEAM_W96 1 Ne 4:36 takes no purpose join ({w_})"
        globals()["CURRENT_VERSE"] = None
    # SEAM_EXCEPT_BUT (atu-method 2026-12-04): Mosiah 25:13's "but" becomes the case of "those"
    if EXCEPT_BUT:
        lines_, sents_ = get("mosiah", (25, 13))
        Verse(lines_, sents_)
        bt = next(x for s_ in sents_ for x in s_ if (x.form or "").lower() == "but")
        assert (bt.deprel or "") == "case", f"calibration: SEAM_EXCEPT_BUT - Mosiah 25:13 'none but those' ({bt.deprel})"
    # SEAM_W102 (atu-method 2026-12-04): Alma 38:5's 35-syllable line 2 is within the bound; Alma 12:15 and 12:17 hold; the
    # syllable count meets the hand counts it was given (Alma 38:5 line 2 = 35)
    if W102:
        l2 = "even so much ye shall be delivered out of your trials, and your troubles, and your afflictions, and ye shall be lifted up at the last day."
        # the fallback (atu-method's lens): a vowel + -eth / -est is its own syllable; where- compounds keep their silent e
        for w_, n_ in (("crieth", 2), ("goeth", 2), ("dieth", 2), ("doeth", 2), ("seeth", 2), ("lieth", 2), ("prayeth", 2),
                       ("wherewith", 2), ("whereby", 2)):
            assert syllables(w_) == n_, f"calibration: SEAM_W102 syllables('{w_}') = {syllables(w_)}, not {n_}"
        # atu-method's hand count: 35 (the CMU's first-listed "trials", 2 syllables)
        assert line_syllables(l2.split()) in (34, 35), f"calibration: SEAM_W102 Alma 38:5 line 2 is 34-35 syllables ({line_syllables(l2.split())})"
        def w102_run(bk, cv, on, band="oral"):
            globals()["W102"] = on
            globals()["CURRENT_VERSE"] = f"{bk} {cv[0]}:{cv[1]}"
            try:
                return [x.strip() for x in simulate(*get(bk, cv), band)[0]]
            finally:
                globals()["W102"] = True
        # (within the bound means not FORCED to split; ordinary scoring may still split a line - Alma 38:5 is Stan's pin)
        # Stan's lines are must-holds: Ether 1:43's w73 "/ upon all the face of the earth" is carried by its pin
        _pins = json.loads((Path(__file__).resolve().parents[2] / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"]
        assert "upon all the face of the earth." in _pins.get("ether 1:43", {}).get("lines", []), "calibration: SEAM_W102 - Ether 1:43's pin (Stan w73)"
        # w102 ships with the exceptive-"but" repair: without it, score-first takes Mosiah 25:13's "none / but those" over
        # M119 R4's "/ and this because" (atu-method 2026-12-04)
        assert EXCEPT_BUT, "calibration: SEAM_W102 needs SEAM_EXCEPT_BUT (Mosiah 25:13, M119 R4)"
        # w102 (2): a past-the-bound line in an "it came to pass" sentence is kept for review, never force-split
        # (the engine keeps the span unsplit and lists the verse; publish_edition holds it at its published lines)
        for bk, cv in (("helaman", (11, 24)), ("mormon", (4, 1))):
            W102_REVIEW.clear()
            w102_run(bk, cv, True)
            assert (f"{bk} {cv[0]}:{cv[1]}", "oral") in W102_REVIEW, f"calibration: SEAM_W102 (2) must send {bk} {cv} to review"
        W102_REVIEW.clear()
        for bk, cv in (("alma", (12, 15)), ("alma", (12, 17))):
            assert w102_run(bk, cv, True) == w102_run(bk, cv, False), f"calibration: SEAM_W102 must hold {bk} {cv}"
        globals()["CURRENT_VERSE"] = None
    # SEAM_WHERE_REL (atu-method 2026-12-04): must-find 1 Ne 5:8, 1 Ne 17:3, 3 Ne 27:3, Alma 61:21 re-attached on the noun;
    # must-not 2 Ne 31:6 (after a vocative), 3 Ne 12:13 (a question)
    if WHERE_REL:
        def wr_on_noun(bk, cv, word, head=None):
            globals()["CURRENT_VERSE"] = f"{bk} {cv[0]}:{cv[1]}"
            lines_, sents_ = get(bk, cv)
            Verse(lines_, sents_)
            for s_ in sents_:
                by_ = {int(x.id): x for x in s_ if str(x.id).isdigit()}
                for k_, x in by_.items():
                    if (x.form or "").lower() == word:
                        cl_ = by_.get(int(x.head)) if x.head else None
                        if cl_ is None or (cl_.deprel or "") != "acl:relcl" or not cl_.head:
                            return False
                        if head is not None:
                            return (by_[int(cl_.head)].form or "").lower() in head
                        prev_ = max((j for j in by_ if j < k_ and by_[j].upos != "PUNCT"), default=None)
                        return int(cl_.head) == prev_
            return False
        for bk, cv, w_ in (("1nephi", (5, 8), "whereby"), ("1nephi", (17, 3), "whereby"), ("3nephi", (27, 3), "whereby"),
                           ("alma", (61, 21), "wherewith")):
            assert wr_on_noun(bk, cv, w_), f"calibration: SEAM_WHERE_REL must hang {bk} {cv} '{w_}' on its noun"
        # the true head above a preposition's object (both a70 readers on 2 Ne 31:21; atu-method on Alma 34:33)
        # (2 Ne 31:21: "none other way nor name given under heaven whereby" - UD hangs a modifier shared by "way nor name" on the
        # first conjunct, so "way" or "name" is the head; never "heaven")
        assert wr_on_noun("2nephi", (31, 21), "whereby", ("name", "way")), "calibration: SEAM_WHERE_REL 2 Ne 31:21 'whereby' on 'way / name'"
        assert wr_on_noun("alma", (34, 33), "wherein", ("night",)), "calibration: SEAM_WHERE_REL Alma 34:33 'wherein' on 'night'"
        for bk, cv, w_ in (("2nephi", (31, 6), "wherein"), ("3nephi", (12, 13), "wherewith")):
            assert not wr_on_noun(bk, cv, w_), f"calibration: SEAM_WHERE_REL must leave {bk} {cv} '{w_}'"
        globals()["CURRENT_VERSE"] = None
    # SEAM_W104 (atu-method 2026-12-04): must-find 2 Ne 21:10, 2 Ne 25:28, Mosiah 3:24, Mosiah 17:10, Alma 39:8, Mormon 3:16,
    # Ether 5:4 joined at the role phrase; Stan's Mosiah 18:9 "stand as witnesses" stays joined; must-not Alma 37:14, Ether
    # 2:7, Mosiah 21:35, Mosiah 18:10 (both bands)
    if W104:
        def w104_run(bk, cv, on, band="oral"):
            globals()["W104"] = on
            globals()["CURRENT_VERSE"] = f"{bk} {cv[0]}:{cv[1]}"
            try:
                return [x.strip() for x in simulate(*get(bk, cv), band)[0]]
            finally:
                globals()["W104"] = True
        for bk, cv in (("2nephi", (21, 10)), ("2nephi", (25, 28)), ("mosiah", (3, 24)), ("mosiah", (17, 10)), ("alma", (39, 8)),
                       ("mormon", (3, 16)), ("ether", (5, 4)), ("mosiah", (18, 9))):
            out_ = w104_run(bk, cv, True)
            assert not any(re.search(r"\b(stand|stood)\b[^,;]*$", x) and nx.lower().startswith(("as ", "for "))
                           for x, nx in zip(out_, out_[1:])), f"calibration: SEAM_W104 must join {bk} {cv} at the role phrase ({out_})"
        for bk, cv in (("alma", (37, 14)), ("ether", (2, 7)), ("mosiah", (21, 35)), ("mosiah", (18, 10))):
            for band in BANDS:
                assert w104_run(bk, cv, True, band) == w104_run(bk, cv, False, band), f"calibration: SEAM_W104 must leave {bk} {cv} ({band})"
        globals()["CURRENT_VERSE"] = None
    # SEAM_W99 (atu-method 2026-12-04): must-find Jacob 4:4, Alma 61:1, Hel 14:3, Hel 14:4 joined at the measure / time
    # noun; must-not 3 Ne 19:2, Enos 1:8, Alma 8:27, Alma 57:12, Hel 13:9, Hel 2:1 (the time phrase belongs to the verb)
    if W99:
        def w99_run(bk, cv, on, band="oral"):
            globals()["W99"] = on
            globals()["CURRENT_VERSE"] = f"{bk} {cv[0]}:{cv[1]}"
            try:
                return [x.strip() for x in simulate(*get(bk, cv), band)[0]]
            finally:
                globals()["W99"] = True
        for bk, cv, end_ in (("jacob", (4, 4), "many hundred years"), ("alma", (61, 1), "soon"),
                             ("helaman", (14, 3), "in the night"), ("helaman", (14, 4), "the night")):
            out_ = w99_run(bk, cv, True)
            assert not any(x.rstrip(",;").endswith(end_) for x in out_), f"calibration: SEAM_W99 must join {bk} {cv} after '{end_}' ({out_})"
        for bk, cv in (("3nephi", (19, 2)), ("enos", (1, 8)), ("alma", (8, 27)), ("alma", (57, 12)), ("helaman", (13, 9)), ("helaman", (2, 1))):
            for band in BANDS:
                assert w99_run(bk, cv, True, band) == w99_run(bk, cv, False, band), f"calibration: SEAM_W99 must leave {bk} {cv} ({band})"
        globals()["CURRENT_VERSE"] = None
    # SEAM_D3_INSIDE (w97; rebuilt on atu-method's read, ledger 8ec9238): Alma 1:2's frame edge scores no D3a / D3b and joins
    # through w54's time-frame join-default (Stan: "DOES feel like an over break to me"); Alma 57:6 and 63:4 join too;
    # Mosiah 18:7 keeps its D3b before "after many days"; the five frames with no ratified join-default keep their breaks
    # (the new-referent point stays live there): 2 Ne 5:24, Alma 15:15, Alma 57:16, Alma 5:12, Ether 12:11
    if D3_INSIDE:
        def d3_why(bk, cv, phrase):
            lines_, sents_ = get(bk, cv)
            j_ = " ".join(lines_)
            globals()["CURRENT_VERSE"] = f"{bk} {cv[0]}:{cv[1]}"
            v_ = Verse([j_], sents_)
            o_ = len(al(j_[:j_.index(phrase)]))
            ty_, s_, i_ = next((ty, s0, i0) for oo, ty, s0, i0 in v_.cands if oo == o_)
            return score(v_, 0, o_, len(al(j_)), ty_, s_, i_)[2]
        w_ = d3_why("alma", (1, 2), "there was a man")
        assert not any("D3a" in x or "D3b" in x for x in w_) and any("(w54)" in x for x in w_), \
            f"calibration: SEAM_D3_INSIDE - Alma 1:2's frame edge: no D3, the w54 join-default ({w_})"
        assert any("D3b" in x for x in d3_why("mosiah", (18, 7), "after many days")), "calibration: SEAM_D3_INSIDE - Mosiah 18:7 keeps its D3b"
        def d3_run(bk, cv, on, band="oral"):
            globals()["D3_INSIDE"] = on
            globals()["CURRENT_VERSE"] = f"{bk} {cv[0]}:{cv[1]}"
            try:
                return [x.strip() for x in simulate(*get(bk, cv), band)[0]]
            finally:
                globals()["D3_INSIDE"] = True
        for bk, cv, frame_end in (("alma", (1, 2), "in the judgment-seat,"), ("alma", (57, 6), "twenty and ninth year,"),
                                  ("alma", (63, 4), "reign of the judges,")):
            out_ = d3_run(bk, cv, True)
            assert not any(x.endswith(frame_end) for x in out_), f"calibration: SEAM_D3_INSIDE must join {bk} {cv} after its frame ({out_})"
        # both bands (atu-method's lens note): the five frames with no ratified join-default keep their layout - save Ether 12:11
        # in the silent band, where the D3a that scored "in the gift of his Son, / hath God" is gone (w97) and the new
        # referent alone does not carry the break at silent size; there the frame joins its clause (consistent with 21c1828)
        for bk, cv in (("2nephi", (5, 24)), ("alma", (15, 15)), ("alma", (57, 16)), ("alma", (5, 12)), ("ether", (12, 11))):
            for band in BANDS:
                if (bk, cv, band) == ("ether", (12, 11), "silent"):
                    assert "But in the gift of his Son hath God prepared a more excellent way;" in d3_run(bk, cv, True, band), \
                        "calibration: SEAM_D3_INSIDE - Ether 12:11 (silent): the means frame joins its clause"
                    continue
                assert d3_run(bk, cv, True, band) == d3_run(bk, cv, False, band), \
                    f"calibration: SEAM_D3_INSIDE must leave {bk} {cv} ({band}; no ratified join-default)"
        # never at an interruption seam or before a non-finite clause: 1 Ne 1:4 "king of Judah, / (my father, Lehi, having dwelt …"
        lines_, sents_ = get("1nephi", (1, 4))
        j_ = " ".join(lines_)
        globals()["CURRENT_VERSE"] = "1nephi 1:4"
        v_ = Verse([j_], sents_)
        o_ = len(al(j_[:j_.index("my father, Lehi")]))
        ty_, s_, i_ = next((ty, s0, i0) for oo, ty, s0, i0 in v_.cands if oo == o_)
        w_ = score(v_, 0, o_, len(al(j_)), ty_, s_, i_)[2]
        assert not any("(w54)" in x for x in w_), f"calibration: SEAM_D3_INSIDE - 1 Ne 1:4's S-f seam takes no frame join ({w_})"
        globals()["CURRENT_VERSE"] = None
    # SEAM_D3B_FRONT (atu-method 2026-12-04): must-find Mosiah 18:7's seam before "after many days"; must-not Jacob 6:7
    # "/ all the day long", 3 Ne 28:1 "/ after that I am gone", 2 Ne 30:18 "/ shall at that day", and Alma 1:2's frame
    # edge "/ there was a man" (the break AFTER the frame)
    if D3B_FRONT:
        def d3b_at(bk, cv, phrase):
            lines_, sents_ = get(bk, cv)
            j_ = " ".join(lines_)
            globals()["CURRENT_VERSE"] = f"{bk} {cv[0]}:{cv[1]}"
            v_ = Verse([j_], sents_)
            o_ = len(al(j_[:j_.index(phrase)]))
            ty_, s_, i_ = next((ty, s0, i0) for oo, ty, s0, i0 in v_.cands if oo == o_)
            return any("(D3b" in w for w in score(v_, 0, o_, len(al(j_)), ty_, s_, i_)[2])
        assert d3b_at("mosiah", (18, 7), "after many days"), "calibration: SEAM_D3B_FRONT must score Mosiah 18:7 before 'after many days'"
        for bk, cv, ph in (("jacob", (6, 7), "all the day long"), ("3nephi", (28, 1), "after that I am gone"),
                           ("2nephi", (30, 18), "shall at that day"), ("alma", (1, 2), "there was a man")):
            assert not d3b_at(bk, cv, ph), f"calibration: SEAM_D3B_FRONT must not score D3b at {bk} {cv} before {ph!r}"
        globals()["CURRENT_VERSE"] = None
    # SEAM_CONJ_PART (atu-method 2026-12-04): must-find Mosiah 29:45's "/ being eighty" typed S-a; must-not-change Stan's
    # Mosiah 18:4 anchor and the participle-governed series (Alma 1:32, Hel 4:12, Mosiah 3:5), both bands
    if CONJ_PART:
        lines_, sents_ = get("mosiah", (29, 45))
        j_ = " ".join(lines_)
        v_ = Verse([j_], sents_)
        o_ = len(al(j_[:j_.index("being eighty")]))
        assert any(oo == o_ and "S-a" in ty and "S-b" not in ty for oo, ty, _s, _i in v_.cands), \
            "calibration: SEAM_CONJ_PART must type Mosiah 29:45 '/ being eighty' S-a"
        def cp_run(bk, cv, band, on):
            # CONJ_PART's own effect, measured with SEAM_W48_CLAUSE at its default (off): with W48_CLAUSE on and CONJ_PART
            # off, Alma 22:19 breaks "Aaron and his brethren / standing" - W48_CLAUSE's interaction, asserted in its own
            # calibration (the live pair, both on, leaves the verse as it is)
            w48c_ = globals()["W48_CLAUSE"]
            globals()["CONJ_PART"] = on
            globals()["W48_CLAUSE"] = False
            globals()["CURRENT_VERSE"] = f"{bk} {cv[0]}:{cv[1]}"
            try:
                return [x.strip() for x in simulate(*get(bk, cv), band)[0]]
            finally:
                globals()["CONJ_PART"] = True
                globals()["W48_CLAUSE"] = w48c_
        # atu-method's read (2026-12-04): Mosiah 20:12 is the second must-find; Alma 22:19 (a perception verb's predicative
        # complement, l.75), 3 Ne 22:11 (a form of address, l.90), 2 Ne 15:19 and 3 Ne 28:6 (not participles) must not change
        # the must-find tests a participle the parse hangs as CONJ; the parse audit's fold (atu-method staged fold, 2026-12-05)
        # re-labels Mosiah 20:12's "having been wounded" advcl - the shape CONJ_PART repairs is gone from the live verse, so
        # the must-find asserts on the verse's frozen pre-fold tree (atu-method's ruling, 2026-12-05) and the live verse is
        # logged with its new shape (its line is held by the UD-fold hold until gated)
        with calib_on_fixture("mosiah", (20, 12)):
            assert "having been wounded and left upon the ground," in cp_run("mosiah", (20, 12), "oral", True), \
                "calibration: SEAM_CONJ_PART must split Mosiah 20:12 (frozen fixture) before 'having been wounded'"
        calib_shape_note(get, "mosiah", (20, 12), "wounded", "SEAM_CONJ_PART's must-find")
        for bk, cv in (("mosiah", (18, 4)), ("alma", (1, 32)), ("helaman", (4, 12)), ("mosiah", (3, 5)), ("alma", (22, 19)),
                       ("3nephi", (22, 11)), ("2nephi", (15, 19)), ("3nephi", (28, 6))):
            for band in BANDS:
                assert cp_run(bk, cv, band, True) == cp_run(bk, cv, band, False), \
                    f"calibration: SEAM_CONJ_PART must leave {bk} {cv} ({band}) as without it"
        globals()["CURRENT_VERSE"] = None
    # SEAM_W108 (w108 (b), atu-method a1b3759): must-change Mosiah 9:10 'of king Laman, / to bring' (joined); 1 Ne 7:1's
    # break before the participant's appositive 'for him, / Lehi, that he should take' (joined); 3 Ne 12:27 stays joined
    # (the by-agent a participant); must-not: 'it came to pass that' (1 Ne 7:1's own), a later that-clause past a clause of
    # the predicate's own (Alma 11:25 'thy desire that I should deny …, that thou mightest'), a planted interrupting adjunct.
    # Alma 37:12 waits on its parse ('it' nsubj, not expl - sent to the parse audit)
    if W108:
        def w108_run(bk, cv):
            globals()["CURRENT_VERSE"] = f"{bk} {cv[0]}:{cv[1]}"
            try:
                return [x.strip() for x in simulate(*get(bk, cv), "oral")[0]]
            finally:
                globals()["CURRENT_VERSE"] = None
        out_ = w108_run("mosiah", (9, 10))
        assert any("king Laman, to bring my people into bondage" in x for x in out_), f"calibration: SEAM_W108 Mosiah 9:10 ({out_})"
        out_ = w108_run("1nephi", (7, 1))
        assert any("not meet for him, Lehi, that he should take" in x for x in out_), f"calibration: SEAM_W108 1 Ne 7:1 ({out_})"
        assert not any(x.startswith("that he should take") or x.startswith("Lehi, that") for x in out_)
        out_ = w108_run("3nephi", (12, 27))
        assert any("old time, that thou shalt not commit adultery" in x for x in out_), f"calibration: SEAM_W108 3 Ne 12:27 ({out_})"
        def w108_cut_at(bk, cv, form, nth=0):
            s_ = [s for s in get(bk, cv)[1] if any(t.form == form for t in s)][0]
            by_ = {int(t.id): t for t in s_}
            kd_ = {}
            for t in s_:
                if t.head and int(t.head) in by_:
                    kd_.setdefault(int(t.head), []).append(int(t.id))
            x_ = [int(t.id) for t in s_ if t.form == form][nth]
            return w108_cut(x_, by_, kd_)
        for s_ in get("1nephi", (7, 1))[1]:
            by_ = {int(t.id): t for t in s_}
            kd_ = {}
            for t in s_:
                if t.head and int(t.head) in by_:
                    kd_.setdefault(int(t.head), []).append(int(t.id))
            for t in s_:
                if (t.form or "") == "that" and int(t.id) > 1 and (by_.get(int(t.id) - 1).form or "") == "pass":
                    assert w108_site(int(t.id), by_, kd_) is None, "calibration: SEAM_W108 reached 'it came to pass that'"
        assert w108_cut_at("alma", (11, 25), "that", 1) is None, "calibration: SEAM_W108 Alma 11:25's purpose that-clause"
        # atu-method 0bce994: Alma 37:12's 'it' is expl on the second pass - its must-change runs; Mormon 4:4 is a cleft (no
        # postponed subject) and 3 Ne 3:3 has a vocative between (a part 2 review candidate): neither is barred
        out_ = w108_run("alma", (37, 12))
        assert any(x.startswith("And it may suffice if I only say") for x in out_), f"calibration: SEAM_W108 Alma 37:12 ({out_})"
        assert w108_cut_at("mormon", (4, 4), "that") is None, "calibration: SEAM_W108 must not reach Mormon 4:4's cleft"
        assert w108_cut_at("3nephi", (3, 3), "that") is None, "calibration: SEAM_W108 must not bar 3 Ne 3:3 (a vocative between)"
        # Alma 7:20 is review's (named, atu-method 0cebecc): the bar never decides it, though its tree reads adjacent
        s_ = [s for s in get("alma", (7, 20))[1] if any(t.form == "testimony" for t in s)][0]
        by_ = {int(t.id): t for t in s_}
        kd_ = {}
        for t in s_:
            if t.head and int(t.head) in by_:
                kd_.setdefault(int(t.head), []).append(int(t.id))
        th_ = max(int(t.id) for t in s_ if t.form == "that" and (t.deprel or "") == "mark" and int(t.id) < 25)
        globals()["CURRENT_VERSE"] = "alma 7:20"
        try:
            assert w108_bar([by_[k] for k in sorted(by_) if k < th_], [by_[k] for k in sorted(by_) if k >= th_], by_, kd_) is None, \
                "calibration: SEAM_W108 must not bar Alma 7:20 (named for review)"
        finally:
            globals()["CURRENT_VERSE"] = None
    # SEAM_W108B (w108 (b) (2)): the break before an interrupting adjunct is barred (Alma 41:2 'requisite and just, /
    # according to'); the break after it is not this bar's (the licensed resumption at Alma 41:2); the review list holds
    # Moroni 8:9, 3 Ne 12:21, 3 Ne 3:3 and not 3 Ne 12:27 / Alma 40:11 (a by-agent is a participant) - w108b_candidates.py
    if W108B:
        s_ = [s for s in get("alma", (41, 2))[1] if any(t.form == "according" for t in s)][0]
        by_ = {int(t.id): t for t in s_}
        kd_ = {}
        for t in s_:
            if t.head and int(t.head) in by_:
                kd_.setdefault(int(t.head), []).append(int(t.id))
        acc_ = next(int(t.id) for t in s_ if t.form == "according")
        th_ = next(int(t.id) for t in s_ if t.form == "that" and int(t.id) > acc_)
        assert (w108b_seam(acc_, by_, kd_) or ("",))[0] == "before", "calibration: SEAM_W108B Alma 41:2 '/ according to' is before"
        assert (w108b_seam(th_, by_, kd_) or ("",))[0] == "after", "calibration: SEAM_W108B Alma 41:2 '/ that the soul' is after"
        for bk, cv in (("moroni", (8, 9)), ("3nephi", (12, 21)), ("3nephi", (3, 3)), ("3nephi", (19, 2))):
            assert w108b_candidates(get(bk, cv)[1]), f"calibration: SEAM_W108B {bk} {cv} must be a review candidate"
        assert "alma 7:20" in W108B_REVIEW_NAMED, "calibration: SEAM_W108B Alma 7:20 is named for review"
        for bk, cv in (("3nephi", (12, 27)), ("alma", (40, 11)), ("1nephi", (6, 3))):
            assert not w108b_candidates(get(bk, cv)[1]), f"calibration: SEAM_W108B {bk} {cv} must not be a review candidate"
        class _T:
            def __init__(s, i, f, h, r):
                s.id, s.form, s.head, s.deprel, s.upos, s.lemma = i, f, h, r, "X", f
        pl_ = {1: _T(1, "it", 3, "expl"), 2: _T(2, "is", 3, "cop"), 3: _T(3, "good", 0, "root"), 4: _T(4, "in", 5, "case"),
               5: _T(5, "truth", 3, "obl"), 6: _T(6, "that", 8, "mark"), 7: _T(7, "ye", 8, "nsubj"), 8: _T(8, "go", 3, "csubj")}
        assert w108_cut(6, pl_, {3: [1, 2, 5, 8], 5: [4], 8: [6, 7]}) is None, "calibration: SEAM_W108 planted interrupter"
        pl_[5].deprel = "obl:agent"
        assert w108_cut(6, pl_, {3: [1, 2, 5, 8], 5: [4], 8: [6, 7]}) is not None, "calibration: SEAM_W108 a by-agent parts nothing"
    # SEAM_M122_WHOLE (Stan 2026-12-04): 1 Ne 4:36 splits before "lest" and keeps the pair; Mosiah 18:32 (Stan's 17-word
    # join) and 1 Ne 3:25 ("to slay us, / that he might obtain", the 13-word join) come out as without the switch
    if M122_WHOLE and M119:
        def mw_run(bk, cv, on):
            globals()["M122_WHOLE"] = on
            globals()["CURRENT_VERSE"] = f"{bk} {cv[0]}:{cv[1]}"
            try:
                return [x.strip() for x in simulate(*get(bk, cv), "oral")[0]]
            finally:
                globals()["M122_WHOLE"] = True
        out_ = mw_run("1nephi", (4, 36), True)
        assert "lest they should pursue us and destroy us." in out_, f"calibration: SEAM_M122_WHOLE 1 Ne 4:36 ({out_})"
        for bk, cv in (("mosiah", (18, 32)), ("1nephi", (3, 25))):
            assert mw_run(bk, cv, True) == mw_run(bk, cv, False), f"calibration: SEAM_M122_WHOLE must leave {bk} {cv}"
        globals()["CURRENT_VERSE"] = None
    # SEAM_V2_SHARED (atu-method cleared 2026-12-04): a shared clause-level advcl is not the first verb's own - Mosiah 28:6
    # "went and inquired of the Lord" joins; with CONJ_CLAUSE, Alma 19:5 "go in and see my husband" joins
    if V2_SHARED:
        for bk, cv, ph, need in (("mosiah", (28, 6), "And king Mosiah went and inquired of the Lord", True),
                                 ("alma", (19, 5), "I would that ye should go in and see my husband,", CONJ_CLAUSE)):
            if not need:
                continue
            # the must-find tests a SHARED advcl hung on the first verb; the parse audit's fold re-heads Mosiah 28:6's
            # "if he should let …" as ccomp of "inquired" (atu-method staged fold) - the shape is gone from the live verse,
            # so the must-find asserts on its frozen pre-fold tree and the live verse is logged with its new shape (there
            # the pair meets B1, pair guard (3) on 'he' inside the content clause)
            # Alma 19:5 likewise: the fold made "would" the root and "go" its ccomp ("I would that ye should go in", the
            # audit's correction); the must-find was written on "go" as root, "would" its aux (frozen pre-fold tree).
            # On the live tree the pair passes pair_site (with CONJ_CLAUSE: "and some say" under "would" is a clause
            # conjunct, F5) but _line_is_pair refuses the host "I would that ye should go in" - a V2 gap, logged
            fx_ = calib_on_fixture(bk, cv) if (bk, cv) in (("mosiah", (28, 6)), ("alma", (19, 5))) else contextlib.nullcontext()
            globals()["CURRENT_VERSE"] = f"{bk} {cv[0]}:{cv[1]}"
            with fx_:
                out_ = [x.strip() for x in simulate(*get(bk, cv), "oral")[0]]
            assert ph in out_, f"calibration: SEAM_V2_SHARED must join {bk} {cv} ({out_[:3]})"
            if (bk, cv) == ("mosiah", (28, 6)):
                calib_shape_note(get, bk, cv, "let", "SEAM_V2_SHARED's must-find")
            if (bk, cv) == ("alma", (19, 5)):
                calib_shape_note(get, bk, cv, "go", "SEAM_V2_SHARED x CONJ_CLAUSE's must-find")
        globals()["CURRENT_VERSE"] = None
    # the review reason names a finite appositive that-clause as such, not as a participle (atu-method 2026-12-04, 1 Ne 4:17)
    if not PART_WEIGHT and not W96:          # SEAM_W96 lifts this bar for 1 Ne 4:17 (reviewed nonrestrictive) by design
        globals()["CURRENT_VERSE"] = "1nephi 4:17"
        l_, s_ = get("1nephi", (4, 17))
        j_ = " ".join(l_)
        vv_ = Verse([j_], s_)
        o_ = len(al(j_[:j_.index("that I might obtain")]))
        c_ = [(ty, s2_, i2_) for oo, ty, s2_, i2_ in vv_.cands if oo == o_]
        r_ = " ".join(score(vv_, 0, o_, len(al(j_)), *c_[0])[2]) if c_ else ""
        assert "finite clause on a noun" in r_, f"calibration: 1 Ne 4:17's that-clause must be named a finite clause ({r_})"
        globals()["CURRENT_VERSE"] = None
    def tok(book, cv, form):
        lines, sents = get(book, cv)
        Verse(lines, sents)                      # applies repair_frame_time
        for s in sents:
            for t in s:
                if (t.form or "").lower() == form:
                    by, kids, span = sp._tree(s)
                    return t, s, by, kids, span, Verse(lines, sents)
        raise AssertionError(f"calibration: {form!r} not in {book} {cv}")
    # the verb-conjunct repair (m109): a true noun-hung verb conjunct moves, a mis-tagged adjective in a
    # list does not
    if VCONJ:
        _l, sents = get("mosiah", (12, 11))
        Verse(_l, sents)
        tr = next(t for s_ in sents for t in s_ if (t.form or "").lower() == "trodden")
        hd = next(t for s_ in sents for t in s_ if str(t.id) == str(tr.head) and any(x is tr for x in s_))
        assert hd.upos in ("VERB", "AUX"), f"calibration: VCONJ must move Mosiah 12:11 'trodden' off 'beasts' (on {hd.form})"
        _l, sents = get("alma", (1, 27))
        Verse(_l, sents)
        nd = next(t for s_ in sents for t in s_ if (t.form or "").lower() == "needy")
        hd = next(t for s_ in sents for t in s_ if str(t.id) == str(nd.head) and any(x is nd for x in s_))
        assert hd.upos not in ("VERB", "AUX"), f"calibration: VCONJ must leave Alma 1:27 'needy' in its list (moved to {hd.form})"
    # m122: under w57 (d) the purpose ceiling (17) splits Mosiah 18:12 before "that he may do this work"
    if W57D != "0" and W57D_PURPOSE_CEIL == 17:
        out = simulate(*get("mosiah", (18, 12)), "oral")[0]
        assert any(ln.startswith("that he may do this work") for ln in out), f"calibration: m122 must split Mosiah 18:12 ({out})"
    # R7 purpose infinitive (atu-method's audit of 7f7b740): joins its known cases and leaves the audited
    # non-cases exactly as laid out without it
    if R7INF:
        must_join = (("mosiah", (18, 32), "assembling themselves together to hear the word of the lord"),
                     ("alma", (22, 4), "gone to the land of ishmael, to teach the people of lamoni"))
        leave = (("helaman", (5, 14)), ("mosiah", (5, 5)), ("helaman", (9, 10)), ("ether", (15, 17)),
                 ("1nephi", (11, 34)), ("mosiah", (18, 25)), ("alma", (45, 18)), ("alma", (43, 26)))
        on = {k: simulate(*get(*k), "oral")[0] for k in [m[:2] for m in must_join] + list(leave)}
        globals()["R7INF"] = False
        try:
            off = {k: simulate(*get(*k), "oral")[0] for k in leave}
        finally:
            globals()["R7INF"] = True
        for bk, cv, frag in must_join:
            if W57D != "0" and not R7_PASSED_W74:     # every R7 join case is at risk under w57 (d) until w74 (b)
                if not any(frag in x.lower() for x in on[(bk, cv)]):
                    print(f"ANCHOR AT RISK: {bk} {cv} splits under w57 (d) (Stan's 18:32 among these) - R7 is no keep-reason until it "
                          "passes w74 (b); W57D cannot ship until then (atu-method's w77 ruling)", file=sys.stderr)
                continue
            assert any(frag in x.lower() for x in on[(bk, cv)]), f"calibration: R7 must join {bk} {cv} '{frag}'"
        for k in leave:
            if W135 and k == ("1nephi", (11, 34)):
                # SEAM_W135 (a): a measured ratio (SEAM_W135_RATIO; 1.25 in ab8add3) raises the infinitival ceiling past this
                # 19-word R7 join - the length of Stan's 1 Ne 5:6 join - so the verse need not lay out as without R7. What the
                # audit made it a non-case for (7f7b740, r7_failures: "another sentence shares the line", "; for thus were the
                # twelve") is asserted under W135 at any ratio; at the unset ratio (1.0) the layout is also as without R7
                assert not any("for thus were the twelve" in x and "to fight" in x for x in on[k]), \
                    f"calibration: SEAM_W135 x R7 - 1 Ne 11:34's join must not share its line with another sentence ({on[k]})"
                if W135_RATIO != 1.0:
                    continue
            assert on[k] == off[k], f"calibration: R7 must leave {k} as laid out"
    # m106 as audited (atu-method eae275f (7)): the pair pass refuses to run unless it joins its known
    # pair and leaves every known non-pair exactly as the engine laid it out
    if PAIR_N and PAIR_VARIANT == "V0":   # the audited rule; V1 / V2 are measurements of what it would change
        global PAIR_N_SAVED
        out_on = {}
        for (bk, cv) in (("1nephi", (8, 5)), ("mosiah", (18, 9)), ("1nephi", (2, 4)), ("1nephi", (22, 14)),
                         ("3nephi", (11, 22)), ("3nephi", (15, 17)), ("1nephi", (17, 37)), ("mosiah", (18, 16)),
                         # eee01f6 (7)
                         ("2nephi", (27, 3)), ("3nephi", (18, 9)), ("alma", (5, 10)),
                         # 8e74ea9, hidden series
                         ("mosiah", (22, 3)), ("alma", (3, 23)), ("3nephi", (1, 11)),
                         ("1nephi", (1, 6))):
            out_on[(bk, cv)] = simulate(*get(bk, cv), "oral")[0]
        PAIR_N_SAVED = PAIR_N
        globals()["PAIR_N"] = 0
        try:
            out_off = {k: simulate(*get(*k), "oral")[0] for k in out_on}
        finally:
            globals()["PAIR_N"] = PAIR_N_SAVED
        assert any(x.startswith("and he came and stood") for x in out_on[("1nephi", (8, 5))]), \
            "calibration: m106 must join 1 Ne 8:5 'came and stood before me'"
        for k in list(out_on)[1:-1]:
            assert out_on[k] == out_off[k], f"calibration: m106 must leave {k} as laid out (a series, a new clause, or a sentence)"
        # 1 Ne 1:6: the audited fusion "and he saw and heard much; and because of … he did quake" must not
        # form (its other pair, "there came a pillar of fire and dwelt upon a rock", may)
        assert not any(x.lower().startswith("and he saw and heard") for x in out_on[("1nephi", (1, 6))]),             "calibration: m106 must not fuse 1 Ne 1:6 'and he saw and heard much; and because …'"
        # Alma 14:20: the hidden series "departed / and went their ways, / but came again" stays apart; the
        # verse's later real pair "many came forth also, and smote them" may join
        a1420 = simulate(*get("alma", (14, 20)), "oral")[0]
        assert not any("departed and went" in x for x in a1420), "calibration: m106 must not join Alma 14:20's hidden series"
    # a73: the published frame-only line joins its clause (Mosiah 18:4); a frame the simulation would
    # leave at a line's end is refused (Alma 8:14 "…, / it came to pass / while Alma …" before a73)
    if AICTP_JOIN:
        for (bk, cv, first) in (("mosiah", (18, 4), "And it came to pass that as many as"),):
            out_, _ = simulate(*get(bk, cv), "oral")
            assert out_[0].startswith(first), f"calibration: a73 {bk} {cv} must open '{first}', got {out_[0][:50]!r}"
        for (bk, cv) in (("alma", (8, 14)), ("mosiah", (18, 4)), ("alma", (56, 39)), ("3nephi", (26, 15))):
            out_, _ = simulate(*get(bk, cv), "oral")
            assert not any(re.search(r"it came to pass,?( that)?\W*$", x, re.I) for x in out_), \
                f"calibration: a73 {bk} {cv} leaves the frame at a line's end"
    # w59 (a) (Stan 2026-12-03, "on w59 - 18:5, 18:28 both look correct in their longer form"): under
    # w57 (d) the two lines stay whole - the anchors (m92) the length cost must not reach. The 18:28 line
    # is the 18-word one Stan was shown (wiki 5fb0a1c Pending l.34), after the break before "of their own"
    if W57D != "0" and os.environ.get("SEAM_W57D_DIAG_SKIP59") != "1":   # DIAG: diagnosis runs only, never a report
        for bk, cv, whole in (("mosiah", (18, 5), "there being near the water a thicket of small trees, where he did hide himself in the daytime from the searches of the king."),
                              ("mosiah", (18, 28), "of their own free will and good desires towards God, and to those priests that stood in need,")):
            out_, _ = simulate(*get(bk, cv), "oral")
            assert any(whole in x for x in out_), f"calibration: w59 (a) {bk} {cv} must keep '{whole[:40]}…' whole"
        nf = frame_words_tok([type("T", (), {"form": w, "upos": "PUNCT" if w == "," else "X"})() for w in
                              "And behold , I say unto you , that".split()])
        assert nf == 6, f"calibration: the frame list must not count 'And behold, I say unto you' (counted {nf})"
    # A1 (SEAM_DASH_SPLIT): a break chosen inside a dash-joined token is taken at the dash, never dropped
    # silently - Mormon 3:2 "Cry unto this people-- / Repent ye" must split; Alma 3:1 (no break chosen at its
    # dashes on this parse) must not change
    if DASH_SPLIT:
        out_, _ = simulate(*get("mormon", (3, 2)), "oral")
        assert any(x.rstrip().endswith("people--") for x in out_), f"calibration: A1 Mormon 3:2 must split at 'people--' ({out_})"
        globals()["DASH_SPLIT"] = False
        try:
            off_ = simulate(*get("alma", (3, 1)), "oral")[0]
        finally:
            globals()["DASH_SPLIT"] = True
        assert simulate(*get("alma", (3, 1)), "oral")[0] == off_, "calibration: A1 must leave Alma 3:1 as laid out"
    # SEAM_QUOTE (atu-method on class 2): the speech-frame bar exempts distinct direct discourse and still
    # binds a content clause - scored on the published boundaries themselves
    if QUOTE:
        import bar_audit as _ba
        for bk, cv, l1_end, want in (("1nephi", (1, 13), "saying:", False), ("alma", (9, 18), "I say unto you", True)):
            lines, sents = get(bk, cv)
            hits = [r for r in _ba.boundary_verdicts(lines, sents) if r[1].rstrip().endswith(l1_end)]
            barred = any(r[3] == "bar" and "speech frame" in r[4] for r in hits)
            if W121 and want:
                # w121 (b): Alma 9:18's 'I say unto you / that if ye persist' is indirect speech - weighed, no longer barred
                assert not barred, f"calibration: SEAM_W121 - {bk} {cv} '{l1_end} /' (indirect speech) must not be barred ({hits})"
                continue
            # bar_audit lists only barred / floor / no-seam boundaries, never a weighed seam: 'exempt' is 'not barred' (an empty
            # list included - on the parse audit's corrected 1 Ne 1:13 the quote seam exists and is weighed, where the live
            # parse opened no seam there at all)
            assert (hits and barred) if want else not barred, \
                f"calibration: SEAM_QUOTE {bk} {cv} '{l1_end} /' must {'stay barred' if want else 'be exempt'} ({hits})"
        # v3 (atu-method's verdict on v2): a lift must actually LICENSE a break - Mosiah 12:37 "Now Abinadi said
        # unto them, / Have ye done all this?" - and the four known-bads must not lift at all: Alma 21:6 (person is
        # the speaker's, under a thou subject), Alma 5:50 (frame verb after the break), Ether 8:24 (a complementizer
        # on a sibling clause; a perception complement), Hel 9:2 (an xcomp is no quote: "commanded him / to prophesy")
        saved = CURRENT_VERSE
        try:
            for bk, cv, must in (("mosiah", (12, 37), True), ("alma", (21, 6), False), ("alma", (5, 50), False),
                                 ("ether", (8, 24), False), ("helaman", (9, 2), False)):
                ref = f"{bk} {cv[0]}:{cv[1]}"
                globals()["CURRENT_VERSE"] = ref
                for k in [k for k in LIFTS if k[0] == ref]:
                    del LIFTS[k]
                out = simulate(*get(bk, cv), "oral")[0]
                lifted = [v for k, v in LIFTS.items() if k[0] == ref]
                if must:
                    assert lifted and any(ln.rstrip().endswith("unto them,") for ln in out), \
                        f"calibration: SEAM_QUOTE v3 must license Mosiah 12:37 'unto them, / Have ye' ({lifted}; {out[:2]})"
                else:
                    assert not lifted, f"calibration: SEAM_QUOTE v3 must not lift in {ref} ({lifted})"
            # v3.1: the canon's own worked case lifts (l.214: a narrator quoting his own earlier words, 1 Ne 11:17),
            # and a purpose clause's might is no backshift - Hel 11:14 "Let there be a famine" stays lifted
            # 1 Ne 11:17's break is the generator's, which seam_sim keeps without asking, so it is scored on the
            # published boundary itself (as 1 Ne 1:13 above)
            lines, sents = get("1nephi", (11, 17))
            hits = [r for r in _ba.boundary_verdicts(lines, sents) if r[1].rstrip().endswith("unto him:")]
            assert not hits, \
                f"calibration: SEAM_QUOTE v3.1 - 1 Ne 11:17 'And I said unto him: / I know' must be licensed (l.214) ({hits})"
            # v3.2: a frame inside a quotation is not the narrator's - Jacob 5:22 "I said unto thee, / I have
            # nourished it" (inside the Lord's speech) must not lift
            ref = "jacob 5:22"
            globals()["CURRENT_VERSE"] = ref
            for k in [k for k in LIFTS if k[0] == ref]:
                del LIFTS[k]
            simulate(*get("jacob", (5, 22)), "oral")
            assert not any(k[0] == ref for k in LIFTS), "calibration: SEAM_QUOTE v3.2 must not lift in Jacob 5:22"
            ref = "helaman 11:14"
            globals()["CURRENT_VERSE"] = ref
            for k in [k for k in LIFTS if k[0] == ref]:
                del LIFTS[k]
            simulate(*get("helaman", (11, 14)), "oral")
            assert any(k[0] == ref for k in LIFTS), f"calibration: SEAM_QUOTE v3.1 must still lift in {ref}"
            # (4'): the lift is placed at the quote's first word, never one word inside it
            globals()["CURRENT_VERSE"] = "2nephi 16:7"
            out = simulate(*get("2nephi", (16, 7)), "oral")[0]
            assert not any(ln.rstrip().endswith("Lo,") for ln in out), f"calibration: SEAM_QUOTE v3 must not break after 'Lo,' in 2 Ne 16:7 ({out})"
        finally:
            globals()["CURRENT_VERSE"] = saved
            LIFTS.clear()
    # Stan's own 18:9 line (his w53 reaction): "… in all places that ye may be in, / even until death," - a must-keep in
    # every run (atu-method, 2026-12-03: SEAM_W48_MEMBER undid it while the old 18:9 checks still passed)
    globals()["CURRENT_VERSE"] = "mosiah 18:9"
    out = simulate(*get("mosiah", (18, 9)), "oral")[0]
    assert any(ln.rstrip().endswith("ye may be in,") and k + 1 < len(out) and out[k + 1].startswith("even until death")
               for k, ln in enumerate(out)), f"calibration: Stan's Mosiah 18:9 '…ye may be in, / even until death' must keep ({out})"
    # SEAM_VETO_FRAME: silent Mosiah 18:32 keeps the purpose with its verb and breaks before the main clause
    if VETO_FRAME:
        globals()["CURRENT_VERSE"] = "mosiah 18:32"
        out = simulate(*get("mosiah", (18, 32)), "silent")[0]
        assert any(ln.endswith("to hear the word of the Lord") for ln in out) and             any(ln.startswith("they were discovered") for ln in out), f"calibration: SEAM_VETO_FRAME - silent Mosiah 18:32 ({out})"
    # SEAM_BARE_PRON + SEAM_LONE_WORD under SEAM_MIN_WEIGHT: 2 Ne 3:18 never leaves "And I," alone; Jacob 4:9 never "O then,"
    if MIN_WEIGHT and BARE_PRON and LONE_WORD:
        for bk, cv, lone in (("2nephi", (3, 18), "And I,"), ("jacob", (4, 9), "O then,")):
            out = simulate(*get(bk, cv), "oral")[0]
            assert lone not in [ln.strip() for ln in out], f"calibration: {bk} {cv} must not leave '{lone}' alone ({out[:3]})"
    # SEAM_PERC_ACL: must bar 1 Ne 11:24 "the Son of God / going forth"; must not fire anywhere in 1 Ne 10:2 ("made an
    # end of speaking": the participle hangs on the object of a verb that is no perception verb)
    if PERC_ACL:
        def reasons_at(bk, cv, prefix=None):
            lines, sents = get(bk, cv)
            j_ = " ".join(lines)
            vv = Verse([j_], sents)
            out = []
            for oo, ty, s_, i_ in vv.cands:
                if prefix is None or oo == len(al(j_[:j_.index(prefix) + len(prefix)])):
                    out += score(vv, 0, oo, len(al(j_)), ty, s_, i_)[2]
            return out
        assert any("hung on the object" in w for w in reasons_at("1nephi", (11, 24), "and I beheld the Son of God")),             "calibration: SEAM_PERC_ACL must bar 1 Ne 11:24 'the Son of God / going forth'"
        assert not any("hung on the object" in w for w in reasons_at("1nephi", (10, 2))),             "calibration: SEAM_PERC_ACL must not fire in 1 Ne 10:2"
    # SEAM_GROUP_F (w75): a63 keeps its +1 for 1 Ne 18:13 "a great storm, / yea, a great and terrible tempest" (an
    # appositive with dependents) and drops it for 1 Ne 13:16 "I, / Nephi" (a bare name); m37 (c) keeps its -3 for 1 Ne 13:7 "gold, / and silver"
    # (lexicalized: 27 corpus pairs) and drops it for "gold ... / and silks" (1 pair, not given)
    # SEAM_G1: 1 Ne 16:3 "And now my brethren, / if ye were righteous" and Alma 33:21 "O my brethren, / if ye could" are
    # barred; Moroni 8:30 "Farewell, my son, until I shall write unto you, / or shall meet you again" (content) is not
    if G1:
        def g1_why(bk, cv, start, before):
            lines, sents = get(bk, cv)
            j_ = " ".join(lines)
            vv = Verse([j_], sents)
            a_ = len(al(j_[:j_.index(start)]))
            o = len(al(j_[:j_.index(before)]))
            c = [(ty, s_, i_) for oo, ty, s_, i_ in vv.cands if oo == o]
            assert c, f"calibration: SEAM_G1 - no seam at {bk} {cv} before '{before}'"
            return " ".join(score(vv, a_, o, len(al(j_)), *c[0])[2])
        assert "never stands alone" in g1_why("1nephi", (16, 3), "And now my brethren", " if ye were righteous"), \
            "calibration: SEAM_G1 must bar 1 Ne 16:3 'And now my brethren, /'"
        assert "never stands alone" in g1_why("alma", (33, 21), "O my brethren", " if ye could be healed"), \
            "calibration: SEAM_G1 must bar Alma 33:21 'O my brethren, /'"
        assert "never stands alone" not in g1_why("moroni", (8, 30), "Farewell, my son", " or shall meet you again"), \
            "calibration: SEAM_G1 must not bar Moroni 8:30 '… until I shall write unto you, / or shall meet you again'"
        # the input's own lone lines join the clause they open: 2 Ne 11:3 "Nevertheless," and Ether 12:29 "O Lord,"
        for bk, cv, lone in (("2nephi", (11, 3), "Nevertheless,"), ("ether", (12, 29), "O Lord,")):
            globals()["CURRENT_VERSE"] = f"{bk} {cv[0]}:{cv[1]}"
            lines_, sents_ = get(bk, cv)
            assert lone in [ln.strip() for ln in lines_], f"calibration: SEAM_G1 - {bk} {cv}'s input has no lone '{lone}'"
            out = simulate(lines_, sents_, "oral")[0]
            assert lone not in [ln.strip() for ln in out], f"calibration: SEAM_G1 must join {bk} {cv}'s lone '{lone}' ({out[:3]})"
    # SEAM_DO_AS / SEAM_PREP_MANIFEST (Stan 2026-12-04): 1 Ne 2:3 "wherefore he did / as the Lord commanded him" is barred,
    # and its earlier seam "of the Lord, / wherefore he did" is not; 1 Ne 1:19 "manifested plainly / of the coming of a
    # Messiah" opens no open seam, while "testified / of their wickedness" elsewhere is untouched by the addition
    # SEAM_W84 alike: Stan's 1 Ne 3:22 trinomial on one line; the gold / silver / precious things list is never split
    # partially in 2:4, 3:22, 3:24 (atu-method 2026-12-04, the consistency case)
    if "alike" in W84_PARTS:
        globals()["CURRENT_VERSE"] = "1nephi 3:22"
        out_ = [x.strip() for x in simulate(*get("1nephi", (3, 22)), "oral")[0]]
        assert any("our gold, and our silver, and our precious things" in x for x in out_), f"calibration: SEAM_W84 alike must join 1 Ne 3:22's trinomial ({out_})"
        # Stan's Mosiah 18:2 anchor (ANCHORS_SPLIT): "/ and his resurrection and ascension into heaven" - a member with its own
        # determiner after the members sharing "the" starts a new unit (w48's first_det); alike must not join it in
        for band in ("oral", "silent"):
            globals()["CURRENT_VERSE"] = "mosiah 18:2"
            out_ = [x.strip() for x in simulate(*get("mosiah", (18, 2)), band)[0]]
            assert any(x.startswith("and his resurrection") for x in out_), f"calibration: SEAM_W84 alike must keep Stan's Mosiah 18:2 '/ and his resurrection' ({band}: {out_})"
        for cv in ((2, 4), (3, 24)):
            globals()["CURRENT_VERSE"] = f"1nephi {cv[0]}:{cv[1]}"
            out_ = [x.strip() for x in simulate(*get("1nephi", cv), "oral")[0]]
            j_ = " / ".join(out_)
            assert not (("silver, /" in j_ or "/ and his silver" in j_ or "/ and our silver" in j_) and "gold, and" in j_.replace(" / ", " ")
                        and ("gold, /" in j_) != ("silver, /" in j_)), f"calibration: SEAM_W84 alike - 1 Ne {cv} gold / silver list split partially ({out_})"
        globals()["CURRENT_VERSE"] = None
    # SEAM_W84 (member): Stan's 1 Ne 2:10 trio on one line, keeping "valley, /"; Stan's Mosiah 18:9 "… ye may be in, / even
    # until death," holds (both bands)
    if "member" in W84_PARTS:
        for band in ("oral", "silent"):
            globals()["CURRENT_VERSE"] = "1nephi 2:10"
            out_ = [x.strip() for x in simulate(*get("1nephi", (2, 10)), band)[0]]
            assert "firm and steadfast, and immovable in keeping the commandments of the Lord!" in out_ and \
                any(x.endswith("this valley,") for x in out_), f"calibration: SEAM_W84 must join 1 Ne 2:10's trio, keeping 'valley, /' ({band}: {out_})"
            globals()["CURRENT_VERSE"] = "mosiah 18:9"
            out_ = [x.strip() for x in simulate(*get("mosiah", (18, 9)), band)[0]]
            assert any(x.startswith("even until death") for x in out_), f"calibration: SEAM_W84 must keep Mosiah 18:9 '/ even until death,' ({band}: {out_})"
        globals()["CURRENT_VERSE"] = None
    # SEAM_G4_ANAC: Alma 18:16 opens the S-f before "therefore he perceived"; 1 Ne 7:8 keeps "/ therefore I spake"; Alma 51:4
    # "/ were angry" and 1 Ne 5:6 "did my father, Lehi, / comfort" get no new seam (one subject)
    if G4_ANAC:
        def ga_seam(bk, cv, before):
            lines_, sents_ = get(bk, cv)
            j_ = " ".join(lines_)
            vv = Verse([j_], sents_)
            o = len(al(j_[:j_.index(before)]))
            return [ty for oo, ty, s_, i_ in vv.cands if oo == o]
        assert any("S-f" in ty for ty in ga_seam("alma", (18, 16), " therefore he perceived")), "calibration: SEAM_G4_ANAC must open Alma 18:16's resumption"
        globals()["CURRENT_VERSE"] = "1nephi 7:8"
        out_ = [x.strip() for x in simulate(*get("1nephi", (7, 8)), "oral")[0]]
        assert any(x.startswith("therefore I spake") for x in out_), f"calibration: SEAM_G4_ANAC must keep 1 Ne 7:8 '/ therefore I spake' ({out_})"
        globals()["CURRENT_VERSE"] = None
        assert not any("S-f" in ty for ty in ga_seam("alma", (51, 4), " were angry with him")), "calibration: SEAM_G4_ANAC must open no seam at Alma 51:4"
        # the first build's lens reverts (2026-12-04) are must-nots: no anacoluthon found there
        for bk, cv in (("mosiah", (11, 11)), ("jacob", (4, 2)), ("2nephi", (3, 12)), ("ether", (6, 22)), ("ether", (13, 5))):
            _l, _s = get(bk, cv)
            for s_ in _s:
                by_, kids_, sp_ = sp._tree(s_)
                hits = [v_ for v_ in by_ if _anacoluthon(v_, by_, kids_, sp_) is not None]
                assert not hits or (bk, cv) == ("ether", (13, 5)), f"calibration: SEAM_G4_ANAC must find no anacoluthon in {bk} {cv} ({hits})"
    # SEAM_PART_CONJ (w86): 1 Ne 2:16 splits before "nevertheless being large in stature" (Skousen agrees); 1 Ne 1:1 and
    # Stan's Mosiah 18:25 (coordinated infinitives, w61 / m108) keep their lines; every ANCHORS_SPLIT line of Stan's holds
    if os.environ.get("SEAM_PART_CONJ", "0") == "1":
        globals()["CURRENT_VERSE"] = "1nephi 2:16"
        out_ = [x.strip() for x in simulate(*get("1nephi", (2, 16)), "oral")[0]]
        assert any(x.startswith("nevertheless being large in stature") for x in out_), f"calibration: SEAM_PART_CONJ must split 1 Ne 2:16 ({out_})"
        globals()["CURRENT_VERSE"] = None
    # SEAM_SPEECH_ADJ: 1 Ne 2:17 "spake unto Sam, / making known" and 1 Ne 9:1 "speak, / as he dwelt" are not speech-frame
    # cuts; "I say unto you, / there are" (Alma 60:12, 3 Ne 19:36) still is
    if SPEECH_ADJ:
        def sa_why(bk, cv, before):
            lines_, sents_ = get(bk, cv)
            j_ = " ".join(lines_)
            vv = Verse([j_], sents_)
            o = len(al(j_[:j_.index(before)]))
            c = [(ty, s_, i_) for oo, ty, s_, i_ in vv.cands if oo == o]
            return " ".join(score(vv, 0, o, len(al(j_)), *c[0])[2]) if c else "no seam"
        for bk, cv, before in (("1nephi", (2, 17), " making known"),):
            r_ = sa_why(bk, cv, before)
            assert "speech frame" not in r_ and r_ != "no seam", f"calibration: SEAM_SPEECH_ADJ must open {bk} {cv} '{before.strip()}' ({r_})"
        for bk, cv, before in (("alma", (60, 12), " there are many who have fallen"), ("3nephi", (19, 36), " there are none of them"),
                               ("mosiah", (11, 20), " saying, Go forth"), ("mosiah", (12, 1), " saying--Abinadi")):
            # Alma 60:12: the corrected parse (the parse audit's staged fold) opens no seam before "there are many" - the
            # bar is asserted on the verse's frozen pre-fold tree (atu-method's ruling, 2026-12-05), the live verse logged
            with (calib_on_fixture(bk, cv) if (bk, cv) == ("alma", (60, 12)) else contextlib.nullcontext()):
                r_ = sa_why(bk, cv, before)
            # under SEAM_W115A (w115 (a)) a first-person performative frame with no change of mood is weighed under its
            # join-default, not barred (Alma 60:12, 3 Ne 19:36 'I say unto you, / there are')
            # under SEAM_W121 (w121 (b)) the content is weighed under the indirect-speech join-default instead
            want_ = ("join-default:" if (W115A or W121) and "saying" not in before else "speech frame")
            assert (want_ in r_ if "saying" not in before else not r_.startswith("S-")), \
                f"calibration: SEAM_SPEECH_ADJ must keep the speech-frame bar at {bk} {cv} ({r_})"
            if (bk, cv) == ("alma", (60, 12)):
                calib_shape_note(get, bk, cv, "are", "SEAM_SPEECH_ADJ's must-find")
    # SEAM_DO_AS (rebuilt, audited): must bar 1 Ne 2:3 "he did / as", Mormon 3:16 "I did / even as", Jacob 5:10 "did /
    # according to", 3 Ne 3:16 "to do / according to"; must not: 1 Ne 10:16 "were done / as" (passive), 1 Ne 16:6 "said
    # and done / as" (conjoined passive), 3 Ne 21:11 "be done / even as Moses said" (passive), 3 Ne 18:6 (fronted object),
    # 1 Ne 19:8 "he cometh, / according to" (no do)
    if DO_AS:
        def da_why(bk, cv, before):
            global CURRENT_VERSE
            lines_, sents_ = get(bk, cv)
            j_ = " ".join(lines_)
            vv = Verse([j_], sents_)
            o = len(al(j_[:j_.index(before)]))
            c = [(ty, s_, i_) for oo, ty, s_, i_ in vv.cands if oo == o]
            CURRENT_VERSE = None
            return " ".join(score(vv, 0, o, len(al(j_)), *c[0])[2]) if c else "no seam"
        for bk, cv, before in (("1nephi", (2, 3), " as the Lord commanded him"), ("mormon", (3, 16), " even as the Lord"),
                               ("jacob", (5, 10), " according to the word"), ("3nephi", (3, 16), " according to the words")):
            r_ = da_why(bk, cv, before)
            assert "completes it" in r_, f"calibration: SEAM_DO_AS must bar {bk} {cv} '{before.strip()}' ({r_})"
        for bk, cv, before in (("1nephi", (10, 16), " as my father dwelt"), ("1nephi", (16, 6), " as my father dwelt"),
                               ("3nephi", (21, 11), " even as Moses said"), ("3nephi", (18, 6), " even as I have done"),
                               ("1nephi", (19, 8), " according to the words of the angel")):
            r_ = da_why(bk, cv, before)
            assert "completes it" not in r_, f"calibration: SEAM_DO_AS must not bar {bk} {cv} '{before.strip()}' ({r_})"
    # SEAM_TITLE_NAME: 3 Ne 8:3 "the prophet / Samuel" is barred; 1 Ne 8:14 "your mother / Sariah" (w81's form) is not;
    # 1 Ne 18:13's contentful appositive "a great storm, / yea, a great and terrible tempest" is not
    if TITLE_NAME:
        def tn_why(bk, cv, before):
            globals()["CURRENT_VERSE"] = None          # the calibration probe writes no reach row
            lines_, sents_ = get(bk, cv)
            j_ = " ".join(lines_)
            vv = Verse([j_], sents_)
            o = len(al(j_[:j_.index(before)]))
            c = [(ty, s_, i_) for oo, ty, s_, i_ in vv.cands if oo == o]
            return " ".join(score(vv, 0, o, len(al(j_)), *c[0])[2]) if c else "no seam"
        assert tn_why("3nephi", (8, 3), " Samuel") in ("no seam",) or "restricts it" in tn_why("3nephi", (8, 3), " Samuel"), "calibration: SEAM_TITLE_NAME must bar (or open no seam at) 3 Ne 8:3 'the prophet / Samuel'"
        assert "restricts it" not in tn_why("1nephi", (8, 14), " Sariah"), "calibration: SEAM_TITLE_NAME must leave w81's 'your mother / Sariah'"
        assert "restricts it" not in tn_why("1nephi", (18, 13), " yea, a great and terrible tempest"), \
            "calibration: SEAM_TITLE_NAME must leave a contentful appositive"
        # the far edge: 3 Ne 8:3 opens no seam right after "Samuel" (atu-method's lens verdict)
        lines_, sents_ = get("3nephi", (8, 3))
        j_ = " ".join(lines_)
        vv_ = Verse([j_], sents_)
        o_ = len(al(j_[:j_.index("Samuel") + len("Samuel")]))
        assert not [ty for oo, ty, s_, i_ in vv_.cands if oo == o_ and "S-f" in ty], \
            "calibration: SEAM_TITLE_NAME - no far-edge S-f after 3 Ne 8:3's 'the prophet Samuel' (the S-c of the contentful 'the Lamanite' stays)"
    # SEAM_M119 R1-R5 (atu-method's verdict on M119 + M123, 2026-12-04), oral band: no line may OPEN on a must-not phrase,
    # and a line must open on each must phrase
    if M119:
        def m119_lines(bk, cv, band="oral"):
            global CURRENT_VERSE
            CURRENT_VERSE = sp.VERSE_TAG = f"{bk} {cv[0]}:{cv[1]}"
            try:
                return [ln.strip() for ln in simulate(*get(bk, cv), band)[0]]
            finally:
                CURRENT_VERSE = None
        MUST_NOT = [("jacob", (5, 37), "for it to preserve it", "R1"), ("mosiah", (13, 25), "for to keep", "R1"),
                    ("mosiah", (4, 22), "for withholding", "R1"), ("alma", (20, 29), "because of being bound", "R1"),
                    ("mosiah", (8, 13), "for that he ought not", "R1"),
                    ("alma", (31, 28), "O God, for we are", "R2"), ("alma", (33, 4), "O God, for thou hast", "R2"),
                    ("3nephi", (28, 7), "are ye, for", "R2"), ("alma", (8, 26), "because thou hast fed", "R3"),
                    ("alma", (41, 10), "because it has been spoken", "R3"), ("alma", (32, 39), "because the fruit thereof", "R3"),
                    ("alma", (32, 25), "believe that there are", "R4"), ("mosiah", (20, 21), "because we would not hearken", "R4"),
                    ("alma", (31, 38), "because he prayed in faith", "R4"), ("alma", (8, 29), "for thus saith the Lord", "R4"),
                    ("1nephi", (6, 4), "is that I may persuade", "R5"),
                    ("1nephi", (3, 25), "that he might obtain our property", "R5"), ("1nephi", (16, 17), "that we might again rest", "R5"),
                    ("2nephi", (27, 22), "that I may preserve the words", "R5"), ("jacob", (5, 4), "that perhaps it may shoot", "R5"), ("jacob", (5, 20), "that I may preserve it", "R5"),
                    ("mosiah", (2, 3), "that they might offer", "R5"), ("mosiah", (2, 41), "that thereby they may dwell", "R5"),
                    ("alma", (26, 25), "lest they overrun us", "R5"), ("alma", (30, 23), "that they may not lift", "R5"),
                    ("helaman", (2, 10), "that they might be executed", "R5"), ("3nephi", (12, 16), "that they may see", "R5")]
        MUST = [("1nephi", (1, 15), "for his soul did rejoice", "R1"), ("alma", (20, 29), "for behold they were naked", "R1"),
                ("1nephi", (7, 16), "that they might leave me", "R5"), ("ether", (5, 1), "in order that ye may translate", "R5"),
                ("mosiah", (25, 13), "and this because the kingdom", "R4")]
        def m119_why(bk, cv, ph):
            lines_, sents_ = get(bk, cv)
            j_ = " ".join(lines_)
            vv = Verse([j_], sents_)
            o_ = len(al(j_[:j_.index(ph)]))
            c_ = [(ty, s2, i2) for oo, ty, s2, i2 in vv.cands if oo == o_]
            return " ".join(score(vv, 0, o_, len(al(j_)), *c_[0])[2]) if c_ else "no seam"
        # the parse audit's staged fold (atu-method's ruling, 2026-12-05): Alma 41:10's R3 must-not is asserted on the live
        # verse (the corrected tree: the that-clause ccomp of "suppose", after the because-clause) AND on its frozen pre-fold
        # tree (the governor with no complement - the shape R3's interposed test was written on)
        for bk, cv, ph, r_ in MUST_NOT + [("alma", (41, 10), "because it has been spoken", "R3 fixture")]:
            if r_.startswith(("R1", "R3")) or ph.startswith("because"):
                # the m119 lift must not reach the seam: it is still a join-default (or no seam / barred)
                with (calib_on_fixture(bk, cv) if r_ == "R3 fixture" else contextlib.nullcontext()):
                    w_ = m119_why(bk, cv, ph)
                assert "join-default" in w_ or w_ == "no seam" or "[" in w_.split("rank")[0], \
                    f"calibration: SEAM_M119 {r_} - {bk} {cv}: the seam before '{ph}' must keep a21's join ({w_})"
            else:
                ls = m119_lines(bk, cv)
                # R5's must-nots mean "no purpose split while the join's line is 17 words or fewer" (m122): a layout change
                # elsewhere that lengthens the line past 17 releases the join as ruled (2 Ne 27:22 under SEAM_W84 part c)
                hits = [n_ for n_, x in enumerate(ls) if x.startswith(ph)]
                if r_ == "R5" and hits and hits[0] > 0:
                    jw_ = re.findall(r"[\w'-]+", ls[hits[0] - 1] + " " + ls[hits[0]])
                    if len(jw_) - frame_words(jw_) > W57D_PURPOSE_CEIL:
                        hits = []
                assert not hits, f"calibration: SEAM_M119 {r_} - {bk} {cv} must not open a line on '{ph}' ({ls})"
        for bk, cv, ph, r_ in MUST:          # oral: the band that takes these breaks (silent may keep the line whole)
            # Mosiah 25:13: the parse audit writes "and this because …" with UD orphan (this conj>numbered, the because-
            # clause an orphan of "this"), a shape only SEAM_ORPHAN_GAP reads (default off; not shipped with the fold -
            # atu-method 2026-12-05). R4 asserts on the frozen pre-fold tree; the live verse is a known gap (ledger
            # PARSE_FOLD_1NE_ENGINE_MISREADS class 1, orphan gapping), not a pass, held at its published lines.
            # SEAM_OUTER_ATU on: its 29-word line is past the bound, and outer_open reads the live orphan shape as FW-TEST-FWD's
            # closed elliptical clause (a gapped conjoin with a second remnant), so R4 is asserted on the LIVE verse; the
            # frozen tree's "this" conj>"Nephites" is a noun member, which the outer test (rightly, by that tree) never cuts
            # from its sister (OUTER_ATU_SPLIT_NOT_COMPLETE, 2-evidence/outer-atu-split-complete-2026-12-06.md)
            fx_ = (bk, cv) == ("mosiah", (25, 13)) and not OUTER_ATU
            with (calib_on_fixture(bk, cv) if fx_ else contextlib.nullcontext()):
                ls = m119_lines(bk, cv)
            assert any(x.startswith(ph) for x in ls), f"calibration: SEAM_M119 {r_} - {bk} {cv} must open a line on '{ph}' ({ls})"
            if fx_:
                calib_shape_note(get, bk, cv, "this", "SEAM_M119 R4's must-find")
        # the held verse is at A: Mosiah 16:2 oral is laid out as with M119 off
        globals()["M119"] = False
        try:
            a_ = m119_lines("mosiah", (16, 2)); a2_ = m119_lines("3nephi", (13, 34))
        finally:
            globals()["M119"] = True
        assert m119_lines("mosiah", (16, 2)) == a_ and m119_lines("3nephi", (13, 34)) == a2_, "calibration: SEAM_M119 - held verses (Mosiah 16:2, 3 Ne 13:34 oral) must be at A"
    # SEAM_HEAVY_PAIR (m127): 1 Ne 1:19 opens the seam before "and also the things which he read in the book" and m40 no
    # longer reaches it; a pair with a bare member stays barred (Jacob 6:9, 3 Ne 20:24); a series keeps m93's weight
    # (Mosiah 2:40, Alma 35:14, 60:3) and m105's bar before the verb stands ("…read in the book, / manifested")
    if HEAVY_PAIR:
        def hp_why(bk, cv, before):
            global CURRENT_VERSE
            lines_, sents_ = get(bk, cv)
            j_ = " ".join(lines_)
            vv = Verse([j_], sents_)
            o = len(al(j_[:j_.index(before)]))
            c = [(ty, s_, i_) for oo, ty, s_, i_ in vv.cands if oo == o]
            CURRENT_VERSE = None                    # calibration probes write no reach rows
            return " ".join(score(vv, 0, o, len(al(j_)), *c[0])[2]) if c else "no seam"
        r = hp_why("1nephi", (1, 19), " and also the things which he read")
        assert "m127" in r and "m40" not in r and "[grammar" not in r, f"calibration: SEAM_HEAVY_PAIR must open 1 Ne 1:19's pair ({r})"
        r = hp_why("1nephi", (1, 19), " manifested plainly")
        assert "m127" not in r and ("m105" in r or "m40" in r or "no seam" in r or "[grammar" in r), \
            f"calibration: SEAM_HEAVY_PAIR must leave the break before 1 Ne 1:19's verb barred ({r})"
        for bk, cv, before in (("jacob", (6, 9), " and the resurrection"), ("3nephi", (20, 24), " and those that follow"),
                               ("mosiah", (2, 40), " and also ye young men"), ("alma", (35, 14), " and also the two sons"),
                               ("alma", (60, 3), " and also my men"), ("mosiah", (15, 22), " or all those that have kept")):
            r = hp_why(bk, cv, before)
            assert "m127" not in r, f"calibration: SEAM_HEAVY_PAIR must not reach {bk} {cv} ({r})"
    # SEAM_LEMMA_FIX: 1 Ne 9:1 "as he dwelt / in a tent" is barred (dwell's required place phrase) once "dwele" is
    # repaired; a real-word lemma is kept ("beheld" stays "see"), and a correct lemma is untouched
    if LEMMA_FIX:
        lines_, sents_ = get("1nephi", (9, 1))
        j_ = " ".join(lines_)
        vv = Verse([j_], sents_)
        dw = [t for s_ in sents_ for t in s_ if (t.form or "").lower() == "dwelt"]
        assert dw and all((t.lemma or "").lower() == "dwell" for t in dw), "calibration: SEAM_LEMMA_FIX - 1 Ne 9:1 'dwelt' -> dwell"
        o = len(al(j_[:j_.index(" in a tent")]))
        c = [(ty, s_, i_) for oo, ty, s_, i_ in vv.cands if oo == o]
        assert not c or score(vv, 0, o, len(al(j_)), *c[0])[0] is None, "calibration: SEAM_LEMMA_FIX - 1 Ne 9:1 'dwelt / in a tent' must not open"
        from types import SimpleNamespace as _NS
        probe = [_NS(form="beheld", lemma="see", upos="VERB"), _NS(form="dwelt", lemma="dwell", upos="VERB")]
        repair_malformed_lemmas(probe)
        assert probe[0].lemma == "see" and probe[1].lemma == "dwell", "calibration: SEAM_LEMMA_FIX keeps real-word and correct lemmas"
    # SEAM_PREP_LIST (atu-method's calibration): must find "dwelt / in a tent" (1 Ne 9:1) and "dwelt / in captivity" (Ether
    # 7:7) as required phrases; must not: "fled / in much confusion" (Alma 52:28), "come out / in the fulness of his wrath"
    # (2 Ne 1:17), "came to pass / because of" (Alma 57:33). The lemma repair is applied (get() returns the raw parse)
    if PREP_LIST:
        def _req2(bk, cv, form):
            for s_ in get(bk, cv)[1]:
                repair_lemmas(s_)
                repair_malformed_lemmas(s_)
                by_, kids_, _ = sp._tree(s_)
                for k_, x in by_.items():
                    if (x.form or "").lower() == form:
                        r_ = required_pp(k_, by_, kids_)
                        return None if r_ is None else (by_[r_].form or "").lower()
            raise AssertionError(f"calibration: SEAM_PREP_LIST - no '{form}' in {bk} {cv}")
        for bk, cv, form, want in (("1nephi", (9, 1), "dwelt", "tent"), ("ether", (7, 7), "dwelt", "captivity")):
            r_ = _req2(bk, cv, form)
            assert r_ == want, f"calibration: SEAM_PREP_LIST must find {bk} {cv} '{form} / ... {want}' required ({r_})"
        for bk, cv, form in (("alma", (52, 28), "fled"), ("2nephi", (1, 17), "come"), ("alma", (57, 33), "came")):
            r_ = _req2(bk, cv, form)
            assert r_ is None, f"calibration: SEAM_PREP_LIST must not make a required phrase after {bk} {cv} '{form}' ({r_})"
    # SEAM_INV_COP: 1 Ne 2:1 "Blessed / art thou Lehi" is barred; 1 Ne 2:1's "and said unto him: / Blessed …" is not
    if INV_COP:
        lines_, sents_ = get("1nephi", (2, 1))
        j_ = " ".join(lines_)
        vv = Verse([j_], sents_)
        for before, barred in ((" art thou Lehi", True), (" Blessed art thou", False)):
            o = len(al(j_[:j_.index(before)]))
            c = [(ty, s_, i_) for oo, ty, s_, i_ in vv.cands if oo == o]
            why_ = " ".join(score(vv, 0, o, len(al(j_)), *c[0])[2]) if c else ""
            assert ("inverted copula" in why_) == barred, f"calibration: SEAM_INV_COP at 1 Ne 2:1 '{before}' ({why_})"
        # and the input's own cut joins: no line of 1 Ne 2:1 ends on "Blessed"
        globals()["CURRENT_VERSE"] = "1nephi 2:1"
        out = simulate(lines_, sents_, "oral")[0]
        assert not any(ln.rstrip().endswith("Blessed") for ln in out), f"calibration: SEAM_INV_COP - 1 Ne 2:1's input cut must join ({out})"
    if DO_AS or PREP_MANIFEST:
        def seam_r(bk, cv, before):
            lines_, sents_ = get(bk, cv)
            j_ = " ".join(lines_)
            vv = Verse([j_], sents_)
            o = len(al(j_[:j_.index(before)]))
            c = [(ty, s_, i_) for oo, ty, s_, i_ in vv.cands if oo == o]
            return score(vv, 0, o, len(al(j_)), *c[0]) if c else (None, 0, ["no seam"])
        if DO_AS:
            assert "as-clause that completes it" in " ".join(seam_r("1nephi", (2, 3), " as the Lord commanded him")[2]), \
                "calibration: SEAM_DO_AS must bar 1 Ne 2:3 'did / as'"
            assert "as-clause" not in " ".join(seam_r("1nephi", (2, 3), " wherefore he did")[2]), \
                "calibration: SEAM_DO_AS must leave 1 Ne 2:3 '/ wherefore he did'"
        if PREP_MANIFEST:
            r_ = seam_r("1nephi", (1, 19), " of the coming of a Messiah")
            assert r_[0] is None, f"calibration: SEAM_PREP_MANIFEST - 1 Ne 1:19 '/ of the coming' must offer no open seam ({r_})"
    # SEAM_STAN_OV: Alma 12:15 comes out exactly as Stan's override (the input lines); Alma 32:28, a non-Stan (gold)
    # override, is still laid out by the engine
    if STAN_OV:
        assert "alma 12:15" in STAN_OV_VERSES and "alma 32:28" not in STAN_OV_VERSES, "calibration: SEAM_STAN_OV list"
        for bk, cv, protected in (("alma", (12, 15), True), ("alma", (32, 28), False)):
            globals()["CURRENT_VERSE"] = f"{bk} {cv[0]}:{cv[1]}"
            lines_, sents_ = get(bk, cv)
            out = simulate(lines_, sents_, "oral")[0]
            assert (out == list(lines_)) == protected, f"calibration: SEAM_STAN_OV - {bk} {cv} protected={protected} ({out[:2]})"
    # SEAM_PAIR_SCORE (Stan on 1 Ne 1:8, "too short"): no line opens on "and praising their God"; Stan's Mosiah 18:2
    # "/ and the redemption" still splits (its members pass the pair's bound)
    if PAIR_SCORE and PAIR_N:
        globals()["CURRENT_VERSE"] = "1nephi 1:8"
        out = simulate(*get("1nephi", (1, 8)), "oral")[0]
        assert not any(ln.startswith("and praising their God") for ln in out), f"calibration: SEAM_PAIR_SCORE - 1 Ne 1:8 ({out[-2:]})"
        globals()["CURRENT_VERSE"] = "mosiah 18:2"
        out = simulate(*get("mosiah", (18, 2)), "oral")[0]
        assert any(ln.startswith("and the redemption") for ln in out), f"calibration: SEAM_PAIR_SCORE - Mosiah 18:2 must keep '/ and the redemption' ({out})"
        # must not join (atu-method's over-merge lens on 5998b34): each verse's breaks under the weight are the same
        # as without it, or only fewer at a guarded pair - checked as: no break removed in these verses
        global PAIR_SCORE_LIVE
        for bk, cv in (("mosiah", (22, 3)), ("3nephi", (9, 15)), ("alma", (58, 5)), ("mosiah", (4, 22)), ("mormon", (1, 15))):
            globals()["CURRENT_VERSE"] = f"{bk} {cv[0]}:{cv[1]}"
            PAIR_SCORE_LIVE = False
            try:
                off_ = simulate.__wrapped__(*get(bk, cv), "oral")[0] if hasattr(simulate, "__wrapped__") else _simulate_inner(*get(bk, cv), "oral")[0]
            finally:
                PAIR_SCORE_LIVE = True
            on_ = simulate(*get(bk, cv), "oral")[0]
            assert len(on_) >= len(off_), f"calibration: SEAM_PAIR_SCORE must not join {bk} {cv} ({on_})"
    # SEAM_CONJ_CLAUSE (Stan on 1 Ne 1:6): "/ and because of the things which he saw and heard he did quake" starts a
    # line (a conjunct with its own subject); with SHARED_OBJ, "and he saw and heard much;" stays whole. The list
    # weights still hold a member with no subject: Stan's Mosiah 18:9 series line (asserted on every run) is the non-case
    if CONJ_CLAUSE:
        globals()["CURRENT_VERSE"] = "1nephi 1:6"
        for band in BANDS:
            out = simulate(*get("1nephi", (1, 6)), band)[0]
            assert any(ln.startswith("and because of the things which he saw") for ln in out), \
                f"calibration: SEAM_CONJ_CLAUSE must start a line at 1 Ne 1:6 '/ and because of the things' ({band}: {out})"
            if SHARED_OBJ:
                assert "and he saw and heard much;" in [ln.strip() for ln in out], \
                    f"calibration: SEAM_CONJ_CLAUSE + SHARED_OBJ - 1 Ne 1:6 'and he saw and heard much;' ({band}: {out})"
        # the narrowed rule (atu-method 2026-12-04): must-finds typed S-a; must-nots typed non-S-a (F2 removed; Alma 11:39's
        # second nsubj); 2 Ne 15:20's gapped conjoin keeps its licence (S-b, m37 (a), l.301) and is not taken; Hel 13:23
        # is a watch while it waits on a61
        def cc_types(bk, cv, ph):
            globals()["CURRENT_VERSE"] = None
            l_, s_ = get(bk, cv)
            j_ = " ".join(l_)
            vv_ = Verse([j_], s_)
            o_ = len(al(j_[:j_.index(ph)]))
            return set().union(*[ty for oo, ty, s2_, i2_ in vv_.cands if oo == o_]) if any(oo == o_ for oo, *_ in vv_.cands) else set()
        for bk, cv, ph in (("2nephi", (9, 41), " for the Lord God is his name"), ("mormon", (5, 15), " and this because"),
                           ("alma", (59, 12), " and this because")):
            assert "S-a" in cc_types(bk, cv, ph), f"calibration: SEAM_CONJ_CLAUSE must type {bk} {cv} '{ph.strip()}' S-a"
        # a must-not is CONJ_CLAUSE's own S-a: typed S-a with the switch on and not with it off (seam_probe reads the switch
        # at call time). Jacob 4:13 "and of things / as they really will be" is not one: its S-a is the base far edge of
        # "as they really are" - an SA_DEFAULT revert, reported with that switch
        def cc_own_sa(bk, cv, ph):
            on_ = cc_types(bk, cv, ph)
            os.environ["SEAM_CONJ_CLAUSE"] = "0"
            try:
                off_ = cc_types(bk, cv, ph)
            finally:
                os.environ["SEAM_CONJ_CLAUSE"] = "1"
            return "S-a" in on_ and "S-a" not in off_
        for bk, cv, ph in (("alma", (30, 29), " and the chief judge who was governor"), ("alma", (11, 39), " and all things which in them are"),
                           ("2nephi", (15, 20), " and sweet for bitter"), ("3nephi", (25, 6), " and the heart of the children")):
            assert not cc_own_sa(bk, cv, ph), f"calibration: SEAM_CONJ_CLAUSE must not type {bk} {cv} '{ph.strip()}' S-a"
        # must-pass (atu-method's ruling 2026-12-04, ledger CLAUSE_SEAM_TYPED_AS_MEMBER): 3 Ne 30:2's coordinated
        # imperatives have no overt subject ("all ye Gentiles" is the address), so they are no clause conjuncts - the
        # member rules keep them (Scheppers p.29)
        for ph in (" and repent of your evil", " and come unto me", " and be baptized in my name", " and be filled with"):
            assert not cc_own_sa("3nephi", (30, 2), ph), \
                f"calibration: SEAM_CONJ_CLAUSE must not type 3nephi 30:2 '{ph.strip()}' S-a (an imperative without its own subject)"
        # must-find (Stan 2026-12-05, ledger CLAUSE_SEAM_TYPED_AS_MEMBER note; 4ab0524): Mosiah 2:24's question is parsed
        # conj > "indebted" with its own subject ("have ye"), so w83 types its seam S-a whatever its label (S-b with the
        # switch off) and it takes its own line after "and are, and will be, forever and ever;"
        # the parse audit's second pass (atu-method 4bf7760, PARSE_ASYNDETIC_CLAUSE_CONJ) made 'have' parataxis, so on the
        # live tree the seam is S-a with the switch off too: the switch's own S-a is asserted on the verse's frozen
        # conj-shaped tree (calibration-fixtures.json, from 2d95582's cache, overlay off); the layout below holds live
        with calib_on_fixture("mosiah", (2, 24)):
            assert cc_own_sa("mosiah", (2, 24), " therefore, of what have ye"), \
                "calibration: SEAM_CONJ_CLAUSE must type mosiah 2:24 'therefore, of what have ye to boast?' S-a (S-b with it off; frozen fixture)"
        calib_shape_note(get, "mosiah", (2, 24), "have", "SEAM_CONJ_CLAUSE's Mosiah 2:24 must-find")
        globals()["CURRENT_VERSE"] = "mosiah 2:24"
        for band in BANDS:
            out_ = [x.strip() for x in simulate(*get("mosiah", (2, 24)), band)[0]]
            k_ = [n for n, x in enumerate(out_) if x == "and are, and will be, forever and ever;"]
            assert k_ and k_[0] + 1 < len(out_) and out_[k_[0] + 1] == "therefore, of what have ye to boast?", \
                f"calibration: SEAM_CONJ_CLAUSE - Mosiah 2:24 '/ therefore, of what have ye to boast?' on its own line ({band}: {out_})"
        globals()["CURRENT_VERSE"] = None
        # (CONJ_CLAUSE's old 2 Ne 15:20 must-not, "and sweet for bitter ... S-b, licensed, not taken", is retired: atu-method
        # 05add78 retracted that lens verdict - FW-WT-PAIR "never acts at a clause seam (S-a), a gapped conjoin included" - and
        # 2 Ne 15:20's three gapped conjoins are now SEAM_ORPHAN_GAP's must-finds, below the switch's own block)
        print(f"watch (pending a61): SEAM_CONJ_CLAUSE Hel 13:23 'and this because' typed {sorted(cc_types('helaman', (13, 23), ' and this because'))}",
              file=sys.stderr)

        def cc_lines(bk, cv, band):
            globals()["CURRENT_VERSE"] = f"{bk} {cv[0]}:{cv[1]}"
            try:
                return [x.strip() for x in simulate(*get(bk, cv), band)[0]]
            finally:
                globals()["CURRENT_VERSE"] = None
        # class (a) (atu-method's gate 2026-12-05, wf_cfd3c74b-1aa / wf_95467e5d-816, ledger CONJ_CLAUSE_SUBJECTLESS_BREAK):
        # must-finds - the switch breaks before no conjunct without a subject of its own. 1 Ne 17:52: the clause conjunct's
        # leaving turned the series into a pair and took w48's hold - FW-WT-PAIR holds it (_cc_pair_holds); Ether 7:4: it
        # took the hold from the pool ("went over" itself cannot stand); Alma 34:13: "or it is expedient there should be"
        # shares "a stop" with "then shall there be" (seam_probe.shares_later_argument)
        for bk, cv, ph in (("1nephi", (17, 52), "and could not contend against me"), ("ether", (7, 4), "and went over"),
                           ("alma", (34, 13), "or it is expedient there should be")):
            for band in BANDS:
                out_ = cc_lines(bk, cv, band)
                assert not any(x.startswith(ph) for x in out_), \
                    f"calibration: SEAM_CONJ_CLAUSE class (a) - {bk} {cv[0]}:{cv[1]} must not break before '{ph}' ({band}: {out_})"
        # Mormon 5:24 (the gate's fifth): "Therefore, repent ye, / and humble yourselves …" is no hold lifted - the seam
        # scores alike with the switch off; the switch's own S-a at "/ lest a remnant" takes the first split, and the
        # 17-word rest is split at the pair. FW-WT-PAIR's in-scoring weight (SEAM_PAIR_SCORE, owed: PAIR_SCORE_1NE_1_8)
        # holds it; the post-layout pair join cannot (the moved line carries the lest-clause). A watch until that ships
        m524_ = cc_lines("mormon", (5, 24), "oral")
        print(f"watch (SEAM_PAIR_SCORE owed): SEAM_CONJ_CLAUSE Mormon 5:24 oral breaks before 'and humble': "
              f"{any(x.startswith('and humble yourselves') for x in m524_)}", file=sys.stderr)
        # Mormon 5:15: the pair left is "this people shall be scattered" / "shall become a dark, … the Lamanites", whose
        # second member is far past FW-WT-PAIR's bound, so the canon licenses "/ and shall become" (the published text
        # breaks there too); the gate's bad line "and shall become a dark, a filthy," comes from the "a filthy, / and a
        # loathsome people" cut, which the default build makes as well. A watch, for atu-method's ruling
        m515_ = cc_lines("mormon", (5, 15), "oral")
        print(f"watch (atu-method): SEAM_CONJ_CLAUSE Mormon 5:15 oral line 'and shall become a dark, a filthy,': "
              f"{'and shall become a dark, a filthy,' in m515_}", file=sys.stderr)
        # w140 (a) (framework FW-SEAM-SA, atu-method 54260da): a complement conjunct is no clause conjunct - joined as
        # with the switch off (1 Ne 3:25)
        for bk, cv, ph in (("1nephi", (3, 25), "saw our property, and that it was exceedingly great"),):
            for band in BANDS:
                out_ = cc_lines(bk, cv, band)
                assert any(ph in x for x in out_), \
                    f"calibration: SEAM_CONJ_CLAUSE w140 (a) - {bk} {cv[0]}:{cv[1]} keeps '{ph}' on one line ({band}: {out_})"
        # 1 Ne 4:28 does NOT join (w144 (a), Stan 2026-12-06 "All are approved", atu-nlp-wiki cb837f4; the earlier must-not
        # keeping "supposed it was Laban, and that he had slain me" on one line is reversed): a member m107 splits still
        # counts whole at the higher pair, so the second member, "that he had slain me and had sought to take away their
        # lives also", is 13 words, FW-WT-PAIR does not hold it, and the break before "and that" is licensed (Skousen breaks
        # there). Asserted on the pair rule; whether the layout takes the licensed break is the scoring's (a watch)
        for s_ in get("1nephi", (4, 28))[1]:
            by_, kids_, span_ = sp._tree(s_)
            sl_ = next((k for k in by_ if (by_[k].form or "") == "slain"), None)
            if sl_ is None:
                continue
            lb_ = int(by_[sl_].head)
            i_ = min(c for c in kids_[sl_] if (by_[c].deprel or "") == "cc")
            n_ = _w144_whole_words(sl_, by_, kids_)
            assert (by_[lb_].form, n_) == ("Laban", 13) and not _cc_pair_holds(lb_, sl_, by_, kids_, whole=True) \
                and pair_site(by_, kids_, span_, i_) is None, \
                f"calibration: 1 Ne 4:28 must not join - second member counted whole ({by_[lb_].form}, {n_} words)"
            break
        else:
            raise AssertionError("calibration: 1 Ne 4:28 - 'slain' not found")
        print(f"watch (scoring): 1 Ne 4:28 oral keeps 'supposed it was Laban, and that he had slain me' on one line (licensed "
              f"break not taken on size): {any('supposed it was Laban, and that he had slain me' in x for x in cc_lines('1nephi', (4, 28), 'oral'))}",
              file=sys.stderr)
        # must-nots: the gate's cleared lines stay as the switch-on build had them (1 Ne 1:6 and Mosiah 2:24 above)
        for bk, cv, bands_, ln in (
                ("omni", (1, 26), ("oral",), "and offer your whole souls as an offering unto him,"),
                ("omni", (1, 26), ("oral",), "and continue in fasting and praying,"),
                ("1nephi", (4, 2), BANDS, "and our fathers came through, out of captivity, on dry ground,"),
                ("1nephi", (15, 20), BANDS, "neither should they be scattered again."),
                ("mosiah", (25, 13), BANDS, "And now all the people of Zarahemla were numbered with the Nephites,"),
                ("alma", (30, 9), ("oral",), "or rather, if he believed in God"),
                ("3nephi", (14, 25), ("oral",), "and the winds blew, and beat upon that house;"),
                ("3nephi", (14, 25), ("silent",), "and the floods came, and the winds blew, and beat upon that house;")):
            for band in bands_:
                out_ = cc_lines(bk, cv, band)
                assert ln in out_, f"calibration: SEAM_CONJ_CLAUSE must-not - {bk} {cv[0]}:{cv[1]} keeps '{ln}' ({band}: {out_})"
    # SEAM_G2 / G3 / G4 / G6: each guard's known case and its known non-case
    if G2 or G3 or G4 or G6:
        def g_why(bk, cv, before):
            lines, sents = get(bk, cv)
            j_ = " ".join(lines)
            globals()["CURRENT_VERSE"] = f"{bk} {cv[0]}:{cv[1]}"
            vv = Verse([j_], sents)
            o = len(al(j_[:j_.index(before)]))
            c = [(ty, s_, i_) for oo, ty, s_, i_ in vv.cands if oo == o]
            assert c, f"calibration: SEAM_G - no seam at {bk} {cv} before '{before}'"
            return c[0], " ".join(score(vv, 0, o, len(al(j_)), *c[0])[2])
        if G2:
            assert "G2" in g_why("helaman", (16, 20), " which we know not")[1], "calibration: G2 must bar Hel 16:20 '/ which we know not'"
            assert "G2" not in g_why("mosiah", (18, 1), " who had fled")[1], "calibration: G2 must leave Mosiah 18:1 'Alma, / who' (a name)"
        if G3:
            assert "G3" in g_why("helaman", (9, 12), " whether he was dead")[1], "calibration: G3 must bar Hel 9:12 '/ whether'"
            assert "G3" in g_why("3nephi", (27, 21), " shall ye also do")[1], "calibration: G3 must bar 3 Ne 27:21's fronted object"
            assert "G3" not in g_why("1nephi", (2, 3), " wherefore he did")[1], "calibration: G3 must leave 1 Ne 2:3 '/ wherefore'"
        if G4:
            assert "G4" in g_why("alma", (51, 4), " were angry with him")[1], "calibration: G4 must bar Alma 51:4 '/ were angry'"
            r_ = g_why("1nephi", (5, 6), " comfort my mother")[1]
            assert "G4" in r_ or "m117" in r_, f"calibration: G4 must bar 1 Ne 5:6 'did my father, Lehi, / comfort' ({r_})"
            assert "G4" not in g_why("mosiah", (18, 1), " repented of his sins")[1], \
                "calibration: G4 must leave Mosiah 18:1's resumption '…king Noah, / repented'"
        if G6:
            # the parse audit's staged fold opens no seam before "were" in the live Mosiah 24:10 (atu-method's ruling,
            # 2026-12-05): the bar asserts on the verse's frozen pre-fold tree, the live verse logged with its new shape
            with calib_on_fixture("mosiah", (24, 10)):
                assert "G6" in g_why("mosiah", (24, 10), " were their afflictions")[1], "calibration: G6 must bar Mosiah 24:10 'so great / were' (frozen fixture)"
            calib_shape_note(get, "mosiah", (24, 10), "were", "G6's must-find")
            (ty_, s_, i_), _r = g_why("mosiah", (18, 14), " rejoicing")
            assert _g6_not_sa(s_, i_), "calibration: G6 - Mosiah 18:14 '/ rejoicing' is no clause seam for the S-a default"
            (ty_, s_, i_), _r = g_why("1nephi", (2, 3), " wherefore he did")
            assert not _g6_not_sa(s_, i_), "calibration: G6 - 1 Ne 2:3 '/ wherefore he did' is a clause seam"
            # (a) fixed: a clause frame keeps S-a ("being grieved … / I cried", 1 Ne 2:18); a phrase frame is S-d, taken on
            # size ("after many days / there were", Mosiah 18:7; l.103)
            (ty_, s_, i_), _r = g_why("1nephi", (2, 18), " I cried unto the Lord")
            assert not _g6_not_sa(s_, i_), "calibration: G6 - 1 Ne 2:18 '/ I cried' after a clause frame keeps S-a's default"
            if G7:                          # the seam exists inside "it came to pass" only with G7's 5(a)
                (ty_, s_, i_), _r = g_why("alma", (1, 2), " there was a man brought")
                assert _g6_not_sa(s_, i_), "calibration: G6 - Alma 1:2 'in the first year … / there was' is a phrase frame (S-d)"
    # SEAM_WO_CLAUSE: 2 Ne 25:14 "…destroyed again; / for wo unto them that fight against God" - a verbless reason clause
    # (M119's site) is typed S-a and splits in both bands (atu-method's ruling 2026-12-04)
    if WO_CLAUSE:
        globals()["CURRENT_VERSE"] = "2nephi 25:14"
        for band in BANDS:
            out_ = [x.strip() for x in simulate(*get("2nephi", (25, 14)), band)[0]]
            assert any(x.startswith("for wo unto them") for x in out_), f"calibration: SEAM_WO_CLAUSE must split 2 Ne 25:14 ({band}: {out_})"
            assert not any(x.startswith("that fight against God") for x in out_), \
                f"calibration: SEAM_WO_CLAUSE must keep 'them that fight' whole at 2 Ne 25:14 ({band}: {out_})"
        globals()["CURRENT_VERSE"] = None
    # SEAM_G7: 2 Ne 4:12's "… which was in him, / he waxed old" is not a complement cut (the a73 frame's "pass" governs
    # nothing); 1 Ne 1:8 "he thought / he saw God" still is
    if G7:
        def comp_why(bk, cv, before):
            lines, sents = get(bk, cv)
            j_ = " ".join(lines)
            vv = Verse([j_], sents)
            o = len(al(j_[:j_.index(before)]))
            c = [(ty, s_, i_) for oo, ty, s_, i_ in vv.cands if oo == o]
            assert c, f"calibration: SEAM_G7 - no seam at {bk} {cv} before '{before}'"
            return " ".join(score(vv, 0, o, len(al(j_)), *c[0])[2])
        assert "complement is cut" not in comp_why("2nephi", (4, 12), " he waxed old"), \
            "calibration: SEAM_G7 - 2 Ne 4:12 '/ he waxed old' must not be a complement cut"
        assert "complement is cut" not in comp_why("ether", (13, 18), " there were"), \
            "calibration: SEAM_G7 - Ether 13:18 '/ there were' must not be a complement cut"
        j15 = " ".join(get("ether", (13, 15))[0])
        o15 = len(al(j15[:j15.index(" began to be a great war")]))
        v15 = Verse([j15], get("ether", (13, 15))[1])
        assert not any(oo == o15 for oo, *_ in v15.cands) or "complement is cut" in comp_why("ether", (13, 15), " began to be a great war"), \
            "calibration: SEAM_G7 - Ether 13:15 'the people there / began' (a right-edge bare adverb) must stay barred"
        # the six batch-5 sites (atu-method's ruling 2026-12-04) are must-nots: the narrow G7 moves none of them
        for bk, cv in (("helaman", (13, 2)), ("mosiah", (26, 25)), ("ether", (15, 29)), ("alma", (59, 1)),
                       ("mosiah", (4, 1)), ("1nephi", (18, 25))):
            globals()["CURRENT_VERSE"] = f"{bk} {cv[0]}:{cv[1]}"
            for band in BANDS:
                try:
                    globals()["G7"] = False
                    off_ = simulate(*get(bk, cv), band)[0]
                finally:
                    globals()["G7"] = True
                on_ = simulate(*get(bk, cv), band)[0]
                assert on_ == off_, f"calibration: SEAM_G7 must not move {bk} {cv} ({band}: {off_} -> {on_})"
        globals()["CURRENT_VERSE"] = None
        assert "complement is cut" in comp_why("1nephi", (1, 8), " he saw God sitting"), \
            "calibration: SEAM_G7 - 1 Ne 1:8 'he thought / he saw God' (a content clause) must stay barred"
    # SEAM_W79 (atu-nlp-wiki w79): each part's known case and its known non-case
    if any(_w79(p) for p in ("conj", "floor", "tail", "appos")):
        def score_at(bk, cv, start, end, before):
            lines, sents = get(bk, cv)
            j_ = " ".join(lines)
            vv = Verse([j_], sents)
            a_ = len(al(j_[:j_.index(start)]))
            b_ = len(al(j_[:j_.index(end) + len(end)]))
            o = len(al(j_[:j_.index(before)]))
            c = [(ty, s_, i_) for oo, ty, s_, i_ in vv.cands if oo == o]
            assert c, f"calibration: SEAM_W79 - no seam at {bk} {cv} before '{before}'"
            return " ".join(score(vv, a_, o, b_, *c[0])[2])
        if _w79("conj"):
            assert "lone conjunct" in score_at("2nephi", (4, 3), "Wherefore, after", "said unto them:", " after my father"), \
                "calibration: w79 conj must join 2 Ne 4:3 'Wherefore, /'"
        if _w79("conj"):
            assert "lone conjunct" not in score_at("1nephi", (2, 3), "And it came to pass", "commanded him.", " wherefore he did"), \
                "calibration: w79 conj must leave 1 Ne 2:3 '/ wherefore he did' alone"
        if _w79("floor") and MIN_WEIGHT:
            assert "a side under 3 words" in score_at("jacob", (4, 11), "and ye may obtain", "having faith,", " having faith"), \
                "calibration: w79 floor must bar Jacob 4:11's two-word clause side '/ having faith'"
            assert score_at("jacob", (2, 5), "Creator of heaven", "and earth", " and earth") != "a side under 3 words", \
                "calibration: w79 floor is no bar at Jacob 2:5's member side '/ and earth' (not S-a)"
        if _w79("tail") and MIN_WEIGHT:
            # the parse makes "to battle" a bare infinitive clause (advcl), so with the floor part on the floor bars it first
            r_ = score_at("mosiah", (9, 16), "and with arrows", "to battle", " to battle")
            assert "bare two-word tail" in r_ or (_w79("floor") and "a side under 3 words" in r_), \
                f"calibration: w79 tail must offer no seam at Mosiah 9:16 '/ to battle' ({r_})"
            assert "bare two-word tail" not in score_at("jacob", (4, 11), "and ye may obtain", "having faith,", " having faith"), \
                "calibration: w79 tail: Jacob 4:11 '/ having faith' has a word of its own"
        if _w79("appos"):
            def s_c_at(bk, cv, before):
                lines, sents = get(bk, cv)
                j_ = " ".join(lines)
                vv = Verse([j_], sents)
                o = len(al(j_[:j_.index(before)]))
                return any("S-c" in ty for oo, ty, s_, i_ in vv.cands if oo == o)
            assert not s_c_at("mosiah", (2, 30), " Mosiah is a king"), "calibration: w79 appos - Mosiah 2:30 'my son / Mosiah' opens no S-c"
            assert s_c_at("1nephi", (18, 13), " yea, a great and terrible tempest"), \
                "calibration: w79 appos - 1 Ne 18:13's contentful appositive keeps its S-c"
            # w81: a possessor + father / mother + a personal name keeps its S-c; "their mother Gentiles" is no name
            assert s_c_at("1nephi", (8, 14), " Sariah"), "calibration: w81 - 1 Ne 8:14 'your mother / Sariah' keeps S-c"
            assert s_c_at("alma", (4, 4), " Alma."), "calibration: w81 - Alma 4:4 'his father / Alma' keeps S-c"
            assert not s_c_at("1nephi", (13, 17), " Gentiles"), "calibration: w81 - 1 Ne 13:17 'their mother / Gentiles' is excluded"
    # SEAM_COMPOUND_SUB (l.59): Alma 36:30 "that inasmuch / as ye shall keep" is barred; 1 Ne 8:25 "they did cast their
    # eyes about / as if they were ashamed" (a plain adverb before an as-clause) is not
    if COMPOUND_SUB:
        def why_before(bk, cv, before):
            lines, sents = get(bk, cv)
            j_ = " ".join(lines)
            vv = Verse([j_], sents)
            o = len(al(j_[:j_.index(before)]))
            c = [(ty, s_, i_) for oo, ty, s_, i_ in vv.cands if oo == o]
            assert c, f"calibration: SEAM_COMPOUND_SUB - no seam at {bk} {cv} before '{before}'"
            return " ".join(score(vv, 0, o, len(al(j_)), *c[0])[2])
        # the parse audit's staged fold writes "inasmuch as" a fixed mark (the audit's convention), so the live Alma 36:30
        # opens no seam inside it at all: the bar asserts on the verse's frozen pre-fold tree (atu-method's ruling,
        # 2026-12-05), the live verse logged with its new shape (and its no-line-ends-on-"inasmuch" check below stays live)
        with calib_on_fixture("alma", (36, 30)):
            assert "compound subordinator" in why_before("alma", (36, 30), " as ye shall keep"), \
                "calibration: SEAM_COMPOUND_SUB must bar Alma 36:30 'inasmuch / as' (frozen fixture)"
        calib_shape_note(get, "alma", (36, 30), "as", "SEAM_COMPOUND_SUB's must-find")
        assert "compound subordinator" not in why_before("1nephi", (8, 25), " as if they were ashamed"), \
            "calibration: SEAM_COMPOUND_SUB must not bar 1 Ne 8:25 'about / as if'"
        # the repair: the seam moves before the first half (atu-method on the COMPOUND_SUB audit). In the silent band
        # Alma 22:23's 15-word line gives a bare S-a 3 + 1 < 5: only the S-a default (l.80) takes it there
        for band in BANDS:
            globals()["CURRENT_VERSE"] = "alma 22:23"
            out = simulate(*get("alma", (22, 23)), band)[0]
            assert any(ln.startswith("insomuch that his whole household") for ln in out) or (band == "silent" and not SA_ON("over")), \
                f"calibration: SEAM_COMPOUND_SUB must split Alma 22:23 '/ insomuch that his whole household' ({band}: {out})"
            globals()["CURRENT_VERSE"] = "1nephi 2:20"
            out = simulate(*get("1nephi", (2, 20)), band)[0]
            # SEAM_FRAME_JOIN: w101 (a) joins the fronted inasmuch-clause to its main clause - its own anchor (FW-SEAM-SA's
            # example note: "inasmuch as ye shall keep my commandments, / ye shall prosper" is typed S-a and joined by
            # default); COMPOUND_SUB's must-not is then that "inasmuch / as" is never cut, asserted on the joined line
            assert (any(ln.startswith("ye shall prosper") for ln in out) if not FRAME_JOIN else
                    any("inasmuch as ye shall keep my commandments, ye shall prosper" in ln for ln in out)), \
                f"calibration: SEAM_COMPOUND_SUB - 1 Ne 2:20 keeps its break before 'ye shall prosper' ({band}: {out})"
            globals()["CURRENT_VERSE"] = "alma 36:30"
            out = simulate(*get("alma", (36, 30)), band)[0]
            assert not any(ln.rstrip(",;").endswith("inasmuch") for ln in out), \
                f"calibration: SEAM_COMPOUND_SUB - no Alma 36:30 line ends on 'inasmuch' ({band}: {out})"
        # rob X of Y (PREP_VERBS): at Alma 54:17 "did rob them / of their right" the required complement opens no S-h
        # (the list's first job, §2 step 2 (a)), and any other seam there is barred
        lines, sents = get("alma", (54, 17))
        j_ = " ".join(lines)
        vv = Verse([j_], sents)
        o = len(al(j_[:j_.index(" of their right to the government")]))
        c = [(ty, s_, i_) for oo, ty, s_, i_ in vv.cands if oo == o]
        assert not c or score(vv, 0, o, len(al(j_)), *c[0])[0] is None, \
            f"calibration: SEAM_COMPOUND_SUB - Alma 54:17 'rob them / of their right' must offer no open seam ({c})"
        assert "rob" in PREP_VERBS, "calibration: SEAM_COMPOUND_SUB - rob must be in PREP_VERBS"
    # SEAM_L39 (framework l.39): 1 Ne 7:12 "all things / according to his will" opens no S-h (a possessive is no
    # dependent); Mosiah 18:28 "of their own free will and good desires towards God" still does (towards God, w55)
    if L39:
        def sh_opens(bk, cv, before):
            lines, sents = get(bk, cv)
            j_ = " ".join(lines)
            vv = Verse([j_], sents)
            o = len(al(j_[:j_.index(before)]))
            return any("S-h" in ty for oo, ty, s_, i_ in vv.cands if oo == o)
        assert not sh_opens("1nephi", (7, 12), " according to his will"), "calibration: SEAM_L39 - 1 Ne 7:12 must open no S-h"
        assert sh_opens("mosiah", (18, 28), " of their own free will"), "calibration: SEAM_L39 - Mosiah 18:28 must still open S-h"
    # SEAM_BAR_SENT: the comparison bar reads its degree word from the sentence start, and only a degree word counts
    if BAR_SENT:
        def comp_bar(bk, cv, start, end, before):
            lines, sents = get(bk, cv)
            j_ = " ".join(lines)
            vv = Verse([j_], sents)
            a_, b_ = len(al(j_[:j_.index(start)])), len(al(j_[:j_.index(end) + len(end)]))
            o = len(al(j_[:j_.index(before)]))
            c = [(ty, s_, i_) for oo, ty, s_, i_ in vv.cands if oo == o]
            assert c, f"calibration: SEAM_BAR_SENT - no seam at {bk} {cv} before '{before}'"
            return any("comparison is cut" in w for w in score(vv, a_, o, b_, *c[0])[2])
        # must bar, and from a sub-line that starts past the degree word: Alma 37:44 "as easy … / as it was"
        assert comp_bar("alma", (37, 44), "a straight course to eternal bliss", "the promised land.", " as it was for our fathers"), \
            "calibration: SEAM_BAR_SENT must bar Alma 37:44 'as easy … / as it was' from the sub-line"
        # must not: Mosiah 27:11 "he descended / as it were" - the sentence's earlier as ("as I said unto you") is no degree
        # word. (Jacob 4:13's "of things / as they really will be" has no degree head either: not this bar's - Open-Work)
        assert not comp_bar("mosiah", (27, 11), "and he descended", "in a cloud;", " as it were in a cloud"), \
            "calibration: SEAM_BAR_SENT must not bar Mosiah 27:11 'descended / as it were'"
        assert not comp_bar("1nephi", (1, 5), "Wherefore it came to pass", "in behalf of his people.", " as he went forth"), \
            "calibration: SEAM_BAR_SENT must not bar 1 Ne 1:5 'Lehi, / as he went forth'"
    # SEAM_BARE_PRON, m105 + m117: Mosiah 18:1 "that Alma, / who had fled" is barred (m105) and its resumption "…king
    # Noah, / repented" stays licensed; 1 Ne 16:23 "that I, Nephi, / did make" is barred (m117: a bare name)
    if BARE_PRON:
        def seam_why(bk, cv, before):
            lines, sents = get(bk, cv)
            j_ = " ".join(lines)
            vv = Verse([j_], sents)
            o = len(al(j_[:j_.index(before)]))
            c = [(ty, s_, i_) for oo, ty, s_, i_ in vv.cands if oo == o]
            return score(vv, 0, o, len(al(j_)), *c[0]) if c else (None, 0, ["no seam"])
        r = seam_why("mosiah", (18, 1), " who had fled")
        assert r[0] is None and any("m105" in w for w in r[2]), f"calibration: m105 must bar Mosiah 18:1 'Alma, / who' ({r})"
        r = seam_why("mosiah", (18, 1), " repented of his sins")
        assert r[0] is not None, f"calibration: m105 must leave Mosiah 18:1's resumption '/ repented' licensed ({r})"
        r = seam_why("1nephi", (16, 23), " did make out of wood")
        assert r[0] is None, f"calibration: m117 must bar 1 Ne 16:23 'I, Nephi, / did make' ({r})"
    # SEAM_SA_DEFAULT: the Open-Work engine-gap cases split by default (framework l.80) - Mosiah 12:8 "except they
    # repent / I will utterly destroy";
    # with the sent part, Mormon 2:9's two sentences on one input line. Anchors and a19 joins are REPORTED at risk
    # (anchor_report), never asserted, under the flag (atu-method's review of 197edd3)
    if SA_ON("over"):
        # (Alma 43:2 "except that they preached" is not this flag's: w50's save / except bar holds it [undecided], though
        # it is a finite exceptive clause - a detector fault, logged on Open-Work)
        # (nor Hel 14:26 "; for he said unto me": the speech-frame bar reads the reason advcl as what "spoken" says)
        # Mosiah 12:8 splits on size in the default run too; 1 Ne 2:3 (silent, 20 words) discriminates: the default's
        # bare S-a scores 3 + 1 < 5 there and joins "unto the word of the Lord, / wherefore he did as the Lord commanded"
        # SEAM_FRAME_JOIN: Mosiah 12:8's "except they repent" is a fronted conditional frame (atu-method's ruling (4) on the
        # frame batch, 2026-12-06: an except / unless clause with its own subject and verb, w101 (a)) after "it shall come to
        # pass" (w98 (2)) - it joins "I will utterly destroy"; the S-a default no longer reaches that seam
        cases = ([] if FRAME_JOIN else [("mosiah", (12, 8), "I will utterly destroy", BANDS)]) + \
                [("1nephi", (2, 3), "wherefore he did as the Lord", ["silent"])]
        if FRAME_JOIN:
            globals()["CURRENT_VERSE"] = "mosiah 12:8"
            for band in BANDS:
                out = simulate(*get("mosiah", (12, 8)), band)[0]
                assert any("except they repent I will utterly destroy" in ln for ln in out), \
                    f"calibration: SEAM_FRAME_JOIN - Mosiah 12:8's except-frame joins its clause ({band}: {out})"
        if SA_ON("sent"):
            cases.append(("mormon", (2, 9), "And behold, I withstood him", BANDS))
        for bk, cv, start, bands in cases:
            globals()["CURRENT_VERSE"] = f"{bk} {cv[0]}:{cv[1]}"
            for band in bands:
                out = simulate(*get(bk, cv), band)[0]
                assert any(ln.startswith(start) for ln in out), \
                    f"calibration: SEAM_SA_DEFAULT must start a line at {bk} {cv} '{start}' ({band}: {out})"
    # SEAM_ELLIPSIS: 1 Ne 14:23 "and most precious and easy / to the understanding of all men" opens S-h (the second
    # adjective shares the copula); Mosiah 3:19 "full / of love" opens nothing ("full" is a conjunct of "child", which
    # is no predicate)
    if ELLIPSIS:
        def sh_before(bk, cv, after):
            lines, sents = get(bk, cv)
            j_ = " ".join(lines)
            vv = Verse([j_], sents)
            o = len(al(j_[:j_.index(after)]))
            return any("S-h" in ty for oo, ty, s_, i_ in vv.cands if oo == o)
        assert sh_before("1nephi", (14, 23), " to the understanding of all men"), \
            "calibration: SEAM_ELLIPSIS must open S-h at 1 Ne 14:23 'easy / to the understanding'"
        assert not sh_before("mosiah", (3, 19), " of love"), "calibration: SEAM_ELLIPSIS must not open S-h at Mosiah 3:19 'full / of love'"
    # SEAM_REL_END: Ether 1:43 breaks after the relative ("... unto me of thy seed, / upon all the face of the earth"),
    # never inside it ("unto me / of thy seed")
    if REL_END:
        # the opening edge: Alma 11:44's seam right before ", which is one Eternal God" (after the relative's comma) is
        # not inside that relative (the bug atu-method's audit found in f0b07c3)
        _l, sents_ = get("alma", (11, 44))
        for s_ in sents_:
            for t_ in s_:
                if (t_.deprel or "") == "acl:relcl" and (t_.form or "") == "is":
                    by_, _k, span_ = sp._tree(s_)
                    first = min(k for k in range(span_[int(t_.id)][0], span_[int(t_.id)][1] + 1)
                                if k in by_ and by_[k].upos != "PUNCT")
                    assert (by_[first].form or "").lower() == "which" and int(t_.id) not in _rel_pos(s_, first)[0], \
                        "calibration: SEAM_REL_END - the seam before a relative's 'which' is not inside it (Alma 11:44)"
        globals()["CURRENT_VERSE"] = "ether 1:43"
        # with SEAM_W102 the 26-word, 30-syllable line is within the bound and no longer forced: Ether 1:43's "/ upon" is
        # Stan's w73 line, carried by its final pin (m92), not by size - read through the pin (atu-method 2026-12-04)
        # SEAM_W130 counts the bound in syllables for its join (w152 (a)): the same 26-word, 30-syllable line is below the
        # bound there, so w130 joins "/ upon all the face of the earth" in the engine's line and Stan's w73 break is carried
        # by the same pin (m92) - read through it, as under SEAM_W102
        if W130 and not W102:
            _pins_ = json.loads((Path(__file__).resolve().parents[2] / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"]
            assert "upon all the face of the earth." in _pins_.get("ether 1:43", {}).get("lines", []), \
                "calibration: SEAM_W130 - Ether 1:43's pin (Stan w73) must carry the break the syllable bound joins"
        for band in (() if (W102 or W130 or SYLLABLE_BOUND) else BANDS):   # SEAM_SYLLABLE_BOUND: within the bound too
            out = simulate(*get("ether", (1, 43)), band)[0]
            assert any(ln.endswith("which I will raise up unto me of thy seed,") for ln in out) and \
                any(ln.startswith("upon all the face of the earth") for ln in out), \
                f"calibration: SEAM_REL_END must break Ether 1:43 after the relative ({band}: {out})"
        # known-good: a seam inside a relative that runs to the line's end has no end to lose to - 1 Ne 11:25 keeps
        # "which led to the fountain of living waters, / or to the tree of life"
        globals()["CURRENT_VERSE"] = "1nephi 11:25"
        out = simulate(*get("1nephi", (11, 25)), "oral")[0]
        # SEAM_OUTER_ATU: the 38-syllable line's only break is before the coordinated phrase "or to the tree of life", which
        # predicates nothing, so past the bound it is not open (FW-SIZE-OUTER, w123 (a)) and the verse goes to review with
        # its published layout - the layout this check keeps - held (2-evidence/fold-regate-held-traces-2026-12-05.md)
        if OUTER_ATU and ("1nephi 11:25", "oral") in OUTER_REVIEW:
            pub_ = Path(__file__).resolve().parents[2] / "data/text-files/v5-published" / g._published_target("1nephi").name
            out = [x.strip() for x in pub_.read_text(encoding="utf-8").split("\n11:25\n", 1)[1].split("\n\n")[0].splitlines()
                   if x.strip() and not re.fullmatch(r"\d+:\d+", x.strip())]
        assert any(ln.endswith("the fountain of living waters,") for ln in out) and \
            any(ln.startswith("or to the tree of life") for ln in out), \
            f"calibration: SEAM_REL_END must keep 1 Ne 11:25's break inside the relative ({out})"
    if F_ON("a63") or F_ON("m37"):
        def why_at(bk, cv, after):
            lines, sents = get(bk, cv)
            j_ = " ".join(lines)
            vv = Verse([j_], sents)
            o = len(al(j_[:j_.index(after)]))
            c = [(ty, s_, i_) for oo, ty, s_, i_ in vv.cands if oo == o]
            assert c, f"calibration: SEAM_GROUP_F - no seam at {bk} {cv} before '{after}'"
            return " ".join(score(vv, 0, o, len(al(j_)), *c[0])[2])
        if F_ON("a63"):
            # known-good m105 cannot reach (m123 (a): m105 governs a subject's aside while its verb is to come; 1 Ne 7:8
            # "I, / your younger brother" is barred by it): a subject AFTER its verb, with a contentful appositive
            assert "[tendency a63]" in why_at("1nephi", (18, 13), " yea, a great and terrible tempest"), \
                "calibration: SEAM_GROUP_F a63 must keep 1 Ne 18:13 'a great storm, / yea, a great and terrible tempest'"
            assert "[tendency a63]" not in why_at("1nephi", (13, 16), " Nephi, beheld"), \
                "calibration: SEAM_GROUP_F a63 must drop 1 Ne 13:16 'I, / Nephi'"
        if F_ON("m37"):
            assert "bare coordinated word" in why_at("1nephi", (13, 7), " and silver"), \
                "calibration: SEAM_GROUP_F m37 must keep 1 Ne 13:7 'gold, / and silver'"
            assert "bare coordinated word" not in why_at("1nephi", (13, 7), " and silks"), \
                "calibration: SEAM_GROUP_F m37 must drop 1 Ne 13:7 '/ and silks'"
    # SEAM_PAIR_BAR (atu-method on the PAIR proposal): must bar 3 Ne 7:21 "the power / and Spirit of God" (a shared
    # determiner); must not bar Hel 11:31 "the mountains / and the wilderness" (each member has its own)
    if PAIR_BAR:
        def pair_bar(bk, cv, prefix):
            lines, sents = get(bk, cv)
            vv = Verse([" ".join(lines)], sents)
            o = len(al(prefix))
            c = [(ty, s_, i_) for oo, ty, s_, i_ in vv.cands if oo == o]
            assert c, f"calibration: SEAM_PAIR_BAR - no seam at {bk} {cv}"
            return any("noun phrase is cut inside itself" in w for w in score(vv, 0, o, len(al(" ".join(lines))), *c[0])[2])
        lines, _s = get("3nephi", (7, 21))
        j = " ".join(lines)
        assert pair_bar("3nephi", (7, 21), j[:j.index(" and Spirit of God")]), "calibration: SEAM_PAIR_BAR must bar 3 Ne 7:21"
        lines, _s = get("1nephi", (3, 20))
        j = " ".join(lines)
        assert pair_bar("1nephi", (3, 20), j[:j.index(" and power of God")]), "calibration: SEAM_PAIR_BAR must bar 1 Ne 3:20 'by the Spirit / and power of God' (Stan, via the wiki)"
        lines, _s = get("helaman", (11, 31))
        j = " ".join(lines)
        assert not pair_bar("helaman", (11, 31), j[:j.index(" and the wilderness")]), "calibration: SEAM_PAIR_BAR must not bar Hel 11:31"
    # SEAM_NUM_BAR: Mormon 6:11 "twenty and four of us" and Mormon 2:22 "three hundred and forty and sixth year" stay
    # whole; 4 Ne 1:6 "the thirty and ninth, / and forty and first" (two numbered phrases) and 2 Ne 13:3 "the captain of
    # fifty, / and the honorable man" are not this bar's
    if NUM_BAR:
        for bk, cv, whole in (("mormon", (6, 11), "twenty and four of us"), ("mormon", (2, 22), "forty and sixth year")):
            out = simulate(*get(bk, cv), "oral")[0]
            assert any(whole in ln for ln in out), f"calibration: SEAM_NUM_BAR must keep {bk} {cv} '{whole}' whole ({out[:3]})"
        for bk, cv, pre in (("4nephi", (1, 6), "the thirty and ninth,"), ("2nephi", (13, 3), "The captain of fifty,")):
            lines, sents = get(bk, cv)
            j_ = " ".join(lines)
            vv = Verse([j_], sents)
            o = len(al(j_[:j_.index(pre) + len(pre)]))
            c = [(ty, s_, i_) for oo, ty, s_, i_ in vv.cands if oo == o]
            if c:
                assert not any("number is cut" in w for w in score(vv, 0, o, len(al(j_)), *c[0])[2]), \
                    f"calibration: SEAM_NUM_BAR must not bar {bk} {cv} after '{pre}'"
    # SEAM_FRAME_FUTURE: "it shall come to pass" is the a73 frame - 2 Ne 24:4 "And it shall come to pass / in that
    # day" may not leave the frame alone on a line; "things which are spiritual, which shall come to pass" (1 Ne 22:1)
    # has its own subject and is no frame
    if FRAME_FUTURE:
        out = simulate(*get("2nephi", (24, 4)), "oral")[0]
        assert not any(_FRAME.match(ln) for ln in out), f"calibration: SEAM_FRAME_FUTURE - 2 Ne 24:4's frame stands alone ({out[:2]})"
        assert frame_len(["it", "shall", "come", "to", "pass", "in"]) == 5 and not frame_tail(
            "which are spiritual which shall come to pass".split()), "calibration: SEAM_FRAME_FUTURE - frame test"
        assert not _FRAME.match("Behold, are they to be understood according to things which are spiritual, which shall come to pass"), \
            "calibration: SEAM_FRAME_FUTURE - 1 Ne 22:1's 'which shall come to pass' is no frame"
        # v2: a referential "it" is no frame - 2 Ne 26:10 (after a complementizer), Hel 10:10 (frames nothing)
        assert not frame_tail("i know that it shall come to pass".split()), "calibration: SEAM_FRAME_FUTURE - 2 Ne 26:10"
        lines, sents = get("helaman", (10, 10))
        j_ = " ".join(lines)
        k_ = j_.index("it shall come to pass") + len("it shall come to pass")
        vv = Verse([j_], sents)
        assert _frames_nothing(vv, 0, len(al(j_[:k_]))), "calibration: SEAM_FRAME_FUTURE - Hel 10:10 frames nothing"
    # SEAM_SHARED_OBJ (Stan on 1 Ne 1:6): "and he saw / and heard much" is barred (a shared object); a pair whose
    # verbs each have their own object still splits - 1 Ne 16:39 "and did speak many words unto them, / and did
    # chasten them exceedingly"; and an intransitive first verb never shares ("see" transitive, "fall" not)
    if SHARED_OBJ:
        def bar_reason(bk, cv, prefix):
            lines, sents = get(bk, cv)
            vv = Verse([" ".join(lines)], sents)
            o = len(al(prefix))
            c = [(ty, s_, i_) for oo, ty, s_, i_ in vv.cands if oo == o]
            assert c, f"calibration: SEAM_SHARED_OBJ - no seam at {bk} {cv} '{prefix[-25:]}'"
            return score(vv, 0, o, len(al(" ".join(lines))), *c[0])[2]
        r = bar_reason("1nephi", (1, 6), "And it came to pass as he prayed unto the Lord, there came a pillar of fire "
                       "and dwelt upon a rock before him; and he saw")
        assert any("shared object" in w for w in r), f"calibration: SEAM_SHARED_OBJ - 1 Ne 1:6 'saw / and heard much' must be barred ({r})"
        r = bar_reason("1nephi", (16, 39), "And it came to pass that the Lord was with us, yea, even the voice of the "
                       "Lord came and did speak many words unto them,")
        assert not any("shared object" in w for w in r), f"calibration: SEAM_SHARED_OBJ - 1 Ne 16:39 must not be ({r})"
        assert transitive("see") and not transitive("fall"), "calibration: SEAM_SHARED_OBJ - see is transitive, fall is not"
        t, s_, by, kids, _sp, _v = tok("mosiah", (7, 22), "have")
        assert _object_gap_above(t, by, kids), "calibration: SEAM_SHARED_OBJ - Mosiah 7:22 'all we have or possess' is a relativized object"
        r = bar_reason("3nephi", (18, 39), "And while they were overshadowed he departed from them, and ascended into heaven. And the disciples saw")
        assert not any("shared object" in w for w in r), f"calibration: SEAM_SHARED_OBJ - 3 Ne 18:39 'saw / and did bear record that' is no shared object ({r})"
    # SEAM_FRONT_NOT_ASIDE (Stan on 1 Ne 1:1): a fronted adverbial before the member's own connective is not an
    # aside - 1 Ne 1:1 "…in the course of my days, / nevertheless, having been highly favored" is not barred by the
    # coordinator-and-aside bar; Mosiah 18:25 "and also, as often as it was in their power, / to assemble" still is
    if FRONT_NOT_ASIDE:
        def aside_barred(bk, cv, prefix):
            lines, sents = get(bk, cv)
            vv = Verse([" ".join(lines)], sents)
            o = len(al(prefix))
            c = [(ty, s_, i_) for oo, ty, s_, i_ in vv.cands if oo == o]
            assert c, f"calibration: SEAM_FRONT_NOT_ASIDE - no seam at {bk} {cv} '{prefix[-25:]}'"
            r = score(vv, 0, o, len(al(" ".join(lines))), *c[0])
            return any("coordinator is cut from its member by an aside" in w for w in r[2])
        assert not aside_barred("1nephi", (1, 1), "I, Nephi, having been born of goodly parents, therefore I was taught "
                                "somewhat in all the learning of my father; and having seen many afflictions in the course of my days,"), \
            "calibration: SEAM_FRONT_NOT_ASIDE - 1 Ne 1:1's break before 'nevertheless' must not be the aside bar's"
        assert aside_barred("mosiah", (18, 25), "And there was one day in every week that was set apart that they should "
                            "gather themselves together to teach the people, and to worship the Lord their God, and also, "
                            "as often as it was in their power,"), \
            "calibration: SEAM_FRONT_NOT_ASIDE - Mosiah 18:25 'and also, as often as …, / to assemble' must stay barred"
    # SEAM_PURPOSE_EXEMPT: a that + may/might purpose clause is not a SAYKNOW verb's complement - 2 Ne 25:3's "know"
    # in "that they may know" reads as purpose; 1 Ne 11:17's "that he loveth" (a content clause) does not
    if PURPOSE_EXEMPT:
        t, s, by, kids, _sp, _v = tok("2nephi", (25, 3), "know")
        assert is_purpose_that(t, by, kids), "calibration: SEAM_PURPOSE_EXEMPT - 2 Ne 25:3 'that they may know' is purpose"
        t, s, by, kids, _sp, _v = tok("1nephi", (11, 17), "loveth")
        assert not is_purpose_that(t, by, kids), "calibration: SEAM_PURPOSE_EXEMPT - 1 Ne 11:17 'that he loveth' is not purpose"
        t, s, by, kids, _sp, _v = tok("mormon", (7, 1), "give")
        assert not is_purpose_that(t, by, kids), "calibration: SEAM_PURPOSE_EXEMPT v2 - Mormon 7:1 'if it so be that God may give' is not purpose"
        PURPOSE_BAR_LOG.clear()
    # SEAM_CANDS (w75 group A): seams the framework licenses are offered - a sentence boundary inside the verse
    # (Alma 42:2), a clause's own coordinator after stray material the parse hung on it (3 Ne 3:25), the
    # "insomuch that" marker (Alma 61:7), a restated coordinated pair (3 Ne 24:18). Offered, never forced: m104
    # still bars Mosiah 18:3's fronted object ("And as many as would hear his word / he did teach")
    if CANDS:
        def has_cand(bk, cv, prefix):
            lines, sents = get(bk, cv)
            vv = Verse([" ".join(lines)], sents)
            return len(al(prefix)) in {x[0] for x in vv.cands}
        for bk, cv, prefix, part in (
                ("alma", (42, 2), "Now behold, my son, I will explain this thing unto thee.", "sent"),
                ("3nephi", (3, 25), "And they did fortify themselves against their enemies; and they did dwell in one land, and in one body,", "open"),
                ("alma", (61, 7), "And they have come unto us,", "insomuch"),
                ("3nephi", (24, 18), "Then shall ye return and discern between the righteous and the wicked,", "restate")):
            if part in CANDS_PARTS:
                assert has_cand(bk, cv, prefix), f"calibration: SEAM_CANDS ({part}) must offer a seam in {bk} {cv} after '{prefix[-30:]}'"
        out = simulate(*get("mosiah", (18, 3)), "oral")[0]
        assert any(ln.startswith("And as many as would hear his word he did teach") for ln in out), \
            f"calibration: SEAM_CANDS must leave Mosiah 18:3's fronted object whole (m104) ({out})"
    # SEAM_INSOMUCH_MARK (BOFM-R27, F l.59): "insomuch that" is one marker - a line never ends on a bare "insomuch";
    # the word moves onto its clause and nothing else changes (1 Ne 7:4 "in the sight of Ishmael, insomuch / that
    # we did speak"). Unit cases: the move, a line that held only "insomuch", and "insomuch" before anything else
    # COMPOUND_SUB x INSOMUCH_MARK: 2 Ne 9:15 gets MARK's lines ("…unto life, / insomuch as they have become immortal,");
    # Alma 48:3 keeps "…to anger, / insomuch that he had gathered"
    if COMPOUND_SUB and INSOMUCH_MARK:
        # 2 Ne 9:15: the parse audit's staged fold writes "insomuch as" a fixed mark, and the live verse then keeps
        # "…unto life, insomuch as they have become immortal," on one line - the owed build (atu-method's ruling: "insomuch
        # as" with its own subject is an m119 site, out of join_openers, must-find 2 Ne 9:15) is what reaches it. Until then
        # the check asserts on the frozen pre-fold tree (atu-method 2026-12-05) and the live verse is a known gap, held
        for bk, cv, ph in (("2nephi", (9, 15), "insomuch as they have become immortal,"), ("alma", (48, 3), "insomuch that he had gathered")):
            globals()["CURRENT_VERSE"] = f"{bk} {cv[0]}:{cv[1]}"
            with (calib_on_fixture(bk, cv) if (bk, cv) == ("2nephi", (9, 15)) else contextlib.nullcontext()):
                out_ = [x.strip() for x in simulate(*get(bk, cv), "oral")[0]]
            globals()["CURRENT_VERSE"] = None
            # SEAM_OUTER_ATU: 2 Ne 9:15's line (28 words past the frame-marker, about 45 syllables) is past the bound, where
            # a fronted frame never leaves its main clause (FW-SIZE-OUTER, w103 (d), w106 (f)): no seam leaves two complete
            # ATUs, so the verse goes to review with its published layout kept - and the published lines carry the
            # must-find ("…unto life, / insomuch as they have become immortal, / they must appear"), which is asserted there
            ref_ = f"{bk} {cv[0]}:{cv[1]}"
            if OUTER_ATU and (ref_, "oral") in OUTER_REVIEW and not any(x.startswith(ph) for x in out_):
                pub_ = Path(__file__).resolve().parents[2] / "data/text-files/v5-published" / g._published_target(bk).name
                txt_ = pub_.read_text(encoding="utf-8").replace("\r\n", "\n")
                out_ = [x.strip() for x in txt_.split(f"\n{cv[0]}:{cv[1]}\n", 1)[1].split("\n\n")[0].splitlines()
                        if x.strip() and not re.fullmatch(r"\d+:\d+", x.strip())]
                OUTER_REVIEW.discard((ref_, "oral"))
            assert any(x.startswith(ph) for x in out_), f"calibration: COMPOUND_SUB x INSOMUCH_MARK - {bk} {cv} must open a line on '{ph}' ({out_})"
            if (bk, cv) == ("2nephi", (9, 15)):
                calib_shape_note(get, bk, cv, "as", "COMPOUND_SUB x INSOMUCH_MARK's must-find (known gap: the insomuch-as m119 build)")
    if INSOMUCH_MARK:
        assert insomuch_mark(["a b c, insomuch", "that d e f"]) == ["a b c,", "insomuch that d e f"], "calibration: MARK move"
        assert insomuch_mark(["a b c", "insomuch", "as d e"]) == ["a b c", "insomuch as d e"], "calibration: MARK lone line"
        assert insomuch_mark(["a b insomuch", "the c d"]) == ["a b insomuch", "the c d"], "calibration: MARK only before that / as"
        out = simulate(*get("1nephi", (7, 4)), "oral")[0]
        assert not any(re.search(r"\binsomuch$", ln) for ln in out) and any(ln.startswith("insomuch that we did speak") for ln in out), \
            f"calibration: SEAM_INSOMUCH_MARK must move 1 Ne 7:4's 'insomuch' onto its clause ({out})"
    # SEAM_INSOMUCH_SPLIT (F l.127, BOFM-R27 under w67 (a)): "insomuch that" is a split default - Alma 17:37 must
    # break before "insomuch that they began"; "insomuch as" is not touched - 2 Ne 9:15 lays out as with the flag off
    if INSOMUCH_SPLIT:
        out = simulate(*get("alma", (17, 37)), "oral")[0]
        assert any(ln.startswith("insomuch that they began") for ln in out), f"calibration: SEAM_INSOMUCH_SPLIT must split Alma 17:37 ({out})"
        on_ = simulate(*get("2nephi", (9, 15)), "oral")[0]
        globals()["INSOMUCH_SPLIT"] = False
        try:
            off_ = simulate(*get("2nephi", (9, 15)), "oral")[0]
        finally:
            globals()["INSOMUCH_SPLIT"] = True
        assert on_ == off_, "calibration: SEAM_INSOMUCH_SPLIT must leave 'insomuch as' (2 Ne 9:15) alone"
    # SEAM_M40_FINITE: an absolute participle clause has no finite verb for a subject to wait for - Alma 12:17
    # "he having subjected them" is non-finite; Mosiah 18:3 "he did teach" (m97's fronted object) is finite; and
    # Alma 12:17's break "… for ever and ever; / and then is the time" is no longer barred by m40
    if M40_FINITE:
        t, s, by, kids, _sp, _v = tok("alma", (12, 17), "subjected")
        assert nonfinite_head(t, by, kids), "calibration: Alma 12:17 'having subjected' must be non-finite"
        t, s, by, kids, _sp, _v = tok("mosiah", (18, 3), "teach")
        assert not nonfinite_head(t, by, kids), "calibration: Mosiah 18:3 'did teach' must be finite"
        lines, sents = get("alma", (12, 17))
        one = [" ".join(lines)]
        vv = Verse(one, sents)
        o = len(al("Then is the time when their torments shall be as a lake of fire and brimstone, whose flame ascendeth up forever and ever;"))
        c = [(ty, s_, i_) for oo, ty, s_, i_ in vv.cands if oo == o]
        assert c, "calibration: SEAM_M40_FINITE - Alma 12:17 'ever; / and then' must open a seam"
        r = score(vv, 0, o, len(al(one[0])), *c[0])
        assert not any("m40" in w for w in r[2]), f"calibration: SEAM_M40_FINITE - Alma 12:17 must not be barred by m40 ({r})"
    # SEAM_BARE_AUX (atu-method on the C2 audit): aux / cop / mark are not a complement or adjunct
    if BARE_AUX:
        t, s, by, kids, _sp, _v = tok("helaman", (8, 17), "rejoice")
        assert is_bare(t, by, kids), "calibration: Hel 8:17 'and did rejoice' must be bare"
        t, s, by, kids, _sp, _v = tok("helaman", (8, 17), "filled")
        assert not is_bare(t, by, kids), "calibration: Hel 8:17 'was filled with gladness' must not be bare (obl)"
        t, s, by, kids, _sp, _v = tok("mosiah", (18, 23), "keep")
        assert not is_bare(t, by, kids), "calibration: Mosiah 18:23 'and keep it holy' must not be bare (object)"
        t, s, by, kids, _sp, _v = tok("alma", (17, 17), "went")
        assert not is_bare(t, by, kids), "calibration: Alma 17:17 'and went forth among them' must not be bare (adjunct)"
    t, s, by, kids, _sp, _v = tok("1nephi", (7, 16), "spoken")
    assert said_slot_filled(t, [], [], by, kids), "calibration: 1 Ne 7:16 'spoken these words' must release the speech bar"
    t, s, by, kids, _sp, _v = tok("alma", (44, 17), "commanded")
    assert not said_slot_filled(t, [], [], by, kids), "calibration: Alma 44:17 'commanded his people / that they should fall' must keep it"
    t, s, by, kids, _sp, _v = tok("mosiah", (18, 7), "days")
    assert (by[int(t.head)].form or "").lower() == "were", "calibration: w54 repair must hang 'after many days' on 'were'"
    t, s, by, kids, _sp, v = tok("mosiah", (18, 10), "as")
    assert any("S-h" in tys and i == int(t.id) for o, tys, s2, i in v.cands if s2 is s), "calibration: S-h must open at 18:10 'as a witness'"
    # D4 (ii) "of the same type" (atu-method / atu-nlp-wiki on w59): a mixed run is not a series; a true one is
    if D4_SAMEWORD:
        t, s, by, kids, sp_, v = tok("mosiah", (18, 28), "priests")
        assert not series_member(int(t.id), (t.deprel or "").split(":")[0], by, kids, sp_),             "calibration: 18:28 'of their substance / of their own free will / to those priests' must not count as a series"
        t, s, by, kids, sp_, v = tok("mosiah", (10, 7), "come")
        assert series_member(int(t.id), (t.deprel or "").split(":")[0], by, kids, sp_),             "calibration: Mosiah 10:7 'that I might discover … / that I might guard … / that they might not come' must still count as a series"
    t, s, by, kids, _sp, v = tok("mosiah", (18, 10), "in")
    assert any("S-h" in tys and i == int(t.id) for o, tys, s2, i in v.cands if s2 is s), "calibration: 18:10 'being baptized / in the name' qualifies as S-h (named row)"
    lines, sents = get("2nephi", (8, 23)); v = Verse(lines, sents)
    for s2 in sents:
        for tk in s2:
            if (tk.form or "").lower() == "into":
                o = v.off[id(tk)]; ii = int(tk.id); ss2 = s2
    assert not licensed(v, 0, o, len(al(" ".join(lines[:1]))), ss2, ii), "calibration: 2 Ne 8:23 'put it / into the hand' must be barred"
    t, s, by, kids, _sp, v = tok("mosiah", (18, 10), "keep")
    assert pair_modal(t, {"S-b"}, by, kids), "calibration: m101 rev 2 must pass 18:10 'serve him / and keep his commandments'"
    t, s, by, kids, _sp, v = tok("mosiah", (18, 9), "numbered")
    assert not pair_modal(t, {"S-b"}, by, kids), "calibration: m101 rev 2 must fail 18:9 'redeemed of God, / and be numbered'"
    for book, cv, form in (("helaman", (5, 26), "began"), ("3nephi", (19, 14), "minister"), ("alma", (62, 36), "slew"),
                           ("3nephi", (12, 43), "hate"), ("2nephi", (14, 1), "wear")):
        lines2, sents2 = get(book, cv); Verse(lines2, sents2)
        tested = 0
        for s2 in sents2:
            by2, kids2, _x = sp._tree(s2)
            for tk in s2:
                if (tk.form or "").lower() == form:
                    tested += 1
                    assert not pair_modal(tk, {"S-b"}, by2, kids2), f"calibration: m101 must fail {book} {cv} '{form}'"
        assert tested, f"calibration: {book} {cv} '{form}' not found - the known-bad was not exercised"
    # m90: 2 Ne 7:4 "When ye are weary / he waketh" fails; Alma 44:15 "and many came forth / and threw
    # down their weapons" passes (their -> many)
    lines, sents = get("2nephi", (7, 4)); v = Verse(lines, sents)
    j = next(k for k, ln in enumerate(lines) if "he waketh" in ln.lower())
    A = al(" ".join(lines)); a0 = sum(len(al(x)) for x in lines[:j]); o0 = a0 + A[a0:].find("hewaketh")
    assert bc_fails(v, a0, o0, a0 + len(al(lines[j]))), "calibration: m90 must refuse 2 Ne 7:4 '/ he waketh'"
    if BC and os.environ.get("SEAM_BC_MEASURE") != "1":     # measurement runs only: report a failing reach
        out_, _ = simulate(lines, sents, "oral")
        assert not any(ln.lower().startswith("he waketh morning") for ln in out_),             f"calibration: at reach {BC_REACH} the simulation still makes 2 Ne 7:4 '/ he waketh' - this reach is too long"
    lines, sents = get("alma", (44, 15)); v = Verse(lines, sents)
    j = next(k for k, ln in enumerate(lines) if "threw down their weapons" in ln.lower())
    a0 = sum(len(al(x)) for x in lines[:j]); A = al(" ".join(lines)); o0 = a0 + A[a0:].find("andthrewdown")
    assert not bc_fails(v, a0, o0, a0 + len(al(lines[j]))), "calibration: m90 must pass Alma 44:15 'their' (many)"
    lines, sents = get("1nephi", (4, 32))
    for s2 in sents:
        by2, kids2, _x = sp._tree(s2)
        for tk in s2:
            if (tk.form or "").lower() == "live" and (tk.deprel or "").startswith("conj"):
                assert not pair_modal(tk, {"S-b", "S-a"}, by2, kids2), "calibration: m101 rev 2 must fail 1 Ne 4:32 'and as I live'"
    # D4 sister: Mosiah 18:21 "with one eye, having one faith and one baptism, / having their hearts"
    # must find its parallel; the first "having" (no sister before it) must not
    lines, sents = get("mosiah", (18, 21)); v = Verse(lines, sents)
    hv = [tk for s2 in sents for tk in s2 if (tk.form or "").lower() == "having"]
    assert len(hv) == 2, "calibration: 18:21 must have two 'having'"
    s2 = next(x for x in sents if hv[0] in x); by2, kids2, sp2 = sp._tree(s2)
    a0 = v.off[id(next(tk for tk in s2 if (tk.form or "").lower() == "but"))]
    assert parallel_member(v, a0, v.off[id(hv[1])], int(hv[1].id), "advcl", by2, kids2, sp2) == "having", \
        "calibration: D4 must find 18:21 '/ having their hearts'"
    assert parallel_member(v, a0, v.off[id(hv[0])], int(hv[0].id), "advcl", by2, kids2, sp2) is None, \
        "calibration: D4 must not fire at 18:21's first 'having'"
    if D4_CAL_BAD:
        book, cv = D4_CAL_BAD
        lines, sents = get(book, cv); v = Verse(lines, sents)
        hit = [(tk, s2) for s2 in sents for tk in s2 if (tk.form or "").lower() == "with" and
               [x for x in s2 if int(x.id) < int(tk.id) and x.upos != "PUNCT"][-1:] and
               ([x for x in s2 if int(x.id) < int(tk.id) and x.upos != "PUNCT"][-1].form or "").lower() == "nephites"]
        assert hit, f"calibration: {book} {cv} 'Nephites / with' not found"
        tk, s2 = hit[0]; by2, kids2, sp2 = sp._tree(s2)
        h2, _b, _k, _s = _unit_head(s2, int(tk.id))
        assert parallel_member(v, 0, v.off[id(tk)], h2, (by2[h2].deprel or "").split(":")[0], by2, kids2, sp2) is None, \
            f"calibration: D4 must not fire at {book} {cv} 'contend with the Nephites / with great strength'"
    if SUPPLEMENTIVE:
        # w60 participles: must-find S-a, must-review, and the bars that must hold (atu-method 1401c75)
        def at(book, cv, form, prev):
            lines, sents = get(book, cv); v = Verse(lines, sents)
            for s2 in sents:
                for tk in s2:
                    pw = [x for x in s2 if int(x.id) < int(tk.id) and x.upos != "PUNCT"]
                    if (tk.form or "").lower() == form and pw and (pw[-1].form or "").lower() == prev:
                        return v, s2, tk, len(al(" ".join(lines)))
            raise AssertionError(f"calibration: {book} {cv} '{prev} {form}' not found")
        for book, cv, form, prev, want in (("mosiah", (19, 1), "having", "returned", "S-a"),
                                           ("2nephi", (2, 11), "having", "dead", "S-a"),
                                           ("mosiah", (18, 13), "having", "thee", "review")):
            v, s2, tk, b0 = at(book, cv, form, prev)
            by2, kids2, _x = sp._tree(s2)
            h2, _b, _k, _s = _unit_head(s2, int(tk.id)); t2 = by2[h2]
            got = participle_status(t2, (t2.deprel or "").split(":")[0], by2.get(int(t2.head)), by2, kids2, int(tk.id), use_v3=False)
            assert (got or "").startswith(want), f"calibration: w60 {book} {cv} '{prev} / {form}' must be {want}, got {got}"
        for book, cv, form, prev in (("helaman", (16, 22), "spreading", "about"), ("alma", (9, 10), "from", "them"),
                                     ("alma", (43, 13), "to", "alone"), ("3nephi", (11, 32), "to", "everywhere"),
                                     ("1nephi", (11, 24), "going", "god"), ("alma", (5, 16), "saying", "lord"),
                                     ("alma", (52, 28), "coming", "army")):
            # Hel 16:22: the bar rested on the old tree's 'about' mark>spreading; the parse audit's staged fold reads 'about'
            # compound:prt>go, which leaves 'spreading' an advcl of 'go' - a licensed seam (not taken: the published-layout
            # must-not still passes live). Asserted on the frozen pre-fold tree; the live verse is a known gap in atu-method's
            # ledger (PARSE_FOLD_1NE_ENGINE_MISREADS known_gaps, atu-method fcc2124), held at its published lines
            with (calib_on_fixture(book, cv) if (book, cv) == ("helaman", (16, 22)) else contextlib.nullcontext()):
                v, s2, tk, b0 = at(book, cv, form, prev)
                assert not licensed(v, 0, v.off[id(tk)], b0, s2, int(tk.id)), f"calibration: {book} {cv} '{prev} / {form}' must stay barred"
            if (book, cv) == ("helaman", (16, 22)):
                calib_shape_note(get, book, cv, "about", "the w60 bar's must-not (known gap)")
    # a27's site: 1 Ne 4:34 "if thou wilt go down … to my father / thou shalt have place" is it;
    # Mosiah 2:33 "if he listeth to obey him, and remaineth / and dieth" (inside the if-part) is not
    for book, cv, prev, form, want in (("1nephi", (4, 34), "father", "thou", True),
                                       ("mosiah", (2, 33), "remaineth", "and", False)):
        lines, sents = get(book, cv); v = Verse(lines, sents)
        hit = [(tk, s2) for s2 in sents for tk in s2 if (tk.form or "").lower() == form and (
            [x for x in s2 if int(x.id) < int(tk.id) and x.upos != "PUNCT"][-1:] or [tk])[-1].form.lower() == prev]
        assert hit, f"calibration: {book} {cv} '{prev} / {form}' not found"
        tk, s2 = hit[0]
        w1 = [x for x in v.toks(0, v.off[id(tk)]) if x.upos != "PUNCT"]
        assert a27_site(s2, int(tk.id), w1) is want, f"calibration: a27 site at {book} {cv} '{prev} / {form}' must be {want}"
    t, s, by, kids, _sp, v = tok("mosiah", (18, 9), "until")
    assert not any("S-h" in tys and i == int(t.id) for o, tys, s2, i in v.cands if s2 is s), "calibration: S-h must not open at a bare 'until death'"
    # SEAM_FRAME_JOIN (atu-method W98_FRAME_JOIN_NOT_BUILT + W101_FRONTED_FRAMES_JOIN; FW-KEEP-JD). Must-finds: a fronted frame
    # joins its main clause below the bound - Stan's flags 1 Ne 7:15 (both conditionals: "is this not splitting a
    # conditional?"), Mosiah 2:22 (two fronted ifs); 1 Ne 4:20 (w98's anchor), 1 Ne 2:20 (inasmuch as), 1 Ne 4:32 (the second
    # if), 1 Ne 21:5 (concessive), Hel 11:9 (temporal; not cut inside the frame once its clause seam is held), Alma 38:2
    # (proportional - the frame rule's join, not a21's reason join-default), 3 Ne 27:7 (free-choice), Alma 1:2 (w98 (2)).
    # Past the bound (OUTER_ATU): 1 Ne 7:6 (Stan: "this temporal frame has to have continuation"; frame + its 29-word clause)
    # and Alma 38:5 (the correlative, both input breaks at the frame) go to review - the frame seam is read as one, and no
    # complete-ATU seam is left. Alma 49:5 (Stan 2026-12-06: "that first part can't stand on its own"): the engine keeps "Now
    # at this time" with its clause (w54); its published break is kept only by the review hold. Must-nots: trailing clauses
    # (w57) are no frame seam - 1 Ne 2:11, 3:6, 4:33, 7:12, 10:18, 14:6; an interposed for-clause (2 Ne 9:16) and a clause
    # whose own subordinator follows the break (Alma 9:18) are none either
    if FRAME_JOIN:
        def fj_lines(bk, cv, band="oral"):
            globals()["CURRENT_VERSE"] = f"{bk} {cv[0]}:{cv[1]}"
            try:
                return [x.strip() for x in simulate(*get(bk, cv), band)[0]]
            finally:
                globals()["CURRENT_VERSE"] = None
        for bk, cv, ph in (("1nephi", (7, 15), "if ye will return unto Jerusalem ye shall also perish with them"),
                           ("1nephi", (7, 15), "that if ye go ye will also perish"),
                           ("mosiah", (2, 22), "if ye would keep his commandments ye should prosper in the land"),
                           ("mosiah", (2, 22), "if ye do keep his commandments he doth bless you"),
                           ("1nephi", (4, 20), "And after I had done this, I went forth"),
                           ("1nephi", (2, 20), "inasmuch as ye shall keep my commandments, ye shall prosper"),
                           ("1nephi", (4, 32), "if he would hearken unto our words, we would spare his life"),
                           ("1nephi", (21, 5), "though Israel be not gathered, yet shall I be glorious"),
                           ("helaman", (11, 9), "did humble themselves in sackcloth, he cried"),
                           ("alma", (38, 2), "God, even so I hope"),   # the frame | clause seam (ruling (1): the frame's own seams are its own)
                           ("3nephi", (27, 7), "whatsoever ye shall do, ye shall do it in my name"),
                           ("alma", (1, 2), "in the first year of the reign of Alma in the judgment-seat, there was a man"),
                           ("alma", (49, 5), "Now at this time the chief captains"),
                           # Stan 2026-12-06 on 1 Ne 7:16: "FAC separated from completion"
                           ("1nephi", (7, 16), "when I, Nephi, had spoken these words unto my brethren, they were angry with me")):
            if (bk, cv) == ("alma", (38, 2)) and not SYLLABLE_BOUND:
                continue      # its 27-word line is past the word proxy (35 syllables or fewer): the proxy's forced split, until
                # SEAM_SYLLABLE_BOUND retires it; the seam's typing is asserted below either way
            L_ = fj_lines(bk, cv)
            assert any(ph in x for x in L_), f"calibration: SEAM_FRAME_JOIN must-find - {bk} {cv} must keep '{ph}' on one line ({L_})"
        seam_ = lambda bk, cv, before: [r for ty, r in fr_seam(bk, cv, before)]
        why_ = seam_("alma", (38, 2), "even so I hope")
        assert why_ and all(r[0] is not None and FRAME_JD_TAG in r[2] and not any("reason / purpose" in w for w in r[2]) for r in why_), \
            f"calibration: SEAM_FRAME_JOIN - Alma 38:2's join is the frame rule's, not a21's ({why_})"
        for bk, cv in (("1nephi", (7, 6)), ("alma", (38, 5))):
            OUTER_REVIEW.clear()
            L_ = fj_lines(bk, cv)
            assert (not OUTER_ATU) or (f"{bk} {cv[0]}:{cv[1]}", "oral") in OUTER_REVIEW, \
                f"calibration: SEAM_FRAME_JOIN - {bk} {cv}'s frame line is past the bound and goes to review ({L_})"
        OUTER_REVIEW.clear()
        def site_at(bk, cv, prev, form):
            for s_ in get(bk, cv)[1]:
                by_, kids_, span_ = sp._tree(s_)
                for k_ in sorted(by_):
                    pw_ = [j for j in sorted(by_) if j < k_ and by_[j].upos != "PUNCT"]
                    if (by_[k_].form or "").lower() == form and pw_ and (by_[pw_[-1]].form or "").lower() == prev:
                        return frame_join_site(k_, by_, kids_, span_)
            raise AssertionError(f"calibration: {bk} {cv} '{prev} / {form}' not found")
        assert site_at("1nephi", (7, 6), "wilderness", "behold"), "calibration: SEAM_FRAME_JOIN - 1 Ne 7:6's 'wilderness, / behold' is a frame seam"
        assert site_at("alma", (38, 5), "god", "even"), "calibration: SEAM_FRAME_JOIN - Alma 38:5's 'God / even so much' is a frame seam"
        for bk, cv, prev, form in (("1nephi", (2, 11), "father", "because"), ("1nephi", (3, 6), "lord", "because"),
                                   ("1nephi", (4, 33), "us", "if"), ("1nephi", (7, 12), "men", "if"), ("1nephi", (10, 18), "world", "if"),
                                   ("1nephi", (14, 6), "gentiles", "if"), ("2nephi", (9, 16), "liveth", "for"),
                                   ("alma", (9, 18), "wickedness", "that"),
                                   # ruling (1): a seam INSIDE a frame is no frame seam - Mosiah 2:33's if-part
                                   ("mosiah", (2, 33), "him", "and")):
            assert not site_at(bk, cv, prev, form), f"calibration: SEAM_FRAME_JOIN must-not - {bk} {cv} '{prev} / {form}' is no frame seam"
        # ruling (2), the displacement veto's must-nots: Ether 7:4 never stands "and went over" alone; Mosiah 2:22 keeps "he
        # doth bless you and prosper you" on its line
        L_ = fj_lines("ether", (7, 4))
        assert not any(x.startswith("and went over") and x.rstrip(",;") == "and went over" for x in L_), \
            f"calibration: SEAM_FRAME_JOIN must-not - Ether 7:4 '/ and went over /' ({L_})"
        L_ = fj_lines("mosiah", (2, 22))
        assert any("he doth bless you and prosper you" in x for x in L_), f"calibration: SEAM_FRAME_JOIN must-not - Mosiah 2:22 ({L_})"
        # ruling (6): a whether-clause is no frame (FW-BAR-COMP); the parse's advcl is logged and the verse goes to review
        FRAME_WHETHER.clear()
        globals()["CURRENT_VERSE"] = "alma 18:3"
        assert not site_at("alma", (18, 3), "man", "we"), "calibration: SEAM_FRAME_JOIN - Alma 18:3's whether-clause is no frame"
        assert any(r[0] == "alma 18:3" for r in FRAME_WHETHER), "calibration: SEAM_FRAME_JOIN - Alma 18:3's whether-clause is logged"
        globals()["CURRENT_VERSE"] = None
        FRAME_WHETHER.clear()
        # the frame types (frame_kind) on their anchors: inverted conditional, free-choice, purpose, a participle not reached
        def kind_at(bk, cv, head_form):
            for s_ in get(bk, cv)[1]:
                by_, kids_, span_ = sp._tree(s_)
                for k_, x_ in by_.items():
                    if (x_.form or "") == head_form and (x_.deprel or "").split(":")[0] in ("advcl", "dislocated"):
                        return frame_kind(k_, by_, kids_, span_)
            return None
        for bk, cv, hf, want in (("2nephi", (1, 4), "remained", ("conditional", True)), ("3nephi", (27, 7), "do", ("free-choice", True)),
                                 ("alma", (9, 25), "destroyed", ("purpose", True)), ("2nephi", (9, 15), "become", ("causal", True)),
                                 ("mosiah", (27, 26), "do", ("conditional", True))):
            got_ = kind_at(bk, cv, hf)
            assert got_ == want, f"calibration: SEAM_FRAME_JOIN frame_kind {bk} {cv} '{hf}' = {got_}, not {want}"
    # SEAM_SYLLABLE_BOUND (OUTER_BOUND_WORD_PROXY; FW-SIZE-OUTER): no forced split within 35 syllables. Must-finds: 1 Ne 7:12's
    # 27-word / 33-syllable line keeps "for the children of men" (a forced S-h at the proxy); 1 Ne 6:6 (35 syllables, exactly
    # the bound) stays one line (pinned anyway). Must-not: Ether 1:43's 30-syllable line gets no past-bound treatment - no
    # forced "/ upon"; Stan's w73 line is carried by its pin (asserted at SEAM_W102)
    if SYLLABLE_BOUND:
        for band in BANDS:
            globals()["CURRENT_VERSE"] = "1nephi 7:12"
            L_ = [x.strip() for x in simulate(*get("1nephi", (7, 12)), band)[0]]
            assert not any(x.startswith("for the children of men") for x in L_), f"calibration: SEAM_SYLLABLE_BOUND 1 Ne 7:12 ({band}: {L_})"
            globals()["CURRENT_VERSE"] = "1nephi 6:6"
            L_ = [x.strip() for x in simulate(*get("1nephi", (6, 6)), band)[0]]
            assert len(L_) == 1, f"calibration: SEAM_SYLLABLE_BOUND 1 Ne 6:6 is within the bound ({band}: {L_})"
            globals()["CURRENT_VERSE"] = "ether 1:43"
            OUTER_REVIEW.clear()
            L_ = [x.strip() for x in simulate(*get("ether", (1, 43)), band)[0]]
            assert not any(x.startswith("upon all the face of the earth") for x in L_) and ("ether 1:43", band) not in OUTER_REVIEW, \
                f"calibration: SEAM_SYLLABLE_BOUND - Ether 1:43 is within the bound ({band}: {L_})"
        globals()["CURRENT_VERSE"] = None
        _pins = json.loads((Path(__file__).resolve().parents[2] / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"]
        assert "upon all the face of the earth." in _pins.get("ether 1:43", {}).get("lines", []), "calibration: Ether 1:43's pin (Stan w73)"
        assert "1nephi 6:6" in _pins, "calibration: 1 Ne 6:6's pin"
        # within the bound means 35 syllables or fewer ONLY - no word count: 3 Ne 2:18's input line (24 words past "and"
        # counting, 43 syllables) is past it; Alma 19:11's (27 words, 35 syllables, the frame-marker not counted) within
        l_ = get("3nephi", (2, 18))[0][2].split()
        assert line_syllables(l_) == 43 and _fj_past_bound(" ".join(l_)), f"calibration: SEAM_SYLLABLE_BOUND 3 Ne 2:18 ({line_syllables(l_)})"
        l_ = ("And it came to pass " + get("alma", (19, 11))[0][1]).split()
        assert line_syllables(l_) == 35 and not _fj_past_bound(" ".join(l_)), f"calibration: SEAM_SYLLABLE_BOUND Alma 19:11 ({line_syllables(l_)})"
        for band in BANDS:
            OUTER_REVIEW.clear()
            globals()["CURRENT_VERSE"] = "alma 19:11"
            simulate(*get("alma", (19, 11)), band)
            assert ("alma 19:11", band) not in OUTER_REVIEW, f"calibration: SEAM_SYLLABLE_BOUND - Alma 19:11 is within the bound ({band})"
        OUTER_REVIEW.clear()
        globals()["CURRENT_VERSE"] = None
    if W147 or W149:
        calibrate_w147(_live_get)
    if INPUT_GUARD:
        calibrate_input_guard(_live_get)


W147_PARTICLE_S_C = [("ether", (2, 7), "land"), ("ether", (2, 13), "sea"), ("ether", (14, 26), "borders"),
                     ("helaman", (1, 9), "seat"), ("helaman", (11, 29), "lands"), ("1nephi", (8, 20), "tree"),
                     ("1nephi", (13, 12), "seed"), ("alma", (50, 9), "borders")]
W147_RANGE_NO_S_C = [("alma", (19, 11), "time"), ("alma", (22, 27), "sea"), ("ether", (12, 3), "going")]
W149_CLAUSE_FINAL = [("alma", (27, 27), "end"), ("alma", (44, 12), "earth"), ("moroni", (9, 10), "death")]
W155_SIMILES = [("2nephi", (27, 3), "man", "it shall be unto them, even as unto a hungry man which dreameth"),
                ("mosiah", (12, 3), "garment", "shall be valued even as a garment in a hot furnace"),
                ("mormon", (4, 18), "dew", "by them even as a dew before the sun"),
                ("ether", (15, 22), "man", "with anger, even as a man who is drunken with wine")]
W149_MOSIAH_TRIAL = [("mosiah", (2, 18)), ("mosiah", (4, 6)), ("mosiah", (4, 11)), ("mosiah", (4, 30))]


def calibrate_w147(get):
    """m23 for SEAM_W147 / SEAM_W149 (w147 (a), w149 (c); build order 6), on the live parse: every reading the rulings name"""
    state = _guard_snapshot()
    try:
        def readings(bk, cv):
            globals()["CURRENT_VERSE"] = sp.VERSE_TAG = f"{bk} {cv[0]}:{cv[1]}"
            lines, sents = get(bk, cv)
            v = Verse(lines, sents)
            out = []
            for s in sents:
                by, kids, span = sp._tree(s)
                for e, t in by.items():
                    if (t.form or "").lower() == "even":
                        rd = even_reading(e, by, kids, span)
                        if rd:
                            rd["tys"] = {ty for oo, ts, s_, i_ in v.cands if oo == v.off.get(id(t)) for ty in ts}
                            rd["head"] = (by[rd["k"]].form or "").lower()
                            out.append(rd)
            return out

        def one(bk, cv, head, want=None):
            hit = [r for r in readings(bk, cv) if r["head"] == head and (want is None or r["verdict"] in want)]
            assert hit, f"calibration: SEAM_W147 / W149 - {bk} {cv} has no even-phrase on '{head}'" + \
                        (f" read {want}" if want else "") + f": {[(r['head'], r['verdict']) for r in readings(bk, cv)]}"
            return hit[0]
        if W147:
            for bk, cv, head in W147_PARTICLE_S_C:      # w147 (a): the particle fills the goal / place slot
                r = one(bk, cv, head)
                assert r["verdict"] == "particle" and "S-c" in r["tys"], \
                    f"calibration: SEAM_W147 - {bk} {cv} '{head}' must be particle-filled with S-c: {r['verdict']} {r['tys']}"
            for (vk, head) in sorted(W147_EXTENT_REVIEW):   # the ruled extent / result cases: review, no S-c
                bk, c = vk.split()
                cv = tuple(int(x) for x in c.split(":"))
                r = one(bk, cv, head)
                assert r["verdict"] == "review-extent" and "S-c" not in r["tys"], \
                    f"calibration: SEAM_W147 - {vk} '{head}' must go to review without S-c: {r['verdict']} {r['tys']}"
            for bk, cv, head in W147_RANGE_NO_S_C:      # a range's second half opens no S-c
                r = one(bk, cv, head, ("range-verb", "range-noun"))
                assert "S-c" not in r["tys"], f"calibration: SEAM_W147 - {bk} {cv} '{head}' (a range's half) must lose S-c"
            # must-nots: w53's filled slot keeps S-c (Mosiah 18:9); a frequency idiom is no range (Alma 36:29); a recipient
            # then an extent fills nothing (Mormon 9:25); a noun-hung range is w130's, not a verb's (Ether 1:3, Hel 8:16)
            r = one("mosiah", (18, 9), "death")
            assert r["verdict"] == "filled" and "S-c" in r["tys"], f"calibration: SEAM_W147 - Mosiah 18:9 must stay S-c: {r}"
            r = one("alma", (36, 29), "day")
            assert not r["verdict"].startswith("range"), "calibration: SEAM_W147 - Alma 36:29 'from time to time' is no range"
            r = one("mormon", (9, 25), "ends")
            assert "S-c" not in r["tys"] and r["verdict"] != "particle", f"calibration: SEAM_W147 - Mormon 9:25 must open no S-c"
            # the fill test's own must-nots: a time phrase after a particle (Alma 23:5); an extent / result phrase after a
            # phrasal verb's particle (Alma 31:27) - and on the ruled extent cases it agrees except at Alma 29:16 (an adverb)
            for bk, cv, head in (("alma", (23, 5), "time"), ("alma", (31, 27), "greatness")):
                r = one(bk, cv, head)
                assert r["verdict"] != "particle" and "S-c" not in r["tys"], \
                    f"calibration: SEAM_W147 - {bk} {cv} '{head}' must get no S-c from the particle: {r['verdict']} {r['tys']}"
            for (vk, head) in sorted(W147_EXTENT_REVIEW):
                bk, c = vk.split()
                cv = tuple(int(x) for x in c.split(":"))
                globals()["CURRENT_VERSE"] = sp.VERSE_TAG = vk
                lines_, sents_ = get(bk, cv)
                fills = [w147_particle_fills(int(t.head), *sp._tree(s_)) for s_ in sents_ for t in s_
                         if (t.form or "").lower() == "even" and t.head and (sp._tree(s_)[0].get(int(t.head)).form or "").lower() == head]
                assert fills and fills[0] == (vk == "alma 29:16"), \
                    f"calibration: SEAM_W147 - the fill test alone must leave {vk} unfilled (Alma 29:16 alone excepted): {fills}"
            for bk, cv, head in (("ether", (1, 3), "tower"), ("helaman", (8, 16), "days")):
                assert one(bk, cv, head)["verdict"] == "range-noun", f"calibration: SEAM_W147 - {bk} {cv} is a noun-hung range"
        if W149:
            for bk, cv, head in W149_CLAUSE_FINAL:      # w149 (c): clause-final, empty slot, bare - joins under w130
                r = one(bk, cv, head)
                assert r["verdict"] == "empty" and r["bare"] and not r["interrupts"], \
                    f"calibration: SEAM_W149 - {bk} {cv} '{head}' must read clause-final empty-slot: {r['verdict']}"
            r = one("mosiah", (1, 3), "time")           # a18's shape: interrupting - a2's break stands
            assert r["verdict"] == "interrupting", f"calibration: SEAM_W149 - Mosiah 1:3 must read interrupting: {r['verdict']}"
            # atu-nlp-wiki 2bb4950: one subject with a conjoint predicate - the even ends one predicate of the pair, not the
            # clause (Mosiah 2:12 'spend my days … / even up to this time, / and have not sought'); Alma 44:12's next
            # conjunct has its own subject (two clauses), so it stays clause-final (asserted above)
            r = one("mosiah", (2, 12), "time")
            assert r["verdict"] == "interrupting", \
                f"calibration: SEAM_W149 - Mosiah 2:12 (a shared-subject predicate pair) must read interrupting: {r['verdict']}"
            r = one("mosiah", (15, 7), "death")         # the adjective's complement: refiled (N2)
            assert r["verdict"] == "adjcomp", f"calibration: SEAM_W149 - Mosiah 15:7 must read adjcomp: {r['verdict']}"
            # w155 (a): the four clause-final even as similes read 'simile' (Ether 15:22's relative is the noun phrase's own);
            # a clause "even as he was merciful" (Ether 13:7) is none. Each stays joined in both bands, and its line is the
            # published one: v5's line holding the simile is in the layout unchanged (2 Ne 27:3, on ud-fold-held, differs
            # from v5 elsewhere in the verse, so there the simile's own words are asserted on one line)
            if W155_SIMILE:
                v5_ = Path(__file__).resolve().parents[2] / "data/text-files/v5-published"
                for bk, cv, head, keep in W155_SIMILES:
                    r = one(bk, cv, head)
                    assert r["verdict"] == "simile", f"calibration: SEAM_W149 (w155 (a)) - {bk} {cv} '{head}' must read simile: {r['verdict']}"
                    txt_ = (v5_ / g._published_target(bk).name).read_text(encoding="utf-8").replace("\r\n", "\n")
                    pub_ = [x.strip() for x in txt_.split(f"\n{cv[0]}:{cv[1]}\n", 1)[1].split("\n\n")[0].splitlines() if x.strip()]
                    v5_line = next(x for x in pub_ if keep in x)
                    globals()["CURRENT_VERSE"] = sp.VERSE_TAG = f"{bk} {cv[0]}:{cv[1]}"
                    for band_ in BANDS:
                        out_ = [x.strip() for x in simulate(*get(bk, cv), band_)[0]]
                        assert any(keep in x for x in out_), \
                            f"calibration: SEAM_W149 (w155 (a)) - {bk} {cv} ({band_}) must keep '{keep}' joined ({out_})"
                        if (bk, cv) != ("2nephi", (27, 3)):
                            assert v5_line in out_, \
                                f"calibration: SEAM_W149 (w155 (a)) - {bk} {cv} ({band_}) must keep v5's line '{v5_line}' ({out_})"
                assert all(r["verdict"] != "simile" for r in readings("ether", (13, 7))), \
                    "calibration: SEAM_W149 (w155 (a)) - Ether 13:7 'even as he was merciful' is a clause, no simile"
            for bk, cv in W149_MOSIAH_TRIAL:            # the Mosiah trial's other a2 tags: reported, each
                rs = readings(bk, cv)
                print(f"calibration report: SEAM_W149 - {bk} {cv[0]}:{cv[1]}: " + (
                    "; ".join(f"even ... {r['head']}: {r['verdict']}{' (bare)' if r['bare'] else ''}"
                              f"{', its predicate goes on after it' if r['interrupts'] else ''}" for r in rs)
                    or "no even-phrase in this verse (nothing to test)"))
    finally:
        _guard_restore(state)


# SEAM_INPUT_GUARD's fixtures (design §5, re-audit N4 / N5), each asserted on its frozen tree (calibration-fixtures.json,
# frozen 2026-12-06 on the live parse); expected verdicts are for the read-aloud band, on the shipped flags. When a shipped
# switch or a parse fix changes one, the run says so: re-derive the fixture and record why - never drop it silently.
GUARD_MUST_FIND = [   # the nine unprotected SUBJ sites of the design (§2): detected, and the veto passes them
    ("ether 2:9", "possess it", "shall serve God", "pass: pure join"),
    ("ether 2:12", "possess it", "shall be free", "pass: pure join"),
    ("2nephi 24:18", "of the nations,", "yea, all of them", "pass: pure join"),
    ("3nephi 1:7", "who believed", "began to be", "pass: pure join"),
    ("alma 5:40", "whatsoever is good", "cometh from God", "pass: join + re-split"),
    ("alma 42:27", "whosoever will come", "may come", "pass: pure join"),
    ("helaman 9:36", "the matter save it", "were given", "pass: join + re-split"),   # V4b's S-a exemption (must-not)
    ("3nephi 18:25", "this commandment", "suffereth himself", "pass: pure join"),
    ("3nephi 23:3", "that he spake", "have been", "pass: pure join")]
GUARD_NO_CAND_MUST_NOT = [   # no candidate at the break, so SUBJ's detector runs there - and must not fire
    ("mosiah 26:32", "of his sins", "the same", "a dislocated topic resumed (S-f), not a subject cut"),
    ("3nephi 11:33", "is baptized,", "the same", "a dislocated topic resumed (S-f)"),
    ("1nephi 4:19", "own body;", "yea, even", "a1 / registry marker"),
    ("alma 7:18", "your brethren,", "even so", "a proportional frame"),
    ("3nephi 24:1", "his temple,", "even the messenger", "apposition"),
    ("alma 16:2", "of the land,", "even into", "RESTATE: w53 S-c (a candidate-list fix)"),
    ("helaman 4:7", "west sea,", "even unto the east", "RANGE: with the wiki"),
    ("ether 2:13", "brethren forth", "even to that", "held: the particle question with the wiki (w147)"),
    ("ether 2:7", "come forth", "even unto the land", "held: the particle question with the wiki (w147)")]
GUARD_BAR_MUST_NOT = [   # a candidate the engine's score bars: the guard never judges it (no tag joins). 3 Ne 12:22 replaces
    # 1 Ne 19:1 (switch-gate held, so it could not fail): SUBJ's own shape holds there, so only the candidate check stops it
    ("mosiah 27:31", "shall bow,", "and every tongue", False),
    ("3nephi 12:22", "Thou fool,", "shall be in danger", True)]
GUARD_VETO_FIXTURES = [   # forced trials (no tag joins these): the veto alone must give the verdict
    ("alma 10:17", "of their designs.", "But it came", "VETO V1"),
    ("alma 47:11", "to come down.", "And it came", "VETO V1"),
    ("1nephi 10:13", "he said", "it must needs", "VETO V2"),
    ("1nephi 11:27", "had spoken;", "and I also", "VETO V2"),
    ("2nephi 6:4", "unto you.", "And I speak", "REVIEW V4"),
    ("2nephi 6:4", "are to come;", "wherefore, I will", "VETO V4b"),
    ("mosiah 2:8", "from the tower;", "and they could", "VETO V4b"),
    ("1nephi 4:35", "the servant;", "and he promised", "VETO V6"),
    ("1nephi 4:35", "which I spake.", "Now Zoram", "VETO V6")]   # the re-audit's under-fire: must not join


GUARD_TRAIL_MUST_FIND = [   # w149 (c): clause-final, empty slot, bare - joins below the bound
    ("alma 27:27", "the faith of Christ,", "even unto the end."),
    ("alma 44:12", "smote it", "even to the earth,"),
    ("moroni 9:10", "torturing their bodies", "even unto death;")]
GUARD_RANGE_MUST_FIND = [   # w147 (a): a verb-hung range's second half joins below the bound (w122 (a))
    ("helaman 4:7", "from the west sea,", "even unto the east;"),
    ("helaman 6:29", "the beginning of man", "even down to this time."),
    ("3nephi 5:15", "Lehi left Jerusalem,", "even down until the present time.")]
GUARD_EVEN_MUST_NOT = [   # no join-default tag fires; each reads as named (the slot test's calibration, N3)
    ("mosiah 1:3", "in ignorance,", "even at this present time,", "interrupting"),   # a18's shape: a2's break stands
    ("mosiah 2:12", "in your service,", "even up to this time,", "interrupting"),    # one subject, a predicate pair (2bb4950)
    ("mosiah 15:7", "becoming subject", "even unto death,", "adjcomp"),             # N2: the adjective's complement
    ("alma 10:18", "upon your heads,", "even to the utter", "review-extent"),         # w147 (a): extent after a particle
    ("mosiah 4:11", "humble yourselves", "even in the depths", "unplaceable"),        # the slot list cannot place it
    ("alma 36:29", "from time to time", "even down to the present day", "empty"),     # an idiom, no range; has a dependent
    ("mosiah 4:30", "of our Lord,", "even unto the end of your lives,", "empty"),     # clause-final, but has a dependent
    ("helaman 8:16", "from his days", "even to the days of Abraham.", "range-noun"),  # w130's, no tag
    ("ether 2:7", "come forth", "even unto the land", "particle")]                     # S-c under W147: never judged


def _relayout(lines, offs):
    """the words of `lines` broken at exactly the alnum offsets `offs`"""
    cur, base, out = " ".join(lines), 0, []
    for o in sorted(offs):
        spl = sp_split(cur, o - base)
        assert spl is not None, f"_relayout: no word boundary at {o}"
        out.append(spl[0]); cur, base = spl[1], o
    return out + [cur]


class _GuardSkip(Exception):
    """a SEAM_INPUT_GUARD fixture an unshipped batch switch moved (reported, not asserted)"""


def _batch_on():
    """the default-off switches of the 2026-12-06 integration batch that are on in this run (never shipped: the input
    guard's frozen fixtures were derived without them)"""
    return [n for n, f in (("SEAM_SYLLABLE_BOUND", "SYLLABLE_BOUND"), ("SEAM_FRAME_JOIN", "FRAME_JOIN"), ("SEAM_W130", "W130"),
                           ("SEAM_W135", "W135"), ("SEAM_W142", "W142"), ("SEAM_W144", "W144"), ("SEAM_W146", "W146"), ("SEAM_W156", "W156"), ("SEAM_W164", "W164"),
                           ("SEAM_M119_SITE", "M119_SITE")) if globals().get(f)]


def _guard_check(ok, msg):
    """assert, except under a batch switch: there a failed fixture is a conflict note and the fixture is skipped"""
    if ok:
        return
    if _batch_on():
        print(f"calibration note: SEAM_INPUT_GUARD fixture conflict under {'+'.join(_batch_on())} (a finding for "
              f"atu-method, not a pass): {msg}")
        raise _GuardSkip(msg)
    raise AssertionError(msg)


def calibrate_input_guard(live_get):
    """m23 for SEAM_INPUT_GUARD: the detector's in-code assert fires when planted; every must-find, must-not and veto
    fixture holds on its frozen tree; a trial leaves no trace (review lists, report logs, scalar state); a trial runs with
    the guard off; Stan's ANCHORS_SPLIT lines come out unchanged. Under a batch switch (_batch_on) a moved fixture is a
    note, and a failure in the single-case checks after the loops stops the guard's calibration with a note."""
    state = _guard_snapshot()
    try:
        _calibrate_input_guard(live_get)
    except (AssertionError, _GuardSkip) as e:
        if not _batch_on():
            raise
        print(f"calibration note: SEAM_INPUT_GUARD calibration stopped under {'+'.join(_batch_on())} - the remaining guard "
              f"checks not run (a finding for atu-method, not a pass): {e}")
    finally:
        _guard_restore(state)


def _calibrate_input_guard(live_get):
    global GUARD_TRIAL, PAIR_SCORE_LIVE

    def site(key, end, start, band="oral", live=False):
        bk, c = key.split()
        cv = tuple(int(x) for x in c.split(":"))
        globals()["CURRENT_VERSE"] = sp.VERSE_TAG = key
        globals()["CURRENT_BAND"] = band
        lines, sents = live_get(bk, cv) if live else calib_fixture(bk, cv)
        L = _input_passes(list(lines), sents)
        k = next((k for k in range(1, len(L)) if L[k - 1].rstrip().endswith(end) and L[k].startswith(start)), None)
        _guard_check(k is not None, f"calibration: SEAM_INPUT_GUARD fixture {key} '{end} / {start}' is not an input break "
                                    f"after the input passes{' (live)' if live else ''} - re-derive the fixture")
        return L, sents, k

    def no_cand(L, sents, k):
        return not any(oo == _breaks(L)[k - 1] for oo, *_ in Verse(L, sents).cands)
    # (1) the no-candidate assert inside subj_cut fires when a call is planted at a candidate seam (re-audit N4)
    L, sents, k = site("ether 2:12", "possess it", "shall be free")
    v = Verse(L, sents)
    o_c = next(oo for oo, *_ in sorted(v.cands, key=lambda c: c[0]) if 0 < oo)
    pw = [x for x in v.toks(0, o_c) if x.upos != "PUNCT"]
    nw = [x for x in v.toks(o_c, len(al(" ".join(L)))) if x.upos != "PUNCT"]
    try:
        subj_cut(v, o_c, pw, nw)
        raise RuntimeError("planted")
    except AssertionError:
        pass
    except RuntimeError:
        raise AssertionError("calibration: SEAM_INPUT_GUARD - subj_cut called at a candidate seam must raise (planted call)")
    # (2) must-finds: detected at a no-candidate break, judged pass, with the expected shape of pass
    for key, end, start, want in GUARD_MUST_FIND:
        try:
            L, sents, k = site(key, end, start)
            _guard_check(no_cand(L, sents, k) and (k, _breaks(L)[k - 1], "SUBJ") in input_guard_sites(L, sents),
                         f"calibration: SEAM_INPUT_GUARD must-find {key} '{end} / {start}' - SUBJ must detect it")
            verdict, why, _o0, _oj = guard_judge(L, sents, "oral", k)
            _guard_check(verdict == want, f"calibration: SEAM_INPUT_GUARD must-find {key} must be '{want}', got '{verdict}' "
                                          f"({why}) - re-derive the fixture if a shipped switch changed it")
        except _GuardSkip:
            continue
        if key == "helaman 9:36":
            # V4b's S-a exemption: the span is over 25 counted words and within 35 syllables, so only the exemption keeps it
            m = re.search(r"span (\d+) words / (\d+) syllables", why)
            assert m and int(m[1]) > OUTER and int(m[2]) <= W102_SYL, \
                f"calibration: SEAM_INPUT_GUARD Hel 9:36 must sit in V4b's size window (so the S-a exemption is exercised): {why}"
        # the live verse: a changed verdict, or a protection, is a note (the reach report carries it), not a failure
        Ll, sl, kl = site(key, end, start, live=True)
        lv = guard_judge(Ll, sl, "oral", kl)[0] if (kl, _breaks(Ll)[kl - 1], "SUBJ") in input_guard_sites(Ll, sl) else "not detected"
        prot = guard_protected(key, "oral", Ll)
        if lv != want or prot:
            print(f"calibration note: SEAM_INPUT_GUARD must-find {key}: live verdict '{lv}'"
                  + (f", protected ({', '.join(prot)})" if prot else ""))
    # (3) no-candidate must-nots: the detector runs there (no candidate) and must not fire
    for key, end, start, why in GUARD_NO_CAND_MUST_NOT:
        try:
            L, sents, k = site(key, end, start)
        except _GuardSkip:
            continue
        if W147 and (key in ("ether 2:13", "ether 2:7") or not no_cand(L, sents, k)):
            # w147 (a) ruled: a slot filled by class, a direction particle included, is S-c - Ether 2:13 / 2:7 (the
            # particle), Alma 16:2 (RESTATE, which w53 already licensed): a candidate now, and it must be that S-c
            o_ = _breaks(L)[k - 1]
            assert any(oo == o_ and "S-c" in tys for oo, tys, *_ in Verse(L, sents).cands), \
                f"calibration: SEAM_W147 - {key} must carry S-c at '{end} / {start}'"
            continue
        assert no_cand(L, sents, k), f"calibration: SEAM_INPUT_GUARD must-not {key} sits at a candidate now - it cannot " \
                                     f"fail; re-derive it"
        assert not any(kk == k and t_ == "SUBJ" for kk, _o, t_ in input_guard_sites(L, sents)), \
            f"calibration: SEAM_INPUT_GUARD must-not {key} '{end} / {start}' ({why}) - SUBJ must not fire"
    # (4) bar must-nots: a candidate the score bars; the guard never judges it
    for key, end, start, shape in GUARD_BAR_MUST_NOT:
        try:
            L, sents, k = site(key, end, start)
        except _GuardSkip:
            continue
        st = [0] + _breaks(L) + [len(al(" ".join(L)))]
        v = Verse(L, sents)
        c = [(tys, s_, i_) for oo, tys, s_, i_ in v.cands if oo == st[k]]
        FORBID.clear()
        assert c and score(v, st[k - 1], st[k], st[k + 1], *c[0])[0] is None, \
            f"calibration: SEAM_INPUT_GUARD bar must-not {key} - the engine's bar no longer fires; re-derive it"
        if shape:
            pw = [x for x in v.toks(st[k - 1], st[k]) if x.upos != "PUNCT"]
            nw = [x for x in v.toks(st[k], st[k + 1]) if x.upos != "PUNCT"]
            assert _subj_shape(v, st[k], pw, nw), f"calibration: SEAM_INPUT_GUARD bar must-not {key} - SUBJ's shape must " \
                                                  f"hold there (else the must-not cannot fail)"
        assert not any(kk == k for kk, _o, _t in input_guard_sites(L, sents)), \
            f"calibration: SEAM_INPUT_GUARD bar must-not {key} '{end} / {start}' - the guard must not judge a candidate"
    # (5) the veto fixtures V1 - V6, as forced trials
    for key, end, start, want in GUARD_VETO_FIXTURES:
        try:
            L, sents, k = site(key, end, start)
            verdict, why, _o0, _oj = guard_judge(L, sents, "oral", k)
            _guard_check(verdict == want, f"calibration: SEAM_INPUT_GUARD veto fixture {key} '{end} / {start}' must be "
                                          f"'{want}', got '{verdict}' ({why}) - re-derive the fixture if a shipped switch "
                                          f"changed it")
        except _GuardSkip:
            continue
    # V3, planted (SEAM_G4 is not applied in V3, so its one corpus fire is gone): Ether 2:12's joined span re-split at the
    # barred 'whatsoever nation / shall possess it' (a relative that may define its noun) - and at a no-candidate point
    L, sents, k = site("ether 2:12", "possess it", "shall be free")
    st = [0] + _breaks(L) + [len(al(" ".join(L)))]
    out0 = guard_trial(L, sents, "oral")[0]
    B0 = set(_breaks(out0))
    assert {x for x in B0 if st[k - 1] < x < st[k + 1]} == {st[k]}, "calibration: SEAM_INPUT_GUARD V3 plant - Ether 2:12's " \
                                                                       "span must hold only the input break"
    v = Verse(L, sents)
    barred = []
    for oo, tys, s_, i_ in sorted(v.cands, key=lambda c: c[0]):
        FORBID.clear()
        if st[k - 1] < oo < st[k] and score(v, st[k - 1], oo, st[k + 1], tys, s_, i_)[0] is None:
            barred.append(oo)
    nocand = next(v.off[id(x)] for x in v.toks(st[k - 1], st[k]) if x.upos != "PUNCT" and v.off[id(x)] > st[k - 1]
                  and v.off[id(x)] not in {oo for oo, *_ in v.cands})
    assert barred, "calibration: SEAM_INPUT_GUARD V3 plant - Ether 2:12 must hold a barred candidate in the subject"
    for x in (barred[0], nocand):
        planted = _relayout(out0, (B0 - {st[k]}) | {x})
        verdict, why = guard_veto(L, sents, k, st[k], out0, planted, False)
        assert verdict == "VETO V3", f"calibration: SEAM_INPUT_GUARD V3 must veto a planted break at {x}: {verdict} ({why})"
    # V5, planted: the subset rule for a join-default tag (none is built) vetoes Hel 9:36's re-split; and passes a pure join
    L, sents, k = site("helaman 9:36", "the matter save it", "were given")
    assert guard_judge(L, sents, "oral", k, join_default=True)[0] == "VETO V5", \
        "calibration: SEAM_INPUT_GUARD V5 must veto a join-default join that adds a break (Hel 9:36, planted tag)"
    L, sents, k = site("ether 2:9", "possess it", "shall serve God")
    assert guard_judge(L, sents, "oral", k, join_default=True)[0] == "pass: pure join", \
        "calibration: SEAM_INPUT_GUARD V5 must pass a join-default join that only removes the break (Ether 2:9)"
    # (6) a trial leaves no trace: 2 Ne 6:4's V4 trial writes the verse onto the review list - gone afterwards - and every
    # module log, list and scalar is as it was
    L, sents, k = site("2nephi 6:4", "unto you.", "And I speak")
    before = _guard_snapshot()
    PAIR_SCORE_LIVE = False
    _out, _a, rev = guard_trial(L, sents, "oral", k)
    assert rev, "calibration: SEAM_INPUT_GUARD - 2 Ne 6:4's trial must write the review list (else the restore is untested)"
    assert ("2nephi 6:4", "oral") not in OUTER_REVIEW | W102_REVIEW and PAIR_SCORE_LIVE is False and not GUARD_TRIAL, \
        "calibration: SEAM_INPUT_GUARD - a trial leaked into the review list, PAIR_SCORE_LIVE or GUARD_TRIAL"
    PAIR_SCORE_LIVE = True
    moved = [x for x, saved in before[0] if (set(saved) != x if isinstance(x, set) else saved != x)]
    assert not moved, f"calibration: SEAM_INPUT_GUARD - a trial left rows in {len(moved)} module log(s) / list(s) / set(s)"
    # (7) re-entrancy: inside a trial the pass is off
    L, sents, k = site("ether 2:9", "possess it", "shall serve God")
    GUARD_TRIAL = True
    try:
        assert input_guard_join(list(L), sents, "oral") == L, "calibration: SEAM_INPUT_GUARD - the pass must be off in a trial"
    finally:
        GUARD_TRIAL = False
    assert input_guard_join(list(L), sents, "oral") != L or guard_protected("ether 2:9", "oral", L), \
        "calibration: SEAM_INPUT_GUARD - outside a trial the pass must join Ether 2:9 (unless V0 protects it)"
    # (8) Stan's lines: every ANCHORS_SPLIT verse comes out unchanged in both bands; 1 Ne 7:12 and 1 Ne 6:6 (engine-made
    # breaks, OUTER_BOUND_WORD_PROXY's) give the guard no site
    for (bk, cv) in ANCHORS_SPLIT:
        for band in BANDS:
            globals()["CURRENT_VERSE"] = sp.VERSE_TAG = f"{bk} {cv[0]}:{cv[1]}"
            lines, sents = live_get(bk, cv)
            on = simulate(list(lines), sents, band)[0]
            keep = set(INPUT_GUARD)
            INPUT_GUARD.clear()
            try:
                off = simulate(list(lines), sents, band)[0]
            finally:
                INPUT_GUARD.update(keep)
            assert on == off, f"calibration: SEAM_INPUT_GUARD changed Stan's ANCHORS_SPLIT verse {bk} {cv} ({band})"
    for bk, cv in (("1nephi", (7, 12)), ("1nephi", (6, 6))):
        globals()["CURRENT_VERSE"] = sp.VERSE_TAG = f"{bk} {cv[0]}:{cv[1]}"
        lines, sents = live_get(bk, cv)
        assert not input_guard_sites(_input_passes(list(lines), sents), sents), \
            f"calibration: SEAM_INPUT_GUARD - {bk} {cv}'s breaks are engine-made, not the guard's"
    # (9) TRAIL_BARE and RANGE (build order 6), on frozen trees: the planted assert; the must-finds join below the bound
    # (read-aloud); the must-nots are not tag sites; the slot test (N3) reads its filled, empty, particle and review cases
    if INPUT_GUARD & GUARD_JOIN_DEFAULT:
        L, sents, k = site("ether 2:12", "possess it", "shall be free")
        v = Verse(L, sents)
        o_c = next(oo for oo, *_ in sorted(v.cands, key=lambda c: c[0]) if 0 < oo)
        try:
            even_trail_cut(v, o_c, [x for x in v.toks(0, o_c) if x.upos != "PUNCT"],
                           [x for x in v.toks(o_c, len(al(" ".join(L)))) if x.upos != "PUNCT"])
            raise RuntimeError("planted")
        except AssertionError:
            pass
        except RuntimeError:
            raise AssertionError("calibration: SEAM_INPUT_GUARD - even_trail_cut at a candidate seam must raise (planted)")
        tagged = lambda L, sents, k, tag: any(kk == k and t_ == tag for kk, _o, t_ in input_guard_sites(L, sents))
        for tag, cases in (("TRAIL_BARE", GUARD_TRAIL_MUST_FIND), ("RANGE", GUARD_RANGE_MUST_FIND)):
            if tag not in INPUT_GUARD:
                continue
            for key, end, start in cases:
                L, sents, k = site(key, end, start)
                assert no_cand(L, sents, k) and tagged(L, sents, k, tag), \
                    f"calibration: SEAM_INPUT_GUARD {tag} must-find {key} '{end} / {start}' - not detected"
                verdict, why, _o0, _oj = guard_judge(L, sents, "oral", k, join_default=True)
                assert verdict == "pass: pure join", f"calibration: SEAM_INPUT_GUARD {tag} must-find {key} must join " \
                                                     f"(read-aloud): '{verdict}' ({why}) - re-derive if a shipped switch changed it"
        for key, end, start, want in GUARD_EVEN_MUST_NOT:
            L, sents, k = site(key, end, start)
            if no_cand(L, sents, k):
                GUARD_EVEN_LOG.clear()
                sites_ = input_guard_sites(L, sents)
                assert not any(kk == k and t_ in GUARD_JOIN_DEFAULT for kk, _o, t_ in sites_), \
                    f"calibration: SEAM_INPUT_GUARD must-not {key} '{end} / {start}' ({want}) - a join-default tag fired"
                got = [r[2] for r in GUARD_EVEN_LOG if r[1].endswith(" / " + L[k][:40])]
                assert got and got[0].split(",")[0].split(" ->")[0] == want, \
                    f"calibration: SEAM_INPUT_GUARD must-not {key} must read '{want}' (the slot test, N3): {got}"
            else:
                assert want in ("particle", "filled"), f"calibration: SEAM_INPUT_GUARD must-not {key} sits at a candidate"
    print(f"calibration: SEAM_INPUT_GUARD passed - planted detector assert; {len(GUARD_MUST_FIND)} must-finds; "
          f"{len(GUARD_NO_CAND_MUST_NOT)} no-candidate and {len(GUARD_BAR_MUST_NOT)} bar must-nots; {len(GUARD_VETO_FIXTURES)} "
          f"veto fixtures + V3 and V5 planted; trial restore and re-entrancy; {len(ANCHORS_SPLIT)} ANCHORS_SPLIT verses "
          f"unchanged in both bands" + (f"; TRAIL_BARE / RANGE: planted assert, {len(GUARD_TRAIL_MUST_FIND)} + "
                                        f"{len(GUARD_RANGE_MUST_FIND)} must-finds, {len(GUARD_EVEN_MUST_NOT)} slot-test must-nots"
                                        if INPUT_GUARD & GUARD_JOIN_DEFAULT else ""))


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    # argv[1] is the output directory; "--help" or a missing argument made a folder of that name
    # (atu-method's auditor, eee01f6)
    if len(sys.argv) < 2 or sys.argv[1].startswith("-"):
        print(__doc__); sys.exit(0 if len(sys.argv) > 1 else 2)
    out_dir = Path(sys.argv[1]); out_dir.mkdir(parents=True, exist_ok=True)
    sp.calibrate()
    cache = {}

    def load(book):
        if book not in cache:
            with contextlib.redirect_stderr(io.StringIO()):
                cache[book] = (sp.published(book), g.parse_book(book))
            apply_a61(book, cache[book][1])
        return cache[book]

    def get(book, cv):
        pub, p = load(book)
        return pub[cv], p.get(cv, [])
    # SEAM_REACH_MODE (reach reports only, never a publish): a calibration conflict is printed as a finding instead of
    # stopping the run, so a switch's reach can be measured where it collides with an existing must (w102 x M119 R4)
    try:
        calibrate_new(get)
    except AssertionError as e:
        if os.environ.get("SEAM_REACH_MODE", "0") != "1":
            raise
        print(f"REACH MODE - CALIBRATION CONFLICT (a finding, not a pass; later calibrations not run): {e}")
    # the fold re-gate's three switches: rows a calibration probe left (under whatever CURRENT_VERSE it set) are not the run's
    for log_ in (OUTER_REVIEW, OUTER_SHUT, OUTER_WHY, GAP_FLOOR_LOG, PARA_FRAME_LOG, PSEUDO_LOG, W157_LOG, W144_REVIEW,
                 W144_LOG, W146_LOG, FRAME_JOIN_LOG, FRAME_JOIN_INPUT, FRAME_DISPLACED, FRAME_WHETHER, W135_LOG,
                 W142_REACH, W142_REVIEW, W142_REVIEW_SITES, W130_SYL_LOG, W163_LOG, W146_REMNANT_SKIP):
        log_.clear()
    if "--anchors" in sys.argv:          # tuning: Stan's lines only
        print("\n".join(anchor_report(get)))
        for book, cv in list(ANCHORS_SPLIT):
            for band in BANDS:
                out, added = simulate(*get(book, cv), band)
                print(f"== {band} {book} {cv[0]}:{cv[1]}")
                for ln in out:
                    print("   ", ln[:150])
        return
    stats = {b: Counter() for b in BANDS}
    changed = {b: [] for b in BANDS}
    for book in (BOOKS or g.BOOKFILE):
        pub, p = load(book)
        for band in BANDS:
            body = []
            for cv, lines in pub.items():
                globals()["CURRENT_VERSE"] = sp.VERSE_TAG = f"{book} {cv[0]}:{cv[1]}"
                out, added = simulate(lines, p.get(cv, []), band)
                if W142:              # SEAM_W142: a review verb's object broken from its with-phrase - review (m41)
                    w142_review_check(out, p.get(cv, []), band)
                # w108 (b) (2): an interrupted predicate / postponed subject goes to review, its published lines kept (m41),
                # except where Stan licensed the resumption (Alma 41:2)
                if W108B and CURRENT_VERSE not in W108B_LICENSED and (CURRENT_VERSE in W108B_REVIEW_NAMED
                                                                      or w108b_candidates(p.get(cv, []))):
                    W108B_REVIEW.add((CURRENT_VERSE, band))
                body += [f"{cv[0]}:{cv[1]}"] + out + [""]
                st = stats[band]
                st["lines_before"] += len(lines); st["lines_after"] += len(out)
                st["words"] += sum(len(l.split()) for l in lines)
                st["over25_before"] += sum(len(l.split()) > 25 for l in lines)
                st["over25_after"] += sum(len(l.split()) > 25 for l in out)
                st["forced"] += sum(1 for _w, i in added if i and i[1] == "forced")
                if added:
                    changed[band].append({"ref": f"{book} {cv[0]}:{cv[1]}", "before": lines, "after": out,
                                          "breaks": [{"word": w, "strength": i[0] if i else None,
                                                      "forced": bool(i and i[1]), "why": i[2] if i else []} for w, i in added]})
            (out_dir / band).mkdir(exist_ok=True)
            (out_dir / band / g._published_target(book).name).write_text("\n".join(body) + "\n", encoding="utf-8")
        print(book, {b: len(changed[b]) for b in BANDS}, flush=True)
    for band in BANDS:
        (out_dir / f"changed-{band}.json").write_text(json.dumps(changed[band], indent=1, ensure_ascii=False), encoding="utf-8")
    summary = {b: dict(stats[b], verses_changed=len(changed[b]),
                       words_per_line_before=round(stats[b]["words"] / stats[b]["lines_before"], 1),
                       words_per_line_after=round(stats[b]["words"] / stats[b]["lines_after"], 1)) for b in BANDS}
    if LONE_WORD:
        (out_dir / "lone-words.txt").write_text("\n".join(f"{v}\t{w}" for v, w in sorted(LONE_LOG, key=str)) + "\n", encoding="utf-8")
        print(f"SEAM_LONE_WORD: {len(LONE_LOG)} lone conjunctive adverbs / one-word verbs logged (not barred)")
    if GEN_MOVE:           # every generator break moved to a licensed seam within two words
        moved = sorted({(v, a, b) for v, a, b in GEN_MOVED if v}, key=str)
        (out_dir / "gen-moved.txt").write_text("\n".join(f"{v}\t{a} -> {b}" for v, a, b in moved) + "\n", encoding="utf-8")
        print(f"SEAM_GEN_MOVE: {len(moved)} generator breaks moved, in {len({m[0] for m in moved})} verses")
    # A1: a chosen break the layout could not take (a dash-joined token, without SEAM_DASH_SPLIT) is never silent -
    # every run prints the count and writes the list (atu-method's audit of f0b07c3: Mosiah 10:12, 2 Ne 26:8 went unseen)
    drops = sorted({(v or "(calibration)", off, ln) for v, ln, off in SPLIT_DROPS}, key=str)
    (out_dir / "split-drops.txt").write_text("\n".join(f"{v}\t{off}\t{ln}" for v, off, ln in drops) + "\n", encoding="utf-8")
    # w102 (2): read-aloud verses kept for review (past the bound in an "it came to pass" verse) - publish_edition holds them
    # at their published lines (their layout is kept until Stan rules w103)
    (out_dir / "review-broad.txt").write_text("".join(f"{v}\n" for v, b in sorted(x for x in W102_REVIEW_BROAD if x[0]) if b == "oral"), encoding="utf-8")
    (out_dir / "review-held.txt").write_text("".join(f"{v}\n" for v, b in sorted(x for x in W102_REVIEW | W108B_REVIEW | OUTER_REVIEW
                                                                                  | {(r[0], r[1]) for r in FRAME_WHETHER}
                                                                                  | W142_REVIEW if x[0]) if b == "oral"), encoding="utf-8")
    if W135:
        rows = sorted({r for r in W135_LOG if r[0]}, key=str)
        (out_dir / "w135-log.txt").write_text("\n".join("\t".join(map(str, r)) for r in rows) + "\n", encoding="utf-8")
        print(f"SEAM_W135 (ratio {W135_RATIO:g}: infinitival join {W135_INF_JD:g} against -2, oral ceiling {W135_INF_CEIL} "
              f"against {W57D_PURPOSE_CEIL}): " + ", ".join(f"{k} {n}" for k, n in sorted(Counter(r[3] for r in rows).items()))
              + " (w135-log.txt; the run diff is the count of record)")
    if W142:
        rows = sorted({r for r in W142_REACH if r[0]}, key=str)
        (out_dir / "w142-reach.txt").write_text("\n".join("\t".join(r) for r in rows) + "\n", encoding="utf-8")
        rev = sorted({r for r in W142_REVIEW_SITES if r[0]}, key=str)
        (out_dir / "w142-review.txt").write_text("\n".join("\t".join(r) for r in rev) + "\n", encoding="utf-8")
        print(f"SEAM_W142: the with-object bar closed {len(rows)} seams in {len({r[0] for r in rows})} verses (w142-reach.txt); "
              f"review verbs: {len({r[0] for r in rev})} verses with a site, "
              f"{len({v for v, b in W142_REVIEW if v and b == 'oral'})} read-aloud verses broken there - review (w142-review.txt)")
    if OUTER_ATU:
        rows = sorted({v for v, b in OUTER_REVIEW if v and b == "oral"})
        (out_dir / "outer-review.txt").write_text("".join(f"{v}\n" for v in rows), encoding="utf-8")
        print(f"SEAM_OUTER_ATU: {len(rows)} verses with a read-aloud line past the bound and no complete-ATU seam (review, "
              f"layout kept; outer-review.txt); {len({x[:2] for x in OUTER_SHUT if x[0]})} verse-bands had a licensed seam shut")
    if FRAME_JOIN:
        rows = sorted({r for r in FRAME_JOIN_LOG if r[0]}, key=str)
        (out_dir / "frame-join.txt").write_text("\n".join("\t".join(r) for r in rows) + "\n", encoding="utf-8")
        inp = sorted({r for r in FRAME_JOIN_INPUT if r[0]}, key=str)
        (out_dir / "frame-join-input.txt").write_text("\n".join("\t".join(r) for r in inp) + "\n", encoding="utf-8")
        print(f"SEAM_FRAME_JOIN: the frame join scored at {len(rows)} seam-bands in {len({r[0] for r in rows})} verses "
              f"(frame-join.txt); {len(inp)} input breaks joined (frame-join-input.txt)")
        dis = sorted({r for r in FRAME_DISPLACED if r[0]}, key=str)
        (out_dir / "frame-displaced.txt").write_text("".join(f"{v}\t{b}\n" for v, b in dis), encoding="utf-8")
        print(f"SEAM_FRAME_JOIN displacement veto: {len(dis)} verse-bands took the closed-only layout (frame-displaced.txt)")
        wh = sorted({r for r in FRAME_WHETHER if r[0]}, key=str)
        (out_dir / "frame-whether.txt").write_text("".join(f"{v}\t{b}\t{h}\n" for v, b, h in wh), encoding="utf-8")
        print(f"SEAM_FRAME_JOIN: {len({r[0] for r in wh})} verses hold a whether-clause the parse hangs as an advcl - no frame, "
              f"sent to review (frame-whether.txt; ruling (6), a parse class)")
    if GAP_FLOOR:
        rows = sorted({r for r in GAP_FLOOR_LOG if r[0]}, key=str)
        (out_dir / "gap-floor.txt").write_text("\n".join("\t".join(r) for r in rows) + "\n", encoding="utf-8")
        print(f"SEAM_GAP_FLOOR: a single-remnant conjunct barred a seam at {len(rows)} sites in {len({r[0] for r in rows})} verses")
    if PARA_FRAME:
        rows = sorted({r for r in PARA_FRAME_LOG if r[0]}, key=str)
        (out_dir / "para-frame.txt").write_text("\n".join("\t".join(r) for r in rows) + "\n", encoding="utf-8")
        print(f"SEAM_PARA_FRAME: the parataxis speech-frame bar stood aside at {len(rows)} sites in {len({r[0] for r in rows})} verses")
    if PSEUDO_COORD:
        rows = sorted({r for r in PSEUDO_LOG if r[0]}, key=str)
        (out_dir / "pseudo-coord.txt").write_text("\n".join("\t".join(r) for r in rows) + "\n", encoding="utf-8")
        print(f"SEAM_PSEUDO_COORD: the pseudo-pair weight reached {len(rows)} seams in {len({r[0] for r in rows})} verses")
    if W157:
        rows = sorted({r for r in W157_LOG if r[0]}, key=str)
        (out_dir / "w157.txt").write_text("\n".join("\t".join(r) for r in rows) + "\n", encoding="utf-8")
        print(f"SEAM_W157: the restating corrective not ... but reached {len(rows)} seam-bands in {len({r[0] for r in rows})} "
              f"verses (w157.txt)")
    if W108B:
        (out_dir / "w108b-review.txt").write_text("".join(f"{v}\n" for v, b in sorted(x for x in W108B_REVIEW if x[0]) if b == "oral"),
                                                  encoding="utf-8")
        print(f"SEAM_W108B: {len({v for v, b in W108B_REVIEW if v and b == 'oral'})} verses to review (w108 (b) (2))")
    if W147:
        rows = sorted({r for r in W147_LOG if r[0]}, key=str)
        (out_dir / "w147.txt").write_text("\n".join("\t".join(r) for r in rows) + "\n", encoding="utf-8")
        print(f"SEAM_W147: {dict(Counter(r[1] for r in rows))} (w147.txt)")
    if INPUT_GUARD:
        # SEAM_INPUT_GUARD: every detector site with its verdict (input-guard.txt); the vetoed / review sites, whose published
        # lines are kept because the engine does not join, are the v3/v4 queue (m41): input-guard-review.txt
        rows = sorted({r for r in INPUT_GUARD_LOG if r[0]}, key=str)
        (out_dir / "input-guard.txt").write_text("\n".join("\t".join(r) for r in rows) + "\n", encoding="utf-8")
        queue = [r for r in rows if not r[4].startswith(("pass", "V0", "no-op"))]
        (out_dir / "input-guard-review.txt").write_text("\n".join("\t".join(r[:5]) for r in queue) + "\n", encoding="utf-8")
        verdicts = Counter((r[1], r[4].split(" (")[0].split(":")[0]) for r in rows)
        ev = sorted({r for r in GUARD_EVEN_LOG if r[0]}, key=str)
        (out_dir / "input-guard-even.txt").write_text("\n".join("\t".join(r) for r in ev) + "\n", encoding="utf-8")
        print(f"SEAM_INPUT_GUARD even-led no-candidate input breaks read: {len(ev)}, by reading "
              f"{dict(Counter(r[2].split(',')[0].split(' ->')[0] for r in ev))} (input-guard-even.txt; 'unplaceable' and "
              f"'review-extent' are the v3/v4 queue's, published lines kept)")
        print(f"SEAM_INPUT_GUARD ({','.join(sorted(INPUT_GUARD))}): {len({r[0] for r in rows})} verses with a detector site; "
              f"by band and verdict {dict(sorted(verdicts.items()))} (input-guard.txt; the v3/v4 queue: input-guard-review.txt, "
              f"{len(queue)} rows)")
    print(f"SPLIT_DROPS: {len(drops)} chosen breaks the layout could not take, in "
          f"{len({d[0] for d in drops})} verses:", sorted({d[0] for d in drops}) or "none")
    if G1:
        rows = sorted({r for r in G1_JOINED if r[0]}, key=str)
        (out_dir / "g1-joined-input.txt").write_text("\n".join(f"{v}\t{ln}" for v, ln in rows) + "\n", encoding="utf-8")
        print(f"SEAM_G1: {len(rows)} lone input lines joined to the clause they open (g1-joined-input.txt)")
    if LINEEND_LONE:
        rows = sorted({r for r in LINEEND_LONE_LOG if r[0]}, key=str)
        (out_dir / "lineend-lone.txt").write_text("\n".join("\t".join(r) for r in rows) + "\n", encoding="utf-8")
        print(f"SEAM_LINEEND_LONE: {len(rows)} input breaks changed ({sum(r[2] == 'move' for r in rows)} moved, "
              f"{sum(r[2] == 'join' for r in rows)} joined) in {len({r[0] for r in rows})} verses, both bands (lineend-lone.txt)")
    if W144:
        rows = sorted({r for r in W144_LOG if r[0]}, key=str)
        (out_dir / "w144-nested.txt").write_text("\n".join("\t".join(r) for r in rows) + "\n", encoding="utf-8")
        rev = sorted({r for r in W144_REVIEW if r[0]}, key=str)
        (out_dir / "w144-review.txt").write_text("\n".join("\t".join(r) for r in rev) + "\n", encoding="utf-8")
        print(f"SEAM_W144: {len(rows)} mixed chains nested by cue ({', '.join(f'{c} {sum(r[1] == c for r in rows)}' for c in ('correlative', 'opener', 'restatement'))}; "
              f"w144-nested.txt); {len(rev)} to review, read whole (w144-review.txt)")
    if W146:
        rows = sorted({r for r in W146_LOG if r[0]}, key=str)
        (out_dir / "w146.txt").write_text("\n".join("\t".join(r) for r in rows) + "\n", encoding="utf-8")
        print(f"SEAM_W146: {len(rows)} conjunct readings logged (w146.txt: complement / exclusion (1) / exclusion (2) / pair hold); "
              f"the remnant floor passed over {len({r for r in W146_REMNANT_SKIP if r[0]})} appended-clause lines: "
              f"{sorted({r for r in W146_REMNANT_SKIP if r[0]})}")
    if EVEN_SLOT:
        rows = sorted({r for r in EVEN_SLOT_LOG if r[0]}, key=str)
        (out_dir / "even-slot.txt").write_text("\n".join("\t".join(r) for r in rows) + "\n", encoding="utf-8")
        held_ = sorted({r for r in W147_HELD_LOG if r[0]}, key=str)
        (out_dir / "w147-held.txt").write_text("\n".join("\t".join(r) for r in held_) + "\n", encoding="utf-8")
        print(f"SEAM_EVEN_SLOT: the same-role test typed {len(rows)} even-phrases S-c in {len({r[0] for r in rows})} verses "
              f"(even-slot.txt); w130 kept {len(held_)} w147 shapes out (w147-held.txt; only with SEAM_W130)")
    if W130:
        rows = sorted({r for r in W130_SYL_LOG if r[0]}, key=str)
        (out_dir / "w130-syllable-bound.txt").write_text("\n".join("\t".join(r) for r in rows) + "\n", encoding="utf-8")
        print(f"SEAM_W130: {len(rows)} joins on a span past the 25-word proxy but within 35 syllables, in "
              f"{len({r[0] for r in rows})} verses (w130-syllable-bound.txt; w152 (a); SEAM_SYLLABLE_BOUND={'1' if SYLLABLE_BOUND else '0'})")
        rows = sorted({r for r in W163_LOG if r[0]}, key=str)
        (out_dir / "w163-released.txt").write_text("\n".join("\t".join(r + (("w163",) if r[0] in W163_FLAGGED else ()))
                                                              for r in rows) + "\n", encoding="utf-8")
        print(f"SEAM_W130 / w163 (a): {len(rows)} seam joins in {len({r[0] for r in rows})} verses the retired any-a/an blocker "
              f"would have refused ({len({r[0] for r in rows} & W163_FLAGGED)} of w163's named verses; w163-released.txt)")
    if W156:
        rows = sorted({r for r in W156_LOG if r[0]}, key=str)
        (out_dir / "w156-sites.txt").write_text("\n".join("\t".join(r) for r in rows) + "\n", encoding="utf-8")
        freed = sorted({r for r in W156_FREED if r[0]}, key=str)
        print(f"SEAM_W156: the degree-correlative weight reached {len(rows)} seam-scorings in {len({r[0] for r in rows})} verses "
              f"(w156-sites.txt); {len(freed)} verse-bands kept a within-bound line from the 25-word proxy's forced split")
    if W164:
        rows = sorted({r for r in W164_LOG if r[0]}, key=str)
        (out_dir / "w164-sites.txt").write_text("\n".join("\t".join(r) for r in rows) + "\n", encoding="utf-8")
        print(f"SEAM_W164: the prepositional-object list fired at {len(rows)} seam-scorings in {len({r[0] for r in rows})} "
              f"verses (bars {sum(r[2] == 'bar' for r in rows)}, weights {sum(r[2] == 'weight' for r in rows)}; w164-sites.txt)")
    if M119_SITE:
        rows = sorted({r for r in M119_SITE_LOG if r[0]}, key=str)
        (out_dir / "m119-site.txt").write_text("\n".join("\t".join(r) for r in rows) + "\n", encoding="utf-8")
        print(f"SEAM_M119_SITE: the fixed tests changed {len(rows)} m119 verdicts in {len({r[0] for r in rows})} verses "
              f"(m119-site.txt); held at its join: {', '.join(sorted(M119_SITE_HELD))}")
    if W156:
        rows = sorted({r for r in W156_ADJ_ASIDE if r[0]}, key=str)
        (out_dir / "w156-adj-aside.txt").write_text("\n".join("\t".join(r) for r in rows) + "\n", encoding="utf-8")
        print(f"SEAM_W156: the adjective-complement bar stood aside for so / such … that at {len(rows)} seam-scorings in "
              f"{len({r[0] for r in rows})} verses (w156-adj-aside.txt)")
    if TITLE_NAME:
        rows = sorted({r for r in TITLE_NAME_REACH if r[0]}, key=str)
        (out_dir / "title-name-reach.txt").write_text("\n".join("\t".join(r) for r in rows) + "\n", encoding="utf-8")
        print(f"SEAM_TITLE_NAME reach: the bar fired at {len(rows)} seams in {len({r[0] for r in rows})} verses")
    if DO_AS:
        rows = sorted({r for r in DO_AS_REACH if r[0]}, key=str)
        (out_dir / "do-as-reach.txt").write_text("\n".join("\t".join(r) for r in rows) + "\n", encoding="utf-8")
        rev = sorted({r for r in DO_AS_REVIEW if r[0]}, key=str)
        (out_dir / "do-as-review.txt").write_text("\n".join("\t".join(r) for r in rev) + "\n", encoding="utf-8")
        print(f"SEAM_DO_AS reach: barred {len(rows)} seams in {len({r[0] for r in rows})} verses; "
              f"{len(rev)} 'do / according to' sites left for review")
    if HEAVY_PAIR:
        rows = sorted({r for r in HEAVY_PAIR_REACH if r[0]}, key=str)
        (out_dir / "heavy-pair-reach.txt").write_text("\n".join("\t".join(r) for r in rows) + "\n", encoding="utf-8")
        print(f"SEAM_HEAVY_PAIR reach: m127 opened {len(rows)} subject-pair seams in {len({r[0] for r in rows})} verses")
    if _w79("appos"):
        rows = sorted({r for r in sp.W79_APPOS_LOG if r[0]}, key=str)
        (out_dir / "w79-appos.txt").write_text("\n".join("\t".join(r) for r in rows) + "\n", encoding="utf-8")
        print(f"SEAM_W79 appos: {sum(r[-1] == 'no S-c' for r in rows)} restrictive appositions opened no S-c; "
              f"{sum(r[-1] != 'no S-c' for r in rows)} 'my father Lehi' kept open (listed in w79-appos.txt)")
    if SA_DEFAULT:
        (out_dir / "sa-default.txt").write_text("\n".join(f"{v}\t{b}\t{o}" for v, b, o in sorted(SA_LOG, key=str)) + "\n", encoding="utf-8")
        print(f"SEAM_SA_DEFAULT ({','.join(sorted(SA_PARTS))}): {len(SA_LOG)} S-a breaks taken that the threshold refused "
              f"(any layout round; the run diff is the count of record)")
    if ELLIPSIS:
        print("SEAM_ELLIPSIS: an elliptical conjunct's adjunct opened S-h in", sorted({v[0] for v in ELLIPSIS_LOG if v[0]}) or "no verse")
    if REL_END:
        (out_dir / "rel-end.txt").write_text("\n".join(f"{v}\t{b}" for v, b in sorted(REL_END_LOG, key=str)) + "\n", encoding="utf-8")
        print(f"SEAM_REL_END: a relative's end took the line from a seam inside it {len(REL_END_LOG)} times")
    if SHARED_OBJ:
        print("SEAM_SHARED_OBJ: a relativized object stopped the bar in", sorted({v for v in OBJ_GAP_LOG if v}) or "no verse")
    if PURPOSE_EXEMPT:     # every verse where the SAYKNOW complement bar met a that + may/might purpose clause
        seen = sorted({v for v, _ in PURPOSE_BAR_LOG if v})
        (out_dir / "purpose-exempt.txt").write_text("\n".join(seen) + "\n", encoding="utf-8")
        print(f"SEAM_PURPOSE_EXEMPT: the complement bar met a purpose clause in {len(seen)} verses")
    if QUOTE:      # SEAM_QUOTE: every lift the corpus run made, by the quote root's relation (atu-method's report)
        from collections import Counter as _C
        lifts = dict(LIFTS)
        (out_dir / "quote-lifts.txt").write_text("\n".join(
            f"{k[0]}\tframe {v[0]} (t{k[1]})\tquote root t{k[2]} {v[1]}" for k, v in sorted(lifts.items(), key=str)) + "\n",
            encoding="utf-8")
        print(f"SEAM_QUOTE lifts: {len(lifts)}; by quote-root relation:", dict(_C(v[1] for v in lifts.values())))
    if W115A:
        # atu-method 2026-12-05: every bare 'be' + plural subject the wish test catches (archaic indicative "these be"), listed
        (out_dir / "w115a-wish-plural.txt").write_text("\n".join(f"{v}\t{s}" for v, s in sorted(W115A_WISH_LOG, key=str)) + "\n",
                                                       encoding="utf-8")
        print(f"SEAM_W115A wish test, bare 'be' with a plural subject: {len(W115A_WISH_LOG)} (w115a-wish-plural.txt)")
    if os.environ.get("SEAM_L2_OVERLAY"):
        (out_dir / "l2-stale.txt").write_text(chr(10).join(L2_STALE) + chr(10), encoding="utf-8")
        print(f"SEAM_L2_OVERLAY: {len(L2_STALE)} entries skipped as made on another base (l2-stale.txt)")
    anchors = anchor_report(get)
    (out_dir / "summary.json").write_text(json.dumps({"bands": summary, "anchors": anchors, "asides": ASIDE_LOG}, indent=1), encoding="utf-8")
    (out_dir / "sh-suppressed.txt").write_text("\n".join(sorted(SH_SUPPRESSED)) + "\n", encoding="utf-8")
    (out_dir / "part-review.txt").write_text("\n".join(sorted(PART_REVIEW_LIST)) + "\n", encoding="utf-8")
    print("asides (class 1 vii):", ASIDE_LOG, "| S-h held by the verb list (review):", len(SH_SUPPRESSED))
    print(json.dumps(summary, indent=1))
    print("\n".join(anchors))


if __name__ == "__main__":
    main()
