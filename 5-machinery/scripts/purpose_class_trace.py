"""Trace the purpose sites that changed class with the parse-audit fold (atu-method 2026-12-05: "a per-site relation diff - the
governing token's head / deprel before and after - grouped by cause; flag any change that comes from a purpose detector keyed
on a label the fold changed").

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/purpose_class_trace.py <old.json> <new.json> <out.md>

old.json / new.json: purpose_site_classes.py --dump on the true pre-fold parse (backup cache, BOFM_AUDITED=0) and the folded
one. Both parses are loaded here in one process (the pre-fold one from data/parses/v0-cache.2026-12-05-fold-bak with the
audited overlay off). Per changed site: the clause head (the opener's head) - its deprel, its governor, its mark / modal aux /
subject - before and after.

Causes (a site takes the first that applies): "clause relation" (the clause head's deprel changed, e.g. ccomp -> advcl);
"governor moved" (same relation, another governor - the clause became / stopped being trailing); "opener" (the opener's own
relation changed: a mark became / stopped being the clause's mark); "subject / modal" (a subject or a modal aux appeared /
went); "other".
Detector flags (the detector equates "trailing advcl + that + modal" with purpose): "result / degree" - the governor or its
clause carries so / such / insomuch (an advmod or the mark's own head line), a result clause the detector counts as purpose;
"speech / thought verb" - the governor is in the engine's SAYKNOW or SPEECH_VERBS, whose that-clause is normally its content:
the fold relabelled a content clause advcl, or the detector counts a content clause as purpose (read each).

Calibration (m23): every changed site must be found in both parses by its key (verse, sentence, token id, word); a planted
key that is in neither must not be.
"""
import io, os, sys, json, contextlib
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bofm_generate as g, seam_sim as ss

REPO = Path(__file__).resolve().parents[2]
MODAL = ("may", "might", "mayest", "mightest")


def load(book, pre):
    if pre:
        old_dir, old_env = g.CACHE_DIR, os.environ.get("BOFM_AUDITED")
        g.CACHE_DIR = REPO / "data/parses/v0-cache.2026-12-05-fold-bak"
        os.environ["BOFM_AUDITED"] = "0"
        try:
            with contextlib.redirect_stderr(io.StringIO()):
                p = g.parse_book(book)
        finally:
            g.CACHE_DIR = old_dir
            if old_env is None:
                os.environ.pop("BOFM_AUDITED", None)
            else:
                os.environ["BOFM_AUDITED"] = old_env
    else:
        with contextlib.redirect_stderr(io.StringIO()):
            p = g.parse_book(book)
    ss.apply_a61(book, p)
    return p


def state(s, lo):
    by = {int(t.id): t for t in s}
    kids = defaultdict(list)
    for t in s:
        if t.head and int(t.head) in by:
            kids[int(t.head)].append(int(t.id))
    op = by.get(lo)
    if op is None:
        return None
    C = int(op.head) if op.head else 0
    c = by.get(C)
    rel = lambda k: (by[k].deprel or "").split(":")[0]
    if c is None:
        return {"opener": f"{op.deprel}>ROOT", "clause": None}
    gv = by.get(int(c.head)) if c.head else None
    return {"opener": f"{op.deprel}>{c.form}", "clause_rel": c.deprel, "clause": c.form,
            "gov": gv.form if gv else "ROOT", "gov_id": int(c.head or 0),
            "trailing": bool(gv and lo > int(gv.id)),
            "mark": sorted((by[k].form or "").lower() for k in kids[C] if rel(k) == "mark"),
            "modal": any((by[k].form or "").lower() in MODAL for k in kids[C] if rel(k) == "aux"),
            "subj": any(rel(k) in ("nsubj", "csubj", "expl") for k in kids[C]),
            "degree": any((by[k].form or "").lower() in ("so", "such", "insomuch", "inasmuch") for k in
                          kids.get(int(c.head or 0), []) + kids[C]) or (lo - 1 in by and (by[lo - 1].form or "").lower() in
                                                                         ("insomuch", "inasmuch", "so"))}


