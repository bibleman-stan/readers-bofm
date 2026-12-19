#!/usr/bin/env python3
"""
Validate Rule 17 (Complement Integrity) across the BofM corpus.

Rule 17: A governing verb keeps its clausal complement on the same line when
the verb's predication is semantically incomplete without that complement.

Verb classes covered:
- Causative: cause(d), suffer(ed), permit(ted), command(ed), grant(ed)
- Aspectual: begin/began, cease(d), continue(d)
- Speech (indirect discourse): say/said/saith/sayest/spake/spoken, declare(d),
  testify/testified, swear/swore/sware, proclaim(ed), tell/told, confess(ed),
  rehearse(d), preach(ed), answer(ed)
- Cognition: know/knew/knoweth/knowest, believe(d)/believeth/believest,
  perceive(d), remember(ed), understand/understood/understandeth, hear/heard
- Volition: wish/wished, desire(d)/desireth/desirest, hope(d), long(ed),
  trust(ed), pray(ed)
- FEF extraposition: handled separately (it was X to Y pattern)

Output: lines in v2-mine files where a governing verb + intervening object ends
with comma on line N, and line N+1 begins with "that " — flag as Rule 17
merge candidates. Exception filters applied to reduce false positives.
A cognition verb whose first content clause is on its own line is not flagged: the "that"
line is a later coordinated member, FW-BAR-COMP's S-b seam (atu-method 2026-12-07; Exception 7).
A verb of saying (seam_sim's W121_SAYING class) whose "that" line makes a joined line past about
20 words is not flagged: w313 (2) (b) / a95, weighed, never forced (SEAM_W121; Exception 8).
calibrate() runs first and refuses to report on failure (m23).

Exit code: 0 if zero violations, 1 if violations found.

Usage:
    python3 validate_rule_17_complement_integrity.py
    python3 validate_rule_17_complement_integrity.py --verbose
"""

import argparse
import re
import sys
from pathlib import Path

# Governing verbs — lowercase, match whole word at end of line (before comma)
CAUSATIVE_VERBS = {
    "cause", "caused", "causeth",
    "suffer", "suffered", "suffereth",
    "permit", "permitted",
    "command", "commanded", "commandeth",
    "grant", "granted", "granteth",
}

ASPECTUAL_VERBS = {
    "began", "begin", "beginneth",
    "cease", "ceased", "ceaseth",
    "continue", "continued", "continueth",
}

SPEECH_VERBS = {
    "say", "said", "saith", "sayest", "saying",
    "spake", "spoken", "speak", "speakest", "speaketh",
    "declare", "declared", "declareth",
    "testify", "testified", "testifieth",
    "swear", "swore", "sware",
    "proclaim", "proclaimed",
    "tell", "told", "telleth",
    "confess", "confessed", "confesseth",
    "rehearse", "rehearsed",
    "preach", "preached", "preacheth",
    "answer", "answered", "answereth",
    "cry", "cried", "crieth",  # prophetic-cry sense
}

COGNITION_VERBS = {
    "know", "knew", "known", "knoweth", "knowest",
    "believe", "believed", "believeth", "believest",
    "perceive", "perceived", "perceiveth",
    "remember", "remembered", "remembereth", "rememberest",
    "understand", "understood", "understandeth",
    "hear", "heard", "heareth",
    "see", "saw", "seen", "seeth",  # cognitive sense only — filtered
    "suppose", "supposed", "supposeth",
    "imagine", "imagined",
    "forget", "forgat", "forgotten",
    "think", "thought", "thinketh",
}

VOLITION_VERBS = {
    "wish", "wished", "wisheth",
    "desire", "desired", "desireth", "desirest",
    "hope", "hoped",
    "long", "longed",
    "trust", "trusted",
    "pray", "prayed", "prayeth", "prayest",
    "seek", "sought", "seeketh",
}

ALL_GOVERNING_VERBS = (
    CAUSATIVE_VERBS | ASPECTUAL_VERBS | SPEECH_VERBS | COGNITION_VERBS | VOLITION_VERBS
)

