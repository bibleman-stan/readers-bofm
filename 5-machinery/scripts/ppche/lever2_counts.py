"""Lever-2 pilot, step 0 (atu-method Q3): detector counts for C1 (series membership) and C2 (shared
subject) on the held-out test set (AV + Tyndale New Testament, Stanza parses from ppche_eval.py) and on
the Book of Mormon (the edition's own parse, a61 overlay applied), with the call estimate. No LLM calls.

  C1: each later member of a coordination the parse makes a chain (a conj on a conj) or a head with 2+
      conj - one question per later member: does it join the first member or the one before it?
  C2: a conj verb with no subject of its own and 2+ verbs before it in the sentence - one question:
      whose subject does it share?

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/ppche/lever2_counts.py
"""
import sys, io, json, contextlib
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

SUB = Path.home() / "Dropbox/bom-reader-private/substrate/ppche-work"
BATCH = 20


def detect(heads, rels, upos):
    """(C1 questions, C2 questions) for one parsed sentence, 1-based heads."""
    n = len(heads)
    kids = defaultdict(list)
    for i, h in enumerate(heads, 1):
        kids[h].append(i)
    c1 = 0
    for i in range(1, n + 1):
        if rels[i - 1].split(":")[0] != "conj":
            continue
        h = heads[i - 1]
        chained = h and rels[h - 1].split(":")[0] == "conj"
        multi = sum(1 for k in kids[h] if rels[k - 1].split(":")[0] == "conj") >= 2
        first_of_multi = multi and min(k for k in kids[h] if rels[k - 1].split(":")[0] == "conj") == i
        if chained or (multi and not first_of_multi):
            c1 += 1
    c2 = 0
    for i in range(1, n + 1):
        if rels[i - 1].split(":")[0] == "conj" and upos[i - 1] == "VERB" and not any(
                rels[k - 1].split(":")[0] in ("nsubj", "csubj", "expl") for k in kids[i]):
            if sum(1 for j in range(1, i) if upos[j - 1] in ("VERB",)) >= 2:
                c2 += 1
    return c1, c2


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    # test set: the held-out NT (AV and Tyndale)
    gold = {}
    for f in SUB.glob("gold/*.jsonl"):
        if "authnew" in f.name or "tyndnew" in f.name:
            for ln in open(f, encoding="utf-8"):
                g = json.loads(ln); gold[(g["file"], g["units"][0]["sid"])] = g
    t1 = t2 = ts = 0
    for ln in open(SUB / "eval/stanza-parses.jsonl", encoding="utf-8"):
        d = json.loads(ln)
        g = gold.get((d["file"], d["sid"]))
        if g is None:
            continue
        a, b = detect(d["head"], d["deprel"], [t["upos"] for t in g["tokens"]])
        t1 += a; t2 += b; ts += 1
    # BoFM
    import seam_sim as ss, bofm_generate as gen
    b1 = b2 = bs = 0
    for book in gen.BOOKFILE:
        with contextlib.redirect_stderr(io.StringIO()):
            p = gen.parse_book(book)
        ss.apply_a61(book, p)
        for cv, sents in p.items():
            for s in sents:
                toks = [t for t in s if str(t.id).isdigit()]
                a, b = detect([int(t.head) if t.head else 0 for t in toks], [t.deprel or "" for t in toks],
                              [t.upos for t in toks])
                b1 += a; b2 += b; bs += 1
    print("| | sentences | C1 questions | C2 questions |\n|---|---|---|---|")
    print(f"| held-out test (AV + Tyndale NT) | {ts:,} | {t1:,} | {t2:,} |")
    print(f"| Book of Mormon | {bs:,} | {b1:,} | {b2:,} |")
    q_test, q_bofm = t1 + t2, b1 + b2
    print(f"\ncalls, two readers (Sonnet + Opus), one question per call: test {2 * q_test:,}; BoFM {2 * q_bofm:,}")
    print(f"calls, two readers, {BATCH} questions per call: test {2 * -(-q_test // BATCH):,}; BoFM {2 * -(-q_bofm // BATCH):,}")


if __name__ == "__main__":
    main()
