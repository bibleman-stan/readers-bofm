"""Step provenance's tag table (design v4 A3, v5 A3, v5.1 C8): each bracket tag a seam bar can carry, mapped to its public
ID - the class word (grammar / ruling / ours / undecided / tendency) and the rule IDs the tag cites, never the tag's free
text. The committed table (provenance_tags.json) is the authority; this module extracts the tags from the source and
checks the table against them.

Scope (C8): the strings that can reach a None return of seam_sim.score() - score's own literals and those of the
functions whose results feed its None returns (the variable sources: w71_barred, grammar_bar, subj_interposed,
_address_edge_bar, at1_bar, _w143_subj_cut), followed through the functions they call and through module imports.

Checks:
  - commit time (calibrate, run by `python provenance_tags.py --check`): every tag extracted from the source has a row;
  - build time (provenance.public_seam): every tag the run's carrier saw has a row; an unmapped tag stops the build and
    the stop prints only the tag's first word.

`--write [--seen <provenance-seam.json>]` regenerates the table: rows kept as committed (a hand row is never
overwritten), new tags added with their derived ID, the seen column refreshed from a run's carrier."""
import ast, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TABLE = HERE / "provenance_tags.json"
SOURCES = ["score", "w71_barred", "grammar_bar", "subj_interposed", "_address_edge_bar", "at1_bar", "_w143_subj_cut"]
CLASSES = ("grammar", "ruling", "ours", "undecided", "tendency")
_ID = re.compile(r"FW-[A-Z0-9]+(?:-[A-Z0-9]+)*(?: \(\d+\))?"        # framework IDs, FW-WT-PAIR (1)
                 r"|SEAM_[A-Z0-9_]+|BOFM-[A-Z0-9-]+"                 # switches, BoFM rules
                 r"|\b[A-Z][A-Z0-9]*_[A-Z0-9_]+\b"                    # engine constants named in a tag (W146_PAIRFIX)
                 r"|\b[wma]\d+[a-z]?(?: \([a-z0-9]+\)(?:/\([a-z0-9]+\))?)?(?: rev \d+| v\d+| [A-Z]\b)?"   # w / m / a rulings
                 r"|\bG\d+\b|\bV\d\b")
_TAGLIKE = re.compile(r"^(?:" + "|".join(CLASSES) + r"|no seam|outer-content seam)\b|" + _ID.pattern)


def _fns(path):
    t = ast.parse(Path(path).read_text(encoding="utf-8"))
    fns = {n.name: n for n in t.body if isinstance(n, ast.FunctionDef)}
    for n in t.body:       # module-level `from X import Y as Z`: Z is X's function Y (the scan follows imports, C4)
        if isinstance(n, ast.ImportFrom) and n.module and (Path(path).parent / f"{n.module}.py").exists():
            mt = ast.parse((Path(path).parent / f"{n.module}.py").read_text(encoding="utf-8"))
            mf = {m.name: m for m in mt.body if isinstance(m, ast.FunctionDef)}
            for a_ in n.names:
                if a_.name in mf and (a_.asname or a_.name) not in fns:
                    fns[a_.asname or a_.name] = mf[a_.name]
    return fns


def _tags_in(fn):
    out = set()
    for n in ast.walk(fn):
        s = n.value if isinstance(n, ast.Constant) and isinstance(n.value, str) else (
            n.values[0].value if isinstance(n, ast.JoinedStr) and n.values and isinstance(n.values[0], ast.Constant) else None)
        m = re.match(r"\[([^\]]*)\]", s) if isinstance(s, str) else None
        if m and _TAGLIKE.search(m.group(1)):
            out.add(m.group(1))
    return out


def extract(seam_sim_path=HERE / "seam_sim.py"):
    """the tags that can reach a None return of score() (C8's scope)"""
    fns = _fns(seam_sim_path)
    callees = lambda f: {n.func.id for n in ast.walk(fns[f]) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
                         and n.func.id in fns}
    seen, stack = set(), list(SOURCES[1:])
    while stack:
        f = stack.pop()
        if f in seen or f not in fns:
            continue
        seen.add(f)
        stack += [c for c in callees(f) if c not in seen and _tags_in(fns[c])]
    out = set()
    for f in ["score"] + sorted(seen):
        out |= _tags_in(fns[f])
    return out


def derive(tag):
    """a tag's public ID: its class word, then the IDs it cites in order, free text dropped; None if it has neither"""
    w0 = tag.split()[0] if tag.split() else ""
    ids = []
    for m in _ID.finditer(tag):
        if m.group(0) not in ids:
            ids.append(m.group(0))
    parts = ([w0] if w0 in CLASSES else []) + ids
    return " ".join(parts) or None


