"""Set expressions that no line break falls inside (atu-method framework FW-HENDIADYS; atu-nlp-wiki w230, w231 - Stan
approved the list, bom-reader-private/reviews/fixed-pairs-w231/review-first.md). A form of up to 8 words stays whole;
longer forms follow the ordinary rules, except the Abraham formula, whole at any length. The candidates still open (w232)
are not here.

    python 5-machinery/scripts/set_expressions.py <out.md>      report the published lines that split one (writes nothing else)
    python 5-machinery/scripts/set_expressions.py --apply-folder <folder>
        join those breaks; the publisher runs it when edition-flags.json has SEAM_W231_SET_EXPRESSIONS (Stan: "yes",
        2026-12-10). Pinned verses and set-expressions-held.txt are never touched.
"""
import re, sys, json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
MAX_WORDS = 8
_G = r"(?: of| with| the god of| of the god of| and the god of)?"
_LAW = r"(?:statutes|judgments|commandments)"
ABRAHAM = rf"(?:(?:the )?god of )?abraham(?: and)?{_G}(?: the god of)? isaac(?: and)?{_G}(?: the god of)? jacob"
ENTRIES = {
    "that which (= what)": r"that which",          # w236 (a), FW-THAT-WHICH
    "God the (Eternal) Father": r"god the (?:eternal )?father(?! of(?![^ ]))",
    "true and living (God)": r"true and living(?: god)?",
    "Redeemer / Savior / Creator of ...": r"(?:redeemer|savior|creator) of (?:the world|israel|all things)",
    "signs and wonders": r"signs and wonders",
    "forever and ever": r"forever and ever",
    "henceforth and forever": r"henceforth and forever",
    "heaven(s) and (the) earth": r"heavens? and (?:also )?(?:the )?earth(?! (?:shall|should|will|did)(?![^ ]))",
    "wars and rumors of wars": r"wars and rumors of wars",
    "wars and contentions": r"wars and contentions",
    "bows and arrows": r"bows and (?:with )?(?:their |our |his )?arrows",
    "thunderings and lightnings": r"(?:thunderings and (?:the )?lightnings|lightnings and (?:the )?thunderings)",
    "statutes, judgments, commandments": rf"{_LAW}(?:(?: and)?(?: his| my| the| thy)? {_LAW}){{1,2}}",
    "gold and silver": r"gold and (?:of )?(?:their |the |his )?silver",
    "gold, silver, and precious things": r"gold(?: and)?(?: of)? silver(?: and)?(?: of)? precious things",
    "men, women, and children": r"men(?: and)?(?: their)? women(?: and)?(?: their)? children",
    "wives and children": r"wives and (?:their |his |our |your )?children",
    "women and children": r"women and (?:their |our |your )?children",
    "day and night": r"(?:day and (?:by )?night|night and (?:by )?day)(?! (?:he|she|they|we|i)(?![^ ]))",
    "sick and (the) afflicted": r"sick and (?:the )?afflicted",
    "line upon line, precept upon precept": r"line upon line(?: and)? precept upon precept",
    "fire and the Holy Ghost": r"fire and (?:with )?the holy ghost",
    "I say unto you": r"i say unto you",
    "saith the Lord": r"(?:thus )?saith the lord(?: god| of hosts)?",
    "as the Lord liveth": r"as the lord liveth",
    "save it were / be": r"save it (?:were|be|should be)",
    "from this / that time forth": r"from (?:this|that) time forth(?: and forever)?",
    "broken heart and contrite spirit": r"broken heart and (?:a )?contrite spirit",
    "waters / hill / valley ... of NAME": r"(?:waters|river|hill|valley|wilderness|plains) of [a-z]+",
}
al = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())


def spans(tokens):
    """[(first word index, end index, name)] for the expressions that must stay whole in this run of words"""
    words = [al(t) for t in tokens]
    text, starts, x = "", {}, 0
    ends = {}
    for i, w in enumerate(words):
        if not w:
            continue
        starts[x] = i
        text += w + " "
        x += len(w) + 1
        ends[x - 1] = i + 1
    out = []
    for name, pat in [("Abraham, Isaac, and Jacob", ABRAHAM)] + list(ENTRIES.items()):
        for m in re.finditer(rf"(?<![^ ])(?:{pat})(?![^ ])", text):
            i, j = starts[m.start()], ends[m.end()]
            if name.endswith("NAME") and not re.sub(r"^\W+", "", tokens[j - 1])[:1].isupper():
                continue
            if j - i <= MAX_WORDS or name.startswith("Abraham"):
                out.append((i, j, name))
    return out