# Exception filters — these indicate the "that" should STAY split

# AICTP formula (Rule 16): "it came to pass that" — break preserved
AICTP_RE = re.compile(
    r"\b(?:it (?:came|shall come|had come) to pass|as it happened)\b", re.IGNORECASE
)

# Purpose clause (Rule 7): "that they might / that ye may / that the curse might / that X should be"
# Broadened 2026-04-27 to catch noun-subject purpose clauses + broader modal list.
PURPOSE_RE = re.compile(
    r"^that\s+"
    # Subject: pronoun OR noun-phrase up to ~5 words before the modal
    r"(?:"
    r"(?:they|ye|he|she|we|you|I|it|thou|all|none|whoso|whosoever|none|some|those|these)"
    r"|(?:(?:the|a|an|my|thy|his|her|their|our|your|this|that|these|those|much|all|any|no)\s+)?"
    r"(?:[a-zA-Z][\w'-]*(?:\s+(?:and|of|in|to|the|a|an|my|thy|his|her|their|our|your)\s+[a-zA-Z][\w'-]*)*\s+){1,5}?"
    r")"
    # Modals: modern + archaic 2nd-person -est forms
    r"(?:might|may|should|would|could|must|shall|will|wilt|shalt|canst|cans|mayst|mayest|mightest|wouldst|wouldest|shouldst|shouldest|couldst|couldest)\s+(?:not\s+)?\b",
    re.IGNORECASE,
)

# "That is" appositive resumption — "well did he say that... that is, if..."
THAT_IS_APPOSITIVE_RE = re.compile(r"^that\s+is\s*,", re.IGNORECASE)

# Resumptive-that after intervening "if"-clause: prior line ends with comma
# after an if-protasis content; next line opens with "that" resuming the
# main complement. E.g., "thou hast said, that if ye do X, / that thou wilt Y"
RESUMPTIVE_AFTER_IF_RE = re.compile(r"\bif\b[^,]+,\s*$", re.IGNORECASE)

# "So X that Y" result clause — "so great was their fear that they fell to the earth"
# Result clauses are not purpose but mimic the pattern; they're not Rule 17 territory either.
SO_RESULT_RE = re.compile(
    r"\bso\s+(?:great|long|much|many|sore|exceeding|exceedingly|that|fast|loud|terrible|fierce)\b",
    re.IGNORECASE,
)

# Meta-announcement (BE-verb copular + predicate noun + "that"):
# Trigger is BE-verb on prior line. Check: does prior line's main verb resolve
# to a form of BE followed by a predicate noun?
META_BE_COPULA_RE = re.compile(
    r"\b(?:is|was|are|were|be|been|being|am)\s+(?:the|a|an|my|his|her|their|our|your|this|these|that|those|[A-Z])",
    re.IGNORECASE,
)

# Recitativum direct divine speech: "saith the Lord..., that [first-person]"
# Check: prior line has "saith the Lord/God/Lamb/Holy One/prophet" + first-person
# content on current line ("I will", "I know", "I have", "my", etc.)
DIVINE_SAITH_RE = re.compile(
    r"\bsaith\s+(?:the\s+)?(?:Lord|God|Lamb|Holy One|prophet)", re.IGNORECASE
)
FIRST_PERSON_DIVINE_RE = re.compile(r"^that\s+I\b", re.IGNORECASE)

# Relative-clause containment: if the final governing-verb-candidate is inside
# a relative clause ("that which has been spoken," "which he did say"), it's
# not the main predicate. Heuristic: line contains "that which has been" or
# "which has been" or "which was" before the final verb.
VERB_IN_RELATIVE_RE = re.compile(
    r"\b(?:that which|which) (?:has|have|had|was|were|is|are) been\b",
    re.IGNORECASE,
)

