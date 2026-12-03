"""Lever-2 pilot: narrow C1 (series membership) by STRUCTURAL shapes chosen on data (atu-method on m109
round 2). No punctuation anywhere (Stan: the printer's marks have zero force).

A C1 question is a later member of a coordination Stanza makes a chain (a conj on a conj) or a head
with 2+ conj. Stanza's C1 answer is wrong when its head for that member differs from the gold head.
Shapes, all from Stanza's own parse and tags (the gold's tags are never used - the VCONJ lesson):
  mixed   - the member's word class differs from the member it hangs on
  many    - the coordination has more than 3 members
  heavy   - the member has dependents of its own beyond det / case / cc / amod / nmod:poss
  nested  - the member has a conj of its own
  verb_between - a verb or auxiliary outside both members stands between them
  verbal  - the member is a verb (a clausal coordination)
  far     - the member is more than 8 words from what it hangs on
Shapes are chosen greedily on the OT gold (the example pool) to reach ~80% of Stanza's C1 errors while
dropping the questions it gets right; recall and count are then reported on the NT test set and the
count on BoFM.

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/ppche/lever2_c1_shapes.py
"""
import sys, io, json, contextlib
from collections import defaultdict, Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

SUB = Path.home() / "Dropbox/bom-reader-private/substrate/ppche-work"
SHAPES = ("mixed", "many", "heavy", "nested", "verb_between", "verbal", "far")
LIGHT = ("det", "case", "cc", "amod", "nmod:poss", "punct", "advmod")


def questions(heads, rels, upos):
    """[(member index, its Stanza head, shape set)] for every C1 question in one sentence."""
    n = len(heads)
    kids = defaultdict(list)
    for i, h in enumerate(heads, 1):
        kids[h].append(i)
    rb = lambda k: rels[k - 1].split(":")[0]
    conjs = lambda h: [k for k in kids[h] if rb(k) == "conj"]

    def subtree(k):
        out, st = {k}, list(kids[k])
        while st:
            d = st.pop(); out.add(d); st += kids[d]
        return out

    def root_of(k):                         # the first member of a chain
        while k and rb(k) == "conj" and heads[k - 1]:
            k = heads[k - 1]
        return k
    out = []
    for i in range(1, n + 1):
        if rb(i) != "conj":
            continue
        h = heads[i - 1]
        chained = h and rb(h) == "conj"
        multi = len(conjs(h)) >= 2
        if not (chained or (multi and min(conjs(h)) != i)):
            continue
        r = root_of(i)
        members = {r} | {k for k in range(1, n + 1) if rb(k) == "conj" and root_of(k) == r}
        sh = set()
        if upos[i - 1] != upos[h - 1]:
            sh.add("mixed")
        if len(members) > 3:
            sh.add("many")
        if any(rels[k - 1] not in LIGHT and rb(k) not in ("conj",) and rels[k - 1] not in ("cc",) for k in kids[i]
               if rels[k - 1].split(":")[0] not in LIGHT):
            sh.add("heavy")
        if conjs(i):
            sh.add("nested")
        lo, hi = sorted((h, i))
        inside = subtree(h) - subtree(i) if h < i else set()
        prev_end = max((k for k in subtree(h) if k < i and k not in subtree(i)), default=h)
        if any(upos[k - 1] in ("VERB", "AUX") and k not in subtree(i) and k not in (subtree(h) - {h})
               for k in range(prev_end + 1, i)):
            sh.add("verb_between")
        if upos[i - 1] in ("VERB", "AUX"):
            sh.add("verbal")
        if abs(i - h) > 8:
            sh.add("far")
        out.append((i, h, sh))
    return out


