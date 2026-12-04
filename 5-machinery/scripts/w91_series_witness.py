"""w91 witness (atu-nlp-wiki c3a9a2e, UNAUDITED; atu-method's request 2026-12-04). Report only - builds nothing.

w91: three or more co-functional participle clauses under one head (each meeting w86's arm) form a series of their own
and are laid out alike under w48's weight - all member seams or none; where w79's floor bars a member's line, alike
yields none. This lists every such series on the engine parse (a61 and the simulation's load repairs applied) and, per
series: its layout in a base run and in a candidate run (alike-all / alike-none / uneven), what alike would give (all,
or none by the floor), and any Stan line it touches (ANCHORS_SPLIT, MUST_NOT, STAN_OV, final pins, the calibration
asserts).

Members are linked three ways, because the parse does not keep one shape (w84: membership by function, never the
parse's conj chain alone): a conj of a member that meets seam_probe.part_clause (w86's arm); an asyndetic participle
clause the parse hangs as advcl on the member before it ("walking …, receiving many", Mosiah 26:37); and two participle
advcl siblings of one head with only punctuation between them.

usage: w91_series_witness.py <base_run_dir> <candidate_run_dir> [--out <file.md>]"""
import sys, re, io, json, contextlib
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import seam_sim as ss, seam_probe as sp, bofm_generate as g, skousen_column as sc

REPO = Path(__file__).resolve().parents[2]
PINS = REPO / "data/text-files/v4-editorial/final-pins.json"
ASSERTED = {"1nephi 2:16", "1nephi 1:6", "mosiah 18:9", "mosiah 26:37", "2nephi 25:14", "1nephi 1:8"}
FINITE = {"is", "are", "was", "were", "am", "art", "shall", "will", "hath", "has", "have", "had", "did", "do", "doth",
          "may", "might", "must", "should", "would", "could", "can", "shalt", "wilt", "hast", "hadst", "didst"}
# rows reported as the parse gives them and flagged (35bed89)
REVIEW = {"helaman 7:4": "REVIEW: member order as parsed (the verse-opening 'And' hangs on 'usurped')"}
PREPS = {"of", "in", "by", "with", "for", "from", "without", "upon", "unto", "on", "at", "through", "after", "before"}


def ptc(k, by, kids):
    """w86's participle-clause form on any member: an -ing verb with no finite auxiliary, or a head opened by being /
    having; dependents of its own; no subject of its own; no infinitive "to"; not governed by a preposition; not a
    verb's complement (xcomp / obj)."""
    t, ck = by[k], kids.get(k, [])
    if any((by[c].deprel or "").startswith(("nsubj", "csubj", "expl")) for c in ck):
        return False
    if any((by[c].deprel or "") == "mark" and (by[c].form or "").lower() == "to" for c in ck):
        return False
    if any((by[c].deprel or "").split(":")[0] in ("case", "mark") and (by[c].form or "").lower() in PREPS for c in ck):
        return False
    if (t.deprel or "").split(":")[0] in ("xcomp", "obj"):
        return False
    auxs = [by[c] for c in ck if (by[c].deprel or "").split(":")[0] in ("aux", "cop")]
    opens_be = any((x.form or "").lower() in ("being", "having") for x in auxs)
    fin = any((x.form or "").lower() in FINITE for x in auxs)
    ing = (t.form or "").lower().endswith("ing") and t.upos == "VERB"
    if fin or not (opens_be or ing):
        return False
    own = [c for c in ck if (by[c].deprel or "").split(":")[0] not in ("cc", "punct", "aux", "cop", "advmod", "discourse", "conj", "mark")]
    # a copular participle clause's predicate is its own content ("being exceedingly young", 1 Ne 2:16)
    copular = t.upos != "VERB" and any((by[c].deprel or "").split(":")[0] == "cop" for c in ck)
    return bool(own) or copular


