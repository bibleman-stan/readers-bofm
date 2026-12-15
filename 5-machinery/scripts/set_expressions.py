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
from publish_steps import skip_protected, take_protected_out   # C4's skip writer (step provenance, group 3)

REPO = Path(__file__).resolve().parents[2]
MAX_WORDS = 8
# Changed since the sheet: w252 (Stan) took "and as I / we live" out of "as the Lord liveth" - the oath splits.
# The patterns are the approved sheet's own (bom-reader-private/reviews/fixed-pairs-w231/formulaic_list.py), one entry per
# row of review-first.md, with the sheet's break count. Never rewrite them by hand: that lost "verily, verily I say unto
# you" (3 Nephi 11:29).
PHRASES = {
    "God of Abraham, Isaac, and Jacob": (4, r"god of abraham (?:and )?(?:(?:the )?god )?(?:and )?(?:the god )?(?:of )?isaac (?:and )?(?:the god )?(?:of )?(?:and )?(?:the god )?(?:of )?jacob"),
    "God the (Eternal) Father": (6, r"god the (?:eternal )?father(?: of heaven and (?:of )?earth)?"),
    "true and living God": (1, r"(?:the )?true and (?:the )?living god|living and true god"),
    "Redeemer / Savior / Creator of": (1, r"(?:redeemer|savior|creator|maker) of (?:the world|israel|all men|all mankind|all things(?: in heaven and in earth)?|heaven and (?:of )?earth)"),
    "line upon line, precept upon precept": (1, r"line upon line(?: and)? precept upon precept"),
    "fire and the Holy Ghost": (3, r"(?:with )?fire and (?:(?:with|of) )?(?:the )?holy ghost"),
    "I say unto you": (2, r"(?:(?:behold|yea|and now|verily verily|verily) )*i say unto you"),
    "thus saith the Lord": (1, r"(?:for )?thus saith the (?:lord(?: god)?(?: of hosts| almighty| omnipotent)?|father|lamb)"),
    "saith the Lord": (1, r"saith the (?:lord(?: god)?(?: of hosts| almighty)?|father|lamb(?: of god)?)"),
    "as the Lord liveth": (2, r"as (?:surely as )?(?:the lord|god|thou|he) (?:liveth|livest|lives)"),
    "save it were / be": (1, r"save (?:it )?(?:were|be|should be|was|is)(?: that)?"),
    "from this / that time forth": (1, r"from (?:this|that) time (?:forth|henceforth)(?: and forever)?"),
    "broken heart and contrite spirit": (4, r"(?:a )?broken hearts? and (?:a )?contrite spirits?"),
    "waters / hill / valley of NAME": (1, r"(?:waters of mormon|waters of sebus|river sidon|waters of sidon|hill (?:cumorah|ramah|shim|riplah|manti|amnihu|onidah|comnor)|(?:valley|wilderness|plains|forest|place) of (?:gideon|lemuel|alma|hermounts|mormon|nimrah|shurr|nephihah|akish|agosh|gilgal|shiz|heshlon|ephraim))"),
    "that which (= what)": (None, r"that which"),          # w236 (a), FW-THAT-WHICH
}
# (members, how many different ones the chain needs, the sheet's break count)
GROUPS = {
    "Abraham, Isaac, and Jacob": (["abraham", "isaac", "jacob"], 3, 1),
    "true and living": (["true", "living"], 2, 1),
    "signs and wonders": (["signs?", "wonders?"], 2, 1),
    "forever and ever": (["forever", "ever"], 2, 1),
    "henceforth and forever": (["henceforth|from this time forth|from that time forth", "forever"], 2, 1),
    "heaven(s) and (the) earth": (["heavens?", "earth"], 2, 6),
    "wars and rumors of wars": (["wars", "rumors of wars"], 2, 2),
    "wars and contentions": (["wars?", "contentions?"], 2, 1),
    "bows and arrows": (["bows?", "arrows?"], 2, 1),
    "thunderings and lightnings": (["thunderings?|thunders?", "lightnings?"], 2, 2),
    "statutes, judgments, commandments": (["statutes", "judgments", "commandments", "ordinances"], 2, 1),
    "gold and silver": (["gold", "silver"], 2, 3),
    "gold, silver, and precious things": (["gold", "silver", "(?:all manner of )?precious (?:things|ore|stones|metals)"], 3, 8),
    "men, women, and children": (["men", "women", "children|little ones"], 3, 1),
    "wives and children": (["wives", "children|little ones"], 2, 2),
    "women and children": (["women", "children"], 2, 2),
    "day and night": (["day", "night"], 2, 2),
    "sick and (the) afflicted": (["sick", "afflicted"], 2, 1),
}
LINK = set("and or nor neither both also even the a an their his her my our your thy thine mine its "
           "of in with by from to unto for among upon on at into against all every".split())
