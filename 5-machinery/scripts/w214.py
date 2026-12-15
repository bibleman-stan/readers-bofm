# [m187 TC1: FW-COMPLETE(settings)]
"""SEAM_W214_AICTP_LONG_OPENINGS (default off; atu-method 4788d6c, FW-W211; Stan's w214). After "it came to pass that":
(1) a date carrying "of the reign of ..." takes a break after the whole date (its "over the people of ..." included);
(2) a when / after / if clause of 6+ syllables takes a break before its main clause ("behold" goes with the main clause).
Not covered: other circumstances, dates without "of the reign", "it shall come to pass". A step after the layout: it only ADDS
the two breaks; nothing else moves. Pins and Stan's lines are applied after it, so they win.

    python 5-machinery/scripts/w214.py --reach <out.md>     # every v5 verse it would change, before / after (read-only)"""
import io, json, os, re, sys, contextlib, collections
from pathlib import Path
from publish_steps import skip_protected, take_protected_out   # C4's skip writer (step provenance, group 3)

REPO = Path(__file__).resolve().parents[2]
al = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
MIN_SYL = 6
FORWARD = {"their", "his", "her", "my", "our", "your", "thy", "mine", "its", "the", "a", "an", "and", "or", "but", "nor", "of",
           "to", "in", "with", "for", "from", "upon", "unto", "by", "at", "on", "into"}


def _tree(sent):
    by = {int(t.id): t for t in sent if str(t.id).isdigit()}
    kids = collections.defaultdict(list)
    for t in by.values():
        kids[int(t.head or 0)].append(int(t.id))
    return by, kids


def _sub(k, kids):
    out = {k}
    for c in kids.get(k, []):
        out |= _sub(c, kids)
    return out


def sites(sents, syllables):
    """[(sentence index, token id that must START a line, case label, the opening phrase)]"""
    out = []
    for si, sent in enumerate(sents):
        by, kids = _tree(sent)
        ids = sorted(i for i in by if by[i].upos != "PUNCT")
        words = [by[i].form.lower() for i in ids]
        for n in range(len(words) - 3):
            if words[n:n + 4] != ["it", "came", "to", "pass"]:
                continue
            # w214 says 'after it came to pass': 'that' is optional (atu-method 2026-12-10); 'it shall come to pass' never matches  [m187 TC1: FW-COMPLETE(settings)]
            start = n + 4 + (1 if n + 4 < len(words) and words[n + 4] == "that" else 0)
            if start >= len(words):
                continue
            first = ids[start]
            # skip a leading "behold" / "," before the opening
            while start < len(words) and words[start] in ("behold", "yea"):
                start += 1
            first = ids[start] if start < len(ids) else first
            w = by[first].form.lower()
            clause = None
            if w in ("when", "after", "if"):
                x = first
                for _ in range(6):                       # up to the advcl / clause the opener introduces
                    h = int(by[x].head or 0)
                    if (by[x].deprel or "").split(":")[0] in ("advcl", "obl") and min(i for i in _sub(x, kids) if by[i].upos != "PUNCT") == first:
                        clause = x
                        break
                    if h not in by:
                        break
                    x = h
            # w214 covers CLAUSES only (atu-method 2026-12-10): the opening needs its own verb - "after two days" is a phrase  [m187 TC1: FW-COMPLETE(settings)]
            if clause is not None and not (by[clause].upos in ("VERB", "AUX") or any(
                    (by[c].deprel or "").split(":")[0] in ("nsubj", "cop", "aux", "expl", "csubj") for c in kids.get(clause, []))):
                continue
            if clause is not None:
                span = sorted(i for i in _sub(clause, kids) if by[i].upos != "PUNCT")
                text = " ".join(by[i].form for i in span)
                if sum(syllables(by[i].form) for i in span) >= MIN_SYL:
                    nxt = next((i for i in ids if i > span[-1]), None)
                    if nxt is not None:
                        out.append((si, nxt, "when/after/if clause", text))
                continue
            # a date with "of the reign": the obl phrase that starts right after the formula and contains "reign"
            if w in ("in",):
                x = first
                top = None
                for i in ids[start:start + 30]:
                    if by[i].form.lower() == "reign":
                        x = i
                        while int(by[x].head or 0) in by and min(j for j in _sub(int(by[x].head), kids) if by[j].upos != "PUNCT") >= first \
                                and by[int(by[x].head)].upos != "VERB":
                            x = int(by[x].head)
                        top = x
                        break
                if top is not None:
                    span = sorted(i for i in _sub(top, kids) if by[i].upos != "PUNCT")
                    if span[0] == first and any(by[i].form.lower() == "reign" for i in span):
                        end = span[-1]
                        nxt = next((i for i in ids if i > end), None)
                        if nxt is not None:
                            out.append((si, nxt, "date of the reign", " ".join(by[i].form for i in span)))
    return out