def stanza_upos_needed():
    """The eval saved heads and labels only; Stanza's own tags are re-derived by a pretokenised tag pass."""
    return True


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    import stanza
    tagger = stanza.Pipeline("en", processors="tokenize,pos", tokenize_pretokenized=True, verbose=False,
                             download_method=None)
    parses = {}
    for ln in open(SUB / "eval/stanza-parses.jsonl", encoding="utf-8"):
        d = json.loads(ln); parses[(d["file"], d["sid"])] = d
    data = {"OT": [], "NT": []}
    for f in sorted(SUB.glob("gold/*.jsonl")):
        part = "OT" if ("authold" in f.name or "tyndold" in f.name) else "NT" if ("authnew" in f.name or "tyndnew" in f.name) else None
        if part is None:
            continue
        gs = [json.loads(l) for l in open(f, encoding="utf-8")]
        gs = [g for g in gs if (g["file"], g["units"][0]["sid"]) in parses]
        doc = tagger([[t["norm"] for t in g["tokens"]] for g in gs])
        for g, s in zip(gs, doc.sentences):
            p = parses[(g["file"], g["units"][0]["sid"])]
            if len(p["head"]) != len(g["tokens"]):
                continue
            up = [w.upos for w in s.words]
            if "Gen 13:2" and [t["form"] for t in g["tokens"]][:6] == ["And", "Abram", "was", "very", "rich", "in"]:
                continue                                    # the calibration item stays out of the pool
            for i, h, sh in questions(p["head"], p["deprel"], up):
                data[part].append((sh, h != g["tokens"][i - 1]["head"]))
    ot = data["OT"]
    tot_err = sum(e for _, e in ot)
    print(f"OT (example pool): {len(ot)} C1 questions, Stanza wrong on {tot_err} ({100 * tot_err / len(ot):.0f}%)\n")
    print("| shape | questions | Stanza wrong | error rate |\n|---|---|---|---|")
    for s in SHAPES:
        q = [e for sh, e in ot if s in sh]
        print(f"| {s} | {len(q)} | {sum(q)} | {100 * sum(q) / max(1, len(q)):.0f}% |")
    # greedy: add the shape with the best error rate among what it newly covers, until ~80% of errors
    chosen, covered = [], set()
    idx = list(range(len(ot)))
    while True:
        best = None
        for s in SHAPES:
            if s in chosen:
                continue
            new = [k for k in idx if k not in covered and s in ot[k][0]]
            if not new:
                continue
            rate = sum(ot[k][1] for k in new) / len(new)
            if best is None or rate > best[1]:
                best = (s, rate, new)
        if best is None:
            break
        chosen.append(best[0]); covered |= set(best[2])
        err_cov = sum(ot[k][1] for k in covered)
        print(f"+ {best[0]}: covers {len(covered)} questions, {err_cov} of {tot_err} errors "
              f"({100 * err_cov / tot_err:.0f}% recall), precision {100 * err_cov / len(covered):.0f}%")
        if err_cov >= 0.8 * tot_err:
            break
    keep = lambda sh: bool(sh & set(chosen))
    nt = data["NT"]
    nerr = sum(e for _, e in nt)
    sel = [e for sh, e in nt if keep(sh)]
    print(f"\nchosen shapes: {chosen}")
    print(f"NT test: {len(nt)} C1 questions ({nerr} Stanza errors) -> narrowed {len(sel)} questions, "
          f"recall of Stanza's errors {100 * sum(sel) / max(1, nerr):.0f}%, precision {100 * sum(sel) / max(1, len(sel)):.0f}%")
    import seam_sim as ss, bofm_generate as gen
    nb = nb_all = 0
    for book in gen.BOOKFILE:
        with contextlib.redirect_stderr(io.StringIO()):
            pp = gen.parse_book(book)
        ss.apply_a61(book, pp)
        for cv, sents in pp.items():
            for s in sents:
                toks = [t for t in s if str(t.id).isdigit()]
                for _i, _h, sh in questions([int(t.head) if t.head else 0 for t in toks], [t.deprel or "" for t in toks],
                                            [t.upos for t in toks]):
                    nb_all += 1; nb += keep(sh)
    print(f"BoFM: {nb_all} C1 questions -> narrowed {nb}")
    json.dump({"chosen": chosen}, open(SUB / "eval/c1-shapes.json", "w"))


if __name__ == "__main__":
    main()
