"""Line-cut refusal check (atu-method ledger LEVER2_INPUT_BREAKS_STALE, 2026-12-17): every output line is a
character-exact cut of its verse text. A line edge may fall at whitespace or at a no-space junction ("God" /
"--Cursed", the edition's glued-dash convention); the text INSIDE a line never changes. Concretely, for each verse:
  (1) each line, stripped, is a contiguous substring of the verse text, the lines in order; and
  (2) the lines, rejoined with the text's own spacing between them, equal the verse text exactly
      (nothing skipped, nothing added, nothing between two lines but whitespace).
A join that always adds " " breaks (1) at a no-space junction: 2 Ne 33:11 "judge ye--for Christ" rendered
"judge ye-- for Christ". bofm_decisions joins restore the verse's own spacing (_seam) for that reason.

Calibrated on every call (m23): the planted 2 Ne 33:11 line and a space planted at a glued dash are caught, and the
corrected line and a glued-dash line edge pass; a failed calibration refuses (AssertionError) before any check runs.

    python 5-machinery/scripts/line_cut_check.py [folder]      # default data/text-files/v4-assembled
Prints each failing verse's ref and the junction where it breaks (a few characters, never whole lines); exit 1 on any.
A cross-verse merge (v4-editorial/cross-verse-merges.json) is checked as one text: the two verses joined by a space,
the merge's marker character taken out.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent


def cut_problems(verse_text, lines):
    """[] when `lines` are a character-exact cut of `verse_text`; otherwise one plain-language problem per fault
    (each with a short excerpt at the fault). Placement is sequential: line n is looked for after line n-1 ends, so
    a repeated phrase cannot be matched out of order."""
    probs, pos, rebuilt = [], 0, []
    for n, ln in enumerate(lines, 1):
        s = ln.strip()
        if not s:
            probs.append(f"line {n} is empty")
            continue
        k = verse_text.find(s, pos)
        if k < 0:
            # where the line stops matching the text that follows the previous line
            at = pos + len(verse_text[pos:]) - len(verse_text[pos:].lstrip())
            d = next((i for i, (a, b) in enumerate(zip(s, verse_text[at:])) if a != b), min(len(s), len(verse_text) - at))
            probs.append(f"line {n} is not a cut of the text: line has {s[max(0, d - 8):d + 8]!r}, "
                         f"text has {verse_text[at + max(0, d - 8):at + d + 8]!r}")
            return probs                        # the lines after it cannot be placed
        gap = verse_text[pos:k]
        if gap.strip():
            probs.append(f"text before line {n} is on no line: {gap.strip()[:24]!r}")
        rebuilt += [gap, s]
        pos = k + len(s)
    if verse_text[pos:].strip():
        probs.append(f"text after the last line is on no line: {verse_text[pos:].strip()[:24]!r}")
    rebuilt.append(verse_text[pos:])
    if not probs and "".join(rebuilt) != verse_text:
        probs.append("the lines rejoined with the text's own spacing do not equal the text")
    return probs


# Calibration fixtures: the verse texts are v0 (public domain); the line sets are this generator's own output.
_V_2NE_33_11 = ("And if they are not the words of Christ, judge ye--for Christ will show unto you, with power and great "
                "glory, that they are his words, at the last day; and you and I shall stand face to face before his bar; "
                "and ye shall know that I have been commanded of him to write these things, notwithstanding my weakness.")
_L_2NE_33_11_OLD = ["And if they are not the words of Christ,",
                    "judge ye-- for Christ will show unto you, with power and great glory, that they are his words, at the last day;",
                    "and you and I shall stand face to face before his bar;",
                    "and ye shall know that I have been commanded of him to write these things, notwithstanding my weakness."]
_L_2NE_33_11_NEW = [_L_2NE_33_11_OLD[0], _L_2NE_33_11_OLD[1].replace("ye-- for", "ye--for")] + _L_2NE_33_11_OLD[2:]
_V_ALMA_45_16 = ("And he said: Thus saith the Lord God--Cursed shall be the land, yea, this land, unto every nation, kindred, "
                 "tongue, and people, unto destruction, which do wickedly, when they are fully ripe; and as I have said so "
                 "shall it be; for this is the cursing and the blessing of God upon the land, for the Lord cannot look upon "
                 "sin with the least degree of allowance.")
_L_ALMA_45_16 = ["And he said:", "Thus saith the Lord God", "--Cursed shall be the land,", "yea, this land,",
                 "unto every nation, kindred, tongue, and people, unto destruction, which do wickedly, when they are fully ripe;",
                 "and as I have said so shall it be;", "for this is the cursing and the blessing of God upon the land,",
                 "for the Lord cannot look upon sin with the least degree of allowance."]


def calibrate(say=None):
    """Refuses (AssertionError) unless the planted faults are caught and the must-pass cuts pass."""
    out = []
    old = cut_problems(_V_2NE_33_11, _L_2NE_33_11_OLD)
    assert old and old[0].startswith("line 2 "), ("planted 2 Ne 33:11 'judge ye-- for Christ' not caught", old)
    out.append(f"planted 2 Ne 33:11 old line caught: {old[0]}")
    assert cut_problems(_V_2NE_33_11, _L_2NE_33_11_NEW) == [], "corrected 2 Ne 33:11 refused"
    out.append("corrected 2 Ne 33:11 passes")
    assert cut_problems(_V_ALMA_45_16, _L_ALMA_45_16) == [], "glued-dash line edge (Alma 45:16 'God' / '--Cursed') refused"
    out.append("glued-dash line edge Alma 45:16 'the Lord God' / '--Cursed' passes")
    glued = _L_ALMA_45_16[:1] + [_L_ALMA_45_16[1] + " " + _L_ALMA_45_16[2]] + _L_ALMA_45_16[3:]
    p = cut_problems(_V_ALMA_45_16, glued)
    assert p and p[0].startswith("line 2 "), ("planted space at a glued dash not caught", p)
    out.append("planted space at a glued dash caught")
    p = cut_problems(_V_ALMA_45_16, _L_ALMA_45_16[:3] + _L_ALMA_45_16[4:])
    assert p and "on no line" in p[0], ("planted dropped line not caught", p)
    out.append("planted dropped line caught")
    p = cut_problems(_V_ALMA_45_16, _L_ALMA_45_16[1:2] + _L_ALMA_45_16[:1] + _L_ALMA_45_16[2:])
    assert p, "planted out-of-order lines not caught"
    out.append("planted out-of-order lines caught")
    if say:
        for x in out:
            say(f"  calibration: {x}")
    return out


def read_folder_file(path):
    """{(c, v): [lines]} from a v4-assembled / v5 file (verse marker "c:v", one line per unit, blank between)."""
    out, cur = {}, None
    for ln in Path(path).read_text(encoding="utf-8").splitlines():
        m = re.fullmatch(r"(\d+):(\d+)", ln.strip())
        if m:
            cur = (int(m.group(1)), int(m.group(2)))
            out[cur] = []
        elif cur is not None and ln.strip():
            out[cur].append(ln)
    return out


def check_book(book, path, verses, merges):
    """{(c, v): [problems]} for one book's file. `verses` = read_v0(book); `merges` = the cross-verse merges."""
    got = read_folder_file(path)
    bad, done = {}, set()
    for key in sorted(set(verses) | set(got)):
        if key in done:
            continue
        if key not in got or key not in verses:
            bad[key] = ["verse missing from the " + ("file" if key not in got else "verse text")]
            continue
        text, lines = verses[key], got[key]
        mg = merges.get(f"{book} {key[0]}:{key[1]}")
        if mg:
            c2, v2 = (int(x) for x in mg["second_ref"].rsplit(" ", 1)[1].split(":"))
            mark = mg.get("marker_char", "")
            if mark and (c2, v2) in got and any(mark in x for x in lines):
                text = text + " " + verses[(c2, v2)]
                lines = [x.replace(mark, "") for x in lines] + got[(c2, v2)]
                done.add((c2, v2))
        p = cut_problems(text, lines)
        if p:
            bad[key] = p
    return bad


def check_folder(folder, say=print, redact=lambda book, key: False):
    """Check every book file in `folder` (names from booklist.txt). Calibrates first. Returns {book: {(c, v): problems}}.
    `redact(book, key)` -> True prints the ref only (frozen gold chapters)."""
    calibrate(say)
    import bofm_generate as g
    merges = g._load_cross_verse_merges()
    res = {}
    for book in g.BOOKFILE:
        path = Path(folder) / g._published_target(book).name
        verses = g.read_v0(book)
        bad = check_book(book, path, verses, merges)
        res[book] = bad
        say(f"{book}: {len(verses)} verses, {len(bad)} failing")
        for (c, v), probs in sorted(bad.items()):
            if redact(book, (c, v)):
                say(f"  {book} {c}:{v}: {len(probs)} problem(s) [frozen gold chapter: lines not shown]")
            else:
                for x in probs:
                    say(f"  {book} {c}:{v}: {x}")
    return res


def main():
    sys.path.insert(0, str(HERE))
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "data" / "text-files" / "v4-assembled"
    res = check_folder(folder)
    n = sum(len(b) for b in res.values())
    print(f"line-cut check over {folder}: {n} failing verse(s)")
    sys.exit(1 if n else 0)


if __name__ == "__main__":
    main()
