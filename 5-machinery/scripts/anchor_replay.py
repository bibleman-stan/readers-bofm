"""m185 (1): replay the anchor registry (5-machinery/anchors/anchor-registry.json) against the current engine.

Every engine-changing ruling carries must-find / must-not cases; each entry asserts the engine's CURRENT behaviour, so
a rule that collides with an older one, or a fix of a 'known collision', turns the gate red the hour it is built
(Stan 2026-12-13, "yes to m185/6"). A red entry is not necessarily a defect: a fix rewrites its entry in the same commit.
publish_edition.py runs this before it lays anything out (every build, dry runs included) and refuses on red. It is not
a validator: it checks engine behaviour, not published text against a canon rule.

    python 5-machinery/scripts/anchor_replay.py
Exit 1 on any red entry. Calibrated before it reports (m23): the harness must reproduce the published layout of a verse
the engine leaves alone (Alma 5:35, oral), and every entry with a planted wrong expectation must fail. Raw-engine checks
run seam_sim.simulate on one verse: no holds, no pins.
"""
import contextlib, copy, inspect, io, json, re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO.parent / "atu-method"))
sys.path.insert(0, str(REPO / "5-machinery/scripts"))
REGISTRY = REPO / "5-machinery/anchors/anchor-registry.json"
_S = None
_CACHE = {}


def engine():
    global _S
    if _S is None:
        with contextlib.redirect_stdout(io.StringIO()):
            import seam_sim
        _S = seam_sim
    return _S


def get(key):
    S = engine()
    book, cv = key.rsplit(" ", 1)
    c, v = (int(x) for x in cv.split(":"))
    if book not in _CACHE:
        with contextlib.redirect_stderr(io.StringIO()):
            _CACHE[book] = (S.sp.published(book), S.g.parse_book(book))
        S.apply_a61(book, _CACHE[book][1])
    pub, p = _CACHE[book]
    return pub[(c, v)], p.get((c, v), [])


def simulate(key, band):
    S = engine()
    lines, sents = get(key)
    S.CURRENT_VERSE, S.CURRENT_BAND = key, band
    try:
        out = S.simulate(lines, sents, band)
    finally:
        S.CURRENT_VERSE = None
    return [x.strip() for x in (out[0] if isinstance(out, tuple) else out)]


def at(key, before, word, nth):
    S = engine()
    hits = []
    for s in get(key)[1]:
        by, kids, span = S.sp._tree(s)
        ws = [k for k in sorted(by) if by[k].upos != "PUNCT"]
        hits += [(by, kids, span, b) for a, b in zip(ws, ws[1:])
                 if (by[a].form or "").lower() == before and (by[b].form or "").lower() == word]
    if len(hits) <= nth:
        raise AssertionError(f"'{before} {word}' ({nth}) not found in {key}")
    return hits[nth]


# ---- the checks: each returns what it observes, in the shape of the entry's "expect"

def c_pair_site(p):
    S = engine()
    by, kids, span, i = at(p["verse"], p["before"], p["word"], p["nth"])
    h = int(by[i].head)
    r = int(by[h].head)
    return {"pair_variant": S.PAIR_VARIANT, "first_lemma_in_motion": (by[r].lemma or "").lower() in S.PAIR_MOTION,
            "site": S.pair_site(by, kids, span, i) is not None}


def c_seam_scores(p):
    S = engine()
    out = {}
    for key, before in p["cases"]:
        lines, sents = get(key)
        j = " ".join(lines)
        S.CURRENT_VERSE = key
        try:
            v = S.Verse([j], sents)
            o = len(S.al(j[:j.index(before)]))
            res = [S.score(v, 0, oo, len(S.al(j)), ty, s, ii) for oo, ty, s, ii in v.cands if oo == o]
        finally:
            S.CURRENT_VERSE = None
        if not res:
            out[key] = "no seam"
        elif all(r[0] is None for r in res):
            out[key] = "barred"
        else:
            out[key] = "taken-strength" if max(r[0] for r in res if r[0] is not None) >= S.THRESHOLD else "open-below-threshold"
    return out


def c_engine_layout(p):
    return {f"{k} {band}": [len(x.split()) for x in simulate(k, band)] for k, band in p["cases"]}


def c_source_absent(p):
    import importlib
    mod = importlib.import_module(Path(p["file"]).stem)
    src = inspect.getsource(getattr(mod, p["function"]))
    return {"absent": re.search(p["pattern"], src) is None}


def c_w147_tag_flip(p):
    S = engine()
    for s in get(p["verse"])[1]:
        by, kids, span = S.sp._tree(s)
        for k in by:
            if (by[k].form or "").lower() == p["compound_word"] and by[k].head and \
                    any((by[c].form or "").lower() == "even" for c in kids.get(int(by[k].head), [])):
                h = int(by[k].head)
                gov = S._phrase_gov(h, by)
                prt = [c for c in kids.get(gov, []) if (by[c].form or "").lower() == p["particle"]]
                assert prt, f"{p['verse']}: '{p['particle']}' not on the governor"
                as_adv = S.w147_particle_fills(h, by, kids, span)
                by2 = copy.deepcopy(by)
                for c in prt:
                    by2[c].deprel, by2[c].upos = "compound:prt", "ADP"
                return {"fills_as_advmod": as_adv and all(by[c].deprel == "advmod" for c in prt),
                        "fills_as_compound_prt": S.w147_particle_fills(h, by2, kids, span),
                        "extent_review_entries": len(S.W147_EXTENT_REVIEW)}
    raise AssertionError(f"{p['verse']}: the even-phrase on '{p['compound_word']}' not found")


