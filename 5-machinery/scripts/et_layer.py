"""Skousen Earliest Text (ET) layer: a LOCAL, ANNOTATION-ONLY overlay on the edition's UD parse.

What it is. atu-nlp-wiki aligned Royal Skousen's *The Book of Mormon: The Earliest Text* (Yale 2009) word by word
against the LDS 1981 text this edition parses, and wrote the differences to its gitignored folder
`~/work/atu-nlp-wiki/derived/earliest-text/` (et-variants.tsv: one row per difference; README.md there gives the
sigla, the method and the limits). This module joins those rows to the tokens of the live parse,
`data/parses/v0-cache/<book>.json`, through character offsets into the LDS verse (the wiki's proposal; NOT the
.conllu export, four of whose sentences no longer align). Relayed by atu-method; Stan: "invent once, reuse often".

Placement (the wiki's proposal):
  - replace / delete: every non-PUNCT token whose [start, end) overlaps the row's LDS character span gets ET=<id>;
    the row's attributes (ETop, ETcls, ETstruct, ETcues, ETwords) sit on the span's first token.
  - insert (zero width): the first non-PUNCT token starting at or after the insertion point gets ETBefore=<id>;
    at the verse end, the verse's last non-PUNCT token gets ETAfter=<id>.
  - punctuation never carries a mark (the alignment ignores punctuation).

atu-method's conditions (binding; 2026-12-05):
  1. Local only. The layer's data lives in memory only; it is rebuilt from the wiki's files on every load and
     never written anywhere. Nothing from it reaches git except counts. This file holds no ET wording (the
     calibration's must-find checks the ET side by a hash). The data folder is ET_DIR (env ATU_ET_DIR overrides).
  2. Annotation only. annotate() returns a SIDE TABLE keyed (cv, sentence index, token id); it never writes to a
     token (bofm_generate.Tok has __slots__, so it could not attach an attribute if it tried) and nothing in
     seam_sim calls it. `--seam-sim <out>` is the proof: seam_sim run with annotate() hooked onto every
     g.parse_book() result, to diff against a plain run.
  3. Calibrated in-script (m23), on every load: the offsets join (every cache token's form equals its LDS slice),
     the must-find (2 Ne 5:17's two 'to' tokens carry its two replace rows), the must-not (no verse without a
     variant gets a mark; no PUNCT token gets a mark), and every row placed or reported (unplaced rows counted
     by reason).
  4. Use, for now: evidence in gate packets - the CLI below prints a verse's tokens with their marks. Local
     display only: never paste its ETwords into a committed file.

Usage (.venv python):
  et_layer.py <book> <c:v>       a verse's tokens with their ET marks (book: slug like 2nephi, or "2 Nephi")
  et_layer.py --calibrate        the calibration, with counts, plus the transfer onto g.parse_book()'s parse
  et_layer.py --seam-sim <out>   seam_sim.py <out>, with annotate() run on every book's parse first (needs
                                 PYTHONPATH=atu-method and the gitignored v0-bofm-original / v1-skousen-breaks)

API:
  annotate(book, parsed=None) -> {"tokens": {(cv, s, id): {"ET": [vid], "ETBefore": [vid], "ETAfter": [vid]}},
                                  "variants": {vid: {...}}, "unplaced": [(vid, reason)]}
    parsed=None reads the raw v0-cache coordinates. Given g.parse_book()'s output, marks transfer by (s, id) where
    the verse's tokens equal the cache's; a verse re-parsed at load (a v0-skousen-restorations verse) is matched
    word by word, and a mark on a token the re-parse does not share is listed in "unplaced".
  misc(layer, key) -> the CoNLL-U MISC fragments for one token (the wiki's proposed form).
"""
import csv, difflib, hashlib, json, os, re, sys
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCRIPTS = Path(__file__).resolve().parent
CACHE_DIR = REPO / "data" / "parses" / "v0-cache"
LDS_FILE = REPO / "data" / "text-files" / "lds-scriptures.txt"
ET_DIR = Path(os.environ.get("ATU_ET_DIR") or Path.home() / "work" / "atu-nlp-wiki" / "derived" / "earliest-text")

