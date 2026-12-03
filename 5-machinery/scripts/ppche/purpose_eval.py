"""w57 (d) evaluation (atu-method on b475bbc): how well does the parse call a purpose clause, measured on the
PPCHE gold of the 1611 AV and Tyndale (Penn: IP-INF-PRP purpose infinitives; CP-ADV "that … may/might"
finite purpose; IP-INF complements / subjects and CP-THT "that … may/might" complements as the negatives,
marked by ppche_build.py's phrase_marks).

  Q1 the parse's own call: an infinitive is purpose when Stanza makes it advcl (vs xcomp / ccomp / other);
  Q2 R7's actual site test (seam_sim.r7_site: a trailing to-infinitive advcl on a canon motion verb, no
     later purpose in the clause, not "as if") - narrower, so recall falls by design;
  Q3 finite: a "that … may/might" clause is purpose when Stanza makes it advcl (vs ccomp / other).
Stanza runs as the edition runs it (spelling map, archaic_normalize, pre-tokenised on the gold tokens).
Calibration: John 1:7 "to beare witnesse" must be a gold purpose infinitive; a complement infinitive
("began to …") must not.

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/ppche/purpose_eval.py
"""
import sys, json, random
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import seam_sim as ss

SUB = Path.home() / "Dropbox/bom-reader-private/substrate/ppche-work"


class T:
    def __init__(self, i, w):
        self.id, self.form, self.lemma, self.upos = str(i), w.text, w.lemma, w.upos
        self.deprel, self.head = w.deprel, str(w.head)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    import stanza
    nlp = stanza.Pipeline("en", processors="tokenize,pos,lemma,depparse", tokenize_pretokenized=True,
                          verbose=False, download_method=None)
    groups = []
    for f in sorted(SUB.glob("gold/*.jsonl")):
        key = "AV 1611" if "auth" in f.name else "Tyndale" if "tynd" in f.name else None
        if key:
            groups += [(key, json.loads(l)) for l in open(f, encoding="utf-8")]
    # calibration on the gold marks
    j17 = next(g for k, g in groups if k == "AV 1611" and [t["form"] for t in g["tokens"]][:4] == ["The", "same", "came", "for"])
    assert next(t for t in j17["tokens"] if t["form"] == "beare").get("mark") == "inf_prp", "calibration: John 1:7 'to beare witnesse' must be a purpose infinitive"
    began = next((t for k, g in groups for i, t in enumerate(g["tokens"]) if t["form"].lower() == "began"
                  and i + 2 < len(g["tokens"]) and g["tokens"][i + 1]["form"].lower() == "to"), None)
    assert began is not None
    tally = defaultdict(Counter)
    cases = []
    B = 200
    for b in range(0, len(groups), B):
        batch = groups[b:b + B]
        doc = nlp([[t["norm"] for t in g["tokens"]] for _, g in batch])
        for (key, g), s in zip(batch, doc.sentences):
            if len(s.words) != len(g["tokens"]):
                continue
            toks = [T(i + 1, w) for i, w in enumerate(s.words)]
            by = {int(t.id): t for t in toks}
            kids = defaultdict(list)
            for t in toks:
                if t.head and int(t.head) in by:
                    kids[int(t.head)].append(int(t.id))
            for t in g["tokens"]:
                m = t.get("mark")
                if not m:
                    continue
                i = t["id"]; st = by[i]
                rel = (st.deprel or "").split(":")[0]
                # a second coordinated purpose is, rightly in UD, a conj of the first: it takes the first's call
                j, n = i, 0
                while (by[j].deprel or "").split(":")[0] == "conj" and by[j].head and by[j].head != "0" and n < 10:
                    j = int(by[j].head); n += 1
                rel_eff = (by[j].deprel or "").split(":")[0]
                if m.startswith("inf"):
                    gold = m == "inf_prp"
                    call = rel_eff == "advcl"
                    gov = by.get(int(st.head)) if st.head and st.head != "0" else None
                    ow = {(by[k].form or "").lower() for k in kids[i] if k < i and (by[k].deprel or "").split(":")[0] in ("mark", "advmod", "cc")}
                    r7 = bool(ss.r7_site(i, rel, gov, ow, by, kids))
                    for q, c in (("Q1 parse call", call), ("Q2 R7 site", r7)):
                        tally[(key, q)][("tp" if c else "fn") if gold else ("fp" if c else "tn")] += 1
                    if call != gold:
                        cases.append((key, "Q1", gold, " ".join(x["form"] for x in g["tokens"]), t["form"], st.deprel,
                                      gov.form if gov else "ROOT"))
                else:
                    gold = m == "fin_prp"
                    call = rel_eff == "advcl"
                    tally[(key, "Q3 finite")][("tp" if call else "fn") if gold else ("fp" if call else "tn")] += 1
                    if call != gold:
                        cases.append((key, "Q3", gold, " ".join(x["form"] for x in g["tokens"]), t["form"], st.deprel, ""))
                # the primary result: any trailing purpose clause, finite or not, after any verb
                tally[(key, "Q0 ALL purpose (primary)")][("tp" if call else "fn") if gold else ("fp" if call else "tn")] += 1
    print("| text | question | gold purpose | gold other | TP | FP | FN | precision | recall |")
    print("|---|---|---|---|---|---|---|---|---|")
    for (key, q), c in sorted(tally.items()):
        tp, fp, fn, tn = c["tp"], c["fp"], c["fn"], c["tn"]
        pr = f"{100 * tp / (tp + fp):.0f}%" if tp + fp else "-"
        rc = f"{100 * tp / (tp + fn):.0f}%" if tp + fn else "-"
        print(f"| {key} | {q} | {tp + fn} | {fp + tn} | {tp} | {fp} | {fn} | {pr} | {rc} |")
    json.dump(cases, open(SUB / "eval/purpose-disagreements.json", "w", encoding="utf-8"), ensure_ascii=False)
    rnd = random.Random(57)
    print(f"\n{len(cases)} disagreements; a sample of 30:")
    for c in rnd.sample(cases, min(30, len(cases))):
        key, q, gold, ctx, w, rel, gov = c
        print(f"- {key} {q} gold={'purpose' if gold else 'other'} stanza={rel} on '{gov}' | '{w}' | {ctx[:200]}")


if __name__ == "__main__":
    main()
