"""Read-only reach scans for atu-nlp-wiki w147 and w148 (atu-method's relay of wiki 2655cc6). Nothing here publishes.

  even    (w147) every even-phrase (focusing *even* + a prepositional phrase; "yea, even" counted apart) in the published
          text (v5), typed by: where it is (opening a published line, or inside one); what the engine's w53 tests give it
          (extra_seams' slot test; SEAM_EVEN_SLOT's same-role test); and the two shapes w147 holds open
          (seam_sim.w147_shape): 'particle' - a direction adverb on the phrase's governor before it; 'range' - the second
          half of a from … to range.
  w148    every published break whose second line is a trailing adjunct phrase in _w130_phrase's shape (the line lies in
          the subtree of one obl / advmod / nmod head hung on a word of the line before) that _w130_phrase REFUSES because
          something inside it predicates, by what refuses it (refusal()).
  engine  (--engine-dir DIR, needs SEAM_W130=1) the current build run with SEAM_W130=1, logging every candidate break the
          engine scored where _w130_phrase refused the trailing phrase for the same reason - the sites w148 decides in the
          engine, beside the published breaks above.

Skousen (third-party arrangement): his mark at each site is read by word alignment (difflib over alnum words, so Earliest-
Text wording differences do not drop a verse). A break of his is counted "forced" when his two lines there, joined, would
pass 88 characters (atu-nlp-wiki w147's caveat: his sense lines never do). Only COUNTS go to stdout / <counts.json>'s
"counts"; each site's mark goes to --private.

    SEAM_W130=1 PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/even_slot_reach.py <counts.json>
        [--engine-dir DIR] [--private <skousen_sites.md>]
"""
import sys, io, os, json, re, difflib, contextlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import seam_sim as ss
import skousen_column as sc

sp, g, al = ss.sp, ss.g, sc.al
REPO = Path(__file__).resolve().parents[2]
V5 = REPO / "data/text-files/v5-published"
SK = REPO / "data/text-files/v1-skousen-breaks"
CLAUSE_RELS = ("nsubj", "csubj", "acl", "advcl", "ccomp", "xcomp", "parataxis", "cop")
SK_MAX = 88


def word_starts(lines):
    """alnum offset of each whitespace word of the joined lines, and the set of word indices that open a line"""
    offs, opens, acc = [], set(), 0
    for n, ln in enumerate(lines):
        for m, w in enumerate(ln.split()):
            if m == 0 and n > 0:
                opens.add(len(offs))
            offs.append(acc); acc += len(al(w))
    return offs, opens


def sk_map(ours, theirs):
    """our word index -> Skousen word index, over equal alnum words"""
    a = [al(w) for ln in ours for w in ln.split()]
    b = [al(w) for ln in theirs for w in ln.split()]
    m = {}
    for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for d in range(blk.size):
            m[blk.a + d] = blk.b + d
    return m


def relaxed_w130(w2, h, by, kids):
    """_w130_phrase's shape test without its last condition (nothing inside predicates): the subtree, or None"""
    ids2 = [int(x.id) for x in w2 if x.upos != "PUNCT" and str(x.id).isdigit() and by.get(int(x.id)) is x]
    if not ids2 or h not in by or len(ids2) != len([x for x in w2 if x.upos != "PUNCT"]):
        return None
    sub_, st_ = {h}, list(kids.get(h, []))
    while st_:
        d_ = st_.pop(); sub_.add(d_); st_ += kids.get(d_, [])
    if not set(ids2) <= sub_ or (by[h].deprel or "").split(":")[0] not in ("obl", "advmod", "nmod"):
        return None
    if not by[h].head or int(by[h].head) >= min(ids2):
        return None
    return sub_


def refusal(sub_, h, by):
    """What predicates inside a refused phrase, by the highest predicating tokens (those whose parent does not predicate):
    'relative' - an acl:relcl on a noun; 'acl' - another clause on a noun (participle, infinitive, content clause);
    'head-verb' - the phrase's own head is a verb; 'verbal-noun' - an -ing / verb form after a preposition (obl / nmod with
    its own case: "to the exhausting of his strength"); 'prep-verb' - only a complex preposition the parser tags VERB
    ("according to", "concerning": case / fixed / mark); 'other' - an adverbial or complement clause, a copula, a subject."""
    if by[h].upos in ("VERB", "AUX"):
        return "head-verb"
    P = {j for j in sub_ if j != h and (by[j].upos in ("VERB", "AUX") or (by[j].deprel or "").split(":")[0] in CLAUSE_RELS)}
    top = [j for j in P if not (by[j].head and int(by[j].head) in P)]
    kinds = set()
    for j in top:
        rel = by[j].deprel or ""
        if rel == "acl:relcl":
            kinds.add("relative")
        elif rel.split(":")[0] == "acl":
            kinds.add("acl")
        elif by[j].upos == "VERB" and rel.split(":")[0] in ("case", "fixed", "mark"):
            kinds.add("prep-verb")
        elif by[j].upos == "VERB" and rel.split(":")[0] in ("obl", "nmod", "conj", "obj"):
            kinds.add("verbal-noun")
        else:
            kinds.add("other")
    for k in ("relative", "acl", "other", "verbal-noun", "prep-verb"):
        if k in kinds:
            return k
    return "other"