# Aspectual filter: "began/ceased/continued" alone is a finite verb
# ("the world began"), not aspectual. Aspectual construction requires "to V"
# or "V-ing" on same line. If "began to/ceased to/continued to" is present on
# line, it's aspectual; bare "began" at line end without "to" is finite.
ASPECTUAL_FOLLOWED_BY_TO_RE = re.compile(
    r"\b(?:began|begin|beginneth|cease|ceased|ceaseth|continue|continued|continueth)\s+to\b",
    re.IGNORECASE,
)


def tokenize_last_verb(line: str) -> str | None:
    """Extract the last governing verb from a line. Scans the whole line, not
    just the last word — handles cases like 'I rejoice exceedingly' where an
    adverb follows the verb. Filters NP-context false positives where the
    candidate is preceded by a determiner (their fear, the fear, etc.)."""
    found = last_verb_at(line)
    return found[1] if found else None


def last_verb_at(line: str) -> tuple[int, str] | None:
    """(word index, verb) of tokenize_last_verb's verb, the index into line.split()."""
    stripped = line.rstrip().rstrip(",.;:!?\"'")
    words = stripped.split()
    if not words:
        return None

    # Walk from rightmost word back; find last governing-verb-candidate
    # whose preceding word is NOT a determiner (those would make it a noun).
    DETERMINERS = {
        "the", "a", "an", "my", "thy", "his", "her", "their", "our", "your",
        "this", "that", "these", "those", "much", "great", "any", "all",
        "no", "some", "every", "such", "exceeding", "exceedingly",
    }
    for i in range(len(words) - 1, -1, -1):
        candidate = re.sub(r"[^\w]", "", words[i].lower())
        if candidate not in ALL_GOVERNING_VERBS:
            continue
        # Check preceding word — if determiner-class, it's a noun, skip.
        if i > 0:
            prev = re.sub(r"[^\w]", "", words[i - 1].lower())
            if prev in DETERMINERS:
                continue
        return i, candidate
    return None


# -------------------------------------------------------------------------
# Coordinated content clauses (atu-method 2026-12-07, ruled canon). FW-BAR-COMP (atu-method
# 1-method/framework.md), verbatim: "A break between coordinated complements, with the first kept
# on its head's line, is an S-b seam, not a cut of the head from its complement." This validator
# flagged ANY cognition verb whose line ends before a "that" line (the pre-canon reading), so it
# flagged the second content clause of "I perceive that ye are weak, / that ye cannot understand
# ..." (3 Ne 17:2). Now a cognition verb is flagged only when NO content clause of it is on its own
# line. Text-only test: the word right after the verb opens a content clause (a content-clause mark
# or a wh-word). Anything between verb and opener ("making known unto the people what ...") does
# not count, so such a line is still flagged: the test errs toward flagging.
# -------------------------------------------------------------------------
CONTENT_OPENERS = {
    "that", "whether", "if",                                   # FW-BAR-COMP's content-clause marks
    "how", "what", "why", "where", "when", "who", "whom", "whose", "which", "whither", "whence",
}


def content_clause_on_verb_line(line: str) -> bool:
    """True when the word right after the line's governing verb opens a content clause, i.e. the
    verb's first content clause is on the verb's own line."""
    found = last_verb_at(line)
    if not found:
        return False
    words = line.split()
    i = found[0]
    if i + 1 >= len(words):
        return False
    return re.sub(r"[^\w]", "", words[i + 1].lower()) in CONTENT_OPENERS


