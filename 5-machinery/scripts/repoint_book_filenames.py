"""m42 level 4b: book file names *-2020-sb-v2.txt -> *-2020-sb-v5.txt in an EXPLICIT list of
code/config/living docs. Handles literal names, globs ("*-v2.txt") and escaped regexes
("sb-v2\\.txt"). Archives, dated records, validator run logs (.tx/) and private one-off
scripts keep the old names (m42 guard 2).

    py -3 5-machinery/scripts/repoint_book_filenames.py FILE ... [--write]
"""
import re, sys
from pathlib import Path

RX = re.compile(r"(-v)2(\\?\.txt)")
# the bare stem form, no ".txt" ("-2020-sb-v2" in a stem regex / suffix list - the scan's
# "-v2.txt" pattern cannot see it: validate_participial_phrases.py, parity_test.py)
RX_STEM = re.compile(r"(-2020-sb-v)2(?=[\"'\s)])")
files = [a for a in sys.argv[1:] if a != "--write"]
total = 0
for f in files:
    p = Path(f)
    text = p.read_bytes().decode("utf-8")
    new = RX_STEM.sub(r"\g<1>5", RX.sub(r"\g<1>5\g<2>", text))
    if new == text:
        sys.exit(f"REFUSED: nothing to repoint in {f} - inventory drifted")
    for n, (a, b) in enumerate(zip(text.splitlines(), new.splitlines()), 1):
        if a != b:
            total += 1
            if total <= 400:
                print(f"{f}:{n}: {b.strip()[:140]}")
    if "--write" in sys.argv:
        p.write_bytes(new.encode("utf-8"))
print(f"{total} lines in {len(files)} files" + (" - written" if "--write" in sys.argv else " (dry run)"))
