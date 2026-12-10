"""W218_PHRASE_BREAK_PAST_10_WORDS (atu-method framework FW-KEEP-SCOPE; atu-nlp-wiki w218, Stan 2026-12-10): in a line that
runs past about 10 words, length may open a break before a graspable phrase; never a verb from its object. A weight, not a
forced split. "Graspable" has no test, so this file only counts every phrase start the other rules leave open, by phrase
type, for Stan to pick from. It changes no layout: no switch is wired into the engine or the publisher.

    python 5-machinery/scripts/w218.py --reach <out.md>

A site: a published line of more than 10 words; a phrase (not a finite clause, not a subject / object / complement) that
starts inside it; 3+ words on each side; the line before does not end on a function word; and the engine's own bars
(score(), with w130's join of a trailing adjunct off, since w218 amends it) do not close the break."""
import io, os, re, sys, json, contextlib, collections
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "5-machinery/scripts"))
from w214 import al, _tree, _sub, split_at, FORWARD  # noqa: E402

MIN_LINE = 11          # "past about 10 words"
MIN_SIDE = 3
NEVER = {"nsubj", "csubj", "obj", "iobj", "ccomp", "xcomp", "expl", "cop", "aux", "mark", "case", "det", "cc", "punct", "root",
         "fixed", "flat", "compound", "vocative", "discourse", "parataxis"}
TYPES = {
    "P1": "prepositional phrase hanging on the verb (other than 'of' / 'according to')",
    "P2": "prepositional phrase hanging on a noun (other than 'of' / 'according to')",
    "P3": "'of' phrase",
    "A1": "-ing / -ed phrase",
    "A2": "'to ...' infinitive phrase",
    "A3": "other adverbial phrase (time phrase without a preposition, adverb phrase)",
    "X1": "renaming phrase (appositive)",
    "X2": "second or later member of a pair or series of phrases",
    "X3": "anything else",
}
GROUPS = (("Prepositional adjuncts", ("P1", "P2", "P3")), ("Other adjuncts", ("A1", "A2", "A3")),
          ("Anything else", ("X1", "X2", "X3")))
CLAUSE_MARKS = {"that", "because", "for", "if", "when", "while", "until", "except", "although", "though", "as", "lest", "after",
                "before", "since", "insomuch", "inasmuch", "whether", "where", "save", "unless", "whereby", "wherein"}


def is_clause(k, by, kids):
    """the phrase is a clause (clause rules decide it, unchanged): its own subject, or a clause-introducing word. The parse
    cache carries no verb-form features, so a non-finite phrase is read from 'to' / -ing / -ed on the head (phrase_type)"""
    for c in kids.get(k, []):
        rel = (by[c].deprel or "").split(":")[0]
        if rel in ("nsubj", "csubj", "expl") or (rel == "mark" and by[c].form.lower() in CLAUSE_MARKS):
            return True
    return (by[k].deprel or "") == "acl:relcl"


def phrase_type(k, span, by, kids):
    t = by[k]
    rel = (t.deprel or "").split(":")[0]
    words = [by[i].form.lower() for i in span]
    if rel in NEVER or is_clause(k, by, kids):
        return None
    if rel == "appos":
        return "X1"
    verbal = t.upos in ("VERB", "AUX")
    if rel == "conj":
        return None if verbal else "X2"     # a conjoined predicate is clause-level
    if rel in ("advcl", "acl"):
        if words[0] == "to" or words[:2] == ["for", "to"] or (len(words) > 2 and words[:2] == ["in", "order"]):
            return "A2"
        if not verbal:
            return "X3"
        # a participle phrase: -ing / -ed / -en head with no modal or finite auxiliary; any other form is a finite predicate
        aux = {by[c].form.lower() for c in kids.get(k, []) if (by[c].deprel or "").split(":")[0] == "aux"}
        return "A1" if re.search(r"(ing|ed|en)$", t.form.lower()) and aux <= {"having", "being"} else None
    if rel in ("obl", "nmod"):
        if by[span[0]].upos == "ADP" or (by[span[0]].deprel or "") == "case":
            if words[0] == "of":
                return "P3"
            if words[:2] == ["according", "to"]:
                return None                     # w212 decides these; unchanged
            return "P1" if rel == "obl" else "P2"
        return "A3" if rel == "obl" else "X3"
    if rel == "advmod":
        return "A3"
    return "X3"


# a73: nothing breaks between the formula and what follows it (atu-method 2026-12-10; w214 keeps that)
AFTER_FORMULA = re.compile(r"\b(came|come|cometh) to pass(,? (that|behold|yea))*[,;:]?$", re.I)


def line_sites(S, V, a, b, line):
    """[(type, words before, token, bar or None)] for the phrase starts inside the published line [a, b)"""
    out = {}
    for si, sent in enumerate(V.sents):
        by, kids = _tree(sent)
        for k in sorted(by):
            if by[k].upos == "PUNCT":
                continue
            span = sorted(i for i in _sub(k, kids) if by[i].upos != "PUNCT")
            first = by[span[0]]
            o = V.off.get(id(first))
            if o is None or not a < o < b or len(span) < 2:
                continue
            typ = phrase_type(k, span, by, kids)
            if typ is None:
                continue
            head, tail = split_at(line, o - a)
            if len(head.split()) < MIN_SIDE or len(tail.split()) < MIN_SIDE:
                continue
            if AFTER_FORMULA.search(head) or al(head.split()[-1]) in FORWARD or (al(tail.split()[0]) == "of" and al(head.split()[-1]) in ("stead", "behalf", "midst")):
                continue
            # the widest phrase that starts here names the site
            if o in out and out[o][0] >= len(span):
                continue
            cand = [(ty, s0, i0) for oo, ty, s0, i0 in V.cands if oo == o]
            tys, s0, i0 = cand[0] if cand else ({"w218"}, sent, span[0])
            S.R7_NO.clear(); S.FORBID.clear()
            res = S.score(V, a, o, b, tys, s0, i0)
            bar = None if res[0] is not None else (res[2] or ["barred"])[0]
            out[o] = (len(span), typ, head, tail, bar)
    return [out[o][1:] for o in sorted(out)]


