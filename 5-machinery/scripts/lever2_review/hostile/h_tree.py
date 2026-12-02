"""Independent tree-validity check on v0-cache at chosen commits, plus attribution of each defective
verse to the commit that first made it defective, plus crossing-arc counts. Planted defects asserted."""
import json, sys
from collections import Counter, defaultdict
from h_common import *


def check_sentence(sent):
    """Return set of defect tags for one sentence (list of [id, head, deprel, ...])."""
    tags = set()
    ids = [t[0] for t in sent]
    n = len(sent)
    if ids != list(range(1, n + 1)):
        tags.add("ids_not_1..n")
    if len(set(ids)) != len(ids):
        tags.add("dup_ids")
    idset = set(ids)
    head = {}
    for t in sent:
        head.setdefault(t[0], t[1])
        if t[1] != 0 and t[1] not in idset:
            tags.add("head_out_of_range")
        if t[1] == t[0]:
            tags.add("self_loop")
        if t[1] == 0 and t[2] != "root":
            tags.add("head0_not_root_label")
        if t[2] == "root" and t[1] != 0:
            tags.add("root_label_with_head")
    roots = [t[0] for t in sent if t[1] == 0]
    if len(roots) == 0:
        tags.add("no_root")
    # cycles / ultimate root
    top = {}
    for t in sent:
        seen = []
        x = t[0]
        while True:
            if x in top:
                r = top[x]; break
            if x in seen:
                r = "CYCLE"; tags.add("cycle"); break
            seen.append(x)
            h = head.get(x)
            if h is None or h not in idset and h != 0:
                r = "OOR"; break
            if h == 0:
                r = x; break
            x = h
        for s in seen:
            top[s] = r
    if len(roots) > 1:
        tags.add("multiroot")
        seq = [top[t[0]] for t in sent if top[t[0]] in roots]
        blocks = [k for i, k in enumerate(seq) if i == 0 or seq[i - 1] != k]
        tags.add("interleaved" if len(blocks) != len(set(blocks)) else "contiguous_multiroot")
    return tags


def crossings(sent, skip_punct):
    arcs = []
    for t in sent:
        if t[1] == 0 or (skip_punct and t[2] == "punct"):
            continue
        a, b = sorted((t[0], t[1]))
        arcs.append((a, b))
    c = 0
    for i in range(len(arcs)):
        a, b = arcs[i]
        for j in range(i + 1, len(arcs)):
            x, y = arcs[j]
            if a < x < b < y or x < a < y < b:
                c += 1
    return c


# ---- planted defects ----
GOOD = [[1, 2, "nsubj"], [2, 0, "root"], [3, 2, "obj"]]
assert check_sentence(GOOD) == set()
assert "cycle" in check_sentence([[1, 2, "nsubj"], [2, 3, "x"], [3, 2, "obj"], [4, 0, "root"]])
assert "head_out_of_range" in check_sentence([[1, 9, "nsubj"], [2, 0, "root"]])
assert "contiguous_multiroot" in check_sentence([[1, 2, "nsubj"], [2, 0, "root"], [3, 4, "nsubj"], [4, 0, "root"]])
assert "interleaved" in check_sentence([[1, 3, "nsubj"], [2, 0, "root"], [3, 0, "root"], [4, 2, "obj"]])
assert "dup_ids" in check_sentence([[1, 0, "root"], [1, 1, "x"], [2, 1, "y"]])
assert "head0_not_root_label" in check_sentence([[1, 0, "conj"]])
assert "root_label_with_head" in check_sentence([[1, 0, "root"], [2, 1, "root"]])
assert crossings([[1, 3, "a"], [2, 4, "b"], [3, 0, "root"], [4, 3, "c"]], False) == 1
assert crossings(GOOD, False) == 0
print("tree self-tests passed")


def scan(commit):
    res = {}
    nsent = 0
    cross = [0, 0, 0, 0]  # pairs, sentences (with punct); pairs, sentences (no punct)
    for book in BOOKS:
        d = book_at(commit, book)
        for cv, sents in d.items():
            for si, s in enumerate(sents):
                nsent += 1
                tg = check_sentence(s)
                if tg:
                    res[(book, cv, si)] = tg
                c1, c2 = crossings(s, False), crossings(s, True)
                cross[0] += c1; cross[1] += c1 > 0; cross[2] += c2; cross[3] += c2 > 0
    return nsent, res, cross


if __name__ == "__main__":
    out = {}
    for c in [BASE, "09f2834", "7041a6d", "WORK"]:
        n, res, cross = scan(c)
        tags = Counter(t for v in res.values() for t in v)
        print(f"[{c}] sentences={n} defective={len(res)} {dict(tags)}")
        print(f"     crossings incl punct: {cross[0]} pairs in {cross[1]} sents; excl punct: {cross[2]} in {cross[3]}")
        out[c] = res
    # attribute WORK defects: first commit in chain at which that verse had a defective sentence continuously to WORK
    work_verses = {(b, cv) for (b, cv, si) in out["WORK"]}
    first = Counter(); detail = {}
    for (b, cv) in sorted(work_verses):
        mk = None
        for c in CHAIN:
            sents = book_at(c, b)[cv]
            bad = any(check_sentence(s) for s in sents)
            if bad and mk is None:
                mk = c
            elif not bad:
                mk = None
        first[mk] += 1; detail[f"{b} {cv}"] = mk
    print("defective verses at WORK:", len(work_verses), "by commit that made them defective:", dict(first))
    print("defective sentences at WORK listing:")
    for k, v in sorted(out["WORK"].items()):
        print("  ", k, sorted(v))
