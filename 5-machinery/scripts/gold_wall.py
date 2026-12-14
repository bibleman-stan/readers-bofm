"""The gold wall (publication (b); design r3 / r4 and both lenses' conditions): nothing that measures, gates, calibrates
or feeds the engine reads Stan's gold or the reader's edition, and the reader's edition is exactly the gold layer over the
pre-gold edition. Runs in the pre-commit hook before its RELEVANT filter (every commit) and in gold_publish.py; calibrated
first, every run (m23), and refuses to report if a plant is missed or a must-not fires.

    python 5-machinery/scripts/gold_wall.py [--calibrate-only]

The two named sides (everything else in the repo is the engine / measurement side, computed, not listed):
  GOLD side       - may read gold (the state, the frozen files, gold.json, gold_line): gold_source, gold_import,
                    gold_layer, gold_publish, gold_publish_task (its 5-minute launcher), gold_wall, tf_gold_feature,
                    gold_study_score, build_book (the mark only),
                    publish_edition (imports gold_layer, last).
  PUBLISHED side  - may name the reader's edition: publish_edition (writes it), build_book, live_check, sync_v6,
                    edition_paths, gold_layer, gold_publish, gold_wall, and the folder-name tools rename_published_identifiers,
                    repoint_published_folder, validate_doc_pointers.
Every writer of a file the engine reads (*-held.txt, ruled-cases.tsv, calibration*.json, drift-held.json, held-lines.json)
is on the engine side by construction: rules 1 and 2 hold for every file outside the two named sides (T1).

Rule 1 (gold): outside the gold side, no code names gold.json / data/gold, the state file, .gold-study.json, "--gold",
  a "frozen" path part, .get("sections") / ["sections"] / "sectionsOld", the whole word gold_line, or data/tf-gold.
Rule 2 (the reader's edition): outside the published side, no string (folded across "+") names v5-published, no glob
  matches it ("v5*"), no _published_target(x) is used for its full path (only .name), nothing takes edition_paths'
  PUBLISHED / published_dir.
Rule 3 (imports): nothing imports publish_edition but publish_edition itself (T2/T3 (c)); a dynamic import with a name
  the wall cannot resolve is red (the names a file can import: its own module-like string constants, and for
  anchor_replay the modules anchor-registry.json names).
Rule 4 (content, S5 / T7): no data file outside data/gold/gold.json, the two editions and 6-stan-edits holds a gold verse
  laid out with the gold break set where that differs from the pre-gold break set (nested JSON, .tsv, .txt, verse blocks,
  and "a / b" strings) - unless the file already held that verse with that break set at the last commit on main before
  the chapter's opening (the entry's "opened", gold_import), so it cannot hold it from the gold (an engine stage that lined
  the verse as Stan did first). The outside editors' witness files (Skousen, Parry; gitignored, licensed) are excluded, and pinned
  (M5 / F6): one sha256 over their names and bytes - hashed, never read for lines - must equal gold_wall_witness.json's;
  a changed, added or removed witness file, or a witness with no pin, is red (rule 4w). Re-pin deliberately, after
  checking what changed: gold_wall.py --pin-witness.
Rule 5 (the reader's edition): v5-published is byte for byte gold_layer.build(v5-pregold).
Rule 6 (TF): where data/tf-gold/<sha>/ exists, gold_line is empty on every held verse and its MANIFEST names gold.json's sha.
"""
import ast, hashlib, json, os, re, shutil, subprocess, sys, tempfile, warnings
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from edition_paths import REPO, PREGOLD, PUBLISHED, GOLD_JSON

GOLD_SIDE = {"gold_source.py", "gold_import.py", "gold_layer.py", "gold_publish.py", "gold_publish_task.py", "gold_wall.py",
             "tf_gold_feature.py",
             "gold_study_score.py", "build_book.py", "publish_edition.py",
             "edition_paths.py", "live_check.py"}
PUBLISHED_SIDE = {"publish_edition.py", "build_book.py", "live_check.py", "sync_v6.py", "edition_paths.py", "gold_layer.py",
                  "gold_publish.py", "gold_wall.py", "rename_published_identifiers.py", "repoint_published_folder.py",
                  "validate_doc_pointers.py"}
