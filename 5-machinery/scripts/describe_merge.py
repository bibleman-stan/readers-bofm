"""Merge the two line-blind readers' describe/identify verdicts (a70, m41's v3) into
data/text-files/v3-adjudication/describe-identify.json - only after the calibration holds.

Calibration (mixed in blind): Stan's own breaks (Mosiah 18:2 "which was to be brought", 18:4 "having
been infested") must come back DESCRIBES from both readers; the blind grammar audit's restrictive
cases (1 Ne 1:20, Mosiah 2:20, Alma 14:10, Mosiah 7:19) and Mosiah 18:30 "them who" must come back
IDENTIFIES. Any calibration miss by either reader: nothing is written.

A case is settled only when both readers agree; disagreement or "unsure" stays [undecided].

    python 5-machinery/scripts/describe_merge.py <dir with dq-out-A*.json, dq-out-B*.json, dq-calibration-key.json> <book> [<unpunctuated run dir>]

With a second, UNPUNCTUATED run (framework §2: a decision may not be conditioned on punctuation;
atu-nlp-wiki 2026-12-02), a case is settled only where all FOUR readers agree. The calibration then
asks of the combined verdict what matters for a split: every expected *describes* is settled
describes, and no expected *identifies* is settled describes (a single reader's miss is reported).
"""
import sys, io, json, contextlib
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import seam_sim as ss, seam_probe as sp, bofm_generate as g

OUT = Path(__file__).resolve().parents[2] / "data/text-files/v3-adjudication/describe-identify.json"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    d, book = Path(sys.argv[1]), sys.argv[2]
    A = {r["id"]: r for f in sorted(d.glob("dq-out-A*.json")) for r in json.loads(f.read_text(encoding="utf-8"))}
    B = {r["id"]: r for f in sorted(d.glob("dq-out-B*.json")) for r in json.loads(f.read_text(encoding="utf-8"))}
    key = json.loads((d / "dq-calibration-key.json").read_text(encoding="utf-8"))
    assert set(A) == set(B), "the readers answered different items"
    runs = [(A, B)]
    if len(sys.argv) > 3:
        d2 = Path(sys.argv[3])
        A2 = {r["id"]: r for f in sorted(d2.glob("dq-out-A*.json")) for r in json.loads(f.read_text(encoding="utf-8"))}
        B2 = {r["id"]: r for f in sorted(d2.glob("dq-out-B*.json")) for r in json.loads(f.read_text(encoding="utf-8"))}
        assert set(A2) == set(A) == set(B2), "the runs answered different items"
        runs.append((A2, B2))
    for n, (a_, b_) in enumerate(runs):
        for c, exp in key.items():
            for who, r in (("A", a_), ("B", b_)):
                if r[c]["verdict"] != exp:
                    print(f"calibration, run {n} reader {who}: {c} expected {exp}, got {r[c]['verdict']}")

    def combined(cid):
        vs = [r[cid]["verdict"] for pair in runs for r in pair]
        return vs[0] if len(set(vs)) == 1 and vs[0] in ("describes", "identifies") else "undecided"
    fails = [(c, exp, combined(c)) for c, exp in key.items()
             if (exp == "describes" and combined(c) != "describes") or (exp == "identifies" and combined(c) == "describes")]
    for f in fails:
        print("CALIBRATION MISS", f)
    if fails:
        sys.exit("calibration failed: nothing written")
    with contextlib.redirect_stderr(io.StringIO()):
        pub, p = sp.published(book), g.parse_book(book)
    cases, tally = [], Counter()
    for cid in sorted(A):
        # a calibration item is also a case: both readers judged it blind and agreed (it passed)
        a, b = A[cid]["verdict"], B[cid]["verdict"]
        if cid in key:
            ref, cv_s = cid.split(" @")[0].split(" ")[0], cid.split(" @")[0].split(" ")[1]
            if ref != book:
                continue
        verdict = combined(cid)
        tally[(a, b)] += 1
        ref, off = cid.rsplit(" @", 1)
        _bk, cv = ref.split(" ")
        cv = tuple(int(x) for x in cv.split(":"))
        v = ss.Verse(pub[cv], p[cv])
        if cid in key:          # a calibration item: find its seam by the clause's opening words
            lead = sp.al(" ".join(A[cid].get("clause", "").split()[:4])) or None
            batch = {r["id"]: r for f in sorted(d.glob("dq-batch*.json")) for r in json.loads(f.read_text(encoding="utf-8"))}
            lead = sp.al(" ".join(batch[cid]["clause"].split()[:4]))
            hits = [(s, i) for o, tys, s, i in v.cands
                    if sp.al(" ".join(t.form for t in s if int(t.id) >= i)).startswith(lead)]
        else:
            hits = [(s, i) for o, tys, s, i in v.cands if o == int(off)]
        if not hits:
            print("no seam at", cid); continue
        s, i = hits[0]
        h, by, kids, span = ss._unit_head(s, i)
        cases.append({"id": cid, "key": ss.clause_key(by, kids, h), "verdict": verdict,
                      "reader_a": [a, A[cid].get("noun"), A[cid].get("reason")],
                      "reader_b": [b, B[cid].get("noun"), B[cid].get("reason")],
                      "unpunctuated": [[r[cid]["verdict"] for r in pair] for pair in runs[1:]]})
    agree = sum(n for (x, y), n in tally.items() if x == y)
    total = sum(tally.values())
    summary = {"book": book, "cases": total, "agreement": round(agree / total, 3),
               "settled_describes": sum(c["verdict"] == "describes" for c in cases),
               "settled_identifies": sum(c["verdict"] == "identifies" for c in cases),
               "undecided": sum(c["verdict"] == "undecided" for c in cases),
               "readers": 2 * len(runs), "unpunctuated_run": len(runs) > 1,
               "calibration": f"{len(key)} of {len(key)} held on the combined verdict"}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    prev = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"runs": [], "cases": []}
    ids = {c["id"] for c in cases}
    prev["cases"] = [c for c in prev["cases"] if c["id"] not in ids] + cases
    prev["runs"] = [r for r in prev["runs"] if r.get("book") != book] + [summary]
    OUT.write_text(json.dumps(prev, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
