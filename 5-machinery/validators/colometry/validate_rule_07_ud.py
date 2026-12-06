"""
Rule 7 (purpose clauses) - UD-query implementation, CORRECTED 2026-12-04 to the current canon (atu-method, on the
increment-29 gate rise at 2 Ne 27:15).

SUPERSESSION. The 2026-05 version ("BREAK before 'that'": any matrix + purpose that-clause on one line was a violation)
enforced BOFM-R7's retired "MUST split". Canon now (atu-method 1-method/framework.md):
  FW-KEEP-R7  "BOFM-R7 folds into one purpose keep-reason: any main verb, finite or not, capped. Its motion-verb list and
              its 'MUST split' retire."
  FW-REASON   "... a finite purpose clause keeps a21's join ..."
  m122        "The purpose ceiling stays at 17 words" (Stan 2026-12-03), measured as the engine measures it: the words of the
              line the join makes, an opening "(And) it came to pass (that)" frame not counted.

UD signature: advcl with mark 'that' and a modal aux (may, might, shall, should, will, would, ...).
Violation now: none on this path - FW-KEEP-CEIL (2026-12-06): m122's 17 is a calibration point, not a cut-off, so a joined
purpose line past 17 words is reported as a WEIGHT row (review), never counted. Before: matrix + 'that' on one line past 17. A joined purpose
line within the ceiling is the canon reading (2 Ne 27:15 "and deliver them to another, that he may show them unto the
learned, saying:", 14 words). Infinitival purpose ("to obtain the record") is not checked: its cap is m134, unruled.
The result / insomuch / so-that / Rule-26 / gifts-list filters stay (those clauses are not purpose).
In-script calibration (m23): the ceiling test must find a 20-word joined line and pass 2 Ne 27:15's line and a line
whose excess is only the "it came to pass" frame; the scan must not flag 2 Ne 27:15. A failed calibration exits 2.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from validators.parsing.conllu_query import load_conllu
from validators.parsing.line_mapping import build_line_map_full, book_paths
from validators.colometry.validate_rule_06_ud import is_elided_this_matrix


MODAL_AUX_LEMMAS = {
    "will", "shall", "may", "can", "must",
    "might", "should", "would", "could",
}

# Filter: matrix-class adjectives that route to Rule 26 (ADJ + that ccomp),
# not Rule 7 advcl-purpose. When the advcl head's parent is one of these,
# the LLM annotation likely misclassified what should be ccomp.
#
# 2026-05-10 Stan-direct decision: union of detector list + canon §5 BOFM-R26
# prose list (8 lemmas total). Conservative — no live applications retired.
RULE_26_HEAD_LEMMAS = {
    "expedient", "needful", "necessary",        # both lists
    "wisdom",                                    # NOUN-as-predicate (audit Wave 6: factual ADJ-error correction)
    "possible", "desirous", "impossible",        # canon §5 BOFM-R26 prose
    # {meet} DROPPED 2026-05-10 Wave 6 audit: 0 BoFM matrix-predicate hits
    # (takes for-infinitive or appears as noun-modifier acl)
    # Audit-driven additions (Wave 6 Draft 3 Defect C):
    "better", "well", "requisite",               # corpus-attested BOFM-R26 territory previously uncovered
}

# Filter: result-clause / consecutive-result degree markers ("so X that Y",
# "such X that Y"). When one of these adverbs scopes the matrix verb's
# modifier, the that-clause is consequence not purpose.
RESULT_DEGREE_MARKERS = {"so", "such"}


BOOKS = [
    "1nephi", "2nephi", "jacob", "enos", "jarom", "omni",
    "words-of-mormon", "mosiah", "alma", "helaman",
    "3nephi", "4nephi", "mormon", "ether", "moroni",
]


import os as _os_full_report


def _show(n):
    """BOFM_FULL_REPORT=1 prints every record (5-machinery/scripts/violation_diff.py, a7)."""
    return None if _os_full_report.environ.get("BOFM_FULL_REPORT") else n


def _preceding_tokens(sent, target_id: int, n: int) -> list:
    """Return the n tokens immediately preceding target_id in id order."""
    return [t for t in sent.tokens if target_id - n <= t.id < target_id]


def is_insomuch_that(sent, mark) -> bool:
    """Filter: 'insomuch that' is Rule 27 territory, not Rule 7."""
    for t in _preceding_tokens(sent, mark.id, 4):
        if t.lemma.lower() == "insomuch" or t.form.lower() == "insomuch":
            return True
    return False


def is_even_so_that(sent, mark) -> bool:
    """Filter: 'even so that' is an idiomatic result connector."""
    preceding = _preceding_tokens(sent, mark.id, 3)
    forms = [t.form.lower() for t in preceding]
    return "even" in forms and "so" in forms


def is_result_so_X_that(sent, head, mark) -> bool:
    """Filter: 'so X that Y' / 'such X that Y' — consecutive result, not purpose.

    Detect when the matrix head has an `advmod` or `amod` dependent (or one
    of its dependents has) with form/lemma in {so, such}.
    """
    # Walk dependents of head looking for so/such advmod
    for child in sent.dependents_of(head):
        if child.deprel in ("advmod", "amod") and child.form.lower() in RESULT_DEGREE_MARKERS:
            return True
        # Also one level deeper — "so numerous that" has 'so' as advmod of 'numerous'
        for grandchild in sent.dependents_of(child):
            if grandchild.deprel == "advmod" and grandchild.form.lower() in RESULT_DEGREE_MARKERS:
                return True
    return False


def _r26_word(tok) -> bool:
    return tok.lemma.lower() in RULE_26_HEAD_LEMMAS or tok.form.lower() in RULE_26_HEAD_LEMMAS


def is_rule_26_class(sent, head, advcl) -> bool:
    """Filter: matrix is expedient/needful/necessary etc. — Rule 26 ccomp territory.

    Rule 26 governs ADJ + that complement; the advcl tagging is likely wrong.
    """
    # Form or lemma: the list names words ("better" was added for the word itself), and the live
    # parse lemmatizes "better" as "good" (VALIDATOR_READS_STALE_PARSE, 2026-12-05).
    if _r26_word(head):
        return True
    # The advcl may be attached to a copular construction where 'expedient'
    # is the predicate ADJ. Walk up: head_of(head) might be 'be' with
    # 'expedient' as xcomp/cop's subject.
    parent = sent.head_of(head)
    if parent is not None and _r26_word(parent):
        return True
    return False


def is_moroni_gifts_list(book_id: str, line_num: int, v2_path: Path) -> bool:
    """Filter: Moroni 10:8-17 spiritual-gifts list — list-uniformity precedence
    per canon §3. The list dominant treatment governs, not Rule 7 default.
    """
    if book_id != "moroni":
        return False
    # Find the verse-number markers for 10:8 through 10:17 in v2-mine
    in_range = False
    try:
        with open(v2_path, encoding="utf-8") as f:
            for ln, raw in enumerate(f, start=1):
                stripped = raw.strip()
                if stripped == "10:8":
                    in_range = True
                if stripped == "10:18":
                    in_range = False
                if ln == line_num:
                    return in_range
    except OSError:
        pass
    return False


PURPOSE_CEIL = 17   # m122
_FRAME_RE = __import__("re").compile(r"^\s*(?:and\s+)?(?:now\s+)?it\s+came\s+to\s+pass(?:\s+that)?\b", __import__("re").I)


def line_words(text: str) -> int:
    """Words of a line as the engine counts them for m122: an opening "(And) it came to pass (that)" frame not counted."""
    import re
    m = _FRAME_RE.match(text)
    rest = text[m.end():] if m else text
    return len(re.findall(r"[\w'-]+", rest))


def past_ceiling(text: str) -> bool:
    return line_words(text) > PURPOSE_CEIL


def calibrate():
    assert past_ceiling("and he went forth into the wilderness with all his household and all his flocks that he might "
                        "preserve them alive"), "calibration: a 20-word joined purpose line must be past the ceiling"
    assert not past_ceiling("and deliver them to another, that he may show them unto the learned, saying:"), \
        "calibration: 2 Ne 27:15's joined line (14 words) is within the ceiling"
    assert not past_ceiling("And it came to pass that he went forth into the wilderness that he might preserve them alive"), \
        "calibration: the it-came-to-pass frame is not counted"


def scan_book(book_id: str) -> list[dict]:
    v2_path, conllu_path = book_paths(book_id)
    sentences = load_conllu(conllu_path)
    line_map_full = build_line_map_full(v2_path, conllu_path)
    line_map = {k: v[0] for k, v in line_map_full.items()}
    v2_lines = Path(v2_path).read_text(encoding="utf-8").splitlines()

    violations = []
    review = []
    for sent in sentences:
        for advcl in sent.find(deprel="advcl"):
            mark = sent.mark_of(advcl)
            if mark is None or mark.lemma != "that":
                continue
            modals = [a for a in sent.aux_of(advcl) if a.lemma in MODAL_AUX_LEMMAS]
            if not modals:
                continue
            head = sent.head_of(advcl)
            if head is None:
                continue

            # M4-fragment exclusion (canon §5 BOFM-R7 Exclusion 7, codified 2026-05-15):
            # when head is the elided-predicate `(and|or) (all) this` coordinate-PRON
            # fragment, BOFM-R7's split-mandate yields to §1.5 M4. Shared helper with BOFM-R6.
            if is_elided_this_matrix(sent, head, line_map):
                continue

            head_line = line_map.get((sent.sent_id, head.id))
            mark_line = line_map.get((sent.sent_id, mark.id))
            if head_line is None or mark_line is None:
                continue
            if head_line != mark_line:
                continue  # split already exists; no violation
            # FW-KEEP-R7 / FW-REASON / m122: a joined finite purpose clause is the canon reading within the ceiling
            if not past_ceiling(v2_lines[head_line - 1] if 0 < head_line <= len(v2_lines) else ""):
                continue

            # Filters per audit findings (2026-05-10):
            skip_reason = None
            if is_insomuch_that(sent, mark):
                skip_reason = "insomuch-that-Rule-27"
            elif is_even_so_that(sent, mark):
                skip_reason = "even-so-that-result-connector"
            elif is_result_so_X_that(sent, head, advcl):
                skip_reason = "so-X-that-result-clause"
            elif is_rule_26_class(sent, head, advcl):
                skip_reason = "Rule-26-expedient-class-ccomp"
            elif is_moroni_gifts_list(book_id, head_line, v2_path):
                skip_reason = "Moroni-10-gifts-list-uniformity"

            # Char-offset of the 'that' mark token within its v2-mine line.
            # Applier splits before this column — no regex needed.
            mark_line_col = line_map_full.get((sent.sent_id, mark.id))
            split_col = mark_line_col[1] if mark_line_col is not None else None

            entry = {
                "book": book_id,
                "sent_id": sent.sent_id,
                "head_form": head.form,
                "head_lemma": head.lemma,
                "advcl_form": advcl.form,
                "modal": modals[0].form,
                "line": head_line,
                "split_col": split_col,
                "v2_path": str(v2_path),
            }
            if skip_reason:
                entry["skip_reason"] = skip_reason
                review.append(entry)
            else:
                # FW-KEEP-CEIL (atu-method on 014152d, ledger "R07 reads a calibration point as a cut-off"): "A former
                # ceiling (m122's 17 for purpose) is a calibration point, the length at which an average alternative
                # break wins, not a cut-off" - a joined purpose line past 17 words is a WEIGHT to report, not a violation
                # (1 Ne 16:17's W141 pair join, 22 words, cleared by both lenses)
                entry["skip_reason"] = "weight: past m122's 17-word calibration point (FW-KEEP-CEIL), not a cut-off"
                review.append(entry)
    return violations, review


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--book")
    ap.add_argument("--verbose", "-v", action="store_true")
    args = ap.parse_args()

    try:
        calibrate()
    except AssertionError as e:
        print(f"CALIBRATION FAILED - refusing to report: {e}")
        sys.exit(2)
    book_ids = [args.book] if args.book else BOOKS
    all_violations: list[dict] = []
    all_review: list[dict] = []
    for bid in book_ids:
        try:
            vs, rev = scan_book(bid)
        except FileNotFoundError as e:
            print(f"[skip] {bid}: {e}", file=sys.stderr)
            continue
        all_violations.extend(vs)
        all_review.extend(rev)
        if args.verbose:
            print(f"{bid}: {len(vs)} STRONG, {len(rev)} REVIEW (filtered)")

    print("=" * 72)
    print("Rule 7 UD-query — BofM corpus (joined purpose clause past the m122 ceiling)")
    print("=" * 72)
    print(f"Books scanned: {len(book_ids)}")
    print(f"STRONG-SPLIT-CANDIDATE: {len(all_violations)}")
    print(f"REVIEW (filtered):      {len(all_review)}")
    print()

    for v in all_violations[:_show(20)]:
        print(f"  [{v['book']}] sent={v['sent_id']} "
              f"matrix={v['head_form']!r} (lemma={v['head_lemma']}) "
              f"+ that {v['modal']} {v['advcl_form']}  on line {v['line']}")
    if len(all_violations) > 20:
        print(f"  ... +{len(all_violations) - 20} more")

    if all_review and args.verbose:
        print()
        print("--- REVIEW (filtered out per audit) ---")
        by_reason: dict[str, list] = {}
        for v in all_review:
            by_reason.setdefault(v["skip_reason"], []).append(v)
        for reason, items in sorted(by_reason.items()):
            print(f"  {reason}: {len(items)}")

    # m23 must-not on real text: 2 Ne 27:15's joined purpose line is never flagged
    for v in all_violations:
        if v["book"] == "2nephi":
            ln = Path(v["v2_path"]).read_text(encoding="utf-8").splitlines()[v["line"] - 1]
            if "that he may show them unto the learned" in ln:
                print("CALIBRATION FAILED - 2 Ne 27:15 flagged; refusing to report")
                sys.exit(2)
    print(f"RESULT: violations={len(all_violations)} strong={len(all_violations)} review={len(all_review)}")
    sys.exit(1 if all_violations else 0)


if __name__ == "__main__":
    main()
