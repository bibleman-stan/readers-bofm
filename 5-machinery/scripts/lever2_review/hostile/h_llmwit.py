"""Witness 2, built fresh: align llm-direct to the live parse word by word (book-level difflib on
lower-cased forms), then ask for each present June edit whether llm-direct gives the edit's head+label,
the pre-June head+label, or neither."""
import json, difflib
from collections import Counter, defaultdict
from h_common import *
from h_llm import read_conllu

edits = json.load(open(HERE / "h_edits_cls.json"))
pres = [e for e in edits if e.get("cls") and e["fate"] == "present"]


def align(a, b):
    """a, b: lists of strings. Return dict index_in_a -> index_in_b for exactly matching runs."""
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    m = {}
    for i, j, n in sm.get_matching_blocks():
        for k in range(n):
            m[i + k] = j + k
    return m


# aligner self-tests
assert align(list("abcd"), list("abcd")) == {0: 0, 1: 1, 2: 2, 3: 3}
assert align(list("abcd"), list("abXcd")) == {0: 0, 1: 1, 2: 3, 3: 4}      # insertion resynced
assert 2 not in align(list("abcde"), list("abXde"))                         # substitution left out


def cvkey(cv):
    c, v = cv.split(":"); return int(c), int(v)


def verdict(got, new, old):
    if got is None:
        return "unaligned"
    if got == new:
        return "edit"
    if got == old:
        return "base"
    if got[0] in (new[0], old[0]) or got[1] in (new[1], old[1]):
        return "partial"
    return "neither"


assert verdict(("5", "conj"), ("5", "conj"), ("3", "advcl")) == "edit"
assert verdict(("3", "advcl"), ("5", "conj"), ("3", "advcl")) == "base"
assert verdict(("9", "obj"), ("5", "conj"), ("3", "advcl")) == "neither"
assert verdict(("5", "obj"), ("5", "conj"), ("3", "advcl")) == "partial"

tot_live = tot_al = 0
res = defaultdict(Counter)
PER = {}
for book in BOOKS:
    W, Bz = book_at("WORK", book), book_at(BASE, book)
    live, keyidx = [], {}
    for cv in sorted(W, key=cvkey):
        for t in flatten(W[cv]):
            keyidx[(cv, t["pos"])] = len(live)
            live.append((cv, t))
    llm = []  # (si, id, head, rel, form)
    for si, (meta, rows) in enumerate(read_conllu((REPO / "data/parses/llm-direct" / f"{book}.conllu").read_text(encoding="utf-8"))):
        ids = {}
        for r in rows:
            if not r[0].isdigit():
                continue
            ids[int(r[0])] = len(llm)
            llm.append([si, int(r[0]), r[6], r[7], r[1]])
        for x in llm[len(llm) - len(ids):]:
            h = int(x[2]) if x[2].lstrip("-").isdigit() else None
            x[2] = "ROOT" if h == 0 else ids.get(h, "BAD")
    m = align([t["form"].lower() for _, t in live], [x[4].lower() for x in llm])
    tot_live += len(live); tot_al += len(m)

    def llm_val(i):
        j = m.get(i)
        if j is None:
            return None
        x = llm[j]
        if x[2] == "ROOT":
            return ("ROOT", x[3])
        if x[2] == "BAD":
            return ("BAD", x[3])
        # head expressed as live index via reverse map
        inv = REV.get(x[2])
        return (str(inv) if inv is not None else "UNALIGNED-HEAD", x[3])
    REV = {j: i for i, j in m.items()}
    for e in pres:
        if e["book"] != book:
            continue
        i = keyidx[(e["cv"], e["pos"])]
        def tolive(hv):
            return hv if hv in ("ROOT", "BAD", "DUP") else str(keyidx[(e["cv"], int(hv))])
        new = (tolive(e["new"][0]), e["new"][1]); old = (tolive(e["old"][0]), e["old"][1])
        # old must be the pre-June value for a 'base' verdict: use the BASE parse value
        fb = flatten(Bz[e["cv"]])[e["pos"]]
        oldb = (tolive(str(fb["hp"])), fb["rel"])
        vd = verdict(llm_val(i), new, oldb); res[e["cls"]][vd] += 1
        PER[f'{e["book"]}|{e["cv"]}|{e["pos"]}'] = [vd, llm_val(i)]
print(f"aligned {tot_al} of {tot_live} live words ({100 * tot_al / tot_live:.1f}%)")
ALL = Counter()
print(f"{'class':14}{'n':>5}{'edit':>12}{'base':>12}{'neither':>12}{'partial':>9}{'unal':>6}")
for c in sorted(res):
    r = res[c]; n = sum(r.values()); ALL.update(r)
    print(f"{c:14}{n:5}{r['edit']:6}{100 * r['edit'] / n:5.0f}%{r['base']:6}{100 * r['base'] / n:5.0f}%{r['neither']:6}{100 * r['neither'] / n:5.0f}%{r['partial']:9}{r['unaligned']:6}")
n = sum(ALL.values())
print(f"{'ALL':14}{n:5}{ALL['edit']:6}{100 * ALL['edit'] / n:5.0f}%{ALL['base']:6}{100 * ALL['base'] / n:5.0f}%{ALL['neither']:6}{100 * ALL['neither'] / n:5.0f}%{ALL['partial']:9}{ALL['unaligned']:6}")

json.dump(PER, open(HERE / "h_llm_per_edit.json", "w"))
