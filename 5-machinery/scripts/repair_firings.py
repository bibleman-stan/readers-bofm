"""How often each load-time repair (parse_repair.repair) fires on a parse, and the shape of every BOFM-R-REL firing
(atu-method's ruling on the fold, 2026-12-05: report each repair's total firings; BOFM-R-REL's on the "quantifier / noun +
among / of / in / with / unto + pronoun + relative" shape, before and after the fix).

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/repair_firings.py [--rel-list]

Reads data/parses/v0-cache (or BOFM_V0_CACHE_DIR) RAW - the cache before any repair - and runs parse_repair.repair on it
book by book, as parse_book does. A Skousen-restored verse (re-parsed live) is skipped: the cache does not reach it.

BOFM-R-REL shapes: "pp-partitive" = the pronoun is the object of a preposition (a case child among / of / in / with / unto)
and the head the relative leaves is a nominal (NOUN / PROPN / NUM / DET / ADJ / PRON) before the pronoun - the shape the
audit reversed in 24 of 24; "other" = everything else (the "them that" = "those who" shape the repair was written for).

Calibration (m23): the counts must equal repair()'s own return on the same sentences; the logged shape of 1 Ne 21:26
("feed them that oppress thee", the repair's own docstring case) must not be pp-partitive (when it fires at all).
"""
import io, os, sys, json, contextlib
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bofm_generate as g
import parse_repair as pr

PREPS = {"among", "of", "in", "with", "unto"}
NOMINAL = {"NOUN", "PROPN", "NUM", "DET", "ADJ", "PRON"}


def rel_shape(sent, pron, v, old_head):
    """pp-cross: the pronoun's phrase is not the nominal head's own dependent (it belongs to another word, e.g. a verb's
    'unto you'); pp-partitive: it is the head's own among / in phrase, or an of-phrase on a quantifier head (pr.partitive_head);
    pp-genitive: an of-phrase on a plain noun ('the glory of him who created') - the pronoun heads, the repair's own case;
    other: no such phrase."""
    case = [t for t in sent if pr._i(t.head) == pr._i(pron.id) and t.deprel == "case" and (t.form or "").lower() in PREPS]
    if not case or old_head is None or old_head.upos not in NOMINAL or pr._i(old_head.id) > pr._i(pron.id):
        return "other"
    if pr._i(pron.head) != pr._i(old_head.id):
        return "pp-cross"
    p = (case[0].form or "").lower()
    if p in ("among", "in") or (p == "of" and pr.partitive_head(old_head, sent)):
        return "pp-partitive"
    return "pp-genitive" if p == "of" else "pp-other"


def changes(repair_name):
    """Every token the named repair moves (replayed in parse_repair.repair's order, as fold_overlay_to_v0.REPAIR_ORDER):
    [(verse, sent, id, word, value before the repair, value after)] - 'value' = deprel>head-word#id."""
    import fold_overlay_to_v0 as fo
    out = []
    for book in g.BOOKFILE:
        raw = json.loads((g.CACHE_DIR / f"{book}.json").read_text(encoding="utf-8"))
        skip = set(g._skousen_affected_verses(book))
        for k, sents in raw.items():
            if tuple(int(x) for x in k.split(":")) in skip:
                continue
            for sn, s in enumerate(sents):
                sent = [g.Tok.from_dict(d) for d in s]
                by = {pr._i(t.id): t for t in sent}
                for name, fn in fo.REPAIR_ORDER:
                    before = {i: (t.head, t.deprel, t.upos) for i, t in by.items()}
                    getattr(pr, fn)(sent)
                    if name != repair_name:
                        continue
                    for i, t in by.items():
                        if (t.head, t.deprel, t.upos) != before[i]:
                            hb, rb, _ = before[i]
                            val = lambda h, r: f"{r}>{by[pr._i(h)].form if pr._i(h) in by else 'ROOT'}#{h}"
                            out.append((f"{book} {k}", sn, i, t.form, val(hb, rb), val(t.head, t.deprel)))
    return out


