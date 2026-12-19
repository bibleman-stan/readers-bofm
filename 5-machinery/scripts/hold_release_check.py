"""The release step's refusal (atu-method gates sec. 134, 2026-12-18): a hold whose reason says why the verse is held is
lifted only with a written statement of how that reason's exit was met. A lens pass is not a statement.

Why: 024d7e9 lifted Moroni 7:34 by name because both lenses had passed the joined line. Its reason named w295 and an exit
that was never built, and no step read it.

    py -3 5-machinery/scripts/hold_release_check.py            staged files against HEAD (the pre-commit hook)
    py -3 5-machinery/scripts/hold_release_check.py <old> <new>   two commits

A hold is released when its verse is on no hold list any more, or has no stored lines any more, or when its reason no longer
contains the old one (rewording a reason first and lifting it later is the same release in two steps). A reason that is only
a batch label (GENERIC) needs no statement; every other reason does, whether or not it cites a ruling by number.

hold-release-statements.tsv, one row per released hold:
    book c:v <tab> reason id <tab> evidence <tab> statement
reason id: printed by the refusal; it ties the row to that one reason, so a later hold on the same verse needs its own row.
evidence: a commit of this repo or atu-method, or a ruling (w295, a31, m122). statement: how the exit was met, in words;
words about the lenses do not count."""
import hashlib, json, re, subprocess, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SC = "5-machinery/scripts/"
STATEMENTS = SC + "hold-release-statements.tsv"
LISTS = [SC + n for n in ("switch-gate-held.txt", "ud-fold-held.txt", "motref-held.txt", "chain3-held.txt", "undo-held.txt",
                          "fold-held.txt", "w254-held.txt", "regen-held.txt")]      # publish_steps.hold_drift's lists
GENERIC = {"switch gate: changed by a shipped switch, not released (held at published lines)", "engine review (w102 (2))",
           "UD fold: lines held until gated (atu-method staged fold)", "w254 / w258: held at the released lines",
           "regeneration 2026-12"}
MIN_WORDS = 8


def git(*a, repo=REPO):
    r = subprocess.run(["git", "-C", str(repo), *a], capture_output=True)
    return r.stdout.decode("utf-8") if r.returncode == 0 else None


def holds(rev):
    """{verse: reason} of every verse that is on a hold list and has stored lines; rev '' is the index"""
    show = lambda p: git("show", f"{rev}:{p}") or ""
    on = set()
    for p in LISTS:
        on |= {l.split("#")[0].strip() for l in show(p).splitlines() if l.split("#")[0].strip()}
    on |= set(json.loads(show(SC + "edition-flags.json") or "{}").get("holds", {}))
    on |= set(json.loads(show(SC + "drift-held.json") or "{}").get("verses", {}))
    stored = json.loads(show(SC + "held-lines.json") or "{}").get("verses", {})
    return {k: (v.get("reason") or "").strip() for k, v in stored.items() if k in on}


def reason_id(reason):
    return hashlib.sha256(reason.encode("utf-8")).hexdigest()[:10]


def rows(text):
    out = {}
    for l in text.splitlines():
        if l.strip() and not l.startswith("#"):
            c = [x.strip() for x in l.split("\t")]
            out.setdefault((c[0], c[1] if len(c) > 1 else ""), []).append(c)
    return out


def known_commit(h):
    return any(git("cat-file", "-e", h + "^{commit}", repo=r) is not None for r in (REPO, REPO_MAIN.parent / "atu-method"))


def _main_repo():
    d = git("rev-parse", "--path-format=absolute", "--git-common-dir")
    return Path(d.strip()).parent if d else REPO


REPO_MAIN = _main_repo()


def statement_fault(row):
    """why this row does not say how the exit was met, or None"""
    if len(row) != 4:
        return f"needs 4 columns, has {len(row)}"
    ev, text = row[2], row[3]
    if not (re.fullmatch(r"[awm]\d+(?: \([a-z0-9]+\))*", ev) or (re.fullmatch(r"[0-9a-f]{7,40}", ev) and known_commit(ev))):
        return f"its evidence '{ev}' is neither a ruling nor a commit that exists"
    kept = " ".join(s for s in re.split(r"[.;]\s+|[.;]$", text) if not re.search(r"\blens(es)?\b", s, re.I))
    if len(re.findall(r"[A-Za-z]{2,}", kept)) < MIN_WORDS:
        return "it does not say how the exit was met (words about the lenses do not count)"
    return None


def check(old, new, stmts):
    """[(verse, reason id, reason, why refused)]; also the count of releases that needed a statement"""
    bad, need = [], 0
    for k, r in sorted(old.items()):
        if r in GENERIC or (k in new and r in new[k]):
            continue
        need += 1
        rid = reason_id(r)
        got = stmts.get((k, rid))
        why = "no statement" if not got else statement_fault(got[-1])
        if why:
            bad.append((k, rid, r, why))
    return bad, need


def calibrate():
    """must-refuse: the real release that undid w295 (024d7e9: Moroni 7:34), a lens-only statement, a made-up commit, a row for
    another reason, a reworded reason. must-pass: the same release's batch-label holds, a real statement, an unchanged hold,
    a reason only added to"""
    old, new = holds("024d7e9^"), holds("024d7e9")
    bad, need = check(old, new, {})
    names = {b[0] for b in bad}
    assert "moroni 7:34" in names, f"calibration: 024d7e9's lift of Moroni 7:34 must be refused ({sorted(names)})"
    lifted = set(old) - set(new)
    assert len(lifted) > 50 and len(names) < 20, f"calibration: batch-label holds need no statement ({len(lifted)} lifted, {len(names)} refused)"
    r = old["moroni 7:34"]
    rid, k = reason_id(r), "moroni 7:34"
    one = lambda row: check({k: r}, {}, rows("\t".join(row)))[0]
    good = "the engine test that tells a whole-list purpose clause from a pair's shipped, and this verse is its must-find"
    assert not one((k, rid, "w295", good)), "calibration: a real statement must pass"
    assert one((k, rid, "w295", "both lenses passed the joined line; the over-merge lens and the rulebook lens cleared it")), \
        "calibration: a lens-only statement must be refused"
    assert one((k, rid, "0000000", good)), "calibration: a commit that does not exist must be refused"
    assert one((k, "0" * 10, "w295", good)), "calibration: a row for another reason must be refused"
    assert check({k: r}, {k: "regeneration 2026-12"}, {})[0], "calibration: rewording a reason away must be refused"
    assert not check({k: r}, {k: r + "; and more"}, {})[0] and not check({k: r}, {k: r}, {})[0], \
        "calibration: an unchanged or extended reason is no release"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    calibrate()
    a, b = (sys.argv[1], sys.argv[2]) if len(sys.argv) == 3 else ("HEAD", "")
    old, new = holds(a), holds(b)
    assert old, f"no holds read at {a}: the check would pass on nothing"
    bad, need = check(old, new, rows(git("show", f"{b}:{STATEMENTS}") or ""))
    print(f"hold release check: calibration passed; {len(set(old) - set(new))} holds lifted, {need} needed a statement, {len(bad)} refused")
    for k, rid, r, why in bad:
        print(f"  REFUSED {k} [{rid}]: {why}\n    held because: {r}")
    if bad:
        print(f"  add a row to {STATEMENTS} (book c:v, reason id, evidence, how the exit was met), or keep the hold")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
