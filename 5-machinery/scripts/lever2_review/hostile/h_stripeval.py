"""Evaluate the stripped reparse (A, B) and the control (O = original text) against every present edit.
Strict verdict: head AND label. Lenient (reviewer's rule, evaluate.py:115-116): a label-only edit counts as
supported when the label matches, whatever the head."""
import json, sys
from collections import Counter, defaultdict
from h_common import *

edits = json.load(open(HERE / "h_edits_cls.json"))
pres = [e for e in edits if e["fate"] == "present" and e.get("cls")]
MERGE = {"869:CSA": "CSA", "869:LDA": "LDA", "869:BDD": "BDD", "869:LDA+CSA": "CSA", "both": "LDA/BDD-both"}
SK = {("ether", "1:43"), ("alma", "37:41"), ("alma", "39:11"), ("mosiah", "26:36")}
P = {v: json.loads((HERE / f"h_strip_{v}.json").read_text(encoding="utf-8")) for v in ("A", "B", "O")}
LLM = json.loads((HERE / "h_llm_per_edit.json").read_text(encoding="utf-8"))


def by_start(sents):
    out = {}
    for s in sents:
        ids = {t[0]: t for t in s}
        for t in s:
            h = "ROOT" if t[1] == 0 else (ids[t[1]][6] if t[1] in ids else "BAD")
            out[t[6]] = (h, t[2])
    return out


def val_live(fl, hp):
    return hp if hp in ("ROOT", "BAD", "DUP") else fl[int(hp)]["s"]


def verdict(got, new, old, lenient):
    if got is None:
        return "unaligned"
    if got == new:
        return "edit"
    if got == old:
        return "base"
    if lenient and new[0] == old[0] and got[1] == new[1]:
        return "edit"
    if got[1] == new[1]:
        return "label=edit,head-other"
    if got[0] == new[0]:
        return "head=edit,label-other"
    if got[0] == old[0] or got[1] == old[1]:
        return "partial-base"
    return "neither"


assert verdict((5, "conj"), (5, "conj"), (3, "advcl"), False) == "edit"
assert verdict((3, "advcl"), (5, "conj"), (3, "advcl"), False) == "base"
assert verdict((9, "obj"), (5, "conj"), (3, "advcl"), False) == "neither"
assert verdict((9, "advcl"), (5, "advcl"), (5, "parataxis"), True) == "edit"
assert verdict((9, "advcl"), (5, "advcl"), (5, "parataxis"), False) == "label=edit,head-other"

rows = []
for e in pres:
    if (e["book"], e["cv"]) in SK:
        continue
    key = f"{e['book']} {e['cv']}"
    fw = flatten(book_at("WORK", e["book"])[e["cv"]]); fb = flatten(book_at(BASE, e["book"])[e["cv"]])
    t = fw[e["pos"]]
    new = (val_live(fw, e["new"][0]), e["new"][1])
    old = (val_live(fb, fb[e["pos"]]["hp"]), fb[e["pos"]]["rel"])
    r = dict(cls=MERGE.get(e["cls"], e["cls"]), old=old, new=new, e=e)
    for v in ("A", "B", "O"):
        got = by_start(P[v][key]).get(t["s"])
        r[v] = got
        r[v + "s"] = verdict(got, new, old, False)
        r[v + "l"] = verdict(got, new, old, True)
    r["L"] = LLM.get(f"{e['book']}|{e['cv']}|{e['pos']}", ["missing"])[0]
    rows.append(r)

# Control: the original text must reproduce the pre-June value
ctl = Counter(r["Os"] for r in rows)
print("CONTROL (original text reparsed) vs pre-June value:", dict(ctl), f"base-agreement {ctl['base'] / len(rows):.1%}")
assert ctl["base"] / len(rows) > 0.9, "control failed: reparse does not reproduce the pre-June parse"

for v, lab in (("As", "A strict"), ("Al", "A lenient"), ("Bs", "B strict")):
    print(f"\n== stripped {lab} ==")
    tot = Counter()
    for c in sorted({r["cls"] for r in rows}):
        rr = [r for r in rows if r["cls"] == c]; k = Counter(r[v] for r in rr); tot.update(k); n = len(rr)
        print(f"{c:14}{n:5}  edit {k['edit']:4} {100 * k['edit'] / n:3.0f}%  base {k['base']:4} {100 * k['base'] / n:3.0f}%  neither {k['neither']:4} {100 * k['neither'] / n:3.0f}%  other {n - k['edit'] - k['base'] - k['neither']}")
    n = sum(tot.values())
    print(f"{'ALL':14}{n:5}  edit {tot['edit']:4} {100 * tot['edit'] / n:3.0f}%  base {tot['base']:4} {100 * tot['base'] / n:3.0f}%  neither {tot['neither']:4} {100 * tot['neither'] / n:3.0f}%")

base_rel = lambda x: x.split(":")[0]
para = [r for r in rows if r["old"][1] == "parataxis" and r["new"][1] != "parataxis"]
pk = Counter("keeps parataxis" if r["A"] and r["A"][1] == "parataxis" else "edit's label" if r["A"] and r["A"][1] == r["new"][1] else "other" for r in para)
print("\nparataxis relabels:", len(para), dict(pk))
conj = [r for r in rows if r["old"][1] == "conj" and r["new"][1] != "conj"]
ck = Counter("keeps conj" if r["A"] and r["A"][1] == "conj" else "other" for r in conj)
print("conj relabels:", len(conj), dict(ck), "; and-that:", Counter("keeps conj" if r["A"] and r["A"][1] == "conj" else "other" for r in conj if r["cls"] == "and-that"))
COMP = ("ccomp", "csubj", "xcomp")
comp = [r for r in rows if base_rel(r["new"][1]) in COMP and base_rel(r["old"][1]) not in COMP]
print("edits writing a complement label where none was:", len(comp),
      "| stripped-A strict edit:", sum(r["As"] == "edit" for r in comp), "lenient:", sum(r["Al"] == "edit" for r in comp),
      "| llm-direct edit:", sum(r["L"] == "edit" for r in comp))
pds = [r for r in rows if r["cls"] == "PDS"]
kA = Counter(); kB = Counter()
for r in pds:
    # does the stripped parse keep the token in a different sentence from its new head? (A: capital kept)
    kB[r["Bs"]] += 1
print("PDS variant B strict:", dict(kB), "n", len(pds))