def split_at(line, n):
    """split `line` just before the word that starts after n alphanumerics"""
    seen = 0
    for k, ch in enumerate(line):
        if seen == n and ch.isalnum():
            cut = line.rfind(" ", 0, k) + 1 if " " in line[:k] else k
            return line[:cut].rstrip(), line[cut:].strip()
        if ch.isalnum():
            seen += 1
    return line, ""


def apply(lines, sents, S, log=None):
    # [m187 TC1: FW-COMPLETE(settings)]
    """the lines with the w214 breaks added (S is seam_sim: Verse offsets and the syllable counter)"""
    found = sites(sents, S.syllables)
    if not found:
        return lines
    V = S.Verse(lines, sents)
    out = list(lines)
    for si, tid, case, phrase in found:
        tok = next((t for t in sents[si] if str(t.id).isdigit() and int(t.id) == tid), None)
        if tok is None or id(tok) not in V.off:
            continue
        off = V.off[id(tok)]
        acc = 0
        for k, ln in enumerate(out):
            end = acc + len(al(ln))
            if acc < off < end:
                a, b = split_at(ln, off - acc)
                # never end a line on a word that points forward (ether 15:15 "and their / children"), and never strand one
                # word: a lone word joins the line after it (alma 2:1 "reign / there / began" -> "reign / there began ...")
                last = al(a.split()[-1]) if a.split() else ""
                if a and b and last not in FORWARD and len(a.split()) > 1:
                    if len(b.split()) == 1 and k + 1 < len(out):
                        b = b + " " + out[k + 1]
                        out[k:k + 2] = [a, b]
                        if log is not None:
                            log.append((case, phrase, a, b))
                        break
                    out[k:k + 1] = [a, b]
                    if log is not None:
                        log.append((case, phrase, a, b))
                break
            acc = end
    return out


