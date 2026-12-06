"""Freeze calibration fixtures (atu-method's ruling on the staged fold, 2026-12-05): a calibration whose must-find was written
on a parse shape the parse audit has since corrected keeps asserting - on a frozen copy of that verse's OLD tree, exactly as
the calibrations read it (bofm_generate.parse_book + seam_sim.apply_a61), with its published lines.

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/calib_fixture_freeze.py "mosiah 25:13" ["alma 60:12" ...]

Run it on the PRE-fold parse (BOFM_V0_CACHE_DIR may point at a pre-fold copy). Writes 5-machinery/scripts/calibration-
fixtures.json; a verse already frozen is never overwritten (a fixture is fixed by definition) - it is reported and skipped.

Calibration (m23): every frozen verse is read back through seam_sim.calib_fixture and must equal the tree it was frozen from,
token for token (id, head, deprel, upos, lemma, form, offsets, register) and line for line; else nothing is written, exit 2.
"""
import io, sys, json, contextlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bofm_generate as g, seam_sim as ss, seam_probe as sp

OUT = Path(__file__).resolve().parent / "calibration-fixtures.json"


def tree(bk, cv):
    with contextlib.redirect_stderr(io.StringIO()):
        pub, p = sp.published(bk), g.parse_book(bk)
    ss.apply_a61(bk, p)
    return pub[cv], p.get(cv, [])


def as_rows(sents):
    return [[t.as_list() + [t.register] for t in s] for s in sents]


def main():
    keys = sys.argv[1:]
    if not keys:
        print(__doc__); sys.exit(2)
    doc = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {
        "about": "frozen pre-fold trees for calibrations whose must-find shape the parse audit corrected "
                 "(atu-method ruling 2026-12-05); written by calib_fixture_freeze.py, read by seam_sim.calib_fixture",
        "source": str(g.CACHE_DIR), "verses": {}}
    new = {}
    for k in keys:
        bk, c = k.split()
        cv = tuple(int(x) for x in c.split(":"))
        if k in doc["verses"]:
            print(f"kept (already frozen): {k}"); continue
        lines, sents = tree(bk, cv)
        if not sents:
            sys.exit(f"no parse for {k}")
        new[k] = {"lines": list(lines), "sents": as_rows(sents)}
    doc["verses"].update(new)
    # calibration: the read-back equals the source tree
    ss.CALIB_FIXTURE_DOC = doc
    for k, v in new.items():
        bk, c = k.split()
        cv = tuple(int(x) for x in c.split(":"))
        lines, sents = ss.calib_fixture(bk, cv)
        if list(lines) != v["lines"] or as_rows(sents) != v["sents"]:
            print(f"CALIBRATION FAILED - {k} does not read back as frozen"); sys.exit(2)
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    print(f"froze {len(new)}: {', '.join(new) or '-'} -> {OUT.name} ({len(doc['verses'])} verses in all)")


if __name__ == "__main__":
    main()
