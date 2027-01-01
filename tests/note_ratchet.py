"""Reject either generic note formula at any location that did not have one live."""
import csv
import io
import re
from collections import Counter


GENERIC = re.compile(r"\b(?:reads differently here|reports a different wording here)\b", re.I)
FIELDS = {"book", "verse", "n", "words", "note"}


def generic_notes(data):
    rows = csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline=""), delimiter="\t", strict=True)
    if not FIELDS.issubset(rows.fieldnames or []):
        raise ValueError("missing notes columns")
    found = Counter()
    for row in rows:
        if None in row or None in row.values() or not all(row[k].strip() for k in FIELDS):
            raise ValueError(f"incomplete notes row {rows.line_num}")
        if GENERIC.search(" ".join(row["note"].split())):
            found[row["book"], row["verse"], int(row["n"]), int(row["words"])] += 1
    if rows.line_num < 2:
        raise ValueError("empty notes table")
    return found


def check_notes(previous, candidate, say):
    try:
        before, after = generic_notes(previous), generic_notes(candidate)
    except (ValueError, csv.Error) as error:
        say(f"cannot compare generic notes: {error}")
        return
    added = after - before
    print(f"Generic notes: live {sum(before.values())}, candidate {sum(after.values())}, "
          f"removed {sum((before - after).values())}, added {sum(added.values())}")
    for (book, verse, start, length), count in sorted(added.items()):
        say(f"new generic note at {book} {verse}, word {start}, span {length} ({count} added)")
