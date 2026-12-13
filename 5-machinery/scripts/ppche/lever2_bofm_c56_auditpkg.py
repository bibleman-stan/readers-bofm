"""Audit package for the m173 (a) silver label candidates (complement-wh sub-classes A and B), built for atu-method's two line-blind lenses.

    lever2_bofm_c56_auditpkg.py <design-folder>

Writes to <design-folder>/auditpkg (private, never a repo): audit-items.json (items and planted calibration items, mixed and unlabelled, opaque ids),
README.md, audit-key.json (which are real / planted / judged; NOT for the lenses), hashes.txt.
Item fields (and nothing else): id, text (the sentence as the readers saw it, the marker in brackets), clause (the focal clause words), marker, parse_label
(the parse's current deprel for the clause head), candidate (A: free relative; B: acl:relcl on <antecedent noun>).
Real items: sub-class A = both-differ -soever/whoso items; B = both-differ which/whom/who items (the brief's 29). Planted: >=20 per sub-class, must-find
(true relatives / free relatives drawn from the BoM parse whose label is known, shown with the parse label degraded to what the engine would have to correct;
flagged in the key) and must-not (verb-before which/who items where readers and parse agreed; -soever after a noun in a true relative, hand-built and flagged
constructed; and items the audit should reject). Never writes the parse, cache, overrides or baseline.
"""
import sys, json, random, hashlib, collections
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent.parent / "parse"))
import lever2_bofm_c56_pilot as P  # noqa: E402

SEED = "auditpkg-2026-12-12"
SOEVER = {"whosoever", "whoso", "whatsoever", "whomsoever"}
NOUNISH = {"NOUN", "PROPN"}
BOOKS_RAW = Path(r"C:\Users\bibleman\repos\readers-bofm\data\parses\v0-cache")


def mk_text(S, lo, hi, mark):
    out = []
    for i, t in enumerate(S, 1):
        if t["upos"] == "PUNCT":
            continue
        w = t["norm"]
        out.append(f"[{w}]" if i == mark else w)
    return " ".join(out)


def clause_of(S, lo, hi):
    return " ".join(t["norm"] for t in S[lo - 1:hi] if t["upos"] != "PUNCT")


def own_span(S, mark):
    """the wh-clause's own words (m173 audit, round 2): from the marker through the own dependents of the first VERB (not AUX) at or after the marker;
    the subtrees of that verb's conj and parataxis children (a following coordinated clause) and everything outside the marker's clause are left out;
    the matrix predicate is never included. Returns (lo, hi) 1-based, or None when there is no verb after the marker."""
    m = S[mark - 1]
    v = next((t for t in S[mark - 1:] if t["upos"] == "VERB"), None)
    if v is None:
        return None
    def sub(root):
        ids = {root}
        grew = True
        while grew:
            grew = False
            for c in S:
                if c["head"] in ids and c["id"] not in ids:
                    ids.add(c["id"]); grew = True
        return ids
    keep = sub(v["id"])
    for c in S:
        if c["head"] == v["id"] and c["deprel"] in ("conj", "parataxis"):
            keep -= sub(c["id"])
    keep |= sub(m["id"]) - {x["id"] for x in S if x["id"] < m["id"] and x["id"] not in sub(m["id"])}
    keep = {i for i in keep if i >= m["id"]}
    return m["id"], max(keep)


SPEECH_COG = {"say", "know", "suppose", "think", "believe", "tell", "declare", "ask", "see", "hear", "perceive", "learn", "behold", "find", "understand", "remember"}


def embedded(S, mark):
    """is the marker's own verb a complement clause of a matrix verb? -> (flag text, intended head text)"""
    m = S[mark - 1]
    v = S[m["head"] - 1] if m["head"] else None
    if v is None or v["upos"] not in ("VERB", "AUX"):
        return "no (the marker's head is not a verb)", None
    if v["deprel"] in ("ccomp", "xcomp", "csubj") and v["head"]:
        g = S[v["head"] - 1]
        kind = "say/know/suppose-type" if (g["lemma"] or "").lower() in SPEECH_COG else "other matrix verb"
        return f"yes: under '{g['norm']}' ({kind})", v["norm"]
    return "no", v["norm"]


