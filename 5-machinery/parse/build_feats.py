"""The parse's morphology, as a side cache: data/parses/v0-feats/<book>.json (ledger class PARSE_CACHE_DROPS_FEATURES).

The live parse (data/parses/v0-cache/) keeps id, head, deprel, upos, lemma, form, start, end per token. It dropped the
tagger's xpos and its morphological features (Tense, VerbForm, Mood ...), so no switch could tell "came" (Past, finite)
from "gone" (a participle), or find an imperative by Mood=Imp. This script tags the cache's own tokens again and keeps
what was dropped, beside the cache. It changes no behaviour: no engine code reads it, and it writes nothing but
data/parses/v0-feats/.

    python 5-machinery/parse/build_feats.py                 # tag all 15 books, calibrate, write
    python 5-machinery/parse/build_feats.py --check         # tag and calibrate; write nothing
    python 5-machinery/parse/build_feats.py --books jarom   # these books (jarom and alma are tagged for calibration anyway)
    --stats PATH   also write the run's counts (per book, the disagreement pairs, the disagreeing tokens) to PATH

How. Per book, Stanza tokenize,pos runs with tokenize_pretokenized=True over the cache's tokens, one Stanza sentence per
cache sentence, so Stanza's word ids are the cache's ids. Each form is passed through archaic_normalize.normalize first,
as the live parse's own tagging was (bofm_generate._parse_verse): the substitute is 1:1 per token, so ids and counts are
unchanged, and "saith" is tagged as "says" (finite, present) rather than as an unknown word.

Format. {"c:v": [sentence, ...]}, keyed and ordered as the cache; each sentence a list of tokens, in the cache's order:
    [id, xpos, feats, tagger_upos, disagree]
feats is Stanza's string ("Mood=Ind|Tense=Past|VerbForm=Fin") or null. disagree is true where tagger_upos is not the
upos of the LOADED live parse - the cache with its load-time repairs (parse_repair) and the audited-token overlay
(data/parses/audited-tokens.json, audit-exceptions.json) applied, as bofm_generate.parse_book loads it - and true where
the loaded parse has no token with that id and form.

HOW TO READ IT. A consumer reads xpos / feats ONLY where disagree is false: where the tagger's part of speech is the one
the live parse has. Where the two disagree, the features describe a word the engine does not see (a VERB's Tense on a
token the live parse calls a NOUN), and they are a sweep input - a list for atu-method's parse checks - never a silent
override of the live parse.

Guards (refuse, never warn). Alignment: per sentence the cache's ids must run 1..n, Stanza must return exactly the
sentences it was given, and each sentence's word count, ids and forms must match the cache's; any mismatch exits
nonzero, naming book, verse and sentence. Calibration (m23), before anything is written; any failure exits nonzero:
  must-find  Alma 56:33 - every "came" VerbForm=Fin + Tense=Past, every "gone" VerbForm=Part (located by form in the
             verse's cache sentences, not by fixed ids)
  must-find  Alma 9:25 - the sentence-initial "Repent" of "Repent ye" has Mood=Imp
  must-find  Jarom, the whole book, aligns with 0 mismatches
  must-refuse  a planted dropped token and a planted id shift (Jarom 1:1) are refused by the alignment guard
  must-refuse  a fixture in a gold-study chapter (STUDY_CHAPTERS) is refused as a fixture; those chapters are tagged like
             every other (word-level tagging is exempt), they only never serve as calibration fixtures, and the --stats
             listing counts their disagreements without listing them.
"""
import argparse
import json
import os
import sys
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "5-machinery" / "scripts"))
sys.path.insert(0, str(REPO / "5-machinery"))

CACHE = REPO / "data" / "parses" / "v0-cache"
OUT = REPO / "data" / "parses" / "v0-feats"

# the chapters of Stan's gold study as of 2026-12-17 (1 Ne 1-8, Ether 1, Mosiah 2-5, Omni 1): tagged like every chapter,
# never a calibration fixture, never listed in --stats (counted only)
STUDY_CHAPTERS = {"1nephi": set(range(1, 9)), "ether": {1}, "mosiah": {2, 3, 4, 5}, "omni": {1}}


class AlignmentError(Exception):
    pass


def in_study(book, chap):
    return chap in STUDY_CHAPTERS.get(book, ())


def fixture(book, verse):
    """a calibration fixture's address; refuses a gold-study chapter"""
    chap = int(verse.split(":")[0])
    if in_study(book, chap):
        raise ValueError(f"calibration fixture {book} {verse} is in a gold-study chapter; pick another verse")
    return book, verse


