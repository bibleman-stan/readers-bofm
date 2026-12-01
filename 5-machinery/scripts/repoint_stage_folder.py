"""Repoint one stage-folder name to its m42 name in an EXPLICIT list of files (code + living
docs). Never walks archives or dated records - those keep the old name (m42 guard 2: a
retired name is never reused, so an old record naming it can only mean the old folder).

    py -3 5-machinery/scripts/repoint_stage_folder.py OLD NEW file1 file2 ... [--write]

Prints every line it would change; --write applies. Refuses a file where OLD does not
occur (a stale list is a sign the inventory drifted).
"""
import re, sys
from pathlib import Path

args = [a for a in sys.argv[1:] if a != "--write"]
old, new, files = args[0], args[1], args[2:]
rx = re.compile(re.escape(old) + r"(?![\w-])")     # whole name only ("v2-adjudicated", not a longer name)
total = 0
for f in files:
    p = Path(f)
    text = p.read_text(encoding="utf-8")
    hits = [(n, ln) for n, ln in enumerate(text.splitlines(), 1) if rx.search(ln)]
    if not hits:
        sys.exit(f"REFUSED: {f} has no '{old}' - inventory is stale")
    for n, ln in hits:
        print(f"{f}:{n}: {ln.strip()[:140]}")
    total += len(hits)
    if "--write" in sys.argv:
        nl = "\r\n" if "\r\n" in text else "\n"
        p.write_bytes(rx.sub(new, text).replace("\r\n", "\n").replace("\n", nl).encode("utf-8"))
print(f"{total} lines in {len(files)} files" + (" - written" if "--write" in sys.argv else " (dry run)"))
