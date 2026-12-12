"""Close a pending decision: remove its entry from bofm-pending-decisions.md and add its row to
bofm-decision-log.md under the same ID (memory: decisions-queue-and-log).
    python close_decision.py a48 "2026-12-01" "<ruling cell>" "<where cell>"
"""
import re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent


def main():
    did, date, ruling, where = sys.argv[1:5]
    p = REPO / "bofm-pending-decisions.md"
    s = p.read_text(encoding="utf-8")
    m = re.search(rf"^### {did} — .*?(?=^### a\d+ —|\Z)", s, re.S | re.M)
    assert m, f"{did} not found in bofm-pending-decisions.md"
    s = s[:m.start()] + s[m.end():]
    p.write_text(s, encoding="utf-8", newline="")
    d = REPO / "bofm-decision-log.md"
    lines = d.read_text(encoding="utf-8").split("\n")
    assert not any(l.startswith(f"| **{did}** |") for l in lines), f"{did} already in the log"
    last = max(i for i, l in enumerate(lines) if re.match(r"^\| \*\*a\d+\*\* \|", l))
    lines.insert(last + 1, f"| **{did}** | {date} | {ruling} | {where} |")
    d.write_text("\n".join(lines), encoding="utf-8", newline="")
    print(f"closed {did}")


if __name__ == "__main__":
    main()
