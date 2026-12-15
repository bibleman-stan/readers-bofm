"""Stan's frozen gold as a Text-Fabric module of its own (publication (b), F4; tactical lens T4 / T6). A named gold reader.

    .venv python 5-machinery/scripts/tf_gold_feature.py            build the module for the current gold.json (if new)

  data/tf-gold/<first 12 of gold.json's SHA-256>/
     gold_line.tf   node type VERSE: the verse's gold lines joined " / " - only on verses whose gold is published
     gold_held.tf   node type VERSE: on a verse of an imported chapter that is NOT overlaid, the reason ("retest draw,
                    not done", a typographic defect, ...): a retest-held verse is marked here and has no gold_line
     break_source.tf   node type ATU (TF 1.1 line labels; modules built on base 1.1 or later): on the atu opening each
     s_type_engine.tf  line after a verse's first, who laid that break - engine / other - and, on engine only, its S-types
     MANIFEST.json  gold_sha256, base_tf_version and the base MANIFEST's input_commit and v5_hash, counts, "labels" (the
                    label features, or "none (<why>)": a module without labels is never a pass for labels)
  Over the base fabric data/tf/<base> (whose `atu` layer is the engine's pre-gold lines; it differs from the reader where
  gold stands). The base versions are never rewritten (build_tf.py's rule) and neither is a gold module: a new gold.json
  is a new folder. A module's node ids are its base's: load it only with the base its header names (locations() refuses a
  mismatch; base 1.1's atu ids are not 1.0's). Loaded only explicitly, e.g.
     Fabric(locations=locations("data/tf-gold/<sha12>"), modules=[""]).load("gold_line gold_held break_source")
  - never by build_tf.py, tf_calibration.py or anything on the engine side (gold_wall rule 1: "tf-gold", "gold_line").
Line labels come from tf_labels.py's engine table (data/engine-labels/pregold.json; pre-gold, never public by
itself). overlay_labels() is the only writer of public label values (atu-method's wall ruling 2026-12-15 (b)-(d)).
"""
import hashlib, json, re, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from edition_paths import REPO, GOLD_JSON
import gold_layer as gl
import tf_labels as tl

TF_DIR = REPO / "data" / "tf"
GOLD_TF = REPO / "data" / "tf-gold"


def base_version():
    vs = [p.name for p in TF_DIR.iterdir() if p.is_dir() and (p / "MANIFEST.json").exists()]
    return sorted(vs, key=lambda v: [int(x) for x in v.split(".")])[-1]


def gold_sha():
    return hashlib.sha256(GOLD_JSON.read_bytes()).hexdigest() if GOLD_JSON.exists() else None


def module_base(module):
    """the base TF version a gold module was built on: its feature headers' base_tf_version, which must agree with each
    other and with its MANIFEST's (a module's node ids are that base's ids)"""
    module = Path(module)
    seen = set()
    for f in sorted(module.glob("*.tf")):
        for ln in f.read_text(encoding="utf-8").split("\n"):
            if not ln.startswith("@"):
                break
            if ln.startswith("@base_tf_version="):
                seen.add(ln.split("=", 1)[1])
    man = json.loads((module / "MANIFEST.json").read_text(encoding="utf-8")).get("base_tf_version")
    if len(seen) != 1 or man not in seen:
        raise ValueError(f"tf_gold_feature: {module.name}'s base is not one version (headers {sorted(seen)}, MANIFEST {man})")
    return man


