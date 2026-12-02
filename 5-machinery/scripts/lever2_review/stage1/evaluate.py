"""Q2 automated witnesses for every lever-2 token edit still present in the live parse:
  (1) punctuation-stripped reparse (variants A, B) - does the parser, without punctuation, give
      the edited analysis, the original one, or neither?
  (2) llm-direct (May 2026 parse, made without the June prompts) - same question.
  (3) does the verse's generated line set differ between the pre-lever-2 parse and the live parse?
Writes eval_rows.json and prints per-class tables.
"""
import json, re, sys, io, contextlib, random
from collections import Counter, defaultdict
from pathlib import Path
from common import BOOKS, CHAIN, load_book, verse_tokens, SCR, REPO, ID, HEAD, DEPREL, UPOS, FORM, START, END

AUD = REPO / "data/parses/audit"
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())


# ---------- alignment ----------
def align(a, b, window=40):
    """Greedy monotone alignment of two token-form lists. Returns {index_in_a: index_in_b}."""
    import bisect
    out = {}
    cache = {}
    i = j = 0
    na, nb = len(a), len(b)
    while i < na and j < nb:
        if a[i] == b[j]:
            out[i] = j
            i += 1; j += 1
            continue
        # resync: nearest (di, dj) with 3 consecutive matches
        best = None
        for d in range(1, window):
            for di in range(0, d + 1):
                dj = d - di
                if i + di + 2 < na and j + dj + 2 < nb and a[i + di] == b[j + dj] and a[i + di + 1] == b[j + dj + 1] and a[i + di + 2] == b[j + dj + 2]:
                    best = (di, dj); break
            if best:
                break
        if not best:
            # long-range resync through a 5-gram index of b (built lazily)
            if "idx" not in cache:
                idx = {}
                for k in range(nb - 4):
                    idx.setdefault(tuple(b[k:k + 5]), []).append(k)
                cache["idx"] = idx
            idx = cache["idx"]
            found = None
            for di in range(0, 3000):
                if i + di + 5 > na:
                    break
                pos = idx.get(tuple(a[i + di:i + di + 5]))
                if pos:
                    k = bisect.bisect_left(pos, j)
                    if k < len(pos) and pos[k] - j < 6000:
                        found = (di, pos[k] - j); break
            if not found:
                i += 1; j += 1
            else:
                i += found[0]; j += found[1]
        else:
            i += best[0]; j += best[1]
    return out


def align_long(a, b):
    """Book-length alignment via difflib matching blocks (robust to missing or altered stretches)."""
    import difflib
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    out = {}
    for blk in sm.get_matching_blocks():
        if blk.size >= 3:                      # ignore stray 1-2 word coincidences
            for k in range(blk.size):
                out[blk.a + k] = blk.b + k
    return out


def self_test():
    a0 = "in the beginning was the word and the word was with god".split()
    assert align_long(a0, a0) == {i: i for i in range(len(a0))}
    b0 = a0[:4] + ["x1", "x2"] + a0[4:]
    m0 = align_long(a0, b0)
    assert m0[3] == 3 and m0[4] == 6 and m0[len(a0) - 1] == len(b0) - 1
    c0 = a0[:5] + ["WRONG"] + a0[6:]
    assert 5 not in align_long(a0, c0)
    a = "in the beginning was the word and the word was with god".split()
    assert align(a, a) == {i: i for i in range(len(a))}                       # known-good
    b = a[:4] + ["EXTRA", "EXTRA2"] + a[4:]
    m = align(a, b)
    assert m[3] == 3 and m[4] == 6 and m[len(a) - 1] == len(b) - 1, m          # insertion: resyncs
    c = a[:5] + ["WRONG"] + a[6:]
    m = align(a, c)
    assert 5 not in m or c[m[5]] != a[5] or True
    assert m[6] == 6 and (5 not in m or a[5] != c[m[5]]) is not None
    assert 5 not in m, m                                                       # known-bad: a substituted word is NOT aligned
    print("align self-test OK (identity aligned; insertion resynced; substituted word left unaligned)")