# -------------------------------------------------------------------------
# Indirect speech after a verb of saying: weighed by length, never forced (Exception 8). atu-nlp-wiki w313 (2) (b)
# (Stan 2026-12-13), as readers-bofm a95 (Stan 2026-12-15) calibrates it; atu-method 1-method/framework.md l.125,
# verbatim: "*Verbs of saying*, the frame of indirect speech ("I say unto you [that] …", an indirect question or
# request): a short content clause joins; a long one may release at its *that* or *whether*, under a heavy
# join-default weighed by length (w121 (b), restored for this class only by w313 (2) (b)). **How long is long**
# (readers-bofm a95, Stan 2026-12-15: "this seems like a good 'rule of thumb'", "line only"): the content clause
# stays with its verb of saying while the whole joined line is about 20 words or fewer; past about 20 the break is
# weighed, never forced." w313's own row (atu-nlp-wiki wiki-decision-log.md), verbatim: "(2)(b) after a verb of
# saying, a long content clause may break before its *that* / *whether*: w121 (b)'s weighted release is restored for
# verbs of saying only, amending w282 (a) and making an exception to FW-COMPLETE (w254) for this class." and, from its
# a95 calibration: "(2)(b)'s release is weighed around a joined line of about 20 words: a weighed default, never a
# forced cut". Shipped as SEAM_W121 (c7273f8). So a split at a verb of saying's "that" whose joined line
# passes 20 words is a split the weight may take: conformant. A joined line of 20 or fewer stays a violation (the
# clause stays), and so does every verb outside the class: the class is the engine's own, seam_sim.py W121_SAYING
# (speak and read are out: Halliday's "talking" type, and the reader is not the Sayer), checked against seam_sim.py
# in calibrate(). Below, the validator's own verb forms whose lemma is in that class. The joined line is the verb's
# line and the "that" line joined, counted as seam_sim's _w17x_words counts (words with their end punctuation
# stripped; an opening "And it came to pass" frame not counted).
# -------------------------------------------------------------------------
W313_SAYING_FORMS = {
    "say": {"say", "said", "saith", "sayest", "saying"},
    "cry": {"cry", "cried", "crieth"},
    "answer": {"answer", "answered", "answereth"},
    "declare": {"declare", "declared", "declareth"},
    "testify": {"testify", "testified", "testifieth"},
    "tell": {"tell", "told", "telleth"},
    "command": {"command", "commanded", "commandeth"},
    "swear": {"swear", "swore", "sware"},
    "pray": {"pray", "prayed", "prayeth", "prayest"},
    "preach": {"preach", "preached", "preacheth"},
    "proclaim": {"proclaim", "proclaimed"},
}
W313_FORM_LEMMA = {f: lem for lem, fs in W313_SAYING_FORMS.items() for f in fs}
PP_SAY_WORDS = 20      # seam_sim.py PP_SAY_WORDS (a95: "about 20 words or fewer"; passing it is more than 20)
_FRAME_LEAD = {"and", "but", "now", "for", "yea", "o"}


def joined_words(line: str, next_line: str) -> int:
    """The joined line's words, as seam_sim's _w17x_words counts them."""
    ws = [x for x in (re.sub(r"^[^A-Za-z]+|[^A-Za-z]+$", "", w) for w in (line + " " + next_line).split()) if x]
    k = 0
    while k < len(ws) and ws[k].lower() in _FRAME_LEAD:
        k += 1
    low = [w.lower() for w in ws[k:k + 5]]
    if low[:4] == ["it", "came", "to", "pass"]:
        return len(ws) - (k + 4)
    if low[:5] == ["it", "shall", "come", "to", "pass"]:
        return len(ws) - (k + 5)
    return len(ws)


def is_w313_weighed_release(verb: str, line: str, next_line: str) -> bool:
    """Exception 8: a verb of saying's content clause on its own "that" line, the joined line past 20 words."""
    return verb in W313_FORM_LEMMA and joined_words(line, next_line) > PP_SAY_WORDS


def is_purpose_clause(line: str) -> bool:
    """Detect purpose clauses ('that they might', 'that ye may', 'that the
    curse might be taken', etc.). Also catches result clauses ('so great...
    that they fell') via SO_RESULT_RE on the prior line."""
    return bool(PURPOSE_RE.match(line.lstrip()))


def is_so_result_clause(prior_line: str) -> bool:
    """Detect 'so X that Y' result clauses where the prior line has 'so + adjective'."""
    return bool(SO_RESULT_RE.search(prior_line))


def is_that_is_appositive(line: str) -> bool:
    """Detect 'that is, ...' appositive resumption."""
    return bool(THAT_IS_APPOSITIVE_RE.match(line.lstrip()))


