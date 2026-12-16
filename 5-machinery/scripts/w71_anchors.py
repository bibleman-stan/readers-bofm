"""Two verb-and-what-it-needs bars from Stan's must-not anchors ("those both strike me as immediately wrong",
2026-12-10; atu-nlp-wiki w71): "I return / to an account" (Alma 43:3) and "bringeth to pass / the condition"
(Helaman 14:18).

    python 5-machinery/scripts/w71_anchors.py           reach: published breaks and open engine seams the bar closes

Bar 1: "bring ... to pass" never parts from the noun it brings to pass.
Bar 2: the narrator's "I / we ... return" (resuming the account) never parts from its "to ..." phrase. The motion verb
"return" otherwise stands bare, as before."""
import io, os, re, sys, contextlib
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "5-machinery/scripts"))
from w214 import al  # noqa: E402

_BRING = re.compile(r"\b(bring|bringeth|bringing|brought|bringest)\b(?:\s+\w+){0,4}?\s+to\s+pass[,;:]?$", re.I)
_NOMINAL = re.compile(r"^(the|a|an|this|these|those|his|her|their|my|our|thy|your|all|great|many|much|some|such|no)\b", re.I)
_RETURN = re.compile(r"\b(I|we)\b(?:\s+(?:now|will|shall|must))*\s+return(?:\s+now|\s+again)?[,;:]?$")

_GRAVEN = re.compile(r"\bgraven(?:\s+(?:thee|me|him|them|it))?[,;:]?$", re.I)      # 1 Nephi 21:16


def barred(head, tail, graven=True):
    """why a break between these two pieces is barred, or None. graven=False retires the 1 Nephi 21:16 pattern (seam_sim's
    SEAM_W341: w341's general writing-verb join weight covers the verse)"""
    if _BRING.search(head) and _NOMINAL.match(tail):
        return "w71: 'bring to pass' needs its object"
    if _RETURN.search(head) and re.match(r"(to|unto)\b", tail, re.I):
        return "w71: the narrator's 'I return' needs its 'to ...' phrase"
    if graven and _GRAVEN.search(head) and re.match(r"upon\b", tail, re.I):
        return "w71: 'graven' needs what it is graven upon"
    return None


def calibrate():
    assert barred("I have graven thee", "upon the palms of my hands;"), "calibration: 1 Nephi 21:16"
    assert not barred("I have graven thee", "upon the palms of my hands;", graven=False), \
        "calibration: 1 Nephi 21:16 - the pattern bar is off under SEAM_W341 (w341's weight covers it)"
    assert barred("Yea, and it bringeth to pass", "the condition of repentance,"), "calibration: Helaman 14:18"
    assert barred("And now I return", "to an account of the wars"), "calibration: Alma 43:3"
    assert not barred("And it came to pass", "the people did gather"), "calibration: the formula is not 'bring to pass'"
    assert not barred("and they did return", "to their own lands"), "calibration: plain motion"
    assert not barred("And it came to pass that I did return", "to our tents,"), "calibration: a past journey is motion"
    assert not barred("that he may bring to pass", "that they shall"), "calibration: a content clause is not this bar"


def main():
    calibrate()
    os.chdir(REPO)
    hits = []
    for f in sorted((REPO / "data/text-files/v5-pregold").glob("*.txt")):
        book = f.stem.split("-2020")[0].split("-", 1)[1].replace("_", "")
        cv, lines = None, []
        for ln in f.read_text(encoding="utf-8").splitlines() + [""]:
            s = ln.strip()
            if re.fullmatch(r"\d+:\d+", s):
                cv, lines = s, []
            elif s:
                lines.append(s)
            elif cv:
                for x, y in zip(lines, lines[1:]):
                    if barred(x, y):
                        hits.append((book, cv, "published break", x, y))
                for x in lines:               # inside a line: where the bar would matter if anything opened it
                    ws = x.split()
                    for n in range(1, len(ws)):
                        if barred(" ".join(ws[:n]), " ".join(ws[n:])):
                            hits.append((book, cv, "joined today", " ".join(ws[:n]), " ".join(ws[n:])))
                cv = None
    pub = [h for h in hits if h[2] == "published break"]
    print(f"published breaks the bar would close: {len(pub)}; places it protects that are joined today: {len(hits) - len(pub)}")
    for b, cv, kind, x, y in hits:
        print(f"  {kind}: {b} {cv} | {x[-60:]} / {y[:60]}")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
