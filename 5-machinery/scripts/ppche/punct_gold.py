"""Does the punctuation carry information the grammar needs? Stanza against the m109 PPCHE gold, three forms of the same sentences.

  (1) as printed        the gold's own tokens, punctuation included (m109's run; its stored parses are reused and a re-read is checked)
  (2) variant A         punctuation tokens dropped, one sentence per gold sentence (split at . ? ! only, which is how the gold's sentences were
                        made, with punctuation in view)
  (3) variant B         punctuation dropped and the sentence runs on into the next gold sentence of the same chapter (the corpus ids carry no
                        verse number, so a verse cannot be recovered; this is the stress case); only the first sentence's tokens are scored

Same Stanza, same spelling map and archaic normaliser (the gold's own "norm"), pre-tokenised, as in ppche_eval and the C5-C7 tagging.
Scored on the non-punctuation, non-root gold tokens; head (UAS) and head + label base (LAS). Gold labels for clause types are the
converter's (approximate, as m109 says), so label figures are for comparison between the three forms, not absolute.
Reading rule, fixed in advance: lower agreement than as printed on a class = punctuation carries information the grammar needs for it;
equal or higher = the symptom claim (that dropping punctuation is not the harm) is supported.

    python punct_gold.py items            build the unit set (needs the m109 gold on disk)
    python punct_gold.py selftest         calibration (planted errors found, re-read and drop-and-renumber score zero)
    python punct_gold.py shard i of       parse variants A and B, checkpointed per chunk (resume by running it again)
    python punct_gold.py reread           variant (1) re-read check against the stored m109 parses
    python punct_gold.py report           the tables (refuses unless selftest passes and the re-read is recorded)
"""
import sys, json, random, re, time, gc
from collections import defaultdict, Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
OUT = Path.home() / "Dropbox/bom-reader-private/reviews/lever2-c5c6c7-2026-12-11/punct-gold"
SEED = 113
CAPS = {"nt": 1500, "e1": 750, "e2": 750, "e3": 750}
CHUNK = 40
CLASSES = ["all", "relative", "complement", "advcl", "conj/cc", "behold", "for", "that"]
BEHOLD = {"behold", "beholde", "lo", "loe", "loo"}


def is_punct(t):
    return t["upos"] == "PUNCT" or t["xpos"].startswith("PUNC")


def classes_of(t):
    """The classes a gold token belongs to (by its gold label or its word)."""
    c = ["all"]
    d, f = t["deprel"], t["form"].lower()
    if d == "acl:relcl":
        c.append("relative")
    if d in ("ccomp", "xcomp"):
        c.append("complement")
    if d == "advcl":
        c.append("advcl")
    if d in ("conj", "cc"):
        c.append("conj/cc")
    if f in BEHOLD:
        c.append("behold")
    if f == "for":
        c.append("for")
    if f == "that":
        c.append("that")
    return c


# ------------------------------------------------------------------ items
def make_item(g, nxt, setname, period):
    """One unit: the gold sentence g on non-punctuation tokens (heads renumbered), plus the printed form and the next sentence's words."""
    toks = g["tokens"]
    np_idx, tok = {}, []
    for t in toks:
        if not is_punct(t):
            np_idx[t["id"]] = len(np_idx) + 1
    for t in toks:
        if is_punct(t):
            continue
        h = t["head"]
        tok.append({"i": np_idx[t["id"]], "pi": t["id"], "form": t["form"], "norm": t["norm"], "deprel": t["deprel"],
                    "root": h == 0, "head": 0 if h == 0 else np_idx.get(h)})
    return {"id": f"{g['file']}:{g['units'][0]['sid']}", "set": setname, "period": period, "file": g["file"], "sid": g["units"][0]["sid"],
            "tok": tok, "printed": [t["norm"] for t in toks], "printed_np": [np_idx.get(t["id"], 0) for t in toks],
            "next": [t["norm"] for t in nxt["tokens"] if not is_punct(t)] if nxt else None}


def _pe():
    """ppche_eval reads its token cap from argv[1] at import; hide ours."""
    saved = sys.argv
    sys.argv = [saved[0]]
    try:
        import ppche_eval as pe
    finally:
        sys.argv = saved
    return pe