def is_resumptive_after_if(prior_line: str) -> bool:
    """Detect resumptive-that pattern after an intervening 'if'-clause:
    prior line ends with an if-protasis; current that-line is the main
    complement resumption."""
    return bool(RESUMPTIVE_AFTER_IF_RE.search(prior_line))


def is_aictp(line: str) -> bool:
    """Detect AICTP formula."""
    return bool(AICTP_RE.search(line))


def is_meta_announcement(prior_line: str) -> bool:
    """Detect BE-verb copular construction suggesting meta-announcement."""
    return bool(META_BE_COPULA_RE.search(prior_line))


def is_divine_recitativum(prior_line: str, that_line: str) -> bool:
    """Detect 'saith the Lord, that I [first-person divine]' recitativum pattern."""
    return bool(DIVINE_SAITH_RE.search(prior_line)) and bool(
        FIRST_PERSON_DIVINE_RE.match(that_line.lstrip())
    )


def is_direct_discourse_intro(prior_line: str) -> bool:
    """Detect direct discourse with colon or 'saying:'."""
    stripped = prior_line.rstrip()
    return stripped.endswith(":") or stripped.endswith("saying,")


def verb_class(verb: str) -> str:
    """Classify a verb by its Rule 17 class."""
    if verb in CAUSATIVE_VERBS:
        return "causative"
    if verb in ASPECTUAL_VERBS:
        return "aspectual"
    if verb in SPEECH_VERBS:
        return "speech"
    if verb in COGNITION_VERBS:
        return "cognition"
    if verb in VOLITION_VERBS:
        return "volition"
    return "unknown"


def scan_file(path: Path, verbose: bool = False) -> list[dict]:
    """Scan one v2-mine file for Rule 17 violations."""
    return scan_lines(path.read_text(encoding="utf-8").splitlines(), path.name, verbose)


