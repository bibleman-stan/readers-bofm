#!/usr/bin/env python3
"""
Validate Rule 28 (Speech-Act Announcement After Frame) — BofM v2-mine corpus.

Rule 28 (PROPOSED): When a speech verb's main-clause subject+verb is separated
from the direct discourse it introduces by an intervening adverbial frame
(temporal, locative, causal), the speech-act tag earns its own line.

Canonical example (Alma 22:15):
    And it came to pass that after Aaron had expounded these things unto him,  ← AICTP + temporal frame
    the king said:                                                              ← speech-tag on own line
    What shall I do...                                                          ← direct discourse

Two classifications:
  PASS              — speech-tag already on its own line, preceded by adverbial frame
  POTENTIAL-VIOLATION — speech-tag merged into the adverbial frame line

The frame join (atu-method 1-method/framework.md, quoted verbatim): w106 (f) "(1) **every fronted temporal
clause joins its main clause below the outer bound, given or new**, a join-default"; w101 (a), FW-KEEP-JD,
"A fronted conditional, causal, concessive or proportional clause joins its main clause by default, as a
temporal one does" ... "below the outer bound length never releases it"; w100 (a), after "And it came to
pass", "any circumstance, phrase or clause, joins the main clause it introduces by default". So, for a line
that OPENS with such a frame (frame_open: the formula's own circumstance, or a joined subordinator):
  - merged with its speech act on one line within the outer bound -> not a violation (FRAME-JOIN-EXEMPT;
    once POTENTIAL-VIOLATION);
  - alone on the line(s) before the speech tag - the WHOLE frame: the frame line and any stacked frame lines
    directly above it (frame_stack_start) - joined with the tag line within the bound -> a violation
    (FRAME-SPLIT-BELOW-BOUND; once PASS);
  - that whole join past the bound -> review, not a violation (FRAME-REVIEW-EXEMPT: w103 (d), FW-SIZE-OUTER,
    layout kept; once PASS);
  - merged on one line past the bound -> as before (POTENTIAL-VIOLATION).
This checker reads no parse, so it cannot see an interposed piece; the UD checkers (rule_28_ud, rule_06_ud) do.
The bound is seam_sim.py's within_bound / line_syllables (35 syllables, the "And it came to pass" frame not
counted), mirrored in frame_join_bound.py and checked against the engine's source by calibrate(), which runs
before any count is printed (m23): must-not Mosiah 18:11 as published at 120e969; must-flag Mosiah 18:11
planted with its frame alone on its line; must-not Alma 20:26 (its stacked two-line frame + tag past the bound).

Exit code: 0 if no POTENTIAL-VIOLATION / FRAME-SPLIT-BELOW-BOUND found, 1 otherwise.

Usage:
    python3 validate_rule_28_speech_act_after_frame.py
    python3 validate_rule_28_speech_act_after_frame.py --verbose
"""

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
# The frame join (w106 (f), w101 (a), w139 (a), w100 (a)) and the outer bound, mirrored from seam_sim.py
from validators.colometry import frame_join_bound as fjb  # noqa: E402
from validators.colometry.w211_opening import ruled_at  # noqa: E402

_PUBLISHED = Path(__file__).resolve().parents[3] / "legacy-data" / "text-files" / "v5-pregold"

# A line that OPENS with a fronted frame the canon joins (ours, the regex form of frame_join_bound's classes):
# leading connectives, then either the formula ("it came / shall come to pass", optional "that") - its own
# circumstance, whatever it is (w100 (a)) - or a joined subordinator: temporal (w106 (f)), conditional / causal /
# concessive (w101 (a)), purpose (w139 (a)). "before" stays out (this checker's own note: nearly always a locative
# preposition here), "because of" is a phrase, and since / except / unless are not joined (as the engine); "as" is
# (the engine's _FJ_MARK "as").
_LEAD = r"(?:(?:and|but|now|thus|yea|behold|for|then|therefore|wherefore|or|nor|o)\b[\s,]*)*"
_FORMULA = r"it\s+(?:came|shall\s+come|will\s+come)\s+to\s+pass\b[\s,]*(?:that\b[\s,]*)?(?=\w)"
_JOIN_SUBS = sorted((m for m in fjb.JOIN_MARKS if m != "before"), key=len, reverse=True)
FRAME_OPEN_RE = re.compile(
    rf"^\W*{_LEAD}(?:(?P<formula>{_FORMULA})|(?P<sub>(?:{'|'.join(_JOIN_SUBS)})\b(?!\s+of\b)))",
    re.IGNORECASE,
)


