"""Aside recall audit: two line-blind readers' insertions (out-A, out-B) vs the engine, Mosiah 18-21.
An insertion both readers mark (token spans overlapping by half or more) is a GOLD aside. For each:
  seam  - the engine has an aside-type seam at its opening (S-c, S-e, S-f, or S-a for a relative /
          participle) or a resumption seam (S-f) at its far edge;
  laid  - the simulation's output breaks at its opening or its far edge.
Precision: engine aside seams (S-c, S-e, S-f) that fall at no reader's insertion edge.

    python 5-machinery/scripts/aside_recall.py 2-evidence/aside-recall-2026-12-03
(mixed-type gold asides are counted under "A|B"; run from the repo root with the pipeline interpreter)"""
import sys, io, json, contextlib
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, "5-machinery/scripts")
import seam_sim as ss, seam_probe as sp, bofm_generate as g

D = Path(sys.argv[1])
key = json.loads((D / "aside-key.json").read_text(encoding="utf-8"))
A = json.loads((D / "out-A.json").read_text(encoding="utf-8"))
B = json.loads((D / "out-B.json").read_text(encoding="utf-8"))
al = sp.al
with contextlib.redirect_stderr(io.StringIO()):
    pub, p = sp.published("mosiah"), g.parse_book("mosiah")
ss.apply_a61("mosiah", p)

verse = {}
for vid, ref in key.items():
    c, v = map(int, ref.split()[1].split(":"))
    lines, sents = pub[(c, v)], p.get((c, v), [])
    out, _ = ss.simulate(lines, sents, "oral")
    V = ss.Verse(ss.aictp_join(lines) if ss.AICTP_JOIN else lines, sents)
    toks = [t for s in sents for t in s if id(t) in V.off and al(t.form or "")]
    toks.sort(key=lambda t: V.off[id(t)])
    starts, acc = set(), 0
    for ln in out:
        starts.add(acc); acc += len(al(ln))
    cands = defaultdict(set)
    for o, tys, s, i in V.cands:
        cands[o] |= set(tys)
    verse[vid] = (toks, V, starts, cands, ref)


def span_of(vid, words, nth=0):
    toks, V = verse[vid][0], verse[vid][1]
    ws = [al(w) for w in words.split() if al(w)]
    hits = [k for k in range(len(toks) - len(ws) + 1) if [al(t.form) for t in toks[k:k + len(ws)]] == ws]
    if not hits:
        return None
    k = hits[min(nth, len(hits) - 1)]
    return k, k + len(ws) - 1


def spans(R):
    seen, out = Counter(), []
    for r in R:
        n = seen[(r["id"], r["words"])]; seen[(r["id"], r["words"])] += 1
        sp_ = span_of(r["id"], r["words"], n)
        if sp_:
            out.append((r["id"], sp_, r["type"], r["words"]))
    return out


SA, SB = spans(A), spans(B)


def overlap(a, b):
    lo, hi = max(a[0], b[0]), min(a[1], b[1])
    if hi < lo:
        return 0
    return (hi - lo + 1) / max(a[1] - a[0] + 1, b[1] - b[0] + 1)


gold, usedB = [], set()
for (vid, sa, ta, wa) in SA:
    best = max(((overlap(sa, sb), j) for j, (vb, sb, tb, wb) in enumerate(SB) if vb == vid and j not in usedB), default=(0, None))
    if best[0] >= 0.5:
        usedB.add(best[1]); gold.append((vid, sa, ta, SB[best[1]][2], wa))
onlyA = [x for x in SA if not any(x[0] == g_[0] and x[1] == g_[1] for g_ in gold)]
onlyB = [x for j, x in enumerate(SB) if j not in usedB]

ASIDE_OPEN = {"S-c", "S-e", "S-f"}
per = defaultdict(lambda: Counter())
misses = []
edges = defaultdict(set)
for (vid, (lo, hi), ta, tb, words) in gold:
    toks, V, starts, cands, ref = verse[vid]
    o_lo = V.off[id(toks[lo])]
    o_hi = V.off[id(toks[hi + 1])] if hi + 1 < len(toks) else None
    edges[vid] |= {o_lo, o_hi}
    t = ta if ta == tb else f"{ta}|{tb}"
    rel_types = ASIDE_OPEN | ({"S-a"} if "relative" in ta or "relative" in tb else set())
    seam = bool(cands.get(o_lo, set()) & rel_types) or (o_hi is not None and "S-f" in cands.get(o_hi, set()))
    laid = o_lo in starts or (o_hi is not None and o_hi in starts)
    per[t]["gold"] += 1; per[t]["seam"] += seam; per[t]["laid"] += laid
    if not seam:
        misses.append((t, ref, words, sorted(cands.get(o_lo, set()))))
fp = []
for vid, (toks, V, starts, cands, ref) in verse.items():
    reader_edges = set()
    for (v2, (lo, hi), *_r) in SA + SB:
        if v2 == vid:
            reader_edges.add(V.off[id(toks[lo])])
            if hi + 1 < len(toks):
                reader_edges.add(V.off[id(toks[hi + 1])])
    for o, tys in cands.items():
        if tys & ASIDE_OPEN and o not in reader_edges:
            w = next(t.form for t in toks if V.off[id(t)] == o)
            fp.append((ref, w, sorted(tys & ASIDE_OPEN)))
eng = sum(1 for vid, (toks, V, starts, cands, ref) in verse.items() for o, tys in cands.items() if tys & ASIDE_OPEN)

print(f"reader A {len(SA)}, reader B {len(SB)} (matched to text); both mark {len(gold)}; A only {len(onlyA)}; B only {len(onlyB)}")
print(f"type agreement on the {len(gold)}: {sum(1 for x in gold if x[2] == x[3])}")
print("\n| type (A or A|B) | gold | engine seam at it | recall | laid out by the simulation |")
print("|---|---|---|---|---|")
for t, c in sorted(per.items(), key=lambda x: -x[1]["gold"]):
    print(f"| {t} | {c['gold']} | {c['seam']} | {100 * c['seam'] / c['gold']:.0f}% | {c['laid']} |")
tot = Counter()
for c in per.values():
    tot.update(c)
print(f"| **all** | {tot['gold']} | {tot['seam']} | {100 * tot['seam'] / max(1, tot['gold']):.0f}% | {tot['laid']} |")
print(f"\nengine aside seams (S-c/S-e/S-f) in the sample: {eng}; at no reader's insertion edge: {len(fp)} "
      f"(precision against both readers' union {100 * (eng - len(fp)) / max(1, eng):.0f}%)")
print("\n## every gold aside the engine has no seam for")
for t, ref, w, c in sorted(misses):
    print(f"- {t} | {ref} | \"{w}\" | seams at its opening: {c or 'none'}")
print("\n## engine aside seams at no reader edge")
for ref, w, tys in fp:
    print(f"- {ref} | before \"{w}\" | {tys}")
print("\n## one reader only")
for tag, xs in (("A", onlyA), ("B", onlyB)):
    for (vid, sp_, t, w) in xs:
        print(f"- {tag} | {verse[vid][4]} | {t} | \"{w}\"")