SKIP_DIRS = {".git", ".venv", "_archive", "books", "data", "node_modules", "__pycache__", "worktrees", ".obsidian"}
RULE1 = [(re.compile(p), why) for p, why in (
    (r"(^|[/\\])gold\.json$|data/gold\b", "gold.json"), (r"gold-study-state", "the state file"), (r"\.gold-study\.json", ".gold-study.json"),
    (r"^--gold$", "--gold"), (r"\bgold_line\b", "gold_line"), (r"tf-gold", "data/tf-gold"), (r"^sectionsOld$", "sectionsOld"))]


def files(root):
    """The repository's Python files: what git tracks plus new files it does not ignore (so a local junction such as
    private/, which git records as one link and never walks, is out of scope, as is anything gitignored). A folder that
    is not a git repository (the calibration's temporary roots) is walked instead."""
    root = Path(root)
    r = subprocess.run(["git", "-C", str(root), "ls-files", "-co", "--exclude-standard", "--", "*.py"],
                       capture_output=True, text=True, encoding="utf-8")
    top = subprocess.run(["git", "-C", str(root), "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    in_git = r.returncode == 0 and top.returncode == 0 and Path(top.stdout.strip()).resolve() == root.resolve()
    cands = [root / x for x in r.stdout.splitlines()] if in_git else list(root.rglob("*.py"))
    out = []
    for p in cands:
        if p.is_file() and not (set(p.relative_to(root).parts[:-1]) & SKIP_DIRS):
            out.append(p)
    h = Path(root) / "5-machinery/validators/hooks/pre-commit"
    return sorted(out) + ([h] if h.exists() else [])


def _consts(tree):
    """every string constant, with BinOp(+) chains of constants folded"""
    out = []
    for n in ast.walk(tree):
        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Add):
            parts, ok = [], True
            def walk(x):
                nonlocal ok
                if isinstance(x, ast.BinOp) and isinstance(x.op, ast.Add):
                    walk(x.left); walk(x.right)
                elif isinstance(x, ast.Constant) and isinstance(x.value, str):
                    parts.append(x.value)
                else:
                    ok = False
            walk(n)
            if ok and parts:
                out.append("".join(parts))
        elif isinstance(n, ast.Constant) and isinstance(n.value, str):
            out.append(n.value)
        elif isinstance(n, ast.JoinedStr):
            out.append("".join(v.value for v in n.values if isinstance(v, ast.Constant) and isinstance(v.value, str)))
    return out


def _registry_modules(root):
    p = Path(root) / "5-machinery/anchors/anchor-registry.json"
    if not p.exists():
        raise SystemExit(f"gold_wall: no anchor registry at {p} - anchor_replay's dynamic import cannot be resolved")
    d = json.loads(p.read_text(encoding="utf-8"))
    names = set()
    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k == "file" and isinstance(v, str):
                    names.add(Path(v).stem)
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(d)
    return names


def scan_file(p, root):
    """(rule, file, line, detail) for every red in one file"""
    red, name = [], p.name
    rel = p.relative_to(root).as_posix() if p.is_relative_to(root) else p.name
    text = p.read_text(encoding="utf-8", errors="replace")
    if p.suffix != ".py":                       # the hook: text tokens only
        if name not in GOLD_SIDE:
            for rx, why in RULE1:
                if why not in ("--gold", "sectionsOld") and rx.search(text):
                    red.append(("1", rel, 0, why))
        return red
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", SyntaxWarning)   # old scripts' unescaped regex strings
            tree = ast.parse(text)
    except SyntaxError as e:
        return [("parse", rel, e.lineno or 0, "does not parse: the wall cannot see it")]
    gold_ok, pub_ok = name in GOLD_SIDE, name in PUBLISHED_SIDE
    consts = _consts(tree)
    if not gold_ok:
        for c in consts:
            for rx, why in RULE1:
                if rx.search(c):
                    red.append(("1", rel, 0, f"{why} ({c[:50]!r})"))
        for n in ast.walk(tree):
            # .get("sections") / ["sections"] / / "frozen" (a path part)
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "get" and n.args \
                    and isinstance(n.args[0], ast.Constant) and n.args[0].value == "sections":
                red.append(("1", rel, n.lineno, '.get("sections")'))
            if isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Constant) and n.slice.value == "sections":
                red.append(("1", rel, n.lineno, '["sections"]'))
            if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Div) and isinstance(n.right, ast.Constant) \
                    and n.right.value == "frozen":
                red.append(("1", rel, n.lineno, '/ "frozen" (a path part)'))
            if isinstance(n, ast.Name) and n.id == "gold_line" or isinstance(n, ast.Attribute) and n.attr == "gold_line":
                red.append(("1", rel, n.lineno, "gold_line"))
            if isinstance(n, ast.ImportFrom) and n.module == "edition_paths" and any(a.name == "GOLD_JSON" for a in n.names) \
                    or isinstance(n, ast.Attribute) and n.attr == "GOLD_JSON":
                red.append(("1", rel, n.lineno, "edition_paths.GOLD_JSON"))
    if not pub_ok:
        for c in consts:
            if "v5-published" in c:
                red.append(("2", rel, 0, f"names v5-published ({c[:60]!r})"))
            if re.search(r"(^|[/\\])v5\*|(^|[/\\])v5-\*|v5-pub\*", c):
                red.append(("2", rel, 0, f"a glob that matches v5-published ({c!r})"))
        parents = {}
        for n in ast.walk(tree):
            for ch in ast.iter_child_nodes(n):
                parents[ch] = n
        for n in ast.walk(tree):
            if isinstance(n, ast.Call):
                f = n.func
                fname = f.attr if isinstance(f, ast.Attribute) else (f.id if isinstance(f, ast.Name) else "")
                if fname == "_published_target":
                    par = parents.get(n)
                    if not (isinstance(par, ast.Attribute) and par.attr == "name"):
                        red.append(("2", rel, n.lineno, "_published_target(..) used for its full path"))
                if fname == "published_dir":
                    red.append(("2", rel, n.lineno, "published_dir()"))
            if isinstance(n, ast.ImportFrom) and n.module == "edition_paths" and any(a.name in ("PUBLISHED", "published_dir", "*") for a in n.names):
                red.append(("2", rel, n.lineno, "imports edition_paths.PUBLISHED"))
            if isinstance(n, ast.Attribute) and n.attr == "PUBLISHED" and isinstance(n.value, ast.Name) \
                    and n.value.id in ("edition_paths", "ep"):
                red.append(("2", rel, n.lineno, "edition_paths.PUBLISHED"))
    # rule 3: imports
    modlike = {c for c in consts if re.fullmatch(r"[A-Za-z_][\w.]*", c)}
    if name == "anchor_replay.py" and (Path(root) / "5-machinery/anchors").exists():
        # its one dynamic import takes the module name from a registry entry's "file", never from its own strings
        modlike = _registry_modules(root)
    for n in ast.walk(tree):
        if isinstance(n, ast.Import) and any(a.name.split(".")[-1] == "publish_edition" for a in n.names) \
                and name != "publish_edition.py":
            red.append(("3", rel, n.lineno, "imports publish_edition"))
        if isinstance(n, ast.ImportFrom) and (n.module or "").split(".")[-1] == "publish_edition":
            red.append(("3", rel, n.lineno, "imports from publish_edition"))
        if isinstance(n, ast.Call):
            f = n.func
            fname = f.attr if isinstance(f, ast.Attribute) else (f.id if isinstance(f, ast.Name) else "")
            if fname in ("import_module", "__import__") and n.args:
                a0 = n.args[0]
                if isinstance(a0, ast.Constant):
                    if str(a0.value).split(".")[-1] == "publish_edition" and name != "publish_edition.py":
                        red.append(("3", rel, n.lineno, "imports publish_edition (dynamic)"))
                else:
                    if not modlike:
                        red.append(("3", rel, n.lineno, "a dynamic import the wall cannot resolve"))
                    elif any(m.split(".")[-1] == "publish_edition" for m in modlike):
                        red.append(("3", rel, n.lineno, "a dynamic import that can name publish_edition"))
    return red


