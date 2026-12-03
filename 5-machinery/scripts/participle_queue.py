"""The v3 queue for w60 test (2) (atu-nlp-wiki 3ca3f5e; framework S-a, atu-method 9a98ca7): every
participle clause after its verb held ONLY because a noun phrase stands directly before it - the
define / supplement question. Two line-blind readers judge each on PUNCTUATION-STRIPPED text (m95):
does the clause add a circumstance to the clause's action (supplementive), or identify which noun is
meant (identifies)? Where both say supplementive, the break is S-a (participle-supplement.json).

Calibration is mixed in blind (participle_merge.py checks it): Stan's Mosiah 18:21 pair must come
back supplementive; identifying cases picked from grammar must not.

    python 5-machinery/scripts/participle_queue.py <out_dir> [book ...]
writes <out_dir>/pq-cases.json (what readers see: id, text, clause, noun - no references, no lines)
and <out_dir>/pq-key.json (id -> key, reference, calibration expectation; never shown to readers).
"""
import sys, io, re, json, random, contextlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import seam_sim as ss, seam_probe as sp, bofm_generate as g


def strip(text):
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s'-]", " ", text)).strip()


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    books = sys.argv[2:] or list(g.BOOKFILE)
    seen, cases = set(), []
    for book in books:
        with contextlib.redirect_stderr(io.StringIO()):
            pub, p = sp.published(book), g.parse_book(book)
        ss.apply_a61(book, p)
        for cv, lines in pub.items():
            sents = p.get(cv, [])
            if not sents:
                continue
            v = ss.Verse(lines, sents)
            for o, tys, s, i in v.cands:
                h, by, kids, span = ss._unit_head(s, i)
                t = by[h]; rel = (t.deprel or "").split(":")[0]
                gov = by.get(int(t.head)) if t.head else None
                if ss.participle_status(t, rel, gov, by, kids, i) != "review:postmodifier":
                    continue
                key = ss.clause_key(by, kids, h)
                if key in seen:
                    continue
                seen.add(key)
                lo, hi = span[h]
                clause = " ".join(by[k].form for k in range(lo, hi + 1) if k in by and by[k].upos != "PUNCT")
                prev = next(by[j] for j in range(i - 1, 0, -1) if j in by and by[j].upos != "PUNCT")
                cases.append({"key": key, "ref": f"{book} {cv[0]}:{cv[1]}",
                              "text": strip(" ".join(x.form for x in s)), "clause": strip(clause),
                              "noun": prev.form})
        print(book, len(cases), flush=True)
    random.Random(60).shuffle(cases)
    for n, c in enumerate(cases, 1):
        c["id"] = f"P{n:03d}"
    (out / "pq-cases.json").write_text(json.dumps(
        [{k: c[k] for k in ("id", "text", "clause", "noun")} for c in cases], indent=1, ensure_ascii=False), encoding="utf-8")
    (out / "pq-key.json").write_text(json.dumps(
        {c["id"]: {"key": c["key"], "ref": c["ref"], "clause": c["clause"], "noun": c["noun"]} for c in cases},
        indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"queue {len(cases)}")


if __name__ == "__main__":
    main()