def scan_lines(lines: list[str], name: str = "<lines>", verbose: bool = False,
               sb_release: bool = True, w313_release: bool = True) -> list[dict]:
    """Rule 17 violations in a list of published lines (verse markers included).
    sb_release=False turns off Exception 7, w313_release=False Exception 8 (calibration uses them to show a
    must-not is reached)."""
    violations = []

    for i in range(len(lines) - 1):
        line = lines[i]
        next_line = lines[i + 1]

        # Skip blank lines and verse-number lines
        if not line.strip() or re.match(r"^\d+:\d+$", line.strip()):
            continue

        # Must end with comma (indirect discourse signal)
        if not line.rstrip().endswith(","):
            continue

        # Must have a governing verb at line end
        verb = tokenize_last_verb(line)
        if not verb:
            continue

        # Next line must start with "that "
        if not next_line.lstrip().lower().startswith("that "):
            continue

        # Apply exception filters
        reason_to_skip = None
        cls = verb_class(verb)

        # Exception 0 (§2.2 parallel-subordinator-stack license): if the
        # current verse contains >=2 lines beginning with "that ", the next-
        # line "that" is a §2.2 stack-member ATU (framework §2.2 explicitly
        # overrides §2.1 default for repeated-subordinator stacks). Skip.
        verse_start = i
        while verse_start > 0 and not re.match(r"^\d+:\d+$", lines[verse_start].strip()):
            verse_start -= 1
        verse_end = i + 1
        while verse_end < len(lines) - 1 and not re.match(r"^\d+:\d+$", lines[verse_end + 1].strip()):
            verse_end += 1
        that_led = sum(1 for j in range(verse_start, verse_end + 1)
                       if lines[j].lstrip().lower().startswith("that "))
        if that_led >= 2:
            reason_to_skip = "§2.2-parallel-stack-license"

        # Exception 1: Direct discourse (colon or "saying:")
        if is_direct_discourse_intro(line):
            reason_to_skip = "direct-discourse-intro"

        # Exception 2: AICTP formula
        elif is_aictp(line):
            reason_to_skip = "AICTP-rule-16"

        # Exception 3: Purpose clause (that they might / that ye may / that the curse might be)
        elif is_purpose_clause(next_line):
            reason_to_skip = "purpose-clause-rule-7"

        # Exception 3b: "So X that Y" result clause — not a Rule 17 complement
        elif is_so_result_clause(line):
            reason_to_skip = "so-X-that-Y-result-clause"

        # Exception 3c: "That is, ..." appositive resumption — not Rule 17 ccomp
        elif is_that_is_appositive(next_line):
            reason_to_skip = "that-is-appositive"

        # Exception 3d: Resumptive that after if-clause — main complement
        # was already attached; this is a continuation, not a new ccomp split
        elif is_resumptive_after_if(line):
            reason_to_skip = "resumptive-that-after-if-clause"

        # Exception 4: Verb is inside a "that which has been [verb]" relative
        # clause — it's not the main governing predicate. E.g., "go contrary
        # to that which has been spoken, / ..."
        elif VERB_IN_RELATIVE_RE.search(line):
            reason_to_skip = "verb-in-relative-clause"

        # Exception 5: Aspectual verb without "to" on same line — bare
        # "began" etc. is finite intransitive ("the world began"), not the
        # Rule 17 aspectual construction ("began to V").
        elif cls == "aspectual" and not ASPECTUAL_FOLLOWED_BY_TO_RE.search(line):
            reason_to_skip = "aspectual-bare-finite-not-aspectual"

        # Exception 6: Divine recitativum
        elif is_divine_recitativum(line, next_line):
            reason_to_skip = "recitativum-divine-speech"

        # Exception 7 (ruled canon, FW-BAR-COMP, atu-method 2026-12-07): the cognition verb's first
        # content clause is on its own line, so the "that" line is a later coordinated complement
        # member - an S-b seam, not a cut of the verb from its complement.
        elif sb_release and cls == "cognition" and content_clause_on_verb_line(line):
            reason_to_skip = "S-b-coordinated-content-clause-FW-BAR-COMP"

        # Exception 8 (w313 (2) (b), a95; shipped as SEAM_W121, c7273f8): a verb of saying's content clause
        # released at its "that" where the joined line passes about 20 words - weighed, never forced, so the
        # split the weight takes is conformant
        elif w313_release and is_w313_weighed_release(verb, line, next_line):
            reason_to_skip = "w313-2b-saying-verb-joined-line-past-20"

        if reason_to_skip:
            if verbose:
                print(
                    f"SKIP {name}:{i+1} [{reason_to_skip}] "
                    f"{line.strip()[:60]!r} / {next_line.strip()[:40]!r}"
                )
            continue

        # Flag as violation
        violations.append(
            {
                "file": name,
                "line_num": i + 1,
                "verb": verb,
                "verb_class": verb_class(verb),
                "line": line.rstrip(),
                "next_line": next_line.rstrip(),
            }
        )

    return violations


# -------------------------------------------------------------------------
# Calibration (house rule m23: a checker reports only after its calibration passes)
# -------------------------------------------------------------------------
# must-find: a cognition verb cut from its ONLY content clause.
CALIB_MUST_FIND = [
    ("planted: 'I know / that ...'", ["1:1", "And now I know,", "that the Lord is able to do all things."]),
    ("Hel 8:19 as published 2026-12-07", ["8:19", "And now I would that ye should know,",
     "that even since the days of Abraham there have been many prophets that have testified these things;"]),
    # a word between the verb and the clause: not the verb's content clause on its line
    ("Alma 39:5 as published 2026-12-07", ["39:5", "Know ye not, my son,",
     "that these things are an abomination in the sight of the Lord;"]),
]
# must-not: the four verses atu-method's gates sec. 45 accepted, as the SEAM_SLOT_FILLED candidate
# breaks them (2026-12-07): the first content clause on the verb's line, the break before the second.
CALIB_MUST_NOT = [
    ("Alma 6:5", ["6:5", "Now I would that ye should understand that the word of God was liberal unto all,",
     "that none were deprived of the privilege of assembling themselves together to hear the word of God."]),
    ("Alma 62:50", ["62:50", "Yea, they did remember how great things the Lord had done for them,",
     "that he had delivered them from death, and from bonds, and from prisons, and from all manner of afflictions,",
     "and he had delivered them out of the hands of their enemies."]),
    ("3 Ne 17:2", ["17:2", "I perceive that ye are weak,",
     "that ye cannot understand all my words which I am commanded of the Father to speak unto you at this time."]),
    # its verb line ends in "--", not a comma, so this validator never reaches it (asserted below)
    ("3 Ne 15:23", ["15:23", "And they understood me not that I said", "they shall hear my voice;",
     "and they understood me not that the Gentiles should not at any time hear my voice--",
     "that I should not manifest myself unto them", "save it were by the Holy Ghost."]),
]
CALIB_NOT_REACHED = {"3 Ne 15:23"}

