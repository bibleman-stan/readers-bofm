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
    """Planted must-nots and must-finds for BOFM-R-REL's number-agreement guard (parse_repair.number_clash). Each sentence is
    hand-built from (id, head, deprel, upos, lemma, form, 0, 0) with the relative mis-hung on the host as stanza did. 'verb'
    host: 'the men should serve <pron> <who> <verb>' (the relative hangs on 'serve'); 'noun' host: 'the rod of <pron> <who>
    <verb>' (it hangs on 'rod'). Lemma fields are never read by the guard (they are filled with the form)."""
    def build(pron, vform, aux=None, auxdep="aux", host="verb", vupos="VERB", subj="men", hostform="rod"):
        if host == "verb":
            rows = [(1, 2, "nsubj", "NOUN", subj, subj), (2, 0, "root", "VERB", "serve", "serve"), (7, 2, "aux", "AUX", "should", "should"),
                    (3, 2, "obj", "PRON", pron, pron)]
        else:
            rows = [(1, 0, "root", "NOUN", hostform, hostform), (3, 1, "nmod", "PRON", pron, pron)]
        rows += [(4, 5, "nsubj", "PRON", "who", "who"), (5, 1 if host == "noun" else 2, "acl:relcl" if host == "noun" else "advcl:relcl", vupos, vform, vform)]
        if aux:
            rows.append((6, 5, auxdep, "AUX", aux, aux))
        return rows

    def fires(rows):
        sent = [g.Tok.from_dict(list(r) + [0, 0]) for r in rows]
        n = pr._repair_light_relative(sent)
        by = {pr._i(t.id): t for t in sent}
        assert (n == 1) == (pr._i(by[5].head) == 3), "planted: count and head disagree"
        return n == 1
    MUST_NOT = {
        "Ether 13:2 'all men should serve him who dwell'": build("him", "dwell"),
        "2 Ne 7:10 'Who is among you that feareth'": build("you", "feareth"),
        "3 Ne 20:40 'unto them, that publisheth'": build("them", "publisheth"),
    }
    MUST_FIND = {
        "plural verb, no plural noun candidate: 'a man should serve him who dwell'": build("him", "dwell", subj="man"),
        "Alma 32:4 'a great multitude unto him, who were those' is NOT skipped on number alone (collective, no word list)":
            build("him", "those", aux="were", auxdep="cop", vupos="PRON", host="noun", hostform="multitude"),
        "-eth: 'serve him who dwelleth'": build("him", "dwelleth"),
        "-s: 'serve him who dwells'": build("him", "dwells"),
        "-est: 'serve ye who dwellest'": build("ye", "dwellest"),
        "is: 'serve him who is mighty'": build("him", "mighty", aux="is", auxdep="cop", vupos="ADJ"),
        "was: 'serve him who was sent'": build("him", "sent", aux="was", auxdep="aux:pass"),
        "hath: 'serve him who hath sinned'": build("him", "sinned", aux="hath"),
        "are: 'serve them who are mighty'": build("them", "mighty", aux="are", auxdep="cop", vupos="ADJ"),
        "were: 'serve them who were sent'": build("them", "sent", aux="were", auxdep="aux:pass"),
        "have: 'serve them who have sinned'": build("them", "sinned", aux="have"),
        "bare plural present: 'serve them who dwell'": build("them", "dwell"),
        "modal: 'serve him who would dwell'": build("him", "dwell", aux="would"),
        "past, host noun (2 Ne 24:29 'the rod of him that smote')": build("him", "smote", host="noun"),
        "past, host noun (Hel 13:21 'the rod of him who gave')": build("him", "gave", host="noun"),
        "you + plural form: 'serve you who dwell'": build("you", "dwell"),
    }
    for name, rows in MUST_NOT.items():
        assert not fires(rows), f"planted must-not failed - the repair re-hung the relative: {name}"
    for name, rows in MUST_FIND.items():
        assert fires(rows), f"planted must-find failed - the repair no longer fires: {name}"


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
    # the split of the firings that remain, by the guard's own reading (number_clash is False for every one of them), plus
    # a looser reading: a bare form after a noun host, or a past form, is "cannot tell"; a firing the guard reads as a clash
    # cannot appear here, so "disagrees" counts only what the guard cannot see (should be 0 by construction)
    agree = Counter(); disagree_rows = []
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
                    pn, vn = pr._pron_number(pron), pr._verb_number(v, old, sn)
                    if pn is None or vn is None:
                        r = "cannot tell"
                    elif (pn == "sg" and vn == "sg3") or (pn == "pl" and vn in ("pl", "bare")) \
                            or (pn == "you" and vn in ("pl", "bare", "sg2")):
                        r = "agrees"
                    else:
                        r = "disagrees"          # a mark that contradicts the pronoun yet the guard left firing (collective / generic)
                        disagree_rows.append(f"{book} {k} {pron.form} {pn} / {v.form} {vn}")
                    agree[r] += 1
    pr.REL_LOG = None
    print("BOFM-R-REL number agreement of the remaining firings (pronoun vs relative verb, surface marks only): " + "; ".join(f"{k} {n}" for k, n in agree.most_common()))
    for r in disagree_rows:
        print("  disagrees: " + r)
    print("BOFM-R-REL by shape: " + "; ".join(f"{k} {n}" for k, n in shapes.most_common()))
    if rel_list:
        for x in listing:
            print("  " + " | ".join(x))


if __name__ == "__main__":
    main()
