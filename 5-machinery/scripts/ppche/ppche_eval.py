"""m109 measurement: Stanza (as the edition runs it) against PPCHE gold, by period and genre, with the
1611 AV and Tyndale in full and separately, and the constructions that break BoFM lines broken out.

Stanza is fed each gold sentence PRE-TOKENISED with the gold tokens, spelling standardised (EarlyPrint
map) and the edition's archaic normaliser applied - the same chain as bofm_generate - so heads compare
token for token. Scores exclude punctuation.
  head    - head attachment (UAS) over all words;
  conj    - every gold conjunct: Stanza gives it the same head (and the label conj);
  clause-conj, shared subject - a clause conjunct whose subject is *con* ("shee conceiued, and bare Cain,
            and said"): the hidden-series class;  clause-conj, own subject - the same with its own subject;
  series  - a head with 2+ gold conjuncts: every conjunct attached right;
  fronted - an advcl / obl / advmod before its head verb (a frame);
  speech  - the clause a say-verb introduces: right head;
  ccomp, acl:relcl, advcl, parataxis - right head (labels approximate in the converter, so heads only).
The converter's labels are exact for clause types and coordination, approximate for nominal relations
(obl / nmod), and copulas head on the predicate in both; label-sensitive numbers are given only where the
label is exact.

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/ppche/ppche_eval.py [CAP]
writes <substrate>/ppche-work/eval/ (scores.json, stanza parses) and prints the tables
"""
import sys, json, random, time
from collections import defaultdict
from pathlib import Path

SUB = Path.home() / "Dropbox/bom-reader-private/substrate"
GOLD = SUB / "ppche-work/gold"
OUT = SUB / "ppche-work/eval"
CAP = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
SAY = {"said", "saith", "saying", "say", "says", "spake", "spoke", "answered", "cried", "asked", "sayde", "seyde",
       "seide", "sayd", "quod", "quoth", "sayeth", "sayth", "answering"}


def stratum(g):
    f = g["file"]
    if f.startswith("auth"):
        return "AV 1611"
    if f.startswith("tynd"):
        return "Tyndale"
    return f"{g['rel'][:6]} {g['period']} | {g['genre']}"


def load():
    groups = []
    for f in sorted(GOLD.glob("*.jsonl")):
        for ln in open(f, encoding="utf-8"):
            groups.append(json.loads(ln))
    return groups


def sample(groups):
    by = defaultdict(list)
    for g in groups:
        if 2 <= len(g["tokens"]) <= 150:
            by[stratum(g)].append(g)
    rnd = random.Random(109)
    out = []
    for k, gs in sorted(by.items()):
        if k in ("AV 1611", "Tyndale"):
            out += gs
            continue
        rnd.shuffle(gs)
        n = 0
        for g in gs:
            if n >= CAP:
                break
            out.append(g); n += len(g["tokens"])
    return out


CONF = defaultdict(int)       # (gold deprel, Stanza deprel) on a wrong head - convention gaps show here


def score(g, sheads, srels):
    toks = g["tokens"]
    by = {t["id"]: t for t in toks}
    kids = defaultdict(list)
    for t in toks:
        kids[t["head"]].append(t["id"])
    res = defaultdict(lambda: [0, 0])

    def add(k, ok):
        res[k][0] += ok; res[k][1] += 1
    unit_heads = {u["head"]: u for u in g["units"][1:]}
    for t in toks:
        if t["upos"] == "PUNCT" or t["xpos"].startswith("PUNC"):
            continue
        i = t["id"]; ok = sheads[i - 1] == t["head"]
        add("head", ok)
        if not ok:
            CONF[(t["deprel"], srels[i - 1])] += 1
        r = t["deprel"]
        if r == "conj":
            add("conj (head)", ok); add("conj (head + label)", ok and srels[i - 1].split(":")[0] == "conj")
            if i in unit_heads:
                add("clause-conj, shared subject" if unit_heads[i]["con"] else "clause-conj, own subject", ok)
        if r in ("ccomp", "acl:relcl", "advcl", "parataxis"):
            add(r, ok)
        if r in ("advcl", "obl", "advmod") and t["head"] and i < t["head"] and by[t["head"]]["upos"] in ("VERB", "AUX"):
            add("fronted frame", ok)
        h = by.get(t["head"])
        if h is not None and h["form"].lower() in SAY and i > h["id"] and r in ("advcl", "ccomp", "parataxis", "xcomp") \
                and t["upos"] in ("VERB", "AUX"):
            add("speech (said-clause)", ok)
    for hid, ks in kids.items():
        cj = [k for k in ks if by[k]["deprel"] == "conj"]
        if len(cj) >= 2:
            add("series (all members)", all(sheads[k - 1] == hid for k in cj))
    return res


def main():
    import stanza
    OUT.mkdir(parents=True, exist_ok=True)
    groups = sample(load())
    print(f"sample: {len(groups)} sentences, {sum(len(g['tokens']) for g in groups)} tokens", flush=True)
    nlp = stanza.Pipeline("en", processors="tokenize,pos,lemma,depparse", tokenize_pretokenized=True,
                          verbose=False, download_method=None)
    agg = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    parses = open(OUT / "stanza-parses.jsonl", "w", encoding="utf-8")
    t0, done = time.time(), 0
    B = 200
    for b in range(0, len(groups), B):
        batch = groups[b:b + B]
        doc = nlp([[t["norm"] for t in g["tokens"]] for g in batch])
        for g, s in zip(batch, doc.sentences):
            sh = [w.head for w in s.words]; sr = [w.deprel for w in s.words]
            if len(sh) != len(g["tokens"]):
                continue
            res = score(g, sh, sr)
            for key in (stratum(g), f"{g['rel'][:6]} {g['period']}", g["rel"][:6], "ALL"):
                for k, v in res.items():
                    agg[key][k][0] += v[0]; agg[key][k][1] += v[1]
            parses.write(json.dumps({"file": g["file"], "sid": g["units"][0]["sid"], "head": sh, "deprel": sr}) + "\n")
        done += len(batch)
        print(f"  {done}/{len(groups)} ({time.time() - t0:.0f}s)", flush=True)
    parses.close()
    (OUT / "scores.json").write_text(json.dumps({k: {m: v for m, v in d.items()} for k, d in agg.items()}, indent=1),
                                     encoding="utf-8")
    (OUT / "confusion.json").write_text(json.dumps(sorted(([a, b, n] for (a, b), n in CONF.items()), key=lambda x: -x[2])[:200],
                                                   indent=0), encoding="utf-8")
    print("done", OUT)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