def frame_open(line: str) -> str | None:
    """The frame type a line opens with (frame_join_bound's classes), else None."""
    m = FRAME_OPEN_RE.match(line)
    if not m:
        return None
    if m.group("formula"):
        return "after the formula"
    return fjb.join_kind(m.group("sub"))

# ---------------------------------------------------------------------------
# Speech verbs that introduce direct discourse (colon-terminated)
# ---------------------------------------------------------------------------
SPEECH_VERBS_RE = re.compile(
    r"\b(?:said|answered|spake|spoke|cried|replied|declared|exclaimed|"
    r"proclaimed|commanded|testified|saith|cried)\b\s*:",
    re.IGNORECASE,
)

# Speech-tag line: line that ends with a speech verb + colon (possibly trailing space)
SPEECH_TAG_LINE_RE = re.compile(
    r"\b(?:said|answered|spake|spoke|cried|replied|declared|exclaimed|"
    r"proclaimed|commanded|testified|saith)\s*:\s*$",
    re.IGNORECASE,
)

# Adverbial-frame subordinators — conservative list, whole-word match.
# "before" excluded: nearly always a locative preposition in BofM
#   ("before the king", "before them") not a temporal subordinator.
# "because" requires a following subject (not "of") to distinguish
#   causal clause ("because he sinned") from prepositional ("because of X").
ADVCL_SUBORDINATORS_RE = re.compile(
    r"\b(?:after|when|while|since|as)\b"
    r"|"
    r"\bbecause\s+(?!of\b)",  # causal clause only, not "because of"
    re.IGNORECASE,
)

# A line with an adverbial frame ends with a comma (clause continues)
# and contains one of the subordinators above.

# Merged-violation pattern: a single line containing BOTH an adverbial-frame
# subordinator AND a colon-terminated speech verb.
# Example: "And now when Aaron heard this, his heart began to rejoice, and he said:"
# "before" excluded (see note above).
MERGED_VIOLATION_RE = re.compile(
    r"(?:"
    r"\b(?:after|when|while|since|as)\b"
    r"|"
    r"\bbecause\s+(?!of\b)"  # causal clause, not "because of"
    r")"
    r".*\b(?:said|answered|spake|spoke|cried|replied|declared|exclaimed|"
    r"proclaimed|commanded|testified|saith)\s*:",
    re.IGNORECASE,
)


import os as _os_full_report


def _show(n):
    """BOFM_FULL_REPORT=1 prints every record (5-machinery/scripts/violation_diff.py, a7)."""
    return None if _os_full_report.environ.get("BOFM_FULL_REPORT") else n


def is_verse_number(line: str) -> bool:
    """Return True if line is just a verse reference like '22:15'."""
    return bool(re.match(r"^\s*\d+:\d+\s*$", line))


def is_advcl_frame_line(line: str) -> bool:
    """
    Return True if this line looks like an adverbial frame:
    ends with a comma AND contains a subordinating conjunction.
    Conservative: require both conditions.
    """
    stripped = line.rstrip()
    if not stripped.endswith(","):
        return False
    return bool(ADVCL_SUBORDINATORS_RE.search(stripped))


def frame_stack_start(lines: list[str], j: int) -> int:
    """The first line of the frame ending on line j: j, or earlier when the lines directly above it are frame
    lines too - each opening with a joined frame (frame_open) and passing this checker's own frame-line test
    (is_advcl_frame_line) - within the verse (a stacked frame: Alma 20:26's two when-clauses)."""
    k = j
    while k - 1 >= 0 and lines[k - 1].strip() and not is_verse_number(lines[k - 1]) \
            and frame_open(lines[k - 1].rstrip()) and is_advcl_frame_line(lines[k - 1].rstrip()):
        k -= 1
    return k