def books():
    import bofm_generate as g
    order = list(g.BOOKFILE)
    on_disk = sorted(p.stem for p in CACHE.glob("*.json"))
    if sorted(order) != on_disk:
        raise SystemExit(f"book list differs: bofm_generate.BOOKFILE {sorted(order)} vs v0-cache {on_disk}")
    return order


def read_cache(book):
    return json.loads((CACHE / f"{book}.json").read_text(encoding="utf-8"))


def loaded_view(book, raw):
    """{"c:v": [[Tok, ...], ...]}: the live parse as the engine loads it - bofm_generate.parse_book's steps on the cache
    (Tok.from_dict, _apply_parse_repairs, _apply_audited with the audit exceptions). parse_book's other two steps are left
    out: its Skousen word check re-parses nothing on the tracked cache (it refuses instead), and _stamp_register sets
    each token's register, not its upos. seam_sim's apply_a61 sets head / deprel only."""
    import bofm_generate as g
    if os.environ.get("BOFM_AUDITED", "1") == "0" or os.environ.get("BOFM_V0_CACHE_DIR"):
        raise SystemExit("BOFM_AUDITED=0 / BOFM_V0_CACHE_DIR set: that is not the live parse; unset them")
    out = {tuple(int(x) for x in k.split(":")): [[g.Tok.from_dict(d) for d in s] for s in sents]
           for k, sents in raw.items()}
    before = len(g.AUDITED_MISMATCH)
    g._apply_parse_repairs(out)
    g._apply_audited(book, out)
    mism = len(g.AUDITED_MISMATCH) - before
    return {f"{c}:{v}": sents for (c, v), sents in out.items()}, mism


_NLP = None


def pipeline():
    global _NLP
    if _NLP is None:
        import stanza
        import torch
        torch.set_num_threads(int(os.environ.get("FEATS_THREADS", "3")))
        _NLP = stanza.Pipeline("en", processors="tokenize,pos", tokenize_pretokenized=True, verbose=False,
                               download_method=None)
    return _NLP


def check_sentence(book, verse, si, cache_sent, words, fed):
    """the alignment guard for one sentence: Stanza's words are the cache's tokens, id for id"""
    where = f"{book} {verse} sentence {si}"
    if len(words) != len(cache_sent):
        raise AlignmentError(f"{where}: {len(words)} tagged words for {len(cache_sent)} cache tokens")
    for w, t, f in zip(words, cache_sent, fed):
        if int(w.id) != int(t[0]):
            raise AlignmentError(f"{where}: tagged id {w.id} ({w.text!r}) where the cache has id {t[0]} ({t[5]!r})")
        if w.text != f:
            raise AlignmentError(f"{where} id {t[0]}: tagged {w.text!r} where the cache's {t[5]!r} was fed as {f!r}")


def tag(book, raw, fed_override=None):
    """{"c:v": [[(id, xpos, feats, upos), ...], ...]} for the cache `raw`; the alignment guard runs on every sentence.
    fed_override: {(verse, si): forms} - the calibration's planted input (never used by a real run)."""
    from archaic_normalize import normalize
    items, batch = [], []
    for k, sents in raw.items():
        for si, s in enumerate(sents):
            if not s:
                raise AlignmentError(f"{book} {k} sentence {si}: empty sentence in the cache")
            if [t[0] for t in s] != list(range(1, len(s) + 1)):
                raise AlignmentError(f"{book} {k} sentence {si}: cache ids are not 1..{len(s)}: {[t[0] for t in s]}")
            fed = [normalize(t[5]) for t in s]
            if fed_override and (k, si) in fed_override:
                fed = fed_override[(k, si)]
            items.append((k, si, s, fed))
            batch.append(fed)
    doc = pipeline()(batch)
    if len(doc.sentences) != len(batch):
        # name the first sentence where Stanza's output stops matching
        for (k, si, s, fed), sd in zip(items, doc.sentences):
            if len(sd.words) != len(fed):
                raise AlignmentError(f"{book} {k} sentence {si}: Stanza re-split the input "
                                     f"({len(doc.sentences)} sentences out for {len(batch)} in)")
        raise AlignmentError(f"{book}: Stanza returned {len(doc.sentences)} sentences for {len(batch)}")
    out = {}
    for (k, si, s, fed), sd in zip(items, doc.sentences):
        check_sentence(book, k, si, s, sd.words, fed)
        out.setdefault(k, []).append([(int(w.id), w.xpos, w.feats, w.upos) for w in sd.words])
    return out