def scan(root):
    return [r for p in files(root) for r in scan_file(p, root)]


# ---- rule 4: content ------------------------------------------------------------------------------------------------------

def _ns(s):
    return re.sub(r"\s", "", s)


def breakset(lines):
    out, acc = set(), 0
    for l in lines[:-1]:
        acc += len(_ns(l)); out.add(acc)
    return frozenset(out)


def gold_targets(gold_latest, pregold):
    """{verse text (no spaces): (ref, gold break set)} for every gold verse whose break set differs from pre-gold's"""
    import gold_layer as gl
    from publish_steps import _verse_span
    out = {}
    for ch, e in gold_latest.items():
        for ref, lines in e.get("verses", {}).items():
            if ref in (e.get("held") or {}):
                continue
            f, cv = gl.book_file(pregold, ref)
            T = f.read_text(encoding="utf-8").splitlines()
            a, b = _verse_span(T, cv)
            if breakset(lines) != breakset(T[a:b]):
                out[_ns("".join(lines))] = (ref, breakset(lines), e.get("opened"))
    return out


def _layouts(obj):
    """every candidate layout (list of lines) in a parsed JSON value"""
    if isinstance(obj, list):
        if obj and all(isinstance(x, str) for x in obj):
            yield obj
        for x in obj:
            yield from _layouts(x)
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _layouts(v)
    elif isinstance(obj, str) and " / " in obj:
        yield [x.strip() for x in obj.split(" / ")]


