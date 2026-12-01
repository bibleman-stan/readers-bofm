"""Gold revisit sheet (Stan 2026-12-01, wiki w7/w9: "revisit some 'gold' sections and try
applying our new weighted criteria, esp. difficult ones").

For every gold verse where the rules and the gold DISAGREE, list each disputed boundary
(a break one side has and the other lacks) and grade it 1/0 on the dimensions of
atu-nlp-wiki `boundary-scoring` that the parse can compute. Nothing is tuned: the grades
are shown, summed with EQUAL weights (Zwaan's baseline), and set beside the gold mark and
the rules' mark, so Stan can re-mark the hard verses with the reasons in view.

Dimensions (each 1 = the dimension supports a break here):
  CL  clause    - the right side opens a clause of its own (a finite verb with its own
                  subject, or a subordinator-led finite clause, within its first words)
  FO  focus     - a new protagonist: the right side's subject is a name/noun not already
                  in the sentence (the a38 cue; a pronoun never counts)
  VA  vantage   - the right side opens on a new time or place frame (when / after / then /
                  until / in that day / in the … year; there / in the land …)
  PA  parallel  - the right side opens like an earlier line of the verse (same leader word
                  or same that / and / yea / for opener) - a parallel member (w7)
  AM  marker    - the right side opens with an author's discourse marker (yea, behold,
                  wherefore, therefore, nevertheless, for, now, O)
  RC  continuity- REVERSED: 1 when the right side does NOT open on a pronoun pointing back
                  (a pronoun subject signals the same scene - against a break)
  LN  length    - the line before is longer than 15 words (a detector, a5)
Register (w7) is per verse: SERMON when the verse speaks in 2nd person / present-future /
imperative, NARRATIVE when it tells in the past; shown, not summed.

Writes the full sheet (with the gold lines - local-only data) to
private/gold-revisit-<date>.md and prints a counts summary.
    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/gold_revisit.py [--date YYYY-MM-DD]
Calibration (m23): asserts a known break-worthy boundary scores high and a known join
scores low before writing anything.
"""
import argparse, io, json, re, sys, contextlib
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO / "5-machinery" / "scripts"))
import bofm_generate as g      # noqa: E402
import bofm_decisions as d     # noqa: E402

GOLD = REPO / "private" / "substrate" / "emode-substrate" / "bofm-atu-gold-yardstick.json"
RETIRED_GOLD_NOTE = ("NOTE: the gold yardstick is RETIRED (Stan, atu-nlp-wiki w26 / readers-bofm a43, "
                     "2026-12-01). Scores below are agreement with a retired gold, not accuracy; "
                     "do not tune or select rules on them. Evaluate with the self-consistency audit.")

MARKERS = {"yea", "behold", "wherefore", "therefore", "nevertheless", "for", "now", "o",
           "notwithstanding", "and", "but"}
AUTHOR = MARKERS - {"and", "but"}
TIME_PLACE = {"when", "after", "then", "until", "before", "while", "there", "whensoever"}
PRON = {"he", "she", "it", "they", "him", "her", "them", "his", "their", "this", "these",
        "that", "those", "i", "we", "ye", "thou", "you"}
SECOND = {"ye", "you", "thou", "thee", "thy", "your", "thine", "yourselves"}
DIMS = ("CL", "FO", "VA", "PA", "AM", "RC", "LN")