def build_items():
    pe = _pe()
    gold = pe.load()
    sample = pe.sample(gold)          # the m109 sample: seed 109, 3,000 tokens per stratum; the 1611 AV and Tyndale in full
    assert len(sample) == 20659 and sum(len(g["tokens"]) for g in sample) == 555977, "the m109 sample was not reproduced (20,659 sentences, 555,977 tokens)"
    per = lambda g: g["period"] if g["rel"].startswith("PPCEME") else None
    cnt = Counter(per(g) for g in sample if not g["file"].startswith(("auth", "tynd")))
    print("PPCEME periods in the sample:", {k: v for k, v in cnt.items() if k})
    bykey = defaultdict(list)                     # file -> groups in file order (for the successor)
    for g in gold:
        bykey[g["file"]].append(g)
    pos = {}
    for fn, gs in bykey.items():
        for i, g in enumerate(gs):
            pos[(fn, g["units"][0]["sid"])] = (fn, i)
    sect = lambda g: ",".join(g["units"][0]["sid"].split(",")[:2])
    rnd = random.Random(SEED)
    nt, seen = [], set()
    for g in sample:
        if g["file"].startswith(("authnew", "tyndnew")):
            key = (g["file"][:4], " ".join(t["norm"].lower() for t in g["tokens"]))
            if key not in seen:
                seen.add(key)
                nt.append(g)
    P = {p: [g for g in sample if not g["file"].startswith(("auth", "tynd")) and per(g) == p] for p in ("e1", "e2", "e3")}
    chosen = [("nt", "nt", g) for g in rnd.sample(nt, min(CAPS["nt"], len(nt)))]
    for p, gs in P.items():
        chosen += [("p", p, g) for g in rnd.sample(gs, min(CAPS[p], len(gs)))]
    items = []
    for setname, period, g in chosen:
        fn, i = pos[(g["file"], g["units"][0]["sid"])]
        nxt = bykey[fn][i + 1] if i + 1 < len(bykey[fn]) and sect(bykey[fn][i + 1]) == sect(g) else None
        items.append(make_item(g, nxt, setname, period))
    items.sort(key=lambda x: x["id"])
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "items.jsonl", "w", encoding="utf-8") as fh:
        for it in items:
            fh.write(json.dumps(it, ensure_ascii=False) + "\n")
    c = Counter((it["set"], it["period"]) for it in items)
    print(f"m109 sample reproduced (sample drawn from the whole PPCHE gold, as m109); units {dict(c)}; "
          f"with a next sentence {sum(it['next'] is not None for it in items)}")


def load_items():
    return [json.loads(l) for l in open(OUT / "items.jsonl", encoding="utf-8")]


# ------------------------------------------------------------------ scoring (pure Python; the calibration runs it)
def score_item(item, heads, rels):
    """heads / rels: Stanza's, one per non-punctuation token of the item in order, heads in the same numbering (0 root, -1 = points outside
    / at punctuation). -> [(classes, uas, las)] over the non-root, scorable tokens."""
    out = []
    for t, h, r in zip(item["tok"], heads, rels):
        if t["root"] or t["head"] is None:
            continue
        uas = h == t["head"]
        las = uas and r.split(":")[0] == t["deprel"].split(":")[0]
        out.append((classes_of(t), uas, las))
    return out


def preds_printed(item, sheads, srels):
    """Variant (1): Stanza's parse of the printed tokens, mapped onto the non-punctuation numbering."""
    npi = item["printed_np"]
    hs, rs = [], []
    for t in item["tok"]:
        h = sheads[t["pi"] - 1]
        hs.append(0 if h == 0 else (npi[h - 1] or -1))
        rs.append(srels[t["pi"] - 1])
    return hs, rs


def preds_run(item, sheads, srels):
    """Variants A / B: the first len(tok) tokens of the parse; a head beyond them (into the next sentence) is -1."""
    n = len(item["tok"])
    return [h if h <= n else -1 for h in sheads[:n]], list(srels[:n])


