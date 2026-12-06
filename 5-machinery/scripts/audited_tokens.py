"""The audited-token list the loader honours (atu-method's ruling on the fold, 2026-12-05): a load-time repair steps aside on
any token an audited parse-audit entry sets, and a verse the loader re-parses live (a Skousen restoration, which the cache
never reaches) takes its audited corrections the same way - as a load-time overlay.

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/audited_tokens.py AUDIT1.json [AUDIT2.json ...]

Reads the parse audit's collect.py files ("entries"; their "review" items are never applied), in the order given (a later
file's entry on the same token wins), and writes data/parses/audited-tokens.json: {book: {"c:v": [[sent, id, form, head,
deprel, upos], ...]}}. bofm_generate.parse_book applies it after the load-time repairs (a token whose word differs is left
alone and counted). Only audited files belong here - this repo's own deterministic repairs (parse_repairs_det.py) are not
audited entries.

Calibration (m23), after writing, through the loader itself: must-find - 1 Ne 13:36 'rock' stays conj>gospel (BOFM-R-CROSS-N
would re-hang it on 'Lamb') and Alma 5:29 'stripped' stays relcl>one; a live re-parsed verse's audited token reads the
audit's value (the first such entry); must-not - a token with no audited entry is still repaired (Mosiah 4:12 'created'
re-hung onto 'him' by BOFM-R-REL, unless the audit set it). A failed calibration removes the file and exits 2.
"""
import io, os, sys, json, contextlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "data/parses/audited-tokens.json"


def build(paths):
    doc, n = {}, 0
    for p in paths:
        d = json.loads(Path(p).read_text(encoding="utf-8"))
        for e in d["entries"]:
            bk, cv = e["case"].split()
            rows = doc.setdefault(bk, {}).setdefault(cv, [])
            rows[:] = [r for r in rows if (r[0], r[1]) != (e["sent"], e["id"])]
            rows.append([e["sent"], e["id"], e["form"], int(e["head"]), e["deprel"], e.get("upos")])
            n += 1
    return doc, n


def tok(p, bk, cv, sent, form):
    s = p[tuple(int(x) for x in cv.split(":"))][sent]
    by = {int(t.id): t for t in s}
    t = next(t for t in s if t.form == form)
    return t, by


def calibrate(doc):
    import bofm_generate as g
    g._AUDITED = None
    def load(bk):
        with contextlib.redirect_stderr(io.StringIO()):
            return g.parse_book(bk)
    t, by = tok(load("1nephi"), "1nephi", "13:36", 0, "rock")
    if by[int(t.head)].form != "gospel" or t.deprel != "conj":
        return f"1 Ne 13:36 'rock' reads {t.deprel}>{by[int(t.head)].form}, not conj>gospel"
    t, by = tok(load("alma"), "alma", "5:29", 0, "stripped")
    if by[int(t.head)].form != "one":
        return f"Alma 5:29 'stripped' reads {t.deprel}>{by[int(t.head)].form}, not relcl>one"
    live = [(bk, cv, r) for bk, vs in doc.items() for cv, rows in vs.items() for r in rows
            if tuple(int(x) for x in cv.split(":")) in set(g._skousen_affected_verses(bk))]
    if live:
        bk, cv, r = live[0]
        s = load(bk)[tuple(int(x) for x in cv.split(":"))][r[0]]
        t = next(x for x in s if int(x.id) == r[1])
        if (t.form, int(t.head), t.deprel) != (r[2], r[3], r[4]):
            return f"live re-parsed {bk} {cv} #{r[1]} reads {t.form} {t.head} {t.deprel}, not the audit's {r[3]} {r[4]}"
    set_ = {(r[0], r[1]) for r in doc.get("mosiah", {}).get("4:12", [])}
    t, by = tok(load("mosiah"), "mosiah", "4:12", 0, "created")
    if (0, int(t.id)) not in set_ and by[int(t.head)].form != "him":
        return f"Mosiah 4:12 'created' (no audited entry) is no longer repaired onto 'him' ({by[int(t.head)].form})"
    return None


def main():
    paths = sys.argv[1:]
    if not paths:
        print(__doc__); sys.exit(2)
    doc, n = build(paths)
    OUT.write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    err = calibrate(doc)
    if err:
        OUT.unlink()
        print(f"CALIBRATION FAILED - {err}"); sys.exit(2)
    toks = sum(len(r) for v in doc.values() for r in v.values())
    print(f"{n} entries from {len(paths)} files -> {toks} audited tokens in {sum(len(v) for v in doc.values())} verses -> {OUT.name}")


if __name__ == "__main__":
    main()
