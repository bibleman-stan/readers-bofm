"""Reach report for FW-OPENER (atu-nlp-wiki w222 (a), Stan 2026-12-10): members that repeat their opening word stand one
to a line when each is about four words or more. Report only.

    python 5-machinery/scripts/w222_reach.py <out.md>

Would break: phrase members, all 4+ words, not yet one to a line. Held apart (w244): an opener of "the" / "a" / "an"
(weak by the rule itself). Not listed: pins; a break inside a set expression."""
import json, os, re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "5-machinery/scripts"))
from w71_w222_counts import verses, matched, line_starts  # noqa: E402
from w214 import al  # noqa: E402
import set_expressions as E  # noqa: E402

WEAK = {"the", "a", "an", "as"}          # "as ... as" is a comparison, not a repeated opener: doubtful, so held (w244)


def new_layout(lines, cuts):
    """the lines with a break at each letter offset in cuts; None if a cut falls inside a set expression or a word"""
    words = " ".join(lines).split()
    off, x = {}, 0
    for n, w in enumerate(words):
        off[x] = n
        x += len(al(w))
    if any(c not in off for c in cuts):
        return None
    pts = sorted({off[o] for o in line_starts(lines) if o in off} | {off[c] for c in cuts})
    if any(i < off[c] < j for c in cuts for i, j, _n in E.spans(words)):
        return None
    return [" ".join(words[a:b]) for a, b in zip(pts, pts[1:] + [len(words)])]


def main(out_path):
    os.chdir(REPO)
    pins = set(json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"])
    would, weak, errors, skipped = [], [], [], []
    for key, lines, V, err in verses():
        if err:
            errors.append((key, err))
            continue
        for opener, size, length, state, text, cuts in matched(lines, V):
            if length != "all members 4+ words" or state == "each on its own line" or key in pins:
                continue
            new = new_layout(lines, cuts)
            if new is None:
                skipped.append(key)
                continue
            (weak if opener in WEAK else would).append((key, opener, size, text, lines, new))
    assert would, "calibration: nothing found"
    show = lambda rows: sum([[f"**{k}** (opens *{o}*, {s})", "", "now:"] + [f"> {x}  " for x in old] + ["", "would be:"]
                             + [f"> {x}  " for x in new] + [""] for k, o, s, _t, old, new in rows], [])
    M = ["# Repeated openers, one member to a line (FW-OPENER; review only, nothing published)", "",
         f"- Would break: **{len(would)}** places. Held (opens only with the / a, or the 'as ... as' comparison): {len(weak)}.",
         f"- Not listed because a set expression would be cut or a word split: {len(skipped)} ({', '.join(skipped)}).",
         "- Phrases only; clause members are not read. Shorter members in long lists are the lists-in-twos step's.", "",
         "## Would break", ""] + show(would) + ["## Held", ""] + show(weak)
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).write_text("\n".join(M) + "\n", encoding="utf-8")
    from collections import Counter
    print("would", len(would), "| held", len(weak), "| skipped", len(skipped), "| errors", len(errors))
    print(Counter(r[1] for r in would).most_common(10))


if __name__ == "__main__":
    main(sys.argv[1])