def content_files(root):
    root = Path(root)
    # the outside editors' arrangements (Skousen, Parry; gitignored, licensed) are other editors' lines from before any
    # gold existed: a verse laid out there as Stan laid it is agreement with a witness, not gold copied into a measure.
    # The exclusion holds only while they are the pinned files (check_witness, rule 4w).
    skip = {(root / "data/gold/gold.json").resolve()} | {(root / w).resolve() for w in WITNESS}
    skip_dirs = [root / "data/text-files/v5-published", root / "data/text-files/v5-pregold", root / "6-stan-edits",
                 root / "data/parses", root / "books", root / ".git", root / ".venv", root / "_archive",
                 *(root / w for w in WITNESS)]
    for base in (root / "5-machinery/scripts", root / "data"):
        for p in base.rglob("*"):
            if p.suffix not in (".json", ".tsv", ".txt") or not p.is_file() or p.resolve() in skip:
                continue
            if any(p.is_relative_to(d) for d in skip_dirs) or p.stat().st_size > 60_000_000:
                continue
            yield p


WITNESS = ["data/text-files/v1-skousen-breaks", "data/text-files/parry", "data/parry_index.json"]
WITNESS_PIN = HERE / "gold_wall_witness.json"


def witness_hash(root):
    """(sha256, file count) over the witness paths' relative names and bytes, or None when none of them exists (a clone
    without the local witness files: nothing is excluded, so nothing needs a pin)."""
    root, h, n = Path(root), hashlib.sha256(), 0
    for rel in WITNESS:
        p = root / rel
        fs = [p] if p.is_file() else (sorted(x for x in p.rglob("*") if x.is_file()) if p.is_dir() else [])
        for f in fs:
            h.update(f.relative_to(root).as_posix().encode("utf-8") + b"\0")
            h.update(f.read_bytes())
            n += 1
    return (h.hexdigest(), n) if n else None


def check_witness(root, pin_path):
    """M5 / F6: rule 4's witness exclusion holds only while the witness files are the ones pinned."""
    got = witness_hash(root)
    if got is None:
        return []
    if not Path(pin_path).exists():
        return [("4w", "witness", 0, "the witness files are excluded from rule 4 but not pinned (gold_wall.py --pin-witness)")]
    pin = json.loads(Path(pin_path).read_text(encoding="utf-8"))
    if (pin.get("tree_sha256"), pin.get("files")) != got:
        return [("4w", "witness", 0, f"the witness files changed since they were pinned on {pin.get('pinned')} "
                                     f"({pin.get('files')} -> {got[1]} files): check what changed, then --pin-witness")]
    return []


def pin_witness(root, pin_path):
    got = witness_hash(root)
    if got is None:
        raise SystemExit("no witness files here: nothing to pin")
    Path(pin_path).write_text(json.dumps({
        "about": "gold_wall.py rule 4w: one sha256 over the witness files' relative names and bytes (Skousen, Parry; "
                 "gitignored and local). Hashes only: nothing of their lines. Re-pin with gold_wall.py --pin-witness.",
        "tree_sha256": got[0], "files": got[1], "pinned": date.today().isoformat()}, indent=1) + "\n", encoding="utf-8")
    return got


def layouts_in(text, suffix):
    """every candidate layout in a file's text: (lines, where) - nested JSON, 'a / b' cells, verse blocks"""
    if suffix == ".json":
        try:
            d = json.loads(text)
        except ValueError:
            return
        for ls in _layouts(d):
            yield ls, "json"
        return
    block = None
    for ln in text.splitlines():
        s = ln.strip()
        for cell in s.split("\t"):
            if " / " in cell:
                yield [x.strip() for x in cell.split(" / ")], "a / b"
        if re.fullmatch(r"\d+:\d+", s):
            if block:
                yield block, "verse block"
            block = []
        elif block is not None and s:
            block.append(s)
        elif block is not None and not s and block:
            yield block, "verse block"
            block = []
    if block:
        yield block, "verse block"