DET = set("the a an their his her my our your thy thine mine its also all every".split())
CONJ = {"and", "or", "nor"}
# the words met but a new clause starts there ("heaven and the earth shall ...", "day and night he ...")
CLAUSE_AFTER = {"heaven(s) and (the) earth": {"shall", "should", "will", "did"}, "day and night": {"he", "she", "they", "we", "i"}}
al = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())


def _words(tokens):
    """(word, index of its token) - a dash splits a token ("forever--and"); matching never reads other punctuation"""
    out = []
    for i, t in enumerate(tokens):
        out += [(w, i) for w in map(al, re.split(r"--|\u2014|\u2013", t)) if w]
    return out


def spans(tokens, blocked=None):
    """[(first token index, end index, name)] for the expressions that must stay whole in this run of words.
    `blocked` collects the matches the clause test turned away."""
    W = _words(tokens)
    text, starts, ends, x = "", {}, {}, 0
    for n, (w, _i) in enumerate(W):
        starts[x] = n
        text += w + " "
        x += len(w) + 1
        ends[x - 1] = n + 1
    found = []
    bounded = lambda p: re.finditer(rf"(?<![^ ])(?:{p})(?![^ ])", text)
    for name, (_c, pat) in PHRASES.items():
        found += [(starts[m.start()], ends[m.end()], name) for m in bounded(pat)]
    for name, (members, k, _c) in GROUPS.items():
        occ = sorted(((starts[m.start()], ends[m.end()], n) for n, p in enumerate(members) for m in bounded(p)),
                     key=lambda o: (o[0], -o[1]))
        chain = []
        for o in occ + [None]:
            if o and chain and o[0] < chain[-1][1]:
                continue
            if o and chain:
                gap = [w for w, _i in W[chain[-1][1]:o[0]]]
                # the sheet also let a comma link two members; here a bare list is "nothing but determiners between"
                if len(gap) <= 4 and all(w in LINK for w in gap) and (CONJ & set(gap) or set(gap) <= DET):
                    chain.append(o)
                    continue
            if len({c[2] for c in chain}) >= k:
                found.append((chain[0][0], chain[-1][1], name))
            chain = [o] if o else []
    out = []
    for a, b, name in found:
        if b - a > MAX_WORDS and "Abraham" not in name:
            continue
        if b < len(W) and W[b][0] in CLAUSE_AFTER.get(name, ()):
            if blocked is not None:
                blocked.append((W[a][1], W[b - 1][1] + 1, name))
            continue
        out.append((W[a][1], W[b - 1][1] + 1, name))
    return out


def inside(head, tail):
    """a break between these two pieces would fall inside a set expression"""
    h, t = head.split(), tail.split()
    return any(i < len(h) < j for i, j, _n in spans(h + t))