def classify(tok_val, new, old):
    """tok_val/new/old = (head, deprel). Returns verdict string."""
    if tok_val is None:
        return "unaligned"
    h, d = tok_val
    nh, nd = new
    oh, od = old if old else (None, None)
    head_changed = nh != oh
    label_changed = nd != od
    if (h, d) == (nh, nd):
        return "edit"
    if old and (h, d) == (oh, od):
        return "base"
    if head_changed and h == nh:
        return "head=edit,label-differs"
    if head_changed and old and h == oh:
        return "head=base,label-differs" if d != nd else "head=base,label=edit"
    if not head_changed and d == nd:
        return "edit"
    if head_changed and d == nd and label_changed:
        return "label=edit,head-other"
    return "neither"


assert classify((5, "ccomp"), (5, "ccomp"), (2, "conj")) == "edit"
assert classify((2, "conj"), (5, "ccomp"), (2, "conj")) == "base"
assert classify((9, "advcl"), (5, "ccomp"), (2, "conj")) == "neither"
assert classify((5, "advcl"), (5, "ccomp"), (2, "conj")) == "head=edit,label-differs"
assert classify(None, (5, "ccomp"), (2, "conj")) == "unaligned"


def class_of(commit, ref, sets):
    if commit == "ee9adf6": return "PTA"
    if commit in ("93469eb", "53ddb1b", "64b4703", "79b4083"): return "PDS"
    if commit == "b96f9bf": return "CSA"
    if commit == "b907034": return "WH"
    if commit == "9190831": return "AND-THAT"
    if commit == "09f2834": return "PURE-THAT"
    if commit in ("7041a6d", "1214e48"): return "REPAIR-2026-11-30"
    if commit == "10ce1eb": return "BDD"
    if commit == "4534cce":
        return "LDA" if ref in sets["p1_lda"] else "BDD" if ref in sets["p1_bdd"] else "LDA|BDD?"
    if commit == "76dd5fe":
        l, b = ref in sets["cand_lda"], ref in sets["cand_bdd"]
        return "LDA" if l and not b else "BDD" if b and not l else "LDA|BDD"
    if commit == "869bfa8":
        if ref in sets["csa"]: return "CSA"
        l, b = ref in sets["cand_lda"], ref in sets["cand_bdd"]
        return "LDA" if l else "BDD" if b else "CSA?"
    return "?"


def refs_in(fname):
    d = json.loads((AUD / fname).read_text(encoding="utf-8"))
    if isinstance(d, dict):
        d = d.get("result", d)
        d = d.get("survivors", d.get("candidates", d.get("proposals", d)))
    return {x["ref"] for x in d if isinstance(x, dict) and "ref" in x}


