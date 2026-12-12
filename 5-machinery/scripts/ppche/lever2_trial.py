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
FORMAT2 = False                     # m115's fixed format: Stanza's own call always offered; "none of these: name the word"
EXCLUDE = set()                     # calibration sentences (bracketed text) kept out of the example pool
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
                if h not in cands and (S[h - 1]["upos"] == "VERB" or FORMAT2):
                    cands = [h] + cands[-3:]     # FORMAT2: Stanza's own call is always an option (m115)
                cands = sorted(cands) if FORMAT2 else cands
                out.append({"class": "C2", "member": i, "cands": {chr(65 + j): k for j, k in enumerate(cands)},
                            "stanza": h, "gold": gold_head.get(i), "text": text(S, (i,)),
                            "member_words": phrase(S, kids, i),
                            **{f"{chr(65 + j)}_head": STRIP(S[k - 1]["norm"]) for j, k in enumerate(cands)}})
    if FORMAT2:
        forms = [STRIP(x["norm"]) for x in S]
        for q in out:
            q["forms"] = forms
    return out


def examples_pool():
    """Worked examples from the OT gold, with their gold answers (Gen 13:2 left out: a calibration item)."""
    pool = {"C1_flat": [], "C1_nested": [], "C2_near": [], "C2_far": []}
    for g in load_gold(False):
        T = g["tokens"]
        if [t["form"] for t in T][:5] == ["And", "Abram", "was", "very", "rich"]:
            continue
        if EXCLUDE and text(T) in {re.sub(r"[\[\]]", "", e) for e in EXCLUDE}:
            continue                         # a calibration item is never an example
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
    if FORMAT2:
        opts["N"] = "none of these"
        ask += (' If none of the options is right, answer "N:" followed by the right word itself, exactly as it '
                'appears in the sentence (for example "N:went"). If you cannot tell, answer "unsure".')
    return {"id": q["id"], "class": q["class"], "sentence": q["text"], "question": ask, "options": opts,
            "examples": q["examples"]}


def resolve(q, a):
    """FORMAT2: the token a reader's answer names - an option letter, or "N:<word>" resolved to that word in
    the sentence (the nearest occurrence before the bracketed word; else the nearest after). None = unsure."""
    if a in q["cands"]:
        return q["cands"][a]
    if isinstance(a, str) and a.upper().startswith("N:"):
        w = STRIP(a[2:].strip()).lower()
        ids = [k for k, f in enumerate(q.get("forms", []), 1) if f.lower() == w and k != q["member"]]
        before = [k for k in ids if k < q["member"]]
        return max(before) if before else (min(ids) if ids else None)
    return None


def outcome(q, heads):
    """One question's outcome from the two readers' resolved heads (m115 scoring): disagree (or unsure),
    agree with Stanza, fixed (wrong to right), broke (right to wrong), churn (wrong to another wrong)."""
    if None in heads or len(set(heads)) != 1:
        return "disagree or unsure"
    h = heads[0]
    if h == q["stanza"]:
        return "agree with Stanza"
    if h == q["gold"]:
        return "fixed"
    return "broke" if q["stanza"] == q["gold"] else "churn"


def calibrate2():
    """m23 for the m115 format: a scripted churn answer is churn, a named gold word is fixed, a named word
    absent from the sentence is unsure, and the old C2 builder's known miss now offers Stanza's call."""
    q = {"member": 6, "cands": {"A": 2, "B": 4}, "stanza": 2, "gold": 5,
         "forms": ["And", "he", "came", "and", "went", "said"]}
    assert outcome(q, [resolve(q, "B")] * 2) == "churn", "calibration: a scripted wrong-to-wrong change must be churn"
    assert outcome(q, [resolve(q, "N:went")] * 2) == "fixed", "calibration: naming the gold word must be fixed"
    assert resolve(q, "N:Pharaoh") is None, "calibration: a named word not in the sentence must be unsure"
    assert outcome(q, [resolve(q, "A"), resolve(q, "B")]) == "disagree or unsure"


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