def report(out_path, folder=None):
    folder = Path(folder) if folder else REPO / "data/text-files/v5-pregold"
    # calibration
    assert inside("unto the God of Abraham,", "and the God of Isaac, and the God of Jacob,"), "calibration: Abraham"
    assert inside("and their gold,", "and their silver, and all"), "calibration: gold and silver"
    assert not inside("with swords, and with cimeters,", "and with bows, and with arrows,"), "calibration: other lists"
    assert not inside("the God of Abraham, and Isaac, and Jacob;", "and he did deliver"), "calibration: after it"
    assert inside("Verily, verily,", "I say unto you, this is my doctrine,"), "calibration: 3 Nephi 11:29"
    assert inside("forever--and", "ever the same"), "calibration: dash-joined words"
    assert not inside("he came down from heaven", "unto the earth"), "calibration: a path is not the pair"
    pins = json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"]
    held = {x.split("#")[0].strip() for x in (REPO / "5-machinery/scripts/set-expressions-held.txt").read_text(encoding="utf-8").splitlines()}
    rows, mine, turned = [], [], []
    for f in sorted(folder.glob("*.txt")):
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
                blocked = []
                got_ = spans(toks, blocked)
                turned += [(f"{book} {cv}", n_, " ".join(toks[a_:b_ + 3])) for a_, b_, n_ in blocked if any(a_ < x_ < b_ for x_ in breaks)]
                for i, j, name in got_:
                    cut = [b for b in breaks if i < b < j]
                    if cut:
                        n0 = max(k for k, b in enumerate(breaks) if b <= i)
                        n1 = max(k for k, b in enumerate(breaks) if b < j)
                        (mine if f"{book} {cv}" in pins else rows).append((f"{book} {cv}", name, lines[n0:n1 + 1]))
                cv = None
    count = lambda rs, name: sum(n == name for _k, n, _ls in rs)          # broken occurrences, as the sheet counts
    sheet = [(n, v[0]) for n, v in PHRASES.items()] + [(n, v[2]) for n, v in GROUPS.items()]
    M = ["# Published lines that split a set expression (review only; nothing published)", "",
         f"- Places: **{len(rows)}**; of them held (too long): {sum(r[0] in held for r in rows)}. In verses Stan set by hand: {len(mine)}.", "",
         "| expression | sheet | found | held | pinned |", "|---|---|---|---|---|"]
    M += [f"| {n} | {c if c is not None else '-'} | {count(rows, n)} | {count([r for r in rows if r[0] in held], n)} | {count(mine, n)} |" for n, c in sheet]
    M += [""]
    for title, got in (("## Would be joined", [r for r in rows if r[0] not in held]), ("## Held", [r for r in rows if r[0] in held]),
                       ("## Stan's own lines (unchanged)", mine)):
        M += [title, ""]
        for k, name, ls in got:
            M += [f"**{k}** ({name})", ""] + [f"> {x}  " for x in ls] + [""]
    M += ["## Turned away because a new clause starts", ""] + [f"- {k} ({n}): {t}" for k, n, t in turned]
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).write_text("\n".join(M) + "\n", encoding="utf-8")
    print("places", len(rows), "| to join", sum(r[0] not in held for r in rows), "| in pins", len(mine), "| turned away", len(turned))
    for k, name, ls in rows:
        if k not in held:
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
    pins = {"final-pins.json": set(json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"])}
    held = {"set-expressions-held.txt": {x.split("#")[0].strip() for x in (REPO / "5-machinery/scripts/set-expressions-held.txt").read_text(encoding="utf-8").splitlines()}}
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
            new = old if skip_protected(key, {**pins, **held}) else join(old)
            if new != old:
                L[i + 1:e] = new
                done.append(key)
        f.write_bytes(nl.join(L).encode("utf-8"))
    return done


if __name__ == "__main__":
    take_protected_out()   # C4: takes '--protected-out <path>' off sys.argv before anything reads it
    if sys.argv[1] == "--apply-folder":
        print(f"set expressions joined in {len(apply_folder(sys.argv[2]))} verses")
    else:
        report(*sys.argv[1:3])
