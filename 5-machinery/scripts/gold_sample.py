"""Draw the stratified sample for the new gold (atu-nlp-wiki w29 / gold-annotation-guide).

Strata (each verse in exactly one, first match wins):
  HARD       a known hard case: the 78 quotations in doubt (a42, 2-evidence/quote-in-doubt-2026-11-30.md)
  POETRY     poetry-like: the Isaiah chapters and Nephi's psalm (2 Ne 4:16-35)
  SERMON     a heightened speech span (boundary_matrix register v2)
  DIALOGUE   a conversational speech span
  NARRATIVE  narration
Excluded: the 177 verses of the retired gold (a43) and verses under 8 words.
Quotas: NARRATIVE 30, SERMON 25, DIALOGUE 20, POETRY 10, HARD 15 (= 100), drawn at random
within each stratum with a fixed seed. Output: the sample, the text as annotators see it (no
punctuation, no capitals, no verse numbers), and a held-back key (ref of each item).
    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/gold_sample.py [--seed 20261201]
"""
import argparse, io, json, random, re, sys, contextlib
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO / "5-machinery" / "scripts"))
import bofm_generate as g      # noqa: E402
import boundary_matrix as bm   # noqa: E402

OLD_GOLD = REPO / "private" / "substrate" / "emode-substrate" / "bofm-atu-gold-yardstick.json"
QUOTA = {"NARRATIVE": 30, "SERMON": 25, "DIALOGUE": 20, "POETRY": 10, "HARD": 15}
POETRY = {("1nephi", c) for c in (20, 21)} | {("2nephi", c) for c in (7, 8, *range(12, 25))} | \
         {("mosiah", 14), ("3nephi", 22)}


def strip(text):
    """What annotators see: words only - no punctuation, capitals or verse numbers."""
    return " ".join(re.sub(r"[^A-Za-z']", " ", text).lower().split())


PILOT_QUOTA = {"NARRATIVE": 6, "SERMON": 5, "DIALOGUE": 4, "POETRY": 2, "HARD": 3}
CLAUSE_RELS = ("advcl", "conj", "parataxis", "ccomp", "csubj", "acl", "appos")  # not xcomp: "came | to pass", "let | not"
MARK_WORDS = {"yea", "behold", "for", "that", "which", "who", "whom", "when", "if", "because",
              "wherefore", "therefore", "and", "but", "or", "nor", "even", "insomuch", "lest", "saying"}


def choice_points(text, sents):
    """Word indexes (a "|" goes BEFORE that word) at every clause start and every phrase-level
    and / but / or, participle and relative start - deliberately more than any rule breaks at,
    so the form does not steer. Capped at 9, keeping clause starts first."""
    words = strip(text).split()
    toks = [t for s in sents for t in s if re.sub(r"[^A-Za-z']", "", t.form or "")]
    if len(toks) != len(words):
        return None                                   # tokenisation mismatch: skip the verse
    pts_clause, pts_phrase = set(), set()
    idx = {id(t): i for i, t in enumerate(toks)}
    for s in sents:
        by = {int(x.id): x for x in s}
        for t in s:
            if id(t) not in idx:
                continue
            rel = (t.deprel or "").split(":")[0]
            if rel in CLAUSE_RELS and t.upos in ("VERB", "AUX", "ADJ", "NOUN", "PRON"):
                sub, front = {int(t.id)}, [t]
                while front:
                    nxt = [x for x in s if x.head and int(x.head) in {int(f.id) for f in front} and int(x.id) not in sub]
                    sub |= {int(x.id) for x in nxt}; front = nxt
                first = min((idx[id(by[i])] for i in sub if id(by[i]) in idx), default=None)
                if first:
                    pts_clause.add(first)
            f = (t.form or "").lower()
            i = idx[id(t)]
            if i and (f in MARK_WORDS or (f.endswith("ing") and t.upos == "VERB" and f != (t.lemma or "").lower()) or f == "having"):
                pts_phrase.add(i)
    # a point never inside the first two words ("and | behold"), and never within two words of
    # another ("came to pass | that | when"); clause starts take precedence
    pts = []
    for p in sorted(pts_clause) + sorted(pts_phrase):
        if len(pts) >= 9:
            break
        if p >= 2 and p <= len(words) - 2 and all(abs(p - q) > 2 for q in pts):
            pts.append(p)
    pts = sorted(pts)
    return words, pts if len(pts) >= 4 else None


