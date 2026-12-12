#!/usr/bin/env python3
"""Planted must-find / must-not checks for a built Text-Fabric version (public text and counts only).

    .venv python 5-machinery/scripts/tf_calibration.py [VERSION]       (build_tf.py runs it last)

Each case is a tiny query with an expected answer, written before the first full run (the first run's own
output defines no case). A failing case exits non-zero. On success it rewrites MANIFEST.json's `verified` field
with the case count and the dataset's checks. The `lemma` cases are the lemma table's own asserts plus counts.
"""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "parse"))
sys.stdout.reconfigure(encoding="utf-8")
import _atu_path  # noqa: E402,F401  (atu_method without a PYTHONPATH)
from tf.fabric import Fabric
import bofm_generate as B
import lemma_table as LT

REPO = Path(__file__).resolve().parent.parent.parent
_REF = re.compile(r"^\d+:\d+$")
NAME_BOOK = {"1 Nephi": "1nephi", "2 Nephi": "2nephi", "Jacob": "jacob", "Enos": "enos", "Jarom": "jarom", "Omni": "omni",
             "Words of Mormon": "words-of-mormon", "Mosiah": "mosiah", "Alma": "alma", "Helaman": "helaman",
             "3 Nephi": "3nephi", "4 Nephi": "4nephi", "Mormon": "mormon", "Ether": "ether", "Moroni": "moroni"}


def line_counts(folder, book):
    out, cur = {}, None
    p = REPO / "data" / "text-files" / folder / B._published_target(book).name
    for ln in p.read_text(encoding="utf-8").splitlines():
        s = ln.strip()
        if _REF.match(s):
            c, v = s.split(":"); cur = (int(c), int(v)); out[cur] = 0
        elif cur and s:
            out[cur] += 1
    return out


def load(version):
    api = Fabric(locations=str(REPO / "data" / "tf"), modules=version, silent="deep").load(
        "form lemma lemma_parser lemma_source lemma_fold_src upos deprel syn_source atu_seq atu_text ref book chapter verse head is_root",
        silent="deep")
    if api is False:
        raise SystemExit("calibration: dataset did not load")
    return api


def verse_words(api, bookname, c, v):
    node = api.T.nodeFromSection((bookname, c, v))
    return api.L.d(node, "word")


def run(version):
    api = load(version)
    F, L, T = api.F, api.L, api.T
    fails, n = [], 0

    def check(ok, what):
        nonlocal n
        n += 1
        if not ok:
            fails.append(what)

    # --- lemma fold. NB: the live cache already holds many corrected lemmas, so the table fires on few tokens;
    # the cases below read the dataset against independent counts, not against its own output.
    allw = list(F.otype.s("word"))
    sents = B.parse_book("omni")[(1, 22)]
    base = sum(len(s) for s in sents[:1])
    ids = {t.id: i for i, t in enumerate(sents[1])}
    ow = verse_words(api, "Omni", 1, 22)
    w44 = ow[base + ids[44]]
    check(F.form.v(w44) == "lay" and F.lemma.v(w44) == "lie",
          "Omni 1:22 token 44 'lay' must read lemma=lie (the table's single-place row)")
    lays = [x for x in allw if F.form.v(x).lower() == "lay" and F.upos.v(x) == "VERB"]
    check(any(F.lemma.v(x) == "lay" for x in lays) and any(F.lemma.v(x) == "lie" for x in lays),
          "the same word elsewhere keeps its own lemma: 'lay' VERB must show both lemma 'lay' and 'lie' across the corpus")
    unfolded = [x for x in allw if F.lemma_source.v(x) == "parser"]
    check(bool(unfolded) and all(F.lemma.v(x) == F.lemma_parser.v(x) and not F.lemma_fold_src.v(x) for x in unfolded),
          "every parser-lemma token keeps the parser lemma and carries no fold source")
    folded = [x for x in allw if F.lemma.v(x) != F.lemma_parser.v(x)]
    check(bool(folded) and all(F.lemma_fold_src.v(x) in ("table-row", "table-place", "own_lemma") for x in folded),
          "every token whose lemma differs from the parser's names its fold source")
    # independent recount from the parse + table + own_lemma (a different loop from the build's)
    from archaic_normalize import own_lemma
    n_row = n_place = n_own = 0
    for book in B.BOOKFILE:
        for (c, v), sl in B.parse_book(book).items():
            for sn, sent in enumerate(sl):
                for t in sent:
                    if not t.lemma:
                        continue
                    new = LT.PLACES.get((book, f"{c}:{v}", sn, int(t.id), t.form, t.upos))
                    if new and new != t.lemma:
                        n_place += 1
                        continue
                    new = LT.TABLE.get((t.form.lower(), t.upos, t.lemma))
                    if new and new != t.lemma:
                        n_row += 1
                        continue
                    if own_lemma(t.form, t.lemma) != t.lemma:
                        n_own += 1
    gcount = lambda s: sum(1 for x in allw if F.lemma_source.v(x) == s)
    check((gcount("table-place"), gcount("table-row"), gcount("own_lemma")) == (n_place, n_row, n_own),
          f"fold counts (place,row,own) dataset {(gcount('table-place'), gcount('table-row'), gcount('own_lemma'))} must equal the recount {(n_place, n_row, n_own)}")
    check(gcount("table-row") > 0 and gcount("own_lemma") > 0, "the planted classes must be non-empty (a zero here means a dead fold)")
    # --- atu layer equals the published edition; not the pre-seam v4-assembled one
    differ_v4, follows_v5 = 0, 0
    bad_ct = 0
    cache = {}
    for vnode in F.otype.s("verse"):
        bk = NAME_BOOK[F.book.v(vnode)]
        if bk not in cache:
            cache[bk] = (line_counts("v5-published", bk), line_counts("v4-assembled", bk))
        v5c, v4c = cache[bk]
        key = (F.chapter.v(vnode), F.verse.v(vnode))
        got_n = len(L.d(vnode, "atu"))
        if got_n != v5c.get(key):
            bad_ct += 1
        if v4c.get(key) != v5c.get(key):
            differ_v4 += 1
            if got_n == v5c.get(key):
                follows_v5 += 1
    check(bad_ct == 0, f"atu count must equal the published line count in every verse ({bad_ct} differ)")
    check(differ_v4 > 0 and follows_v5 == differ_v4,
          f"where v4-assembled and v5 differ ({differ_v4} verses) the dataset must follow v5 ({follows_v5})")

    # --- provenance
    check(all(F.syn_source.v(x) for x in allw[:1000]) and len({F.syn_source.v(x) for x in allw}) == 1,
          "one parse-version string on every token")
    mfile = REPO / "data" / "tf" / version / "MANIFEST.json"
    man = json.loads(mfile.read_text(encoding="utf-8"))
    check(all(man.get(k) for k in ("tf_version", "parse_version", "input_commit", "v5_hash")),
          "MANIFEST must carry tf_version, parse_version, input_commit, v5_hash")
    check(man.get("parse_version") == F.syn_source.v(allw[0]), "MANIFEST parse_version equals the tokens' syn_source")

    if fails:
        print(f"CALIBRATION FAILED ({len(fails)} of {n}):")
        for f in fails:
            print("  -", f)
        return 1
    man["verified"] = f"tf_calibration: {n} planted checks passed"
    mfile.write_text(json.dumps(man, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"CALIBRATION OK: {n} checks")
    return 0


if __name__ == "__main__":
    sys.exit(run(sys.argv[1] if len(sys.argv) > 1 else "1.0"))
