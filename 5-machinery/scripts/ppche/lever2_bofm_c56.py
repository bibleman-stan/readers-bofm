"""Lever-2 C5 / C6a on the Book of Mormon's own parse: the NO-READER dry run (counts only).

Design: the private c5c6a design (v3) and analysis plan. No gold for the Book of Mormon: agreement-only, silver, provisional. This module
calls NO reader and prints NO verse, word or verse key: counts only. The reader pass, the privacy layer and the prompt are later pieces.

    python lever2_bofm_c56.py dry <counts-out-file>

Reports: sentences, detector firings per class, the clause_span verdict per class, the share of span-flagged items whose only gap tokens
are PUNCT (a diagnostic line, never a rule), and the cap against what the detectors offer (C5 70 x 18 = 1,260; C6a 50 x 18 = 900).
"""
import sys, collections
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent.parent / "parse"))
import lever2_trial as lt                      # noqa: E402
import lever2_c567 as c567                     # noqa: E402
import clause_span as cs                       # noqa: E402

CAPS = {"C5": c567.BUDGET_CALLS["C5"] * (c567.PER_CALL - c567.N_CAL), "C6a": c567.BUDGET_CALLS["C6"] * (c567.PER_CALL - c567.N_CAL)}


def view(toks):
    return [dict(id=int(t.id), norm=t.form, form=t.form, head=int(t.head or 0), deprel=t.deprel or "", upos=t.upos or "",
                 xpos=getattr(t, "xpos", "") or "", lemma=(getattr(t, "lemma", "") or t.form).lower()) for t in toks]


def span_rows(S):
    return [{"id": r["id"], "head": r["head"], "deprel": r["deprel"], "upos": r["upos"]} for r in S]


def punct_only_gap(S, head):
    kids = c567.kids_of(S)
    sub = c567.subtree(S, head, kids)
    lo, hi = min(sub), max(sub)
    gap = [k for k in range(lo, hi + 1) if k not in sub]
    return bool(gap) and all(S[k - 1]["upos"] == "PUNCT" for k in gap)


def dry(out):
    n_sent = 0
    det = collections.Counter()
    verdict = {"C5": collections.Counter(), "C6a": collections.Counter()}
    punct_only = collections.Counter()
    flagged = collections.Counter()
    for book, c, v, si, toks in lt.iter_bofm_sentences():
        n_sent += 1
        S = view(toks)
        R = span_rows(S)
        for cls, key in (("C5", "C5"), ("C6", "C6a")):
            for q in c567.build_questions(S, None, "x", cls, with_gold=False):
                if q["class"] != key:
                    continue
                det[key] += 1
                v_ = cs.clause_span_check(R, q["head"], None if key == "C5" else q["mark"][0])   # a purpose / complement call has no relativizer
                verdict[key][v_] += 1
                if v_.startswith("span-flagged"):
                    flagged[key] += 1
                    if v_ == "span-flagged:dangling-edge" and punct_only_gap(S, q["head"]):
                        punct_only[key] += 1
    L = [f"C5/C6a dry run on the Book of Mormon's own parse (no reader called; counts only); clause_span {cs.NPLANTS} plants, {cs.NMUTATIONS} named mutations",
         f"sentences {n_sent}"]
    for key in ("C5", "C6a"):
        L.append(f"{key}: detector firings {det[key]}; cap {CAPS[key]}; verdicts {dict(sorted(verdict[key].items()))}")
        L.append(f"   span-flagged {flagged[key]} of {det[key]}; of those, dangling-edge with ONLY PUNCT gap tokens {punct_only[key]} (diagnostic, not a rule)")
    text = "\n".join(L)
    Path(out).write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "dry":
        dry(sys.argv[2])
    else:
        raise SystemExit(__doc__)