def _git_env():
    """the environment without the GIT_* variables a hook sets (GIT_DIR, GIT_INDEX_FILE): -C names the repo"""
    return {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}


def _git(root, *a):
    r = subprocess.run(["git", "-C", str(root), *a], capture_output=True, encoding="utf-8", errors="replace", env=_git_env())
    return r.stdout if r.returncode == 0 else None


def held_before_opening(root, p, opened, key, bs, _memo={}):
    """atu-method 2026-12-14 (1 Ne 4:4, 4:7, 4:21 red in v4-assembled, an engine stage that lined them as Stan did before he
    opened the chapter): the file, at the last commit on main before the chapter's opening, already held this verse with
    this break set - so it cannot hold it from the gold. False without an opening time, for a file git does not have at that
    commit, or for any other layout there."""
    if not opened:
        return False
    try:
        rel = Path(p).resolve().relative_to(Path(root).resolve()).as_posix()
    except ValueError:
        return False
    if (root, opened) not in _memo:
        _memo[(root, opened)] = (_git(root, "rev-list", "-1", f"--before={opened}", "main") or "").strip() or None
    c = _memo[(root, opened)]
    if not c:
        return False
    if (root, c, rel) not in _memo:
        old = _git(root, "show", f"{c}:{rel}")
        _memo[(root, c, rel)] = {(_ns("".join(ls)), breakset(ls)) for ls, _w in layouts_in(old, Path(rel).suffix)} if old else set()
    return (key, bs) in _memo[(root, c, rel)]


def scan_content(root, targets, spared=None):
    """rule 4's red rows; a hit the file already held before the chapter's opening is not red (listed in `spared`)"""
    red = []
    if not targets:
        return red
    for p in content_files(root):
        text = p.read_text(encoding="utf-8", errors="replace")
        for lines, where in layouts_in(text, p.suffix):
            t = _ns("".join(lines))
            if t in targets and breakset(lines) == targets[t][1]:
                opened = targets[t][2] if len(targets[t]) > 2 else None
                if held_before_opening(root, p, opened, t, targets[t][1]):
                    if spared is not None:
                        spared.append((Path(p).name, targets[t][0], where))
                    continue
                red.append(("4", Path(p).name, 0, f"{targets[t][0]}'s gold layout ({where})"))
    return red


# ---- calibration --------------------------------------------------------------------------------------------------------

PLANTS = {
    "import publish_edition as _pe\n": "3",                          # seam_sim's old l.12279 edge, put back
    "import importlib\nm = importlib.import_module(var)\n": "3",
    'x = "v5-" + "published"\n': "2",
    'import glob\nf = glob.glob("data/text-files/v5*")\n': "2",
    "import bofm_generate as g\nt = g._published_target(bk).read_text()\n": "2",
    'import subprocess\nsubprocess.run(["git", "show", "HEAD:data/text-files/v5-published/x.txt"])\n': "2",
    "from edition_paths import PUBLISHED\n": "2",
    "from edition_paths import GOLD_JSON\n": "1",
    'n = S.get("sections")\n': "1",
    'n = S["sections"][ch]\n': "1",
    'p = gold / "frozen" / f\n': "1",
    'p = "data/gold/gold.json"\n': "1",
    "v = node.gold_line\n": "1",
    'p = "data/tf-gold/x"\n': "1",
}
MUSTNOT = {
    "import bofm_generate as g\nn = g._published_target(bk).name\n": "the .name use",
    'V = "data/text-files/v5-pregold"\n': "a validator reading pre-gold",
    'X = (("3nephi", (11, 33), "frozen"),)\n': "seam_sim's frozen tuple value",
    "gold_lines = 3\n": "the identifier gold_lines",
    "P = {'froze': 'frozen'}\n": "build_book.py's frozen participle",
    'f = "x-isaiah-gold.json"\n': "another file named *-gold.json",
}


