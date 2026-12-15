"""Fold BOFM-R-CLEFT (parse_repair._repair_it_cleft, ledger PARSE_IT_CLEFT; built default-off d44d253) into the parse
cache as ledger records, and retire its switch (atu-method 2026-12-15: "Fold it into v0-cache and retire the flag"; its
reach of record, the dry publish diff, moved 0 verses in either band; atu-method owns the gate, m189).

Each verse is loaded as the engine loads it (bofm_generate.parse_book: the cache, the load-time repairs, the audited
overlay) and run through _repair_it_cleft. Every deprel it changes becomes a set record on the raw cache token (old = the
cache's value), step "cleft-fold-2026-12-15". An audited token is never recorded: the overlay restores audited tokens
after the repairs, so the repair never changes them in the edition (Alma 27:9, Alma 54:11; Alma 32:12 is not reached).
Calibrated first (m23) on the result: after the fold the must-finds (Ether 12:10 'called', Alma 36:10 'open') are
advcl:relcl in the cache; the must-nots (1 Ne 4:13, Alma 34:9, Alma 14:23, Alma 30:27, Alma 30:34, Ether 1:36,
Mormon 4:4, and the audited Alma 27:9 / Alma 54:11 / Alma 32:12) get no record.

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/parse/fold_cleft.py [--append]
then: py -3 5-machinery/parse/build_cache.py --write
"""
import json, os, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "5-machinery/scripts"))
sys.path.insert(0, str(REPO / "5-machinery"))
os.environ.pop("BOFM_R_CLEFT", None)                    # the cache as loaded today, the repair applied here once
import bofm_generate as g
import parse_repair as pr

STEP = "cleft-fold-2026-12-15"
LEDGER = HERE / "ledger.jsonl"
MUST = {"ether 12:10": "called", "alma 36:10": "open"}
MUST_NOT = {"1nephi 4:13", "alma 34:9", "alma 14:23", "alma 30:27", "alma 30:34", "ether 1:36", "mormon 4:4",
            "alma 27:9", "alma 54:11", "alma 32:12"}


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
                pr._repair_it_cleft(s)
                for pos, t in enumerate(s):
                    if (t.head, t.deprel) == before[id(t)]:
                        continue
                    if t.audited:
                        audited.append(f"{book} {cv} {t.form}"); continue
                    row = rs[sn][pos]
                    assert str(row[0]) == str(t.id), f"{book} {cv}: token order"
                    assert str(t.head) == str(before[id(t)][0]), f"{book} {cv}: the cleft repair changes no head"
                    if str(row[2]) != str(before[id(t)][1]):
                        eng_old += 1                    # a load-time repair had changed it first; the cache's value is old
                    if row[2] != t.deprel:
                        sets.append([sn, pos, 2, row[2], t.deprel])
            if sets:
                recs.append({"n": 1, "step": STEP, "ref": f"{book} {cv}", "set": sets})
    byref = {r["ref"]: r for r in recs}
    for ref, form in sorted(MUST.items()):
        book, cv = ref.split()
        rs = json.loads((g.CACHE_DIR / f"{book}.json").read_text(encoding="utf-8"))[cv]
        for sn, ti, f, old, new in byref.get(ref, {}).get("set", []):
            rs[sn][ti][f] = new
        got = [t[2] for s in rs for t in s if t[5] == form]
        assert got and all(r == "advcl:relcl" for r in got), f"calibration: fold_cleft must-find - {ref} '{form}' {got}"
    assert not (MUST_NOT & set(byref)), f"calibration: fold_cleft must-not - {sorted(MUST_NOT & set(byref))}"
    # a fold that records nothing must fail the must-finds (they are not yet in the cache before the fold)
    for ref, form in MUST.items():
        book, cv = ref.split()
        rs = json.loads((g.CACHE_DIR / f"{book}.json").read_text(encoding="utf-8"))[cv]
        assert any(t[5] == form and t[2] != "advcl:relcl" for s in rs for t in s) or ref in byref, \
            f"calibration: fold_cleft - {ref} is already folded (run once only)"
    return recs, audited, eng_old


def main():
    recs, audited, eng_old = fold()
    print(f"calibration: fold_cleft passed (must-find {sorted(MUST)}; must-not {sorted(MUST_NOT)})")
    print(f"{len(recs)} verses, {sum(len(r['set']) for r in recs)} field changes; audited tokens left alone: "
          f"{len(audited)} ({', '.join(audited)}); fields a load-time repair had changed first: {eng_old}")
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