def alnum(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def breaks(lines):
    out, pos = set(), 0
    for ln in lines[:-1]:
        pos += len(alnum(ln)); out.add(pos)
    return out


def words_from(lines, pos):
    """The words of the verse after character position `pos`, and the line ending there."""
    text = " ".join(lines)
    acc, k = 0, 0
    toks = text.split()
    while k < len(toks) and acc < pos:
        acc += len(alnum(toks[k])); k += 1
    return toks[:k], toks[k:]


def register(text):
    w = [x.lower().strip(".,;:!?") for x in text.split()]
    second = sum(1 for x in w if x in SECOND)
    future = sum(1 for x in w if x in ("shall", "will", "shalt", "wilt", "must"))
    return "SERMON" if second + future >= 2 else "NARRATIVE"


def grade(left_words, right_words, verse_lines_before, sents):
    r = [x.lower().strip(".,;:!?()-—") for x in right_words[:6] if x.strip(".,;:!?()-—")]
    l = left_words
    first = r[0] if r else ""
    lead = [x for x in r if x not in MARKERS][:1]
    g_ = dict.fromkeys(DIMS, 0)
    # CL: a subject + verb within the first words, or a subordinator-led clause
    subj_words = PRON | {"the", "a", "many", "all"}
    g_["CL"] = int(any(x in subj_words for x in r[:4]) or first in ("that", "if", "because", "when", "after", "until", "lest"))
    # FO: a capitalised name or "the <noun>" opening the right side, not seen before
    seen = {alnum(x) for x in l}
    caps = [x for x in right_words[:5] if x[:1].isupper() and alnum(x) not in ("o", "and", "but", "yea", "behold", "for", "now", "wherefore", "therefore", "i")]
    rn = [x for x in r if x not in MARKERS]          # after the connective
    g_["FO"] = int(any(alnum(x) not in seen for x in caps)
                   or (len(rn) > 1 and rn[0] in ("the", "a", "an") and rn[1] not in seen))
    g_["VA"] = int(any(x in TIME_PLACE for x in r[:3]) or (r[:2] == ["in", "that"]) or ("year" in r[:6]))
    openers = {(" ".join(ln.lower().split()[:1])).strip(",;:") for ln in verse_lines_before}
    g_["PA"] = int(bool(first) and first in openers and first in ("that", "and", "yea", "for", "or", "but", "nor", "which", "who", "o", "behold"))
    g_["AM"] = int(any(x in AUTHOR for x in r[:2]))
    g_["RC"] = int(not any(x in PRON for x in lead[:1]))
    g_["LN"] = int(len(l) > 15)
    return g_


def calibrate():
    hi = grade("And it came to pass that the king caused that his guards should surround Abinadi and take him;".split(),
               "and the priests bound him".split(), ["And it came to pass"], None)
    lo = grade("and sent his servants after him".split(), "that they might slay him".split(), [], None)
    s_hi, s_lo = sum(hi[k] for k in DIMS if k != "LN"), sum(lo[k] for k in DIMS if k != "LN")
    assert s_hi > s_lo, (hi, lo)
    assert hi["FO"] == 1 and lo["FO"] == 0 and lo["RC"] == 0, (hi, lo)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print(RETIRED_GOLD_NOTE, file=sys.stderr)
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default="2026-12-01")
    a = ap.parse_args()
    calibrate()
    items = json.loads(GOLD.read_text(encoding="utf-8"))
    rows, summ = [], defaultdict(Counter)
    n_dis = 0
    for it in items:
        ref, gl = it["ref"], it["gold_lines"]
        book, cv = ref.rsplit(" ", 1)
        c, v = (int(x) for x in cv.split(":"))
        with contextlib.redirect_stderr(io.StringIO()):
            text, sents = g.read_v0(book)[(c, v)], g.parse_book(book)[(c, v)]
            rl = g.verse_atu_lines(text, sents)
        G, R = breaks(gl), breaks(rl)
        dis = sorted((G - R) | (R - G))
        if not dis:
            continue
        n_dis += 1
        reg = register(text)
        block = [f"### {ref} — {it.get('genre')} · register {reg}", "", "GOLD:"] + \
                ["    " + x for x in gl] + ["RULES:"] + ["    " + x for x in rl] + [""]
        block.append("| at | gold | rules | " + " | ".join(DIMS) + " | sum |")
        block.append("|---|---|---|" + "---|" * len(DIMS) + "---|")
        for pos in dis:
            left, right = words_from(gl if pos in G else rl, pos)
            before = [ln for ln in (gl if pos in G else rl) if len(alnum(" ".join(left))) >= len(alnum(ln))]
            gr = grade(left, right, before, sents)
            tot = sum(gr[k] for k in DIMS)
            side = "gold-only (rules MERGE)" if pos in G else "rules-only (rules SPLIT)"
            summ[side]["n"] += 1
            for k in DIMS:
                summ[side][k] += gr[k]
            summ[side]["reg:" + reg] += 1
            snippet = " ".join(left[-4:]) + " ‖ " + " ".join(right[:6])
            block.append(f"| {snippet} | {'break' if pos in G else '—'} | {'break' if pos in R else '—'} | "
                         + " | ".join(str(gr[k]) for k in DIMS) + f" | {tot} |")
        rows.append("\n".join(block) + "\n")
    out = REPO / "private" / f"gold-revisit-{a.date}.md"
    head = (f"# Gold revisit sheet — {a.date}\n\nGold verses where the rules and the gold disagree: "
            f"{n_dis}. Each disputed boundary graded 1/0 on the dimensions in the script's docstring "
            "(`5-machinery/scripts/gold_revisit.py`), equal weights. **Re-mark the gold, not the "
            "weights**: any weighting must be tuned on verses other than those it is scored on.\n\n")
    out.write_text(head + "\n".join(rows), encoding="utf-8")
    print(f"written {out} ({n_dis} verses)")
    for side, cnt in summ.items():
        n = cnt["n"]
        print(f"{side}: {n} boundaries; " + ", ".join(f"{k} {cnt[k]/n:.0%}" for k in DIMS)
              + f"; sermon {cnt['reg:SERMON']}, narrative {cnt['reg:NARRATIVE']}")


if __name__ == "__main__":
    main()
