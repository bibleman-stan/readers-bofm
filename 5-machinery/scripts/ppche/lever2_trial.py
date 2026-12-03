"""Lever-2 trial (Stan's m111 (b); design 4-process/proposal-lever2-ppche-examples-2026-12-03.md with atu-method's
amendments): closed questions about coordination, answered by two AI readers with worked examples from
the 1611 AV / Tyndale Old Testament gold, scored against the New Testament gold.

  C1 series membership: a later member of a coordination - does it join the FIRST member (one flat
     list) or the member just BEFORE it (a nested pair)?
  C2 shared subject: a verb with no subject of its own after 2+ verbs - whose subject does it share?

Amendments kept: examples and questions punctuation-stripped (m95); Gen 13:2 out of the example pool (it
is a calibration item); example order randomized; questions from Stanza's OWN tags and heads (the
2a19b1a lesson), never the gold's; the pool is OT, the test NT.

    prepare <out_dir> [--batch N] [--n1 50] [--n2 50] [--single 20]
        writes <out_dir>/questions.json (with gold and Stanza answers, never shown to readers),
        <out_dir>/batches/b<k>.json (what readers see, N questions per file) and singles/s<k>.json
    score <out_dir>   reads <out_dir>/answers/*.json and reports agreement and fixed / broken
"""
import sys, json, random, re
from collections import defaultdict, Counter
from pathlib import Path

SUB = Path.home() / "Dropbox/bom-reader-private/substrate/ppche-work"
SEED = 111
STRIP = lambda w: re.sub(r"[^\w'-]", "", w)


def load_gold(nt):
    out = []
    for f in sorted(SUB.glob("gold/*.jsonl")):
        if ("authnew" in f.name or "tyndnew" in f.name) if nt else ("authold" in f.name or "tyndold" in f.name):
            out += [json.loads(l) for l in open(f, encoding="utf-8")]
    return out


def text(tokens, mark=()):
    ws = []
    for t in tokens:
        w = STRIP(t["norm"] if "norm" in t else t["form"])
        if not w:
            continue
        ws.append(f"[{w}]" if t["id"] in mark else w)
    return " ".join(ws)


def phrase(tokens, kids, k, n=5):
    """The first n words of a member's own words (its head and what it governs, less its own conj)."""
    own, st = {k}, [c for c in kids[k] if tokens[c - 1]["deprel"].split(":")[0] != "conj"]
    while st:
        d = st.pop(); own.add(d); st += [c for c in kids[d]]
    ws = [STRIP(tokens[j - 1]["norm"]) for j in sorted(own) if STRIP(tokens[j - 1]["norm"])]
    return " ".join(ws[:n]) + (" …" if len(ws) > n else "")


def stanza_view(g, p, tags):
    """The gold tokens with Stanza's own heads, labels and tags (what a BoFM question would be built from)."""
    return [dict(t, head=p["head"][i], deprel=p["deprel"][i], upos=tags[i]) for i, t in enumerate(g["tokens"])]


def questions_for(g, p, tags):
    S = stanza_view(g, p, tags)
    n = len(S)
    kids = defaultdict(list)
    for t in S:
        kids[t["head"]].append(t["id"])
    rb = lambda k: S[k - 1]["deprel"].split(":")[0]
    gold_head = {t["id"]: t["head"] for t in g["tokens"]}
    out = []
    for t in S:
        i = t["id"]
        if rb(i) != "conj" or not t["head"]:
            continue
        h = t["head"]
        # C1
        first = h
        while rb(first) == "conj" and S[first - 1]["head"]:
            first = S[first - 1]["head"]
        sibs = sorted(k for k in kids[first] if rb(k) == "conj" and k < i)
        chain_prev = h if rb(h) == "conj" else None
        prev = chain_prev or (sibs[-1] if sibs else None)
        own_subj = any(rb(k) in ("nsubj", "csubj", "expl") for k in kids[i])
        # C1 asks about members WITHOUT a subject of their own: a clause with its own subject hangs on the
        # first conjunct by UD convention, which is not a series judgment
        if prev and prev != first and not own_subj:
            out.append({"class": "C1", "member": i, "cands": {"A": first, "B": prev}, "stanza": h,
                        "A_head": STRIP(S[first - 1]["norm"]), "B_head": STRIP(S[prev - 1]["norm"]),
                        "gold": gold_head.get(i), "text": text(S, (i,)),
                        "member_words": phrase(S, kids, i), "A_words": phrase(S, kids, first), "B_words": phrase(S, kids, prev)})
        # C2
        if t["upos"] == "VERB" and not any(rb(k) in ("nsubj", "csubj", "expl") for k in kids[i]):
            verbs = [k for k in range(1, i) if S[k - 1]["upos"] == "VERB"]
            if len(verbs) >= 2:
                cands = verbs[-4:]
                if h not in cands and S[h - 1]["upos"] == "VERB":
                    cands = [h] + cands[-3:]
                out.append({"class": "C2", "member": i, "cands": {chr(65 + j): k for j, k in enumerate(cands)},
                            "stanza": h, "gold": gold_head.get(i), "text": text(S, (i,)),
                            "member_words": phrase(S, kids, i),
                            **{f"{chr(65 + j)}_head": STRIP(S[k - 1]["norm"]) for j, k in enumerate(cands)}})
    return out