def pilot(a, old, hard, texts_by_stratum, texts):
    import json as _json
    main_sample = {it["ref"] for it in _json.loads((REPO / "private" / "new-gold" / f"sample-key-seed{a.seed}.json").read_text(encoding="utf-8"))}
    rnd = random.Random(a.pilot_seed)
    chosen = []
    for s, n in PILOT_QUOTA.items():
        pool = sorted(r for r in texts_by_stratum[s] if r not in main_sample and len(texts[r].split()) <= 60)
        rnd.shuffle(pool)
        for r in pool:
            if sum(1 for x in chosen if x[0] == s) >= n:
                break
            book, cv = r.rsplit(" ", 1); c, v = map(int, cv.split(":"))
            with contextlib.redirect_stderr(io.StringIO()):
                sents = g.parse_book(book)[(c, v)]
            cp = choice_points(texts[r], sents)
            if cp and cp[1] is not None:
                chosen.append((s, r, cp))
    rnd.shuffle(chosen)
    names = {b: n for b, n in zip(g.BOOKFILE, ("1 Nephi", "2 Nephi", "Jacob", "Enos", "Jarom", "Omni",
                                               "Words of Mormon", "Mosiah", "Alma", "Helaman", "3 Nephi",
                                               "4 Nephi", "Mormon", "Ether", "Moroni"))}
    out = ["// Pilot VERSES for build_form.gs - readers-bofm gold_sample.py --pilot",
           f"// Text: 2020 LDS official text (readers-bofm data/text-files/v0-bofm-original), punctuation,",
           f"// capitals and verse numbers removed. 20 verses, stratified random, seed {a.pilot_seed};",
           "// none from the retired gold or the main 100-verse sample. '|' = a place asked about",
           "// (every clause start and phrase-level and/participle/relative start, max 9).",
           "// Strata come from readers-bofm's speech-span detector and are approximate.",
           "const VERSES = ["]
    for i, (s, r, (words, pts)) in enumerate(chosen):
        w = list(words)
        for p in reversed(pts):
            w.insert(p, "|")
        book, cv = r.rsplit(" ", 1)
        out.append(f"  {{ id: 'Verse {i + 1} ({names.get(book, book)} {cv})', words: '{' '.join(w)}' }},  // {s}")
    out.append("];")
    path = REPO / "private" / "new-gold" / f"pilot-verses-seed{a.pilot_seed}.js"
    path.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"pilot: {len(chosen)} verses, seed {a.pilot_seed} -> {path}")
    print(", ".join(f"{s} {sum(1 for x in chosen if x[0] == s)}" for s in PILOT_QUOTA))


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=20261201)
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--pilot-seed", type=int, default=20261202)
    a = ap.parse_args()
    old = {it["ref"] for it in json.loads(OLD_GOLD.read_text(encoding="utf-8"))}
    hard = set(re.findall(r"\*\*([0-9a-z\-]+ \d+:\d+)\*\*",
                          (REPO / "2-evidence" / "quote-in-doubt-2026-11-30.md").read_text(encoding="utf-8")))
    strata = {k: [] for k in QUOTA}
    texts = {}
    for b in g.BOOKFILE:
        with contextlib.redirect_stderr(io.StringIO()):
            v0 = g.read_v0(b)
            spans = bm._spans(b)
        for (c, v), text in sorted(v0.items()):
            ref = f"{b} {c}:{v}"
            if ref in old or len(text.split()) < 8:
                continue
            texts[ref] = text
            if ref in hard:
                s = "HARD"
            elif (b, c) in POETRY or (b == "2nephi" and c == 4 and 16 <= v <= 35):
                s = "POETRY"
            else:
                reg = spans.get((c, v), ("DOUBT",))[0]
                s = {"HEIGHTENED": "SERMON", "CONVERSATIONAL": "DIALOGUE", "NARRATIVE": "NARRATIVE"}.get(reg)
            if s:
                strata[s].append(ref)
    if a.pilot:
        pilot(a, old, hard, strata, texts)
        return
    rnd = random.Random(a.seed)
    sample = []
    for s, n in QUOTA.items():
        pool = sorted(strata[s])
        pick = rnd.sample(pool, min(n, len(pool)))
        sample += [(s, r) for r in sorted(pick)]
    rnd.shuffle(sample)                                   # annotators see a mixed order
    out = REPO / "private" / "new-gold"
    out.mkdir(parents=True, exist_ok=True)
    key = [{"item": i + 1, "ref": r, "stratum": s} for i, (s, r) in enumerate(sample)]
    (out / f"sample-key-seed{a.seed}.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
    sheet = [f"{i + 1}. {strip(texts[r])}" for i, (s, r) in enumerate(sample)]
    (out / f"annotator-text-seed{a.seed}.txt").write_text("\n\n".join(sheet) + "\n", encoding="utf-8")
    print(f"seed {a.seed}; pool sizes " + ", ".join(f"{s} {len(v)}" for s, v in strata.items()))
    print(f"sample {len(sample)}: " + ", ".join(f"{s} {sum(1 for x in sample if x[0] == s)}" for s in QUOTA))
    print(f"written {out}")


if __name__ == "__main__":
    main()