def planted():
    """Planted must-find / must-not for BOFM-R-REL's number-agreement guard (Ether 13:2). Each sentence is hand-built from
    (id, head, deprel, upos, lemma, form); the relative is mis-hung on the clause verb 'serve' as stanza did at Ether 13:2."""
    def run(rows):
        sent = [g.Tok.from_dict(list(r) + [0, 0]) for r in rows]
        n = pr._repair_light_relative(sent)
        return n, {pr._i(t.id): t for t in sent}
    def sv(pron, pron_lemma, verb, lemma, aux=False):
        rows = [(1, 2, "nsubj", "NOUN", "man", "men"), (2, 0, "root", "VERB", "serve", "serve"),
                (3, 2, "obj", "PRON", pron_lemma, pron), (4, 5, "nsubj", "PRON", "who", "who"),
                (5, 2, "advcl:relcl", "VERB", lemma, verb)]
        if aux:
            rows.append((6, 5, "aux", "AUX", "would", "would"))
        return rows
    # must-not: Ether 13:2's shape - plural noun subject, singular 'him', bare present relative verb
    n, t = run(sv("him", "he", "dwell", "dwell"))
    assert n == 0 and t[5].head == 2, "planted must-not failed: 'men serve him who dwell' was re-hung onto 'him'"
    # must-find: the same words with the verb marked singular (-eth): 'him who dwelleth' is the light-pronoun relative
    n, t = run(sv("him", "he", "dwelleth", "dwell"))
    assert n == 1 and t[5].head == 3, "planted must-find failed: 'serve him who dwelleth' not re-hung onto 'him'"
    # must-find: a plural pronoun with the bare present verb ('serve them who dwell') agrees with 'them'
    n, t = run(sv("them", "they", "dwell", "dwell"))
    assert n == 1 and t[5].head == 3, "planted must-find failed: 'serve them who dwell' not re-hung onto 'them'"
    # must-find: a singular pronoun, bare form but a modal with it ('him who would dwell'): not an agreement mismatch
    n, t = run(sv("him", "he", "dwell", "dwell", aux=True))
    assert n == 1 and t[5].head == 3, "planted must-find failed: 'serve him who would dwell' not re-hung onto 'him'"