def feats_of(f):
    return dict(x.split("=", 1) for x in f.split("|")) if f else {}


def compare(book, raw, tagged, loaded):
    """the output rows, and the book's counts"""
    rows, pairs, raw_pairs, listed = {}, Counter(), Counter(), []
    n = dis = dis_study = unmatched = raw_dis = 0
    for k, sents in raw.items():
        chap = int(k.split(":")[0])
        lsents = loaded.get(k, [])
        rows[k] = []
        for si, (s, ts) in enumerate(zip(sents, tagged[k])):
            by_id = {int(t.id): t for t in lsents[si]} if si < len(lsents) else {}
            out_s = []
            for t, (i, xpos, feats, tupos) in zip(s, ts):
                n += 1
                lt = by_id.get(i)
                if lt is None or lt.form != t[5]:
                    unmatched += 1
                    live = None
                else:
                    live = lt.upos
                d = tupos != live
                if tupos != t[3]:
                    raw_dis += 1
                    raw_pairs[(t[3], tupos)] += 1
                if d:
                    dis += 1
                    pairs[(live, tupos)] += 1
                    if in_study(book, chap):
                        dis_study += 1
                    else:
                        listed.append([book, k, si, i, t[5], live, tupos, xpos, feats])
                out_s.append([i, xpos, feats, tupos, d])
            rows[k].append(out_s)
    stats = {"tokens": n, "disagree": dis, "disagree_study_chapters": dis_study, "unmatched": unmatched,
             "disagree_vs_raw_cache": raw_dis}
    return rows, stats, pairs, raw_pairs, listed


def tok_in(tagged_verse, raw_verse, form):
    """every (sentence, id, xpos, feats) of `form` in the verse, found by reading its cache sentences"""
    hits = []
    for si, s in enumerate(raw_verse):
        for t, (i, xpos, feats, upos) in zip(s, tagged_verse[si]):
            if t[5] == form:
                hits.append((si, i, upos, xpos, feats))
    return hits


