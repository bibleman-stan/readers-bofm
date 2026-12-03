"""Skousen as an outside witness (framework §2 step 4), counts only - no break positions written.
(1) Of the breaks lifting a27 adds (noa27 vs base), how many does Skousen also have?
(2) Skousen breaks the base simulation lacks, by the first word of Skousen's line there.
usage: skousen_witness.py <base_dir> <noa27_dir> <skousen_dir>"""
import sys, re
from pathlib import Path
from collections import Counter

al = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())


def verses(path):
    out, ref, lines = {}, None, []
    for ln in Path(path).read_text(encoding="utf-8").splitlines():
        if re.fullmatch(r"\d+:\d+", ln.strip()):
            if ref:
                out[ref] = lines
            ref, lines = ln.strip(), []
        elif ln.strip():
            lines.append(ln.strip())
    if ref:
        out[ref] = lines
    return out


def breaks(lines):
    b, acc = {}, 0
    for ln in lines[:-1]:
        acc += len(al(ln))
        b[acc] = None
    acc = 0
    for k, ln in enumerate(lines):
        if k:
            b[acc] = (ln.split()[0].lower().strip(",;:.") if ln.split() else "")
        acc += len(al(ln))
    return b


base_d, no_d, sk_d = (Path(x) for x in sys.argv[1:4])
same = a27_add = a27_sk = 0
miss, have_sk, have_both, sim_only = Counter(), 0, 0, 0
for f in sorted((base_d / "oral").glob("*.txt")):
    stem = f.name.replace("-v5.txt", ".txt")
    sk = sk_d / stem
    if not sk.exists():
        continue
    B, N, S = verses(f), verses(no_d / "oral" / f.name), verses(sk)
    for ref, bl in B.items():
        if ref not in S or al(" ".join(bl)) != al(" ".join(S[ref])):
            continue
        same += 1
        bb, sb = breaks(bl), breaks(S[ref])
        nb = breaks(N.get(ref, bl))
        for o in set(nb) - set(bb):
            a27_add += 1
            a27_sk += o in sb
        have_sk += len(sb); have_both += len(set(sb) & set(bb)); sim_only += len(set(bb) - set(sb))
        for o in set(sb) - set(bb):
            miss[sb[o]] += 1
print(f"word-identical verses: {same}")
print(f"(1) breaks lifting a27 adds: {a27_add}; Skousen also breaks there: {a27_sk} ({100*a27_sk/max(a27_add,1):.0f}%)")
print(f"(2) Skousen breaks: {have_sk}; the simulation has {have_both} ({100*have_both/have_sk:.0f}%); simulation-only breaks: {sim_only}")
print("    Skousen breaks the simulation lacks, by the first word of his line:")
tot = sum(miss.values())
for w, n in miss.most_common(30):
    print(f"    {w:<12} {n:>5}  {100*n/tot:4.1f}%")