def main():
    planted()
    if "--changes" in sys.argv:
        rows = changes(sys.argv[sys.argv.index("--changes") + 1])
        print(json.dumps(rows, ensure_ascii=False))
        return
    rel_list = "--rel-list" in sys.argv
    counts, own, shapes, listing = Counter(), Counter(), Counter(), []
    for book in g.BOOKFILE:
        raw = json.loads((g.CACHE_DIR / f"{book}.json").read_text(encoding="utf-8"))
        skip = set(g._skousen_affected_verses(book))
        for k, sents in raw.items():
            cv = tuple(int(x) for x in k.split(":"))
            if cv in skip:
                continue
            parsed = {cv: [[g.Tok.from_dict(d) for d in s] for s in sents]}
            pr.REL_LOG = []
            c = pr.repair(parsed)
            for name, n in c.items():
                own[name] += n
            counts["BOFM-R-REL logged"] += len(pr.REL_LOG)
            for sent, pron, v, old in pr.REL_LOG:
                sh = rel_shape(sent, pron, v, old)
                shapes[sh] += 1
                byx = {pr._i(t.id): t for t in sent}
                ph = byx.get(pr._i(pron.head))
                lo, hi = (pr._i(old.id) if old is not None else pr._i(pron.id)), pr._i(v.id)
                ctx = " ".join(byx[i].form for i in sorted(byx) if min(lo, hi) <= i <= max(lo, hi))
                listing.append((f"{book} {k}", sh, f"{old.form if old is not None else 'ROOT'}({old.upos if old is not None else ''})",
                                f"{pron.form} {pron.deprel}>{ph.form if ph is not None else 'ROOT'}({ph.upos if ph is not None else ''})",
                                v.form, ctx[:110]))
    pr.REL_LOG = None
    if counts["BOFM-R-REL logged"] != own["BOFM-R-REL"]:
        print(f"CALIBRATION FAILED - logged {counts['BOFM-R-REL logged']} BOFM-R-REL firings, repair() counted {own['BOFM-R-REL']}")
        sys.exit(2)
    bad = [x for x in listing if x[0] == "1nephi 21:26" and x[1] == "pp-partitive"]
    if bad:
        print(f"CALIBRATION FAILED - 1 Ne 21:26 typed pp-partitive {bad}"); sys.exit(2)
    # the partitive guard (atu-method's ruling, 2026-12-05): must-find Alma 5:29 'one among you who is not stripped' is no
    # longer re-hung onto 'you'; must-not Mosiah 4:12 'the glory of him that created' (him that = the one who) still is
    if os.environ.get("BOFM_V0_CACHE_DIR") is None:
        fired = {x[0] for x in listing}
        if "alma 5:29" in fired:
            print("CALIBRATION FAILED - BOFM-R-REL still re-hangs Alma 5:29's partitive relative onto 'you'"); sys.exit(2)
        if "mosiah 4:12" not in fired:
            print("CALIBRATION FAILED - BOFM-R-REL no longer re-hangs Mosiah 4:12 'of him that created'"); sys.exit(2)
        if "ether 13:2" in fired:
            print("CALIBRATION FAILED - BOFM-R-REL re-hangs Ether 13:2's 'all men ... serve him who dwell' onto 'him'"); sys.exit(2)
        # the partitive must-not (atu-method 2026-12-05): 3 Ne 19:36 'none of them that have seen' - 'none' heads
        if "3nephi 19:36" in fired:
            print("CALIBRATION FAILED - BOFM-R-REL re-hangs 3 Ne 19:36's partitive 'none of them that have seen'"); sys.exit(2)
    print("cache:", g.CACHE_DIR)
    print("firings by repair: " + "; ".join(f"{k} {n}" for k, n in sorted(own.items(), key=lambda x: -x[1])))
    agree = Counter(); disagree_rows = []
    SG_AUX, PL_AUX = {"is", "was", "hath", "doth", "has", "does"}, {"are", "were", "have"}
    for book in g.BOOKFILE:
        raw = json.loads((g.CACHE_DIR / f"{book}.json").read_text(encoding="utf-8"))
        skip = set(g._skousen_affected_verses(book))
        for k, sents in raw.items():
            if tuple(int(x) for x in k.split(":")) in skip:
                continue
            for s_ in sents:
                sent = [g.Tok.from_dict(d) for d in s_]
                pr.REL_LOG = []
                pr._repair_light_relative(sent)
                for sn, pron, v, old in pr.REL_LOG:
                    pn = "sg" if pron.form.lower() in ("he", "him", "one") else "pl"
                    f = v.form.lower()
                    auxs = [t.form.lower() for t in sn if pr._i(t.head) == pr._i(v.id) and t.deprel.startswith(("aux", "cop"))]
                    cop = [a for a in auxs if a in SG_AUX | PL_AUX]
                    if cop:
                        vn = "sg" if cop[0] in SG_AUX else "pl"
                    elif auxs:
                        vn = "?"
                    elif f.endswith(("eth", "s")) and not f.endswith("ss"):
                        vn = "sg"
                    elif f.endswith(("ed", "est", "th", "'d")):
                        vn = "?"
                    else:
                        vn = "pl"
                    r = "cannot tell" if vn == "?" else ("agrees" if vn == pn else "disagrees")
                    agree[r] += 1
                    if r == "disagrees":
                        disagree_rows.append(f"{book} {k} {pron.form} {pn} / {v.form} {vn}")
    pr.REL_LOG = None
    print("BOFM-R-REL number agreement (pronoun vs relative verb; no lemma): " + "; ".join(f"{k} {n}" for k, n in agree.most_common()))
    for r in disagree_rows:
        print("  disagrees: " + r)
    print("BOFM-R-REL by shape: " + "; ".join(f"{k} {n}" for k, n in shapes.most_common()))
    if rel_list:
        for x in listing:
            print("  " + " | ".join(x))


if __name__ == "__main__":
    main()
