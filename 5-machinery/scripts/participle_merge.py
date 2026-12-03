"""Merge the two line-blind readers' verdicts on w60 test (2)'s participle cases (participle_queue.py)
into data/text-files/v3-adjudication/participle-supplement.json - only when the calibration holds.

Calibration (mixed in blind): Stan's two Mosiah 18:21 breaks ("/ having one faith and one baptism, /
having their hearts knit together") must come back SUPPLEMENTIVE from both readers; the three
"things pertaining to …" controls (Mosiah 18:18, Mosiah 23:18, 1 Ne 22:3) must come back IDENTIFIES
from both, and may never be settled supplementive. Any miss: nothing is written.

A case is settled only when both readers agree; disagreement or "unsure" stays [undecided] (listed).

    python 5-machinery/scripts/participle_merge.py <dir with pq-reader-key.json, pq-out-A.json, pq-out-B.json>
"""
import sys, json
from collections import Counter
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "data/text-files/v3-adjudication/participle-supplement.json"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    d = Path(sys.argv[1])
    key = json.loads((d / "pq-reader-key.json").read_text(encoding="utf-8"))
    A = {r["id"]: r for r in json.loads((d / "pq-out-A.json").read_text(encoding="utf-8"))}
    B = {r["id"]: r for r in json.loads((d / "pq-out-B.json").read_text(encoding="utf-8"))}
    assert set(A) == set(key) == set(B), f"readers do not cover the queue: A {len(A)}, B {len(B)}, key {len(key)}"
    misses = []
    for q, k in key.items():
        if k.get("expect"):
            for name, R in (("A", A), ("B", B)):
                if R[q]["verdict"] != k["expect"]:
                    misses.append(f"reader {name} {q} {k['ref']} '{k['clause'][:40]}': {R[q]['verdict']} (expected {k['expect']})")
    agree = Counter(); cases = []
    for q, k in key.items():
        if k["key"].startswith("CONTROL"):      # an invented control is not a queue case; Stan's 18:21 pair is
            continue
        va, vb = A[q]["verdict"], B[q]["verdict"]
        verdict = va if va == vb and va != "unsure" else "undecided"
        agree[verdict] += 1
        cases.append({"key": k["key"], "ref": k["ref"], "clause": k["clause"], "noun": k["noun"], "verdict": verdict,
                      "A": va, "B": vb, "why_A": A[q].get("why", ""), "why_B": B[q].get("why", "")})
    n = len(cases)
    both = sum(1 for c in cases if c["A"] == c["B"])
    print(f"cases {n}; readers agree on {both} ({100 * both / n:.0f}%); settled: {dict(agree)}")
    if misses:
        print("CALIBRATION FAILED - nothing written:"); print("\n".join(misses))
        sys.exit(1)
    # a later round adds its cases and keeps the earlier rounds' (a key is judged once)
    runs = ["w60 test (2), two line-blind readers on stripped text, 2026-12-02"]
    if OUT.exists():
        old = json.loads(OUT.read_text(encoding="utf-8"))
        new_keys = {c["key"] for c in cases}
        cases = [c for c in old["cases"] if c["key"] not in new_keys] + cases
        runs = old["runs"] + [f"round {len(old['runs']) + 1}: {d.name}"]
    OUT.write_text(json.dumps({"runs": runs, "cases": cases}, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"calibration 5/5 from both readers; wrote {OUT.name}")


if __name__ == "__main__":
    main()