def inside(head, tail):
    """a break between these two pieces would fall inside a set expression"""
    h, t = head.split(), tail.split()
    return any(i < len(h) < j for i, j, _n in spans(h + t))


def report(out_path):
    # calibration
    assert inside("unto the God of Abraham,", "and the God of Isaac, and the God of Jacob,"), "calibration: Abraham"
    assert inside("and their gold,", "and their silver, and all"), "calibration: gold and silver"
    assert not inside("with swords, and with cimeters,", "and with bows, and with arrows,"), "calibration: other lists"
    assert not inside("the God of Abraham, and Isaac, and Jacob;", "and he did deliver"), "calibration: after it"
    pins = json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"]
    rows, mine = [], []
    for f in sorted((REPO / "data/text-files/v5-published").glob("*.txt")):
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
                toks, breaks = [], []
                for l in lines:
                    breaks.append(len(toks))
                    toks += l.split()
                for i, j, name in spans(toks):
                    cut = [b for b in breaks if i < b < j]
                    if cut:
                        n0 = max(k for k, b in enumerate(breaks) if b <= i)
                        n1 = max(k for k, b in enumerate(breaks) if b < j)
                        (mine if f"{book} {cv}" in pins else rows).append((f"{book} {cv}", name, lines[n0:n1 + 1]))
                cv = None
    M = ["# Published lines that split a set expression (review only; nothing published)", "",
         f"- Breaks that would go: **{len(rows)}**. In verses you set by hand (yours stay): {len(mine)}.", ""]
    for title, got in (("## Would be joined", rows), ("## Your own lines (unchanged)", mine)):
        M += [title, ""]
        for k, name, ls in got:
            M += [f"**{k}** ({name})", ""] + [f"> {x}  " for x in ls] + [""]
    Path(out_path).write_text("\n".join(M) + "\n", encoding="utf-8")
    print("would join", len(rows), "| in pins", len(mine))
    for k, name, ls in rows + mine:
        print(" ", k, "|", name, "|", " / ".join(ls)[:150])


def join(lines):
    toks, starts = [], []
    for ln in lines:
        starts.append(len(toks))
        toks += ln.split()
    gone = {b for i, j, _n in spans(toks) for b in starts if i < b < j}
    out = []
    for b, ln in zip(starts, lines):
        if b in gone:
            out[-1] += " " + ln
        else:
            out.append(ln)
    return out


def apply_folder(folder):
    pins = set(json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"])
    held = {x.split("#")[0].strip() for x in (REPO / "5-machinery/scripts/set-expressions-held.txt").read_text(encoding="utf-8").splitlines()}
    done = []
    for f in sorted(Path(folder).glob("*.txt")):
        book = f.stem.split("-2020")[0].split("-", 1)[1].replace("_", "")
        book = "words-of-mormon" if book == "wordsofmormon" else book
        raw = f.read_bytes().decode("utf-8")
        nl = "\r\n" if "\r\n" in raw else "\n"
        L = raw.split(nl)
        heads = [i for i, x in enumerate(L) if re.fullmatch(r"\d+:\d+", x.strip())]
        for i in reversed(heads):
            e = i + 1
            while e < len(L) and L[e].strip():
                e += 1
            key = f"{book} {L[i].strip()}"
            old = [x.strip() for x in L[i + 1:e]]
            new = old if key in pins or key in held else join(old)
            if new != old:
                L[i + 1:e] = new
                done.append(key)
        f.write_bytes(nl.join(L).encode("utf-8"))
    return done


if __name__ == "__main__":
    if sys.argv[1] == "--apply-folder":
        print(f"set expressions joined in {len(apply_folder(sys.argv[2]))} verses")
    else:
        report(sys.argv[1])