E2_HELD = ("hayward-1612-e2", "hooker-a-1614-e2", "hooker-b-1614-e2", "smith-1591-e2", "stow-1580-e2")
# the PPCEME e2 sermons (Hooker, Smith) and histories (Hayward, Stow), by the corpus's own genre field


def _questions(gs, parses, tagger):
    key = lambda g: (g["file"], g["units"][0]["sid"])
    gs = [g for g in gs if key(g) in parses and len(parses[key(g)]["head"]) == len(g["tokens"])]
    doc = tagger([[t["norm"] for t in g["tokens"]] for g in gs])
    qs = []
    for g, s in zip(gs, doc.sentences):
        tags = [w.upos for w in s.words]
        for q in questions_for(g, parses[key(g)], tags):
            q["member_upos"] = tags[q["member"] - 1]
            q["ref"] = f"{g['file']}:{g['units'][0]['sid']}"
            q["offered"] = q["gold"] in q["cands"].values()
            qs.append(q)
    return qs


def _gold(pred):
    out = []
    for f in sorted(SUB.glob("gold/*.jsonl")):
        if pred(f.name):
            out += [json.loads(l) for l in open(f, encoding="utf-8")]
    return out


def prepare_full(out, per_call):
    """The held-out trial (m111 (b); atu-method's go on 733b8e8): EVERY NT question - those whose options
    miss the gold answer kept and marked, scored as their own row - plus every question from the PPCEME
    e2 sermons and histories, two calibration items blind in every call, per_call questions a call."""
    import stanza
    tagger = stanza.Pipeline("en", processors="tokenize,pos", tokenize_pretokenized=True, verbose=False,
                             download_method=None)
    parses = {}
    for ln in open(SUB / "eval/stanza-parses.jsonl", encoding="utf-8"):
        d = json.loads(ln); parses[(d["file"], d["sid"])] = d
    nt = _questions(load_gold(True), parses, tagger)
    e2 = _questions(_gold(lambda n: any(s in n for s in E2_HELD)), parses, tagger)
    if FORMAT2:
        calibrate2()
        c2 = [q for q in nt if q["class"] == "C2"]
        assert all(q["stanza"] in q["cands"].values() for q in c2), "calibration: FORMAT2 must always offer Stanza's call"
        known = [q for q in c2 if q["ref"].endswith("20J.1000") and q["member"] == 36]
        assert known and known[0]["stanza"] == 33 and 33 in known[0]["cands"].values(),             "calibration: John 20:27's C2 question (Stanza's call 33, unoffered in the m111 trial) must offer it"
    for q in nt:
        q["set"] = "nt"
    for q in e2:
        q["set"] = "e2"
    # calibration (as a70; design s.4): Gen 13:2 "in cattell, in siluer, and in gold" must come back flat;
    # one OT item the gold marks nested must come back nested. Both kept out of the example pool.
    # Calibration tests the reader, not the parse: built from the GOLD tree's own shape (Stanza hangs Gen
    # 13:2's "siluer" on "rich", so its view asks no series question there).
    ot = []
    for g in load_gold(False):
        T = g["tokens"]
        if len(T) > 40:
            continue
        gv = {"head": [t["head"] for t in T], "deprel": [t["deprel"] for t in T]}
        for q in questions_for(g, gv, [t["upos"] for t in T]):
            q["member_upos"] = T[q["member"] - 1]["upos"]
            q["ref"] = f"{g['file']}:{g['units'][0]['sid']}"
            q["offered"] = True
            ot.append(q)
    flat = [q for q in ot if q["class"] == "C1" and q["text"].startswith("And Abram was very rich") and "[gold]" in q["text"]]
    assert flat and flat[0]["gold"] == flat[0]["cands"]["A"], "calibration: Gen 13:2 'gold' must be a flat-list item"
    nested = sorted((q for q in ot if q["class"] == "C1" and q["gold"] == q["cands"]["B"]
                     and len(q["text"].split()) < 30), key=lambda q: q["ref"])
    assert nested, "calibration: no nested OT item"
    cal = [flat[0], random.Random(SEED).choice(nested)]
    EXCLUDE.update(c["text"] for c in cal)
    pool = examples_pool()
    rnd = random.Random(SEED)
    test = nt + e2
    rnd.shuffle(test)
    for k, q in enumerate(test, 1):
        q["id"] = f"T{k:04d}"
        q["examples"] = pick_examples(q, pool, rnd)
    n = per_call - len(cal)
    out.mkdir(parents=True, exist_ok=True)
    (out / "batches").mkdir(exist_ok=True); (out / "answers").mkdir(exist_ok=True)
    allq = list(test)
    for b in range(0, len(test), n):
        chunk = test[b:b + n]
        bno = b // n + 1
        for j, c in enumerate(cal):
            cq = dict(c, id=f"K{bno:03d}{'ab'[j]}", set="cal", batch=bno, examples=pick_examples(c, pool, rnd))
            chunk = chunk + [cq]; allq.append(cq)
        rnd.shuffle(chunk)
        for q in chunk:
            q["batch"] = bno
        (out / "batches" / f"b{bno:03d}.json").write_text(
            json.dumps([reader_view(q) for q in chunk], indent=1, ensure_ascii=False), encoding="utf-8")
    (out / "questions.json").write_text(json.dumps(allq, indent=1, ensure_ascii=False), encoding="utf-8")
    cnt = Counter((q["set"], q["class"], q["offered"]) for q in test)
    print("held-out questions (set, class, gold offered): " + ", ".join(f"{k}: {v}" for k, v in sorted(cnt.items())))
    print(f"wrote {len(list((out / 'batches').glob('*.json')))} calls of {per_call} ({n} test + {len(cal)} calibration) -> {out}")


