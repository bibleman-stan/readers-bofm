"""Pull the pins: for every hand-pinned verse, what do the rules alone produce, and how does
it differ from the pin? (a13 part 2 — the one-time pin sort.)

Classes per pinned verse:
  same        the rules now produce the pin exactly -> the pin is redundant, drop it
  rules-finer the rules break more (pin joins something the rules split)
  rules-coarser the rules break less (rules join something the pin splits)
  mixed       both
  quote-only  differs only by the a17/a33 quotation splits (already applied to pins)
Writes a JSON (per-verse pin lines, rules lines, class) and prints the counts.

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/pin_vs_rules.py --json out.json
"""
import argparse, io, json, os, re, sys, contextlib
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO / "5-machinery" / "scripts"))
import bofm_generate as g      # noqa: E402
import bofm_decisions as d     # noqa: E402


def alnum(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def cuts(lines):
    """Break positions as alnum offsets."""
    out, pos = set(), 0
    for ln in lines[:-1]:
        pos += len(alnum(ln))
        out.add(pos)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", required=True)
    a = ap.parse_args()
    pins = json.loads((REPO / "data/text-files/v2-adjudicated/overrides.json").read_text(encoding="utf-8"))
    by_book = {}
    for key in pins:
        book, ref = key.rsplit(" ", 1)
        c, v = (int(x) for x in ref.split(":"))
        by_book.setdefault(book, []).append((c, v, key))
    rows, counts = [], Counter()
    for book, refs in by_book.items():
        with contextlib.redirect_stderr(io.StringIO()):
            verses, parsed = g.read_v0(book), g.parse_book(book)
        for c, v, key in refs:
            text = verses.get((c, v))
            if text is None:
                counts["missing verse"] += 1
                continue
            pin = d.quote_splits(pins[key])
            rules = g.verse_atu_lines(text, parsed.get((c, v), []))
            if alnum(" ".join(pin)) != alnum(text):
                cls = "pin text mismatch (pin is rejected anyway)"
            else:
                pc, rc = cuts(pin), cuts(rules)
                if pc == rc:
                    cls = "same"
                elif pc < rc:
                    cls = "rules-finer"
                elif rc < pc:
                    cls = "rules-coarser"
                else:
                    cls = "mixed"
            counts[cls] += 1
            rows.append({"key": key, "class": cls, "pin": pin, "rules": rules})
    Path(a.json).write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    for k, n in counts.most_common():
        print(f"{n:>5}  {k}")


if __name__ == "__main__":
    main()
