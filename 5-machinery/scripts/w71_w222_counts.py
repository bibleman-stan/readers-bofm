"""Two read-only counts for atu-method (2026-12-10). Changes nothing.

    python 5-machinery/scripts/w71_w222_counts.py <out folder>

1. w71 class: engine candidates typed S-h that sit before a goal or source phrase of a verb of motion, placing or
   writing, and how many are published breaks. The verb list is a frame for this count, not a rule.
2. w222: coordinated phrases (no clauses) whose members all open with the same word, by member length, and whether
   they now stand on one line."""
import io, os, re, sys, json, contextlib
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "5-machinery/scripts"))
from w214 import al, _tree, _sub  # noqa: E402

MOTION = "go come return depart flee fall march journey travel enter ascend descend arrive lead bring carry drive send flow cross pass".split()
PLACING = "cast put set lay place plant thrust hide deposit hang".split()
WRITING = "write engrave grave inscribe print".split()
VERBS = {v: k for k, vs in (("motion", MOTION), ("placing", PLACING), ("writing", WRITING)) for v in vs}
GOAL = {"to", "unto", "into", "upon", "on", "onto", "from", "out", "toward", "towards", "forth", "down", "up", "in", "over"}
CONJ = {"and", "or", "nor"}


def verses(folder=None):
    import bofm_generate as g
    import seam_sim as S
    for f in sorted(Path(folder or REPO / "data/text-files/v5-published").glob("*.txt")):
        book = f.stem.split("-2020")[0].split("-", 1)[1].replace("_", "")
        book = "words-of-mormon" if book == "wordsofmormon" else book
        with contextlib.redirect_stderr(io.StringIO()):
            P = g.parse_book(book)
        S.apply_a61(book, P)
        cv, lines = None, []
        for ln in f.read_text(encoding="utf-8").splitlines() + [""]:
            s = ln.strip()
            if re.fullmatch(r"\d+:\d+", s):
                cv, lines = s, []
            elif s:
                lines.append(s)
            elif cv:
                key = f"{book} {cv}"
                S.CURRENT_VERSE, S.CURRENT_BAND = key, "oral"
                try:
                    yield key, lines, S.Verse(list(lines), P.get(tuple(int(x) for x in cv.split(":")), [])), None
                except Exception as e:                      # reported, never silently skipped
                    yield key, lines, None, repr(e)[:150]
                cv = None


def line_starts(lines):
    starts, x = set(), 0
    for ln in lines:
        starts.add(x)
        x += len(al(ln))
    return starts


def goal_seams(lines, V):
    """S-h candidates before a goal / source phrase of a listed verb"""
    text = al(" ".join(lines))
    at = {}
    for sent in V.sents:
        by, kids = _tree(sent)
        for k in by:
            o = V.off.get(id(by[k]))
            if o is not None and by[k].upos != "PUNCT":
                at[o] = (by, kids, k)
    starts = line_starts(lines)
    words = " ".join(lines).split()
    off, x = {}, 0
    for n, w in enumerate(words):
        off[x] = n
        x += len(al(w))
    for o, types, _s, _i in V.cands:
        if "S-h" not in types or o not in at or o not in off:
            continue
        by, kids, k = at[o]
        if by[k].form.lower() not in GOAL:
            continue
        noun = next((int(by[j].head) for j in range(k, k + 4) if j in by and by[j].deprel == "case"), None)
        if noun not in by or (by[noun].deprel or "").split(":")[0] != "obl":
            continue
        verb = by.get(int(by[noun].head))
        lemma = (verb.lemma or verb.form).lower() if verb is not None else ""
        lemma = {"graven": "grave", "bringeth": "bring"}.get(lemma, lemma)
        if lemma not in VERBS:
            continue
        n = off[o]
        yield VERBS[lemma], lemma, by[k].form.lower(), o in starts, " ".join(words[max(0, n - 8):n]), " ".join(words[n:n + 8])