def score_full(out):
    qs = {q["id"]: q for q in json.loads((out / "questions.json").read_text(encoding="utf-8"))}
    ans = defaultdict(dict)                 # reader -> {qid: (option, why)}
    for f in (out / "answers").glob("*.json"):
        reader = f.stem.split("__")[0]
        for a in json.loads(f.read_text(encoding="utf-8")):
            ans[reader][a["id"]] = (a.get("answer"), a.get("why", ""))
    readers = sorted(ans)
    head = lambda q, o: q["cands"].get(o)
    # calibration: a reader's call that misses either calibration item is not counted (as a70)
    dropped = defaultdict(set)
    for r in readers:
        for k, q in qs.items():
            if q["set"] == "cal" and k in ans[r] and head(q, ans[r][k][0]) != q["gold"]:
                dropped[r].add(q["batch"])
        nb = len({q["batch"] for q in qs.values()})
        print(f"{r}: calibration missed in {len(dropped[r])} of {nb} calls (those calls not counted)")
    usable = lambda r, k: k in ans[r] and qs[k]["batch"] not in dropped[r]
    print("\n| set | class | questions (gold offered) | Stanza wrong | readers agree | fixed | broke | fixed:broke | coverage |")
    print("|---|---|---|---|---|---|---|---|---|")
    res = {}
    for st in ("nt", "e2"):
        for cls in ("C1", "C2"):
            ks = [k for k, q in qs.items() if q["set"] == st and q["class"] == cls and q["offered"]
                  and all(usable(r, k) for r in readers)]
            ag = [k for k in ks if len({ans[r][k][0] for r in readers}) == 1 and ans[readers[0]][k][0] in qs[k]["cands"]]
            sw = [k for k in ks if qs[k]["stanza"] != qs[k]["gold"]]
            fx = sum(1 for k in ag if qs[k]["stanza"] != qs[k]["gold"] and head(qs[k], ans[readers[0]][k][0]) == qs[k]["gold"])
            br = sum(1 for k in ag if qs[k]["stanza"] == qs[k]["gold"] and head(qs[k], ans[readers[0]][k][0]) != qs[k]["gold"])
            res[(st, cls)] = (len(ks), len(ag), fx, br, len(sw))
            ratio = f"{fx}:{br}" + (f" ({fx / br:.1f})" if br else "")
            print(f"| {st} | {cls} | {len(ks)} | {len(sw)} | {len(ag)} ({100 * len(ag) / max(1, len(ks)):.0f}%) | {fx} | {br} | {ratio} | "
                  f"{100 * fx / max(1, len(sw)):.0f}% |")
    # questions whose options miss the gold answer: their own row, not-fixed against the gate
    print("\nOptions miss the gold answer (scored not-fixed, not reader error):")
    NONE = re.compile(r"\b(none|neither|not (among|offered|listed|one of)|no option|missing)\b", re.I)
    for st in ("nt", "e2"):
        for cls in ("C1", "C2"):
            ks = [k for k, q in qs.items() if q["set"] == st and q["class"] == cls and not q["offered"]]
            tot = len([k for k, q in qs.items() if q["set"] == st and q["class"] == cls])
            line = []
            for r in readers:
                c = Counter()
                for k in ks:
                    if not usable(r, k):
                        continue
                    o, why = ans[r][k]
                    c["unsure" if o not in qs[k]["cands"] else "said gold not offered" if NONE.search(why or "") else "least-bad"] += 1
                line.append(f"{r} " + ", ".join(f"{a} {b}" for a, b in sorted(c.items())))
            print(f"- {st} {cls}: {len(ks)} of {tot} ({100 * len(ks) / max(1, tot):.0f}%); " + "; ".join(line))
    print("\nGate per class (fixed:broke >= 3:1 on agreed; agreement >= 85%; e2 not net negative):")
    for cls in ("C1", "C2"):
        n, a, fx, br, sw = res[("nt", cls)]
        _, _, efx, ebr, _ = res[("e2", cls)]
        ok = fx >= 3 * br and a >= 0.85 * n and efx >= ebr
        print(f"- {cls}: {'PASS' if ok else 'FAIL'} (NT {fx}:{br}, agreement {100 * a / max(1, n):.0f}%; e2 {efx}:{ebr})")


