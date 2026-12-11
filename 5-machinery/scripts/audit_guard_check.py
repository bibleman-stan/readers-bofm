"""The build check for audited parse values (atu-method gates sec. 85): after the engine's repairs, every audited head,
deprel and word class is the value the audit (or a listed correction) gave, unless data/parses/audit-exceptions.json lets
a repair change that token; and restoring protected values leaves no cycle in any tree. Exit 1 on a failure.

    .venv/Scripts/python.exe 5-machinery/scripts/audit_guard_check.py        (PYTHONPATH=../atu-method)
"""
import contextlib, io, json, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
for p in (REPO / "5-machinery/scripts", REPO / "5-machinery", REPO):
    sys.path.insert(0, str(p))
import bofm_generate as g
import seam_sim as ss


def cycles(s):
    """Token ids of one sentence that never reach the root."""
    head = {int(t.id): int(t.head or 0) for t in s}
    bad = []
    for i in head:
        seen, j = set(), i
        while j in head and j not in seen:
            seen.add(j)
            j = head[j]
        if j in seen:
            bad.append(i)
    return bad


def run():
    aud = json.loads((REPO / "data/parses/audited-tokens.json").read_text(encoding="utf-8"))
    exc = json.loads((REPO / "data/parses/audit-exceptions.json").read_text(encoding="utf-8"))
    allowed = {(b, cv, n, i) for b, cv, n, i, _ in exc["repair_may_change"]}
    corrected = {(b, cv, n, i): (str(h), r) for b, cv, n, i, _, h, r, _why in exc["corrections"]}
    bad, protected = [], 0
    for book in sorted(p.stem for p in (REPO / "data/parses/v0-cache").glob("*.json")):
        with contextlib.redirect_stderr(io.StringIO()):
            parsed = g.parse_book(book)
        ss.apply_a61(book, parsed)
        rows = {(cv, r[0], r[1]): r for cv, rs in aud.get(book, {}).items() for r in rs}
        for (c, v), sents in parsed.items():
            cv = f"{c}:{v}"
            ss.CURRENT_VERSE = f"{book} {cv}"
            for n, s in enumerate(sents):
                before = cycles(s)
                ss.run_repairs(s)
                if cycles(s) and not before:
                    bad.append(f"{book} {cv} s{n}: the repairs leave a cycle")
                for t in s:
                    row = rows.get((cv, n, int(t.id)))
                    if row is None or t.form != row[2] or (book, cv, n, int(t.id)) in allowed:
                        continue
                    protected += 1
                    _, _, _, h, r, u = row
                    h, r = corrected.get((book, cv, n, int(t.id)), (str(h), r))
                    if (str(t.head), t.deprel) != (h, r) or (u and t.upos != u):
                        bad.append(f"{book} {cv} s{n} #{t.id} {t.form}: audited {h}/{r}/{u}, engine {t.head}/{t.deprel}/{t.upos}")
    return protected, bad


# calibration: a planted two-token loop is found, a tree is not
_T = lambda i, h: type("T", (), {"id": i, "head": h})
assert cycles([_T(1, 2), _T(2, 1)]) == [1, 2] and not cycles([_T(1, 0), _T(2, 1)])

if __name__ == "__main__":
    protected, bad = run()
    assert protected > 1000, f"only {protected} audited tokens seen - the check is not looking"
    print(f"audit guard: {protected} audited values checked, {len(bad)} failing")
    for x in bad[:40]:
        print("  FAIL", x)
    sys.exit(1 if bad else 0)
