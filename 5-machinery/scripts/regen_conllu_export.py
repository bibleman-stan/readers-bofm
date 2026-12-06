"""Regenerate data/parses/v0-cache-conllu from the live parse (bofm_generate.write_conllu: v0-cache + load-time repairs +
audited tokens) WITHOUT rewriting v4-assembled (build_all would), and report what changed against the previous export.

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/regen_conllu_export.py

Reports: tokens exported, tokens whose head / deprel / upos changed, lemma changes (form, old -> new), the verses that changed (count by book; every verse with
--list). Sentences are mapped to verses in write_conllu's own order. Calibration (m23): the sentence count per book must equal
the previous export's (the fold changes labels, never segmentation), else nothing is reported as a diff and it exits 2.
"""
import io, sys, contextlib
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bofm_generate as g


def sents(text):
    out, cur = [], []
    for ln in text.splitlines():
        if not ln.strip():
            if cur:
                out.append(cur); cur = []
        elif not ln.startswith("#"):
            cur.append(ln.split("\t"))
    if cur:
        out.append(cur)
    return out


def main():
    tok_n, tok_ch, by_book, listing = 0, 0, Counter(), []
    lem_ch = Counter()                                   # (form, old lemma, new lemma) -> tokens
    for b in g.BOOKFILE:
        p = g.CONLLU_OUT / f"{b}.conllu"
        old = sents(p.read_text(encoding="utf-8")) if p.exists() else []
        with contextlib.redirect_stderr(io.StringIO()):
            g.write_conllu(b)
            verses = g.read_v0(b)
            parsed = g.parse_book(b)
        new = sents(p.read_text(encoding="utf-8"))
        if old and len(old) != len(new):
            print(f"CALIBRATION FAILED - {b}: {len(old)} sentences before, {len(new)} now"); sys.exit(2)
        sid_verse = [f"{b} {c}:{v}" for (c, v) in sorted(verses) for s in parsed.get((c, v), []) if s]
        assert len(sid_verse) == len(new), (b, len(sid_verse), len(new))
        changed = set()
        for k, (o, n) in enumerate(zip(old or new, new)):
            tok_n += len(n)
            d = sum(1 for x, y in zip(o, n) if (x[3], x[6], x[7]) != (y[3], y[6], y[7]))
            for x, y in zip(o, n):
                if x[2] != y[2]:
                    lem_ch[(y[1].lower(), x[2], y[2])] += 1
            if d:
                tok_ch += d; changed.add(sid_verse[k])
        by_book[b] = len(changed)
        listing += sorted(changed)
    print(f"exported tokens: {tok_n}; tokens changed (upos / head / deprel): {tok_ch}; verses changed: {sum(by_book.values())}")
    print("by book: " + ", ".join(f"{b} {n}" for b, n in by_book.items()))
    print(f"lemmas changed: {sum(lem_ch.values())} tokens, {len({k[0] for k in lem_ch})} word forms"
          + ("; top: " + ", ".join(f"{f} {a}->{b} {n}" for (f, a, b), n in lem_ch.most_common(15)) if lem_ch else ""))
    if "--list" in sys.argv:
        print("\n".join(listing))


if __name__ == "__main__":
    main()
