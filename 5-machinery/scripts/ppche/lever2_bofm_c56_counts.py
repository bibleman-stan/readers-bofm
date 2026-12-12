"""Counts for the C5/C6a Book of Mormon plan: strata (cells) and the parallel lane. COUNTS ONLY: no verse, no word, no text is printed.

    python lever2_bofm_c56_counts.py strata <out>      the cells the draw rule is applied to (parse call x form / opener x span group), per-book counts
    python lever2_bofm_c56_counts.py parallel <out>    items whose clause head AND marker lie inside a maximal shared run (>= 6 words) with an OT / NT gold
                                                       sentence, and of those, items whose aligned gold token carries a gold answer

The parallel rule is design v3 section 5: lower-cased, punctuation-stripped words; a Book of Mormon clause head is aligned to a gold clause head
only when the head token AND the marker token both lie inside one shared run of at least 6 words and the gold token at the matching offset
carries a gold answer for that class. A shared run without such an answer is `shares-text`, counted, with no gold comparison.
"""
import sys, collections
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent.parent / "parse"))
import lever2_trial as lt                      # noqa: E402
import lever2_c567 as c567                     # noqa: E402
import clause_span as cs                       # noqa: E402
import lever2_bofm_c56 as d                    # noqa: E402

RUN = 6
CLS = (("C5", "C5"), ("C6", "C6a"))


def items_of(S, key_cls):
    cls, key = key_cls
    return [q for q in c567.build_questions(S, None, "x", cls, with_gold=False) if q["class"] == key]


def strata(out):
    idx, ans = build_index()
    cnt, books = collections.Counter(), collections.Counter()
    for book, c, v, si, toks in lt.iter_bofm_sentences():
        S = d.view(toks); R = d.span_rows(S)
        for kc in CLS:
            for q in items_of(S, kc):
                key = kc[1]
                verdict = cs.clause_span_check(R, q["head"], None if key == "C5" else q["mark"][0])
                vg = "flagged" if verdict.startswith("span-flagged") else verdict
                sub = q.get("form", "") if key == "C5" else ("that" if q["rel_word"] == "that" else "wh-word")
                par = "parallel" if item_parallel(S, q, key, idx, ans)[1] else "main"
                cnt[(key, q["stanza"], sub, vg, par)] += 1
                books[(key, book)] += 1
    L = ["strata counts (live parse, no reader; counts only). (class, the parse's own call, form or opener, span group, lane: parallel = aligned gold answer) count"]
    L += [f"{k} {n}" for k, n in sorted(cnt.items())]
    L.append("books " + ", ".join(f"{a}:{b} {n}" for (a, b), n in sorted(books.items())))
    Path(out).write_text("\n".join(L) + "\n", encoding="utf-8"); print("\n".join(L))


def _words(S):
    """(word list, token id -> index in it): lower-cased, punctuation-stripped, empties dropped"""
    w, ix = [], {}
    for t in S:
        x = lt.STRIP(t["norm"]).lower()
        if x:
            ix[t["id"]] = len(w); w.append(x)
    return w, ix


def build_index():
    ot = c567.dedupe(c567.load_clause_gold(c567.is_ot)); nt = c567.dedupe(c567.load_clause_gold(c567.is_nt))
    idx = collections.defaultdict(list)            # 6-gram -> [(set name, gold sentence index, start)]
    ans = {}                                       # (set, sentence index, token index in word list) -> {class: True}
    for name, gs in (("OT", ot), ("NT", nt)):
        for gi, g in enumerate(gs):
            S = c567.gview(g); w, ix = _words(S)
            for i in range(len(w) - RUN + 1):
                idx[tuple(w[i:i + RUN])].append((name, gi, i))
            for kc in CLS:
                for q in c567.build_questions(S, g["clauses"], c567.sid_of(g), kc[0], True):
                    if q["class"] == kc[1] and q["gold"] is not None and q["head"] in ix:
                        ans[(name, gi, ix[q["head"]], kc[1])] = True
    return idx, ans


def item_parallel(S, q, key, idx, ans, w=None, ix=None, grams=None):
    """(shares-text, aligned-with-a-gold-answer) for one item"""
    if w is None:
        w, ix = _words(S)
    if grams is None:
        grams = _grams(w, idx)
    pts = [q["head"]] + ([q["mark"][0]] if key != "C5" else [])
    if not grams or any(p not in ix for p in pts):
        return False, False
    share = al = False
    for i, hits in grams.items():
        if all(i <= ix[p] < i + RUN for p in pts):
            share = True
            for name, gi, gs_ in hits:
                if ans.get((name, gi, gs_ + (ix[q["head"]] - i), key)):
                    al = True
    return share, al


def _grams(w, idx):
    grams = {}
    for i in range(len(w) - RUN + 1):
        hit = idx.get(tuple(w[i:i + RUN]))
        if hit:
            grams[i] = hit
    return grams


def parallel(out):
    idx, ans = build_index()
    shares = collections.Counter(); aligned = collections.Counter(); total = collections.Counter(); sents_sharing = 0; n_sent = 0
    for book, c, v, si, toks in lt.iter_bofm_sentences():
        n_sent += 1
        S = d.view(toks); w, ix = _words(S)
        grams = _grams(w, idx)
        if grams:
            sents_sharing += 1
        for kc in CLS:
            for q in items_of(S, kc):
                key = kc[1]
                total[key] += 1
                share, al = item_parallel(S, q, key, idx, ans, w, ix, grams)
                if share:
                    shares[key] += 1
                if al:
                    aligned[key] += 1
    L = [f"parallel lane counts (a shared run of {RUN} words or more with OT / NT gold; counts only)",
         f"sentences {n_sent}; sentences sharing at least one {RUN}-word run with gold {sents_sharing}"]
    for key in ("C5", "C6a"):
        L.append(f"{key}: items {total[key]}; head and marker inside a shared run (shares-text) {shares[key]}; of those, the aligned gold token carries a gold answer {aligned[key]}")
    Path(out).write_text("\n".join(L) + "\n", encoding="utf-8"); print("\n".join(L))


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] in ("strata", "parallel"):
        {"strata": strata, "parallel": parallel}[sys.argv[1]](sys.argv[2])
    else:
        raise SystemExit(__doc__)