def scan_file(path: Path, verbose: bool = False, exempted: list | None = None,
              reviewed: list | None = None) -> tuple[list[dict], list[dict]]:
    """
    Scan one v2-mine file.

    Returns (pass_instances, violations) where each entry is a dict. exempted collects
    the merged lines that are a fronted frame joined to its speech act within the outer
    bound (FRAME-JOIN-EXEMPT, not violations). A PASS whose frame line opens with a
    joined frame and whose joined line (frame + tag) is within the bound is a violation
    (kind FRAME-SPLIT-BELOW-BOUND): the frame join broken.
    """
    pass_instances = []
    violations = []

    lines = path.read_text(encoding="utf-8").splitlines()
    n = len(lines)

    for i, line in enumerate(lines):
        stripped = line.rstrip()

        # Skip blank lines and verse-number lines
        if not stripped or is_verse_number(stripped):
            continue

        # --- Case 2: POTENTIAL-VIOLATION candidate ---
        # Check FIRST (before PASS): a line with BOTH a subordinator AND a
        # colon-terminated speech verb is a merged violation.
        # Example: "And now when Aaron heard this, ..., and he said:"
        # Such a line also matches SPEECH_TAG_LINE_RE, so must be classified
        # here before the PASS branch can fire.
        # The frame join: a line that opens with a fronted frame and lies within the
        # outer bound is the frame joined to the clause it opens - no violation.
        if MERGED_VIOLATION_RE.search(stripped) and stripped.rstrip().endswith(":") \
                and (kind := frame_open(stripped)):
            k = frame_stack_start(lines, i)
            joined = " ".join(x.strip() for x in lines[k:i + 1])
            within = fjb.within_bound(joined.split())
            rec = {"file": path.name, "line_num": i + 1, "line": stripped, "kind": kind,
                   "syllables": fjb.line_syllables(joined.split())}
            if k == i and within:
                if exempted is not None:
                    exempted.append(rec)
                continue
            if k < i:
                # a stacked frame above this line: the WHOLE frame is split from its main clause
                rec.update({"speech_tag": stripped, "frame_line": " / ".join(x.strip() for x in lines[k:i]),
                            "frame_line_num": i, "frame_kind": kind})
                if within and ruled_at(lines, k, rec["frame_line"]):
                    continue            # w211: the ruled break after a long opening clause
                if within:
                    rec["kind"] = "FRAME-SPLIT-BELOW-BOUND"
                    violations.append(rec)
                elif reviewed is not None:
                    reviewed.append(rec)
                continue
        if MERGED_VIOLATION_RE.search(stripped) and stripped.rstrip().endswith(":"):
            violations.append(
                {
                    "file": path.name,
                    "line_num": i + 1,
                    "line": stripped,
                }
            )
            if verbose:
                print(
                    f"VIOLATION  {path.name}:{i+1}  {stripped[:90]!r}"
                )
            continue  # Classified; skip PASS check

        # --- Case 1: PASS candidate ---
        # Line N is a speech-tag-only line (ends with speech-verb + colon).
        # Check line N-1 for adverbial frame.
        if SPEECH_TAG_LINE_RE.search(stripped):
            # Find the previous non-blank, non-verse-number line
            prev_idx = i - 1
            while prev_idx >= 0 and (
                not lines[prev_idx].strip() or is_verse_number(lines[prev_idx])
            ):
                prev_idx -= 1

            if prev_idx >= 0:
                prev_line = lines[prev_idx].rstrip()
                if is_advcl_frame_line(prev_line) and prev_idx == i - 1 and (kind := frame_open(prev_line)):
                    # The WHOLE frame (the frame line and any stacked frame lines directly above it) plus the
                    # tag line, joined: within the bound, the frame alone on its line(s) breaks the join-default
                    # ("below the outer bound length never releases it"); past it, review with the layout kept
                    # (w103 (d), FW-SIZE-OUTER) - not a violation.
                    k = frame_stack_start(lines, prev_idx)
                    joined = " ".join(x.strip() for x in lines[k:i + 1])
                    rec = {
                        "file": path.name,
                        "line_num": i + 1,
                        "line": stripped,
                        "kind": "FRAME-SPLIT-BELOW-BOUND",
                        "speech_tag": stripped,
                        "frame_line": " / ".join(x.strip() for x in lines[k:i]),
                        "frame_line_num": prev_idx + 1,
                        "frame_kind": kind,
                        "syllables": fjb.line_syllables(joined.split()),
                    }
                    if fjb.within_bound(joined.split()) and ruled_at(lines, k, rec["frame_line"]):
                        continue        # w211
                    if fjb.within_bound(joined.split()):
                        violations.append(rec)
                    elif reviewed is not None:
                        rec["kind"] = fjb.REVIEW_BUCKET
                        reviewed.append(rec)
                    continue
                if is_advcl_frame_line(prev_line):
                    pass_instances.append(
                        {
                            "file": path.name,
                            "line_num": i + 1,
                            "speech_tag": stripped,
                            "frame_line": prev_line,
                            "frame_line_num": prev_idx + 1,
                        }
                    )
                    if verbose:
                        print(
                            f"PASS  {path.name}:{prev_idx+1}/{i+1}  "
                            f"{prev_line[:70]!r} / {stripped!r}"
                        )

    return pass_instances, violations