def _calibration_items():
    """Gen 13:2 (flat) and Gen 4:1 (nested), built from the gold tree; kept out of the example pool."""
    ot = []
    for g in load_gold(False):
        T = g["tokens"]
        if len(T) > 40:
            continue
        gv = {"head": [t["head"] for t in T], "deprel": [t["deprel"] for t in T]}
        for q in questions_for(g, gv, [t["upos"] for t in T]):
            q["member_upos"] = T[q["member"] - 1]["upos"]
            q["ref"] = f"{g['file']}:{g['units'][0]['sid']}"
            q["offered"] = True
            ot.append(q)
    flat = [q for q in ot if q["class"] == "C1" and q["text"].startswith("And Abram was very rich") and "[gold]" in q["text"]]
    assert flat and flat[0]["gold"] == flat[0]["cands"]["A"], "calibration: Gen 13:2 'gold' must be a flat-list item"
    nested = sorted((q for q in ot if q["class"] == "C1" and q["gold"] == q["cands"]["B"]
                     and len(q["text"].split()) < 30), key=lambda q: q["ref"])
    cal = [flat[0], random.Random(SEED).choice(nested)]
    EXCLUDE.update(c["text"] for c in cal)
    return cal


def iter_bofm_sentences():
    """(book, chapter, verse, sentence index, tokens) of the Book of Mormon's own parse, as seam_sim reads it (parse_book plus the a61
    overlay), in corpus order; a sentence whose token ids are not 1..n is skipped. Shared by prepare_bofm (C2) and the C5/C6a driver."""
    import io, contextlib
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import bofm_generate as gen, seam_sim as ss
    for book in gen.BOOKFILE:
        with contextlib.redirect_stderr(io.StringIO()):
            parsed = gen.parse_book(book)
        ss.apply_a61(book, parsed)
        for (c, v), sents in sorted(parsed.items()):
            for si, snt in enumerate(sents):
                toks = [t for t in snt if str(t.id).isdigit()]
                if [int(t.id) for t in toks] != list(range(1, len(toks) + 1)):
                    continue
                yield book, c, v, si, toks