def examples_pool():
    """Worked examples from the OT gold, with their gold answers (Gen 13:2 left out: a calibration item)."""
    pool = {"C1_flat": [], "C1_nested": [], "C2_near": [], "C2_far": []}
    for g in load_gold(False):
        T = g["tokens"]
        if [t["form"] for t in T][:5] == ["And", "Abram", "was", "very", "rich"]:
            continue
        kids = defaultdict(list)
        for t in T:
            kids[t["head"]].append(t["id"])
        rb = lambda k: T[k - 1]["deprel"].split(":")[0]
        if len(T) > 60:
            continue
        for t in T:
            i = t["id"]
            if rb(i) != "conj" or not t["head"]:
                continue
            h = t["head"]
            cj = sorted(k for k in kids[h] if rb(k) == "conj")
            if any(rb(k) in ("nsubj", "csubj", "expl") for k in kids[i]):
                continue                     # an own-subject clause conjunct is not a series example
            if rb(h) == "conj":
                pool["C1_nested"].append((T[i - 1]["upos"], text(T, (i,)), f"[{STRIP(T[i-1]['norm'])}] joins the member just before it, {STRIP(T[h-1]['norm'])}: a pair inside the larger list"))
            elif len(cj) >= 2 and i != cj[0]:
                pool["C1_flat"].append((T[i - 1]["upos"], text(T, (i,)), f"[{STRIP(T[i-1]['norm'])}] joins the first member, {STRIP(T[h-1]['norm'])}: one more item of the same list"))
        for u in g["units"][1:]:
            if u["con"]:
                k = u["head"]; h = T[k - 1]["head"]
                verbs = [j for j in range(1, k) if T[j - 1]["upos"] == "VERB"]
                if len(verbs) >= 2 and h in verbs:
                    near = h == verbs[-1]
                    pool["C2_near" if near else "C2_far"].append(
                        ("VERB", text(T, (k,)), f"[{STRIP(T[k-1]['norm'])}] shares the subject of {STRIP(T[h-1]['norm'])}"
                         + (" (the verb just before it)" if near else " (an earlier verb, not the nearest)")))
    return pool


def pick_examples(q, pool, rnd):
    if q["class"] == "C1":
        up = q.get("member_upos")
        a = [x for x in pool["C1_flat"] if x[0] == up]
        b = [x for x in pool["C1_nested"] if x[0] == up]
        a = a if len(a) >= 2 else pool["C1_flat"]          # too few of the same word class: the whole pool
        b = b if len(b) >= 2 else pool["C1_nested"]
        ex = rnd.sample(a, 2) + rnd.sample(b, 2)
    else:
        ex = rnd.sample(pool["C2_near"], 2) + rnd.sample(pool["C2_far"], 2)
    rnd.shuffle(ex)
    return [{"sentence": e[1], "answer": e[2]} for e in ex]


def reader_view(q):
    opts = {k: q[f"{k}_head"] + (f"  (as in: {q[k + '_words']})" if q["class"] == "C1" else "") for k in q["cands"]}
    seen = Counter()
    for k in sorted(q["cands"], key=lambda k: q["cands"][k]):     # repeated words told apart by position
        w = q[f"{k}_head"]
        if sum(q[f"{j}_head"] == w for j in q["cands"]) > 1:
            seen[w] += 1
            opts[k] = f"{opts[k]} ({['1st', '2nd', '3rd', '4th'][seen[w] - 1]} '{w}' in the sentence)"
    ask = ("Does the bracketed word join the FIRST member of its list (one more item of one flat list) or the "
           "member just BEFORE it (a pair inside the list)?" if q["class"] == "C1" else
           "The bracketed verb has no subject of its own; it continues a run of verbs that share one subject. "
           "Which earlier verb is the head of that run - the verb whose clause states the subject the bracketed "
           "verb takes over?")
    return {"id": q["id"], "class": q["class"], "sentence": q["text"], "question": ask, "options": opts,
            "examples": q["examples"]}


