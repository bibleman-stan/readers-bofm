"""Q1 ledger: per-commit token edits in data/parses/v0-cache and their fate at the working tree.

An "edit" = a token (book, verse, start_char) whose (head-as-char-position, deprel) differs
between a commit and its predecessor in CHAIN. Head is compared as the head token's start_char
so that a pure sentence merge (ids renumbered, attachments unchanged) is NOT counted as an edit.
Fate at WORK: present (== value the wave wrote), reverted (== base value), other.
"""
import json
import sys
from collections import Counter, defaultdict
from common import BOOKS, CHAIN, load_book, verse_tokens, SCR


def diff_verse(a_sents, b_sents):
    """Return list of (start_char, old(head,deprel), new(head,deprel)) for tokens present in both."""
    a = verse_tokens(a_sents)
    b = verse_tokens(b_sents)
    out = []
    for sc, (hs, dep, upos, form, si) in b.items():
        if sc not in a:
            out.append((sc, None, (hs, dep)))
            continue
        if (a[sc][0], a[sc][1]) != (hs, dep):
            out.append((sc, (a[sc][0], a[sc][1]), (hs, dep)))
    return out


def self_test():
    # known-good: identical verse -> no edits; pure merge with renumbering -> no edits
    s0 = [[1, 2, "nsubj", "PRON", "he", "He", 0, 2], [2, 0, "root", "VERB", "go", "went", 3, 7]]
    s1 = [[1, 2, "cc", "CCONJ", "and", "and", 9, 12], [2, 0, "root", "VERB", "come", "came", 13, 17]]
    assert diff_verse([s0, s1], [s0, s1]) == []
    merged_pure = [s0 + [[3, 4, "cc", "CCONJ", "and", "and", 9, 12], [4, 0, "root", "VERB", "come", "came", 13, 17]]]
    assert diff_verse([s0, s1], merged_pure) == [], "pure merge must not count as an edit"
    # known-bad: merge + reattach root of s1 as conj of s0 root -> exactly one edit
    merged_edit = [s0 + [[3, 4, "cc", "CCONJ", "and", "and", 9, 12], [4, 2, "conj", "VERB", "come", "came", 13, 17]]]
    d = diff_verse([s0, s1], merged_edit)
    assert d == [(13, (-1, "root"), (3, "conj"))], d
    # known-bad: deprel-only change detected
    s0b = [[1, 2, "obj", "PRON", "he", "He", 0, 2], [2, 0, "root", "VERB", "go", "went", 3, 7]]
    assert diff_verse([s0], [s0b]) == [(0, (3, "nsubj"), (3, "obj"))]
    print("self-test OK (known-good: identity + pure merge = 0 edits; known-bad: reattach, relabel detected)")


def main():
    self_test()
    edits = []          # dicts
    sent_changes = []   # (commit, book, verse, n_before, n_after)
    text_mismatch = Counter()
    for i in range(1, len(CHAIN)):
        prev, cur = CHAIN[i - 1][0], CHAIN[i][0]
        for book in BOOKS:
            A, B = load_book(prev, book), load_book(cur, book)
            for verse in B:
                if verse not in A:
                    text_mismatch[(cur, "verse-added")] += 1
                    continue
                if A[verse] == B[verse]:
                    continue
                if len(A[verse]) != len(B[verse]):
                    sent_changes.append((cur, book, verse, len(A[verse]), len(B[verse])))
                at, bt = verse_tokens(A[verse]), verse_tokens(B[verse])
                if set(at) != set(bt):
                    text_mismatch[(cur, "token-set-changed")] += 1
                for sc, old, new in diff_verse(A[verse], B[verse]):
                    edits.append({"commit": cur, "book": book, "verse": verse, "start": sc,
                                  "form": bt[sc][3], "old": old, "new": new})
    # fate at WORK
    base, work = CHAIN[0][0], "WORK"
    for e in edits:
        wt = verse_tokens(load_book(work, e["book"])[e["verse"]])
        bt = verse_tokens(load_book(base, e["book"])[e["verse"]])
        cur = wt.get(e["start"])
        b = bt.get(e["start"])
        curv = (cur[0], cur[1]) if cur else None
        basev = (b[0], b[1]) if b else None
        if curv == tuple(e["new"]):
            e["fate"] = "present"
        elif curv == basev:
            e["fate"] = "reverted-to-base"
        else:
            e["fate"] = "other"
    (SCR / "ledger_edits.json").write_text(json.dumps(edits), encoding="utf-8")

    print("\n== token edits per commit (token = one word whose head and/or label changed) ==")
    print(f"{'commit':8} {'label':38} {'tok-edits':>9} {'verses':>6} {'present':>7} {'reverted':>8} {'other':>6}  sent-merges(verses fewer sents) splits")
    for c, label in CHAIN[1:]:
        es = [e for e in edits if e["commit"] == c]
        fate = Counter(e["fate"] for e in es)
        verses = len({(e["book"], e["verse"]) for e in es})
        merges = sum(1 for s in sent_changes if s[0] == c and s[4] < s[3])
        splits = sum(1 for s in sent_changes if s[0] == c and s[4] > s[3])
        print(f"{c:8} {label:38} {len(es):9d} {verses:6d} {fate['present']:7d} {fate['reverted-to-base']:8d} {fate['other']:6d}  {merges:5d} {splits:5d}")
    print("text/token-set anomalies:", dict(text_mismatch))

    # net: base vs WORK
    net = 0
    net_verses = set()
    relab = Counter()
    for book in BOOKS:
        A, B = load_book(base, book), load_book(work, book)
        for verse in B:
            if verse in A and A[verse] != B[verse]:
                d = diff_verse(A[verse], B[verse])
                net += len(d)
                if d:
                    net_verses.add((book, verse))
                for sc, old, new in d:
                    if old:
                        relab[(old[1], new[1])] += 1
    print(f"\nNET base(45278ed) -> WORK: {net} tokens differ in head/label, in {len(net_verses)} verses")
    print("top net label changes (old -> new):")
    for (o, n), k in relab.most_common(25):
        print(f"   {o:12} -> {n:12} {k}")
    # sentence counts
    def nsent(c):
        return sum(len(v) for b in BOOKS for v in load_book(c, b).values())
    def nmulti(c):
        return sum(1 for b in BOOKS for v in load_book(c, b).values() if len(v) > 1)
    for c in ("45278ed", "09f2834", "7041a6d", "WORK"):
        print(f"sentences at {c}: {nsent(c)}; verses with >1 sentence: {nmulti(c)}")


if __name__ == "__main__":
    main()