BOOKS = {"1 Nephi": "1nephi", "2 Nephi": "2nephi", "Jacob": "jacob", "Enos": "enos", "Jarom": "jarom",
         "Omni": "omni", "Words of Mormon": "words-of-mormon", "Mosiah": "mosiah", "Alma": "alma",
         "Helaman": "helaman", "3 Nephi": "3nephi", "4 Nephi": "4nephi", "Mormon": "mormon", "Ether": "ether",
         "Moroni": "moroni"}
_REF = re.compile(r"^(.+?) (\d+):(\d+)$")
_LDS_LINE = re.compile(r"^(.+? \d+:\d+)\s+(.*)$")
_WORD = re.compile(r"[A-Za-z]+(?:['’][A-Za-z]+)*")      # the wiki's word: letters, internal apostrophes
ID, HEAD, DEPREL, UPOS, LEMMA, FORM, START, END = range(8)  # a cache token's fields

# must-find (m23): 2 Ne 5:17's two rows replace the infinitive marker 'to' (chars 55-57 'to be industrious',
# 78-80 'to labor') with a finite that-clause opener. The ET side is checked by hash, never spelled out here.
MUST_FIND = {"2nephi": {"5:17": [("2 Nephi 5:17#1", 55, "to"), ("2 Nephi 5:17#2", 78, "to")]}}
MUST_FIND_ET_SHA1 = "35bdbb21563b"          # first 12 hex of sha1(the ET words, lowercased, single-spaced)
MUST_NOT = ("1nephi", "1:2")                  # identical in words to the ET (similarity 1.000)

_LAYER = None


def _slug(book):
    b = book.strip()
    return BOOKS.get(b) or BOOKS.get(b.title()) or (b if b in BOOKS.values() else b.lower().replace(" ", ""))


def _lds_verses():
    out = {}
    for line in LDS_FILE.read_text(encoding="utf-8").splitlines():
        m = _LDS_LINE.match(line)
        if not m:
            continue
        r = _REF.match(m.group(1))
        if r and r.group(1) in BOOKS:
            out[(BOOKS[r.group(1)], f"{r.group(2)}:{r.group(3)}")] = m.group(2)
    return out