def calibrate(raw_all, tagged_all):
    fails = []
    # fixtures are never in a gold-study chapter - and the refusal itself must refuse
    try:
        fixture("mosiah", "3:1")
        fails.append("must-refuse: a gold-study fixture (mosiah 3:1) was accepted")
    except ValueError as e:
        print(f"calibration must-refuse ok: {e}")
    b, v = fixture("alma", "56:33")
    came = tok_in(tagged_all[b][v], raw_all[b][v], "came")
    gone = tok_in(tagged_all[b][v], raw_all[b][v], "gone")
    if not came or not gone:
        fails.append(f"must-find {b} {v}: 'came' / 'gone' not found in the cache sentences")
    for si, i, upos, xpos, f in came:
        fd = feats_of(f)
        ok = fd.get("VerbForm") == "Fin" and fd.get("Tense") == "Past"
        print(f"calibration must-find {b} {v} s{si} id {i} 'came': upos {upos} xpos {xpos} feats {f} -> "
              f"{'ok' if ok else 'FAIL'} (want VerbForm=Fin, Tense=Past)")
        if not ok:
            fails.append(f"{b} {v} s{si} id {i} came: {f}")
    for si, i, upos, xpos, f in gone:
        ok = feats_of(f).get("VerbForm") == "Part"
        print(f"calibration must-find {b} {v} s{si} id {i} 'gone': upos {upos} xpos {xpos} feats {f} -> "
              f"{'ok' if ok else 'FAIL'} (want VerbForm=Part)")
        if not ok:
            fails.append(f"{b} {v} s{si} id {i} gone: {f}")
    b, v = fixture("alma", "9:25")
    rep = [h for h in tok_in(tagged_all[b][v], raw_all[b][v], "Repent") if h[1] == 1]
    if not rep:
        fails.append(f"must-find {b} {v}: no sentence-initial 'Repent' in the cache sentences")
    for si, i, upos, xpos, f in rep:
        ok = feats_of(f).get("Mood") == "Imp"
        print(f"calibration must-find {b} {v} s{si} id {i} 'Repent': upos {upos} xpos {xpos} feats {f} -> "
              f"{'ok' if ok else 'FAIL'} (want Mood=Imp)")
        if not ok:
            fails.append(f"{b} {v} s{si} id {i} Repent: {f}")
    # the whole of Jarom aligned (the guard ran on every sentence when it was tagged; a mismatch would have refused)
    b, v = fixture("jarom", "1:1")
    nj = sum(len(s) for x in raw_all[b].values() for s in x)
    nt = sum(len(s) for x in tagged_all[b].values() for s in x)
    ns = sum(len(x) for x in raw_all[b].values())
    if nj != nt or list(raw_all[b]) != list(tagged_all[b]):
        fails.append(f"must-find jarom: {nt} tagged tokens for {nj}")
    else:
        print(f"calibration must-find jarom (whole book): {ns} sentences, {nj} tokens, 0 mismatches")
    # knock-outs through the real tagging path: a dropped token, an id shift
    one = {v: raw_all[b][v]}
    from archaic_normalize import normalize
    fed = [normalize(t[5]) for t in one[v][0]]
    try:
        tag(b, one, fed_override={(v, 0): fed[:5] + fed[6:]})
        fails.append("knock-out: a dropped token was accepted")
    except AlignmentError as e:
        print(f"calibration knock-out (dropped token) refused: {e}")
    shifted = {v: [[[t[0] + 1] + t[1:] for t in one[v][0]]] + one[v][1:]}
    try:
        tag(b, shifted)
        fails.append("knock-out: an id shift was accepted")
    except AlignmentError as e:
        print(f"calibration knock-out (id shift) refused: {e}")
    if fails:
        raise SystemExit("calibration FAILED - nothing written:\n  " + "\n  ".join(fails))
    print("calibration passed")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--books", nargs="*")
    ap.add_argument("--check", action="store_true", help="tag and calibrate; write nothing")
    ap.add_argument("--stats", help="write the run's counts and the disagreeing tokens (outside gold-study chapters) here")
    a = ap.parse_args()
    allb = books()
    want = a.books or allb
    bad = [x for x in want if x not in allb]
    if bad:
        raise SystemExit(f"unknown book(s) {bad}; books: {allb}")
    run = [x for x in allb if x in set(want) | {"jarom", "alma"}]
    raw_all, tagged_all, results = {}, {}, {}
    pairs_all, raw_pairs_all, listed_all = Counter(), Counter(), []
    for book in run:
        t0 = time.time()
        raw = read_cache(book)
        try:
            tagged = tag(book, raw)
        except AlignmentError as e:
            raise SystemExit(f"ALIGNMENT REFUSED: {e}")
        loaded, mism = loaded_view(book, raw)
        rows, st, pairs, raw_pairs, listed = compare(book, raw, tagged, loaded)
        st["audited_mismatch"] = mism
        raw_all[book], tagged_all[book], results[book] = raw, tagged, (rows, st)
        if book in want:
            pairs_all += pairs
            raw_pairs_all += raw_pairs
            listed_all += listed
        print(f"{book}: {st['tokens']} tokens, {st['disagree']} disagree with the loaded parse "
              f"({st['disagree_study_chapters']} in gold-study chapters), {st['unmatched']} unmatched, "
              f"{st['disagree_vs_raw_cache']} differ from the raw cache upos, {mism} audit mismatches; "
              f"{time.time() - t0:.0f}s", flush=True)
    calibrate(raw_all, tagged_all)
    tot = sum(results[b][1]["tokens"] for b in want)
    dis = sum(results[b][1]["disagree"] for b in want)
    print(f"TOTAL {len(want)} books: {tot} tokens, {dis} tagger-vs-live UPOS disagreements")
    for (lu, tu), c in pairs_all.most_common(15):
        print(f"  {lu} -> {tu}: {c}")
    if not a.check:
        OUT.mkdir(parents=True, exist_ok=True)
        for b in want:
            (OUT / f"{b}.json").write_text(json.dumps(results[b][0], separators=(",", ":")), encoding="utf-8")
        print(f"wrote {len(want)} files to {OUT.relative_to(REPO).as_posix()}/")
    if a.stats:
        Path(a.stats).write_text(json.dumps({
            "books": {b: results[b][1] for b in want},
            "pairs": [[lu, tu, c] for (lu, tu), c in pairs_all.most_common()],
            "pairs_vs_raw_cache": [[lu, tu, c] for (lu, tu), c in raw_pairs_all.most_common()],
            "listed": listed_all,
            "listed_columns": ["book", "verse", "sentence", "id", "form", "live_upos", "tagger_upos", "xpos", "feats"],
        }, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