def series_in(sent):
    by, kids, span = sp._tree(sent)
    links = {}
    def link(a, b):
        links.setdefault(a, set()).add(b); links.setdefault(b, set()).add(a)
    def only_punct(a, b):
        return all(j not in by or by[j].upos == "PUNCT" for j in range(a, b))
    def end_of(k):
        return max((j for j in range(span[k][0], span[k][1] + 1) if j in by and by[j].upos != "PUNCT"), default=k)
    cand = [k for k in by if ptc(k, by, kids)]
    cs = set(cand)

    def such_as(k):
        """an example after "such as" ("such as healing the sick", Mosiah 3:5): it illustrates the participle before it
        and is no member alongside it (the wiki's membership guidance, atu-nlp-wiki 35bed89)"""
        ws = [(by[j].form or "").lower() for j in range(span[k][0], span[k][1] + 1) if j in by and by[j].upos != "PUNCT"]
        return ws[:2] == ["such", "as"]
    for k in cand:
        t = by[k]
        h = int(t.head) if t.head and int(t.head) in by else None
        rel = (t.deprel or "").split(":")[0]
        if h in cs and such_as(k) and not such_as(h):
            continue
        # a coordinated sister skips w86's noun condition (35bed89): "being large in stature, / and also having great
        # desires" (1 Ne 2:16) - tied by its coordinator to a sister that meets the arm
        sister = any((by[c].deprel or "") == "cc" for c in kids.get(k, []))
        if rel == "conj" and h in cs and (sp.part_clause(k, span[k][0], by, kids) or sister):
            link(h, k)
        # parataxis too: the parse labels an asyndetic sister after a semicolon parataxis ("Having been visited by the
        # Spirit of God; having conversed with angels", Alma 9:21 - the wiki's check, 2026-12-04)
        if rel in ("advcl", "parataxis") and h in cs and k > h:
            # asyndetic: the member before ends, then only punctuation, then this one (its own material excluded)
            prior = max((j for j in by if j < span[k][0] and by[j].upos != "PUNCT"), default=None)
            if prior is not None and ss._in_sub(by, prior, h) and only_punct(prior + 1, span[k][0]):
                link(h, k)
    # adjacent participle advcl siblings of one head
    for h in set(int(by[k].head) for k in cand if by[k].head):
        sib = sorted(k for k in cand if by[k].head and int(by[k].head) == h and (by[k].deprel or "").split(":")[0] in ("advcl", "parataxis"))
        for a, b in zip(sib, sib[1:]):
            if such_as(b) and not such_as(a):
                continue
            if only_punct(end_of(a) + 1, span[b][0]):
                link(a, b)
    seen, out = set(), []
    for k in sorted(links):
        if k in seen:
            continue
        comp, stack = set(), [k]
        while stack:
            x = stack.pop()
            if x in comp:
                continue
            comp.add(x); stack += list(links.get(x, ()))
        seen |= comp
        if len(comp) >= 3:
            out.append((sorted(comp), by, kids, span))
    return out


def layout(lines, v, seams):
    """which member seams (char offsets in the aligned text) are line starts in this layout"""
    starts, acc = set(), ""
    for n, ln in enumerate(lines):
        if n:
            starts.add(len(ss.al(acc)))
        acc += ln + " "
    taken = [o in starts for o in seams]
    return "alike-all" if all(taken) else "alike-none" if not any(taken) else "uneven", taken


