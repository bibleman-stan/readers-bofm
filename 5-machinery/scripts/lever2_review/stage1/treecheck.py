"""Q3 damage: check every sentence tree in data/parses/v0-cache (and at chosen commits) for
exactly one root, no cycles, HEAD in range, unique ids, self-heads, and whether a multi-root
sentence's root-subtrees are interleaved (not contiguous spans) or contiguous."""
import sys
from collections import Counter, defaultdict
from common import BOOKS, load_book, ID, HEAD, DEPREL, UPOS, FORM, START


def check_sentence(sent):
    """Return dict of defect flags for one sentence (list of token lists)."""
    flags = {}
    ids = [t[ID] for t in sent]
    idset = set(ids)
    if len(ids) != len(idset):
        flags["dup_ids"] = True
    if ids != list(range(1, len(ids) + 1)):
        flags["ids_not_1..n"] = True
    roots = [t for t in sent if t[HEAD] == 0]
    if len(roots) != 1:
        flags["roots"] = len(roots)
    if any(t[HEAD] == 0 and t[DEPREL] != "root" for t in sent):
        flags["head0_not_root_label"] = True
    if any(t[HEAD] != 0 and t[DEPREL] == "root" for t in sent):
        flags["root_label_with_head"] = True
    if any(t[HEAD] != 0 and t[HEAD] not in idset for t in sent):
        flags["head_out_of_range"] = True
    if any(t[HEAD] == t[ID] for t in sent):
        flags["self_head"] = True
    # cycles (only meaningful when ids unique)
    head = {}
    for t in sent:
        head.setdefault(t[ID], t[HEAD])
    cyc = set()
    for t in sent:
        seen, cur = [], t[ID]
        while cur and cur in head and cur not in seen:
            seen.append(cur)
            cur = head[cur]
        if cur and cur in seen:
            cyc.update(seen[seen.index(cur):])
    if cyc:
        flags["cycle"] = len(cyc)
    # interleaving for multi-root
    if len(roots) > 1 and "cycle" not in flags and "dup_ids" not in flags and "head_out_of_range" not in flags:
        owner = {}
        def root_of(i):
            path = []
            while head.get(i, 0) != 0:
                path.append(i)
                i = head[i]
            return i
        order = [root_of(t[ID]) for t in sent if t[UPOS] != "PUNCT"]
        runs = [order[0]] if order else []
        for r in order[1:]:
            if r != runs[-1]:
                runs.append(r)
        flags["interleaved" if len(runs) > len(set(runs)) else "contiguous_multiroot"] = True
    return flags


def self_test():
    good = [[1, 2, "nsubj", "PRON", "he", "He", 0, 2], [2, 0, "root", "VERB", "go", "went", 3, 7]]
    assert check_sentence(good) == {}, check_sentence(good)
    loop = [[1, 2, "nsubj", "PRON", "he", "He", 0, 2], [2, 1, "root", "VERB", "go", "went", 3, 7]]
    f = check_sentence(loop)
    assert f.get("cycle") == 2 and f.get("roots") == 0, f
    oor = [[1, 9, "nsubj", "PRON", "he", "He", 0, 2], [2, 0, "root", "VERB", "go", "went", 3, 7]]
    assert check_sentence(oor).get("head_out_of_range")
    two = [[1, 0, "root", "VERB", "a", "a", 0, 1], [2, 0, "root", "VERB", "b", "b", 2, 3]]
    f = check_sentence(two)
    assert f.get("roots") == 2 and f.get("contiguous_multiroot"), f
    inter = [[1, 0, "root", "VERB", "a", "a", 0, 1], [2, 0, "root", "VERB", "b", "b", 2, 3], [3, 1, "obj", "NOUN", "c", "c", 4, 5]]
    f = check_sentence(inter)
    assert f.get("interleaved"), f
    dup = [[1, 2, "nsubj", "PRON", "he", "He", 0, 2], [2, 0, "root", "VERB", "go", "went", 3, 7], [1, 2, "obj", "PRON", "it", "it", 8, 10]]
    assert check_sentence(dup).get("dup_ids")
    print("self-test OK (good tree clean; loop, out-of-range head, 2-root contiguous, 2-root interleaved, duplicate ids each detected)")


def survey(commit, verbose=False):
    tot = Counter()
    nsent = 0
    rows = []
    for book in BOOKS:
        for verse, sents in load_book(commit, book).items():
            for si, sent in enumerate(sents):
                nsent += 1
                f = check_sentence(sent)
                if f:
                    rows.append((book, verse, si, len(sents), f))
                    for k in f:
                        tot[k] += 1
                    tot["ANY"] += 1
    print(f"\n[{commit}] sentences={nsent} defective={tot['ANY']} :: " +
          ", ".join(f"{k}={v}" for k, v in sorted(tot.items()) if k != "ANY"))
    if verbose:
        byb = Counter(r[0] for r in rows)
        print("   defective sentences by book:", dict(byb))
        for r in rows:
            print("   ", r[0], r[1], f"s{r[2]}/{r[3]}", r[4])
    return rows


if __name__ == "__main__":
    self_test()
    for c in ("45278ed", "09f2834", "7041a6d"):
        survey(c)
    rows = survey("WORK", verbose=True)
    import json
    from common import SCR
    (SCR / "treecheck_work.json").write_text(json.dumps(rows), encoding="utf-8")