def main():
    old, new, out = (json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")),
                     json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")), Path(sys.argv[3]))
    keys = sorted(k for k in set(old) | set(new) if old.get(k, "not purpose") != new.get(k, "not purpose"))
    books = sorted({k.split()[0] for k in keys})
    pre, post = {b: load(b, True) for b in books}, {b: load(b, False) for b in books}
    # content verbs: governors that take a ccomp that-clause somewhere in the pre-fold parse
    content_verbs = set()
    for b in books:
        for sents in pre[b].values():
            for s in sents:
                by = {int(t.id): t for t in s}
                for t in s:
                    if (t.deprel or "").startswith("ccomp") and t.head and int(t.head) in by and any(
                            (x.form or "").lower() == "that" and x.deprel == "mark" and int(x.head) == int(t.id) for x in s):
                        content_verbs.add((by[int(t.head)].lemma or "").lower())
    rows, causes, flags = [], Counter(), Counter()
    missing = []
    for k in keys:
        verse, sn, lo, form = k.split("|")
        sn, lo = int(sn), int(lo)
        bk, cv = verse.split()
        cv = tuple(int(x) for x in cv.split(":"))
        a = state(pre[bk][cv][sn], lo) if cv in pre[bk] and sn < len(pre[bk][cv]) else None
        b = state(post[bk][cv][sn], lo) if cv in post[bk] and sn < len(post[bk][cv]) else None
        if a is None or b is None:
            missing.append(k); continue
        if a.get("clause_rel") != b.get("clause_rel"):
            cause = f"clause relation {a.get('clause_rel')} -> {b.get('clause_rel')}"
        elif a.get("gov_id") != b.get("gov_id") or a.get("trailing") != b.get("trailing"):
            cause = "governor moved" + (" (now trailing)" if b.get("trailing") and not a.get("trailing") else
                                        " (no longer trailing)" if a.get("trailing") and not b.get("trailing") else "")
        elif a["opener"].split(">")[0] != b["opener"].split(">")[0] or a.get("mark") != b.get("mark"):
            cause = f"opener {a['opener'].split('>')[0]} -> {b['opener'].split('>')[0]}"
        elif a.get("subj") != b.get("subj") or a.get("modal") != b.get("modal"):
            cause = "subject / modal"
        else:
            cause = "other"
        tr = f"{old.get(k, 'not purpose')} -> {new.get(k, 'not purpose')}"
        flag = []
        if new.get(k) == "finite" and b.get("degree"):
            flag.append("result / degree")
        lem = None
        sb = post[bk][cv][sn]
        byb = {int(t.id): t for t in sb}
        if b.get("gov_id") in byb:
            lem = (byb[b["gov_id"]].lemma or "").lower()
        # a speech / thought / command verb (the engine's own SAYKNOW + SPEECH_VERBS) takes its that-clause as content: a
        # finite site on one is the detector counting a content clause as purpose if the clause is its content
        if new.get(k) == "finite" and lem in (ss.SAYKNOW | ss.SPEECH_VERBS):
            flag.append("speech / thought verb")
        for f_ in flag:
            flags[(tr, f_)] += 1
        causes[(tr, cause.split(" (")[0] if cause.startswith("governor") else cause)] += 1
        rows.append((verse, form, tr, cause, a, b, flag))
    planted = "nobook 1:1|0|1|zzz"
    if planted in old or planted in new or missing:
        print(f"CALIBRATION FAILED - sites not found in both parses: {missing[:5]}"); sys.exit(2)
    L = ["# The 584 purpose sites that changed class with the fold, traced (2026-12-05)", "",
         "For atu-method (a weight decision; m134). Tool: `5-machinery/scripts/purpose_class_trace.py` on the dumps of",
         "`purpose_site_classes.py` (true pre-fold parse: the backup cache with `BOFM_AUDITED=0`; folded: the live parse). Per",
         "site: the clause head's relation and governor before and after. Causes and flags are defined in the tool's docstring.", "",
         f"Changed sites: {len(rows)}.", "", "## By transition and cause", "", "| transition | cause | sites |", "|---|---|---|"]
    L += [f"| {t} | {c} | {n} |" for (t, c), n in sorted(causes.items(), key=lambda x: (x[0][0], -x[1]))]
    L += ["", "## Detector flags (finite sites)", "", "| transition | flag | sites |", "|---|---|---|"]
    L += [f"| {t} | {f} | {n} |" for (t, f), n in sorted(flags.items())]
    L += ["", "## Every site", "", "| verse | opener | transition | cause | before: clause rel > governor | after | flags |", "|---|---|---|---|---|---|---|"]
    for v, f, t, c, a, b, fl in rows:
        L.append(f"| {v} | {f} | {t} | {c} | {a.get('clause_rel')} {a.get('clause')} > {a.get('gov')} | "
                 f"{b.get('clause_rel')} {b.get('clause')} > {b.get('gov')} | {', '.join(fl)} |")
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"changed {len(rows)}")
    for (t, c), n in sorted(causes.items(), key=lambda x: (x[0][0], -x[1]))[:40]:
        print(f"  {t} | {c} | {n}")
    print("flags:", dict(flags))


if __name__ == "__main__":
    main()