# ------------------------------------------------------------------ calibration
def _synthetic():
    #  He said , I came .  ->  nonpunct: He said I came;  said = root, came = ccomp of said
    g = {"file": "syn", "units": [{"sid": "syn,1,1"}], "tokens": [
        {"id": 1, "form": "He", "norm": "He", "upos": "PRON", "xpos": "PRO", "head": 2, "deprel": "nsubj"},
        {"id": 2, "form": "said", "norm": "said", "upos": "VERB", "xpos": "VBD", "head": 0, "deprel": "root"},
        {"id": 3, "form": ",", "norm": ",", "upos": "PUNCT", "xpos": "PUNC", "head": 2, "deprel": "punct"},
        {"id": 4, "form": "I", "norm": "I", "upos": "PRON", "xpos": "PRO", "head": 5, "deprel": "nsubj"},
        {"id": 5, "form": "came", "norm": "came", "upos": "VERB", "xpos": "VBD", "head": 2, "deprel": "ccomp"},
        {"id": 6, "form": ".", "norm": ".", "upos": "PUNCT", "xpos": "PUNC", "head": 2, "deprel": "punct"}]}
    nxt = {"tokens": [{"id": 1, "form": "Then", "norm": "Then", "upos": "ADV", "xpos": "ADV", "head": 2, "deprel": "advmod"},
                      {"id": 2, "form": "went", "norm": "went", "upos": "VERB", "xpos": "VBD", "head": 0, "deprel": "root"}]}
    return make_item(g, nxt, "nt", "nt")


def calibrate():
    it = _synthetic()
    gh = [t["head"] for t in it["tok"]]
    gr = [t["deprel"] for t in it["tok"]]
    assert gh == [2, 0, 4, 2], "calibration: the synthetic gold tree was not renumbered as expected"
    n_err = lambda res: sum(1 for c, u, l in res if not u)
    # must-not: the gold re-read through each of the three paths scores zero diffs
    printed_heads = [2, 0, 2, 5, 2, 2]
    printed_rels = ["nsubj", "root", "punct", "nsubj", "ccomp", "punct"]
    assert n_err(score_item(it, *preds_printed(it, printed_heads, printed_rels))) == 0, "calibration: an identical re-read (printed) scored a diff"
    assert n_err(score_item(it, *preds_run(it, [2, 0, 4, 2], ["nsubj", "root", "nsubj", "ccomp"]))) == 0, "calibration: punctuation-drop-and-renumber (A) scored a diff"
    assert n_err(score_item(it, *preds_run(it, [2, 0, 4, 2, 6, 0], ["nsubj", "root", "nsubj", "ccomp", "advmod", "root"]))) == 0, "calibration: the merged run (B) scored a diff on the first sentence"
    # must-find: a planted head change is an error in each path, and only that one
    r = score_item(it, *preds_printed(it, [2, 0, 2, 5, 1, 2], printed_rels))
    assert n_err(r) == 1 and any("complement" in c and not u for c, u, l in r), "calibration: a planted head change (printed) was not scored as exactly one error"
    r = score_item(it, *preds_run(it, [2, 0, 4, 1], ["nsubj", "root", "nsubj", "ccomp"]))
    assert n_err(r) == 1, "calibration: a planted head change (A) was not scored as exactly one error"
    # must-find: a punctuation-dependent attachment (the clause after the comma pulled onto the wrong head once the comma is gone, or into the next sentence in B)
    r = score_item(it, *preds_run(it, [2, 0, 4, 1], ["nsubj", "root", "nsubj", "ccomp"]))
    assert n_err(r) == 1
    r = score_item(it, *preds_run(it, [2, 0, 4, 6, 6, 0], ["nsubj", "root", "nsubj", "ccomp", "advmod", "root"]))
    assert n_err(r) == 1 and r[2][1] is False, "calibration: an attachment into the next sentence (B) was not scored as an error"
    # a pointer at a punctuation token is an error, and a wrong label with the right head is a LAS error only
    r = score_item(it, *preds_printed(it, [2, 0, 2, 5, 3, 2], printed_rels))
    assert n_err(r) == 1, "calibration: a head on a punctuation token was not scored as an error"
    r = score_item(it, *preds_run(it, [2, 0, 4, 2], ["nsubj", "root", "nsubj", "xcomp"]))
    assert n_err(r) == 0 and sum(1 for c, u, l in r if not l) == 1, "calibration: a ccomp read as xcomp with the right head is not a LAS-only error"


def calibrate_las():
    it = _synthetic()
    r = score_item(it, *preds_run(it, [2, 0, 4, 2], ["nsubj", "root", "nsubj", "advcl"]))
    assert sum(1 for c, u, l in r if u and not l) == 1, "calibration: a wrong label with the right head is not a LAS-only error"