def c_hold_storage(p):
    SC = REPO / "5-machinery/scripts"
    held = set(json.loads((SC / "held-lines.json").read_text(encoding="utf-8"))["verses"])
    lists = {}
    for f in ("switch-gate-held.txt", "ud-fold-held.txt", "motref-held.txt", "chain3-held.txt", "undo-held.txt",
              "fold-held.txt", "w254-held.txt", "regen-held.txt"):
        x = SC / f
        lists[f] = {ln.split("#")[0].strip() for ln in x.read_text(encoding="utf-8").splitlines()
                    if ln.strip() and not ln.startswith("#")} if x.exists() else set()
    lists["edition-flags holds"] = set(json.loads((SC / "edition-flags.json").read_text(encoding="utf-8")).get("holds", {}))
    out = {f: len(ks - held) for f, ks in lists.items()}
    out["held-lines not in a static list"] = len(held - set().union(*lists.values()))
    return out


def c_register_sentences(p):
    import register_spans as R
    return {"with_stops": R.sentences(p["with_stops"]), "without": R.sentences(p["without"])}


_C8_FLOOR = ["seam_sim.py", "bofm_generate.py", "bofm_v1_fabric.py", "publish_edition.py", "w218.py", "series_groups.py",
             "w222_reach.py", "w225.py", "w212b.py", "w215.py", "set_expressions.py", "w240_reach.py", "register_spans.py"]


def publish_chain():
    """The engine and publish-step scripts, computed (publication (b), T4 / T6: anchor C8's list was static): every script
    publish_edition.py runs ("5-machinery/scripts/<x>.py" in its source), seam_sim / bofm_generate / bofm_v1_fabric /
    register_spans, and every local module any of them imports (ast, imports inside functions too). Repo-relative paths.
    Its floor is C8's old static list (asserted)."""
    import ast
    dirs = [REPO / "5-machinery/scripts", REPO / "5-machinery/parse"]
    local = {p.stem: p for d in dirs for p in d.glob("*.py")}
    pe = (REPO / "5-machinery/scripts/publish_edition.py").read_text(encoding="utf-8")
    todo = ["publish_edition", "seam_sim", "bofm_generate", "bofm_v1_fabric", "register_spans"] + \
        re.findall(r"5-machinery/scripts/(\w+)\.py", pe)
    seen = set()
    while todo:
        m = todo.pop()
        if m in seen or m not in local:
            continue
        seen.add(m)
        for n in ast.walk(ast.parse(local[m].read_text(encoding="utf-8"))):
            if isinstance(n, ast.Import):
                todo += [a.name.split(".")[0] for a in n.names]
            elif isinstance(n, ast.ImportFrom) and n.module and not n.level:
                todo.append(n.module.split(".")[0])
    out = sorted(local[m].relative_to(REPO).as_posix() for m in seen)
    floor = {f"5-machinery/scripts/{x}" for x in _C8_FLOOR}
    assert floor <= set(out), f"publish_chain: the computed list lost {sorted(floor - set(out))}"
    return out


def c_files_absent(p):
    files = publish_chain() if p["files"] == "computed: publish chain" else p["files"]
    return {"absent": not any(re.search(p["pattern"], (REPO / f).read_text(encoding="utf-8")) for f in files)}


CHECKS = {"pair_site": c_pair_site, "seam_scores": c_seam_scores, "engine_layout": c_engine_layout,
          "source_absent": c_source_absent, "w147_tag_flip": c_w147_tag_flip, "hold_storage": c_hold_storage,
          "register_sentences": c_register_sentences, "files_absent": c_files_absent}


def run(entry):
    """(ok, observed): observed equals expect, key by key"""
    try:
        got = CHECKS[entry["check"]](entry["params"])
    except Exception as e:                       # a check that cannot run is a failure, never a pass
        return False, f"error: {type(e).__name__}: {e}"
    return got == entry["expect"], got


def planted(entry):
    """the entry with one expected value made wrong (calibration: it must fail)"""
    e = copy.deepcopy(entry)
    k = sorted(e["expect"])[0]
    x = e["expect"][k]
    e["expect"][k] = (not x) if isinstance(x, bool) else (x + 1) if isinstance(x, int) else \
        (x[:-1] + [x[-1] + 1]) if isinstance(x, list) else (x + "-planted")
    return e


def calibrate(entries):
    published = {"alma 5:35": ["Yea, come unto me and bring forth works of righteousness,",
                               "and ye shall not be hewn down and cast into the fire--"]}
    for k, want in published.items():
        got = simulate(k, "oral")
        assert got == want, f"calibration: the harness must reproduce {k}'s published layout ({got})"
    for e in entries:
        assert not run(planted(e))[0], f"calibration: {e['id']} with a planted wrong expectation must fail"
    ids = [e["id"] for e in entries]
    assert len(ids) == len(set(ids)), "calibration: duplicate entry ids"


def replay():
    """[(id, status, ok, observed)] for every entry, after calibration"""
    entries = json.loads(REGISTRY.read_text(encoding="utf-8"))["entries"]
    calibrate(entries)
    return [(e["id"], e["status"]) + run(e) for e in entries]


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    rows = replay()
    for i, st, ok, _got in rows:
        print(f"  {'ok  ' if ok else 'RED '} {i} [{st}]")
    red = [(i, got) for i, _st, ok, got in rows if not ok]
    print(f"anchor registry: {len(rows)} entries replayed, {len(red)} red")
    for i, got in red:
        print(f"  {i}: observed {got}")
    sys.exit(1 if red else 0)


if __name__ == "__main__":
    main()
