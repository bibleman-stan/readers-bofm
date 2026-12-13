"""W87B_SHORT_DESCRIBING_REL census: clause-final describing relatives on a name, by length, from the live parse.

The population (w87 (b), framework FW-BAR-REL, read with w47's cues):
  - an acl:relcl whose first word (past punctuation and a pied-piped preposition) is which / who / whom / whose:
    not a that-relative (w47 defines it), not a zero relative, not when / where (w47 leaves those undecided);
  - on a name: seam_sim._named (a proper noun not inside an of-phrase or prepositional phrase, or a noun named in its
    own phrase; no that / those / such / same / this / these pointing ahead) - the engine's own describing cue - and
    not a plural group name (seam_sim._w87b_plural);
  - ending its clause: no word after the relative's last word belongs to its head noun's clause, leaving out the
    clause's conjuncts, paratactic clauses and adverbial clauses (each a clause of its own, FW-SEAM-SA);
  - its length: the relative's own words (punctuation not counted).
The site test is the engine's own (seam_sim.w87b_shape / w87b_site), so the census and SEAM_W87B read one definition.
A wider count (any proper-noun head, in a prepositional phrase or not) is printed beside it, to compare with the wiki's.

Per site: the published (v5) layout, Skousen's layout and the engine's default output (a run folder) - does each break
before the relative, and how many words are already on the line (FW-GAUGE's left-length band).

Skousen's per-site breaks are third-party arrangement data (CLAUDE.md "Third-party material"): they are written only
to the private folder given by --private, never to the repo. Stdout prints counts only.

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/w87b_short_rel_census.py \
        --engine <seam_sim run folder>/oral --private <private folder> [--max 4]
"""
import argparse, contextlib, io, json, re, sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import seam_sim as ss                    # noqa: E402  (edition flags applied at import, as the engine runs)

REPO = Path(__file__).resolve().parents[2]
SK_DIR = REPO / "data/text-files/v1-skousen-breaks"
V5_DIR = REPO / "data/text-files/v5-published"
WH = ("which", "who", "whom", "whose")
CLAUSE_OWN = ("conj", "parataxis", "advcl")
FIT = {"alma", "helaman", "ether", "moroni", "4nephi", "omni", "enos", "words-of-mormon"}   # FW-GAUGE's frozen split
# keyed as the engine keys books: "wordsofmormon" never matched, so Words of Mormon fell silently into the check half
assert FIT <= set(ss.g.BOOKFILE), f"FIT names a book the engine does not key: {FIT - set(ss.g.BOOKFILE)}"
BANDS = [(1, 3), (4, 6), (7, 9), (10, 12), (13, 16), (17, 999)]
al = ss.al


def read_layout(path):
    out, cur = {}, None
    if not path.exists():
        return out
    for ln in path.read_text(encoding="utf-8").split("\n"):
        m = re.fullmatch(r"(\d+):(\d+)", ln.strip())
        if m:
            cur = (int(m.group(1)), int(m.group(2))); out[cur] = []
        elif ln.strip() and cur:
            out[cur].append(ln.strip())
    return out


def breaks(lines):
    """{alnum offset of a line start: words already on the line before it} for every break in `lines`, and the
    per-word left length is read from line_left()."""
    out, acc = set(), 0
    for ln in lines[:-1]:
        acc += len(al(ln)); out.add(acc)
    return out


def left_words(lines, off):
    """words already on the line at alnum offset off: on the line that ends at off if off is a break, else on the line
    that contains it, up to it"""
    acc = 0
    for ln in lines:
        ws = ln.split()
        n0 = acc
        wo = []
        a = acc
        for w in ws:
            wo.append(a); a += len(al(w))
        end = a
        if off == end:                      # a break right here: the whole line is already on it
            return sum(1 for w in ws if al(w))
        if n0 <= off < end:
            return sum(1 for w, o in zip(ws, wo) if o < off and al(w))
        acc = end
    return None


def band(n):
    return next(f"{a}-{b}" if b < 999 else f"{a}+" for a, b in BANDS if a <= n <= b)


def rel_first(k, by, kids, span):
    lo = span[k][0]
    while lo in by and by[lo].upos == "PUNCT" and lo < span[k][1]:
        lo += 1
    return lo


def rel_opener(k, by, kids, span):
    """the relative word: the first word, or the word after a pied-piped preposition ("of whom")"""
    lo = rel_first(k, by, kids, span)
    w = (by[lo].form or "").lower()
    if by[lo].upos == "ADP" and lo + 1 in by:
        return (by[lo + 1].form or "").lower(), True
    return w, False


