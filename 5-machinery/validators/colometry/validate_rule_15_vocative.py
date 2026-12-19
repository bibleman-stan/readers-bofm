#!/usr/bin/env python3
"""
Validate Rule 15 (forms of address) across the BofM corpus - rewritten to m65, 2026-12-04.

SUPERSESSION. The 2026-04-26 version ("true vocatives earn their own line; the vocative may not be
merged with the main clause that follows") is older than m65 and says the opposite of current canon.
atu-method, 2026-12-04, on the increment-26 gate rise at Moroni 7:14. Canon now (atu-method
1-method/framework.md):

  l.69  "The break before an interjection or a form of address is licensed, but it does not stand as
        a line by itself: it stays on its frame's line or on the clause it opens - except that a form
        of address that is the quoted speaker's whole turn starts its own line ... Inside a longer
        turn the address stays with its clause (m65, Stan 2026-12-02)."
  l.90  "A bare function word, an interjection, a hortatory particle or a form of address never
        stands as a line by itself, save the whole-turn address of m33 and m65."

What it flags (two kinds, both printed as [DEVIATION] <file>:<line>):
  LONE   a line that is only a form of address - after any opening particles (And now, Yea,
         Behold, Wherefore, O, ...) and before closing punctuation, nothing but one or more
         address phrases ("my beloved brethren,", "My friends and my brethren,", "O Lord,").
         Not flagged: the quoted speaker's whole turn (the line closes the turn: it ends in . ! ?),
         a line opened by a bare "and" / "or" (a list member, not an address), and a line whose
         previous line ends on a word that takes the phrase as its object ("unto", "spake", ...).
         Nor a phrase after a bare "behold" that the next line modifies with a relative (3 Ne 11:7
         "Behold my Beloved Son, / in whom I am well pleased": behold's object).
  SPLIT  an address split inside itself across two lines ("my beloved / brethren,") - the part of
         the old rule that still holds.

Known limit: a bare proper-name address ("Nephi,") is not recognised; the phrase list is the
common-noun forms of address plus the O-forms.

In-script calibration (m23): must-flag deployed Moroni 7:14 ("my beloved brethren," alone) and a
split address; must-pass the merged Moroni 7:14, a whole-turn address, and a list member. A failed
calibration refuses to report (exit 2).

Exit code: 0 if zero violations, 1 if violations found, 2 if calibration fails.

Usage:
    python3 validate_rule_15_vocative.py [--verbose]
"""

import argparse
import re
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[3]
CORPUS_DIR = REPO_ROOT / "legacy-data" / "text-files" / "v5-pregold"

# One address phrase: the common-noun forms (optionally "O", "ye", "my", "beloved", "fellow") with an
# optional following name ("my son Helaman"), or an O-form ("O Lord", "O ye Nephites", "O house of Israel").
_NOUN = (r"brethren|brother|brothers|sons?|daughters?|children|people|friends|kindred|"
         r"servants|laborers|fellow\s+servants|fellow\s+laborers|men")
_COMMON = (r"(?:O\s+)?(?:ye\s+)?(?:my\s+)?(?:(?:dearly\s+)?beloved\s+)?(?:" + _NOUN + r")"
           r"(?:\s+[A-Z][a-z]+)?")
_OFORM = (r"O\s+(?:Lord(?:\s+God(?:\s+Almighty)?|\s+our\s+God|\s+my\s+God)?|God|my\s+God|Father|"
          r"house\s+of\s+(?:Israel|Jacob)|ye\s+[a-z]+(?:\s+[a-z]+){0,3})")
ADDR = r"(?:" + _OFORM + r"|" + _COMMON + r")"
ADDR_SEQ = r"(?:" + ADDR + r")(?:\s*,?\s+(?:and\s+)?" + ADDR + r")*"
LEAD = r"(?:(?:and\s+now|now|yea|behold|wherefore|therefore|but|for|o|then|and|or)\s*,?\s+)*"
LONE_RE = re.compile(r"^\s*(?P<lead>" + LEAD + r")(?P<addr>" + ADDR_SEQ + r")\s*(?P<end>[,;:.!?]*)\s*$",
                     re.IGNORECASE)
BARE_LIST_LEAD = re.compile(r"^\s*(?:and|or)\s*$", re.IGNORECASE)
# a previous line ending on one of these takes the phrase as its object or complement, not as an address
OBJECT_END_RE = re.compile(
    r"\b(unto|with|of|among|to|for|by|upon|against|over|behind|before|after|seeing|loved|persuade|"
    r"spake|went|commanded|sent|preach|preached|teach|cried|rebuked|exhort|exhorted|all|the|and|or)\s*$",
    re.IGNORECASE)
# after a bare "behold" (the verb, not the interjection), a next line opening with a relative modifies the phrase:
# the phrase is behold's object, not an address (3 Ne 11:7)
BEHOLD_OBJ_NEXT = re.compile(r"^\s*(?:in\s+whom|of\s+whom|whom|who|which|that)(?!\w)", re.IGNORECASE)
# multi-word addresses that may not be split across a line end
SPLIT_PHRASES = [r"my beloved brethren", r"my beloved son", r"my dearly beloved brethren", r"my beloved people",
                 r"O Lord God", r"O Lord our God", r"O Lord God Almighty", r"O house of Israel",
                 r"O ye Nephites", r"O ye Lamanites", r"O ye gentiles", r"O my brethren", r"O my son"]


