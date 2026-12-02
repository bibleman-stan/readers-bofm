"""Independent ledger: per commit token edits (head compared by verse position), fate at WORK,
merges/splits, sentence counts. Self-tests on synthetic verses before reporting."""
import json
from collections import Counter, defaultdict
from h_common import *


def diff_verse(a_sents, b_sents):
    fa, fb = flatten(a_sents), flatten(b_sents)
    if surface(fa) != surface(fb):
        return None, None, None
    edits = [(x["pos"], (x["hp"], x["rel"]), (y["hp"], y["rel"])) for x, y in zip(fa, fb)
             if (x["hp"], x["rel"]) != (y["hp"], y["rel"])]
    ba, bb = boundaries(fa), boundaries(fb)
    return edits, ba - bb, bb - ba


# ---- self-tests ----
S1 = [[[1, 2, "nsubj", "PRON", "he", "He", 0, 2], [2, 0, "root", "VERB", "go", "went", 3, 7]],
      [[1, 2, "cc", "CCONJ", "and", "And", 9, 12], [2, 0, "root", "VERB", "come", "came", 13, 17]]]
# identity
e, m, s = diff_verse(S1, S1); assert e == [] and not m and not s
# pure merge: renumbered, second root kept as root (two roots) -> 0 edits, 1 merge
PM = [[[1, 2, "nsubj", "PRON", "he", "He", 0, 2], [2, 0, "root", "VERB", "go", "went", 3, 7],
       [3, 4, "cc", "CCONJ", "and", "And", 9, 12], [4, 0, "root", "VERB", "come", "came", 13, 17]]]
e, m, s = diff_verse(S1, PM); assert e == [] and m == {2} and not s, (e, m, s)
# merge with re-hang: came -> conj of went : 1 edit
RH = [[[1, 2, "nsubj", "PRON", "he", "He", 0, 2], [2, 0, "root", "VERB", "go", "went", 3, 7],
       [3, 4, "cc", "CCONJ", "and", "And", 9, 12], [4, 2, "conj", "VERB", "come", "came", 13, 17]]]
e, m, s = diff_verse(S1, RH); assert e == [(3, ("ROOT", "root"), (1, "conj"))], e
# relabel only
RL = json.loads(json.dumps(S1)); RL[0][0][2] = "expl"
e, m, s = diff_verse(S1, RL); assert e == [(0, (1, "nsubj"), (1, "expl"))]
# split detected
e, m, s = diff_verse(PM, S1); assert s == {2} and not m
# surface change detected
SC = json.loads(json.dumps(S1)); SC[0][0][5] = "She"
assert diff_verse(S1, SC)[0] is None
print("self-tests passed")

if __name__ == "__main__":
    print("commits touching v0-cache (git, oldest first):", git_list_commits())
    chain = CHAIN
    edits = []  # dicts
    surf_mismatch = Counter()
    per = {}
    for a, b in zip(chain, chain[1:]):
        nt = Counter(); nv = defaultdict(set); merges = splits = 0
        for book in BOOKS:
            A, B = book_at(a, book), book_at(b, book)
            for cv in B:
                if cv not in A:
                    surf_mismatch[(b, "newverse")] += 1; continue
                e, m, s = diff_verse(A[cv], B[cv])
                if e is None:
                    surf_mismatch[(b, book)] += 1; continue
                merges += bool(m); splits += bool(s)
                for pos, old, new in e:
                    edits.append(dict(commit=b, book=book, cv=cv, pos=pos, old=list(map(str, old)), new=list(map(str, new))))
                    nv[b].add((book, cv))
        per[b] = (merges, splits)
    # fate at WORK
    base_val, work_val = {}, {}
    for book in BOOKS:
        Bz, W = book_at(BASE, book), book_at("WORK", book)
        for cv in W:
            for x, y in zip(flatten(Bz[cv]), flatten(W[cv])):
                base_val[(book, cv, x["pos"])] = [str(x["hp"]), x["rel"]]
                work_val[(book, cv, y["pos"])] = [str(y["hp"]), y["rel"]]
    for ed in edits:
        k = (ed["book"], ed["cv"], ed["pos"])
        ed["fate"] = "present" if work_val[k] == ed["new"] else "reverted" if work_val[k] == base_val[k] else "other"
    print("surface mismatches:", dict(surf_mismatch))
    print(f"{'commit':9}{'edits':>6}{'verses':>7}{'present':>8}{'revert':>7}{'other':>6}{'merge':>6}{'split':>6}")
    for b in chain[1:]:
        es = [e for e in edits if e["commit"] == b]
        f = Counter(e["fate"] for e in es)
        print(f"{b:9}{len(es):6}{len({(e['book'], e['cv']) for e in es}):7}{f['present']:8}{f['reverted']:7}{f['other']:6}{per[b][0]:6}{per[b][1]:6}")
    june = [e for e in edits if e["commit"] in JUNE]
    f = Counter(e["fate"] for e in june)
    print("JUNE total", len(june), dict(f))
    # net
    net = sum(1 for k in work_val if work_val[k] != base_val[k])
    netv = len({k[:2] for k in work_val if work_val[k] != base_val[k]})
    print("NET base->WORK tokens differing:", net, "in verses", netv)
    # tokens edited more than once
    multi = Counter((e["book"], e["cv"], e["pos"]) for e in edits)
    print("tokens edited in >1 commit:", sum(1 for v in multi.values() if v > 1))
    # net-differing tokens with no present edit
    present_keys = {(e["book"], e["cv"], e["pos"]) for e in edits if e["fate"] == "present"}
    orphan = [k for k in work_val if work_val[k] != base_val[k] and k not in present_keys]
    print("net-differing tokens with no 'present' edit:", len(orphan), orphan[:10])
    for c in [BASE, "09f2834", "7041a6d", "WORK"]:
        ns = sum(len(s) for book in BOOKS for s in book_at(c, book).values())
        nm = sum(1 for book in BOOKS for s in book_at(c, book).values() if len(s) > 1)
        print(f"sentences at {c}: {ns}; verses with >1 sentence: {nm}")
    json.dump(edits, open(HERE / "h_edits.json", "w"), indent=0)