def books():
    for f in sorted((REPO / "data/text-files/v5-published").glob("*.txt")):
        book = f.stem.split("-2020")[0].split("-", 1)[1].replace("_", "")
        yield ("words-of-mormon" if book == "wordsofmormon" else book), f


def reach(out_path):
    os.chdir(REPO)
    import bofm_generate as g
    import seam_sim as S
    S.W130 = False                                  # the join w218 amends
    pins = set(json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"])
    found, bars, long_lines, errors = [], collections.Counter(), 0, []
    pinned_lines = 0
    for book, f in books():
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
                key = f"{book} {cv}"
                longs = [n for n, x in enumerate(lines) if len(x.split()) >= MIN_LINE]
                if longs and key in pins:
                    pinned_lines += len(longs)
                elif longs:
                    S.CURRENT_VERSE = S.sp.VERSE_TAG = key
                    S.CURRENT_BAND = "oral"
                    try:
                        V = S.Verse(list(lines), P.get((c, v), []))
                        for n in longs:
                            long_lines += 1
                            a = len(al(" ".join(lines[:n])))
                            b = a + len(al(lines[n]))
                            for typ, head, tail, bar in line_sites(S, V, a, b, lines[n]):
                                if bar:
                                    bars[bar] += 1
                                else:
                                    found.append((key, n, typ, head, tail))
                    except Exception as e:                      # reported below, never silently skipped
                        errors.append((key, repr(e)[:200]))
                cv = None
    report(out_path, found, bars, long_lines, pinned_lines, errors)


def report(out_path, found, bars, long_lines, pinned_lines, errors):
    # calibration: a known trailing phrase is found, and no site opens on an object
    assert any(k == "alma 50:39" and t.startswith("in the stead of his father") for k, _n, _ty, _h, t in found), \
        "calibration: Alma 50:39 '/ in the stead of his father' must be found"
    assert not any(k == "alma 50:39" and t.startswith("the judgment") for k, _n, _ty, _h, t in found), \
        "calibration: Alma 50:39 'to fill / the judgment-seat' (a verb from its object) must not be found"
    assert not any(AFTER_FORMULA.search(h) for _k, _n, _ty, h, _t in found) and \
        AFTER_FORMULA.search("And it came to pass") and AFTER_FORMULA.search("And it shall come to pass that,") and \
        not AFTER_FORMULA.search("And it came to pass after many days"), "calibration: a73 - no break right after the formula"
    n_type = collections.Counter(ty for _k, _n, ty, _h, _t in found)
    l_type = {ty: len({(k, n) for k, n, t, _h, _x in found if t == ty}) for ty in TYPES}
    all_lines = len({(k, n) for k, n, *_ in found})
    M = ["# w218: where a break could open before a phrase (review only; nothing published)", "",
         "The rule: once a line runs past about 10 words, a graspable phrase may break off, never a verb from its object. "
         "It is a permission, not a forced break. Nothing says yet which phrases count as graspable: **you pick, by type.**", "",
         f"- Published lines of 11+ words (verses you pinned left out): **{long_lines:,}**.",
         f"- Of those, lines with at least one open phrase break: **{all_lines:,}**.",
         f"- Left alone: {pinned_lines:,} long lines in pinned verses.", "",
         "## Counts", "", "| code | phrase type | possible breaks | lines affected |", "|---|---|---:|---:|"]
    for name, codes in GROUPS:
        M.append(f"| | **{name}** | **{sum(n_type[c] for c in codes):,}** | "
                 f"**{len({(k, n) for k, n, t, _h, _x in found if t in codes}):,}** |")
        M += [f"| {c} | {TYPES[c]} | {n_type[c]:,} | {l_type[c]:,} |" for c in codes]
    M += ["", "The types come from the computer's parse, which is sometimes wrong. Check the examples before picking a type.",
          "", "Known leaks: some breaks listed here cut a verb from a preposition it needs (Mosiah 18:34 \"apprised / of "
          "the coming\"), because the engine's list of such verbs is incomplete. Picking a type does not approve those.", ""]

    def show(rows):
        out = []
        for k, _n, ty, head, tail in rows:
            out += [f"**{k}** ({ty})", "", f"> before: {head} {tail}  ", f"> after: {head}  ", f"> {tail}", ""]
        return out

    M += ["## Mosiah 18 (every possible break)", ""] + show([x for x in found if x[0].startswith("mosiah 18:")])
    for name, codes in GROUPS:
        for c in codes:
            rows = [x for x in found if x[2] == c]
            step = max(1, len(rows) // 12)
            M += [f"## {c}: {TYPES[c]}", "", f"12 examples spread through the book, of {len(rows):,}.", ""] + show(rows[::step][:12])
    Path(out_path).write_text("\n".join(M) + "\n", encoding="utf-8")
    print("\n".join(M[:M.index("## Mosiah 18 (every possible break)")]))
    print("barred by the engine's other rules:", sum(bars.values()), bars.most_common(8))
    print("errors:", len(errors), errors[:5])


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--reach":
        reach(sys.argv[2])
    else:
        print(__doc__)