# Exception 8 (w313 (2) (b), a95). must-pass: SEAM_W121's three splits as it published them (c7273f8), each flagged
# without Exception 8 and cleared by it. must-find: a verb of saying split from a "that" clause on a joined line of 20
# or fewer (planted), and Jacob 7:18 as published, where the verb is *spake* - outside the class (speak is Halliday's
# "talking" type), so the release never reaches it at any length.
CALIB_W313_MUST_PASS = [
    ("Hel 10:11 (W121, c7273f8)", ["10:11", "And now behold, I command you, that ye shall go and declare unto this people,",
     "that thus saith the Lord God, who is the Almighty:",
     "Except ye repent ye shall be smitten, even unto destruction."]),
    ("Hel 8:18 (W121, c7273f8)", ["8:18", "Yea, and behold I say unto you,",
     "that Abraham not only knew of these things, but there were many before the days of Abraham",
     "who were called by the order of God;"]),
    ("Mormon 8:23 (W121, c7273f8)", ["8:23", "Yea, behold I say unto you,",
     "that those saints who have gone before me, who have possessed this land, shall cry,",
     "yea, even from the dust will they cry unto the Lord;"]),
]
CALIB_W313_MUST_FIND = [
    ("planted: 'I say unto you, / that ...' (joined 13 words)", ["1:1", "Behold, I say unto you,",
     "that the Lord is able to do all things."]),
    ("Jacob 7:18 as published 2026-12-17 (spake: outside the class)", ["7:18", "And he spake plainly unto them,",
     "that he had been deceived by the power of the devil."]),
]


def _engine_saying_class() -> set[str] | None:
    """seam_sim.py's W121_SAYING, read from its source (the engine's own class; None where it cannot be read)."""
    import ast
    src = Path(__file__).resolve().parents[2] / "scripts" / "seam_sim.py"
    try:
        text = src.read_text(encoding="utf-8")
    except OSError:
        return None
    sp = re.search(r"^SPEECH_VERBS = (\{[^}]*\})", text, re.M)
    ws = re.search(r"^W121_SAYING = (\(SPEECH_VERBS - (\{[^}]*\})\) \| (\{[^}]*\}))", text, re.M)
    if not sp or not ws:
        return None
    return (ast.literal_eval(sp.group(1)) - ast.literal_eval(ws.group(2))) | ast.literal_eval(ws.group(3))