class Marks:
    """published / Skousen marks for one verse, by alnum offset"""

    def __init__(self, lines, sk_lines):
        self.lines, self.sl = lines, sk_lines
        self.offs, self.opens = word_starts(lines)
        self.w_at = {o: n for n, o in enumerate(self.offs)}
        self.skm = sk_map(lines, sk_lines) if sk_lines else {}
        self.sk_offs = word_starts(sk_lines)[1] if sk_lines else set()
        self.sk_line_of = {}
        if sk_lines:
            n = 0
            for li, ln in enumerate(sk_lines):
                for _ in ln.split():
                    self.sk_line_of[n] = li; n += 1

    def published(self, o):
        return self.w_at.get(o) in self.opens

    def skousen(self, o):
        n = self.w_at.get(o)
        if n is None or not self.sl:
            return "n/a"
        m = self.skm.get(n)
        if m is None:
            return "n/a"
        if m not in self.sk_offs:
            return "join"
        li = self.sk_line_of[m]
        return "break-forced" if len(self.sl[li - 1]) + 1 + len(self.sl[li]) > SK_MAX else "break"


def even_site(e, by, kids, span):
    """the phrase head k an even-led prepositional phrase opens on, or None"""
    k0 = k = int(by[e].head)
    first = next((j for j in range(span[k0][0], span[k0][1] + 1) if j in by and by[j].upos != "PUNCT"), None)
    if first != e:
        return None                       # even inside its phrase ("not even one")
    if ss._case_word(k0, by, kids) is None and by[k0].upos == "ADV":
        # "even down to the commencement" (1 Ne 5:12: even > down > noun); "even down to this time" (Hel 6:29: the noun
        # hangs on down)
        under = [c for c in kids.get(k0, []) if c > k0 and ss._case_word(c, by, kids)]
        if under:
            k = min(under)
        elif by[k0].head and int(by[k0].head) in by:
            k = int(by[k0].head)
    return k if ss._case_word(k, by, kids) else None