def main():
    base, cand = Path(sys.argv[1]), Path(sys.argv[2])
    outp = Path(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else None
    pins = set(json.loads(PINS.read_text(encoding="utf-8")).get("pins", {})) if PINS.exists() else set()
    if not pins and PINS.exists():
        pins = set(json.loads(PINS.read_text(encoding="utf-8")))
    anchors = {f"{b} {c[0]}:{c[1]}" for b, c in ss.ANCHORS_SPLIT}
    mustnot = {f"{b} {c[0]}:{c[1]}" for b, c, *_ in ss.MUST_NOT}
    rows = []
    stems = {re.sub(r"^\d+-|-2020.*$", "", f.stem): f.name for f in (base / "oral").glob("*.txt")}
    files = {bk: stems[Path(src).stem.lower()] for bk, src in g.BOOKFILE.items()}
    for bk in g.BOOKFILE:
        with contextlib.redirect_stderr(io.StringIO()):
            pub, p = sp.published(bk), g.parse_book(bk)
        ss.apply_a61(bk, p)
        fn = files[bk]
        runs = {(r, band): sc.verses(r / band / fn) for r in (base, cand) for band in ("oral", "silent")}
        for cv in sorted(p):
            if cv not in pub:
                continue
            j = " ".join(pub[cv])
            v = ss.Verse([j], p[cv])                     # applies the load repairs in place
            for s in p[cv]:
                for comp, by, kids, span in series_in(s):
                    words = lambda a, b: sum(1 for x in range(a, b + 1) if x in by and by[x].upos != "PUNCT")
                    starts = [min(x for x in range(span[m][0], span[m][1] + 1) if x in by and by[x].upos != "PUNCT") for m in comp]
                    # a member's seam opens on its coordinator when it has one
                    seams_tok = []
                    for m, st in zip(comp, starts):
                        cc = [c for c in kids.get(m, []) if (by[c].deprel or "") == "cc" and c < m]
                        seams_tok.append(min(cc + [st]))
                    # members in text order of their seams (a member's head can sit after another member's start)
                    order = sorted(range(len(comp)), key=lambda n: seams_tok[n])
                    comp, seams_tok = [comp[n] for n in order], [seams_tok[n] for n in order]
                    seg_end = [seams_tok[n + 1] - 1 for n in range(len(comp) - 1)] + \
                        [max(x for x in range(span[comp[-1]][0], span[comp[-1]][1] + 1) if x in by and by[x].upos != "PUNCT")]
                    seg_words = [words(seams_tok[n], seg_end[n]) for n in range(len(comp))]
                    alike = "all" if all(w_ >= 3 for w_ in seg_words[1:]) else "none (w79 floor)"
                    offs = [v.off.get(id(by[x])) for x in seams_tok[1:]]
                    if any(o is None for o in offs):
                        continue
                    key = f"{bk} {cv[0]}:{cv[1]}"
                    lay = {(r.name, band): layout(runs[(r, band)].get(f"{cv[0]}:{cv[1]}", []), v, offs)[0]
                           for r in (base, cand) for band in ("oral", "silent")}
                    stan = [n for n, S in (("ANCHORS_SPLIT", anchors), ("MUST_NOT", mustnot), ("STAN_OV", ss.STAN_OV_VERSES),
                                           ("final pin", pins), ("calibration assert", ASSERTED)) if key in S]
                    if key in REVIEW:
                        stan = stan + [REVIEW[key]]
                    rows.append((key, [by[m].form for m in comp], seg_words, alike, lay, stan))
    # calibration: must find Mosiah 26:37 (walking / receiving / baptizing); must not find 1 Ne 1:8's gerunds under a
    # preposition ("in the attitude of singing and praising"). 1 Ne 2:16 is NOT a series under w91's "each meeting w86's
    # arm": "and also having great desires" follows the noun "stature", and part_clause's noun guard (Quirk §15.61)
    # rejects it - a pair (young / large), not a three
    keys = {r[0]: r for r in rows}
    assert "mosiah 26:37" in keys and {"walking", "receiving", "baptizing"} <= set(keys["mosiah 26:37"][1]), \
        "calibration: w91 witness must find Mosiah 26:37's walking / receiving / baptizing"
    assert "1nephi 2:16" in keys and {"young", "large", "having"} <= set(keys["1nephi 2:16"][1]), \
        "calibration: w91 witness must find 1 Ne 2:16's three (the coordinated sister, 35bed89)"
    assert not ("mosiah 3:5" in keys and "working" in keys["mosiah 3:5"][1] and "healing" in keys["mosiah 3:5"][1]), \
        "calibration: w91 witness must not put Mosiah 3:5's 'working' in a series with its such-as examples"
    assert not any(r[0] == "1nephi 1:8" and {"singing", "praising"} & set(r[1]) for r in rows), \
        "calibration: w91 witness must not count 1 Ne 1:8's gerunds under a preposition"
    b, c = base.name, cand.name
    out = [f"# w91 witness - participle-clause series of three or more ({len(rows)} series, {len({r[0] for r in rows})} verses)", "",
           f"Base run `{b}`, candidate run `{c}` (SA_DEFAULT batch). Layout per band: alike-all / alike-none / uneven over the "
           "member seams (members 2..n). 'alike' is w91's projection: all member seams, or none where a member's line "
           "would be under 3 words (w79's floor). Seg words = words from each member's seam to the next.", ""]
    from collections import Counter
    for band in ("oral", "silent"):
        out.append(f"- {band}: base {dict(Counter(r[4][(b, band)] for r in rows))}; candidate {dict(Counter(r[4][(c, band)] for r in rows))}")
    out.append(f"- alike would give: {dict(Counter(r[3] for r in rows))}")
    out.append(f"- Stan lines touched: {sum(1 for r in rows if r[5])} series")
    out += ["", "| verse | members | seg words | alike | base oral | cand oral | base silent | cand silent | Stan lines |",
            "|---|---|---|---|---|---|---|---|---|"]
    for key, mem, segw, alike, lay, stan in rows:
        out.append(f"| {key} | {' / '.join(mem)} | {segw} | {alike} | {lay[(b, 'oral')]} | {lay[(c, 'oral')]} | "
                   f"{lay[(b, 'silent')]} | {lay[(c, 'silent')]} | {', '.join(stan)} |")
    text = "\n".join(out) + "\n"
    if outp:
        outp.write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