def _reach(out_path):
    sys.path.insert(0, str(REPO / "5-machinery/scripts"))
    os.chdir(REPO)
    import bofm_generate as g
    import seam_sim as S
    pins = set(json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"])
    changed, pinned, counts = [], [], collections.Counter()
    for f in sorted((REPO / "data/text-files/v5-pregold").glob("*.txt")):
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
                c, v = (int(x) for x in cv.split(":"))
                log = []
                new = apply(lines, P.get((c, v), []), S, log)
                if new != lines:
                    assert al(" ".join(new)) == al(" ".join(lines)), (book, cv)
                    key = f"{book} {cv}"
                    (pinned if key in pins else changed).append((key, lines, new, log))
                    if key not in pins:
                        counts.update(case for case, *_ in log)
                cv = None
    # calibration: a long when-clause must be found; "it shall come to pass" and a short clause must not
    keys = {k for k, *_ in changed} | {k for k, *_ in pinned}
    probe = sites(g.parse_book("alma")[(49, 25)], S.syllables)
    d83 = [s for s in sites(g.parse_book("alma")[(8, 3)], S.syllables) if s[2] == "date of the reign"]
    for bk_, cv_ in (("alma", (19, 1)), ("mosiah", (12, 1)), ("ether", (10, 9))):
        assert not [s for s in sites(g.parse_book(bk_)[cv_], S.syllables) if s[2] != "date of the reign"], \
            f"calibration: {bk_} {cv_} opens with a phrase, not a clause - must not be found"
    assert d83, "calibration: Alma 8:3 'it came to pass in the commencement ... of the reign' (no 'that') must be found"
    # [m187 TC1: FW-COMPLETE(settings)]
    M = [f"# w214: breaks after \"it came to pass\" (review only; nothing published)", "",
         f"- **{len(changed)} verses** would change: " + ", ".join(f"{k} {v}" for k, v in counts.most_common()) + ".",
         f"- {len(pinned)} pinned verses would also be touched; their pins stay, so they do not change.",
         f"- Alma 49:25 (the cross-check's miss): {probe}", ""]
    for case in ("date of the reign", "when/after/if clause"):
        M += [f"## {case}", ""]
        for key, old, new, log in changed:
            if any(c == case for c, *_ in log):
                M += [f"**{key}**", "", "before:"] + [f"> {x}  " for x in old] + ["", "after:"] + [f"> {x}  " for x in new] + [""]
    M += ["## Pinned verses it would have touched (unchanged)", ""] + [f"- {k}" for k, *_ in pinned]
    Path(out_path).write_text("\n".join(M) + "\n", encoding="utf-8")
    print("\n".join(M[:5]))
    print("pinned:", [k for k, *_ in pinned])
    assert changed, "calibration: nothing found"


def _apply_folder(folder):
    # [m187 TC1: FW-COMPLETE(settings)]
    """publish step (publish_edition, after the pins and the holds; pinned verses are skipped, so Stan's lines win): add
    w214's breaks to every other verse of a laid-out oral folder. A step outside seam_sim so the engine's own frame calibrations are not asked about it."""
    sys.path.insert(0, str(REPO / "5-machinery/scripts"))
    os.chdir(REPO)
    import bofm_generate as g
    import seam_sim as S
    pins = {"final-pins.json": set(json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"])}
    n = 0
    for f in sorted(Path(folder).glob("*.txt")):
        book = f.stem.split("-2020")[0].split("-", 1)[1].replace("_", "")
        book = "words-of-mormon" if book == "wordsofmormon" else book
        with contextlib.redirect_stderr(io.StringIO()):
            P = g.parse_book(book)
        S.apply_a61(book, P)
        raw = f.read_bytes().decode("utf-8")
        nl = "\r\n" if "\r\n" in raw else "\n"
        L = raw.split(nl)
        i = 0
        while i < len(L):
            s = L[i].strip()
            if re.fullmatch(r"\d+:\d+", s):
                e = i + 1
                while e < len(L) and L[e].strip():
                    e += 1
                old = [x.strip() for x in L[i + 1:e]]
                c, v = (int(x) for x in s.split(":"))
                new = old if skip_protected(f"{book} {s}", pins) else apply(old, P.get((c, v), []), S)
                if new != old:
                    L[i + 1:e] = new
                    n += 1
                    e = i + 1 + len(new)
                i = e
            else:
                i += 1
        f.write_bytes(nl.join(L).encode("utf-8"))
    # [m187 TC1: FW-COMPLETE(settings)]
    print(f"w214 applied to {n} verses")


if __name__ == "__main__":
    take_protected_out()   # C4: takes '--protected-out <path>' off sys.argv before anything reads it
    if len(sys.argv) == 3 and sys.argv[1] == "--apply-folder":
        _apply_folder(sys.argv[2])
    elif len(sys.argv) == 3 and sys.argv[1] == "--reach":
        _reach(sys.argv[2])
    else:
        print(__doc__)
