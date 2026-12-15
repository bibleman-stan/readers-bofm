"""Fold BOFM-R-PASS (parse_repair._repair_formula_content, lever-2 class (iii); built default-off b553222) into the parse
cache as ledger records, and retire its switch (atu-method 2026-12-15: "Fold it into v0-cache and retire the switch, by
the cleft's route"; its reach of record, the dry publish diff, moved 0 verses in either band; atu-method owns the gate,
m189).

Each verse is loaded as the engine loads it (bofm_generate.parse_book: the cache, the load-time repairs, the audited
overlay) and run through _repair_formula_content. Every head and deprel it changes becomes a set record on the raw cache
token (old = the cache's value), step "pass-fold-2026-12-15". An audited token is never recorded: the overlay restores
audited tokens after the repairs, so the repair never changes them in the edition (2 Ne 13:24, 2 Ne 17:22, 2 Ne 17:23,
Alma 4:5, Hel 2:1 keep their audited parataxis).
Calibrated first (m23) on the result: after the fold the must-finds (Alma 30:6 'came', 1 Ne 11:9 'said', Mormon 2:1
'began') are ccomp of 'pass' in the cache; the must-nots (1 Ne 11:14, Alma 55:14, 3 Ne 20:20, 2 Ne 28:3, Alma 24:17,
1 Ne 1:4, and the five audited verses) get no record.

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/parse/fold_pass.py [--append]
then: py -3 5-machinery/parse/build_cache.py --write
"""
import json, os, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "5-machinery/scripts"))
sys.path.insert(0, str(REPO / "5-machinery"))
os.environ.pop("BOFM_R_PASS", None)                     # the cache as loaded today, the repair applied here once
import bofm_generate as g
import parse_repair as pr

STEP = "pass-fold-2026-12-15"
LEDGER = HERE / "ledger.jsonl"
MUST = {"alma 30:6": "came", "1nephi 11:9": "said", "mormon 2:1": "began"}
AUDITED = {"2nephi 13:24", "2nephi 17:22", "2nephi 17:23", "alma 4:5", "helaman 2:1"}
MUST_NOT = {"1nephi 11:14", "alma 55:14", "3nephi 20:20", "2nephi 28:3", "alma 24:17", "1nephi 1:4"} | AUDITED


def on_pass(rs, form):
    """rs: raw cache sentences. True when every token of this form that is a ccomp hangs on 'pass', and one is."""
    hits = []
    for s in rs:
        by = {int(t[0]): t for t in s}
        hits += [t for t in s if t[5] == form and t[2] == "ccomp" and int(t[1]) in by and by[int(t[1])][5].lower() == "pass"]
    return bool(hits)


def fold():
    recs, audited, eng_old = [], [], 0
    for book in sorted(p.stem for p in g.CACHE_DIR.glob("*.json")):
        raw = json.loads((g.CACHE_DIR / f"{book}.json").read_text(encoding="utf-8"))
        P = g.parse_book(book)
        for (c, v), sents in sorted(P.items()):
            cv = f"{c}:{v}"
            rs = raw[cv]
            assert [len(s) for s in sents] == [len(s) for s in rs], f"{book} {cv}: the loaded parse is not the cache's shape"
            sets = []
            for sn, s in enumerate(sents):
                before = {id(t): (t.head, t.deprel) for t in s}
                pr._repair_formula_content(s)
                for pos, t in enumerate(s):
                    if (t.head, t.deprel) == before[id(t)]:
                        continue
                    if t.audited:
                        audited.append(f"{book} {cv} {t.form}"); continue
                    row = rs[sn][pos]
                    assert str(row[0]) == str(t.id), f"{book} {cv}: token order"
                    assert t.deprel == "ccomp", f"{book} {cv}: the repair sets ccomp only"
                    if (int(row[1]), str(row[2])) != (int(before[id(t)][0]), str(before[id(t)][1])):
                        eng_old += 1                    # a load-time repair had changed it first; the cache's value is old
                    if int(row[1]) != int(t.head):
                        sets.append([sn, pos, 1, row[1], int(t.head)])
                    if row[2] != t.deprel:
                        sets.append([sn, pos, 2, row[2], t.deprel])
            if sets:
                recs.append({"n": 1, "step": STEP, "ref": f"{book} {cv}", "set": sets})
    byref = {r["ref"]: r for r in recs}
    for ref, form in sorted(MUST.items()):
        book, cv = ref.split()
        rs = json.loads((g.CACHE_DIR / f"{book}.json").read_text(encoding="utf-8"))[cv]
        # a fold that records nothing must fail: before the fold the must-find is not yet on 'pass'
        assert not on_pass(rs, form), f"calibration: fold_pass - {ref} is already folded (run once only)"
        for sn, ti, f, old, new in byref.get(ref, {}).get("set", []):
            rs[sn][ti][f] = new
        assert on_pass(rs, form), f"calibration: fold_pass must-find - {ref} '{form}' is not ccomp of 'pass' after the fold"
    assert not (MUST_NOT & set(byref)), f"calibration: fold_pass must-not - {sorted(MUST_NOT & set(byref))}"
    assert {a.rsplit(" ", 1)[0] for a in audited} == AUDITED, f"calibration: fold_pass - the audited tokens moved ({audited})"
    return recs, audited, eng_old


def main():
    recs, audited, eng_old = fold()
    print(f"calibration: fold_pass passed (must-find {sorted(MUST)}; must-not {sorted(MUST_NOT)})")
    print(f"{len(recs)} verses, {sum(len(r['set']) for r in recs)} field changes, "
          f"{sum(1 for r in recs for x in r['set'] if x[2] == 2)} clauses; audited tokens left alone: "
          f"{len(audited)} ({', '.join(audited)}); tokens a load-time repair had changed first: {eng_old}")
    print("verses:", ", ".join(r["ref"] for r in recs))
    if "--append" in sys.argv:
        if any(json.loads(x).get("step") == STEP for x in LEDGER.read_text(encoding="utf-8").splitlines() if x.strip()):
            raise SystemExit(f"refused: the ledger already has step {STEP}")
        nl = "\r\n" if LEDGER.read_bytes().endswith(b"\r\n") else "\n"
        with open(LEDGER, "a", encoding="utf-8", newline=nl) as fh:
            for r in recs:
                fh.write(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n")
        print(f"appended {len(recs)} records (step {STEP})")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