def locations(module, base=None):
    """[base fabric, module] for Fabric(locations=...): the base comes from the module's own header. A caller that asks
    for another base (e.g. "the current one") is refused - pairing a module with another base's node ids is wrong."""
    b = module_base(module)
    if base is not None and base != b:
        raise ValueError(f"tf_gold_feature: {Path(module).name} was built on base {b}, not {base} - refused")
    if not (TF_DIR / b / "MANIFEST.json").exists():
        raise ValueError(f"tf_gold_feature: {Path(module).name}'s base data/tf/{b} is missing")
    return [str(TF_DIR / b), str(module)]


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
    api = Fabric(locations=str(TF_DIR / base), silent="deep").load("book_id chapter verse atu_text", silent="deep")
    vn = _verse_nodes(api)
    L = gl.latest(gl.load())
    line, held = values(L)
    missing = sorted((set(line) | set(held)) - set(vn))
    assert not missing, f"tf_gold_feature: verses not in the base fabric: {missing[:5]}"
    labelled, status = _labels(api, vn, L)
    out.mkdir(parents=True, exist_ok=True)
    meta = {"": {"name": "bofm gold", "gold_sha256": sha, "base_tf_version": base},
            "gold_line": {"valueType": "str", "description": "Stan's frozen gold lines for the verse, joined ' / ' (node type "
                          "verse); absent where no gold is published - including retest-held verses (see gold_held)"},
            "gold_held": {"valueType": "str", "description": "on a verse of an imported chapter whose gold is not overlaid: "
                          "the reason (a retest draw, a typographic defect); the reader shows the pre-gold line there"}}
    feats = {"gold_line": {vn[k]: v for k, v in line.items()}, "gold_held": {vn[k]: v for k, v in held.items()}}
    if labelled:
        bs, st, block = labelled
        feats.update(break_source=bs, s_type_engine=st)
        meta["break_source"] = {"valueType": "str", "description": "node type atu, on the atu opening each line after a "
                                "verse's first: who laid that line break - engine (the engine made it, on a verse no hold, pin "
                                "or override curates, and no gold lays or holds) or other (the input, a curated layout, or "
                                "gold); TF 1.1 labels"}
        meta["s_type_engine"] = {"valueType": "str", "description": "node type atu, on break_source=engine only: the "
                                 "S-types of the engine row that made the break, (M88\\+S-c|S-[a-z])(\\+S-[a-z])*"}
    TF = Fabric(locations=str(out), silent="deep")
    ok = TF.save(nodeFeatures=feats, metaData=meta, location=str(out), module="", silent="deep")
    assert ok is not False, "tf_gold_feature: Text-Fabric did not save"
    # calibration of check()'s direct reader against what Text-Fabric wrote: it must read back exactly these values
    for feat, want in feats.items():
        assert parse_tf(out / f"{feat}.tf") == want, f"tf_gold_feature: parse_tf misreads {feat}.tf"
    bm = json.loads((TF_DIR / base / "MANIFEST.json").read_text(encoding="utf-8"))
    man = {"dataset": "bofm-gold", "gold_sha256": sha, "base_tf_version": base,
           "base_input_commit": bm.get("input_commit"), "base_v5_hash": bm.get("v5_hash"),
           "counts": {"gold_line": len(line), "gold_held": len(held)},
           "nodes": {k: vn[k] for k in sorted(set(line) | set(held))}, "labels": status,
           "note": "the base atu layer is the engine's pre-gold lines; it differs from the reader where gold stands"}
    if labelled:
        man.update(block)
    (out / "MANIFEST.json").write_text(json.dumps(man, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    assert module_base(out) == base
    print(f"tf_gold_feature: built {out.relative_to(REPO) if out.is_relative_to(REPO) else out} on base {base} ({len(line)} gold_line, {len(held)} gold_held)")
    if labelled:
        print(f"tf_gold_feature: labels {status}: {block['label_counts']}")
    else:
        print(f"tf_gold_feature: LABELS {status.upper()} - this module carries no line labels; not a pass for labels")
    return out


def _atu_starts(api, vn):
    """{verse: {letters-and-digits offset: atu node}} for every atu after a verse's first (the base's line starts)"""
    F, Lx = api.F, api.L
    out = {}
    for k, v in vn.items():
        acc, d = 0, {}
        for i, a in enumerate(Lx.d(v, otype="atu")):
            if i:
                d[acc] = a
            acc += len(tl._al(F.atu_text.v(a) or ""))
        out[k] = d
    return out


def _labels(api, vn, L):
    """((break_source, s_type_engine, the MANIFEST block), status), or (None, "none (<why>)") - never stale labels"""
    if not tl.TABLE.exists():
        return None, "none (no engine table)"
    check_readers()
    table = json.loads(tl.TABLE.read_text(encoding="utf-8"))
    assert table.get("describes") == tl.DESCRIBES, "tf_gold_feature: the engine table lacks its describes header"
    if table["pregold_sha256"] != tl.pregold_sha():
        return None, "none (engine table stale)"
    label_calibrate()
    pub, block = overlay_labels(table, L)
    assert set(pub) <= set(vn), "tf_gold_feature: the engine table names verses the base lacks"
    starts = _atu_starts(api, vn)
    if any({x for x, _, _ in pub.get(k, [])} != set(d) for k, d in starts.items()):
        return None, "none (base TF stale: its atu layer is not the table's pre-gold edition)"
    bs = {starts[k][x]: lab for k, ls in pub.items() for x, lab, _ in ls}
    st = {starts[k][x]: t for k, ls in pub.items() for x, lab, t in ls if lab == "engine"}
    return (bs, st, block), "break_source, s_type_engine"


# the engine table's only readers (landing (i)): any other code, site, TF or MANIFEST file naming it is refused. It reads
# the whole tree, gold included, so it lives here on the gold side, not in tf_labels.py
TABLE_READERS = {"5-machinery/scripts/tf_labels.py", "5-machinery/scripts/tf_gold_feature.py", tl.TABLE_REL}
READER_SUFFIX = {".py", ".pyw", ".js", ".mjs", ".html", ".htm", ".json", ".tf", ".ps1", ".sh", ".bat", ".cmd", ".yml",
                 ".yaml", ".toml", ".cfg", ".ini", ".txt", ".css", ".ipynb"}
READER_PAT = re.compile(r"engine-labels")


def other_readers(root=REPO, files=None):
    """tracked or new (not ignored) code, site, TF and MANIFEST files under `root` naming the engine table, other than
    its writer, this overlay and the table itself. Docs (.md) may name it; they read nothing."""
    if files is None:
        out = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                             capture_output=True, check=True).stdout.decode("utf-8")
        files = sorted({f for f in out.split("\0") if f})
    hits = []
    for f in files:
        if f in TABLE_READERS or Path(f).suffix.lower() not in READER_SUFFIX:
            continue
        try:
            txt = (Path(root) / f).read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        if READER_PAT.search(txt):
            hits.append(f)
    return hits


def readers_calibrate():
    """other_readers()'s must-finds (a planted script, a planted TF MANIFEST) and must-nots (the writer, this overlay, a
    doc, an unrelated script), in a temporary tree"""
    with tempfile.TemporaryDirectory() as td:
        t = Path(td)
        plant = {"5-machinery/scripts/planted_reader.py": f'p = "{tl.TABLE_REL}"\n',
                 "data/tf/9.9/MANIFEST.json": '{"from": "data/engine-labels/"}\n',
                 "5-machinery/scripts/tf_labels.py": f'TABLE = "{tl.TABLE_REL}"\n',
                 "5-machinery/scripts/tf_gold_feature.py": f'TABLE = "{tl.TABLE_REL}"\n',
                 "Open-Work.md": f"the table at {tl.TABLE_REL}\n", "5-machinery/scripts/other.py": "x = 1\n"}
        for f, s in plant.items():
            (t / f).parent.mkdir(parents=True, exist_ok=True)
            (t / f).write_text(s, encoding="utf-8")
        got = other_readers(t, sorted(plant))
    assert got == ["5-machinery/scripts/planted_reader.py", "data/tf/9.9/MANIFEST.json"], f"other_readers calibration: {got}"


def check_readers():
    readers_calibrate()
    hits = other_readers()
    if hits:
        raise SystemExit(f"tf_gold_feature: {tl.TABLE_REL} has readers other than tf_labels.py and tf_gold_feature.py: "
                         f"{hits[:5]} - refused (it describes v5-pregold, not the reader's edition)")


# ---- TF 1.1 line labels: the gold overlay (atu-method's wall ruling 2026-12-15 (b)-(d)) ---------------------------------
# tf_labels.py (engine side) labels each pregold line start `engine` or `other` without reading gold. Only this overlay
# writes the public label values: on every verse gold lays or holds as a pending draw, every label is `other` (Stan's
# lines, or the line the site already shows, laid it out; never the engine). Public values come only from here.
LABEL_STYPE = re.compile(r"(M88\+S-c|S-[a-z])(\+S-[a-z])*")
# the MANIFEST's label block: these keys and no others (step (6) whitelist); no private reason, no ledger figure, no key
LABEL_MANIFEST_KEYS = {"label_features", "label_values", "label_counts", "under_label_m140", "engine_table_sha256",
                       "pregold_sha256"}


def overlay_labels(table, L):
    """(public labels {verse: [[offset, label, s_type], ...]}, the MANIFEST's label block) from the engine table and
    gold.json's latest entries"""
    line, held = values(L)
    pending = {k for k, why in held.items() if gl.pending_draw(why)}
    swap = set(line) | pending
    pub = {}
    for v, ls in table["labels"].items():
        pub[v] = [[x, "other", ""] if v in swap else [x, lab, t] for x, lab, t in ls]
    vals = [t for ls in pub.values() for t in ls]
    assert all(lab in ("engine", "other") for _, lab, _ in vals), "overlay: closed vocabulary"
    assert all(LABEL_STYPE.fullmatch(t) for _, lab, t in vals if lab == "engine") and \
        not any(t for _, lab, t in vals if lab == "other"), "overlay: s_type_engine only on engine, in its vocabulary"
    chapters = {k.rsplit(":", 1)[0] for k in set(line) | set(held)}
    assert not [v for v, ls in pub.items() if v.rsplit(":", 1)[0] in chapters and any(l == "engine" for _, l, _ in ls)], \
        "overlay: an engine label in a frozen gold chapter"
    n_eng = sum(1 for _, lab, _ in vals if lab == "engine")
    # the counts reconcile (atu-method 2026-12-15 (1)): the engine labels the overlay turns to `other` are exactly the
    # pre-overlay engine labels inside the frozen chapters - tf_labels' printed engine count minus this module's
    pre_eng = sum(1 for ls in table["labels"].values() for _, lab, _ in ls if lab == "engine")
    in_ch = sum(1 for v, ls in table["labels"].items() if v.rsplit(":", 1)[0] in chapters for _, lab, _ in ls
                if lab == "engine")
    assert pre_eng - n_eng == in_ch, f"overlay: engine {pre_eng} before, {n_eng} after, but {in_ch} in the frozen chapters"
    block = {"label_features": ["break_source", "s_type_engine"],
             "label_values": {"break_source": ["engine", "other"],
                              "s_type_engine": "(M88\\+S-c|S-[a-z])(\\+S-[a-z])*, on engine only"},
             "label_counts": {"engine": n_eng, "other": len(vals) - n_eng},
             "under_label_m140": {"count": table["under_label_m140"],
                                  "note": "curated by the union though an m140 release outranks the hold; labelled other; "
                                          "the reader shows the engine's lines there"},
             "engine_table_sha256": hashlib.sha256(json.dumps(table, sort_keys=True).encode("utf-8")).hexdigest(),
             "pregold_sha256": table["pregold_sha256"]}
    assert set(block) == LABEL_MANIFEST_KEYS, "overlay: the MANIFEST label block is not the whitelist"
    return pub, block


def label_calibrate():
    """the overlay's must-finds and must-nots on a synthetic table and a synthetic gold chain (invented verses)"""
    t = {"labels": {"synthbook 1:1": [[5, "engine", "S-a"]], "synthbook 2:1": [[4, "engine", "S-c"]],
                    "synthbook 3:1": [[6, "engine", "S-a"]]}, "under_label_m140": 0, "pregold_sha256": "0" * 64}
    keep = gl.engine_key
    try:
        gl.engine_key = lambda ref: ref
        L = {"synthbook 1": {"verses": {"synthbook 1:1": ["a / b"]}, "held": {}},
             "synthbook 2": {"verses": {}, "held": {"synthbook 2:1": "retest draw, not done"}}}
        pub, block = overlay_labels(t, L)
    finally:
        gl.engine_key = keep
    assert pub["synthbook 1:1"] == [[5, "other", ""]], "must-find: a gold-laid verse's label is other"
    assert pub["synthbook 2:1"] == [[4, "other", ""]], "must-find: a pending draw's label is other"
    assert pub["synthbook 3:1"] == [[6, "engine", "S-a"]], "must-not: a verse outside gold keeps its engine label"
    assert block["label_counts"] == {"engine": 1, "other": 2}, "the counts: 3 engine before, 2 in frozen chapters, 1 after"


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
    try:
        locations(out)
    except ValueError as e:
        red.append(f"base: {e}")
    red += _check_labels(out, man)
    if tl.TABLE.exists():
        red += [f"the engine table has another reader: {f}" for f in other_readers()]
    return red


def _check_labels(out, man):
    """a labelled module's label features agree with its MANIFEST block and vocabulary; an unlabelled one has none"""
    bs_f, st_f = out / "break_source.tf", out / "s_type_engine.tf"
    if "label_counts" not in man:
        return [f"{out.name}: label features without a MANIFEST label block"] if bs_f.exists() or st_f.exists() else []
    red = []
    if set(man) & LABEL_MANIFEST_KEYS != LABEL_MANIFEST_KEYS or not str(man.get("labels", "")).startswith("break_source"):
        red.append(f"{out.name}: the MANIFEST label block is incomplete")
    bs, st = parse_tf(bs_f) if bs_f.exists() else {}, parse_tf(st_f) if st_f.exists() else {}
    n_eng = sum(1 for v in bs.values() if v == "engine")
    if any(v not in ("engine", "other") for v in bs.values()):
        red.append(f"{out.name}: break_source outside engine / other")
    if {"engine": n_eng, "other": len(bs) - n_eng} != man["label_counts"]:
        red.append(f"{out.name}: break_source counts differ from the MANIFEST ({n_eng} engine of {len(bs)})")
    if set(st) != {n for n, v in bs.items() if v == "engine"} or not all(LABEL_STYPE.fullmatch(t) for t in st.values()):
        red.append(f"{out.name}: s_type_engine is not exactly on the engine breaks, in its vocabulary")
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
            b = man["base_tf_version"]
            other_base = "1.0" if b != "1.0" else "1.1"
            try:
                locations(dst, base=other_base)
                fails.append(f"must-find: a base-{b} module paired with base {other_base} is refused")
            except ValueError:
                pass
            bsf = dst / "break_source.tf"
            if bsf.exists():
                bso = bsf.read_text(encoding="utf-8")
                bsf.write_text(bso.replace("\tother\n", "\tengine\n", 1) if "\tother\n" in bso else
                               bso.replace("\nother\n", "\nengine\n", 1), encoding="utf-8")
                if not any("break_source counts" in x for x in check(L)):
                    fails.append("must-find: an altered break_source label")
                bsf.write_text(bso, encoding="utf-8")
            try:
                readers_calibrate()
            except AssertionError as e:
                fails.append(f"must-find: {e}")
            man2 = dict(man, base_tf_version=other_base)
            (dst / "MANIFEST.json").write_text(json.dumps(man2), encoding="utf-8")
            if not any(x.startswith("base:") for x in check(L)):
                fails.append("must-find: a MANIFEST base that its feature headers do not name")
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
