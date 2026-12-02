"""Leads from the hand sample:
(1) present edits on punctuation tokens, per class;
(2) present edits whose NEW head is a punctuation token (a word hung on a mark), per class;
(3) sentence boundaries in the live parse that the pre-June parse never had (e.g. a sentence ending on 'For');
(4) 7041a6d split-backs: do the restored boundaries sit where the pre-June boundaries were?"""
import json
from collections import Counter, defaultdict
from h_common import *

edits = json.load(open(HERE / "h_edits_cls.json"))
pres = [e for e in edits if e["fate"] == "present" and e.get("cls")]

# detector self-tests on synthetic verse
V = [[[1, 2, "nsubj", "PRON", "he", "He", 0, 2], [2, 0, "root", "VERB", "go", "went", 3, 7], [3, 2, "punct", "PUNCT", ",", ",", 7, 8],
      [4, 3, "obj", "NOUN", "x", "home", 9, 13]]]
f = flatten(V)
assert f[3]["hp"] == 2 and f[f[3]["hp"]]["upos"] == "PUNCT"          # known-bad: word hung on a comma is seen
assert f[0]["hp"] == 1 and f[f[0]["hp"]]["upos"] != "PUNCT"           # known-good

pt = Counter(); ph = Counter(); ph_list = []
for e in pres:
    fw = flatten(book_at("WORK", e["book"])[e["cv"]])
    t = fw[e["pos"]]
    if t["upos"] == "PUNCT":
        pt[e["cls"]] += 1
    nh = e["new"][0]
    if nh not in ("ROOT", "BAD", "DUP") and t["upos"] != "PUNCT" and fw[int(nh)]["upos"] == "PUNCT":
        ph[e["cls"]] += 1
        ph_list.append((e["cls"], e["commit"], e["book"], e["cv"], t["form"], e["new"][1], "->", fw[int(nh)]["form"]))
print("(1) present edits that only touch a punctuation token:", dict(pt), "total", sum(pt.values()))
print("(2) present edits that hang a word on a punctuation mark:", dict(ph), "total", sum(ph.values()))
for x in ph_list:
    print("    ", *x)

# (3) boundaries at WORK not present at BASE
newb = []
for b in BOOKS:
    W, Bz = book_at("WORK", b), book_at(BASE, b)
    for cv in W:
        fw, fb = flatten(W[cv]), flatten(Bz[cv])
        extra = boundaries(fw) - boundaries(fb)
        for p in sorted(extra):
            newb.append((b, cv, p, fw[p - 1]["form"], "|", fw[p]["form"]))
print("(3) live sentence boundaries the pre-June parse never had:", len(newb))
for x in newb[:40]:
    print("    ", *x)

# (4) the 54 split-backs
sp = []
for b in BOOKS:
    P, W, Bz = book_at("09f2834", b), book_at("7041a6d", b), book_at(BASE, b)
    for cv in W:
        bp, bw, bb = boundaries(flatten(P[cv])), boundaries(flatten(W[cv])), boundaries(flatten(Bz[cv]))
        added = bw - bp
        if added:
            sp.append((b, cv, sorted(added), sorted(added - bb)))
print("(4) verses split back by 7041a6d:", len(sp), "; with a restored boundary not at a pre-June boundary:",
      sum(1 for x in sp if x[3]))
for x in sp:
    if x[3]:
        print("    ", x)