def _rows():
    with open(ET_DIR / "et-variants.tsv", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def _sha(words):
    return hashlib.sha1(" ".join(words.lower().split()).encode("utf-8")).hexdigest()[:12]


def _build():
    """The whole layer, from the wiki's rows and the raw v0-cache, in memory."""
    lds = _lds_verses()
    cache = {b: json.loads((CACHE_DIR / f"{b}.json").read_text(encoding="utf-8")) for b in BOOKS.values()}
    marks = {b: defaultdict(lambda: {"ET": [], "ETBefore": [], "ETAfter": []}) for b in BOOKS.values()}
    variants, unplaced, span_mismatch = {}, [], []
    rows = _rows()
    for row in rows:
        vid = row["variant_id"]
        m = _REF.match(row["ref"])
        book, cv = BOOKS.get(m.group(1)) if m else None, f"{m.group(2)}:{m.group(3)}" if m else None
        cs, ce = int(row["lds_char_start"]), int(row["lds_char_end"])
        info = {"book": book, "cv": cv, "op": row["op"], "cls": row["class"], "struct": row["structural"],
                "cues": row["structural_cues"], "words": row["et_words"], "lds_words": row["lds_words"],
                "span": (cs, ce), "first": None}
        variants[vid] = info
        text, sents = lds.get((book, cv)), cache.get(book, {}).get(cv)
        if text is None or sents is None:
            unplaced.append((vid, "verse missing from the LDS text or the cache")); continue
        if row["op"] != "insert" and [w.lower() for w in _WORD.findall(text[cs:ce].replace("-", " "))] != \
                [w.lower() for w in row["lds_words"].split()]:
            span_mismatch.append(vid)
        toks = [(si, t) for si, s in enumerate(sents) for t in s if t[UPOS] != "PUNCT"]
        if row["op"] == "insert":
            after = [(si, t) for si, t in toks if t[START] >= cs]
            if after and cs < len(text):
                si, t = min(after, key=lambda x: x[1][START])
                hit, key_ = [(si, t)], "ETBefore"
            elif toks:
                hit, key_ = [max(toks, key=lambda x: x[1][START])], "ETAfter"
            else:
                unplaced.append((vid, "insert in a verse with no non-PUNCT token")); continue
        else:
            hit, key_ = [(si, t) for si, t in toks if t[START] < ce and t[END] > cs], "ET"
            if not hit:
                unplaced.append((vid, f"{row['op']} span overlaps no non-PUNCT token")); continue
        for si, t in hit:
            marks[book][(cv, si, t[ID])][key_].append(vid)
        info["first"] = (cv, hit[0][0], hit[0][1][ID])
        info["mark"] = key_
    return {"lds": lds, "cache": cache, "marks": marks, "variants": variants, "unplaced": unplaced,
            "span_mismatch": span_mismatch, "rows": len(rows)}


def _calibrate(L, verbose=False):
    """m23: assert the join, the must-find, the must-not and full placement; return the counts."""
    say = print if verbose else (lambda *a, **k: None)
    lds, cache, marks, variants = L["lds"], L["cache"], L["marks"], L["variants"]
    # the join: every cache token's form is its LDS slice
    n_tok, bad = 0, []
    for b, verses in cache.items():
        for cv, sents in verses.items():
            text = lds.get((b, cv))
            for si, s in enumerate(sents):
                for t in s:
                    n_tok += 1
                    if text is None or text[t[START]:t[END]] != t[FORM]:
                        bad.append((b, cv, si, t[ID]))
    say(f"join: {n_tok} cache tokens, {n_tok - len(bad)} equal their LDS slice, {len(bad)} do not")
    assert not bad, f"calibration: {len(bad)} cache tokens do not equal their LDS slice, e.g. {bad[:3]}"
    assert not L["span_mismatch"], f"calibration: rows whose LDS span is not their lds_words: {L['span_mismatch'][:5]}"
    say(f"rows: every replace/delete row's LDS character span reproduces its lds_words")
    # must-find
    for b, by_cv in MUST_FIND.items():
        for cv, wants in by_cv.items():
            sents = cache[b][cv]
            for vid, start, form in wants:
                tok = [(si, t) for si, s in enumerate(sents) for t in s if t[START] == start]
                assert tok and tok[0][1][FORM] == form, f"calibration: {b} {cv} has no '{form}' at char {start}"
                si, t = tok[0]
                on = sorted(k for k, m in marks[b].items() if vid in m["ET"])
                assert on == [(cv, si, t[ID])], f"calibration: {vid} must sit on exactly {b} {cv} s{si} #{t[ID]} '{form}', got {on}"
                v = variants[vid]
                assert (v["op"], v["struct"], len(v["words"].split())) == ("replace", "yes", 3), f"calibration: {vid} {v['op']}/{v['struct']}"
                assert _sha(v["words"]) == MUST_FIND_ET_SHA1, f"calibration: {vid}'s ET words changed (sha {_sha(v['words'])})"
                say(f"must-find: {vid} sits on {b} {cv} sentence {si} token {t[ID]} '{form}' (chars {t[START]}-{t[END]}), "
                    f"op=replace, structural=yes, cues={v['cues']}, ET side 3 words (hash ok)")
    # must-not
    b, cv = MUST_NOT
    with_rows = {(v["book"], v["cv"]) for v in variants.values()}
    assert (b, cv) not in with_rows, f"calibration: the must-not verse {b} {cv} now has a variant row"
    assert not [k for k in marks[b] if k[0] == cv], f"calibration: {b} {cv} has no variant but carries ET marks"
    stray = [(bk, k) for bk, ms in marks.items() for k in ms if (bk, k[0]) not in with_rows]
    assert not stray, f"calibration: marks in verses with no variant row: {stray[:3]}"
    punct = [(bk, k) for bk, ms in marks.items() for k in ms
             if next(t for t in cache[bk][k[0]][k[1]] if t[ID] == k[2])[UPOS] == "PUNCT"]
    assert not punct, f"calibration: PUNCT tokens carry marks: {punct[:3]}"
    say(f"must-not: {b} {cv} (no variant) carries no mark; no verse without a row carries one; no PUNCT token carries one")
    # placement
    placed = sum(1 for v in variants.values() if v["first"] is not None)
    assert placed + len(L["unplaced"]) == L["rows"], "calibration: a row is neither placed nor reported"
    reasons = Counter(r for _v, r in L["unplaced"])
    say(f"placement: {L['rows']} rows, {placed} placed on >= 1 token, {len(L['unplaced'])} unplaced"
        + (f" {dict(reasons)}" if reasons else ""))
    return counts(L)


def counts(L):
    variants, marks = L["variants"], L["marks"]
    n_marked = sum(len(ms) for ms in marks.values())
    by_key = Counter(k for ms in marks.values() for m in ms.values() for k in ("ET", "ETBefore", "ETAfter") if m[k])
    struct_rows = [v for v in variants.values() if v["struct"] == "yes"]
    struct_toks = [1 for ms in marks.values() for m in ms.values()
                   if any(variants[vid]["struct"] == "yes" for vid in m["ET"] + m["ETBefore"] + m["ETAfter"])]
    return {"rows": L["rows"], "verses": len({(v["book"], v["cv"]) for v in variants.values()}),
            "tokens_marked": n_marked, "tokens_by_mark": dict(by_key),
            "tokens_multi": sum(1 for ms in marks.values() for m in ms.values()
                                if len(m["ET"]) + len(m["ETBefore"]) + len(m["ETAfter"]) > 1),
            "structural_rows": len(struct_rows),
            "structural_verses": len({(v["book"], v["cv"]) for v in struct_rows}),
            "structural_tokens": len(struct_toks),
            "rows_by_op": dict(Counter(v["op"] for v in variants.values())),
            "rows_by_class": dict(Counter(v["cls"] for v in variants.values())),
            "unplaced": len(L["unplaced"]), "unplaced_by_reason": dict(Counter(r for _v, r in L["unplaced"]))}


def load():
    """The layer (built and calibrated once per process; memory only)."""
    global _LAYER
    if _LAYER is None:
        L = _build()
        _calibrate(L)
        _LAYER = L
    return _LAYER


def _copy(m):
    return {k: list(v) for k, v in m.items() if v}


def annotate(book, parsed=None):
    """ET marks for one book as a side table; reads the parse, never writes to it (see the module docstring)."""
    L = load()
    b = _slug(book)
    raw, mk = L["cache"][b], L["marks"][b]
    vids = {vid for m in mk.values() for k in m for vid in m[k]}
    out = {"tokens": {}, "variants": {vid: dict(L["variants"][vid]) for vid in vids}, "unplaced": [],
           "realigned": [], "restored": []}
    if parsed is None:
        out["tokens"] = {k: _copy(m) for k, m in mk.items()}
        return out
    by_cv = defaultdict(list)
    for k in mk:
        by_cv[k[0]].append(k)
    for cv, keys in by_cv.items():
        tup = tuple(int(x) for x in cv.split(":"))
        sents = parsed.get(tup, parsed.get(cv, []))
        same = len(sents) == len(raw[cv]) and all(
            len(s) == len(r) and all((int(t.id), t.form, t.start, t.end) == (x[ID], x[FORM], x[START], x[END])
                                     for t, x in zip(s, r)) for s, r in zip(sents, raw[cv]))
        if same:
            for k in keys:
                out["tokens"][k] = _copy(mk[k])
            continue
        # re-parsed at load (a v0-skousen-restorations verse): match the non-PUNCT words
        out["realigned"].append(cv)
        a = [(si, x[ID], x[FORM]) for si, r in enumerate(raw[cv]) for x in r if x[UPOS] != "PUNCT"]
        p = [(si, int(t.id), t.form) for si, s in enumerate(sents) for t in s if t.upos != "PUNCT"]
        sm = difflib.SequenceMatcher(None, [w for *_x, w in a], [w for *_x, w in p], autojunk=False)
        to = {}
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == "equal":
                for i, j in zip(range(i1, i2), range(j1, j2)):
                    to[(cv, a[i][0], a[i][1])] = (cv, p[j][0], p[j][1])
        mapped = set(to.values())
        parse_only = Counter(w.lower() for si, i, w in p if (cv, si, i) not in mapped)

        def restored(vid):
            # the load-time restoration already reads the ET here: its words are among the re-parse's own words
            v = L["variants"][vid]
            return v["op"] == "delete" or not Counter(v["words"].lower().split()) - parse_only
        for k in keys:
            for kind, vs in mk[k].items():
                for vid in vs:
                    if k in to:
                        out["tokens"].setdefault(to[k], {}).setdefault(kind, []).append(vid)
                        if out["variants"][vid]["first"] == k:
                            out["variants"][vid]["first"] = to[k]
                        if kind != "ET" and restored(vid):
                            out["restored"].append((vid, f"{b} {cv}: insertion already in the re-parsed text; mark kept"))
                    elif restored(vid):
                        out["restored"].append((vid, f"{b} {cv}: LDS token replaced or dropped by the re-parsed text, "
                                                     f"which reads the ET here; no token to mark"))
                    else:
                        out["unplaced"].append((vid, f"{b} {k}: token not in the re-parse"))
    return out


def misc(layer, key):
    """CoNLL-U MISC fragments for one token of annotate()'s result (the wiki's proposed form; local only)."""
    m, frags = layer["tokens"].get(key, {}), []
    for k in ("ET", "ETBefore", "ETAfter"):
        for vid in m.get(k, []):
            v = layer["variants"][vid]
            frags.append(f"{k}={vid.replace(' ', '')}")
            if v["first"] == key or k != "ET":
                frags += [f"ETop={v['op']}", f"ETcls={v['cls']}", f"ETstruct={v['struct']}"]
                if v["cues"]:
                    frags.append(f"ETcues={v['cues']}")
                if v["words"]:
                    frags.append(f"ETwords={v['words'].replace(' ', '_')}")
    return frags


def show(book, cv):
    """Print a verse's tokens with their ET marks (local display only)."""
    b = _slug(book)
    layer = annotate(b)
    L = load()
    print(f"{b} {cv}: {L['lds'][(b, cv)]}")
    for si, s in enumerate(L["cache"][b][cv]):
        print(f"-- sentence {si}")
        for t in s:
            f = misc(layer, (cv, si, t[ID]))
            print(f"{t[ID]:>4} {t[FORM]:<16} {t[UPOS]:<6} {t[DEPREL]:<12} {t[HEAD]:>4}  {'|'.join(f) if f else '_'}")
    if not layer["tokens"] or not any(k[0] == cv for k in layer["tokens"]):
        print("(no ET marks in this verse)")


def _transfer_report():
    """--calibrate's second half: the marks carried onto g.parse_book()'s parse, the object the engine reads."""
    sys.path.insert(0, str(SCRIPTS))
    import contextlib, io
    import bofm_generate as g
    tot, unpl, realigned, rest = 0, [], [], []
    for b in BOOKS.values():
        with contextlib.redirect_stderr(io.StringIO()):
            p = g.parse_book(b)
        r = annotate(b, p)
        tot += len(r["tokens"]); unpl += r["unplaced"]; rest += r["restored"]
        realigned += [f"{b} {cv}" for cv in r["realigned"]]
    print(f"transfer onto g.parse_book(): {tot} tokens marked; {len(realigned)} re-parsed verses (v0-skousen-restorations) "
          f"matched word by word ({', '.join(realigned)}); {len(rest)} rows the re-parse already reads; "
          f"{len(unpl)} marks lost")
    for vid, why in rest + unpl:
        print(f"   {vid}: {why}")
    assert not unpl, "calibration: a mark could not be carried onto g.parse_book()'s parse"


def _seam_sim(out):
    """seam_sim.py <out> with annotate() run on every g.parse_book() result first (the inertness proof)."""
    sys.path.insert(0, str(SCRIPTS))
    import bofm_generate as g
    orig, seen = g.parse_book, Counter()

    def hooked(book):
        p = orig(book)
        r = annotate(book, p)
        seen[book] += 1
        seen["tokens"] += len(r["tokens"])
        return p
    g.parse_book = hooked
    import seam_sim
    sys.argv = ["seam_sim.py", out]
    seam_sim.main()
    books = [b for b in BOOKS.values() if seen[b]]
    print(f"ET layer hook: annotate() ran {sum(seen[b] for b in books)} times over {len(books)}/15 books, "
          f"{seen['tokens']} token marks returned")
    assert len(books) == 15, "the hook did not see every book"


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args = sys.argv[1:]
    if args[:1] == ["--calibrate"]:
        L = _build()
        print(json.dumps(_calibrate(L, verbose=True), indent=1))
        globals()["_LAYER"] = L
        _transfer_report()
    elif args[:1] == ["--seam-sim"] and len(args) == 2:
        _seam_sim(args[1])
    elif len(args) >= 2:
        show(" ".join(args[:-1]), args[-1])
    else:
        print(__doc__); sys.exit(2)