def calibrate():
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        for i, (code, rule) in enumerate(PLANTS.items()):
            p = td / f"plant_{i}.py"; p.write_text(code, encoding="utf-8")
            got = {r[0] for r in scan_file(p, td)}
            assert rule in got, f"calibration: gold_wall must-find - rule {rule} misses {code.strip()!r} ({got})"
        for i, (code, why) in enumerate(MUSTNOT.items()):
            p = td / f"ok_{i}.py"; p.write_text(code, encoding="utf-8")
            got = scan_file(p, td)
            assert not got, f"calibration: gold_wall must-not - {why} is red ({got})"
        p = td / "build_book.py"; p.write_text('p = "data/gold/gold.json"\n', encoding="utf-8")
        assert not scan_file(p, td), "calibration: gold_wall must-not - build_book.py reading gold.json (the mark)"
        # rule 4 on a synthetic gold fixture (gold.json is empty at step 2): a verse where gold differs from pre-gold
        targets = {_ns("I, Nephi, having been born of goodly parents"): ("1 Ne 1:1", breakset(["I, Nephi,", "having been born of goodly parents"]))}
        root = td / "repo"; (root / "5-machinery/scripts").mkdir(parents=True); (root / "data").mkdir()
        nested = {"verses": {"1nephi 1:1": {"commit": "x", "lines": ["I, Nephi,", "having been born of goodly parents"]}}}
        (root / "5-machinery/scripts/calibration-plant.json").write_text(json.dumps(nested), encoding="utf-8")
        assert scan_content(root, targets), "calibration: gold_wall must-find - rule 4, the nested calibration shape"
        (root / "5-machinery/scripts/calibration-plant.json").unlink()
        (root / "5-machinery/scripts/plant-x.tsv").write_text("1nephi 1:1\tbreak\tI, Nephi, / having been born of goodly parents\n",
                                                              encoding="utf-8")
        assert scan_content(root, targets), "calibration: gold_wall must-find - rule 4, a joined 'a / b' string"
        (root / "5-machinery/scripts/plant-x.tsv").write_text("1nephi 1:1\tbreak\tI, Nephi, having been / born of goodly parents\n",
                                                              encoding="utf-8")
        assert not scan_content(root, targets), "calibration: gold_wall must-not - rule 4, another layout of the verse"
        pin = {"pins": {"1nephi 1:2": {"lines": ["Yea, I make a record", "in the language of my father"]}}}
        (root / "5-machinery/scripts/plant-x.tsv").unlink()
        (root / "5-machinery/scripts/pins-plant.json").write_text(json.dumps(pin), encoding="utf-8")
        # gold equals the pin there, so the gold break set equals pre-gold's: the verse is no target, never red
        assert not scan_content(root, targets), "calibration: gold_wall must-not - rule 4, gold equal to a pin"
        (root / "data/gold").mkdir()
        (root / "data/gold/gold.json").write_text(json.dumps(nested), encoding="utf-8")
        (root / "5-machinery/scripts/pins-plant.json").unlink()
        assert not scan_content(root, targets), "calibration: gold_wall must-not - rule 4, gold.json itself"
        # rule 4's opening (atu-method 2026-12-14): on a throwaway repo with dated commits and the chapter opened on day 2 -
        # x.txt held the gold layout at day 1 (an engine stage that lined it so first): spared; y.txt held another layout at
        # day 1 and took the gold layout on day 3: red; z.txt, never committed: red; with no opening time, all three red
        gr = td / "dated"; d4 = gr / "data/text-files/v4-assembled"; d4.mkdir(parents=True)
        (gr / "5-machinery/scripts").mkdir(parents=True)
        gold_blk = "1:1\nI, Nephi,\nhaving been born of goodly parents\n"

        def gcommit(day, *files):
            env = dict(_git_env(), GIT_AUTHOR_DATE=f"2026-01-0{day}T00:00:00Z", GIT_COMMITTER_DATE=f"2026-01-0{day}T00:00:00Z")
            for f in files:
                subprocess.run(["git", "-C", str(gr), "add", f], check=True, capture_output=True, env=_git_env())
            subprocess.run(["git", "-C", str(gr), "-c", "user.name=cal", "-c", "user.email=cal@x", "commit", "-q", "-m", f"d{day}"],
                           check=True, capture_output=True, env=env)
        subprocess.run(["git", "init", "-q", "-b", "main", str(gr)], check=True, capture_output=True, env=_git_env())
        (d4 / "x.txt").write_text(gold_blk, encoding="utf-8")
        (d4 / "y.txt").write_text("1:1\nI, Nephi, having been\nborn of goodly parents\n", encoding="utf-8")
        gcommit(1, "data/text-files/v4-assembled/x.txt", "data/text-files/v4-assembled/y.txt")
        (d4 / "y.txt").write_text(gold_blk, encoding="utf-8")
        gcommit(3, "data/text-files/v4-assembled/y.txt")
        (d4 / "z.txt").write_text(gold_blk, encoding="utf-8")
        key_, bs_ = next(iter(targets)), targets[next(iter(targets))][1]
        sp_ = []
        got_ = {r[1] for r in scan_content(gr, {key_: ("1 Ne 1:1", bs_, "2026-01-02T00:00:00Z")}, sp_)}
        assert got_ == {"y.txt", "z.txt"}, f"calibration: gold_wall rule 4 - after the opening red, before it spared ({got_})"
        assert [s[0] for s in sp_] == ["x.txt"], f"calibration: gold_wall must-not - rule 4, a layout held before the opening ({sp_})"
        got_ = {r[1] for r in scan_content(gr, {key_: ("1 Ne 1:1", bs_, None)})}
        assert got_ == {"x.txt", "y.txt", "z.txt"}, f"calibration: gold_wall rule 4 - no opening time spares nothing ({got_})"
        # rule 4w (M5 / F6): the witness pin, on synthetic witness files
        wr, pp = td / "wit", td / "wit-pin.json"
        assert check_witness(wr, pp) == [], "calibration: gold_wall must-not - rule 4w with no witness files"
        (wr / WITNESS[0]).mkdir(parents=True); (wr / WITNESS[0] / "a.txt").write_text("x\n", encoding="utf-8")
        assert check_witness(wr, pp), "calibration: gold_wall must-find - rule 4w, a witness with no pin"
        pin_witness(wr, pp)
        assert check_witness(wr, pp) == [], "calibration: gold_wall must-not - rule 4w, the pinned files unchanged"
        (wr / WITNESS[0] / "a.txt").write_text("y\n", encoding="utf-8")
        assert check_witness(wr, pp), "calibration: gold_wall must-find - rule 4w, a changed witness file"
        (wr / WITNESS[0] / "a.txt").write_text("x\n", encoding="utf-8")
        (wr / WITNESS[2]).write_text("{}\n", encoding="utf-8")
        assert check_witness(wr, pp), "calibration: gold_wall must-find - rule 4w, an added witness file"
    return ("gold_wall: calibration passed (14 must-finds over rules 1-3, 7 must-nots; rule 4: nested shape, 'a / b', "
            "3 must-nots, and the opening: changed after it and uncommitted red, held before it spared, no time spares none; rule 4w: unpinned, changed, added; 2 must-nots)")


