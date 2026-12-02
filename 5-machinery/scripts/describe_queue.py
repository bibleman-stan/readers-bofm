"""The v3 queue for describe-vs-identify (readers-bofm a70; atu-method m41): every relative or participle
clause that the w37 simulation bars as [undecided] - "may define its noun or describe it, the words
cannot tell" - where that bar is what keeps a long line whole.

A case is DECISIVE when its line, after the simulation, still has length pressure enough that the
seam would clear the threshold if it were known to describe (oral band, over 13 words). Two cases are
settled from the words without asking, both grounded and both keeping the bar:
  - a "that" relative: restrictive (Quirk-1985 §17.22 p.1258: in non-restrictive relatives "zero cannot
    occur, and that is very rare");
  - a relative inside a subject whose verb is still to come (Croft via Scheppers-2011 p.29: "clause
    internal RCs are never separated from their head NPs").

    python 5-machinery/scripts/describe_queue.py <out.json> [book ...]
"""
import sys, io, json, contextlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import seam_sim as ss, seam_probe as sp, bofm_generate as g


def clause_text(s, h):
    by, kids, span = sp._tree(s)
    lo, hi = span[h]
    return " ".join(by[k].form for k in range(lo, hi + 1) if k in by)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    out = Path(sys.argv[1])
    books = sys.argv[2:] or list(g.BOOKFILE)
    queue, settled = [], {"that": 0, "inside a subject": 0}
    for book in books:
        with contextlib.redirect_stderr(io.StringIO()):
            pub, p = sp.published(book), g.parse_book(book)
        for cv, lines in pub.items():
            sents = p.get(cv, [])
            if not sents:
                continue
            res, _ = ss.simulate(lines, sents, "oral")
            v = ss.Verse(res, sents)
            acc = 0
            for ln in res:
                a, b = acc, acc + len(ss.al(ln)); acc = b
                if len(ln.split()) <= 13:
                    continue
                for o, tys, s, i in v.cands:
                    if not (a < o < b):
                        continue
                    sc, rank, why = ss.score(v, a, o, b, tys, s, i)
                    if sc is not None or not why or not why[0].startswith("[undecided]"):
                        continue
                    h, by, kids, span = ss._unit_head(s, i)
                    t = by[h]; gov = by.get(int(t.head)) if t.head else None
                    first = (by[i].form or "").lower()
                    if first == "that":
                        settled["that"] += 1; continue
                    anc, inside, seen = gov, False, set()
                    while anc is not None and int(anc.id) not in seen:
                        seen.add(int(anc.id))
                        if (anc.deprel or "").startswith(("nsubj", "csubj")) and anc.head and int(anc.head) > i:
                            inside = True; break
                        anc = by.get(int(anc.head)) if anc.head else None
                    if inside:
                        settled["inside a subject"] += 1; continue
                    queue.append({"id": f"{book} {cv[0]}:{cv[1]} @{o}", "ref": f"{book} {cv[0]}:{cv[1]}",
                                  "verse": " ".join(lines), "line": ln,
                                  "noun": gov.form if gov is not None else "",
                                  "clause": clause_text(s, h), "kind": why[0], "key": ss.clause_key(by, kids, h)})
        print(book, len(queue), flush=True)
    out.write_text(json.dumps({"settled_from_words": settled, "queue": queue}, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"queue {len(queue)}; settled from the words (bar kept): {settled}")


if __name__ == "__main__":
    main()
