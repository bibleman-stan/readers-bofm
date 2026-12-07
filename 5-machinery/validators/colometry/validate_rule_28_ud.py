"""
Rule 28 (Speech-Act Announcement After Frame) — UD-query implementation.

UD signature (per canon §3/§5):
    Main-clause VERB with lemma in speech-verb set, having both:
      - nsubj dependent (the announcing subject, e.g. "the king")
      - advcl sibling (temporal/causal/locative frame, e.g. "after Aaron had...")
    The speech tag is a complete independent predication and earns its own line.

Violation: the speech VERB and an advcl sibling sit on the SAME v2-mine line
    (i.e. the speech tag is merged into the frame line instead of standing alone).

Two output buckets:
    PASS               — speech verb already on its own line (frame on prior line)
    STRONG-SPLIT-CANDIDATE — speech verb merged into the same line as the advcl

Why UD over regex:
    The regex implementation detects MERGED_VIOLATION_RE as a single line
    containing both a subordinating conjunction and a colon-terminated speech
    verb. That catches the merged case but cannot confirm whether the speech
    verb truly has an nsubj + advcl as syntactic siblings (vs a mere
    surface co-occurrence). The UD query checks both structural conditions,
    reducing false positives from chains like "as far as he said:" where
    "as" is a degree adverb, not a subordinating conjunction heading an advcl.

Detection logic:
    For each sentence, find every VERB token whose lemma is in SPEECH_LEMMAS.
    Check that it has:
      (a) at least one nsubj dependent (it is an announcing predicate, not
          embedded under another verb — but see Caveat below)
      (b) at least one advcl sibling (i.e. a token whose head is the same as
          the speech verb's head, deprel="advcl")  OR  an advcl dependent of
          the speech verb itself (advcl may hang on the speech verb directly
          in some parse trees)
    Then compare the v2-mine line of the speech verb to the line of the advcl
    root:
      - same line → STRONG-SPLIT-CANDIDATE
      - different line → PASS (already split)

Caveat: BofM parses frequently attach speech verbs as parataxis under the
    AICTP "pass" verb. This does not disqualify them — Rule 28 applies
    regardless of whether the speech verb is the sentence root or a parataxis
    dependent.

Speech verb lemma set (per canon §5 Rule 28 cross-reference to Rule 17):
    say, speak, declare, cry, answer — plus surface forms spake, saith,
    answered (lemmatised by the parser).

Comparison target: 5-machinery/validators/colometry/validate_rule_28_speech_act_after_frame.py

The frame join (atu-method 1-method/framework.md, quoted verbatim): w106 (f) "(1) **every fronted temporal
clause joins its main clause below the outer bound, given or new**, a join-default"; w101 (a), FW-KEEP-JD,
"A fronted conditional, causal, concessive or proportional clause joins its main clause by default, as a
temporal one does" ... "below the outer bound length never releases it"; w100 (a), after "And it came to
pass", "any circumstance, phrase or clause, joins the main clause it introduces by default"; w139 (a), "A
fronted purpose clause joins its main clause too". So a FRONTED frame (its first word before the speech verb and
its subject) of a joined type (frame_join_bound.frame_join_kind: its leftmost subordinator, read as seam_sim.py's
frame_kind reads it - temporal, conditional, causal, concessive, purpose; the not-ruled since / except / unless
left out; "as" never reaches here, _is_frame_advcl leaves it out), or the formula's own circumstance (the frame
directly after "it came to pass (that)"):
    - on the speech verb's line, the whole frame on it, the line within the outer bound -> not a violation
      (FRAME-JOIN-EXEMPT; once STRONG-SPLIT-CANDIDATE);
    - on a line before the speech verb's, the joined line (frame's first line to the verb's) within the bound
      -> a violation (FRAME-SPLIT-BELOW-BOUND; once PASS);
    - past the bound -> as before.
The bound is seam_sim.py's within_bound / line_syllables (35 syllables, the "And it came to pass" frame not
counted), mirrored in frame_join_bound.py and checked against the engine's source by calibrate(), which runs
before any count is printed (m23): must-not Alma 22:15 and Mosiah 18:11 as published at 120e969; must-flag
Alma 22:15 planted with its frame alone on its line.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from validators.parsing.conllu_query import load_conllu, Sentence, Token
from validators.parsing.line_mapping import build_line_map, build_line_map_full, book_paths
# The frame join (w106 (f), w101 (a), w139 (a), w100 (a)) and the outer bound, mirrored from seam_sim.py
from validators.colometry import frame_join_bound as fjb


SPEECH_LEMMAS = {"say", "speak", "declare", "cry", "answer"}

# advcl roots to EXCLUDE — these are not temporal/causal/locative frames;
# they are participial speech-continuation markers or other non-frame adverts.
# "saying" as an advcl of a speech verb is the canonical BofM ", saying:"
# pattern (a participial introducer, not a scene-setting frame). Filtering it
# prevents the very common "spake ... saying:" construction from flooding the
# output with false Rule 28 violations.
ADVCL_EXCLUDED_LEMMAS = {"say"}   # "saying" lemma is "say"

# UD mark lemmas that unambiguously introduce temporal/causal frame adverts.
# "as" is excluded: it is ambiguous between temporal ("as he walked") and
# comparative ("as a man speaketh") — both parse as advcl but only the former
# is a Rule 28 scene-setting frame. Using only unambiguous subordinators
# keeps false positives minimal.
FRAME_MARK_LEMMAS = {
    "after", "when", "while", "before", "since",
    "until", "because", "though", "although", "lest", "except",
}

BOOKS = [
    "1nephi", "2nephi", "jacob", "enos", "jarom", "omni",
    "words-of-mormon", "mosiah", "alma", "helaman",
    "3nephi", "4nephi", "mormon", "ether", "moroni",
]


import os as _os_full_report


def _show(n):
    """BOFM_FULL_REPORT=1 prints every record (5-machinery/scripts/violation_diff.py, a7)."""
    return None if _os_full_report.environ.get("BOFM_FULL_REPORT") else n


def _is_frame_advcl(sent: Sentence, advcl: Token, *, speech_verb: Token | None = None) -> bool:
    """
    Return True if this advcl is a genuine scene-setting frame BEFORE speech —
    not a result/consequence clause AFTER speech, a participial speech-
    continuation marker, or a comparative clause.

    Audit-driven filters (2026-05-10):
    - Result-direction filter: when speech_verb precedes advcl in token order
      AND advcl's mark is in RESULT_MARK_LEMMAS, it's a result not a frame.
      Example: "I did speak many words ... that they were pacified" — frame
      direction is inverted.
    - Tightened aux:pass: passive participle alone isn't a scene frame; it's
      manner ("being filled with the Spirit"). Require ALSO a temporal/locative
      subordinator OR true absolute construction.

    Existing filters:
    - advcl lemma must not be in ADVCL_EXCLUDED_LEMMAS ("say" / "saying:")
    - "as if" comparative clauses excluded
    """
    if advcl.lemma in ADVCL_EXCLUDED_LEMMAS:
        return False

    # Check for a temporal/causal mark
    all_marks = [m for m in sent.dependents_of(advcl, deprel="mark")]
    mark_lemmas = {m.lemma.lower() for m in all_marks}

    # "as if" — comparative, not a scene frame
    if "as" in mark_lemmas and "if" in mark_lemmas:
        return False

    # Result-direction filter: if speech VERB precedes advcl AND mark is
    # result-introducing ("that"/"insomuch"/"until"), it's consequence not
    # frame. Skip.
    RESULT_MARK_LEMMAS = {"that", "insomuch", "until"}
    if speech_verb is not None and speech_verb.id < advcl.id:
        if mark_lemmas & RESULT_MARK_LEMMAS:
            return False

    if mark_lemmas & FRAME_MARK_LEMMAS:
        return True

    # Tightened aux:pass branch: passive participle alone is too permissive
    # (catches circumstantial-manner like "being filled with the Spirit").
    # Require either a temporal subordinator (already handled above) or a
    # true absolute construction (no shared subject — i.e., advcl has its
    # own nsubj that differs from the matrix).
    aux_pass = [a for a in sent.aux_of(advcl) if a.deprel == "aux:pass"]
    if aux_pass:
        # Check for own nsubj
        advcl_nsubj = sent.dependents_of(advcl, deprel="nsubj")
        if advcl_nsubj and speech_verb is not None:
            speech_nsubj = sent.dependents_of(speech_verb, deprel="nsubj")
            if speech_nsubj and advcl_nsubj[0].lemma != speech_nsubj[0].lemma:
                # True absolute: different subjects
                return True
        # Otherwise it's manner-circumstantial — not a frame
        return False

    return False


def _find_advcl_sibling(sent: Sentence, verb: Token) -> Token | None:  # noqa: ARG001 (used via closure)
    """
    Return the first genuine frame-advcl sibling of `verb` — a token whose
    head is the same as verb.head and whose deprel is "advcl", and which
    passes the _is_frame_advcl test.
    Also accepts a frame advcl that is a DIRECT DEPENDENT of verb (some
    parsers attach the frame advcl onto the speech verb rather than a shared
    parent).
    Returns None if none found.
    """
    # Case 1: advcl as a dependent of the speech verb
    for child in sent.dependents_of(verb, deprel="advcl"):
        if _is_frame_advcl(sent, child, speech_verb=verb):
            return child

    # Case 2: advcl as a sibling (shares the same head as the speech verb)
    if verb.head == 0:
        return None
    parent = sent.by_id(verb.head)
    if parent is None:
        return None
    for sib in sent.dependents_of(parent, deprel="advcl"):
        if sib.id != verb.id and _is_frame_advcl(sent, sib, speech_verb=verb):
            return sib
    return None


def _split_col_for_speech_clause(sent: Sentence, verb: Token, advcl: Token,
                                 verb_line: int, line_map_full: dict) -> int | None:
    """Return the column on `verb_line` where the speech-clause begins.

    Pattern: [optional CCONJ] [advcl frame] [comma] [matrix nsubj + speech verb + ...]
    Split happens between advcl frame and matrix clause. Find the rightmost
    advcl-subtree token on the line (advcl_end_id); split before the
    leftmost speech-only token whose id > advcl_end_id.

    The applier inserts a line break BEFORE the returned column:
        line N    -> advcl frame, ending at split_col-1
        line N+1  -> speech clause, starting at split_col

    Returns None if no speech-only token follows the advcl on this line.
    """
    # PUNCT-exclusion fix (2026-05-13, class-fix sweep): exclude PUNCT
    # tokens from advcl_ids so the rightmost-advcl-token computation
    # below uses grammar (word tokens), not punctuation placement.
    # Without this, a comma attached as `deprel=punct` to the advcl
    # head can have the maximum id in advcl_ids_on_line and become
    # advcl_end_id — making the split_col routing punctuation-sensitive
    # (feedback_punctuation_not_evidence). speech_ids removed as it
    # was previously dead code (no consumer).
    advcl_ids = {t.id for t in sent.subtree(advcl) if t.upos != "PUNCT"}

    # Rightmost advcl token on verb_line (the boundary marker)
    advcl_ids_on_line = [
        tid for tid in advcl_ids
        if (lc := line_map_full.get((sent.sent_id, tid))) and lc[0] == verb_line
    ]
    if not advcl_ids_on_line:
        return None
    advcl_end_id = max(advcl_ids_on_line)

    # Leftmost NON-PUNCT speech-only token that follows advcl_end_id on the
    # same line. Skipping punct tokens (comma) keeps any frame-closing comma
    # on the BEFORE line where it belongs grammatically.
    speech_only_after = [
        tok for tok in (sent.subtree(verb))
        if tok.id > advcl_end_id
        and tok.id not in advcl_ids
        and tok.upos != "PUNCT"
        and (lc := line_map_full.get((sent.sent_id, tok.id))) and lc[0] == verb_line
    ]
    if not speech_only_after:
        return None
    leftmost = min(speech_only_after, key=lambda t: t.id)
    return line_map_full[(sent.sent_id, leftmost.id)][1]


def _frame_join(sent: Sentence, verb: Token, advcl: Token, line_map: dict, v2_path) -> dict | None:
    """The frame join (frame_join_bound.py): is this advcl a FRONTED frame the canon joins to the clause it opens -
    a temporal / conditional / causal / concessive / purpose subordinator (JOIN_MARKS; w106 (f), w101 (a), w139 (a)),
    or any circumstance after the formula (w100 (a)) - and what line would the join make? Returns None when it is
    no such frame; else {"kind", "lo", "hi", "joined", "within"}: lines lo..hi (the frame's first line to the
    speech verb's) joined, and whether that line is within the outer bound (None: the span crosses a verse)."""
    frame_toks = sorted((t for t in sent.subtree(advcl) if t.upos != "PUNCT"), key=lambda t: t.id)
    if not frame_toks:
        return None
    subj = [t.id for t in sent.dependents_of(verb, deprel="nsubj")]
    if frame_toks[0].id > verb.id or any(s < frame_toks[0].id for s in subj):
        return None                                     # not fronted: the frame follows the speech verb or its subject
    fl = [line_map.get((sent.sent_id, t.id)) for t in frame_toks]
    fl = [n for n in fl if n is not None]
    verb_line = line_map.get((sent.sent_id, verb.id))
    if not fl or verb_line is None:
        return None
    lo, hi = min(fl), max(max(fl), verb_line)
    kind = fjb.frame_join_kind(sent, advcl)
    first_line = fjb.file_lines(v2_path)[lo - 1] if lo <= len(fjb.file_lines(v2_path)) else ""
    if kind is None and fjb.formula_circumstance(first_line, frame_toks[0].form):
        kind = "after the formula"                      # w100 (a): the formula's own circumstance
    if kind is None:
        return None
    joined = fjb.joined_span(v2_path, lo, hi)
    return {"kind": kind, "lo": lo, "hi": hi, "joined": joined,
            "within": None if joined is None else fjb.within_bound(joined.split()),
            "syllables": None if joined is None else fjb.line_syllables(joined.split())}


def scan_book(book_id: str, *, exempted: list | None = None, v2_path=None,
              conllu_path=None) -> tuple[list[dict], list[dict]]:
    """Return (pass_instances, violations).

    Violations bucket includes both STRONG-SPLIT-CANDIDATE (clean split_col)
    and REVIEW-REQUIRED (verb_line == advcl_line but no clean split_col —
    speech subtree minus advcl yields no tokens after advcl on the line,
    indicating the speech-tag is structurally inside the advcl rather than
    after it; not a true Rule 28 case), and FRAME-SPLIT-BELOW-BOUND (a fronted
    frame on a line before the speech verb's, the joined line within the outer
    bound: the frame join broken). exempted collects the fronted frames joined
    to the speech act within the bound (FRAME-JOIN-EXEMPT, not violations).
    v2_path / conllu_path override book_paths() (the calibration plants a text).
    """
    if v2_path is None or conllu_path is None:
        v2_path, conllu_path = book_paths(book_id)
    sentences = load_conllu(conllu_path)
    line_map = build_line_map(v2_path, conllu_path)
    line_map_full = build_line_map_full(v2_path, conllu_path)

    passes: list[dict] = []
    violations: list[dict] = []

    for sent in sentences:
        for verb in sent.find(upos="VERB", lemma_in=SPEECH_LEMMAS):
            # Condition (a): must have an nsubj dependent
            nsubj_list = sent.dependents_of(verb, deprel="nsubj")
            if not nsubj_list:
                continue

            # Condition (b): must have an advcl sibling or dependent
            advcl = _find_advcl_sibling(sent, verb)
            if advcl is None:
                continue

            # Map both to v2-mine lines
            verb_line = line_map.get((sent.sent_id, verb.id))
            advcl_line = line_map.get((sent.sent_id, advcl.id))
            if verb_line is None or advcl_line is None:
                continue

            nsubj = nsubj_list[0]
            nsubj_line = line_map.get((sent.sent_id, nsubj.id))

            record = {
                "book":       book_id,
                "sent_id":    sent.sent_id,
                "verb_form":  verb.form,
                "verb_lemma": verb.lemma,
                "verb_line":  verb_line,
                "advcl_line": advcl_line,
                "nsubj_form": nsubj.form,
                "nsubj_line": nsubj_line,
                "advcl_form": advcl.form,
            }

            fj = _frame_join(sent, verb, advcl, line_map, v2_path)
            if fj is not None and fj["within"]:
                record["frame_kind"], record["joined"], record["syllables"] = fj["kind"], fj["joined"], fj["syllables"]
                if verb_line == advcl_line and fj["lo"] == fj["hi"]:
                    # The frame join: a fronted frame joined to the speech act it opens, on one line within
                    # the outer bound, is no violation (w106 (f), w101 (a), w139 (a), w100 (a)).
                    record["bucket"] = "FRAME-JOIN-EXEMPT"
                    if exempted is not None:
                        exempted.append(record)
                    continue
                if verb_line != advcl_line and fj["hi"] > max(advcl_line, fj["lo"]):
                    # A fronted frame on a line before the speech verb's, where the joined line would be
                    # within the bound: the join-default broken ("below the outer bound length never
                    # releases it"). Once a PASS.
                    record["bucket"] = "FRAME-SPLIT-BELOW-BOUND"
                    violations.append(record)
                    continue

            if verb_line == advcl_line:
                # Speech verb merged with the advcl on the same line.
                # Compute char-offset split position for the applier.
                split_col = _split_col_for_speech_clause(
                    sent, verb, advcl, verb_line, line_map_full
                )
                record["split_col"] = split_col
                record["v2_path"] = str(v2_path)
                if split_col is None or split_col == 0:
                    # Speech-tag structurally inside (or before) advcl —
                    # not a true Rule 28 frame+announcement shape.
                    record["bucket"] = "REVIEW-REQUIRED"
                    record["review_reason"] = "no-clean-split-col"
                else:
                    record["bucket"] = "STRONG-SPLIT-CANDIDATE"
                violations.append(record)
            else:
                # Speech verb already on a different line from the advcl
                record["bucket"] = "PASS"
                passes.append(record)

    return passes, violations


# ---------------------------------------------------------------------------
# Calibration (house rule m23: a checker reports only after its calibration passes)
# ---------------------------------------------------------------------------
# First lines as published at 120e969 (FRAME_JOIN v2's release), planted verbatim so the calibration does not
# move when the edition does. (book, verse, first line(s), want, why)
CALIB_CASES = [
    ("alma", "22:15", ["And it came to pass that after Aaron had expounded these things unto him, the king said:"],
     "exempt", "must-not: the fronted after-frame joined to 'the king said:' within the bound (w106 (f), w100 (a))"),
    ("mosiah", "18:11", ["And now when the people had heard these words, they clapped their hands for joy, and exclaimed:"],
     "none", "must-not: Mosiah 18:11 joined within the bound (exclaim is no speech lemma here: no record at all)"),
    ("alma", "22:15", ["And it came to pass that after Aaron had expounded these things unto him,", "the king said:"],
     "violation", "must-flag: the same frame alone on its line, the joined line within the bound"),
]


def calibrate() -> list[str]:
    """Print each check; return the failures (empty = pass)."""
    import tempfile
    fails = []
    for check, ok, detail in fjb.engine_check():
        print(f"calibration: {check} -> {'OK' if ok else 'FAIL'}" + (f" ({detail})" if detail and not ok else ""))
        if not ok:
            fails.append(check)
    if fails:
        return fails
    with tempfile.TemporaryDirectory() as td:
        for n, (book, verse, first, want, why) in enumerate(CALIB_CASES):
            v2, cu = fjb.default_paths(book)
            planted = fjb.plant_first_line(Path(v2).read_text(encoding="utf-8").splitlines(), verse, first)
            if planted is None:
                fails.append(f"{book} {verse}: could not plant")
                print(f"calibration: {why}: {book} {verse} plant FAILED")
                continue
            p = Path(td) / f"{book}-{n}.txt"
            p.write_text("\n".join(planted) + "\n", encoding="utf-8")
            ex: list = []
            ps, vs = scan_book(book, exempted=ex, v2_path=p, conllu_path=cu)
            in_v = lambda r: fjb.verse_of_line(p, r["verb_line"]) == verse
            got_v, got_x, got_p = [r for r in vs if in_v(r)], [r for r in ex if in_v(r)], [r for r in ps if in_v(r)]
            if want == "exempt":
                ok = bool(got_x) and not got_v
            elif want == "none":
                ok = not got_v
            else:
                ok = any(r["bucket"] == "FRAME-SPLIT-BELOW-BOUND" for r in got_v) and not got_x
            detail = (f"violations {[r['bucket'] for r in got_v]}, exempt {len(got_x)}, pass {len(got_p)}"
                      + (f", joined line {(got_x or got_v)[0].get('syllables')} syllables" if (got_x or got_v) else ""))
            print(f"calibration: {why}: {book} {verse} -> {detail} -> {'OK' if ok else 'FAIL'}")
            if not ok:
                fails.append(f"{why} ({book} {verse})")
    return fails


def _print_rec(v):
    print(f"  [{v['book']}] sent={v['sent_id']}")
    print(f"    speech verb: {v['verb_form']!r} (lemma={v['verb_lemma']}) "
          f"line {v['verb_line']}")
    print(f"    advcl root:  {v['advcl_form']!r} line {v['advcl_line']}")
    print(f"    nsubj:       {v['nsubj_form']!r}")
    if v.get("joined") is not None:
        print(f"    frame join:  {v['frame_kind']}, joined {v['syllables']} syllables <= {fjb.W102_SYL}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--book", help="single book id (default: all)")
    ap.add_argument("--verbose", "-v", action="store_true")
    ap.add_argument("--calibrate", action="store_true", help="run the calibration only; exit 1 on failure")
    args = ap.parse_args()

    # m23: no count is printed unless the calibration passes (run_all then reads no RESULT
    # line and reports PARSE-FAIL)
    fails = calibrate()
    print("calibration:", "PASS" if not fails else "FAIL - " + "; ".join(fails))
    print()
    if fails or args.calibrate:
        sys.exit(1 if fails else 0)

    book_ids = [args.book] if args.book else BOOKS

    all_passes: list[dict] = []
    all_violations: list[dict] = []
    all_exempt: list[dict] = []
    books_scanned = 0

    for bid in book_ids:
        try:
            p, v = scan_book(bid, exempted=all_exempt)
        except FileNotFoundError as e:
            print(f"[skip] {bid}: {e}", file=sys.stderr)
            continue
        books_scanned += 1
        all_passes.extend(p)
        all_violations.extend(v)
        if args.verbose:
            print(f"{bid}: {len(p)} pass, {len(v)} violations")

    total = len(all_passes) + len(all_violations) + len(all_exempt)

    print("=" * 72)
    print("Rule 28 UD-query (Speech-Act Announcement After Frame) — BofM corpus")
    print("=" * 72)
    strong_violations = [v for v in all_violations if v.get("bucket") == "STRONG-SPLIT-CANDIDATE"]
    review_violations = [v for v in all_violations if v.get("bucket") == "REVIEW-REQUIRED"]
    split_violations = [v for v in all_violations if v.get("bucket") == "FRAME-SPLIT-BELOW-BOUND"]

    print(f"Books scanned:              {books_scanned}")
    print(f"Speech+advcl instances:     {total}")
    print(f"  PASS (already split):     {len(all_passes)}")
    print(f"  STRONG-SPLIT-CANDIDATE:   {len(strong_violations)}")
    print(f"  REVIEW-REQUIRED:          {len(review_violations)}")
    print(f"  FRAME-SPLIT-BELOW-BOUND:  {len(split_violations)}")
    print(f"  FRAME-JOIN-EXEMPT:        {len(all_exempt)}  (joined within the bound - not violations)")
    print()

    if split_violations:
        print("FRAME-SPLIT-BELOW-BOUND instances (a fronted frame apart from its speech act, joined line within the bound):")
        print("-" * 72)
        for v in split_violations:
            _print_rec(v)
        print()

    if strong_violations:
        print("STRONG-SPLIT-CANDIDATE instances (first 5):")
        print("-" * 72)
        for v in strong_violations[:_show(5)]:
            _print_rec(v)
        if len(strong_violations) > 5:
            print(f"  ... +{len(strong_violations) - 5} more")
        print()
    else:
        print("No STRONG-SPLIT-CANDIDATE instances found.")
        print()

    print("PASS instances (first 5):")
    print("-" * 72)
    for p in all_passes[:_show(5)]:
        print(f"  [{p['book']}] sent={p['sent_id']}")
        print(f"    speech verb: {p['verb_form']!r} (lemma={p['verb_lemma']}) "
              f"line {p['verb_line']}")
        print(f"    advcl root:  {p['advcl_form']!r} line {p['advcl_line']}")
        print(f"    nsubj:       {p['nsubj_form']!r}")
    if not all_passes:
        print("  (none detected)")
    print()

    # not violations: printed so a set-diff names where each went (violation_diff reads EXEMPT as PASS-type)
    print("FRAME-JOIN-EXEMPT instances (a fronted frame joined to its speech act, within the bound):")
    print("-" * 72)
    for v in all_exempt:
        _print_rec(v)
    if not all_exempt:
        print("  (none)")
    print()

    strong_count = sum(1 for v in all_violations if v.get("bucket") == "STRONG-SPLIT-CANDIDATE")
    review_count = sum(1 for v in all_violations if v.get("bucket") == "REVIEW-REQUIRED")
    split_count = len(split_violations)
    print(f"Frame join: frame_split={split_count} (counted in violations and strong), "
          f"frame_join_exempt={len(all_exempt)} (not)")
    # run_all.RESULT_RE reads exactly this shape (nothing after review=)
    print(f"RESULT: violations={strong_count + split_count} strong={strong_count + split_count} review={review_count}")
    sys.exit(1 if strong_count + split_count else 0)


if __name__ == "__main__":
    main()
