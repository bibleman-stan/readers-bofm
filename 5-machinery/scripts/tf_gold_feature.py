"""Stan's frozen gold as a Text-Fabric module of its own (publication (b), F4; tactical lens T4 / T6). A named gold reader.

    .venv python 5-machinery/scripts/tf_gold_feature.py            build the module for the current gold.json (if new)

  data/tf-gold/<first 12 of gold.json's SHA-256>/
     gold_line.tf   node type VERSE: the verse's gold lines joined " / " - only on verses whose gold is published
     gold_held.tf   node type VERSE: on a verse of an imported chapter that is NOT overlaid, the reason ("retest draw,
                    not done", a typographic defect, ...): a retest-held verse is marked here and has no gold_line
     MANIFEST.json  gold_sha256, base_tf_version and the base MANIFEST's input_commit and v5_hash, counts
  Over the base fabric data/tf/<base> (whose `atu` layer is the engine's pre-gold lines; it differs from the reader where
  gold stands). The base versions are never rewritten (build_tf.py's rule) and neither is a gold module: a new gold.json
  is a new folder. Loaded only explicitly, e.g.
     Fabric(locations=["data/tf/1.0", "data/tf-gold/<sha12>"], modules=[""]).load("gold_line gold_held")
  - never by build_tf.py, tf_calibration.py or anything on the engine side (gold_wall rule 1: "tf-gold", "gold_line").
"""
import hashlib, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from edition_paths import REPO, GOLD_JSON
import gold_layer as gl

TF_DIR = REPO / "data" / "tf"
GOLD_TF = REPO / "data" / "tf-gold"


def base_version():
    vs = [p.name for p in TF_DIR.iterdir() if p.is_dir() and (p / "MANIFEST.json").exists()]
    return sorted(vs, key=lambda v: [int(x) for x in v.split(".")])[-1]


def gold_sha():
    return hashlib.sha256(GOLD_JSON.read_bytes()).hexdigest() if GOLD_JSON.exists() else None


def values(L):
    """({engine key: gold_line}, {engine key: hold reason}) from each chapter's latest entry"""
    line, held = {}, {}
    for e in L.values():
        for ref, lines in e.get("verses", {}).items():
            if ref not in (e.get("held") or {}):
                line[gl.engine_key(ref)] = " / ".join(lines)
        for ref, why in (e.get("held") or {}).items():
            held[gl.engine_key(ref)] = why
    return line, held


def _verse_nodes(api):
    F, Lx = api.F, api.L
    out = {}
    for n in F.otype.s("verse"):
        b = Lx.u(n, otype="book")[0]
        c = F.chapter.v(n) or F.chapter.v(Lx.u(n, otype="chapter")[0])
        out[f"{F.book_id.v(b)} {c}:{F.verse.v(n)}"] = n
    assert "1nephi 1:1" in out and len(out) == 6604, f"tf_gold_feature: verse keys ({len(out)}; {list(out)[:2]})"
    return out