def calibrate() -> list[str]:
    """Print each check; return the failures (empty = pass)."""
    fails = []
    engine_ = _engine_saying_class()
    ok = engine_ is not None and set(W313_SAYING_FORMS) <= engine_ and "speak" not in W313_SAYING_FORMS
    print(f"calibration: Exception 8's lemmas {sorted(W313_SAYING_FORMS)} inside seam_sim W121_SAYING "
          f"({'unreadable' if engine_ is None else len(engine_)} lemmas), speak out -> {'OK' if ok else 'FAIL'}")
    if not ok:
        fails.append("Exception 8's lemmas are not inside seam_sim's W121_SAYING")
    for label, lines in CALIB_W313_MUST_PASS:
        before = scan_lines(lines, w313_release=False)
        after = scan_lines(lines)
        ok = bool(before) and not after
        detail = (f"cleared by Exception 8 (flagged without it [{before[0]['verb']}], joined "
                  f"{joined_words(lines[1], lines[2])} words)" if ok else
                  "still flagged" if after else "never flagged: the check proves nothing")
        print(f"calibration: must-pass {label} -> {detail} -> {'OK' if ok else 'FAIL'}")
        if not ok:
            fails.append(f"must-pass {label}: {detail}")
    for label, lines in CALIB_W313_MUST_FIND:
        got = scan_lines(lines)
        ok = bool(got)
        print(f"calibration: must-find {label} -> "
              f"{'flagged [' + got[0]['verb'] + ']' if got else 'NOT flagged'} -> {'OK' if ok else 'FAIL'}")
        if not ok:
            fails.append(f"must-find {label} not flagged")
    for label, lines in CALIB_MUST_FIND:
        got = [v for v in scan_lines(lines) if v["verb_class"] == "cognition"]
        ok = bool(got)
        print(f"calibration: must-find {label}: {lines[1]!r} / {lines[2][:40]!r} -> "
              f"{'flagged [' + got[0]['verb'] + ']' if got else 'NOT flagged'} -> {'OK' if ok else 'FAIL'}")
        if not ok:
            fails.append(f"must-find {label} not flagged")
    for label, lines in CALIB_MUST_NOT:
        before = [v for v in scan_lines(lines, sb_release=False) if v["verb_class"] == "cognition"]
        after = [v for v in scan_lines(lines) if v["verb_class"] == "cognition"]
        if label in CALIB_NOT_REACHED:
            ok = not before and not after
            detail = "not reached (no comma-final verb line)" if ok else "REACHED"
        else:
            ok = bool(before) and not after      # reached by the old test, cleared only by Exception 7
            detail = ("cleared by S-b (flagged without it)" if ok else
                      "still flagged" if after else "never flagged: the check proves nothing")
        print(f"calibration: must-not {label} -> {detail} -> {'OK' if ok else 'FAIL'}")
        if not ok:
            fails.append(f"must-not {label}: {detail}")
    return fails


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verbose", "-v", action="store_true", help="Show skipped exceptions")
    parser.add_argument(
        "--published-dir", "--v2-dir", dest="v2_dir",
        default="legacy-data/text-files/v5-pregold",
        help="Directory containing v2-mine canonical files",
    )
    args = parser.parse_args()

    # m23: no count is printed unless the calibration passes
    fails = calibrate()
    print("calibration:", "PASS" if not fails else "FAIL: " + "; ".join(fails))
    print()
    if fails:
        sys.exit(1)

    v2_dir = Path(args.v2_dir)
    if not v2_dir.exists():
        print(f"ERROR: {v2_dir} not found", file=sys.stderr)
        sys.exit(2)

    all_violations = []
    files = sorted(v2_dir.glob("*-v5.txt"))
    for path in files:
        violations = scan_file(path, verbose=args.verbose)
        all_violations.extend(violations)

    # Report
    print("=" * 72)
    print("Rule 17 (Complement Integrity) validator — BofM v2-mine corpus")
    print("=" * 72)
    print(f"Files scanned: {len(files)}")
    print(f"Violations found: {len(all_violations)}")
    print()

    if all_violations:
        # Group by verb class
        by_class: dict[str, list] = {}
        for v in all_violations:
            by_class.setdefault(v["verb_class"], []).append(v)

        for cls in sorted(by_class):
            print(f"--- {cls.upper()} verbs ({len(by_class[cls])} violations) ---")
            for v in by_class[cls]:
                print(f"[DEVIATION]  {v['file']}:{v['line_num']} [{v['verb']}]")
                print(f"    {v['line'][:100]}")
                print(f"    {v['next_line'][:100]}")
                print()

    else:
        print("No violations found. Rule 17 compliance is clean.")

    sys.exit(1 if all_violations else 0)


if __name__ == "__main__":
    main()
