"""TF 1.1 line labels, the ENGINE side (design v5 / v5.1; atu-method's wall ruling 2026-12-15 (a)): who laid each line break
of the engine's edition - `engine` or `other` - before any gold. It reads the input edition (v4-assembled), the engine's
edition (v5-pregold), the engine's own raw run, and the tracked hold sources; never the reader's edition, never gold. The
gold overlay (tf_gold_feature.py) is the only writer of public label features; this file writes the engine table it reads.

    .venv python 5-machinery/scripts/tf_labels.py <raw seam_sim run folder> [<out>; default data/engine-labels/pregold.json]

The raw run must have been made with A1_VETO_OUT=<run>-a1veto.tsv (its count must equal the run's own log line).
The table describes v5-pregold's line starts, NOT the reader's edition (its "describes" header says so). Its only readers are
this file and the gold overlay (atu-method 2026-12-15, landing (i)); the overlay's other_readers() check (it reads the whole
tree, so it lives on the gold side) refuses if any other code, site, TF or MANIFEST file names it. It goes stale whenever
v5-pregold changes: the overlay then lays no labels.

Label, per line start of a pregold verse (a verse's first line has none):
  engine  iff the verse is not curated (the union of held-lines.json, final-pins.json, stan-overrides.json, overrides.json
          and every list hold_drift reads: design v5.1 section 5), the offset is a line start of the engine's output layout
          (the run's oral band) and not of the input, and a row of the run's changed-oral.json names it;
  other   otherwise.
s_type_engine: the naming row's S-types, on `engine` only. Offsets: letters and digits after lowering (the engine's unit).
"""
import ast, hashlib, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from edition_paths import REPO, PREGOLD

ASSEMBLED = REPO / "data/text-files/v4-assembled"
# outside the TF folders on purpose (atu-method 2026-12-15, anchor C8 route (ii)): the engine's own output
TABLE_REL = "data/engine-labels/pregold.json"
TABLE = REPO / TABLE_REL
DESCRIBES = "v5-pregold line starts, not the reader's edition; use the gold module's break_source"
STYPE = re.compile(r"(M88\+S-c|S-[a-z])(\+S-[a-z])*")
# the known under-label (atu-method 2026-12-15): curated by the union though an m140 release outranks the hold, so the
# reader shows the engine's lines there; labelled `other`. A count only; the build refuses if it moves until re-reported
UNDER_LABEL_M140 = 6
_al = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())


def bookkey(name):
    b = re.sub(r"^\d+-|-2020.*$", "", Path(name).stem)
    return "words-of-mormon" if b == "words_of_mormon" else b.replace("_", "")


def edition(folder):
    out = {}
    for f in sorted(Path(folder).glob("*-v5.txt")):
        cur = None
        for ln in f.read_text(encoding="utf-8").splitlines():
            if re.fullmatch(r"\d+:\d+", ln.strip()):
                cur = f"{bookkey(f.name)} {ln.strip()}"
                out[cur] = []
            elif ln.strip() and cur:
                out[cur].append(ln.strip())
    return out


def starts(lines):
    acc, s = 0, []
    for ln in lines[:-1]:
        acc += len(_al(ln))
        s.append(acc)
    return s


def _keys(path, field=None):
    d = json.loads(Path(path).read_text(encoding="utf-8"))
    return set(d[field] if field else d)


def _listed(path):
    p = Path(path)
    if not p.exists():
        return set()
    return {ln.split("#", 1)[0].strip() for ln in p.read_text(encoding="utf-8").splitlines()
            if ln.strip() and not ln.lstrip().startswith("#") and ln.split("#", 1)[0].strip()}


def _dash_held():
    for node in ast.parse((HERE / "seam_sim.py").read_text(encoding="utf-8")).body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == "DASH_HELD" for t in node.targets):
            return set(ast.literal_eval(node.value))
    raise SystemExit("tf_labels: DASH_HELD not found in seam_sim.py")


def curated_sources(run):
    src = {"held-lines.json": _keys(HERE / "held-lines.json", "verses"),
           "final-pins.json": _keys(REPO / "data/text-files/v4-editorial/final-pins.json", "pins"),
           "stan-overrides.json": _keys(HERE / "stan-overrides.json", "verses"),
           "overrides.json": _keys(REPO / "data/text-files/v4-editorial/overrides.json"),
           "drift-held.json": _keys(HERE / "drift-held.json", "verses"),
           "edition-flags holds": set(json.loads((HERE / "edition-flags.json").read_text(encoding="utf-8")).get("holds", {})),
           "DASH_HELD": _dash_held(),
           "review-held.txt": _listed(Path(run) / "review-held.txt")}
    for n in ("ud-fold-held.txt", "switch-gate-held.txt", "motref-held.txt", "chain3-held.txt", "undo-held.txt",
              "fold-held.txt", "w254-held.txt", "regen-held.txt"):
        src[n] = _listed(HERE / n)
    return src


def label_verse(inp, eng, pub, rows, curated):
    """[(offset, label, s_type)] for each line start of `pub` (the pregold verse)"""
    I, E = set(starts(inp)), set(starts(eng))
    out = []
    for x in starts(pub):
        if not curated and x in E and x not in I and x in rows:
            out.append((x, "engine", rows[x]))
        else:
            out.append((x, "other", ""))
    return out


