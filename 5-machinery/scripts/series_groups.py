"""Series laid out in groups of two (w223 / FW-W223, kind T, TC4; Stan 2026-12-10, from Helaman 1:14: "when there are clear groupings of two (or
three) those are, for me, instinctive/automatic breaks"). Stan said publish (2026-12-10) after
atu-method's review: the publisher runs --apply-folder when edition-flags.json has SEAM_SERIES_IN_TWOS. Pinned verses and
series-groups-held.txt (the verses the review rejected) are never touched.

    python 5-machinery/scripts/series_groups.py <out.md>                 (before / after file; writes no edition)
    python 5-machinery/scripts/series_groups.py --apply-folder <folder>

The visible signal, with no punctuation read: four or more members in a row, each opened by the same word ("with swords,
and with cimeters, and with bows, ..."), none holding a verb; or two "neither ... nor" couplets. The members go two to a
line; an odd last one stands alone if it has 4+ words, otherwise it makes a group of three. Pairs and threes stay joined,
and so does any series without that signal."""
import io, os, re, sys, json, contextlib
from pathlib import Path
from publish_steps import skip_protected, take_protected_out   # C4's skip writer (step provenance, group 3)

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "5-machinery/scripts"))
from w214 import al  # noqa: E402
from w218 import _verses  # noqa: E402

OPENERS = {"with", "of", "in", "by", "from", "to", "unto", "for", "among", "upon", "against", "their", "his", "her", "our",
           "your", "thy", "my", "the", "all", "every", "no"}
CONJ = {"and", "or", "nor"}
HELD = REPO / "5-machinery/scripts/series-groups-held.txt"
MAX_MEMBER = 6         # words from one member's opener to the next 'and'
# openers that can also start a member with no 'and' before it: that gap marks where one couplet ends ("their swords and
# their cimeters, their bows and their arrows")
BARE = {"with", "by", "their", "our", "his", "her", "your", "thy", "my"}
NOT_BEFORE = {"of", "in", "with", "by", "from", "to", "unto", "for", "among", "upon", "against", "all", "and", "or", "nor"}


def runs(words, has_verb):
    """[[start index of each member]] for the series that carry the signal"""
    out, used = [], 0
    for i, w in enumerate(words):
        if i < used or w not in OPENERS:
            continue
        starts, bare, k = [i], set(), i
        while True:
            nxt = None
            for j in range(k + 1, min(k + MAX_MEMBER + 1, len(words) - 1)):
                if words[j] in CONJ and words[j + 1] == w:
                    nxt, opener = j, j + 1             # the member's line starts at its 'and'
                    break
                if w in BARE and j > k + 1 and words[j] == w and words[j - 1] not in NOT_BEFORE:
                    nxt, opener = j, j
                    break
            if nxt is None or has_verb(k, nxt):
                break
            if opener == nxt:
                bare.add(len(starts))
            starts.append(nxt)
            k = opener
        while 1 in bare:                    # "with their hosts, men armed with bows, and ...": the first is not in the list
            starts, bare = starts[1:], {b - 1 for b in bare if b > 1}
        if len(starts) >= 4:
            out.append((starts, bare))
            used = k + 1
    n = [i for i, w in enumerate(words) if w == "neither"]
    for x, y in zip(n, n[1:]):
        if y - x <= 12 and "nor" in words[x:y] and "nor" in words[y:y + 10] and not has_verb(x, y):
            out.append(([x, None, y, None], set()))
    return out


def cuts_for(end, starts, bare):
    """word indexes that open a new line; `end` is where the last member's published line stops"""
    n = len(starts)
    edges = [0] + sorted(bare) + [n]
    if any(b - a < 2 for a, b in zip(edges, edges[1:])):
        edges = [0, n]                      # the bare openers mark no couplets: count in twos
    cuts = []
    for a, b in zip(edges, edges[1:]):
        got = list(range(a, b, 2))
        # an odd last member stands alone only with 4+ words (w227: a shorter piece needs a reason)
        if (b - a) % 2 and b - a > 1 and not (b == n and starts[-1] is not None and end - starts[-1] >= 4):
            got.pop()
        cuts += [starts[m] for m in got if m]
    return [c for c in cuts if c is not None]


def lay_out(lines, sents, S):
    """(new lines, members found) - a series already one member to a line is regrouped, a long line is broken"""
    text = " ".join(lines)
    toks = text.split()
    words = [al(t) for t in toks]
    off, x = [], 0
    for w in words:
        off.append(x)
        x += len(w)
    V = S.Verse(list(lines), sents)
    verbs = {V.off.get(id(t)) for s in V.sents for t in s if t.upos in ("VERB", "AUX")}
    has_verb = lambda i, j: any(off[n] in verbs for n in range(i, j))
    found = runs(words, has_verb)
    if not found:
        return lines, 0
    line_starts, x = [], 0
    for ln in lines:
        line_starts.append(x)
        x += len(ln.split())
    starts_set = set(line_starts)
    for st, bare in found:
        real = [s for s in st if s is not None]
        lo, hi = real[0] + 1, real[-1] + 1
        end = next((s for s in line_starts if s > real[-1]), len(toks))
        want = set(cuts_for(end, st, bare))
        starts_set -= {s for s in starts_set if lo <= s < hi}
        starts_set |= want
    pts = sorted(starts_set) + [len(toks)]
    new = [" ".join(toks[a:b]) for a, b in zip(pts, pts[1:])]
    return new, max(len(s) for s, _b in found)