def lone_address(prev, line, nxt=None):
    """True when `line` is a form of address standing alone (l.69/l.90), not a whole turn."""
    m = LONE_RE.match(line)
    if not m:
        return False
    if re.search(r"[.!?]", m.group("end")):          # closes the turn: the whole-turn address of m33 / m65
        return False
    if BARE_LIST_LEAD.match(m.group("lead") or "") and m.group("lead").strip():
        return False                                  # "and my brethren," - a list member
    if prev is not None and OBJECT_END_RE.search(prev.rstrip(" ,;:")):
        return False
    if re.search(r"(?<!\w)behold\s+$", m.group("lead") or "", re.IGNORECASE) and nxt and BEHOLD_OBJ_NEXT.match(nxt):
        return False                                  # "Behold my Beloved Son, / in whom ..." - behold's object
    return True


def split_address(a, b):
    """True when a multi-word address runs across the end of line a into line b."""
    tail, head = a.rstrip(), b.lstrip()
    joined = tail + " " + head
    cut = len(tail)
    for ph in SPLIT_PHRASES:
        for m in re.finditer(r"(?<!\w)" + ph + r"(?!\w)", joined, re.IGNORECASE):
            if m.start() < cut < m.end():
                return True
    return False


def scan_lines(lines):
    """Return [(index, kind)] over one book's lines; verse markers reset the context."""
    out, prev = [], None
    for i, raw in enumerate(lines):
        nxt = lines[i + 1].strip() if i + 1 < len(lines) else None
        s = raw.strip()
        if not s or re.fullmatch(r"\d+:\d+", s):
            prev = None
            continue
        if lone_address(prev, s, nxt):
            out.append((i, "LONE"))
        elif prev is not None and split_address(prev, s):
            out.append((i, "SPLIT"))
        prev = s
    return out


def calibrate():
    """m23: the detector finds its known cases and leaves its known non-cases."""
    flag = lambda L: [k for _, k in scan_lines(L)]
    # must-flag: deployed Moroni 7:14
    assert flag(["7:14", "Wherefore, take heed,", "my beloved brethren,",
                 "that ye do not judge that which is evil to be of God,"]) == ["LONE"], "calibration: Moroni 7:14 deployed"
    # must-flag: the opening-particle form (2 Ne 10:20 shape) and a split address
    assert flag(["10:20", "And now, my beloved brethren,", "seeing that our merciful God has given us"]) == ["LONE"], \
        "calibration: 'And now, my beloved brethren,' alone"
    assert flag(["1:1", "And now, my beloved", "brethren, I would that ye should remember"]) == ["SPLIT"], \
        "calibration: a split address"
    # must-pass: the candidate's Moroni 7:14, a whole-turn address, a list member, an object
    assert flag(["7:14", "Wherefore, take heed, my beloved brethren, that ye do not judge that which is evil to be of God,"]) == [], \
        "calibration: Moroni 7:14 merged"
    assert flag(["1:1", "And he said unto me:", "My son."]) == [], "calibration: a whole-turn address"
    assert flag(["1:1", "And I took my wife,", "and my sons,", "and departed"]) == [], "calibration: a list member"
    assert flag(["1:1", "and I spake unto", "my brethren,", "saying"]) == [], "calibration: an object"
    assert flag(["11:7", "Behold my Beloved Son,", "in whom I am well pleased,"]) == [], "calibration: 3 Ne 11:7 behold's object"
    assert flag(["15:4", "But behold my brethren,", "the Lamanites hath he hated"]) == ["LONE"], "calibration: Hel 15:4 an address"


def scan_file(path: Path):
    lines = path.read_text(encoding="utf-8").splitlines()
    return [(i + 1, lines[i], k) for i, k in scan_lines(lines)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args()

    print("=" * 72)
    print("Rule 15 (forms of address, m65: never a line by itself, save a whole turn) validator")
    print("=" * 72)
    print()
    try:
        calibrate()
    except AssertionError as e:
        print(f"CALIBRATION FAILED - refusing to report: {e}")
        return 2

    files = sorted(CORPUS_DIR.glob("*-v5.txt"))
    total = 0
    for path in files:
        violations = scan_file(path)
        if args.verbose:
            for line_no, line, kind in violations:
                print(f"[DEVIATION]  {path.name}:{line_no}")
                print(f"    {kind}: {line[:120]}")
                print()
        total += len(violations)

    print(f"Files scanned: {len(files)}")
    print(f"Violations found: {total}")
    print()
    if total == 0:
        print("No violations found. Rule 15 (m65) compliance is clean.")
        return 0
    if not args.verbose:
        print("Re-run with --verbose to see each violation: a form of address alone on a line (l.69 / l.90) "
              "or split inside itself.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
