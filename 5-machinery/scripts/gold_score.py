"""Score the line-break rules against Stan's hand-checked gold verses (the "yardstick").

For every gold verse, the rules ALONE produce lines (hand-pins never consulted — the
gold verses are also pinned, so scoring the deployed text would just score the pins
against themselves), once with Stan's 2026-11-30 decisions OFF and once ON. Each break
is compared with the gold:
  TP = a break both have · FP = a break the rules make that gold lacks (OVER-SPLIT)
  FN = a gold break the rules miss (OVER-MERGE — Stan's red line)
Reported overall and per genre. Read-only.

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/gold_score.py [--out report.md]
"""
import argparse, io, json, re, sys, contextlib
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO / "5-machinery" / "scripts"))
import bofm_generate as g      # noqa: E402
import bofm_decisions as d     # noqa: E402

GOLD = REPO / "private" / "substrate" / "emode-substrate" / "bofm-atu-gold-yardstick.json"
RETIRED_GOLD_NOTE = ("NOTE: the gold yardstick is RETIRED (Stan, atu-nlp-wiki w26 / readers-bofm a43, "
                     "2026-12-01). Scores below are agreement with a retired gold, not accuracy; "
                     "do not tune or select rules on them. Evaluate with the self-consistency audit.")



def alnum(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def breaks(lines):
    out, pos = set(), 0
    for ln in lines[:-1]:
        pos += len(alnum(ln)); out.add(pos)
    return out


def prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else 1.0
    r = tp / (tp + fn) if tp + fn else 1.0
    return p, r, (2 * p * r / (p + r) if p + r else 0.0)


def main():
    print(RETIRED_GOLD_NOTE, file=sys.stderr)
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    gold = json.loads(GOLD.read_text(encoding="utf-8"))
    cache = {}
    tallies = {False: defaultdict(lambda: [0, 0, 0]), True: defaultdict(lambda: [0, 0, 0])}
    skipped, changed = [], []
    for item in gold:
        book, cv = item["ref"].rsplit(" ", 1)
        c, v = (int(x) for x in cv.split(":"))
        if book not in cache:
            with contextlib.redirect_stderr(io.StringIO()):
                cache[book] = (g.read_v0(book), g.parse_book(book))
        verses, parsed = cache[book]
        text = verses.get((c, v))
        if text is None or alnum(" ".join(item["gold_lines"])) != alnum(text):
            skipped.append(item["ref"]); continue
        gb = breaks(item["gold_lines"])
        got = {}
        for on in (False, True):
            d.ACTIVE["on"] = on
            with contextlib.redirect_stderr(io.StringIO()):
                lines = g.verse_atu_lines(text, parsed.get((c, v), []))
            got[on] = lines
            rb = breaks(lines)
            for key in ("ALL", item.get("genre", "?")):
                t = tallies[on][key]
                t[0] += len(rb & gb); t[1] += len(rb - gb); t[2] += len(gb - rb)
        if got[False] != got[True]:
            changed.append(item["ref"])
    d.ACTIVE["on"] = True

    keys = ["ALL"] + sorted(k for k in tallies[True] if k != "ALL")
    R = ["# Gold-yardstick score — rules alone, decisions OFF vs ON", "",
         f"Gold: `{GOLD.relative_to(REPO)}` ({len(gold)} verses; {len(gold) - len(skipped)} scored"
         + (f"; skipped for text mismatch: {', '.join(skipped)}" if skipped else "") + "). "
         "Hand-pins are not consulted. *Over-split* = breaks the rules make that the gold does "
         "not; *over-merge* = gold breaks the rules miss. F1 combines both (1.0 = perfect).", "",
         f"Verses whose lines the decisions change: {len(changed)}.", "",
         "| genre | F1 OFF | F1 ON | over-split OFF → ON | over-merge OFF → ON |",
         "|---|---:|---:|---:|---:|"]
    for k in keys:
        off, on = tallies[False][k], tallies[True][k]
        R.append(f"| {k} | {prf(*off)[2]:.3f} | {prf(*on)[2]:.3f} | {off[1]} → {on[1]} | {off[2]} → {on[2]} |")
    report = "\n".join(R) + "\n"
    print(report)
    if a.out:
        Path(a.out).write_text(report, encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