def calibrate():
    """synthetic stand-ins (invented words, an invented verse; no real verse): every rule's must-find and must-not"""
    inp = ["Alpha beta gamma delta epsilon zeta."]
    eng = ["Alpha beta", "gamma delta", "epsilon zeta."]           # breaks at 9 and 19
    rows = {9: "S-a", 19: "M88+S-c"}
    assert label_verse(inp, eng, eng, rows, False) == [(9, "engine", "S-a"), (19, "engine", "M88+S-c")], "must-find: engine"
    assert all(l == "other" for _, l, _ in label_verse(inp, eng, eng, rows, True)), "must-not: a curated verse"
    assert label_verse(inp, eng, eng, {9: "S-a"}, False)[1] == (19, "other", ""), "must-not: an engine break with no row"
    inp2 = ["Alpha beta", "gamma delta epsilon zeta."]
    assert label_verse(inp2, eng, eng, rows, False)[0] == (9, "other", ""), "must-not: an input break"
    pub = ["Alpha beta gamma", "delta epsilon zeta."]              # a later step cut where the engine did not
    assert label_verse(inp, eng, pub, rows, False) == [(14, "other", "")], "must-not: a post-engine cut"
    assert starts(["One-two", "three"]) == [6], "offsets: a hyphen is no letter"
    assert STYPE.fullmatch("M88+S-c") and STYPE.fullmatch("S-a+S-h") and not STYPE.fullmatch("M88+S-a") \
        and not STYPE.fullmatch("S-") and not STYPE.fullmatch(""), "vocabulary"


def pregold_sha():
    """the engine edition's fingerprint: file names and LF-normalised bytes of v5-pregold"""
    h = hashlib.sha256()
    for f in sorted(PREGOLD.glob("*-v5.txt")):
        h.update(f.name.encode() + b"\0" + f.read_bytes().replace(b"\r\n", b"\n"))
    return h.hexdigest()


def build(run, out_path=TABLE):
    run, out_path = Path(run).resolve(), Path(out_path)
    calibrate()
    vf, lf = run.parent / (run.name + "-a1veto.tsv"), run.parent / (run.name + ".log")
    assert vf.exists(), "tf_labels: the raw run wrote no A1_VETO_OUT list - refused"
    veto = [ln for ln in vf.read_text(encoding="utf-8").splitlines() if ln.strip()]
    m = re.search(r"displacement veto held (\d+) verse-bands", lf.read_text(encoding="utf-8", errors="replace"))
    assert m and int(m.group(1)) == len(veto), "tf_labels: the veto list differs from the run's log line - refused"
    inp, pub, eng = edition(ASSEMBLED), edition(PREGOLD), edition(run / "oral")
    assert set(inp) == set(pub) == set(eng) and len(pub) == 6604, "tf_labels: the editions do not share 6604 verses"
    src = curated_sources(run)
    curated = set().union(*src.values())
    for n, ks in src.items():
        assert ks and ks <= set(pub), f"tf_labels: source {n} is empty or names no verse"
    rows = {}
    for r in json.loads((run / "changed-oral.json").read_text(encoding="utf-8")):
        for b in r["breaks"]:
            if b.get("tf"):
                pa, ty = b["tf"].split("|", 1)
                rows.setdefault(r["ref"], {}).setdefault(int(pa), ty)
    labels = {v: label_verse(inp[v], eng[v], pub[v], rows.get(v, {}), v in curated) for v in sorted(pub)}
    vals = [t for ls in labels.values() for t in ls]
    assert all(l in ("engine", "other") for _, l, _ in vals), "tf_labels: closed vocabulary"
    assert all(STYPE.fullmatch(t) for _, l, t in vals if l == "engine") and not any(t for _, l, t in vals if l == "other")
    m140 = _listed(HERE / "m140-released.txt")
    under = (m140 & curated) - src["final-pins.json"]
    assert all(pub[v] == eng[v] for v in under), "tf_labels: an m140-outranked verse does not show the engine's lines"
    assert len(under) == UNDER_LABEL_M140, \
        f"tf_labels: {len(under)} verses curated though an m140 release outranks the hold (expected {UNDER_LABEL_M140}) - re-report"
    table = {"describes": DESCRIBES,
             "about": "TF 1.1 engine-side line labels (pre-gold); the gold overlay in tf_gold_feature.py writes the public "
                      "features from this table. Offsets: letters and digits before the line start.",
             "pregold_sha256": pregold_sha(), "under_label_m140": len(under),
             "labels": {v: [list(t) for t in ls] for v, ls in labels.items() if ls}}
    out_path.parent.mkdir(parents=True, exist_ok=True)
    # one verse per line, so an engine republish diffs verse by verse
    head = "".join(f"{json.dumps(k)}: {json.dumps(table[k], ensure_ascii=False)},\n" for k in sorted(table) if k != "labels")
    text = "{\n" + head + '"labels": {\n' + ",\n".join(
        f"{json.dumps(v)}: {json.dumps(ls, separators=(',', ':'))}" for v, ls in sorted(table["labels"].items())) + "\n}\n}\n"
    assert json.loads(text) == table, "tf_labels: the written table does not read back"
    out_path.write_text(text, encoding="utf-8", newline="\n")
    n = sum(1 for _, l, _ in vals if l == "engine")
    print(f"tf_labels: {len(vals)} line starts, engine {n}, other {len(vals) - n}; under-label (m140) {len(under)}")
    return table


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) not in (2, 3):
        print(__doc__); sys.exit(2)
    build(*sys.argv[1:])