# ------------------------------------------------------------------ Stanza runs, sharded and checkpointed
def variant_input(item, var):
    n = item["tok"]
    forms = [t["norm"] for t in n]
    if var == "B":
        return forms + (item["next"] or [])
    return forms


def run_shard(shard, of):
    import stanza
    calibrate(); calibrate_las()
    items = load_items()
    cdir = OUT / "chunks"
    cdir.mkdir(exist_ok=True)
    plan = []
    for var in ("A", "B"):
        its = [it for it in items if var == "A" or it["next"]]
        for k in range(0, len(its), CHUNK):
            plan.append((f"{var}-c{k // CHUNK:04d}", var, its[k:k + CHUNK]))
    mine = [c for n, c in enumerate(plan) if n % of == shard and not (cdir / f"{c[0]}.json").exists()]
    print(f"shard {shard} of {of}: {len(mine)} unfinished chunks of {sum(1 for n in range(len(plan)) if n % of == shard)}", flush=True)
    nlp = stanza.Pipeline("en", processors="tokenize,pos,lemma,depparse", tokenize_pretokenized=True, verbose=False, download_method=None)
    t0, done, toks = time.time(), 0, 0
    for name, var, its in mine:
        t1 = time.time()
        doc = nlp([variant_input(it, var) for it in its])
        res = {}
        for it, s in zip(its, doc.sentences):
            inp = variant_input(it, var)
            ok = [w.text for w in s.words] == inp
            res[it["id"]] = {"ok": ok, "heads": [int(w.head) for w in s.words], "rels": [w.deprel for w in s.words]}
        tmp = cdir / f"{name}.tmp"
        tmp.write_text(json.dumps(res), encoding="utf-8")
        tmp.replace(cdir / f"{name}.json")
        done += len(its); toks += sum(len(variant_input(it, var)) for it in its)
        print(f"shard {shard} {name}: {len(its)} sentences in {time.time() - t1:.0f}s; running rate {done / (time.time() - t0):.2f} sentences/s, {toks / (time.time() - t0):.1f} tokens/s", flush=True)
    print(f"shard {shard} finished: {done} sentences in {time.time() - t0:.0f}s = {done / max(1e-9, time.time() - t0):.2f} sentences/s", flush=True)


def stored_parses():
    pe = _pe()
    d = {}
    for ln in open(pe.OUT / "stanza-parses.jsonl", encoding="utf-8"):
        x = json.loads(ln)
        d[f"{x['file']}:{x['sid']}"] = x
    return d


def reread(n=40):
    """Variant (1) must-not: the printed form parsed again now equals the stored m109 parse (0 head diffs)."""
    import stanza
    items = load_items()
    st = stored_parses()
    sel = [it for it in items if it["id"] in st][:n]
    nlp = stanza.Pipeline("en", processors="tokenize,pos,lemma,depparse", tokenize_pretokenized=True, verbose=False, download_method=None)
    doc = nlp([it["printed"] for it in sel])
    diffs = toks = 0
    for it, s in zip(sel, doc.sentences):
        h = [int(w.head) for w in s.words]
        toks += len(h)
        diffs += sum(1 for a, b in zip(h, st[it["id"]]["head"]) if a != b) + abs(len(h) - len(st[it["id"]]["head"]))
    (OUT / "reread.json").write_text(json.dumps({"sentences": len(sel), "tokens": toks, "head_diffs": diffs}), encoding="utf-8")
    print(f"re-read of the printed form: {len(sel)} sentences, {toks} tokens, {diffs} head diffs against the stored m109 parses")
    assert diffs == 0, "calibration: the printed re-read differs from the stored parse: variant (1) cannot reuse the stored parses"