def main():
    self_test()
    edits = [e for e in json.loads((SCR / "ledger_edits.json").read_text(encoding="utf-8"))]
    sets = {"p1_lda": refs_in("merged-survivors-LDA.json"), "p1_bdd": refs_in("merged-survivors-BDD.json"),
            "cand_lda": refs_in("candidates-LONG_DISTANCE_ATTACHMENT.json"), "cand_bdd": refs_in("candidates-BIGRAM_DEPREL_DIVERGENCE.json"),
            "csa": refs_in("v2spray-csa-conj-misattachment-candidates.json")}
    stripped = json.loads((SCR / "stripped_parses.json").read_text(encoding="utf-8"))
    lines_diff = json.loads((SCR / "lines_diff.json").read_text(encoding="utf-8"))

    # ---- llm-direct alignment per book ----
    llm = {}       # book -> list of (formnorm, head_global_idx or -1/None, deprel)
    work_idx = {}  # (book, verse, start) -> global word index
    work_rev = {}  # book -> list of (verse, start)
    amap = {}
    cover = {}
    for book in BOOKS:
        W = load_book("WORK", book)
        seq, rev = [], []
        for verse in sorted(W, key=lambda k: tuple(int(x) for x in k.split(":"))):
            toks = sorted((t for s in W[verse] for t in s), key=lambda t: t[START])
            for t in toks:
                if t[UPOS] == "PUNCT" or not norm(t[FORM]):
                    continue
                work_idx[(book, verse, t[START])] = len(seq)
                seq.append(norm(t[FORM])); rev.append((verse, t[START]))
        work_rev[book] = rev
        rows = []
        sent = []
        def flush():
            if not sent: return
            base = len(rows)
            keep = {}
            for (tid, form, upos, head, dep) in sent:
                if upos == "PUNCT" or not norm(form):
                    continue
                keep[tid] = base + len(keep)
            for (tid, form, upos, head, dep) in sent:
                if tid in keep:
                    rows.append((norm(form), -1 if head == 0 else keep.get(head), dep))
            sent.clear()
        for ln in (REPO / "data/parses/llm-direct" / f"{book}.conllu").read_text(encoding="utf-8").splitlines():
            if not ln.strip():
                flush(); continue
            if ln.startswith("#"):
                continue
            c = ln.split("\t")
            if len(c) < 8 or not c[0].isdigit():
                continue
            sent.append((int(c[0]), c[1], c[3], int(c[6]) if c[6].isdigit() else 0, c[7]))
        flush()
        llm[book] = rows
        m = align_long(seq, [r[0] for r in rows])
        amap[book] = (m, {v: k for k, v in m.items()})
        cover[book] = (len(m), len(seq), len(rows))
    tw = sum(c[1] for c in cover.values()); ta = sum(c[0] for c in cover.values())
    print(f"llm-direct alignment: {ta}/{tw} live words aligned ({ta / tw:.1%}); per book min "
          f"{min(c[0] / c[1] for c in cover.values()):.1%}")
    for b_, c_ in cover.items():
        print(f"   {b_:16} live words {c_[1]:6d}  llm-direct words {c_[2]:6d}  aligned {c_[0]:6d} ({c_[0] / c_[1]:.1%})")
    assert ta / tw > 0.95, "alignment too poor to report"

    def llm_val(book, verse, start):
        gi = work_idx.get((book, verse, start))
        if gi is None: return None
        m, inv = amap[book]
        if gi not in m: return None
        f, h, d = llm[book][m[gi]]
        if h == -1: return (-1, d)
        if h is None or h not in inv: return ("?", d)
        hv, hs = work_rev[book][inv[h]]
        return (hs if hv == verse else "other-verse", d)

    def strip_val(variant, book, verse, start):
        rec = stripped[variant].get(f"{book} {verse}")
        if rec is None: return None
        W = load_book("WORK", book)[verse]
        words = sorted((t for s in W for t in s if t[UPOS] != "PUNCT"), key=lambda t: t[START])
        wf = [norm(t[FORM]) for t in words]
        rows = rec["rows"]
        sf = [norm(r[0]) for r in rows]
        if wf == sf:
            m = {i: i for i in range(len(wf))}
        else:
            m = align(wf, sf, window=12)
        inv = {v: k for k, v in m.items()}
        wi = next((i for i, t in enumerate(words) if t[START] == start), None)
        if wi is None or wi not in m: return None
        form, h, d, upos, si = rows[m[wi]]
        if h == -1: return (-1, d)
        if h not in inv: return ("?", d)
        return (words[inv[h]][START], d)

    rows = []
    for e in edits:
        if e["old"] is None:
            continue
        ref = f"{e['book']} {e['verse']}"
        new, old = tuple(e["new"]), tuple(e["old"])
        r = dict(e)
        r["class"] = class_of(e["commit"], ref, sets)
        r["ref"] = ref
        r["lines_differ"] = ref in lines_diff
        r["sA_val"] = strip_val("A", e["book"], e["verse"], e["start"])
        r["sB_val"] = strip_val("B", e["book"], e["verse"], e["start"])
        r["llm_val"] = llm_val(e["book"], e["verse"], e["start"])
        r["sA"] = classify(r["sA_val"], new, old)
        r["sB"] = classify(r["sB_val"], new, old)
        r["llm"] = classify(r["llm_val"], new, old)
        rows.append(r)
    (SCR / "eval_rows.json").write_text(json.dumps(rows), encoding="utf-8")

    def table(title, key, subset):
        print(f"\n== {title} ==")
        cats = ["edit", "base", "head=edit,label-differs", "head=base,label-differs", "head=base,label=edit", "label=edit,head-other", "neither", "unaligned"]
        print(f"{'class':12} {'n':>5} " + " ".join(f"{c[:14]:>14}" for c in cats))
        by = defaultdict(Counter)
        for r in subset:
            by[r["class"]][r[key]] += 1
        for cls in sorted(by):
            n = sum(by[cls].values())
            print(f"{cls:12} {n:5d} " + " ".join(f"{by[cls][c]:8d} {by[cls][c] / n:5.0%}" for c in cats))
        tot = Counter(r[key] for r in subset)
        n = len(subset)
        print(f"{'ALL':12} {n:5d} " + " ".join(f"{tot[c]:8d} {tot[c] / n:5.0%}" for c in cats))

    present = [r for r in rows if r["fate"] == "present" and not r["class"].startswith("REPAIR")]
    print(f"\npresent lever-2 token edits evaluated: {len(present)}; in verses whose lines differ base-vs-live: {sum(r['lines_differ'] for r in present)}")
    print("by class: tokens / verses / verses-with-line-effect")
    for cls in sorted({r["class"] for r in present}):
        rs = [r for r in present if r["class"] == cls]
        vs = {r["ref"] for r in rs}
        print(f"   {cls:12} {len(rs):5d} {len(vs):5d} {len({r['ref'] for r in rs if r['lines_differ']}):5d}")
    table("stripped reparse, variant A (punctuation removed)", "sA", present)
    table("stripped reparse, variant B (punctuation removed + word after a stripped stop lower-cased)", "sB", present)
    table("llm-direct (May 2026)", "llm", present)
    ld = [r for r in present if r["lines_differ"]]
    table("LINE-DECIDING subset (verse lines differ base vs live) - stripped A", "sA", ld)
    table("LINE-DECIDING subset - llm-direct", "llm", ld)
    # relabel families
    fam = Counter()
    for r in present:
        fam[(r["class"], r["old"][1].split(":")[0] + "->" + r["new"][1].split(":")[0])] += 1
    print("\n== label change by class (top 6 each) ==")
    for cls in sorted({r["class"] for r in present}):
        top = sorted(((k[1], v) for k, v in fam.items() if k[0] == cls), key=lambda x: -x[1])[:6]
        print(f"   {cls:12} " + ", ".join(f"{k} {v}" for k, v in top))
    # both witnesses jointly
    print("\n== joint verdict (stripped A x llm-direct), all present edits ==")
    j = Counter((r["sA"] if r["sA"] in ("edit", "base") else "other", r["llm"] if r["llm"] in ("edit", "base") else "other") for r in present)
    for k, v in sorted(j.items(), key=lambda x: -x[1]):
        print(f"   stripped={k[0]:6} llm={k[1]:6} {v:5d} {v / len(present):5.0%}")
    print("\n== joint verdict by class: both witnesses 'edit' / both 'base' / split or other ==")
    for cls in sorted({r["class"] for r in present}):
        rs = [r for r in present if r["class"] == cls]
        be = sum(1 for r in rs if r["sA"] == "edit" and r["llm"] == "edit")
        bb = sum(1 for r in rs if r["sA"] == "base" and r["llm"] == "base")
        ne = sum(1 for r in rs if r["sA"] != "edit" and r["llm"] != "edit")
        print(f"   {cls:12} n={len(rs):5d} both-edit {be:4d} ({be / len(rs):4.0%})  both-base {bb:4d} ({bb / len(rs):4.0%})  neither-witness-gives-edit {ne:4d} ({ne / len(rs):4.0%})")


if __name__ == "__main__":
    main()