def prepare_bofm(out, per_call, classes=("C2",)):
    """m115 (a): a class that passed the held-out gate, asked of the Book of Mormon's own parse (the
    edition's v0-cache-conllu with the a61 overlay, as seam_sim reads it), in the m115 format, 18 + 2
    calibration a call. No gold: the answers become a PROPOSED overlay (overlay-bofm), audited by
    atu-method before anything enters v0-cache."""
    calibrate2()
    cal = _calibration_items()
    pool = examples_pool()
    rnd = random.Random(SEED)
    qs = []
    for book, c, v, si, toks in iter_bofm_sentences():
        g = {"tokens": [{"id": int(t.id), "form": t.form, "norm": t.form, "head": int(t.head or 0)} for t in toks]}
        pv = {"head": [int(t.head or 0) for t in toks], "deprel": [t.deprel or "" for t in toks]}
        for q in questions_for(g, pv, [t.upos for t in toks]):
            if q["class"] not in classes:
                continue
            q["member_upos"] = toks[q["member"] - 1].upos
            q["bofm"] = {"case": f"{book} {c}:{v}", "sent": si, "id": q["member"], "form": toks[q["member"] - 1].form}
            q["gold"] = None; q["offered"] = None; q["set"] = "bofm"
            qs.append(q)
    assert all(q["stanza"] in q["cands"].values() for q in qs if q["class"] == "C2"), "calibration: Stanza's call always offered"
    for k, q in enumerate(qs, 1):
        q["id"] = f"B{k:05d}"
        q["examples"] = pick_examples(q, pool, rnd)
    rnd.shuffle(qs)
    n = per_call - len(cal)
    out.mkdir(parents=True, exist_ok=True)
    (out / "batches").mkdir(exist_ok=True); (out / "answers").mkdir(exist_ok=True)
    allq = list(qs)
    for b in range(0, len(qs), n):
        bno = b // n + 1
        chunk = qs[b:b + n]
        for j, c in enumerate(cal):
            cq = dict(c, id=f"K{bno:03d}{'ab'[j]}", set="cal", examples=pick_examples(c, pool, rnd))
            chunk = chunk + [cq]; allq.append(cq)
        rnd.shuffle(chunk)
        for q in chunk:
            q["batch"] = bno
        (out / "batches" / f"b{bno:03d}.json").write_text(
            json.dumps([reader_view(q) for q in chunk], indent=1, ensure_ascii=False), encoding="utf-8")
    (out / "questions.json").write_text(json.dumps(allq, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"BoFM questions: {Counter(q['class'] for q in qs)}; {len(list((out / 'batches').glob('*.json')))} calls of "
          f"{per_call} ({n} + {len(cal)} calibration) -> {out}")


def overlay_bofm(out):
    """The proposed overlay: every BoFM question both readers (calibration passed) resolve to the same
    head, different from the parse's. Written to <out>/proposed-overlay.json in the a61 overlay's shape."""
    qs = {q["id"]: q for q in json.loads((out / "questions.json").read_text(encoding="utf-8"))}
    ans = defaultdict(dict)
    for f in (out / "answers").glob("*.json"):
        for a in json.loads(f.read_text(encoding="utf-8")):
            ans[f.stem.split("__")[0]][a["id"]] = a.get("answer")
    R = sorted(ans)
    dropped = defaultdict(set)
    for r in R:
        for k, q in qs.items():
            if q["set"] == "cal" and resolve(q, ans[r].get(k)) != q["gold"]:
                dropped[r].add(q["batch"])
        print(f"{r}: calibration missed in {len(dropped[r])} calls (not counted)")
    tally, corr = Counter(), []
    for k, q in qs.items():
        if q["set"] != "bofm":
            continue
        if any(q["batch"] in dropped[r] or k not in ans[r] for r in R):
            tally["not counted (calibration or missing)"] += 1; continue
        hs = [resolve(q, ans[r][k]) for r in R]
        if None in hs or len(set(hs)) != 1:
            tally["disagree or unsure"] += 1
        elif hs[0] == q["stanza"]:
            tally["agree with the parse"] += 1
        else:
            tally["proposed change"] += 1
            corr.append(dict(q["bofm"], head=hs[0], deprel="conj", was=q["stanza"], question=k))
    (out / "proposed-overlay.json").write_text(json.dumps(
        {"about": "m115 (a) lever-2 C2 on the BoFM parse: changes both readers agreed on - PROPOSED, not applied; "
                  "atu-method's two-lens audit decides", "corrections": corr}, indent=1, ensure_ascii=False), encoding="utf-8")
    print(dict(tally)); print(f"{len(corr)} proposed corrections -> {out / 'proposed-overlay.json'}")


def score_full2(out):
    """m115 scoring: options resolved (a letter, or a named word), churn and broke both against fixed."""
    calibrate2()
    qs = {q["id"]: q for q in json.loads((out / "questions.json").read_text(encoding="utf-8"))}
    ans = defaultdict(dict)
    for f in (out / "answers").glob("*.json"):
        for a in json.loads(f.read_text(encoding="utf-8")):
            ans[f.stem.split("__")[0]][a["id"]] = a.get("answer")
    R = sorted(ans)
    dropped = defaultdict(set)
    for r in R:
        for k, q in qs.items():
            if q["set"] == "cal" and resolve(q, ans[r].get(k)) != q["gold"]:
                dropped[r].add(q["batch"])
        print(f"{r}: calibration missed in {len(dropped[r])} calls (not counted)")
    cols = ["agree with Stanza", "fixed", "broke", "churn", "disagree or unsure"]
    print("\n| set | class | questions | " + " | ".join(cols) + " | fixed : (broke + churn) |")
    print("|---|---|---|" + "---|" * len(cols) + "---|")
    res = {}
    for st in ("nt", "e2"):
        for cl in ("C1", "C2"):
            c = Counter()
            for k, q in qs.items():
                if q["set"] == st and q["class"] == cl and all(k in ans[r] and q["batch"] not in dropped[r] for r in R):
                    c[outcome(q, [resolve(q, ans[r][k]) for r in R])] += 1
            res[(st, cl)] = c
            n = sum(c.values())
            print(f"| {st} | {cl} | {n} | " + " | ".join(str(c[x]) for x in cols) + f" | {c['fixed']} : {c['broke'] + c['churn']} |")
    print("\nGate per class (fixed >= 3 x (broke + churn); agreement >= 85%; e2 fixed >= broke + churn):")
    for cl in ("C1", "C2"):
        c, e = res[("nt", cl)], res[("e2", cl)]
        n = sum(c.values()); agree = n - c["disagree or unsure"]
        ok = c["fixed"] >= 3 * (c["broke"] + c["churn"]) and agree >= 0.85 * n and e["fixed"] >= e["broke"] + e["churn"]
        print(f"- {cl}: {'PASS' if ok else 'FAIL'}")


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
    elif cmd == "full":
        prepare_full(out, arg("--batch", 20))
    elif cmd == "score-full":
        score_full(out)
    elif cmd == "full2":                 # m115's fixed format (no reader runs until Stan rules m115)
        FORMAT2 = True
        prepare_full(out, arg("--batch", 20))
    elif cmd == "bofm":                  # m115 (a): a passing class on the BoFM parse (C2)
        FORMAT2 = True
        prepare_bofm(out, arg("--batch", 20))
    elif cmd == "overlay-bofm":
        FORMAT2 = True
        overlay_bofm(out)
    elif cmd == "score-full2":
        FORMAT2 = True
        score_full2(out)
    else:
        score(out)
