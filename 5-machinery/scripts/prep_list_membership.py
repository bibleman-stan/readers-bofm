"""SEAM_PREP_LIST membership, computed per corpus (framework l.42ff, atu-method 84ea2d9; atu-nlp-wiki 767771f, seam.md fn
s95-s96) [ours]: a verb of PREP_VERBS whose motion / state sense has a clear share of BARE uses cannot require its phrase
(Quirk §10.9 (c)(i): "adverbials are optional" outside the SVA / SVOA types), so it comes off the list.

Counted over the live parse (a61 applied, the lemma repairs SEAM_LEMMA_FIX makes), each VERB token of a listed lemma:
  discounted (not counted at all): a fixed chain ("come to pass"); a place given before the verb - a relative or fronted
    place word ("from whence it came") or any prepositional phrase before it; finite coordination with a following verb
    ("came and stood"); an eventive time subject ("the night came").
  bare: no prepositional phrase, no particle or direction adverb after it.
  share = bare / counted.
Kept on whatever their count: the SVOA verbs (put, set, lay, place, cast, thrust, plant - the object's place, l.42ff) and
come / go (their particle rule, l.42ff). The threshold is calibrated, not chosen: atu-method's grounding names flee, depart,
return and arrive as off and dwell, tarry as on; the threshold is the midpoint between the highest share that must stay and
the lowest that must go, and the script refuses to write if the two overlap.

    python 5-machinery/scripts/prep_list_membership.py   (venv python, PYTHONPATH=../atu-method)
writes 5-machinery/scripts/prep-list-membership.json and prints the table."""
import sys, io, json, contextlib
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import os
os.environ.setdefault("SEAM_LEMMA_FIX", "1")
import bofm_generate as g, seam_sim as ss, seam_probe as sp
from irregular_pasts import repair_lemmas

SVOA = {"put", "set", "lay", "place", "cast", "thrust", "plant"}
RULE_KEPT = {"come", "go"}
MUST_OFF = {"flee", "depart", "return", "arrive"}
MUST_ON = {"dwell", "tarry"}
PLACE_WORDS = {"whence", "where", "whither", "thence", "hence", "wherein", "thither", "hither", "wherefrom"}
DIR_ADV = {"forth", "out", "in", "away", "up", "down", "over", "back", "thither", "hither", "thence", "hence", "home",
           "together", "about", "abroad", "aside", "off", "on", "through", "along", "around", "before", "behind"}


def classify(k, by, kids):
    """'discount' | 'bare' | 'filled' for the verb token k."""
    v = by[k]
    ck = kids.get(k, [])
    if any((by[c].lemma or "").lower() == "pass" and (by[c].deprel or "").startswith("xcomp") for c in ck) or (
            (v.lemma or "").lower() == "pass" and v.head and int(v.head) in by
            and (by[int(v.head)].lemma or "").lower() == "come" and (v.deprel or "").startswith("xcomp")):
        return "discount"                       # come to pass: a fixed chain
    if any(c < k and ((by[c].form or "").lower() in PLACE_WORDS or (by[c].deprel or "").split(":")[0] == "obl") for c in ck):
        return "discount"                       # the place is given before the verb
    if any(c > k and (by[c].deprel or "").startswith("conj") and by[c].upos == "VERB" for c in ck):
        return "discount"                       # came and stood: finite coordination
    if any((by[c].deprel or "").startswith("nsubj") and (by[c].lemma or "").lower() in ss.SLOT_TIME for c in ck):
        return "discount"                       # the night came: eventive
    if any(c > k and (by[c].deprel or "").split(":")[0] == "obl" for c in ck):
        return "filled"
    if any(c > k and ((by[c].deprel or "") == "compound:prt" or ((by[c].deprel or "").startswith("advmod")
                                                                 and (by[c].form or "").lower() in DIR_ADV)) for c in ck):
        return "filled"                         # a particle or direction adverb carries the slot
    return "bare"


def count():
    tab = {v: Counter() for v in ss.PREP_VERBS}
    for book in g.BOOKFILE:
        with contextlib.redirect_stderr(io.StringIO()):
            p = g.parse_book(book)
        ss.apply_a61(book, p)
        for sents in p.values():
            for s in sents:
                repair_lemmas(s)
                ss.repair_malformed_lemmas(s)
                by, kids, _ = sp._tree(s)
                for k, x in by.items():
                    lem = (x.lemma or "").lower()
                    if x.upos == "VERB" and lem in tab:
                        tab[lem][classify(k, by, kids)] += 1
    return tab


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    tab = count()
    share = {}
    for v, c in tab.items():
        n = c["bare"] + c["filled"]
        share[v] = (c["bare"] / n) if n else 0.0
    # calibration: the shares of the grounded verbs must separate; the threshold is their midpoint
    hi_on = max(share[v] for v in MUST_ON)
    lo_off = min(share[v] for v in MUST_OFF)
    print("verb        bare filled discount  share")
    for v in sorted(tab, key=lambda v: -share[v]):
        c = tab[v]
        tag = " SVOA kept" if v in SVOA else " rule (particle)" if v in RULE_KEPT else ""
        print(f"{v:11s} {c['bare']:4d} {c['filled']:6d} {c['discount']:8d}  {share[v]:.3f}{tag}")
    assert lo_off > hi_on, f"calibration: the grounded verbs do not separate (off from {lo_off:.3f}, on up to {hi_on:.3f})"
    thr = (lo_off + hi_on) / 2
    off = sorted(v for v in tab if v not in SVOA | RULE_KEPT and share[v] >= thr)
    assert MUST_OFF <= set(off) and not (MUST_ON & set(off)), "calibration: membership must match the grounding"
    out = {"about": "SEAM_PREP_LIST membership, computed by prep_list_membership.py (framework l.42ff, atu-method 84ea2d9) - "
                    "a listed verb whose bare share reaches the threshold comes off; SVOA verbs and come / go are kept by rule",
           "threshold": round(thr, 4), "off": off,
           "shares": {v: {"bare": tab[v]["bare"], "filled": tab[v]["filled"], "discount": tab[v]["discount"],
                          "share": round(share[v], 4)} for v in sorted(tab)}}
    (HERE / "prep-list-membership.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(f"threshold {thr:.3f} (midpoint of on <= {hi_on:.3f} and off >= {lo_off:.3f}); off the list: {off}")


if __name__ == "__main__":
    main()