def matched(lines, V):
    """coordinated phrases whose members all open with the same word"""
    starts = line_starts(lines)
    for sent in V.sents:
        by, kids = _tree(sent)
        for h in sorted(by):
            rel = lambda k: (by[k].deprel or "").split(":")[0]
            cj = [c for c in kids.get(h, []) if rel(c) == "conj"]
            if not cj or by[h].upos in ("VERB", "AUX") or any(rel(c) in ("nsubj", "cop", "csubj") for c in kids.get(h, [])):
                continue
            drop = set().union(*[set(_sub(c, kids)) for c in cj])
            spans = [sorted(i for i in _sub(h, kids) if i not in drop and i < min(drop) and by[i].upos != "PUNCT")]
            spans += [sorted(i for i in _sub(c, kids) if by[i].upos != "PUNCT") for c in cj]
            spans = [s for s in spans if s]
            if len(spans) < 2:
                continue
            bodies = [s[1:] if by[s[0]].form.lower() in CONJ else s for s in spans]
            if not all(len(b) >= 2 for b in bodies) or len({by[b[0]].form.lower() for b in bodies}) != 1:
                continue
            cut = [V.off.get(id(by[s[0]])) for s in spans[1:]]
            if None in cut:
                continue
            n = sum(o in starts for o in cut)
            state = "one line" if n == 0 else "each on its own line" if n == len(cut) else "partly broken"
            yield (by[bodies[0][0]].form.lower(), "pair" if len(spans) == 2 else "three or more",
                   "all members 4+ words" if min(map(len, bodies)) >= 4 else "a shorter member", state,
                   " | ".join(" ".join(by[i].form for i in s) for s in spans), cut)


def main(out_dir):
    os.chdir(REPO)
    goals, pairs, errors = [], [], []
    for key, lines, V, err in verses():
        if err:
            errors.append((key, err))
            continue
        try:
            goals += [(key,) + r for r in goal_seams(lines, V)]
            pairs += [(key,) + r for r in matched(lines, V)]
        except Exception as e:
            errors.append((key, repr(e)[:150]))
    # calibration: Stan's verses must be seen
    for k in ("2nephi 12:14", "2nephi 12:15"):
        assert any(r[0] == k and r[4] == "each on its own line" for r in pairs), \
            f"calibration: {k} {[r for r in pairs if r[0] == k]}"
    assert not any(r[0] == "alma 43:3" and r[4] for r in goals), "calibration: Alma 43:3 is not a published break"
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    broken = [r for r in goals if r[4]]
    M = ["# S-h seams before a goal or source phrase of a verb of motion, placing or writing (read-only count)", "",
         f"- Candidates: {len(goals)}; published breaks: {len(broken)}.", ""]
    for kind in ("motion", "placing", "writing"):
        M.append(f"- {kind}: {sum(r[1] == kind for r in goals)} candidates, {sum(r[1] == kind for r in broken)} published breaks")
    M += ["", "## Published breaks", ""] + [f"- **{k}** ({v} + {p}): {a} / {b}" for k, _c, v, p, _br, a, b in broken]
    M += ["", "## 1 Nephi 21:16 / Alma 43:3 as the count sees them", ""] \
        + [f"- {r}" for r in goals if r[0] in ("1nephi 21:16", "alma 43:3")]
    (out / "w71-goal-source-seams.md").write_text("\n".join(M) + "\n", encoding="utf-8")

    T = Counter((r[2], r[3], r[4]) for r in pairs)
    P = ["# Coordinated phrases whose members open with the same word (w222, read-only count)", "",
         "Phrases only (clauses left out). Members and openers come from the parse.", "",
         "| size | member length | one line | partly broken | each on its own line |", "|---|---|---|---|---|"]
    for size in ("pair", "three or more"):
        for ln in ("all members 4+ words", "a shorter member"):
            P.append(f"| {size} | {ln} | " + " | ".join(str(T[(size, ln, s)]) for s in ("one line", "partly broken", "each on its own line")) + " |")
    P += ["", "## Members of 4+ words now on one line", ""] \
        + [f"- **{r[0]}**: {r[5]}" for r in pairs if r[3] == "all members 4+ words" and r[4] == "one line"]
    (out / "w222-matched-members.md").write_text("\n".join(P) + "\n", encoding="utf-8")
    print("\n".join(M[:7]))
    print("\n".join(P[4:10]))
    print("\n".join(M[M.index("## 1 Nephi 21:16 / Alma 43:3 as the count sees them"):]))
    print("errors", len(errors), errors[:3])


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1])