def build():
    from tf.fabric import Fabric
    sha = gold_sha()
    if sha is None:
        print("tf_gold_feature: no gold.json; nothing to build"); return None
    out = GOLD_TF / sha[:12]
    if out.exists() and any(p.is_file() for p in out.glob("*.tf")):
        print(f"tf_gold_feature: {out.name} exists (a gold module is never rewritten)"); return out
    base = base_version()
    api = Fabric(locations=str(TF_DIR / base), silent="deep").load("book_id chapter verse", silent="deep")
    vn = _verse_nodes(api)
    line, held = values(gl.latest(gl.load()))
    missing = sorted((set(line) | set(held)) - set(vn))
    assert not missing, f"tf_gold_feature: verses not in the base fabric: {missing[:5]}"
    out.mkdir(parents=True, exist_ok=True)
    meta = {"": {"name": "bofm gold", "gold_sha256": sha, "base_tf_version": base},
            "gold_line": {"valueType": "str", "description": "Stan's frozen gold lines for the verse, joined ' / ' (node type "
                          "verse); absent where no gold is published - including retest-held verses (see gold_held)"},
            "gold_held": {"valueType": "str", "description": "on a verse of an imported chapter whose gold is not overlaid: "
                          "the reason (a retest draw, a typographic defect); the reader shows the pre-gold line there"}}
    TF = Fabric(locations=str(out), silent="deep")
    ok = TF.save(nodeFeatures={"gold_line": {vn[k]: v for k, v in line.items()},
                               "gold_held": {vn[k]: v for k, v in held.items()}},
                 metaData=meta, location=str(out), module="", silent="deep")
    assert ok is not False, "tf_gold_feature: Text-Fabric did not save"
    # calibration of check()'s direct reader against what Text-Fabric wrote: it must read back exactly these values
    for feat, want in (("gold_line", line), ("gold_held", held)):
        got = parse_tf(out / f"{feat}.tf")
        assert got == {vn[k]: v for k, v in want.items()}, f"tf_gold_feature: parse_tf misreads {feat}.tf"
    bm = json.loads((TF_DIR / base / "MANIFEST.json").read_text(encoding="utf-8"))
    (out / "MANIFEST.json").write_text(json.dumps({
        "dataset": "bofm-gold", "gold_sha256": sha, "base_tf_version": base,
        "base_input_commit": bm.get("input_commit"), "base_v5_hash": bm.get("v5_hash"),
        "counts": {"gold_line": len(line), "gold_held": len(held)},
        "nodes": {k: vn[k] for k in sorted(set(line) | set(held))},
        "note": "the base atu layer is the engine's pre-gold lines; it differs from the reader where gold stands"},
        indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"tf_gold_feature: built {out.relative_to(REPO)} ({len(line)} gold_line, {len(held)} gold_held)")
    return out


def parse_tf(path):
    """{node: value} from a Text-Fabric node-feature file, read directly (no Text-Fabric needed, so the pre-commit hook's
    interpreter can check it): header lines start with @, then a blank line, then "n<TAB>v", "n-m<TAB>v" or "v" (the
    next node)."""
    out, node, body = {}, 0, False
    unesc = lambda s: s.replace("\\t", "\t").replace("\\n", "\n").replace("\\\\", "\\")
    for ln in Path(path).read_text(encoding="utf-8").split("\n"):
        if not body:
            body = ln == ""
            continue
        if ln == "":
            continue
        head, tab, val = ln.partition("\t")
        if tab and re.fullmatch(r"\d+(-\d+)?", head):
            a, _, b = head.partition("-")
            for n in range(int(a), int(b or a) + 1):
                out[n] = unesc(val)
            node = int(b or a)
        else:
            node += 1
            out[node] = unesc(ln)
    return out


def check(L):
    """gold_wall rule 6: the module for the current gold.json exists with its MANIFEST naming that sha, gold_line is empty
    on every held verse, and it carries exactly the published gold lines (nodes from the MANIFEST's map, which build()
    took from the base fabric). [] when green."""
    sha = gold_sha()
    if sha is None:
        return []
    out = GOLD_TF / sha[:12]
    if not out.exists():
        return [f"no data/tf-gold module for the current gold.json ({sha[:12]})"]
    man = json.loads((out / "MANIFEST.json").read_text(encoding="utf-8"))
    red = [] if man.get("gold_sha256") == sha else [f"{out.name}'s MANIFEST names another gold.json"]
    node = man.get("nodes") or {}
    gl_, gh_ = parse_tf(out / "gold_line.tf"), parse_tf(out / "gold_held.tf")
    line, held = values(L)
    missing = sorted((set(line) | set(held)) - set(node))
    if missing:
        return red + [f"the MANIFEST's node map lacks {missing[:3]}"]
    for k in held:
        if gl_.get(node[k]):
            red.append(f"gold_line is set on the held verse {k}")
        if gh_.get(node[k]) != held[k]:
            red.append(f"gold_held does not mark the held verse {k}")
    got = {k: gl_[n] for k, n in node.items() if gl_.get(n)}
    if got != line or len(gl_) != len(line):
        red.append(f"gold_line differs from gold.json ({len(gl_)} values, {len(line)} expected)")
    return red


def calibrate(L):
    """check()'s must-not and must-finds, on a temporary copy of the current module: the untouched copy is green; a gold
    line planted on a held verse, an altered gold line, and a MANIFEST naming another gold.json are each red. Returns the
    failures ([] when calibrated, or when there is no module to copy - check() reports that case itself)."""
    import shutil, tempfile
    global GOLD_TF
    sha = gold_sha()
    src = GOLD_TF / sha[:12] if sha else None
    if not src or not (src / "MANIFEST.json").exists():
        return []
    line, held = values(L)
    if not line:
        return []  # nothing published: check() has no value to compare, and the held-verse test below needs no plant
    keep, fails = GOLD_TF, []
    with tempfile.TemporaryDirectory() as td:
        try:
            GOLD_TF = Path(td)
            dst = GOLD_TF / sha[:12]
            shutil.copytree(src, dst)
            man = json.loads((dst / "MANIFEST.json").read_text(encoding="utf-8"))
            f = dst / "gold_line.tf"
            orig = f.read_text(encoding="utf-8")
            if check(L):
                fails.append("must-not: the untouched copy is red")
            if held:  # (a gold.json with every retest done has no held verse to plant on)
                f.write_text(orig.rstrip("\n") + f"\n{man['nodes'][sorted(held)[0]]}\tplanted / line\n", encoding="utf-8")
                if not any("held verse" in x for x in check(L)):
                    fails.append("must-find: a gold line on a held verse")
            lk = sorted(line)[0]
            esc = line[lk].replace("\\", "\\\\").replace("\t", "\\t").replace("\n", "\\n")
            f.write_text(orig.replace(esc, "changed / line", 1), encoding="utf-8")
            if not any("differs" in x for x in check(L)):
                fails.append("must-find: an altered gold line")
            f.write_text(orig, encoding="utf-8")
            man["gold_sha256"] = "0" * 64
            (dst / "MANIFEST.json").write_text(json.dumps(man), encoding="utf-8")
            if not any("another gold.json" in x for x in check(L)):
                fails.append("must-find: a MANIFEST naming another gold.json")
        finally:
            GOLD_TF = keep
    return fails


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    build()
