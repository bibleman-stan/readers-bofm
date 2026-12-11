"""
Rule 17 (Complement Integrity) — UD-query implementation.

Phase 0 prototype using 5-machinery/validators/parsing/conllu_query.py + line_mapping.py.

UD signature (per canon §3):
    ccomp(V, clause) where mark(clause) = 'that' and V.lemma in governing-verb set.

Violation: V and the 'that' mark sit on different v2-mine lines. The line
break should be removed (MERGE across boundary).

Why this is cleaner than the regex implementation:
  - LEMMA collapses surface morphology (saith/said/saying/sayest -> say).
  - ccomp distinguishes complement clauses from advcl/acl:relcl/parataxis,
    so the regex's exception filters (purpose 'that they might', AICTP,
    'that is' appositive, 'so X that Y' result, resumptive-after-if,
    relative 'that which has been', aspectual bare-finite) do not need
    individual handling — UD assigns each a non-ccomp deprel.

Comparison target: 5-machinery/validators/colometry/validate_rule_17_complement_integrity.py

Content-clause release (atu-method 2026-12-06; atu-nlp-wiki w121 (b), w124 (a)). The bar
this file encoded predates those rulings. FW-BAR-COMP (atu-method 1-method/framework.md)
now reads, verbatim:
  "A short content clause (*that*, *whether*, *if*, an indirect request) joins. A long one
   may release at its *that* or *whether* without going to review"
  "A thought or knowledge verb's content clause takes the same join-default** (atu-nlp-wiki
   w124 (a), Stan 2026-12-05: *"w124 - a"*): a short one joins its frame, a long one may
   release at its *that* or *whether*"
  "Indirect speech under FW-BAR-COMP is likewise a join-default weighed by length"
So a ccomp+that record is EXEMPT (not a violation) when all of these hold:
  - the break opens the content clause at its own mark: the mark (that / whether / if)
    is the clause's first word and the first word of its line, and the frame verb's line
    is the line just before (any other break between frame and clause still parts them);
  - the frame verb is a speech verb (the engine's SPEECH_VERBS) or a core thought verb
    (think, believe, know - FW-BAR-COMP's w124 (a) names them via Carlson-2001 §2.4.2 -
    and suppose, which FW's 1 Ne 4:28 note calls a thought verb);
  - the content clause is LONG: more than JD_ONSET words (see below).
Perception verbs (see, behold, hear, perceive) and every other cognition verb stay
violations. Exempted records are counted and listed apart; they are not violations.
Coordinated content clauses (atu-method 2026-12-07): a cognition verb is flagged only when no
content clause of it is on its own line; a later member after a break is FW-BAR-COMP's S-b seam,
counted and listed apart (`coordinated_first_member`).
Calibration (m23) runs before any count is printed: `calibrate()`.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

# Allow running as a script from repo root
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from validators.parsing.conllu_query import load_conllu
from validators.parsing.line_mapping import build_line_map, book_paths
from validators.colometry.stack_detection import stack_leader_ids


# ---------------------------------------------------------------------------
# Vocative detection — Rule 15 collision guard
# ---------------------------------------------------------------------------
# Conservative seed matching canon Rule 15 true-vocative patterns.
# We only test the MATRIX LINE (head_line), not the ccomp body.  A vocative
# on the matrix line would — after the Rule 17 merge — sit inline in the
# merged line, violating Rule 15's "vocative earns its own line" prescription.
#
# Pattern design mirrors the VOCATIVE_PHRASES list in validate_rule_15_vocative.py
# but expressed as compiled regexes for direct line-level matching.

VOCATIVE_PATTERNS = [
    # "O Lord", "O God", "O Father", "O ye ...", "O my ...", "O house of Israel"
    re.compile(r"\bO\s+(?:Lord|God|Father|ye|my|house)\b", re.IGNORECASE),
    # Comma-preceded "my <vocative-noun>" mid-line: ", my son", ", my brethren", etc.
    re.compile(
        r",\s*my\s+(?:son|sons|brethren|beloved|people|father|friend|friends|"
        r"kindred|children|daughter|daughters|brother|brothers|sister|sisters|"
        r"fellow\s+servant|fellow\s+servants|fellow\s+labor)s?\b",
        re.IGNORECASE,
    ),
    # Line-initial "My <vocative-noun>" (address opening, not possessive object)
    re.compile(
        r"^\s*My\s+(?:son|sons|brethren|beloved|people|friend|friends|"
        r"kindred|children|daughter|daughters|brother|brothers|sister|sisters)\b",
        re.IGNORECASE,
    ),
]

# NP-object disqualifier: if the matrix line contains one of these verbs
# immediately before "my ...", the phrase is a syntactic object, not a vocative.
# We apply this only when no O-vocative is present (O-vocatives are never objects).
_NP_OBJECT_VERBS_RE = re.compile(
    r"\b(unto|with|of|among|to|for|by|upon|against|"
    r"spake|preach(?:ed)?|teach|teach(?:ed)?|sent|commanded|exhort(?:ed)?|"
    r"cried unto|went unto|went to)\s+my\b",
    re.IGNORECASE,
)


import os as _os_full_report


def _show(n):
    """BOFM_FULL_REPORT=1 prints every record (5-machinery/scripts/violation_diff.py, a7)."""
    return None if _os_full_report.environ.get("BOFM_FULL_REPORT") else n


def is_vocative_on_matrix_line(v2_path: Path, head_line: int) -> bool:
    """Return True if the matrix line (head_line) contains a true vocative.

    Reads the single line at head_line from v2_path.  Applies the VOCATIVE_PATTERNS
    regex battery.  If an O-vocative fires, returns True immediately (O-vocatives
    are never NP-objects).  For "my <noun>" patterns, additionally checks the
    NP-object disqualifier before confirming.
    """
    try:
        with open(v2_path, encoding="utf-8") as fh:
            for i, raw in enumerate(fh, start=1):
                if i == head_line:
                    line = raw.rstrip("\n")
                    break
            else:
                return False
    except OSError:
        return False

    # O-vocative patterns (INTJ "O" + noun-phrase) are never NP-objects.
    if VOCATIVE_PATTERNS[0].search(line):
        return True

    # "my <noun>" mid-line (comma-preceded) or line-initial — check disqualifier.
    for pat in VOCATIVE_PATTERNS[1:]:
        if pat.search(line):
            # Disqualify if a transitive/prepositional verb precedes "my"
            if _NP_OBJECT_VERBS_RE.search(line):
                return False
            return True

    return False


# Governing-verb lemmas, by class. Matches canon §5 Rule 17.
CAUSATIVE = {"cause", "suffer", "permit", "command", "grant"}
ASPECTUAL = {"begin", "cease", "continue"}
SPEECH = {
    "say", "speak", "declare", "testify", "swear", "proclaim",
    "tell", "confess", "rehearse", "preach", "answer", "cry",
}
COGNITION = {
    "know", "believe", "perceive", "remember", "understand", "hear",
    "see", "suppose", "imagine", "forget", "think",
}
VOLITION = {"wish", "desire", "hope", "long", "trust", "pray", "seek",
            # 2026-05-13: EME effort/heed verbs taking obligatory INF complement
            # (Alma 31:9 "would not observe / to keep"). Same principle as the
            # original 7 — mental-state/effort verb + obligatory complement.
            # Canon-grounded in §1.2 complement integrity + bidirectional ATU
            # forward-failure on the bare matrix line.
            "observe", "endeavor", "attempt"}

# {beseech, ask, plead} added 2026-05-10 per Wave 6 audit (Defect A): they were
# previously in PETITION_FRAME_VERBS but NOT in GOVERNING_LEMMAS, so 14 corpus
# cases (5 beseech + 1 ask + 8 plead) were silently unrouted by categorize().
GOVERNING_LEMMAS = CAUSATIVE | ASPECTUAL | SPEECH | COGNITION | VOLITION | {"beseech", "ask", "plead"}

# Petition-frame ambiguity filter (canon §5 Rule 17 exception).
# Speech- and volition-class verbs whose "that"-complement with a modal aux
# reads ambiguously between content (UD ccomp) and purpose (UD advcl).
# {cry, beseech, ask, plead} are speech-class; {pray, seek} are volition-class.
# When matrix lemma is in this set AND the ccomp body has a modal aux,
# bucket as REVIEW-REQUIRED instead of STRONG-MERGE-CANDIDATE.
# Renamed 2026-05-10 from DIRECTIVE_PETITION per Wave 6 audit (Defect C):
# speech-act-theory label was bandwagon-shape; mechanical-trigger naming
# describes the verb-set × modal-aux conjunction faithfully.
PETITION_FRAME_VERBS = {"cry", "pray", "beseech", "ask", "seek", "plead"}

# Modal aux lemmas that mark the ambiguity. Lemma 'will' covers will/would;
# lemma 'shall' covers shall/should; etc.
MODAL_AUX_LEMMAS = {"will", "shall", "may", "can", "must", "might", "should", "would", "could"}


# ---------------------------------------------------------------------------
# Content-clause release (FW-BAR-COMP after w121 (b) / w124 (a)) - see the docstring
# ---------------------------------------------------------------------------
# Mirrored EXACTLY from 5-machinery/scripts/seam_sim.py `SPEECH_VERBS` (not imported: that
# module is the whole engine and loads data at import). calibrate() reads the engine's
# literal from source and fails if the two drift.
ENGINE_SPEECH_VERBS = {"say", "speak", "cry", "answer", "declare", "testify", "tell", "command", "ask", "swear",
                       "pray", "call", "write", "read", "reply", "preach", "prophesy", "exclaim", "proclaim"}
# w124 (a)'s core thought set: FW-BAR-COMP names think / believe / know (Carlson-2001 §2.4.2);
# FW's 1 Ne 4:28 note ("for they supposed it was Laban, and that ...") calls suppose a thought verb.
W124_THOUGHT_VERBS = {"think", "believe", "know", "suppose"}
RELEASE_FRAME_VERBS = ENGINE_SPEECH_VERBS | W124_THOUGHT_VERBS
CONTENT_MARKS = {"that", "whether", "if"}
# [ours] The length that makes a content clause LONG: the same number the engine's join-default
# uses (seam_sim.py JD_ONSET, default 14 - SEAM_W121's indirect-speech join-default releases at
# one positive sign in a line of more than JD_ONSET words, two otherwise). The canon gives no
# word count for "a long one"; applying JD_ONSET to the content clause itself (not the line) is
# ours. Strictly more than, as the engine's `text_words > JD_ONSET`. calibrate() checks the
# engine's default still reads 14.
CONTENT_LONG_ONSET = 14
_LEAD_PUNCT = "-—–\"'“‘([ "
_ENGINE = Path(__file__).resolve().parents[2] / "scripts" / "seam_sim.py"


def content_clause_words(sent, ccomp_root) -> int:
    """Words of the content clause itself: the ccomp subtree, its mark included, punctuation
    left out, and a coordinated content clause with its own mark (conj ... that) left out -
    that is a second content clause, counted as its own member (FW-WT-PAIR, w144 (a))."""
    skip = set()
    for c in sent.dependents_of(ccomp_root, deprel="conj"):
        m = sent.mark_of(c)
        if m is not None and m.lemma in CONTENT_MARKS and m.id > ccomp_root.id:
            skip |= {t.id for t in sent.subtree(c)}
    return sum(1 for t in sent.subtree(ccomp_root) if t.upos != "PUNCT" and t.id not in skip)


def _line_text(v2_path, n: int) -> str:
    try:
        with open(v2_path, encoding="utf-8") as fh:
            for i, raw in enumerate(fh, start=1):
                if i == n:
                    return raw.rstrip("\n")
    except OSError:
        pass
    return ""


def content_release(sent, ccomp_root, head, mark, head_line, mark_line, line_map, v2_path):
    """Return the exemption reason if this break is FW-BAR-COMP's licensed release of a long
    content clause at its own mark, else None (see the module docstring)."""
    if (head.lemma or "").lower() not in RELEASE_FRAME_VERBS:
        return None                                     # perception and other cognition verbs keep the bar
    if (mark.lemma or "").lower() not in CONTENT_MARKS:
        return None
    if mark_line != head_line + 1:
        return None                                     # another break also parts the frame from its clause
    words = [t for t in sent.subtree(ccomp_root) if t.upos != "PUNCT"]
    if not words or words[0].id != mark.id:
        return None                                     # the mark does not head its clause
    # the mark opens its line: no word of this sentence before it on that line, and the
    # line's first word (leading dashes / quotes stripped) is the mark itself
    if any(t.upos != "PUNCT" and t.id < mark.id and line_map.get((sent.sent_id, t.id)) == mark_line
           for t in sent.tokens):
        return None
    first = _line_text(v2_path, mark_line).lstrip(_LEAD_PUNCT).split(" ", 1)[0].strip(",;:.").lower()
    if first != (mark.form or "").lower():
        return None
    n = content_clause_words(sent, ccomp_root)
    if n <= CONTENT_LONG_ONSET:
        return None                                     # a short content clause joins its frame
    kind = "speech" if (head.lemma or "").lower() in ENGINE_SPEECH_VERBS else "thought"
    return f"content-clause-release ({kind} frame, clause {n} words > {CONTENT_LONG_ONSET})"


# ---------------------------------------------------------------------------
# Coordinated content clauses (atu-method 2026-12-07, ruled canon). FW-BAR-COMP, verbatim:
#   "A break between coordinated complements, with the first kept on its head's line, is an
#    S-b seam, not a cut of the head from its complement."
# This file flagged ANY ccomp+that of a cognition verb whose mark sat off the verb's line (the
# pre-canon reading), so it flagged the second content clause of "I perceive that ye are weak, /
# that ye cannot understand ..." (3 Ne 17:2), where the parse makes both clauses ccomp of
# 'perceive'. Now a cognition verb is flagged only when NO content clause of it is on its own line:
# a record is S-b (not a violation) when another ccomp of the same verb comes before the flagged
# clause's mark and starts on the verb's line. Any ccomp counts as the first member, marked or not
# ("remember how great things the Lord had done for them, / that he had delivered them", Alma 62:50).
# Cognition verbs only (COGNITION): the ruling's scope; other classes are untouched.
# ---------------------------------------------------------------------------
def coordinated_first_member(sent, head, ccomp, mark, head_line, line_map):
    """The verb's earlier content clause (ccomp root) that starts on the verb's own line, or None."""
    if (head.lemma or "").lower() not in COGNITION:
        return None
    for other in sent.dependents_of(head, deprel="ccomp"):
        if other.id == ccomp.id:
            continue
        words = [t for t in sent.subtree(other) if t.upos != "PUNCT"]
        if not words or words[0].id >= mark.id:
            continue                                    # not before the flagged clause
        if line_map.get((sent.sent_id, words[0].id)) == head_line:
            return other
    return None


def lemma_class(lemma: str) -> str:
    if lemma in CAUSATIVE: return "causative"
    if lemma in ASPECTUAL: return "aspectual"
    if lemma in SPEECH: return "speech"
    if lemma in COGNITION: return "cognition"
    if lemma in VOLITION: return "volition"
    return "unknown"


def categorize(sent, ccomp_root, head, head_line, mark_line, v2_path) -> tuple[str, str | None]:
    """Return (bucket, reason). Buckets: STRONG-MERGE-CANDIDATE or REVIEW-REQUIRED.

    Filters per audit findings (2026-05-10):
    0. Vocative on matrix line → Rule 15 collision (highest priority)
    1. Petition-frame matrix (cry/pray/beseech/ask/seek/plead) + modal-aux on
       ccomp body → ambiguous content vs purpose
    2. Speech-indirect long-complement: matrix in {say, speak, tell, declare}
       AND ccomp body has ≥8 word tokens (canon §5 Rule 17 exception)
    3. Multi-line gap with intervening polysyndetic series
    4. Coordinate that-series (N=2 adjudication territory)
    """
    # Filter 0 (highest priority): vocative on matrix line → Rule 15 collision.
    # Merging would fold the vocative inline, violating Rule 15's prescriptive
    # "vocative earns its own line" requirement.
    if is_vocative_on_matrix_line(Path(v2_path), head_line):
        return ("REVIEW-REQUIRED", "vocative-on-matrix-line-Rule-15-collision")

    # Filter 1: petition-frame + modal aux
    if head.lemma in PETITION_FRAME_VERBS:
        for aux in sent.aux_of(ccomp_root):
            if aux.lemma in MODAL_AUX_LEMMAS:
                return ("REVIEW-REQUIRED", "petition-frame+modal-aux")

    # Filter 2: speech-indirect long-complement exception (canon §5 Rule 17)
    if head.lemma in {"say", "speak", "tell", "declare"}:
        body_tokens = sent.subtree(ccomp_root)
        word_count = sum(1 for t in body_tokens if t.upos != "PUNCT")
        if word_count >= 8:
            return ("REVIEW-REQUIRED", "speech-long-complement")

    # Filter 3: multi-line gap. Mechanical merge across gap>1 risks
    # collapsing intermediate lines that may carry independent thought
    # units (parenthetical adjuncts, polysyndetic series members,
    # anaphoric resumptions). Route gap>1 to REVIEW unconditionally.
    if abs(mark_line - head_line) > 1:
        return ("REVIEW-REQUIRED", "multi-line-gap")

    # Filter 4: coordinate that-series (N=2 adjudication)
    for child in sent.dependents_of(ccomp_root, deprel="conj"):
        if sent.mark_of(child) is not None:
            child_mark = sent.mark_of(child)
            if child_mark and child_mark.lemma == "that":
                return ("REVIEW-REQUIRED", "coordinate-that-series-N2")

    return ("STRONG-MERGE-CANDIDATE", None)


# All 15 BofM books in the corpus.
BOOKS = [
    "1nephi", "2nephi", "jacob", "enos", "jarom", "omni",
    "words-of-mormon", "mosiah", "alma", "helaman",
    "3nephi", "4nephi", "mormon", "ether", "moroni",
]


def categorize_xcomp(sent, head, head_line, mark_line, v2_path) -> tuple[str, str | None]:
    """Filter logic for xcomp+to-mark cases (volition-class effort/heed verbs
    + obligatory infinitival complement).

    Smaller filter battery than ccomp+that:
    - Vocative on matrix line → Rule 15 collision (same as ccomp path)
    - Multi-line gap > 1 → REVIEW (same as ccomp path)

    Petition-frame+modal-aux does NOT apply (xcomp is non-finite — no modal aux
    on the complement). Speech-long-complement does NOT apply (xcomp typically
    short and volition class isn't in {say,speak,tell,declare}). Coordinate
    that-series does NOT apply (xcomp doesn't use 'that').
    """
    if is_vocative_on_matrix_line(Path(v2_path), head_line):
        return ("REVIEW-REQUIRED", "vocative-on-matrix-line-Rule-15-collision")
    if abs(mark_line - head_line) > 1:
        return ("REVIEW-REQUIRED", "multi-line-gap")
    return ("STRONG-MERGE-CANDIDATE", None)


def scan_book(book_id: str, *, verbose: bool = False, exempted: list | None = None,
              v2_path: Path | None = None, conllu_path: Path | None = None,
              sb: list | None = None) -> list[dict]:
    """Violations for one book. A content-clause release (FW-BAR-COMP, w121 (b) / w124 (a)) is
    not a violation: it goes to `exempted` when a list is passed, else is dropped. Nor is a
    cognition verb's later coordinated content clause whose first member is on the verb's line
    (FW-BAR-COMP's S-b seam): it goes to `sb` when a list is passed, else is dropped.
    v2_path / conllu_path override book_paths() (calibration plants a text this way)."""
    if v2_path is None or conllu_path is None:
        bp_v2, bp_cu = book_paths(book_id)
        v2_path = v2_path or bp_v2
        conllu_path = conllu_path or bp_cu
    sentences = load_conllu(conllu_path)
    line_map = build_line_map(v2_path, conllu_path)

    violations = []
    for sent in sentences:
        # §2.2 parallel-stack-leader IDs for this sentence: 'that'-marks that
        # the framework EXPLICITLY licenses on their own line, so a rule_17
        # violation on them is a false-positive (§2.2 overrides §2.1 default).
        stack_leaders = stack_leader_ids(sent.tokens)
        # Path 1: ccomp + finite mark (that/whether/if/WH)
        for ccomp in sent.find(deprel="ccomp"):
            head = sent.head_of(ccomp)
            if head is None:
                continue
            # Rule 17 governs VERB complements; ccomp of a noun (e.g. the noun
            # "desire" + that-clause) is a separate pattern not currently
            # codified. Surface those cases via a different signature if
            # canon ever adds a rule.
            if head.upos != "VERB":
                continue
            if head.lemma not in GOVERNING_LEMMAS:
                continue
            mark = sent.mark_of(ccomp)
            if mark is None or mark.lemma != "that":
                continue
            if mark.id in stack_leaders:
                continue  # §2.2 stack-licensed split; not a §2.1 violation
            head_line = line_map.get((sent.sent_id, head.id))
            mark_line = line_map.get((sent.sent_id, mark.id))
            if head_line is None or mark_line is None:
                continue
            if head_line == mark_line:
                continue  # already merged; not a violation
            release = content_release(sent, ccomp, head, mark, head_line, mark_line, line_map, v2_path)
            if release:
                if exempted is not None:
                    exempted.append({
                        "book": book_id, "sent_id": sent.sent_id, "head_id": head.id,
                        "head_form": head.form, "head_lemma": head.lemma,
                        "head_class": lemma_class(head.lemma), "head_line": head_line,
                        "mark_line": mark_line, "v2_path": str(v2_path),
                        "exempt_reason": release, "complement_type": "ccomp+that",
                    })
                continue  # FW-BAR-COMP: a long content clause may release at its that
            first = coordinated_first_member(sent, head, ccomp, mark, head_line, line_map)
            if first is not None:
                if sb is not None:
                    sb.append({
                        "book": book_id, "sent_id": sent.sent_id, "head_id": head.id,
                        "head_form": head.form, "head_lemma": head.lemma,
                        "head_class": lemma_class(head.lemma), "head_line": head_line,
                        "mark_line": mark_line, "v2_path": str(v2_path),
                        "first_member": first.form, "complement_type": "ccomp+that",
                    })
                continue  # FW-BAR-COMP: S-b seam between coordinated complements, not a cut
            bucket, reason = categorize(sent, ccomp, head, head_line, mark_line, v2_path)
            violations.append({
                "book": book_id,
                "sent_id": sent.sent_id,
                "head_id": head.id,
                "head_form": head.form,
                "head_lemma": head.lemma,
                "head_class": lemma_class(head.lemma),
                "head_line": head_line,
                "mark_line": mark_line,
                "v2_path": str(v2_path),
                "bucket": bucket,
                "review_reason": reason,
                "content_words": content_clause_words(sent, ccomp),
                "complement_type": "ccomp+that",
            })

        # Path 2: xcomp + infinitival 'to' mark (added 2026-05-13).
        # Canon §5 BOFM-R17 trigger_clausal scopes [ccomp, xcomp] with mark in
        # [that, whether, if, WH-*, to]. The validator previously scanned
        # only ccomp+that; xcomp+to was uncaught — operational gap surfaced
        # by Stan-flagged Alma 31:9 ("would not observe / to keep").
        # Volition class (wish/desire/hope/seek + observe/endeavor/attempt)
        # is the primary xcomp+to taker; cognition/causative occasionally
        # surface here too via control structures.
        for xcomp in sent.find(deprel="xcomp"):
            head = sent.head_of(xcomp)
            if head is None or head.upos != "VERB":
                continue
            if head.lemma not in GOVERNING_LEMMAS:
                continue
            mark = sent.mark_of(xcomp)
            if mark is None or mark.lemma != "to":
                continue
            head_line = line_map.get((sent.sent_id, head.id))
            mark_line = line_map.get((sent.sent_id, mark.id))
            if head_line is None or mark_line is None:
                continue
            if head_line == mark_line:
                continue
            bucket, reason = categorize_xcomp(sent, head, head_line, mark_line, v2_path)
            violations.append({
                "book": book_id,
                "sent_id": sent.sent_id,
                "head_id": head.id,
                "head_form": head.form,
                "head_lemma": head.lemma,
                "head_class": lemma_class(head.lemma),
                "head_line": head_line,
                "mark_line": mark_line,
                "v2_path": str(v2_path),
                "bucket": bucket,
                "review_reason": reason,
                "complement_type": "xcomp+to",
            })
    return violations


# ---------------------------------------------------------------------------
# Calibration (house rule m23: a checker reports only after its calibration passes)
# ---------------------------------------------------------------------------
# Each case PLANTS a layout into a copy of the book's text (the same words, only the verse's
# line breaks changed: the verse joined to one line, then broken once after `after`), scans it
# on the same parse the run reads, and checks the record at the frame verb `lemma`.
# must-find: released verses of the pending outer-content release (cand-oc, 2026-12-06).
CALIB_MUST_FIND = [
    ("1nephi", "17:33", "And now, do ye suppose", "suppose"),            # thought verb
    ("3nephi", "12:20", "for verily I say unto you,", "say"),
    ("alma", "10:22", "Yea, and I say unto you", "say"),
    ("mosiah", "15:28", "And now I say unto you", "say"),
]
# must-not: the same layout, but the bar holds.
CALIB_MUST_NOT = [
    # a verb the release does not cover (cognition, not speech or thought), long clause (16 words),
    # break right at its that: stays a violation.
    # (Re-anchored 2026-12-11: the old anchor 1 Ne 13:38 now parses "beheld" as lemma "behold",
    # which this checker's COGNITION set does not list, so it left no record at all.)
    ("alma", "7:8", "Now as to this thing I do not know;", "know", "long clause, verb outside the release"),
    # speech verb, break right at its that, short clause ("that he need not fear", 5 words; its
    # coordinated "that he should be a free man ..." is its own member): stays a violation
    ("1nephi", "4:33", "And I spake unto him, even with an oath,", "speak", "short clause"),
]
# Coordinated content clauses (FW-BAR-COMP's S-b seam, atu-method 2026-12-07).
# must-find: a cognition verb cut from its ONLY content clause - the break right after the verb,
# so no content clause of it is on its line: a violation (both clauses), never S-b.
CALIB_SB_MUST_FIND = [
    ("3nephi", "17:2", "I perceive", "perceive", "cut from its only content clause"),
    ("alma", "6:5", "Now I would that ye should understand", "understand", "cut from its only content clause"),
]
# must-not: the four verses atu-method's gates sec. 45 accepted, broken as the SEAM_SLOT_FILLED
# candidate breaks them (2026-12-07): the first content clause on the verb's line, the break
# before the second. S-b, not a violation.
CALIB_SB_MUST_NOT = [
    ("alma", "6:5", "the word of God was liberal unto all,", "understand"),
    ("alma", "62:50", "how great things the Lord had done for them,", "remember"),
    ("3nephi", "17:2", "I perceive that ye are weak,", "perceive"),
    ("3nephi", "15:23", "should not at any time hear my voice--", "understand"),
]
_VERSE_RE = re.compile(r"^\d+:\d+$")


def _plant(lines: list[str], verse: str, after: str) -> list[str] | None:
    """Return `lines` with `verse` re-broken: one line ending with `after`, one with the rest."""
    try:
        i = lines.index(verse)
    except ValueError:
        return None
    j = i + 1
    while j < len(lines) and lines[j].strip() and not _VERSE_RE.match(lines[j].strip()):
        j += 1
    text = " ".join(l.strip() for l in lines[i + 1:j])
    k = text.find(after)
    if k < 0:
        return None
    cut = k + len(after)
    return lines[:i + 1] + [text[:cut].strip(), text[cut:].strip()] + lines[j:]


def _verse_of(path: Path, n: int) -> str | None:
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    for i in range(n - 1, -1, -1):
        if _VERSE_RE.match(lines[i].strip()):
            return lines[i].strip()
    return None


def _engine_literals():
    """(SPEECH_VERBS, JD_ONSET default) as written in seam_sim.py, read from source (no import)."""
    import ast
    tree = ast.parse(_ENGINE.read_text(encoding="utf-8"))
    sv, onset = None, None
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            if name == "SPEECH_VERBS" and sv is None:
                sv = set(ast.literal_eval(node.value))
            elif name == "JD_ONSET" and onset is None:
                # int(os.environ.get("SEAM_JD_ONSET", "14"))
                for sub in ast.walk(node.value):
                    if isinstance(sub, ast.Constant) and isinstance(sub.value, str) and sub.value.isdigit():
                        onset = int(sub.value)
    return sv, onset


def calibrate() -> list[str]:
    """Print each check; return the failures (empty = pass)."""
    import tempfile
    fails = []
    sv, onset = _engine_literals()
    ok = sv == ENGINE_SPEECH_VERBS
    print(f"calibration: SPEECH_VERBS mirror == seam_sim.py literal -> {'OK' if ok else 'FAIL'}"
          + ("" if ok else f" (engine-only {sorted((sv or set()) - ENGINE_SPEECH_VERBS)}, "
                           f"mirror-only {sorted(ENGINE_SPEECH_VERBS - (sv or set()))})"))
    if not ok:
        fails.append("SPEECH_VERBS mirror drifted from seam_sim.py")
    ok = onset == CONTENT_LONG_ONSET
    print(f"calibration: CONTENT_LONG_ONSET {CONTENT_LONG_ONSET} == seam_sim.py JD_ONSET default {onset} "
          f"-> {'OK' if ok else 'FAIL'}")
    if not ok:
        fails.append(f"JD_ONSET default is {onset}, mirror is {CONTENT_LONG_ONSET}")

    cases = [(b, v, a, lem, "exempt", "") for b, v, a, lem in CALIB_MUST_FIND] + \
            [(b, v, a, lem, "violation", why) for b, v, a, lem, why in CALIB_MUST_NOT] + \
            [(b, v, a, lem, "violation", why) for b, v, a, lem, why in CALIB_SB_MUST_FIND] + \
            [(b, v, a, lem, "sb", "coordinated content clause, first on the verb's line")
             for b, v, a, lem in CALIB_SB_MUST_NOT]
    # one plant per verse per scan: a verse planted twice goes to the next round
    rounds: list[dict[str, list]] = []
    for c in cases:
        for rd in rounds:
            if all(x[1] != c[1] for x in rd.get(c[0], [])):
                rd.setdefault(c[0], []).append(c)
                break
        else:
            rounds.append({c[0]: [c]})
    with tempfile.TemporaryDirectory() as td:
      for rno, by_book in enumerate(rounds):
        for book, cs in by_book.items():
            v2_src, cu = book_paths(book)
            lines = Path(v2_src).read_text(encoding="utf-8").splitlines()
            for _b, verse, after, _l, _w, _y in cs:
                new = _plant(lines, verse, after)
                if new is None:
                    fails.append(f"{book} {verse}: could not plant the break after {after!r}")
                    print(f"calibration: {book} {verse} plant FAILED (anchor {after!r} not found)")
                    continue
                lines = new
            planted = Path(td) / f"{book}-{rno}.txt"
            planted.write_text("\n".join(lines) + "\n", encoding="utf-8")
            ex: list = []
            sb: list = []
            vs = scan_book(book, exempted=ex, v2_path=planted, conllu_path=cu, sb=sb)
            for _b, verse, after, lem, want, why in cs:
                got_ex = [r for r in ex if r["head_lemma"] == lem and _verse_of(planted, r["head_line"]) == verse]
                got_sb = [r for r in sb if r["head_lemma"] == lem and _verse_of(planted, r["head_line"]) == verse]
                got_v = [r for r in vs if r["head_lemma"] == lem and _verse_of(planted, r["head_line"]) == verse
                         and r["complement_type"] == "ccomp+that"]
                if want == "exempt":
                    ok = bool(got_ex) and not got_v
                    detail = got_ex[0]["exempt_reason"] if got_ex else ("still a violation" if got_v else "no record")
                    label = "must-find exempt"
                elif want == "sb":
                    ok = bool(got_sb) and not got_v and not got_ex
                    detail = (f"S-b (first member {got_sb[0]['first_member']!r} on the verb's line)" if ok else
                              "still a violation" if got_v else "EXEMPTED" if got_ex else "no record")
                    label = f"must-not ({why})"
                else:
                    ok = bool(got_v) and not got_ex and not got_sb
                    detail = (f"violation ({got_v[0]['review_reason'] or got_v[0]['bucket']}; clause "
                              f"{got_v[0]['content_words']} words)") if got_v else \
                        ("EXEMPTED" if got_ex else "S-b" if got_sb else "no record")
                    sb_find = (book, verse, after) in {(x[0], x[1], x[2]) for x in CALIB_SB_MUST_FIND}
                    label = f"must-find violation ({why})" if sb_find else f"must-not ({why})"
                print(f"calibration: {label}: {book} {verse} '{after} / {lem}...that' -> {detail} "
                      f"-> {'OK' if ok else 'FAIL'}")
                if not ok:
                    fails.append(f"{label} {book} {verse}: {detail}")
    return fails


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--book", help="single book id (default: all)")
    ap.add_argument("--verbose", "-v", action="store_true")
    ap.add_argument("--calibrate", action="store_true", help="run the calibration only; exit 1 on failure")
    args = ap.parse_args()

    # m23: no count is printed unless the calibration passes (run_all then reads no RESULT
    # line and reports PARSE-FAIL)
    fails = calibrate()
    print("calibration:", "PASS" if not fails else "FAIL: " + "; ".join(fails))
    print()
    if fails or args.calibrate:
        sys.exit(1 if fails else 0)

    book_ids = [args.book] if args.book else BOOKS

    all_violations = []
    all_exempted: list = []
    all_sb: list = []
    for bid in book_ids:
        try:
            vs = scan_book(bid, exempted=all_exempted, sb=all_sb)
        except FileNotFoundError as e:
            print(f"[skip] {bid}: {e}", file=sys.stderr)
            continue
        all_violations.extend(vs)
        if args.verbose:
            print(f"{bid}: {len(vs)} violations")

    print("=" * 72)
    print("Rule 17 UD-query — BofM corpus")
    print("=" * 72)
    print(f"Books scanned: {len(book_ids)}")
    print(f"Violations:    {len(all_violations)}")
    print(f"Exempt (FW-BAR-COMP content-clause release, w121 (b) / w124 (a)): {len(all_exempted)}")
    # (no leading [..] and no "sent=": violation_diff.py's RECORD_RE must not read these as violations)
    for v in all_exempted[:_show(8)]:
        print(f"  exempt: {v['book']} sentence {v['sent_id']} {v['head_form']!r} (lemma={v['head_lemma']}) "
              f"line {v['head_line']} -> mark on line {v['mark_line']}: {v['exempt_reason']}")
    if len(all_exempted) > 8 and _show(8) is not None:
        print(f"      ... +{len(all_exempted) - 8} more")
    print(f"S-b (FW-BAR-COMP coordinated content clause, first member on the cognition verb's line): {len(all_sb)}")
    for v in all_sb:
        print(f"  s-b: {v['book']} sentence {v['sent_id']} {v['head_form']!r} (lemma={v['head_lemma']}) "
              f"line {v['head_line']} (first member {v['first_member']!r}) -> later member's mark on line {v['mark_line']}")
    strong = [v for v in all_violations if v["bucket"] == "STRONG-MERGE-CANDIDATE"]
    review = [v for v in all_violations if v["bucket"] == "REVIEW-REQUIRED"]
    print(f"  STRONG-MERGE-CANDIDATE: {len(strong)}")
    print(f"  REVIEW-REQUIRED:        {len(review)}")
    if review:
        by_reason: dict[str, int] = {}
        for v in review:
            by_reason[v.get("review_reason") or "petition-frame+modal-aux"] = (
                by_reason.get(v.get("review_reason") or "petition-frame+modal-aux", 0) + 1
            )
        for reason, n in sorted(by_reason.items()):
            print(f"    {reason}: {n}")
    print()

    if all_violations:
        by_class: dict[str, list] = {}
        for v in all_violations:
            by_class.setdefault(v["head_class"], []).append(v)

        for cls in sorted(by_class):
            items = by_class[cls]
            n_strong = sum(1 for v in items if v["bucket"] == "STRONG-MERGE-CANDIDATE")
            n_review = len(items) - n_strong
            print(f"--- {cls.upper()} ({len(items)}: {n_strong} strong, {n_review} review) ---")
            for v in items[:_show(8)]:
                tag = "[R]" if v["bucket"] == "REVIEW-REQUIRED" else "   "
                print(f"  {tag} [{v['book']}] sent={v['sent_id']} "
                      f"{v['head_form']!r} (lemma={v['head_lemma']}) "
                      f"line {v['head_line']} -> mark on line {v['mark_line']}")
            if len(items) > 8:
                print(f"      ... +{len(items) - 8} more")
            print()

    print(f"RESULT: violations={len(all_violations)} strong={len(strong)} review={len(review)}")
    sys.exit(1 if all_violations else 0)


if __name__ == "__main__":
    main()
