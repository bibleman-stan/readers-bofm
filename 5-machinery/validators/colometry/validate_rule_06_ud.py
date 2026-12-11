"""
Rule 6 (Causal Clauses Break) — UD-query implementation.

UD signature (per canon §3):
    advcl with mark = 'because'

A causal advcl introduced by 'because' should begin on its OWN line — the
break falls BEFORE 'because'. Violation: the 'because' mark token and the
matrix predicate (the head of the advcl) sit on the SAME v2-mine line
(no break exists before 'because').

Buckets:
    STRONG-SPLIT-CANDIDATE — matrix and 'because' on the same line.
    (No REVIEW tier — the UD signature is unambiguous per canon §5 Rule 6.
     The canon's only exception is "short-line contexts where the combined
     line passes the atomic-thought test," which requires human review; those
     cases are captured as REVIEW-REQUIRED when the combined line is short.)

Short-line exception: if the advcl subtree + matrix are together ≤10 content
words, route to REVIEW-REQUIRED (short combined line may pass atomic-thought
test per Rule 6 exception).

The frame join (atu-method 1-method/framework.md, FW-KEEP-JD, w101 (a), quoted verbatim): "A fronted
conditional, causal, concessive or proportional clause joins its main clause by default, as a temporal one
does" ... "No content release applies, and below the outer bound length never releases it; past the bound,
w103 (d) keeps the frame with its main clause, so protasis and apodosis are never split." For Rule 6 that is
the FRONTED because-clause (its mark before its matrix, and before the matrix's subject; once tagged REVIEW
fronted-because-needs-break-after):
    - joined to its matrix on one line within the outer bound -> not a violation (FRAME-JOIN-EXEMPT, printed,
      not counted);
    - apart from its matrix, where the WHOLE frame (every line of it, stacked frames - the matrix's other
      advcls before it - included) joined with the matrix's line is within the bound -> a violation
      (FRAME-SPLIT-BELOW-BOUND: the join-default broken); a known parse misattachment keeps its count and is
      tagged [PARSE-KNOWN: <class>] (frame_join_bound.PARSE_KNOWN);
    - apart, and that whole join past the bound -> review, not a violation (FRAME-REVIEW-EXEMPT: w103 (d),
      FW-SIZE-OUTER, review with its layout kept);
    - apart, with a piece interposed between frame and matrix (a clause, parenthetical or speech tag hanging
      outside the frame-matrix chain, read from the parse: frame_join_bound.interposed) -> review, not a
      violation (FRAME-REVIEW-EXEMPT: no frame split);
    - joined on one line past the bound -> as before (REVIEW fronted-because-needs-break-after).
The bound is seam_sim.py's within_bound / line_syllables (35 syllables, the "And it came to pass" frame not
counted), mirrored in frame_join_bound.py and checked against the engine's source by calibrate(), which runs
before any count is printed (m23): must-not 2 Ne 26:10 (joined, in the published edition); must-flag the same
verse planted with the frame alone on its line; must-flag 1 Ne 2:1 (a two-line frame + its main clause, 34);
must-not 1 Ne 19:14 ("saith the prophet" interposed: review).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from validators.parsing.conllu_query import load_conllu, Sentence, Token
from validators.parsing.line_mapping import build_line_map_full, book_paths

# ---------------------------------------------------------------------------
# Rule 17 precedence guard (canon §3.5 Tier 1 > Tier 3).
# If the advcl is nested inside a ccomp whose head is a Rule-17 governing verb,
# complement-integrity wins and BOFM-R6 must not produce a STRONG-SPLIT candidate.
# Governor list imported from the BOFM-R17 validator (source of truth).
# ---------------------------------------------------------------------------
from validators.colometry.validate_rule_17_ud import GOVERNING_LEMMAS as _R17_GOVERNING_LEMMAS
# The frame join (w101 (a), FW-KEEP-JD) and the outer bound, mirrored from seam_sim.py
from validators.colometry import frame_join_bound as fjb
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from w238 import GATED as _DENIED  # noqa: E402  (atu-nlp-wiki w238: the denied-clause verses ruled to stay joined)


import os as _os_full_report


def _show(n):
    """BOFM_FULL_REPORT=1 prints every record (5-machinery/scripts/violation_diff.py, a7)."""
    return None if _os_full_report.environ.get("BOFM_FULL_REPORT") else n


def _inside_r17_ccomp(sent: Sentence, advcl_tok: Token) -> bool:
    """Return True if the advcl_tok's because-clause is structurally subordinate
    to a Rule-17 complement-integrity relationship, meaning Rule 17 takes
    Tier-1 precedence over BOFM-R6's Tier-3 split.

    Two patterns are guarded:

    Pattern A — advcl nested inside a ccomp:
        Walk the ancestor chain of advcl_tok.  If any link is
        current.deprel == 'ccomp' with a R17-governor head, BOFM-R17 wins.

    Pattern B — advcl is a sibling of a ccomp under a R17-governor head:
        The advcl's direct head is a R17-governing verb AND that same verb
        has a ccomp dependent marked with 'that'.  The because-clause is an
        intervening modifier between the governor and its complement; splitting
        it severs the governor+ccomp bond (the Alma 41:10 pattern).
    """
    # Pattern A: walk ancestors
    current = advcl_tok
    while True:
        parent = sent.head_of(current)
        if parent is None:
            break
        if current.deprel == "ccomp":
            if parent.lemma.lower() in _R17_GOVERNING_LEMMAS:
                return True
        current = parent

    # Pattern B: advcl head is BOFM-R17 governor AND has a ccomp+that sibling
    head = sent.head_of(advcl_tok)
    if head is not None and head.lemma.lower() in _R17_GOVERNING_LEMMAS:
        for sibling in sent.dependents_of(head):
            if sibling.deprel == "ccomp" and sibling.id != advcl_tok.id:
                sibling_mark = sent.mark_of(sibling)
                if sibling_mark is not None and sibling_mark.lemma.lower() == "that":
                    return True

    return False

BOOKS = [
    "1nephi", "2nephi", "jacob", "enos", "jarom", "omni",
    "words-of-mormon", "mosiah", "alma", "helaman",
    "3nephi", "4nephi", "mormon", "ether", "moroni",
]

# Combined content-word count at or below which we flag REVIEW rather than STRONG.
SHORT_LINE_THRESHOLD = 10


def content_count(sent: Sentence, tok: Token) -> int:
    """Count non-PUNCT tokens in subtree of tok."""
    return sum(1 for t in sent.subtree(tok) if t.upos != "PUNCT")


_FINITE_XPOS = {"MD", "VBZ", "VBD", "VBP"}


def is_elided_this_matrix(sent: Sentence, matrix: Token, line_map: dict) -> bool:
    """M4-fragment exclusion (canon §5 BOFM-R6 Exclusion 5 / BOFM-R7 Exclusion 7, codified 2026-05-15).

    True if `matrix` is the elided-predicate `(and|or) (all) this` coordinate-PRON
    fragment that BOFM-R6/BOFM-R7 yield to per §1.5 M4 (fragmented-atomic-thought-unit).

    Signature (narrow lexical closed-list — `this`-PRON only):
      - matrix is PRON with lemma `this`, deprel=`conj`
      - matrix's head is VERB/AUX on a PRIOR line (elided-predicate coordinate)
      - matrix's line begins with CCONJ (and/or/nor/but) — fragment marker

    The elided-predicate signal is the `conj`-of-VERB-on-prior-line attachment.
    Finite-verb absence on the matrix line is NOT required — when the merge is
    already applied, the line will contain the subordinator-clause's finite verb,
    but the matrix portion (the `(and|or) (all) this` prefix) is still the
    elided-predicate fragment.
    """
    if matrix.upos != "PRON" or matrix.lemma != "this":
        return False
    if matrix.deprel != "conj":
        return False
    head = sent.head_of(matrix)
    if head is None or head.upos not in ("VERB", "AUX"):
        return False
    matrix_line = line_map.get((sent.sent_id, matrix.id))
    head_line = line_map.get((sent.sent_id, head.id))
    if matrix_line is None or head_line is None or head_line >= matrix_line:
        return False
    line_toks_np = [t for t in sent.tokens
                    if line_map.get((sent.sent_id, t.id)) == matrix_line
                    and t.upos != "PUNCT"]
    if not line_toks_np:
        return False
    first = min(line_toks_np, key=lambda t: t.id)
    if first.upos != "CCONJ":
        return False
    return True


def _frame_join_bound(sent: Sentence, advcl_tok: Token, mark: Token, matrix: Token, line_map: dict,
                      v2_path) -> tuple[str, dict] | None:
    """The frame join (w101 (a), FW-KEEP-JD; frame_join_bound.py) for a FRONTED because-clause (its mark before its
    matrix, and the matrix's subject after the frame's first word): the WHOLE frame (stacked frames included) and
    its matrix's line joined, measured with within_bound, and any piece interposed before the matrix. Returns
    (frame_join_bound.classify's class, the analysis), or None (not fronted; the span crosses a verse)."""
    frame_ids = [t.id for t in sent.subtree(advcl_tok) if t.upos != "PUNCT"]
    if not frame_ids or any(s.id < min(frame_ids) for s in sent.dependents_of(matrix, deprel="nsubj")):
        return None              # not fronted: the matrix's subject precedes the frame (a medial frame, as before)
    a = fjb.frame_analysis(sent, advcl_tok, matrix, line_map, v2_path)
    return (fjb.classify(a), a) if a is not None else None


def denied_join(verse: str, book_id: str, line: str) -> bool:
    """w238: this verse's ruled "because" clause stands joined on this line"""
    words = _DENIED.get(f"{book_id} {verse}")
    return bool(words) and words in line.lower() and not line.lower().startswith(words)


assert denied_join("60:13", "alma", "that the righteous are lost because they are slain;"), "calibration must-find"
assert not denied_join("60:13", "alma", "because they are slain;"), "calibration must-not: broken, not joined"
assert not denied_join("14:15", "alma", "ye are lost because they are slain"), "calibration must-not: another verse"


def scan_book(book_id: str, *, verbose: bool = False, exempted: list | None = None,
              reviewed: list | None = None, v2_path=None, conllu_path=None) -> list[dict]:
    """Findings (violations) of one book. exempted collects the fronted because-clauses joined to their matrix
    within the outer bound (FRAME-JOIN-EXEMPT, not violations); reviewed the split frames that are review, not
    violations (FRAME-REVIEW-EXEMPT: the whole frame + matrix past the bound, or an interposed piece).
    v2_path / conllu_path override book_paths() (the calibration plants a text this way)."""
    if v2_path is None or conllu_path is None:
        v2_path, conllu_path = book_paths(book_id)
    sentences = load_conllu(conllu_path)
    line_map_full = build_line_map_full(v2_path, conllu_path)
    line_map = {k: v[0] for k, v in line_map_full.items()}

    findings = []
    for sent in sentences:
        # Find all advcl tokens
        for advcl_tok in sent.find(deprel="advcl"):
            # Check for a 'mark' dependent with lemma/form 'because'
            mark = sent.mark_of(advcl_tok)
            if mark is None:
                continue
            if mark.lemma.lower() != "because" and mark.form.lower() != "because":
                continue

            # Rule 6 targets verbal causal clauses.  "because of NP" constructions
            # parse as advcl with a NOUN head (e.g. "because of their faith" →
            # advcl head = faith/NOUN).  These are PP-equivalents, not finite
            # subordinate clauses, and do not warrant a break under Rule 6.
            # Filter: advcl head must be VERB or ADJ.
            if advcl_tok.upos not in {"VERB", "ADJ"}:
                continue

            # Audit-driven filter (2026-05-10): "because of NP" leaks through
            # when the parser tags a gerund/nominalization as VERB. If the
            # advcl head has a 'case' dependent with form/lemma 'of', this is
            # a "because of" PP-equivalent, not a finite causal clause.
            has_of_case = any(
                d.deprel == "case" and (d.form.lower() == "of" or d.lemma.lower() == "of")
                for d in sent.dependents_of(advcl_tok)
            )
            if has_of_case:
                continue

            # The matrix is the head of the advcl
            matrix = sent.head_of(advcl_tok)
            if matrix is None:
                continue

            # M4-fragment exclusion (canon §5 BOFM-R6 Exclusion 5, codified 2026-05-15):
            # when matrix is the elided-predicate `(and|or) (all) this` coordinate-PRON
            # fragment, BOFM-R6's split-mandate yields to §1.5 M4 (fragmented-atomic-thought-unit).
            if is_elided_this_matrix(sent, matrix, line_map):
                continue

            matrix_line = line_map.get((sent.sent_id, matrix.id))
            because_line = line_map.get((sent.sent_id, mark.id))

            if matrix_line is None or because_line is None:
                continue
            because_fronted = mark.id < matrix.id
            verse = fjb.verse_of_line(v2_path, matrix_line)
            split_rec = lambda bucket, reason, a: {
                "book": book_id, "sent_id": sent.sent_id, "matrix_id": matrix.id,
                "matrix_form": matrix.form, "matrix_lemma": matrix.lemma, "because_id": mark.id,
                "matrix_line": matrix_line, "because_line": because_line,
                "combined_size": content_count(sent, advcl_tok) + content_count(sent, matrix),
                "bucket": bucket, "review_reason": reason, "split_col": None, "v2_path": str(v2_path),
                "sent_text": sent.text, "joined": a["joined"], "syllables": a["syllables"],
                "interposed": a["interposed"], "parse_known": fjb.parse_known_tag(book_id, verse)}
            fj = (_frame_join_bound(sent, advcl_tok, mark, matrix, line_map, v2_path)
                  if because_fronted and not _inside_r17_ccomp(sent, advcl_tok) else None)
            if fj is not None and fj[0] in ("split-within", "split-past", "interposed"):
                # The frame join (w101 (a), FW-KEEP-JD), measured on the WHOLE frame (every line of a stacked or
                # multi-line frame) plus its matrix's line: within the bound, a split is a violation ("below the
                # outer bound length never releases it"); past it, review with the layout kept (w103 (d),
                # FW-SIZE-OUTER); an interposed piece (a parenthetical, a speech tag, another clause between
                # frame and matrix) is no frame split - review. Neither review is a violation.
                if fj[0] == "split-within":
                    findings.append(split_rec("FRAME-SPLIT-BELOW-BOUND", "fronted-because-split-below-bound", fj[1]))
                elif reviewed is not None:
                    reviewed.append(split_rec(fjb.REVIEW_BUCKET, fjb.REVIEW_WHY[fj[0]], fj[1]))
                continue
            if matrix_line != because_line:
                continue  # already split, the frame join not reached — no violation, as before

            # Audit-driven filter (2026-05-10): fronted causal clauses.
            # "(For/And now,) because X, they Y" — mark token id < matrix token id
            # (because precedes matrix). Since w101 (a) (FW-KEEP-JD) the fronted
            # causal clause JOINS its matrix: on one line within the outer bound
            # it is no violation (FRAME-JOIN-EXEMPT, below); past the bound it
            # stays REVIEW (fronted-because-needs-break-after), as before.

            # Both on the same line — violation.
            # Measure combined length for short-line exception.
            advcl_size = content_count(sent, advcl_tok)
            matrix_size = content_count(sent, matrix)
            combined = advcl_size + matrix_size  # rough (may double-count matrix deps)

            # Rule 17 precedence guard (canon §3.5 Tier 1 > Tier 3):
            # if the because-advcl sits inside a ccomp under a BOFM-R17 governor,
            # complement integrity wins — demote to REVIEW-REQUIRED.
            inside_r17 = _inside_r17_ccomp(sent, advcl_tok)

            if inside_r17:
                bucket = "REVIEW-REQUIRED"
                review_reason = "r17-ccomp-precedence"
            elif fj is not None and fj[0] == "joined-within":
                if exempted is not None:
                    exempted.append({
                        "book": book_id, "sent_id": sent.sent_id, "matrix_form": matrix.form,
                        "matrix_lemma": matrix.lemma, "matrix_line": matrix_line, "combined_size": combined,
                        "review_reason": "fronted-because-needs-break-after", "joined": fj[1]["joined"],
                        "syllables": fj[1]["syllables"],
                    })
                continue
            elif because_fronted:
                bucket = "REVIEW-REQUIRED"
                review_reason = "fronted-because-needs-break-after"
            elif combined <= SHORT_LINE_THRESHOLD:
                bucket = "REVIEW-REQUIRED"
                review_reason = "short-combined-line"
            else:
                bucket = "STRONG-SPLIT-CANDIDATE"
                review_reason = None

            if denied_join(fjb.verse_of_line(v2_path, because_line), book_id,
                                                                   fjb.file_lines(v2_path)[because_line - 1]):
                continue        # w238: no break before a "because" clause that is what the sentence denies

            # Char-offset of the 'because' mark token within its v2-mine line.
            # Applier splits before this column — no regex needed.
            mark_line_col = line_map_full.get((sent.sent_id, mark.id))
            split_col = mark_line_col[1] if mark_line_col is not None else None

            findings.append({
                "book": book_id,
                "sent_id": sent.sent_id,
                "matrix_id": matrix.id,
                "matrix_form": matrix.form,
                "matrix_lemma": matrix.lemma,
                "because_id": mark.id,
                "matrix_line": matrix_line,
                "because_line": because_line,
                "combined_size": combined,
                "bucket": bucket,
                "review_reason": review_reason,
                "split_col": split_col,
                "v2_path": str(v2_path),
                "sent_text": sent.text,
            })

    return findings


# ---------------------------------------------------------------------------
# Calibration (house rule m23: a checker reports only after its calibration passes)
# ---------------------------------------------------------------------------
# 2 Ne 26:10 as published at 120e969 (FRAME_JOIN v2's release): its last line is the fronted because-clause
# joined to "therefore they must go down to hell" - within the bound (28 syllables). Planted verbatim, so the
# calibration does not move when the edition does.
CALIB_VERSE = ("2nephi", "26:10", [
    "And when these things have passed away a speedy destruction cometh unto my people;",
    "for, notwithstanding the pains of my soul, I have seen it;",
    "wherefore, I know that it shall come to pass;",
    "and they sell themselves for naught;",
    "for, for the reward of their pride and their foolishness they shall reap destruction;",
    "for because they yield unto the devil and choose works of darkness rather than light, therefore they must go down to hell.",
])
CALIB_SPLIT_AT = "rather than light,"      # the must-flag plant: the frame alone on its line
# The whole frame and the interposed piece (atu-method's read of bcf5125), as published at 120e969 / main 7e91cb0:
CALIB_MORE = [
    ("1nephi", "2:1", ["For behold, it came to pass that the Lord spake unto my father,", "yea, even in a dream,",
                       "and said unto him: Blessed art thou Lehi, because of the things which thou hast done;",
                       "and because thou hast been faithful",
                       "and declared unto this people the things which I commanded thee,",
                       "behold, they seek to take away thy life."],
     "violation", "must-flag (a two-line frame + its main clause, 8 + 16 + 10 = 34 syllables: a real split)"),
    ("1nephi", "19:14", ["And because they turn their hearts aside,",
                         "saith the prophet, and have despised the Holy One of Israel, they shall wander in the flesh, and perish,",
                         "and become a hiss and a byword,", "and be hated among all nations."],
     "review", "must-not (\"saith the prophet\" interposed inside the because-frame: review, no split)"),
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
    book, verse, body = CALIB_VERSE
    last = body[-1]
    k = last.index(CALIB_SPLIT_AT) + len(CALIB_SPLIT_AT)
    cases = [(book, verse, body, "exempt", "must-not (joined, within the bound)"),
             (book, verse, body[:-1] + [last[:k].strip(), last[k:].strip()], "violation",
              "must-flag (frame alone on its line, joined line within the bound)")] + CALIB_MORE
    with tempfile.TemporaryDirectory() as td:
        for n, (bk, vs, new_body, want, label) in enumerate(cases):
            v2, cu = fjb.default_paths(bk)
            p = fjb.plant_body(v2, vs, new_body, td, f"{n}")
            if p is None:
                fails.append(f"{bk} {vs}: could not plant")
                print(f"calibration: {label}: {bk} {vs} plant FAILED")
                continue
            ex: list = []
            rv: list = []
            fs = scan_book(bk, exempted=ex, reviewed=rv, v2_path=p, conllu_path=cu)
            in_v = lambda r: fjb.verse_of_line(p, r["matrix_line"]) == vs
            got_f, got_x, got_r = [r for r in fs if in_v(r)], [r for r in ex if in_v(r)], [r for r in rv if in_v(r)]
            if want == "exempt":
                ok = bool(got_x) and not got_f
            elif want == "review":
                ok = bool(got_r) and not got_f
            else:
                ok = any(r["bucket"] == "FRAME-SPLIT-BELOW-BOUND" for r in got_f) and not got_x
            any_ = (got_f or got_x or got_r)
            detail = (f"violations {[r['bucket'] for r in got_f]}, exempt {len(got_x)}, review "
                      f"{[r['review_reason'] for r in got_r]}"
                      + (f", whole frame + matrix {any_[0].get('syllables')} syllables" if any_ else ""))
            print(f"calibration: {label}: {bk} {vs} -> {detail} -> {'OK' if ok else 'FAIL'}")
            if not ok:
                fails.append(f"{label} {bk} {vs}")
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
    print("calibration:", "PASS" if not fails else "FAIL - " + "; ".join(fails))
    print()
    if fails or args.calibrate:
        sys.exit(1 if fails else 0)

    book_ids = [args.book] if args.book else BOOKS

    all_findings: list[dict] = []
    all_exempt: list[dict] = []
    all_reviewed: list[dict] = []
    for bid in book_ids:
        try:
            fs = scan_book(bid, verbose=args.verbose, exempted=all_exempt, reviewed=all_reviewed)
        except FileNotFoundError as e:
            print(f"[skip] {bid}: {e}", file=sys.stderr)
            continue
        all_findings.extend(fs)
        if args.verbose:
            print(f"{bid}: {len(fs)} findings")

    strong = [f for f in all_findings if f["bucket"] == "STRONG-SPLIT-CANDIDATE"]
    review = [f for f in all_findings if f["bucket"] == "REVIEW-REQUIRED"]
    split = [f for f in all_findings if f["bucket"] == "FRAME-SPLIT-BELOW-BOUND"]

    print("=" * 72)
    print("Rule 6 UD-query — Causal clauses break — BofM corpus")
    print("=" * 72)
    print(f"Books scanned:          {len(book_ids)}")
    print(f"Total findings:         {len(all_findings)}")
    print(f"  STRONG-SPLIT-CANDIDATE: {len(strong)}")
    print(f"  REVIEW-REQUIRED:        {len(review)}")
    print(f"  FRAME-SPLIT-BELOW-BOUND: {len(split)}")
    print(f"Not violations - FRAME-JOIN-EXEMPT (joined within the bound): {len(all_exempt)}")
    print(f"Not violations - FRAME-REVIEW-EXEMPT (whole frame past the bound, or interposed): {len(all_reviewed)}")
    print()

    if all_findings:
        print("--- STRONG-SPLIT-CANDIDATE (first 8) ---")
        for f in strong[:_show(8)]:
            print(f"  [{f['book']}] sent={f['sent_id']} "
                  f"matrix='{f['matrix_form']}' (lemma={f['matrix_lemma']}) "
                  f"line {f['matrix_line']} — 'because' on same line "
                  f"(combined~{f['combined_size']} words)")
            if args.verbose:
                print(f"    text: {f['sent_text'][:120]}")
        if len(strong) > 8:
            print(f"  ... +{len(strong) - 8} more")
        print()

        print("--- REVIEW-REQUIRED (first 8) ---")
        for f in review[:_show(8)]:
            print(f"  [{f['book']}] sent={f['sent_id']} "
                  f"matrix='{f['matrix_form']}' (lemma={f['matrix_lemma']}) "
                  f"line {f['matrix_line']} — combined~{f['combined_size']} words "
                  f"[{f['review_reason']}]")
            if args.verbose:
                print(f"    text: {f['sent_text'][:120]}")
        if len(review) > 8:
            print(f"  ... +{len(review) - 8} more")
        print()

        if split:
            print("--- FRAME-SPLIT-BELOW-BOUND (w101 (a): a fronted because-clause apart from its matrix) ---")
            for f in split:
                print(f"  [{f['book']}] sent={f['sent_id']} "
                      f"matrix='{f['matrix_form']}' (lemma={f['matrix_lemma']}) "
                      f"line {f['matrix_line']} — combined~{f['combined_size']} words "
                      f"[{f['review_reason']}]{f['parse_known']}")
                print(f"    joined (whole frame + matrix): {f['syllables']} syllables <= {fjb.W102_SYL}: {f['joined'][:150]}")
            print()

    # not violations: review (whole frame past the bound, or an interposed piece)
    print("--- FRAME-REVIEW-EXEMPT (review, not a violation: the whole frame past the bound, or an interposed piece) ---")
    for f in all_reviewed:
        print(f"  [{f['book']}] sent={f['sent_id']} "
              f"matrix='{f['matrix_form']}' (lemma={f['matrix_lemma']}) "
              f"line {f['matrix_line']} — [{f['review_reason']}]")
        print(f"    joined (whole frame + matrix): {f['syllables']} syllables; interposed: "
              f"{', '.join(f'{w} ({r})' for w, r in f['interposed']) or 'none'}")
    if not all_reviewed:
        print("  (none)")
    print()

    # not violations: printed so a set-diff names where each went (violation_diff reads EXEMPT as PASS-type)
    print("--- FRAME-JOIN-EXEMPT (w101 (a): fronted because-clause joined, within the bound) ---")
    for f in all_exempt:
        print(f"  [{f['book']}] sent={f['sent_id']} "
              f"matrix='{f['matrix_form']}' (lemma={f['matrix_lemma']}) "
              f"line {f['matrix_line']} — combined~{f['combined_size']} words "
              f"[{f['review_reason']}]")
        print(f"    joined: {f['syllables']} syllables <= {fjb.W102_SYL}")
    if not all_exempt:
        print("  (none)")
    print()

    print(f"Frame join: frame_split={len(split)} (counted in violations; parse-known "
          f"{sum(1 for f in split if f['parse_known'])}), frame_join_exempt={len(all_exempt)} (not), "
          f"frame_review={len(all_reviewed)} (not)")
    # run_all.RESULT_RE reads exactly this shape (nothing after review=)
    print(f"RESULT: violations={len(all_findings)} strong={len(strong)} review={len(review)}")
    sys.exit(1 if all_findings else 0)


if __name__ == "__main__":
    main()