# Calibration (house rule m23: a checker reports only after its calibration passes). Mosiah 18:11's first line
# as published at 120e969 (FRAME_JOIN v2's release; Stan's test passage), planted verbatim so the calibration
# does not move when the edition does. (verse, first line(s), want, why)
CALIB_BOOK = "08-mosiah-2020-sb-v5.txt"
CALIB_CASES = [
    ("18:11", ["And now when the people had heard these words, they clapped their hands for joy, and exclaimed:"],
     "exempt", "must-not: Mosiah 18:11's when-frame joined to its clause within the bound (w106 (f))"),
    ("18:11", ["And now when the people had heard these words,", "they clapped their hands for joy, and exclaimed:"],
     "ruled", "must-not: w211 now rules this break - a long opening when-clause outside the formula (2026-12-10)"),
    ("18:11", ["And now it came to pass that when the people had heard these words,", "they clapped their hands, and said:"],
     "violation", "must-flag: a frame inside 'it came to pass that' alone on its line, the joined line within the bound"),
]
# The whole frame (atu-method's read of bcf5125): Alma 20:26 as published (main 7e91cb0), its first three lines -
# a stacked when-frame of two lines + the tag line, 15 + 17 + 11 = 43 by atu-method's count: past the bound, review
CALIB_STACKED = ("09-alma-2020-sb-v5.txt", "20:26",
                 ["And when he saw that Ammon had no desire to destroy him,",
                  "and when he also saw the great love he had for his son Lamoni,",
                  "he was astonished exceedingly, and said:"],
                 "must-not: Alma 20:26's whole stacked frame + main clause is past the bound - review, not a split")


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
    lines = (_PUBLISHED / CALIB_BOOK).read_text(encoding="utf-8").splitlines()
    with tempfile.TemporaryDirectory() as td:
        for n, (verse, first, want, why) in enumerate(CALIB_CASES):
            planted = fjb.plant_first_line(lines, verse, first)
            if planted is None:
                fails.append(f"Mosiah {verse}: could not plant")
                print(f"calibration: {why}: Mosiah {verse} plant FAILED")
                continue
            p = Path(td) / f"{n}-{CALIB_BOOK}"
            p.write_text("\n".join(planted) + "\n", encoding="utf-8")
            ex: list = []
            ps, vs = scan_file(p, exempted=ex)
            in_v = lambda r: fjb.verse_of_line(p, r["line_num"]) == verse
            got_v, got_x, got_p = [r for r in vs if in_v(r)], [r for r in ex if in_v(r)], [r for r in ps if in_v(r)]
            if want == "exempt":
                ok = bool(got_x) and not got_v
            elif want == "ruled":
                ok = not got_v
            else:
                ok = any(r.get("kind") == "FRAME-SPLIT-BELOW-BOUND" for r in got_v) and not got_x
            detail = (f"violations {[r.get('kind', 'POTENTIAL-VIOLATION') for r in got_v]}, exempt {len(got_x)}, "
                      f"pass {len(got_p)}" + (f", joined line {(got_x or got_v)[0].get('syllables')} syllables"
                                              if (got_x or got_v) else ""))
            print(f"calibration: {why}: Mosiah {verse} -> {detail} -> {'OK' if ok else 'FAIL'}")
            if not ok:
                fails.append(f"{why} (Mosiah {verse})")
        bookf, verse, first3, why = CALIB_STACKED
        src = (_PUBLISHED / bookf).read_text(encoding="utf-8").splitlines()
        body = fjb.verse_body(src, verse)
        planted = fjb.plant_verse(src, verse, first3 + (body[3:] if body else [])) if body else None
        if planted is None:
            fails.append(f"Alma {verse}: could not plant")
            print(f"calibration: {why}: Alma {verse} plant FAILED")
        else:
            p = Path(td) / f"s-{bookf}"
            p.write_text("\n".join(planted) + "\n", encoding="utf-8")
            ex, rv = [], []
            ps, vs = scan_file(p, exempted=ex, reviewed=rv)
            in_v = lambda r: fjb.verse_of_line(p, r["line_num"]) == verse
            got_v, got_r = [r for r in vs if in_v(r)], [r for r in rv if in_v(r)]
            ok = bool(got_r) and not got_v
            print(f"calibration: {why}: Alma {verse} -> violations {[r.get('kind') for r in got_v]}, review "
                  f"{len(got_r)}" + (f", whole frame + tag {got_r[0]['syllables']} syllables" if got_r else "")
                  + f" -> {'OK' if ok else 'FAIL'}")
            if not ok:
                fails.append(f"{why} (Alma {verse})")
    # the opener reads the canon's classes and nothing else (ours): a must-find per class, a must-not per exclusion
    for line, want in (("And it came to pass that after Aaron had expounded these things unto him,", "after the formula"),
                       ("Now when our hearts were depressed,", "temporal"), ("for because they yield unto the devil,", "causal"),
                       ("And because of their iniquity,", None), ("As I was journeying to see a very near kindred,", "as"),
                       ("And unless ye repent,", None),
                       ("And since he had said this,", None), ("And before the king,", None)):
        got = frame_open(line)
        ok = got == want
        print(f"calibration: frame opener {line!r} -> {got} (want {want}) -> {'OK' if ok else 'FAIL'}")
        if not ok:
            fails.append(f"frame opener {line!r}")
    return fails


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verbose", "-v", action="store_true", help="Show each match as found")
    parser.add_argument(
        "--published-dir", "--v2-dir", dest="v2_dir",
        default="legacy-data/text-files/v5-pregold",
        help="Directory containing v2-mine canonical files",
    )
    parser.add_argument("--calibrate", action="store_true", help="run the calibration only; exit 1 on failure")
    args = parser.parse_args()

    # m23: no count is printed unless the calibration passes (run_all then reads no RESULT
    # line and reports PARSE-FAIL)
    fails = calibrate()
    print("calibration:", "PASS" if not fails else "FAIL - " + "; ".join(fails))
    if fails or args.calibrate:
        sys.exit(1 if fails else 0)

    v2_dir = Path(args.v2_dir)
    if not v2_dir.exists():
        print(f"ERROR: {v2_dir} not found", file=sys.stderr)
        sys.exit(2)

    all_pass: list[dict] = []
    all_violations: list[dict] = []
    all_exempt: list[dict] = []
    all_reviewed: list[dict] = []

    files = sorted(v2_dir.glob("*-v5.txt"))
    for path in files:
        p, v = scan_file(path, verbose=args.verbose, exempted=all_exempt, reviewed=all_reviewed)
        all_pass.extend(p)
        all_violations.extend(v)

    total_speech_tags = len(all_pass) + len(all_violations)

    # Count all speech-tag+colon instances (pass + violation)
    # Violations are merged lines so are also speech-tag instances
    total_with_frame = len(all_pass) + len(all_violations)
    total_without_frame = 0  # tracked separately below

    # Re-scan to count bare speech-tag lines without advcl frame (for stats)
    bare_speech_tags = 0
    for path in files:
        lines = path.read_text(encoding="utf-8").splitlines()
        for i, line in enumerate(lines):
            stripped = line.rstrip()
            if not stripped or is_verse_number(stripped):
                continue
            if SPEECH_TAG_LINE_RE.search(stripped):
                prev_idx = i - 1
                while prev_idx >= 0 and (
                    not lines[prev_idx].strip() or is_verse_number(lines[prev_idx])
                ):
                    prev_idx -= 1
                if prev_idx < 0:
                    bare_speech_tags += 1
                    continue
                prev_line = lines[prev_idx].rstrip()
                if not is_advcl_frame_line(prev_line):
                    bare_speech_tags += 1

    total_speech_tags_all = len(all_pass) + len(all_violations) + bare_speech_tags

    merged = [v for v in all_violations if v.get("kind") != "FRAME-SPLIT-BELOW-BOUND"]
    split = [v for v in all_violations if v.get("kind") == "FRAME-SPLIT-BELOW-BOUND"]

    print()
    print("Rule 28 (Speech-Act Announcement After Frame) — BofM v2-mine corpus")
    print("=" * 72)
    print(f"Files scanned:                     {len(files)}")
    print(f"Total speech-tag+colon instances:  {total_speech_tags_all}")
    print(f"  With preceding adverbial frame:  {total_with_frame}")
    print(f"    [PASS]:               {len(all_pass):4d}  (already split — speech-tag on own line)")
    print(f"    [POTENTIAL-VIOLATION]:{len(merged):4d}  (currently merged, past the bound or no joined frame)")
    print(f"    [FRAME-SPLIT-BELOW-BOUND]:{len(split):4d}  (a fronted frame alone on its line, joined within the bound)")
    print(f"    [FRAME-JOIN-EXEMPT]:{len(all_exempt):4d}  (a fronted frame joined within the bound - not violations)")
    print(f"    [FRAME-REVIEW-EXEMPT]:{len(all_reviewed):4d}  (the whole frame + tag past the bound - review, not violations)")
    print(f"  Without preceding frame:{bare_speech_tags:4d}  (not Rule 28 territory)")
    print()

    if merged:
        print("POTENTIAL-VIOLATION instances:")
        print("-" * 72)
        for v in merged:
            print(f"  [{v['file']}:{v['line_num']}]")
            print(f"    {v['line']}")
        print()
    else:
        print("POTENTIAL-VIOLATION instances: none found.")
        print()

    if split:
        print("FRAME-SPLIT-BELOW-BOUND instances (w106 (f) / w101 (a): the frame alone on its line):")
        print("-" * 72)
        for p in split:
            print(f"  [{p['file']}:{p['frame_line_num']}/{p['line_num']}]")
            print(f"    frame:  {p['frame_line']}")
            print(f"    tag:    {p['speech_tag']}")
            print(f"    joined: {p['frame_kind']}, {p['syllables']} syllables <= {fjb.W102_SYL}")
        print()

    # not violations: printed so a set-diff names where each went (violation_diff reads EXEMPT as PASS-type)
    print("FRAME-JOIN-EXEMPT instances (a fronted frame joined to its speech act, within the bound):")
    print("-" * 72)
    for v in all_exempt:
        print(f"  [{v['file']}:{v['line_num']}]")
        print(f"    {v['line']}")
        print(f"    joined: {v['kind']}, {v['syllables']} syllables <= {fjb.W102_SYL}")
    if not all_exempt:
        print("  (none)")
    print()

    print("FRAME-REVIEW-EXEMPT instances (review, not a violation: the whole frame + tag past the bound, layout kept):")
    print("-" * 72)
    for p in all_reviewed:
        print(f"  [{p['file']}:{p['frame_line_num']}/{p['line_num']}]")
        print(f"    frame:  {p['frame_line']}")
        print(f"    tag:    {p['speech_tag']}")
        print(f"    joined: {p['frame_kind']}, {p['syllables']} syllables > {fjb.W102_SYL} (w103 (d), FW-SIZE-OUTER)")
    if not all_reviewed:
        print("  (none)")
    print()

    print("PASS instances (sample, first 10):")
    print("-" * 72)
    for p in all_pass[:_show(10)]:
        print(f"  [{p['file']}:{p['frame_line_num']}/{p['line_num']}]")
        print(f"    frame:  {p['frame_line']}")
        print(f"    tag:    {p['speech_tag']}")
    if not all_pass:
        print("  (none detected)")
    print()

    print(f"RESULT: violations={len(all_violations)} strong={len(all_violations)} review=0")
    sys.exit(1 if all_violations else 0)


if __name__ == "__main__":
    main()