def engine_run(out_dir):
    """the current build with SEAM_W130=1, logging every scored break whose trailing phrase _w130_phrase refuses for a
    predicate inside it: {(verse, sentence index, first token id): row}"""
    orig, log = ss._w130_phrase, {}

    def wrapped(w2, h, by, kids):
        r = orig(w2, h, by, kids)
        if not r:
            sub_ = relaxed_w130(w2, h, by, kids)
            if sub_ is not None:
                si = next((n for n, s in enumerate(ss.CURRENT_SENTS or []) if any(t is w2[0] for t in s)), None)
                key = (ss.CURRENT_VERSE or "(calibration)", si, int(w2[0].id))
                row = log.setdefault(key, {"why": refusal(sub_, h, by), "head": by[h].form, "rel": by[h].deprel,
                                           "gov": by[int(by[h].head)].form, "bands": set(), "w2": set()})
                row["bands"].add(ss.CURRENT_BAND or "?"); row["w2"].add(len([x for x in w2 if x.upos != "PUNCT"]))
        return r
    ss._w130_phrase = wrapped
    argv = sys.argv
    sys.argv = ["seam_sim.py", str(out_dir)]
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            ss.main()
    finally:
        sys.argv, ss._w130_phrase = argv, orig
    return {k: v for k, v in log.items() if k[0] != "(calibration)" and k[1] is not None}


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    out = Path(sys.argv[1])
    priv = Path(sys.argv[sys.argv.index("--private") + 1]) if "--private" in sys.argv else None
    eng_dir = Path(sys.argv[sys.argv.index("--engine-dir") + 1]) if "--engine-dir" in sys.argv else None
    if eng_dir:
        assert ss.W130, "--engine-dir needs SEAM_W130=1"
    # m23: the refusal classes on their named shapes are asserted after the scan (Ether 2:13 relative; 1 Ne 4:15 prep-verb)
    eng = engine_run(eng_dir) if eng_dir else {}
    print(f"engine: {len(eng)} scored break sites refused by _w130_phrase for a predicate inside", flush=True)
    even_rows, w148_rows, eng_rows = [], [], []
    for book in g.BOOKFILE:
        with contextlib.redirect_stderr(io.StringIO()):
            parsed = g.parse_book(book)
        ss.apply_a61(book, parsed)
        name = g._published_target(book).name
        v5 = sc.verses(V5 / name)
        skf = sc.skousen_file(Path(name), SK)
        skv = sc.verses(skf) if skf else {}
        built = {b: sc.verses(eng_dir / b / name) for b in ("oral", "silent")} if eng_dir else {}
        for cv, sents in sorted(parsed.items()):
            ref = f"{cv[0]}:{cv[1]}"
            lines = v5.get(ref)
            if not lines:
                continue
            tag = f"{book} {ref}"
            ss.CURRENT_VERSE = sp.VERSE_TAG = tag
            V = ss.Verse(lines, sents)              # the engine's repairs run on the parse, as in a build
            M = Marks(lines, skv.get(ref))
            # ---- w147: even-phrases
            for s in sents:
                by, kids, span = sp._tree(s)
                for e, t in by.items():
                    if (t.form or "").lower() != "even" or not t.head or int(t.head) not in by:
                        continue
                    k = even_site(e, by, kids, span)
                    if k is None:
                        continue
                    prev = max((j for j in by if j < e and by[j].upos != "PUNCT"), default=None)
                    yea = prev is not None and (by[prev].form or "").lower() == "yea"
                    lead = prev if yea else e
                    if id(by[lead]) not in V.off:
                        continue
                    o = V.off[id(by[lead])]
                    x = by[k]
                    old = ss.EVEN_SLOT
                    try:
                        ss.EVEN_SLOT = False
                        w53_slot = "S-c" in ss.extra_seams(x, k, by, kids, span)
                    finally:
                        ss.EVEN_SLOT = old
                    h = int(x.head) if x.head and int(x.head) in by else None
                    on_pred = (x.deprel or "").split(":")[0] == "obl" and h is not None
                    same_role = on_pred and not yea and not w53_slot and ss.even_same_role(k, h, by, kids, span) is not None
                    shape = ss.w147_shape(k, by, kids, span)
                    cls = "w53-slot" if w53_slot else "w53-same-role" if same_role else "none"     # the engine's typing
                    even_rows.append({"verse": tag, "yea": yea, "opens_line": M.published(o), "class": cls, "w147": shape,
                                      "prep": ss._case_word(k, by, kids), "head": x.form, "rel": x.deprel,
                                      "gov": by[h].form if h else None, "skousen": M.skousen(o), "lines": lines})
            # ---- w148: published breaks before a trailing adjunct phrase that _w130_phrase refuses
            starts = sorted(M.offs[n] for n in M.opens)
            tok_at = {}
            for s in sents:
                for t in s:
                    if id(t) in V.off and t.upos != "PUNCT":
                        tok_at.setdefault(V.off[id(t)], (t, s))
            for li, o in enumerate(starts, start=1):
                if o not in tok_at:
                    continue
                t, s = tok_at[o]
                end = starts[li] if li < len(starts) else 10 ** 9
                w2 = V.toks(o, end)
                if any(not any(y is x for y in s) for x in w2 if x.upos != "PUNCT"):
                    continue                          # the line runs into another sentence: no single phrase
                h, by, kids, span = ss._unit_head(s, int(t.id))
                sub_ = relaxed_w130(w2, h, by, kids)
                if sub_ is None or ss._w130_phrase(w2, h, by, kids):
                    continue
                n_words = len(lines[li - 1].split()) + len(lines[li].split())
                w148_rows.append({"verse": tag, "line": li, "why": refusal(sub_, h, by), "head": by[h].form,
                                  "rel": by[h].deprel, "gov": by[int(by[h].head)].form,
                                  "even": re.match(r"(yea,? )?even\b", lines[li].lower()) is not None,
                                  "joined_words": n_words, "below_bound": n_words <= ss.OUTER,
                                  "skousen": M.skousen(o), "pair": [lines[li - 1], lines[li]]})
            # ---- engine sites in this verse
            for (vt, si, tid), row in eng.items():
                if vt != tag:
                    continue
                t = next((x for x in sents[si] if str(x.id).isdigit() and int(x.id) == tid), None)
                if t is None or id(t) not in V.off:
                    continue
                o = V.off[id(t)]
                bb = {b: o in sc.breaks(built[b].get(ref, [])) for b in built}
                eng_rows.append({"verse": tag, "why": row["why"], "head": row["head"], "rel": row["rel"], "gov": row["gov"],
                                 "bands_scored": sorted(row["bands"]), "built_break": bb, "published": M.published(o),
                                 "skousen": M.skousen(o), "word": t.form,
                                 "even": (t.form or "").lower() in ("even", "yea")})
        print(book, len(even_rows), len(w148_rows), len(eng_rows), flush=True)
    ss.CURRENT_VERSE = sp.VERSE_TAG = None
    # m23: the scan finds its named shapes
    by_v = {}
    for r in even_rows:
        by_v.setdefault(r["verse"], []).append(r)
    must = {"helaman 4:7": "range", "helaman 8:16": "range", "helaman 6:29": "range", "3nephi 5:15": "range",
            "alma 22:27": "range", "ether 2:7": "particle", "ether 2:13": "particle", "ether 14:26": "particle",
            "alma 16:2": "w53-same-role", "ether 14:23": "w53-same-role", "mosiah 18:9": "w53-slot"}
    for v, c in must.items():
        assert any(c in (r["class"], r["w147"]) for r in by_v.get(v, [])), f"calibration: {v} must scan as {c} ({by_v.get(v)})"
    assert not any(r["class"].startswith("w53") for r in by_v.get("mormon 9:25", [])), "calibration: Mormon 9:25 is no filled slot"
    w_by = {(r["verse"], r["line"]): r["why"] for r in w148_rows}
    assert any(v == "ether 2:13" and c == "relative" for (v, _), c in w_by.items()), "calibration: Ether 2:13's phrase carries a relative"
    assert any(v == "1nephi 4:15" and c == "prep-verb" for (v, _), c in w_by.items()), "calibration: 1 Ne 4:15 'according to' is prep-verb"
    counts = {}

    def bump(key, r, published=True):
        c = counts.setdefault(key, {"sites": 0, "published_break": 0, "sk_break": 0, "sk_break_forced": 0, "sk_join": 0, "sk_na": 0})
        c["sites"] += 1
        c["published_break"] += bool(published)
        c[{"break": "sk_break", "break-forced": "sk_break_forced", "join": "sk_join"}.get(r["skousen"], "sk_na")] += 1
    for r in even_rows:
        lead = "yea-even" if r["yea"] else "even"
        bump(f"even|{lead}|{r['w147'] or 'no-w147-shape'}|engine:{r['class']}|{'line-open' if r['opens_line'] else 'inside-line'}",
             r, r["opens_line"])
    for r in w148_rows:
        bump(f"w148-published|{r['why']}|{'even' if r['even'] else 'no-even'}|{'below' if r['below_bound'] else 'past'}-bound", r)
    for r in eng_rows:
        took = "built-break" if any(r["built_break"].values()) else "built-join"
        bump(f"w148-engine|{r['why']}|{took}", r, r["published"])
    out.write_text(json.dumps({"counts": counts,
                               "w147_published_sites": [{k: r[k] for k in ("verse", "class", "w147", "prep", "head", "rel", "gov", "yea")}
                                                        | {"lines": r["lines"]}
                                                        for r in even_rows if r["w147"] and r["opens_line"]],
                               "w147_joined_sites": [{k: r[k] for k in ("verse", "class", "w147", "prep", "head", "gov", "yea")}
                                                     for r in even_rows if r["w147"] and not r["opens_line"]],
                               "w148_published_sites": [{k: r[k] for k in ("verse", "why", "head", "rel", "gov", "even", "joined_words")}
                                                        | {"pair": r["pair"]} for r in w148_rows],
                               "w148_engine_sites": [{k: r[k] for k in ("verse", "why", "head", "rel", "gov", "word", "bands_scored",
                                                                        "built_break", "published")} for r in eng_rows]},
                              indent=1, ensure_ascii=False), encoding="utf-8")
    for k in sorted(counts):
        print(k, counts[k])
    if priv:
        with open(priv, "w", encoding="utf-8") as f:
            f.write("# LOCAL ONLY - Skousen's mark at each w147 / w148 site (third-party arrangement); never commit\n\n")
            for r in even_rows:
                if r["w147"] or r["class"].startswith("w53"):
                    f.write(f"- {r['verse']} [{r['w147'] or '-'}; engine {r['class']}{', yea' if r['yea'] else ''}; "
                            f"{'line-open' if r['opens_line'] else 'inside'}] Skousen: {r['skousen']}\n")
            f.write("\n## w148, published breaks\n\n")
            for r in w148_rows:
                f.write(f"- {r['verse']} line {r['line']} [{r['why']}; {r['joined_words']} words] Skousen: {r['skousen']} - "
                        f"'{r['pair'][1][:90]}'\n")
            f.write("\n## w148, engine sites (SEAM_W130=1)\n\n")
            for r in eng_rows:
                f.write(f"- {r['verse']} '/ {r['word']}' [{r['why']}; head {r['head']}] built {r['built_break']} "
                        f"published {r['published']} Skousen: {r['skousen']}\n")
        print("private ->", priv)


if __name__ == "__main__":
    main()