def census(engine_dir, maxw):
    rows = []
    for book in ss.g.BOOKFILE:
        with contextlib.redirect_stderr(io.StringIO()):
            pub = ss.sp.published(book)
            parsed = ss.g.parse_book(book)
        ss.apply_a61(book, parsed)
        name = ss.g._published_target(book).name
        v5 = read_layout(V5_DIR / name)
        sk = read_layout(SK_DIR / name.replace("-v5.txt", ".txt"))
        en = read_layout(Path(engine_dir) / name) if engine_dir else {}
        for cv, lines in pub.items():
            sents = parsed.get(cv, [])
            ss.CURRENT_VERSE = f"{book} {cv[0]}:{cv[1]}"
            v = ss.Verse(lines, sents)             # the engine's own parse repairs, applied in place
            A = al(" ".join(lines))
            for s in sents:
                by, kids, span = ss.sp._tree(s)
                for k, t in by.items():
                    if (t.deprel or "") != "acl:relcl" or not t.head or int(t.head) not in by:
                        continue
                    g = int(t.head)
                    if g > k:
                        continue
                    wh, pied = rel_opener(k, by, kids, span)
                    if wh not in WH:
                        continue
                    lo = rel_first(k, by, kids, span)
                    gov = by[g]
                    named = ss._named(gov, by, kids, lo)
                    described = ss.clause_key(by, kids, k) in ss.DESCRIBED
                    if not (named or gov.upos == "PROPN"):
                        continue
                    shape = ss.w87b_shape(lo, by, kids, span, require_name=False)   # the engine's own site test
                    if shape is None or shape[0] != k:
                        continue
                    _k, nwords, final, single = shape
                    if id(by[lo]) not in v.off:
                        continue
                    off = v.off[id(by[lo])]
                    rel_text = " ".join(by[j].form for j in sorted(ss._w87b_subtree(k, kids)) if j in by)
                    site = ss.w87b_site(lo, by, kids, span) == k
                    row = {"verse": f"{book} {cv[0]}:{cv[1]}", "book": book, "head": gov.form, "head_upos": gov.upos,
                           "relative": rel_text, "words": nwords, "final": final, "named": named, "single": single, "site": site,
                           "described_v3": described, "pied": pied, "half": "fit" if book in FIT else "check"}
                    for tag, lay in (("v5", v5.get(cv)), ("sk", sk.get(cv)), ("engine", en.get(cv))):
                        if lay is None or al(" ".join(lay)) != A:
                            row[tag] = None
                            continue
                        row[tag] = off in breaks(lay)
                        row[tag + "_left"] = left_words(lay, off)
                    rows.append(row)
    return rows


def summarize(rows, maxw):
    pop = [r for r in rows if r["site"]]
    out = [f"W87B sites (which / who relative on a singular name, ending its clause, at most {maxw} words): "
           f"{len(pop)} sites in {len({r['verse'] for r in pop})} verses"]
    for tag in ("v5", "sk", "engine"):
        have = [r for r in pop if r.get(tag) is not None]
        out.append(f"  {tag}: compared {len(have)}, breaks {sum(r[tag] for r in have)}, joins {sum(not r[tag] for r in have)}")
    short = [r for r in rows if r["words"] <= maxw]
    nm = [r for r in short if r["named"]]
    out.append(f"  left out at <= {maxw} words, on a name: plural group name, ending its clause "
               f"{sum(1 for r in nm if r['final'] and not r['single'])}; inside its clause {sum(1 for r in nm if not r['final'])}")
    wide = [r for r in short if r["head_upos"] == "PROPN"]
    out.append(f"  wider count, any proper-noun head (a name in a prepositional / of-phrase included), at most {maxw} words: "
               f"{len(wide)}; ending its clause {sum(r['final'] for r in wide)} (of which in a prepositional / of-phrase, "
               f"which _named leaves undecided: {sum(1 for r in wide if r['final'] and not r['named'])})")
    for tag in ("v5", "sk"):
        have = [r for r in wide if r["final"] and r.get(tag) is not None]
        out.append(f"    wider, ending its clause - {tag}: breaks {sum(r[tag] for r in have)}, joins {sum(not r[tag] for r in have)}")
    # by length, every clause-final relative on a singular name
    byw = Counter(); bysk = Counter(); byv5 = Counter()
    for r in rows:
        if r["named"] and r["single"] and r["final"]:
            key = min(r["words"], 12)
            byw[key] += 1
            if r.get("sk") is not None:
                bysk[(key, r["sk"])] += 1
            if r.get("v5") is not None:
                byv5[(key, r["v5"])] += 1
    out.append("by relative length (clause-final, on a singular name): words | n | Skousen breaks | v5 breaks")
    for key in sorted(byw):
        out.append(f"  {key if key < 12 else '12+'} | {byw[key]} | {bysk[(key, True)]}/{bysk[(key, True)] + bysk[(key, False)]} "
                   f"| {byv5[(key, True)]}/{byv5[(key, True)] + byv5[(key, False)]}")
    return pop, out


def gauge(rows, pred, label):
    """FW-GAUGE's report: words-already-on-the-line band x half; Skousen's break rate and the engine's"""
    out = [f"{label}: band | fit n, Skousen, engine | check n, Skousen, engine"]
    for a, b in BANDS:
        cells = []
        for half in ("fit", "check"):
            rs = [r for r in rows if pred(r) and r["half"] == half and r.get("sk") is not None
                  and r.get("sk_left") is not None and a <= r["sk_left"] <= b]
            ne = [r for r in rs if r.get("engine") is not None]
            cells.append(f"{len(rs)}, {sum(r['sk'] for r in rs)}/{len(rs)}, {sum(r['engine'] for r in ne)}/{len(ne)}"
                         if rs else "0, -, -")
        out.append(f"  {band(a)} | " + " | ".join(cells))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--engine", default="", help="a seam_sim run's band folder (e.g. <run>/oral)")
    ap.add_argument("--private", required=True, help="private folder for per-site rows (Skousen data stays there)")
    ap.add_argument("--max", type=int, default=4)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ss.W87B_MAX = a.max
    rows = census(a.engine, a.max)
    pop, lines = summarize(rows, a.max)
    lines += gauge(rows, lambda r: r["site"], f"at most {a.max} words")
    lines += gauge(rows, lambda r: r["named"] and r["single"] and r["final"] and r["words"] > a.max, f"more than {a.max} words")
    print("\n".join(lines))
    P = Path(a.private); P.mkdir(parents=True, exist_ok=True)
    (P / "census-rows.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    (P / "census-summary.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