def bar_verdict(why):
    """the carrier's verdict for a seam score() bars (v4 A3, v5 A3): the bracket tag only, never the reason's text. 'a side
    under 3 words' is step 3's floor, not a bar; a reason with no tag reads untagged-bar:<12 hex of its sha256>, which
    the build checks against the committed list of known untagged reasons (by hash: the text is never printed)"""
    import hashlib
    w0 = why[0] if why and isinstance(why[0], str) else ""
    if w0 == "a side under 3 words":
        return "floor:side-under-3"
    m_ = re.match(r"\[([^\]]*)\]", w0)
    if not m_:
        return "untagged-bar:" + hashlib.sha256(w0.encode("utf-8")).hexdigest()[:12]
    return ("undecided:" if m_.group(1).startswith("undecided") else "barred:") + m_.group(1)


def load(path=TABLE):
    return json.loads(Path(path).read_text(encoding="utf-8"))["rows"]


def known_untagged(path=TABLE):
    """the committed hashes of the untagged reasons a build may meet"""
    return set(json.loads(Path(path).read_text(encoding="utf-8")).get("untagged", []))


def public_id(tag, rows):
    """the committed row's ID for a tag; KeyError if the table has no row"""
    return rows[tag]["id"]


def check(rows, tags):
    """every tag has a row with an ID (commit-time: the source's tags; build-time: the run's). Returns the missing."""
    return sorted(t for t in tags if t not in rows or not rows[t].get("id"))


def _calibrate():
    """m23: the derivation keeps IDs and drops free text; a tag with neither class nor ID derives nothing (a hand row);
    check() finds a missing row"""
    assert derive("grammar FW-SEAM-SC: restrictive apposition, w79") == "grammar FW-SEAM-SC w79", derive(
        "grammar FW-SEAM-SC: restrictive apposition, w79")
    assert derive("w128 (ii) applied to a pair topic: unruled, review") == "w128 (ii)"
    assert derive("ruling m105, FW-RBAR-SUBJ: SEAM_SUBJECT_BAR_ALL") == "ruling m105 FW-RBAR-SUBJ SEAM_SUBJECT_BAR_ALL"
    assert derive("ours m106 / V2, w83") == "ours m106 V2 w83" and derive("w128 (i)/(ii), m105") == "w128 (i)/(ii) m105"
    assert derive("no seam") is None and derive("grammar") == "grammar"
    assert check({"a": {"id": "x"}}, {"a", "b"}) == ["b"], "calibration: check must find a missing row"
    # bar_verdict: a tag; undecided; the floor; the untagged-bar fixture (a reason with no tag maps to it, by hash only)
    assert bar_verdict(["[grammar FW-BAR-NP] a noun phrase (x / y)"]) == "barred:grammar FW-BAR-NP"
    assert bar_verdict(["[undecided w60] either way"]) == "undecided:undecided w60"
    assert bar_verdict(["a side under 3 words"]) == "floor:side-under-3"
    u_ = bar_verdict(["a reason with no tag (and / its words)"])
    assert re.fullmatch(r"untagged-bar:[0-9a-f]{12}", u_) and "words" not in u_, f"calibration: untagged-bar ({u_})"


_calibrate()


if __name__ == "__main__":
    tags = extract()
    if "--write" in sys.argv:
        old = load() if TABLE.exists() else {}
        seen = set()
        if "--seen" in sys.argv:
            d = json.loads(Path(sys.argv[sys.argv.index("--seen") + 1]).read_text(encoding="utf-8"))
            seen = {g[4].split(":", 1)[1] for vs in d["carrier"].values() for c in vs.values() for g in c["gaps"]
                    if g[4].startswith(("barred:", "undecided:"))}
        rows = {}
        for t in sorted(tags | set(old)):
            r = dict(old.get(t) or {"id": derive(t), "hand": False})
            r["in_source"] = t in tags
            if "--seen" in sys.argv:
                r["seen"] = t in seen
            rows[t] = r
        unt = sorted(known_untagged()) if TABLE.exists() else []
        TABLE.write_text(json.dumps({"about": "step provenance's tag table (4-process/design-step-provenance-v5.1-2026-12-14.md "
                                              "C8): each seam-bar tag and its public ID; hand rows are written by hand; "
                                              "untagged: the sha256 (12 hex) of each known untagged bar reason",
                                     "rows": rows, "untagged": unt}, ensure_ascii=False, indent=1, sort_keys=True) + "\n",
                         encoding="utf-8")
        print(f"{len(rows)} rows ({sum(1 for r in rows.values() if r.get('seen'))} seen); "
              f"no ID: {[t for t, r in rows.items() if not r['id']]}")
    if "--check" in sys.argv:
        miss = check(load(), tags)
        if miss:
            sys.exit(f"provenance tag table: {len(miss)} source tag(s) without a row: {miss}")
        print(f"provenance tag table: all {len(tags)} source tags have a row")
