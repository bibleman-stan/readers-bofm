"""Fold seam_sim's where-relative repair (SEAM_WHERE_REL, ledger WHERE_RELATIVE_MISPARSE; live since increment 23,
45aed16) into the parse cache as ledger records, so Text-Fabric and every reader of the parse sees it; atu-method
2026-12-14: "the where-relative fold into build_cache's correction ledger ... the next parse fold". seam_sim then stops
running it at engine time, and the identity chain must show the edition unchanged.

Each verse is loaded as the engine loads it (bofm_generate.parse_book: the cache, the load-time repairs, the audited
overlay) and run through seam_sim's repairs that come before it (run_repairs' order: frame_time, save_clause, wo_clause);
then repair_where_rel. Every head / deprel it changes becomes a set record on the raw cache token (old = the cache's
value), step "where-rel-fold-2026-12-14". An audited token is never recorded: the engine restores audited tokens after
its repairs, so the repair never changes them in the edition. Calibrated first (m23) on the result: after the fold the
ledger entry's must-finds (1 Ne 5:8, 1 Ne 17:3, 3 Ne 27:3, Alma 61:21) have their where-clause as acl:relcl on a noun in
the cache (all four are there already as audited tokens, from the 2026-12-05 parse-audit fold), and its must-nots
(2 Ne 31:6, after a vocative; 3 Ne 12:13, a question) get no record.

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/parse/fold_where_rel.py [--append]
then: py -3 5-machinery/parse/build_cache.py --write
"""
import json, os, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "5-machinery/scripts"))
for k in [k for k in os.environ if k.startswith("SEAM_")]:
    del os.environ[k]                                   # the shipped switches only, as the publish lays them out
import bofm_generate as g
import seam_sim as ss

STEP = "where-rel-fold-2026-12-14"
LEDGER = HERE / "ledger.jsonl"
MUST = {"1nephi 5:8", "1nephi 17:3", "3nephi 27:3", "alma 61:21"}
MUST_NOT = {"2nephi 31:6", "3nephi 12:13"}


def fold():
    assert ss.WHERE_REL, "the where-relative repair is not on in the shipped engine"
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
                ss.repair_frame_time(s)
                ss.repair_save_clause(s)
                if ss.WO_CLAUSE:
                    ss.repair_wo_clause(s)
                before = {id(t): (t.head, t.deprel) for t in s}
                ss.CURRENT_VERSE = f"{book} {cv}"
                ss.repair_where_rel(s)
                for pos, t in enumerate(s):
                    if (t.head, t.deprel) == before[id(t)]:
                        continue
                    if t.audited:
                        audited.append(f"{book} {cv} {t.form}"); continue
                    row = rs[sn][pos]
                    assert str(row[0]) == str(t.id), f"{book} {cv}: token order"
                    for f, new, old_e in ((1, t.head, before[id(t)][0]), (2, t.deprel, before[id(t)][1])):
                        if str(new) == str(old_e):
                            continue
                        if str(row[f]) != str(old_e):
                            eng_old += 1                # a load-time repair had changed it first; the cache's value is old
                        nv = int(new) if isinstance(row[f], int) else new
                        if row[f] != nv:
                            sets.append([sn, pos, f, row[f], nv])
            ss.CURRENT_VERSE = None
            if sets:
                recs.append({"n": 1, "step": STEP, "ref": f"{book} {cv}", "set": sets})
    # m23, on the RESULT: after the fold each must-find's where-clause is a relative on its noun in the cache (several
    # are there already - the parse-audit fold of 2026-12-05 set them as audited tokens); a must-not verse gets no record
    byref = {r["ref"]: r for r in recs}
    for ref in sorted(MUST):
        book, cv = ref.split()
        rs = json.loads(json.dumps(json.loads((g.CACHE_DIR / f"{book}.json").read_text(encoding="utf-8"))[cv]))
        for sn, ti, f, old, new in byref.get(ref, {}).get("set", []):
            rs[sn][ti][f] = new
        ok = False
        for s in rs:
            ids = {str(t[0]): t for t in s}
            for t in s:
                if t[5].lower() in ss.WHERE_WORDS and str(t[1]) in ids:
                    cl = ids[str(t[1])]
                    ok |= cl[2] == "acl:relcl" and str(cl[1]) in ids and ids[str(cl[1])][3] == "NOUN"
        assert ok, f"calibration: fold_where_rel must-find - {ref}'s where-clause is not a relative on a noun after the fold"
    assert not (MUST_NOT & set(byref)), f"calibration: fold_where_rel must-not - {sorted(MUST_NOT & set(byref))}"
    return recs, audited, eng_old


def main():
    recs, audited, eng_old = fold()
    print(f"calibration: fold_where_rel passed (must-find {sorted(MUST)}; must-not {sorted(MUST_NOT)})")
    print(f"{len(recs)} verses, {sum(len(r['set']) for r in recs)} field changes; audited tokens left alone: "
          f"{len(audited)}; fields a load-time repair had changed first: {eng_old}")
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