def main():
    print(calibrate())
    if "--calibrate-only" in sys.argv:
        return 0
    if "--pin-witness" in sys.argv:
        sha, n = pin_witness(REPO, WITNESS_PIN)
        print(f"pinned {n} witness files: {sha[:12]} -> {WITNESS_PIN.name}")
        return 0
    red = scan(REPO) + check_witness(REPO, WITNESS_PIN)
    import gold_layer as gl
    L = gl.latest(gl.load())
    spared = []
    red += scan_content(REPO, gold_targets(L, PREGOLD), spared)
    if spared:
        print(f"gold wall rule 4: {len(spared)} gold layouts held before their chapter's opening, not red: "
              + "; ".join(f"{r} in {f}" for f, r, _w in spared[:8]))
    with tempfile.TemporaryDirectory() as td:
        gl.build(PREGOLD, td)
        diff = sorted(f.name for f in Path(td).glob("*-v5.txt")
                      if f.read_bytes() != (PUBLISHED / f.name).read_bytes())
        if diff:
            red.append(("5", "v5-published", 0, f"not the gold layer over v5-pregold: {', '.join(diff[:4])}"))
    tg = REPO / "data/tf-gold"
    if tg.exists():
        import tf_gold_feature as tgf
        cal = tgf.calibrate(L)
        red += [("6", "data/tf-gold", 0, f"rule 6 calibration failed: {x}") for x in cal]
        if not cal:
            red += [("6", "data/tf-gold", 0, x) for x in tgf.check(L)]
    for r in red[:60]:
        print("  RED", *r)
    print(f"gold wall: {len(red)} red over {len(files(REPO))} files scanned"
          f"{' - refused' if red else ''}")
    return 1 if red else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