MAX_JOINED = 14       # regrouping never glues published lines into one longer than this


def glued_long(old, new):
    edges, x = set(), 0
    for ln in old[:-1]:
        x += len(ln.split())
        edges.add(x)
    x = 0
    for ln in new:
        n = len(ln.split())
        if n > MAX_JOINED and any(x < e < x + n for e in edges):
            return True
        x += n
    return False


def main(out_path):
    os.chdir(REPO)
    import bofm_generate as g
    import seam_sim as S
    pins = json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"]
    parses = {}

    def parse(book):
        if book not in parses:
            with contextlib.redirect_stderr(io.StringIO()):
                P = g.parse_book(book)
            S.apply_a61(book, P)
            parses[book] = P
        return parses[book]

    changed, agree, differ, errors, long_ = [], [], [], [], []
    for f in sorted((REPO / "data/text-files/v5-pregold").glob("*.txt")):
        book = f.stem.split("-2020")[0].split("-", 1)[1].replace("_", "")
        book = "words-of-mormon" if book == "wordsofmormon" else book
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
                    new, n = lay_out(lines, parse(book).get(tuple(int(x) for x in cv.split(":")), []), S)
                    if n:
                        assert al(" ".join(new)) == al(" ".join(lines)), key
                        if key in pins:
                            (agree if new == lines else differ).append((key, lines, new))
                        elif new != lines:
                            (long_ if glued_long(lines, new) else changed).append((key, lines, new))
                except Exception as e:                     # reported, never silently skipped
                    errors.append((key, repr(e)[:160]))
                cv = None
    # calibration: Stan's Helaman 1:14 is the shape to find and to leave alone; a plain pair is never touched
    assert any(k == "helaman 1:14" for k, *_ in agree), f"calibration: Helaman 1:14 must come out as Stan wrote it: {differ[:3]}"
    assert runs("and with swords and with bows".split(), lambda i, j: False) == [], "calibration: a pair stays joined"
    new_of = {k: new for k, _o, new in changed}
    assert any(x.startswith("their bows and their arrows") for x in new_of.get("alma 43:20", [])), \
        f"calibration: couplets stay whole {new_of.get('alma 43:20')}"
    assert not any(al(x) == "andtheirslings" for x in new_of.get("alma 17:7", [])), "calibration: no stranded last item"
    show = lambda rows: sum([[f"**{k}**", "", "now:"] + [f"> {x}  " for x in old] + ["", "in groups:"]
                             + [f"> {x}  " for x in new] + [""] for k, old, new in rows], [])
    M = ["# Lists laid out two items to a line (review only; nothing published)", "",
         "Like your Helaman 1:14. A list qualifies when four or more items in a row start with the same word, "
         "or there are two 'neither ... nor' couplets. Everything else stays as it is.", "",
         f"- Verses that would change: **{len(changed)}**.",
         f"- Verses you have already set by hand that match this: {len(agree)}; that differ: {len(differ)} (yours stay).",
         f"- Left as they are, because grouping would glue lines into a very long one: {len(long_)} "
         f"({', '.join(k for k, *_ in long_)}).",
         "",
         "## Verses that would change", ""] + show(changed) + ["## Your own verses where you did it differently", ""] \
        + show(differ)
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).write_text("\n".join(M) + "\n", encoding="utf-8")
    print("changed", len(changed), "| pins agree", len(agree), "differ", len(differ), "| errors", len(errors), errors[:4])


def apply_folder(folder):
    os.chdir(REPO)
    import bofm_generate as g
    import seam_sim as S
    pins = {"final-pins.json": set(json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"])}
    held = {HELD.name: {x.split("#")[0].strip() for x in HELD.read_text(encoding="utf-8").splitlines()}}
    done = []
    for f in sorted(Path(folder).glob("*.txt")):
        book = f.stem.split("-2020")[0].split("-", 1)[1].replace("_", "")
        book = "words-of-mormon" if book == "wordsofmormon" else book
        with contextlib.redirect_stderr(io.StringIO()):
            P = g.parse_book(book)
        S.apply_a61(book, P)
        L, nl, spans = _verses(f)
        for cv, i, e in reversed(spans):
            key = f"{book} {cv}"
            if skip_protected(key, {**pins, **held}):
                continue
            old = [x.strip() for x in L[i:e]]
            S.CURRENT_VERSE, S.CURRENT_BAND = key, "oral"
            new, n = lay_out(old, P.get(tuple(int(x) for x in cv.split(":")), []), S)
            if n and new != old and not glued_long(old, new):
                assert al(" ".join(new)) == al(" ".join(old)), key
                L[i:e] = new
                done.append(key)
        f.write_bytes(nl.join(L).encode("utf-8"))
    return done


if __name__ == "__main__":
    take_protected_out()   # C4: takes '--protected-out <path>' off sys.argv before anything reads it
    if sys.argv[1] == "--apply-folder":
        print(f"lists in twos applied to {len(apply_folder(sys.argv[2]))} verses")
    else:
        main(sys.argv[1])
