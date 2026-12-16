"""Fold BOFM-R-FTHAT (parse_repair._repair_formula_that, lever 2, Jacob 5:75's class; built default-off 83aa58a) into the
parse cache as ledger records, and retire its switch (Stan's a94, 2026-12-15: "a94 - yes"; by the route of the PASS and
CLEFT folds, 0286078 / bbba1c9).

Each verse is loaded as the engine loads it (bofm_generate.parse_book: the cache, the load-time repairs, the audited
overlay) and run through _repair_formula_that. Every head and deprel it changes becomes a set record on the raw cache
token (old = the cache's value), step "fthat-fold-2026-12-16". An audited token is never recorded: the overlay restores
audited tokens after the repairs, so the repair never changes them in the edition.
Calibrated first (m23) on the result: after the fold, the must-finds' formula "that" hangs on M, M is a ccomp of "pass",
and the frame is an advcl of M (Mosiah 1:9 'waxed' / 'made', Mosiah 1:15 'gave' / 'made', Alma 24:17 'took' / 'made').
Alma 24:17's LINES stay held pending w334 (held-lines.json); its parse is folded like the rest. The must-nots get no
record: Alma 8:8, 4 Ne 1:47, 1 Ne 14:1, W of M 1:15, Alma 30:1, Ether 6:4, and Alma 46:28 / Mosiah 13:25 (already in this
shape through the ledger, step lever2-pair-2026-12-15).

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/parse/fold_fthat.py [--append]
then: py -3 5-machinery/parse/build_cache.py --write
"""
import json, os, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "5-machinery/scripts"))
sys.path.insert(0, str(REPO / "5-machinery"))
os.environ.pop("BOFM_R_FTHAT", None)                    # the cache as loaded today, the repair applied here once
import bofm_generate as g
import parse_repair as pr

STEP = "fthat-fold-2026-12-16"
LEDGER = HERE / "ledger.jsonl"
MUST = {"mosiah 1:9": ("waxed", "made"), "mosiah 1:15": ("gave", "made"), "alma 24:17": ("took", "made")}
MUST_NOT = {"alma 8:8", "4nephi 1:47", "1nephi 14:1", "words-of-mormon 1:15", "alma 30:1", "ether 6:4", "alma 46:28",
            "mosiah 13:25"}
assert all(r.split()[0] in {p.stem for p in g.CACHE_DIR.glob("*.json")} for r in set(MUST) | MUST_NOT), "a book key the cache lacks"


def shape(rs, M_form, F_form):
    """rs: raw cache sentences [id, head, deprel, upos, lemma, form, ...]. (that->M, M ccomp of pass, F advcl of M)"""
    for s in rs:
        by = {int(t[0]): t for t in s if str(t[0]).isdigit()}
        M = next((t for t in s if t[5] == M_form), None)
        F = next((t for t in s if t[5] == F_form), None)
        P = next((t for t in s if str(t[5]).lower() == "pass"), None)
        if not (M and F and P):
            continue
        th = by.get(int(P[0]) + 1)
        th = th if th and str(th[5]).lower() == "that" else None
        return (int(th[1]) == int(M[0]) if th else None, int(M[1]) == int(P[0]) and M[2] == "ccomp",
                int(F[1]) == int(M[0]) and F[2] == "advcl")
    return None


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
                pr._repair_formula_that(s)
                for pos, t in enumerate(s):
                    if (t.head, t.deprel) == before[id(t)]:
                        continue
                    if t.audited:
                        audited.append(f"{book} {cv} {t.form}"); continue
                    row = rs[sn][pos]
                    assert str(row[0]) == str(t.id), f"{book} {cv}: token order"
                    if (int(row[1]), str(row[2])) != (int(before[id(t)][0]), str(before[id(t)][1])):
                        eng_old += 1                    # a load-time repair had changed it first; the cache's value is old
                    if int(row[1]) != int(t.head):
                        sets.append([sn, pos, 1, row[1], int(t.head)])
                    if row[2] != t.deprel:
                        sets.append([sn, pos, 2, row[2], t.deprel])
            if sets:
                recs.append({"n": 1, "step": STEP, "ref": f"{book} {cv}", "set": sets})
    byref = {r["ref"]: r for r in recs}
    for ref, (M_form, F_form) in sorted(MUST.items()):
        book, cv = ref.split()
        rs = json.loads((g.CACHE_DIR / f"{book}.json").read_text(encoding="utf-8"))[cv]
        # a fold that records nothing must fail: before the fold the must-find is not yet in the shape
        assert shape(rs, M_form, F_form) != (True, True, True), f"calibration: fold_fthat - {ref} is already folded (run once only)"
        for sn, ti, f, old, new in byref.get(ref, {}).get("set", []):
            rs[sn][ti][f] = new
        got = shape(rs, M_form, F_form)
        assert got == (True, True, True), f"calibration: fold_fthat must-find - {ref}: {got} after the fold"
    assert not (MUST_NOT & set(byref)), f"calibration: fold_fthat must-not - {sorted(MUST_NOT & set(byref))}"
    return recs, audited, eng_old


def main():
    recs, audited, eng_old = fold()
    print(f"calibration: fold_fthat passed (must-find {sorted(MUST)}; must-not {sorted(MUST_NOT)})")
    print(f"{len(recs)} verses, {sum(len(r['set']) for r in recs)} field changes; audited tokens left alone: "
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
