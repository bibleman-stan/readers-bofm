"""m42 level 4a: repoint the published-text FOLDER data/text-files/v2/ -> v5-published/ in
code, config and living docs. Book file names (*-sb-v2.txt) are NOT touched (level 4b).

Handles the three spellings the inventory found, each separately:
  text-files/v2/ ... | text-files\\v2\\ ...      (a path string)
  "text-files" / "v2"                             (pathlib join, also with ' quotes)
  "text-files", "v2"                              (os.path.join / argument list)
Explicit file list (from scan_stage_refs.py); archives, dated records, validator run logs
(.tx/) and private one-off scripts keep the old name (m42 guard 2).

    py -3 5-machinery/scripts/repoint_published_folder.py FILE ... [--write]
"""
import re, sys
from pathlib import Path

PATTERNS = [
    (re.compile(r"(text-files[/\\])v2(?=[/\\\"'`)\s]|$)"), r"\1v5-published"),
    (re.compile(r"""(["']text-files["']\s*\)?\s*/\s*\(?\s*["'])v2(["'])"""), r"\1v5-published\2"),
    (re.compile(r"""(["']text-files["']\s*,\s*["'])v2(["'])"""), r"\1v5-published\2"),
]
files = [a for a in sys.argv[1:] if a != "--write"]
total = 0
for f in files:
    p = Path(f)
    raw = p.read_bytes()
    text = raw.decode("utf-8")
    new = text
    for rx, rep in PATTERNS:
        new = rx.sub(rep, new)
    if new == text:
        sys.exit(f"REFUSED: nothing to repoint in {f} - inventory drifted")
    for n, (a, b) in enumerate(zip(text.splitlines(), new.splitlines()), 1):
        if a != b:
            print(f"{f}:{n}:\n   - {a.strip()[:150]}\n   + {b.strip()[:150]}")
            total += 1
    if "--write" in sys.argv:
        p.write_bytes(new.encode("utf-8"))
print(f"{total} lines in {len(files)} files" + (" - written" if "--write" in sys.argv else " (dry run)"))