def prepare(out, batch, n1, n2, n_single):
    import stanza
    tagger = stanza.Pipeline("en", processors="tokenize,pos", tokenize_pretokenized=True, verbose=False,
                             download_method=None)
    parses = {}
    for ln in open(SUB / "eval/stanza-parses.jsonl", encoding="utf-8"):
        d = json.loads(ln); parses[(d["file"], d["sid"])] = d
    gs = [g for g in load_gold(True) if (g["file"], g["units"][0]["sid"]) in parses]
    gs = [g for g in gs if len(parses[(g["file"], g["units"][0]["sid"])]["head"]) == len(g["tokens"])]
    doc = tagger([[t["norm"] for t in g["tokens"]] for g in gs])
    qs = []
    for g, s in zip(gs, doc.sentences):
        tags = [w.upos for w in s.words]
        for q in questions_for(g, parses[(g["file"], g["units"][0]["sid"])], tags):
            q["member_upos"] = tags[q["member"] - 1]
            q["ref"] = g["units"][0]["sid"]
            qs.append(q)
    pool = examples_pool()
    rnd = random.Random(SEED)
    c1 = [q for q in qs if q["class"] == "C1" and q["gold"] in q["cands"].values()]
    c2 = [q for q in qs if q["class"] == "C2" and q["gold"] in q["cands"].values()]
    print(f"NT questions: C1 {sum(q['class'] == 'C1' for q in qs)} ({len(c1)} with the gold among the options), "
          f"C2 {sum(q['class'] == 'C2' for q in qs)} ({len(c2)})")
    print(f"example pool: " + ", ".join(f"{k} {len(v)}" for k, v in pool.items()))
    chosen = rnd.sample(c1, n1) + rnd.sample(c2, n2)
    rnd.shuffle(chosen)
    for k, q in enumerate(chosen, 1):
        q["id"] = f"Q{k:03d}"
        q["examples"] = pick_examples(q, pool, rnd)
    out.mkdir(parents=True, exist_ok=True)
    (out / "questions.json").write_text(json.dumps(chosen, indent=1, ensure_ascii=False), encoding="utf-8")
    (out / "batches").mkdir(exist_ok=True); (out / "singles").mkdir(exist_ok=True); (out / "answers").mkdir(exist_ok=True)
    for b in range(0, len(chosen), batch):
        (out / "batches" / f"b{b // batch + 1}.json").write_text(
            json.dumps([reader_view(q) for q in chosen[b:b + batch]], indent=1, ensure_ascii=False), encoding="utf-8")
    for q in rnd.sample(chosen, n_single):
        (out / "singles" / f"{q['id']}.json").write_text(json.dumps([reader_view(q)], indent=1, ensure_ascii=False),
                                                        encoding="utf-8")
    print(f"wrote {len(chosen)} questions, {len(list((out / 'batches').glob('*.json')))} batches, "
          f"{n_single} singles -> {out}")


def score(out):
    qs = {q["id"]: q for q in json.loads((out / "questions.json").read_text(encoding="utf-8"))}
    ans = defaultdict(dict)             # (reader, arm) -> {qid: option}
    for f in (out / "answers").glob("*.json"):
        reader, arm = f.stem.split("__")[:2]
        for a in json.loads(f.read_text(encoding="utf-8")):
            ans[(reader, arm)][a["id"]] = a.get("answer")
    def opt_head(q, o):
        return q["cands"].get(o)
    for reader in sorted({r for r, _ in ans}):
        b, s = ans.get((reader, "batch"), {}), ans.get((reader, "single"), {})
        both = [k for k in s if k in b]
        agree = sum(b[k] == s[k] for k in both)
        print(f"{reader}: batched vs single on {len(both)} questions: {agree} same ({100 * agree / max(1, len(both)):.0f}%)")
        for arm, A in (("batch", b), ("single", s)):
            right = sum(opt_head(qs[k], v) == qs[k]["gold"] for k, v in A.items() if k in qs)
            print(f"   {arm}: {right} of {len(A)} right against the gold")
        right_b = sum(opt_head(qs[k], b[k]) == qs[k]["gold"] for k in both)
        right_s = sum(opt_head(qs[k], s[k]) == qs[k]["gold"] for k in both)
        print(f"   on the paired questions: batched {right_b}, single {right_s} right of {len(both)}")
    readers = sorted({r for r, a in ans if a == "batch"})
    if len(readers) == 2:
        A, B = ans[(readers[0], "batch")], ans[(readers[1], "batch")]
        common = [k for k in A if k in B]
        agree = [k for k in common if A[k] == B[k] and A[k] in qs[k]["cands"]]
        for cls in ("C1", "C2"):
            ks = [k for k in common if qs[k]["class"] == cls]
            ag = [k for k in agree if qs[k]["class"] == cls]
            fixed = sum(1 for k in ag if qs[k]["stanza"] != qs[k]["gold"] and opt_head(qs[k], A[k]) == qs[k]["gold"])
            broke = sum(1 for k in ag if qs[k]["stanza"] == qs[k]["gold"] and opt_head(qs[k], A[k]) != qs[k]["gold"])
            st_wrong = sum(1 for k in ks if qs[k]["stanza"] != qs[k]["gold"])
            print(f"{cls}: {len(ks)} questions (Stanza wrong on {st_wrong}); readers agree on {len(ag)} "
                  f"({100 * len(ag) / max(1, len(ks)):.0f}%); of the agreed: fixed {fixed}, broke {broke}")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    cmd, out = sys.argv[1], Path(sys.argv[2])
    arg = lambda k, d: int(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
    if cmd == "prepare":
        prepare(out, arg("--batch", 20), arg("--n1", 50), arg("--n2", 50), arg("--single", 20))
    else:
        score(out)