def antecedent(S, lo):
    j = lo - 2
    while j >= 0 and S[j]["upos"] == "PUNCT":
        j -= 1
    if j < 0:
        return None, "sentence-initial"
    t = S[j]
    return (t["norm"] if t["upos"] in NOUNISH else None), t["upos"]


def main(design):
    design = Path(design)
    run = design / "pilot"
    L = P.libs(); lt = L["lt"]
    idmap = json.loads((run / "idmap.json").read_text(encoding="utf-8"))
    items = {r["id"]: r for r in json.loads((design / "brief" / "cwh-items.json").read_text(encoding="utf-8"))}
    qs = {q["id"]: q for s in ("pilot", "full") for q in json.loads((run / f"{s}-questions.json").read_text(encoding="utf-8")) if q["id"] in items}
    need = {"|".join(idmap[i].split("|")[:4]) for i in items}
    views, allsent = {}, []
    for book, ch, v, si, t in lt.iter_bofm_sentences():
        S = L["d"].view(t)
        allsent.append((book, ch, v, si, S))
        k = f"{book}|{ch}|{v}|{si}"
        if k in need:
            views[k] = S
    rows, key = [], {}
    rng = random.Random(SEED)
    usedtext = set()

    def add(sub, kind, text, clause, marker, parse_label, candidate, extra=None):
        rows.append({"sub": sub, "kind": kind, "text": text, "clause": clause, "marker": marker, "parse_label": parse_label, "candidate": candidate, "extra": extra or {}})

    # --- real items
    realB_noant = 0
    for i, r in items.items():
        if r["outcome"] != "differ_both":
            continue
        sub = "A" if r["marker"] in SOEVER else ("B" if r["marker"] in ("which", "whom", "who") else None)
        if not sub:
            continue
        q = qs[i]
        S = views["|".join(idmap[i].split("|")[:4])]
        text = mk_text(S, q["lo"], q["hi"], q["mark"][0])
        if sub == "A":
            cand = "free relative"
        else:
            ant, up = antecedent(S, q["lo"])
            if ant is None:
                realB_noant += 1
                cand = f"acl:relcl on the word before the clause ({up}, not a noun)"
            else:
                cand = f"acl:relcl on '{ant}'"
        sp_ = own_span(S, q["mark"][0]) if sub == "A" else None
        cl_ = clause_of(S, sp_[0], sp_[1]) if sp_ else clause_of(S, q["lo"], q["hi"])
        emb_, eh_ = embedded(S, q["mark"][0])
        add(sub, "real", text, cl_, q["rel_word"], S[q["head"] - 1]["deprel"], cand,
            {"q": i, "judged": r["judged"], "stan_side": r["stan_side"], "outcome": r["outcome"], "embedded": emb_, "intended_head": eh_})
        usedtext.add(text)
    nreal = collections.Counter(r["sub"] for r in rows)
    print("real:", dict(nreal), "B without a noun antecedent:", realB_noant)

    # --- planted must-find B: true relatives (parse says acl:relcl on a noun, marker which/whom/who a direct dependent), label degraded to ccomp
    raw_ok = []
    for book, ch, v, si, S in allsent:
        for ti, t in enumerate(S, 1):
            if t["deprel"] == "acl:relcl" and t["head"] and S[t["head"] - 1]["upos"] in NOUNISH and t["head"] < ti:
                m = [c for c in S if c["head"] == ti and c["norm"].lower() in ("which", "whom", "who") and c["id"] < t["id"] and c["id"] > t["head"]]
                if m:
                    lo = t["head"] + 1
                    raw_ok.append((book, ch, v, si, S, ti, lo, m[0]))
    rng.shuffle(raw_ok)
    print("true-relative pool (B must-find):", len(raw_ok))
    plantB = []
    for book, ch, v, si, S, ti, lo, m in raw_ok:
        # clause span: from the marker's position to the head's subtree end (last dependent id)
        sub_ids = {ti}
        changed = True
        while changed:
            changed = False
            for c in S:
                if c["head"] in sub_ids and c["id"] not in sub_ids:
                    sub_ids.add(c["id"]); changed = True
        a, b = min(sub_ids | {m["id"]}), max(sub_ids)
        if b - a < 3 or b - a > 22:
            continue
        text = mk_text(S, a, b, m["id"])
        if text in usedtext or len(text.split()) > 60:
            continue
        ant = S[S[ti - 1]["head"] - 1]["norm"]
        plantB.append(("B", "must-find", text, clause_of(S, a, b), m["norm"], "ccomp", f"acl:relcl on '{ant}'", {"source": "BoM parse acl:relcl on a noun", "label_degraded": True, "embedded": embedded(S, m["id"])[0], "intended_head": embedded(S, m["id"])[1]}))
        usedtext.add(text)
        if len(plantB) >= 20:
            break
    # --- planted must-find A: -soever / whoso clauses the parse already calls relative or does not appear in the cell
    plantA = []
    cellkeys = set(views)
    for book, ch, v, si, S in allsent:
        k = f"{book}|{ch}|{v}|{si}"
        if k in cellkeys:
            continue
        for ti, t in enumerate(S, 1):
            if t["norm"].lower() in SOEVER and t["upos"] in ("PRON", "DET"):
                hid = t["head"]
                if not hid or hid > len(S):
                    continue
                hh = S[hid - 1]
                sub_ids = {hid}
                changed = True
                while changed:
                    changed = False
                    for c in S:
                        if c["head"] in sub_ids and c["id"] not in sub_ids:
                            sub_ids.add(c["id"]); changed = True
                sp_ = own_span(S, ti)
                if sp_ is None:
                    continue
                a, b = sp_
                if b - a < 3 or b - a > 22:
                    continue
                text = mk_text(S, a, b, ti)
                if text in usedtext:
                    continue
                plantA.append(("A", "must-find", text, clause_of(S, a, b), t["norm"], hh["deprel"], "free relative", {"source": "-soever clause outside the asked cell", "label_degraded": False}))
                usedtext.add(text)
                break
    rng.shuffle(plantA)
    print("A must-find pool (-soever clauses outside the cell):", len(plantA))
    plantA = plantA[:20]
    # --- must-not B: verb-before which/who where readers and parse agreed (agree_both items of the cell)
    mustnotB = []
    for i, r in items.items():
        if r["outcome"] == "agree_both" and r["marker"] in ("which", "whom", "who", "whose") and r["prev_upos"] in ("VERB", "PRON", "ADV", "PART", "SCONJ"):
            q = qs[i]
            S = views["|".join(idmap[i].split("|")[:4])]
            text = mk_text(S, q["lo"], q["hi"], q["mark"][0])
            ant, up = antecedent(S, q["lo"])
            mustnotB.append(("B", "must-not", text, clause_of(S, q["lo"], q["hi"]), q["rel_word"], S[q["head"] - 1]["deprel"],
                             f"acl:relcl on the word before the clause ({up}, not a noun)" if ant is None else f"acl:relcl on '{ant}'",
                             {"source": "cell item, readers and parse agree", "prev_upos": up, "embedded": embedded(S, q["mark"][0])[0], "intended_head": embedded(S, q["mark"][0])[1]}))
    # constructed verb-before embedded questions (complement, not relative): hand-built, flagged, to bring the must-not set to 20
    cb = [("and he knew not {w} he had sent", "whom"), ("and they could not tell {w} had done it", "who"), ("and I asked {w} of the men had come", "which"),
          ("and he saw {w} the king had chosen", "whom"), ("and the people knew {w} he had spoken", "which"), ("and I desired to know {w} had been slain", "who"),
          ("and they said unto him {w} of us shall go", "which"), ("and he wist not {w} had taken it", "who"), ("and they asked {w} he had seen", "whom"),
          ("and I know {w} of the books is true", "which"), ("and he did not say {w} had spoken", "who"), ("and the king inquired {w} they had slain", "whom"),
          ("and we could not discern {w} of them was chief", "which")]
    for tmpl, w in cb:
        words = tmpl.format(w=w).split(); mi = words.index(w) + 1
        txt = " ".join(f"[{x}]" if j == mi else x for j, x in enumerate(words, 1))
        mustnotB.append(("B", "must-not", txt, " ".join(words[mi - 1:]), w, "ccomp", f"acl:relcl on '{words[mi - 2]}'" if False else f"acl:relcl on the word before the clause (VERB, not a noun)", {"source": "hand-built, constructed", "constructed": True, "embedded": f"yes: under '{words[mi - 2]}' (say/know/suppose-type)", "intended_head": None}))
    print("must-not B pool:", len(mustnotB))
    plantB += mustnotB
    rng.shuffle(plantB)
    # --- must-not A: constructed -soever after a noun in a true relative (hand-built, flagged), and constructed items to reject
    nouns = [("the man", "was a righteous man"), ("the people", "came unto the river"), ("the things", "were written in the book"),
             ("the land", "was a land of promise"), ("the servants", "did labor in the field"), ("the words", "were spoken by the prophet"),
             ("the house", "stood upon the hill"), ("the king", "ruled over the people"), ("the city", "was built by the people"),
             ("the commandments", "were given unto them")]
    constructed = []
    for n, rest in nouns:
        for w, nm in (("whosoever", "the Lord"), ("whatsoever", "the Lord")):
            pass
    forms = [
        ("and he went unto the man whosoever {r}", "whosoever", "the man", "a -soever word after a noun"),
        ("and I spake unto the people whosoever {r}", "whosoever", "the people", "a -soever word after a noun"),
        ("and they did gather the things whatsoever {r}", "whatsoever", "the things", "a -soever word after a noun"),
        ("and he gave unto the servants whomsoever {r}", "whomsoever", "the servants", "a -soever word after a noun"),
        ("and he took of the land whatsoever {r}", "whatsoever", "the land", "a -soever word after a noun"),
    ]
    tails = ["he had chosen", "I have commanded", "the king did send", "was in the city", "they had seen", "the Lord had prepared",
             "we had found", "he did know", "ye have heard", "had come out of Jerusalem"]
    k = 0
    for f, w, nn, why in forms:
        for tl in tails[:4]:
            txt = f.format(r=tl)
            words = txt.split(); mi = words.index(w) + 1
            text = " ".join(f"[{x}]" if j == mi else x for j, x in enumerate(words, 1))
            cl = " ".join(words[mi - 1:])
            constructed.append(("A", "must-not", text, cl, w, "acl:relcl", "free relative", {"source": "hand-built, constructed", "why": why, "constructed": True}))
            k += 1
    rng.shuffle(constructed)
    plantA += constructed[:20]
    # --- expected-reject items: real but a different shape (embedded question "what"), so the free-relative label is wrong (A) / the antecedent is not the head (B)
    print("planted:", collections.Counter((p[0], p[1]) for p in plantA + plantB))
    for p in plantA + plantB:
        add(*p[:7], extra=p[7])
    # --- opaque ids, shuffled, mixed
    rng.shuffle(rows)
    out, keyd = [], {}
    for n, r in enumerate(rows, 1):
        iid = f"a{n:03d}"
        item = {"id": iid, "text": r["text"], "clause": r["clause"], "marker": r["marker"], "parse_label": r["parse_label"], "candidate": r["candidate"]}
        if r["sub"] == "B":
            item["embedded"] = r["extra"].get("embedded", "no")
            item["intended_head"] = r["extra"].get("intended_head")
        out.append(item)
        keyd[iid] = {"sub": r["sub"], "kind": r["kind"], **r["extra"]}
    d = design / "auditpkg"
    d.mkdir(exist_ok=True)
    (d / "audit-items.json").write_text(json.dumps({"items": out}, ensure_ascii=False, indent=1), encoding="utf-8")
    (d / "audit-key.json").write_text(json.dumps(keyd, ensure_ascii=False, indent=1), encoding="utf-8")
    cnt = collections.Counter((v["sub"], v["kind"]) for v in keyd.values())
    print("package counts:", dict(cnt), "total", len(out))


if __name__ == "__main__":
    main(sys.argv[1])