# ------------------------------------------------------------------ report
def report():
    calibrate(); calibrate_las()
    rr = json.loads((OUT / "reread.json").read_text(encoding="utf-8"))
    assert rr["head_diffs"] == 0, "re-read check failed: refusing to report"
    items = load_items()
    st = stored_parses()
    chunks = {}
    for f in (OUT / "chunks").glob("*.json"):
        var = f.name[0]
        for k, v in json.loads(f.read_text(encoding="utf-8")).items():
            chunks[(var, k)] = v
    mism = Counter()
    per = {}                                     # id -> {variant: [(classes, uas, las)]}
    for it in items:
        r = {}
        s1 = st.get(it["id"])
        if s1 is None or len(s1["head"]) != len(it["printed"]):
            mism["no usable printed parse"] += 1; continue
        a, b = chunks.get(("A", it["id"])), chunks.get(("B", it["id"]))
        if a is None or (it["next"] and b is None):
            mism["not parsed yet"] += 1; continue
        if not a["ok"] or (b and not b["ok"]):
            mism["word mismatch (Stanza words differ from the fed words)"] += 1; continue
        r["1"] = score_item(it, *preds_printed(it, s1["head"], s1["deprel"]))
        r["A"] = score_item(it, *preds_run(it, a["heads"], a["rels"]))
        if b:
            r["B"] = score_item(it, *preds_run(it, b["heads"], b["rels"]))
        per[it["id"]] = r
    groups = {"NT (AV + Tyndale)": lambda it: it["set"] == "nt", "PPCEME non-biblical (all)": lambda it: it["set"] == "p",
              "PPCEME e1": lambda it: it["period"] == "e1", "PPCEME e2": lambda it: it["period"] == "e2", "PPCEME e3": lambda it: it["period"] == "e3"}
    byid = {it["id"]: it for it in items}
    L = ["# Punctuation in, punctuation out: Stanza against the m109 gold (aggregates only)", "",
         f"Units scored: {len(per)} of {len(items)}; not scored: {dict(mism)}. Variant B only on units with a next sentence in the same chapter. "
         f"Re-read check of the printed form: {rr['sentences']} sentences, {rr['tokens']} tokens, {rr['head_diffs']} head diffs.", ""]
    verdict = []
    for gname, pred in groups.items():
        ids = [k for k in per if pred(byid[k])]
        idsB = [k for k in ids if "B" in per[k]]
        L += [f"## {gname}: {len(ids)} units for (1) and A, {len(idsB)} for B", "",
              "| class | tokens | UAS (1) printed | UAS A | UAS B | LAS (1) | LAS A | LAS B | (1) right, A wrong | (1) wrong, A right | reading A vs (1) |", "|---|---|---|---|---|---|---|---|---|---|---|"]
        for c in CLASSES:
            acc = {v: [0, 0, 0] for v in "1AB"}
            bc = [0, 0]
            for k in ids:
                for (cl1, u1, l1), (clA, uA, lA) in zip(per[k]["1"], per[k]["A"]):
                    if c not in cl1:
                        continue
                    acc["1"][0] += 1; acc["1"][1] += u1; acc["1"][2] += l1
                    acc["A"][0] += 1; acc["A"][1] += uA; acc["A"][2] += lA
                    bc[0] += u1 and not uA; bc[1] += uA and not u1
            for k in idsB:
                for (clB, uB, lB) in per[k]["B"]:
                    if c in clB:
                        acc["B"][0] += 1; acc["B"][1] += uB; acc["B"][2] += lB
            n = acc["1"][0]
            if not n:
                L.append(f"| {c} | 0 | - | - | - | - | - | - | - | - | - |")
                continue
            pct = lambda v, i: f"{100 * acc[v][i] / acc[v][0]:.1f}%" if acc[v][0] else "-"
            d = acc["A"][1] - acc["1"][1]
            reading = "lower: punctuation carries information" if d < 0 else ("higher/equal: claim supported" if d >= 0 else "")
            L.append(f"| {c} | {n} (B {acc['B'][0]}) | {pct('1', 1)} | {pct('A', 1)} | {pct('B', 1)} | {pct('1', 2)} | {pct('A', 2)} | {pct('B', 2)} | {bc[0]} | {bc[1]} | {reading} |")
        L.append("")
    text = "\n".join(L)
    (OUT / "punct-gold-report.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    cmd = sys.argv[1]
    if cmd == "items":
        build_items()
    elif cmd == "selftest":
        calibrate(); calibrate_las()
        print("calibration passed: an identical re-read and a punctuation-drop-and-renumber score 0 diffs; a planted head change, a planted "
              "punctuation-dependent attachment (also into the next sentence in B) and a head on a punctuation token each score exactly one error; "
              "a wrong label with the right head is a LAS-only error")
    elif cmd == "shard":
        run_shard(int(sys.argv[2]), int(sys.argv[3]))
    elif cmd == "reread":
        reread()
    elif cmd == "report":
        report()
