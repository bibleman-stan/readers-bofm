"""Step provenance A5 / C4 (design v5 A5, v5.1 C4): the protections scan. Every module of the publish chain (env_guard's
closure: publish_edition, parse_repair, the scripts it runs, every local module they import) is imported in a process
of its own, and every module-level container whose members are verse keys is listed at run time - a set built by a
BinOp or grown by a conditional .add is read as it stands, not by literal match. Each must have a row in the committed
table (protections.json), one class each:
  protection           holds a verse or switches a rule off for it - needs a skip:protected / exempt writer
  release              takes a verse back out of a protection (G7_RESOLVES for BP_HELD_NO_G7)
  verdict literal      sets a seam's verdict for the verses it names, either direction - needs a literal writer
  review               decides a review flag or a report only; no line moves
  calibration fixture  read by a calibration or an anchor report only
An entry the scan finds with no row, a row the scan no longer finds, or a row classed dead stops the build; the table is
asserted by hash. Usage: protections_scan.py --inventory <out.json> | --check <inventory.json>

A REQUIRED STEP for any commit that changes this scan or its read vocabulary (atu-method 2026-12-15, (B)): the real-path
e2e - a planted new read of each kind (a held / pins / overrides file, m140-released and any *released* file, gold.json,
edition-flags.json's "holds", and an unresolved f-string read) in a publish-chain module must stop a dry publish before
seam_sim, naming it. The script is private (bom-reader-private/reviews/step-provenance-record-2026-12-14/
protections-c4-writers-g2/prot_e2e_reads2.py), because the gold wall's rule 1 keeps a gold.json literal out of every
module outside GOLD_SIDE - this one included, so the in-script calibration below plants every kind but gold.json."""
import ast, hashlib, importlib, json, re, sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
TABLE = SCRIPTS / "protections.json"
CLASSES = ("protection", "release", "verdict literal", "review", "calibration fixture")
_VK = re.compile(r"[1-4]?[a-z_-]+ \d+:\d+")
_BOOK = re.compile(r"[1-4]?[a-z_-]+")


def vkey(e):
    """a verse key in any shape the chain uses: 'book c:v'; (book, (c, v)); a tuple led by either"""
    if isinstance(e, str):
        return bool(_VK.fullmatch(e))
    if isinstance(e, tuple) and e:
        if vkey(e[0]):
            return True
        return (len(e) >= 2 and isinstance(e[0], str) and bool(_BOOK.fullmatch(e[0])) and isinstance(e[1], tuple)
                and len(e[1]) == 2 and all(isinstance(x, int) and not isinstance(x, bool) for x in e[1]))
    return False


def verse_keyed(x):
    """True when at least half of a container's members (a dict's keys) are verse keys"""
    if not isinstance(x, (set, frozenset, dict, list, tuple)) or not x:
        return False
    try:
        it = list(x.keys() if isinstance(x, dict) else x)
    except Exception:
        return False
    return sum(1 for e in it if vkey(e)) * 2 >= len(it)


def inventory(modules):
    """{"module.NAME": {"type": ..., "n": members}} over the loaded modules' module-level containers"""
    out = {}
    for m, mod in sorted(modules.items()):
        for n, x in vars(mod).items():
            if not n.startswith("__") and verse_keyed(x):
                out[f"{m}.{n}"] = {"type": type(x).__name__, "n": len(x)}
    return out


def load_table(path=TABLE):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def table_hash(rows, reads=None):
    """sha256 over the list rows, and the read rows when the table has them"""
    payload = rows if reads is None else {"rows": rows, "reads": reads}
    return hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def check(inv, table):
    """[] when the inventory and the table agree, else what stops the build: unclassified entries, vanished rows, a class
    outside CLASSES (dead included), and the table's hash against the one it records"""
    rows, bad = table["rows"], []
    un = sorted(set(inv) - set(rows))
    gone = sorted(set(rows) - set(inv))
    odd = sorted(k for k, r in rows.items() if r.get("class") not in CLASSES)
    if un:
        bad.append(f"{len(un)} verse-keyed list(s) with no row in protections.json: {', '.join(un[:5])}")
    if gone:
        bad.append(f"{len(gone)} row(s) the scan no longer finds: {', '.join(gone[:5])}")
    if odd:
        bad.append(f"{len(odd)} row(s) whose class is not one of {CLASSES} (a dead list is deleted, not classed): "
                   f"{', '.join(odd[:5])}")
    if table.get("hash") != table_hash(rows, table.get("reads")):
        bad.append("protections.json's rows do not match its recorded hash (rewrite it with --write-hash after review)")
    return bad


def tally(table):
    t = {}
    for r in table["rows"].values():
        t[r["class"]] = t.get(r["class"], 0) + 1
    return dict(sorted(t.items()))


# part two (C4, atu-method 2026-12-15): the protection files read inside functions - pins, overrides, Stan's overrides,
# held-lines and every *held* file. Each (module, function, file) is a row: a literal naming the file in the function, or a
# use there of a module-level name bound to such a literal (in the module, or imported from one). A read whose file the
# scan cannot resolve to a literal (an f-string, a glob, a concatenation naming a held / pins / overrides file) stops every
# build until DYNAMIC_READS says what it reads.
READ_CLASSES = ("writer", "reach-report", "output", "calibration fixture")
# "gold" only as a whole name part (gold.json, x-gold.json): "pregold" names the engine's edition, which protects nothing
_PFILE = re.compile(r"(?:[A-Za-z0-9_.-]*(?:held[A-Za-z0-9_.-]*|final-pins|overrides|released[A-Za-z0-9_.-]*)"
                    r"|(?:[A-Za-z0-9_.-]*[-_.])?gold)\.(?:txt|json)")
_QUOTED = re.compile(r"""(?<![A-Za-z0-9_])[rRbB]?(["'])([^"'\n]*)\1""")
_NAMEWORD = re.compile(r"held|pins|overrides|released|gold")
# edition-flags.json's "holds" (atu-method 2026-12-15): a function that names edition-flags.json and indexes "holds" reads a
# protection; the file's switch flags are no protection, and "holds" on another dict (gold_source's role) is no such read
_EFLAGS = re.compile(r"edition-flags\.json")
_HOLDS_IDX = re.compile(r"""(?:\.get\(\s*|\[\s*)["']holds["']""")
_FSTR = re.compile(r"""(?<![A-Za-z0-9_])[rR]?[fF][rR]?(["'])([^"'\n]*)\1""")
_GLOB = re.compile(r"""\.r?glob\(\s*[rRfF]?["']([^"'\n]*)["']""")
DYNAMIC_READS = {}     # (file name, the line's code as written): what it reads


def _dynamic(code):
    """a protection-file path the scan cannot resolve: a path-shaped token naming held / pins / overrides built in an
    f-string (a brace in the token), a glob over such a name, or a quoted fragment of one ('-held.txt', '_pins.json')"""
    for _q, s in _FSTR.findall(code):
        for tok in s.split():
            if "{" in tok and re.search(r"\.(?:txt|json)\b", tok) and _NAMEWORD.search(tok):
                return True
    if any(_NAMEWORD.search(g) for g in _GLOB.findall(code)):
        return True
    for _q, s in _QUOTED.findall(code):
        b = s.split("/")[-1]
        if _PFILE.fullmatch(b) and b[:1] in "-_.":
            return True
    return False


def _files_in(code):
    return {b for b in (s.split("/")[-1] for _q, s in _QUOTED.findall(code)) if _PFILE.fullmatch(b) and b[:1] not in "-_."}


def file_reads(paths):
    """(rows, unresolved): rows {"module.function file": ["file:line", ...]}; unresolved [(file name, code)] not on
    DYNAMIC_READS"""
    src = {p.stem: p.read_text(encoding="utf-8", errors="replace").splitlines() for p in paths}
    const = {m: {} for m in src}
    for m, lines in src.items():
        for ln in lines:
            a = re.match(r"([A-Za-z_]\w*)\s*(?::[^=]+)?=(?!=)(.*)", ln)
            if a and _files_in(a.group(2)):
                const[m][a.group(1)] = sorted(_files_in(a.group(2)))
    for m, lines in src.items():
        text = "\n".join(lines)
        for frm, names in re.findall(r"^from\s+(\w+)\s+import\s+(\([^)]*\)|[^\n]+)", text, re.M):
            for nm in names.strip("()").replace("\n", " ").split(","):
                parts = nm.split("#")[0].split()
                if parts and frm in const and parts[0] in const[frm]:
                    const[m][parts[-1]] = const[frm][parts[0]]
    rows, unres = {}, []
    for m, lines in src.items():
        fn = "<module>"
        ef_ = {}       # function -> (names edition-flags.json, the lines indexing "holds")
        for i, ln in enumerate(lines, 1):
            d = re.match(r"(?:async\s+)?def\s+(\w+)|class\s+(\w+)", ln)
            if d:
                fn = d.group(1) or d.group(2)
            elif re.match(r"[^\s#@)\]}]", ln):
                fn = "<module>"
            code = ln.strip()
            if code.startswith("#"):
                continue
            files = set(_files_in(code))
            for nm, fs in const[m].items():
                if re.search(rf"\b{re.escape(nm)}\b", code):
                    files.update(fs)
            for f in files:
                rows.setdefault(f"{m}.{fn} {f}", []).append(f"{m}.py:{i}")
            e_ = ef_.setdefault(fn, [False, []])
            e_[0] |= bool(_EFLAGS.search(code))
            if _HOLDS_IDX.search(code):
                e_[1].append(f"{m}.py:{i}")
            if _dynamic(code) and (f"{m}.py", code) not in DYNAMIC_READS:
                unres.append((f"{m}.py", code))
        for fn_, (named_, sites_) in ef_.items():
            if named_ and sites_:
                rows.setdefault(f"{m}.{fn_} edition-flags.json", []).extend(sites_)
    return rows, unres


def check_reads(rows, unres, table):
    """[] when every protection-file read has a row and every unresolved read is named, else what stops the build"""
    reads, bad = table.get("reads") or {}, []
    un = sorted(set(rows) - set(reads))
    gone = sorted(set(reads) - set(rows))
    odd = sorted(k for k, r in reads.items() if r.get("class") not in READ_CLASSES)
    if un:
        bad.append(f"{len(un)} protection-file read(s) with no row in protections.json: {', '.join(un[:5])}")
    if gone:
        bad.append(f"{len(gone)} read row(s) the scan no longer finds: {', '.join(gone[:5])}")
    if odd:
        bad.append(f"{len(odd)} read row(s) whose class is not one of {READ_CLASSES}: {', '.join(odd[:5])}")
    if unres:
        bad.append(f"{len(unres)} protection-file read(s) the scan cannot resolve to a literal - name each in "
                   f"protections_scan.DYNAMIC_READS: {'; '.join(f'{f}: {c[:80]}' for f, c in unres[:3])}")
    return bad


# C4's writers (design v5 A5: "a step that skips a whole verse writes skip:protected:<list>; a rule switched off at one
# seam by a list writes exempt:<LIST>"). A protection row names its writer; seam_sim's is _held(name, key), which returns
# the membership test's truth value and records the hit. A membership test of the list anywhere else in its module - but
# a calibration or the input guard's registry, which read the lists and switch nothing off - stops the build, so a new
# test cannot bypass the record. Every protection row has a writer (group 3, 2026-12-15, gave w205.RULED_JOINED its
# own); a protection row without one stops the build. A row's writer -> (the module that calls it, None for the row's
# own; the call that names the list) - a bare `in NAME` in the row's own module stops the build whichever it is:
#   "_held"                          seam_sim's: _held("NAME", key)
#   "publish_steps._protect"         the publish side's (group 2): _protect("NAME", keys), in publish_steps
#   "publish_steps.skip_protected"   a publish step's (group 3): skip_protected(key, {..., "NAME": NAME})
#   "_literal"                       seam_sim's verdict lists: _literal("NAME", key[, hit=...])
#   "publish_steps.literal_hit"      a step's verdict list (w238's GATED): literal_hit("NAME", key, NAME)
# A verdict-literal row is held to a wider rule than a membership test (atu-method 2026-12-15): any load of the list's
# name in a function - in, &, .get, [...], iteration - stops the build unless it is inside its writer call, in a
# calibration or the input guard's registry, or the list's module-level build (W96's .add, _LISTED's file read). Other
# modules' loads count too (from <module> import NAME; <module alias>.NAME).
WRITERS = {"_held": (None, r"_held\(\s*[\"']{n}[\"']"),
           "publish_steps._protect": ("publish_steps", r"_protect\(\s*[\"']{n}[\"']"),
           "publish_steps.skip_protected": (None, r"skip_protected\(.*[\"']{n}[\"']\s*:"),
           "_literal": (None, r"_literal\(\s*[\"']{n}[\"']"),
           "publish_steps.literal_hit": (None, r"literal_hit\(\s*[\"']{n}[\"']")}
_READ_ONLY_FN = re.compile(r"_?calibrat\w*|_guard_protections")


def _functions(lines):
    """(line number, enclosing function, code) for every non-comment line"""
    fn = "<module>"
    for i, ln in enumerate(lines, 1):
        d = re.match(r"(?:async\s+)?def\s+(\w+)|class\s+(\w+)", ln)
        if d:
            fn = d.group(1) or d.group(2)
        elif re.match(r"[^\s#@)\]}]", ln):
            fn = "<module>"
        if not ln.strip().startswith("#"):
            yield i, fn, ln


def _literal_loads(texts, trees, m, name, wname):
    """["file:line NAME"]: the loads of verdict list m.NAME in any function of the scanned modules, outside its writer
    call (wname("NAME", ...)) and outside calibrations"""
    out = []
    for s, text in sorted(texts.items()):
        if s not in trees:
            trees[s] = ast.parse(text)
        t = trees[s]
        names = {name} if s == m else {x.asname or x.name for i in ast.walk(t) if isinstance(i, ast.ImportFrom)
                                       and i.module == m for x in i.names if x.name == name}
        mods = {x.asname or x.name for i in ast.walk(t) if isinstance(i, ast.Import) for x in i.names if x.name == m}
        if not names and not mods:
            continue
        fns = [n for n in t.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))] + \
            [n for c in t.body if isinstance(c, ast.ClassDef) for n in c.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
        for fd in fns:
            if _READ_ONLY_FN.fullmatch(fd.name):
                continue
            quiet = {id(x) for c in ast.walk(fd) if isinstance(c, ast.Call) and _callname(c) == wname and c.args
                     and isinstance(c.args[0], ast.Constant) and c.args[0].value == name for x in ast.walk(c)}
            for x in ast.walk(fd):
                if id(x) in quiet:
                    continue
                if (isinstance(x, ast.Name) and x.id in names and isinstance(x.ctx, ast.Load)) or (
                        isinstance(x, ast.Attribute) and x.attr == name and isinstance(x.value, ast.Name)
                        and x.value.id in mods and isinstance(x.ctx, ast.Load)):
                    out.append(f"{s}.py:{x.lineno} {name}")
    return sorted(set(out))


def writer_tests(paths, table):
    """(bare, unwritten, missing): tests of a written protection list, and loads of a verdict list, outside its writer
    ["file:line NAME"]; the rows whose writer is never called for them; protection and verdict-literal rows with no
    writer"""
    texts = {p.stem: p.read_text(encoding="utf-8", errors="replace") for p in paths}
    src = {s: t.splitlines() for s, t in texts.items()}
    trees = {}
    bare, unwritten, missing = [], [], []
    for key, r in sorted(table["rows"].items()):
        if r.get("class") not in ("protection", "verdict literal"):
            continue
        m, name = key.split(".", 1)
        if r.get("writer") is None:
            missing.append(key)
            continue
        assert r["writer"] in WRITERS, f"protections.json: {key}'s writer {r['writer']!r} is not one the scan knows"
        test = re.compile(rf"\bin\s+{re.escape(name)}\b")
        wm, pat = WRITERS[r["writer"]]
        call, wm = re.compile(pat.replace("{n}", re.escape(name))), wm or m
        found = any(call.search(code) for _i, _fn, code in _functions(src.get(wm, [])))
        if r["class"] == "verdict literal":
            bare += _literal_loads(texts, trees, m, name, r["writer"].split(".")[-1])
        else:
            for i, fn, code in _functions(src.get(m, [])):
                if test.search(code.split("#")[0]) and not _READ_ONLY_FN.fullmatch(fn):
                    bare.append(f"{m}.py:{i} {name}")
        if not found:
            unwritten.append(key)
    return bare, unwritten, missing


# C4's skip writer on the publish side (atu-method 2026-12-15, group 3): every protection test on a publish step's apply
# path goes through publish_steps.skip_protected. The steps are the scripts publish_edition runs (_step / _run_step); a
# step's apply path is every function of its own module reachable by name from the __main__ branch that takes
# --apply-folder (its reports are not). There, a membership test (in / not in) of a name bound from a protection-file
# read, or of a call to a function that reads one (itself or through another such function), stops the build. A test
# inside an assert decides nothing and does not. Its reach: a step's own module; a name bound by assignment.
_STEP = re.compile(r"""_(?:run_)?step\([^\n]*["']5-machinery/scripts/(\w+)\.py["']""")


def step_modules(publish_text):
    """the modules publish_edition runs as steps, from its _step / _run_step calls"""
    return sorted(set(_STEP.findall(publish_text)))


def _callname(c):
    return c.func.id if isinstance(c.func, ast.Name) else c.func.attr if isinstance(c.func, ast.Attribute) else None


def _apply_path(tree):
    """the module's functions reachable by name from its __main__ --apply-folder branch"""
    funcs = {n.name: n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    calls = lambda node: [_callname(c) for c in ast.walk(node) if isinstance(c, ast.Call)]
    todo, seen = [], set()
    for n in tree.body:
        if isinstance(n, ast.If) and "__main__" in ast.unparse(n.test):
            for b in ast.walk(n):
                if isinstance(b, ast.If) and "'--apply-folder'" in ast.unparse(b.test):
                    todo += [x for s in b.body for x in calls(s)]
    while todo:
        f = todo.pop()
        if f in funcs and f not in seen:
            seen.add(f)
            todo += calls(funcs[f])
    return [funcs[f] for f in sorted(seen)]


def _loaders(trees, src):
    """{(module, function)}: the loaders - functions whose return value is a protection-file read: a protection-file
    literal, a module constant holding one, a call to a loader (its own module's, one imported by name, or module.name),
    or a name the function bound from one of those. Returns (loaders, reads, bound_in, loader_call)"""
    consts, funcs, names, mods, lines = {}, {}, {}, {}, {}
    for m, t in trees.items():
        lines[m] = src[m].splitlines()
        consts[m] = {a.targets[0].id for a in t.body if isinstance(a, ast.Assign) and len(a.targets) == 1
                     and isinstance(a.targets[0], ast.Name) and _files_in(_seg(lines[m], a.value))}
        funcs[m] = {f.name: f for f in t.body if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef))}
        names[m] = {x.asname or x.name: (i.module, x.name) for i in ast.walk(t) if isinstance(i, ast.ImportFrom)
                    and i.module in trees for x in i.names}
        mods[m] = {x.asname or x.name: x.name for i in ast.walk(t) if isinstance(i, ast.Import) for x in i.names
                   if x.name in trees}
    found, memo = set(), {}

    def loader_call(m, c):
        if isinstance(c.func, ast.Name):
            return (m, c.func.id) in found or names[m].get(c.func.id) in found
        return isinstance(c.func, ast.Attribute) and isinstance(c.func.value, ast.Name) and \
            (mods[m].get(c.func.value.id), c.func.attr) in found

    def facts(m, node):
        """(a literal or constant read, the calls in it) - computed once per node"""
        if id(node) not in memo:
            sub = list(ast.walk(node))
            memo[id(node)] = (bool(_files_in(_seg(lines[m], node))) or any(isinstance(x, ast.Name) and x.id in consts[m]
                                                                          for x in sub),
                              [x for x in sub if isinstance(x, ast.Call)])
        return memo[id(node)]

    def reads(m, node, bound=frozenset()):
        static, calls = facts(m, node)
        return static or any(loader_call(m, x) for x in calls) or (isinstance(node, ast.Name) and node.id in bound)

    shape = {}     # (module, function) -> (its single-name assignments' values, its return values)
    for m, fs in funcs.items():
        for n, fd in fs.items():
            sub = list(ast.walk(fd))
            shape[m, n] = ([a for a in sub if isinstance(a, ast.Assign) and len(a.targets) == 1 and isinstance(a.targets[0], ast.Name)],
                           [r.value for r in sub if isinstance(r, ast.Return) and r.value is not None])

    def bound_in(m, fd):
        return {a.targets[0].id for a in shape[m, fd.name][0] if reads(m, a.value)}
    while True:
        new = set()
        for (m, n), (_assigns, rets) in shape.items():
            if (m, n) not in found and rets:
                bound = bound_in(m, funcs[m][n]) if any(isinstance(r, ast.Name) for r in rets) else frozenset()
                if any(reads(m, r, bound) for r in rets):
                    new.add((m, n))
        if not new:
            return found, reads, bound_in, loader_call
        found |= new


def _seg(lines, node):
    """the node's source text (ast.get_source_segment re-splits the whole file on every call)"""
    s = [x.encode("utf-8") for x in lines[node.lineno - 1:node.end_lineno]]     # the offsets count UTF-8 bytes
    if not s:
        return ""
    if len(s) == 1:
        return s[0][node.col_offset:node.end_col_offset].decode("utf-8", "replace")
    return b"\n".join([s[0][node.col_offset:]] + s[1:-1] + [s[-1][:node.end_col_offset]]).decode("utf-8", "replace")


def skip_tests(paths, steps):
    """["file:line function"]: the membership tests (in / not in) on a step's apply path of a name bound from a
    protection-file read or a loader call, or of a loader call itself, made outside skip_protected"""
    src = {p.stem: p.read_text(encoding="utf-8", errors="replace") for p in paths}
    trees = {m: ast.parse(t) for m, t in src.items()}
    _found, reads, bound_in, loader_call = _loaders(trees, src)
    out = []
    for m in sorted(set(steps) & set(trees)):
        for fd in _apply_path(trees[m]):
            bound = bound_in(m, fd)
            quiet = {id(c) for a in ast.walk(fd) if isinstance(a, ast.Assert) for c in ast.walk(a)}
            for c in ast.walk(fd):
                if isinstance(c, ast.Compare) and id(c) not in quiet:
                    for op, r in zip(c.ops, c.comparators):
                        if isinstance(op, (ast.In, ast.NotIn)) and ((isinstance(r, ast.Name) and r.id in bound) or
                                                                    (isinstance(r, ast.Call) and loader_call(m, r))):
                            out.append(f"{m}.py:{c.lineno} {fd.name}")
    return sorted(set(out), key=lambda s: (s.split(":")[0], int(s.split(":")[1].split()[0])))


def check_writers(w):
    """[] when every protection list is tested only through its writer, else what stops the build"""
    bad = []
    if w["bare"]:
        bad.append(f"{len(w['bare'])} membership test(s) of a protection list outside its writer (C4): "
                   f"{', '.join(w['bare'][:5])}")
    if w["unwritten"]:
        bad.append(f"protection row(s) whose writer is never called for them: {', '.join(w['unwritten'][:5])}")
    if w["skip_bare"]:
        bad.append(f"{len(w['skip_bare'])} protection test(s) on a publish step's apply path outside skip_protected (C4): "
                   f"{', '.join(w['skip_bare'][:5])}")
    if w["missing"]:
        bad.append(f"protection row(s) with no writer (C4): {', '.join(w['missing'][:5])}")
    return bad


def _calibrate():
    """m23: must-find - a planted module's 'book c:v' set, its (book, (c, v)) set, its (verse, band) set and its
    verse-keyed dict; must-not - a set of words and an empty set; check must name an unclassified entry, a vanished row,
    a dead row and a stale hash, and pass an agreeing table"""
    import types
    m = types.ModuleType("planted")
    m.HELD = {"alma 7:16", "mosiah 2:1"}
    m.TUPLE = {("mosiah", (26, 17))}
    m.BAND = {("alma 7:16", "oral")}
    m.DICT = {"ether 3:4": "why"}
    m.WORDS = {"and", "but"}
    m.EMPTY = set()
    inv = inventory({"planted": m})
    assert set(inv) == {"planted.HELD", "planted.TUPLE", "planted.BAND", "planted.DICT"}, f"calibration: scan ({sorted(inv)})"
    rows = {k: {"class": "protection"} for k in inv}
    good = {"rows": rows, "hash": table_hash(rows)}
    assert check(inv, good) == [], f"calibration: an agreeing table must pass ({check(inv, good)})"
    for name, t, want in (("unclassified", {"rows": {k: v for k, v in rows.items() if k != "planted.HELD"}}, "no row"),
                          ("vanished", {"rows": dict(rows, **{"planted.GONE": {"class": "review"}})}, "no longer finds"),
                          ("dead", {"rows": dict(rows, **{"planted.HELD": {"class": "dead"}})}, "class is not one")):
        t["hash"] = table_hash(t["rows"])
        assert any(want in b for b in check(inv, t)), f"calibration: check must name the {name} entry"
    assert any("hash" in b for b in check(inv, {"rows": rows, "hash": "0" * 64})), "calibration: a stale hash must be named"
    # (planted .txt names: the gold wall keeps the real gold file's name out of this module)
    assert _files_in('p = "a/gold.txt"') == {"gold.txt"} and _files_in('"a/x-gold.txt"') == {"x-gold.txt"}, \
        "calibration: a gold file is a protection file"
    assert not _files_in('T = "x/planted-pregold.txt"'), "calibration: pregold is no gold file"
    # part two: a literal read, a module constant used in a function, a constant imported from another module, and an
    # f-string read the scan must refuse to resolve
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        a, b = Path(td) / "pa.py", Path(td) / "pb.py"
        a.write_text('PINS = REPO / "data/final-pins.json"\n\n\ndef f():\n    return PINS.read_text()\n\n\n'
                     'def g():\n    return open("5-machinery/scripts/w9-held.txt")\n\n\n'
                     'def h(n):\n    return Path(f"{n}-held.txt").read_text()\n\n\n'
                     'def j(d):\n    return list(d.glob("*-held.txt"))\n\n\n'
                     'def q(x):\n    return open(x + "-held.txt")\n\n\n'
                     'def r(n):\n    print(f"held {n} verses (review-held.txt)")\n', encoding="utf-8")
        b.write_text('from pa import (PINS,\n                QUIET)\n\n\ndef k():\n    return PINS\n\n\n'
                     'def m140():\n    return open("m140-released.txt")\n\n\n'
                     'def flags():\n    return json.loads((S / "edition-flags.json").read_text()).get("holds", {})\n\n\n'
                     'def switches():\n    return json.loads((S / "edition-flags.json").read_text())["shipped"]\n\n\n'
                     'def role(d):\n    return d.get("holds") == "on"\n\n\n'
                     'def rel(n):\n    return Path(f"{n}-released.txt").read_text()\n', encoding="utf-8")
        rw, un = file_reads([a, b])
        want = {"pa.<module> final-pins.json", "pa.f final-pins.json", "pa.g w9-held.txt", "pb.<module> final-pins.json",
                "pb.k final-pins.json", "pb.m140 m140-released.txt", "pb.flags edition-flags.json"}
        assert set(rw) == want, f"calibration: file reads ({sorted(rw)})"
        assert [c for _f, c in un] == ['return Path(f"{n}-held.txt").read_text()', 'return list(d.glob("*-held.txt"))',
                                       'return open(x + "-held.txt")', 'return Path(f"{n}-released.txt").read_text()'], \
            f"calibration: the f-string, glob and fragment reads must be unresolved; a message naming a file must not ({un})"
        reads = {k: {"class": "writer"} for k in rw}
        t = {"rows": {}, "reads": reads}
        assert check_reads(rw, [], t) == [], "calibration: agreeing read rows must pass"
        assert any("cannot resolve" in x for x in check_reads(rw, un, t)), "calibration: an unresolved read must stop"
        assert any("no row" in x for x in check_reads(rw, [], {"reads": {k: v for k, v in reads.items() if k != "pa.g w9-held.txt"}})), \
            "calibration: a read with no row must stop"
        # C4's writers: a test through _held passes; a bare test in a rule stops; the same in a calibration does not; a
        # protection row with no writer stops, and a pending one does not
        c = Path(td) / "pc.py"
        c.write_text('HELD = {"alma 7:16"}\n\n\ndef rule(v):\n    return not _held("HELD", v)\n\n\n'
                     'def rule2(v):\n    return v not in HELD   # a bare test\n\n\n'
                     'def _calibrate_pc():\n    assert "alma 7:16" in HELD\n', encoding="utf-8")
        tw = {"rows": {"pc.HELD": {"class": "protection", "writer": "_held"}}}
        assert writer_tests([c], tw) == (["pc.py:9 HELD"], [], []), f"calibration: writers ({writer_tests([c], tw)})"
        c.write_text('HELD = {"alma 7:16"}\n\n\ndef rule(v):\n    return not _held("HELD", v)\n', encoding="utf-8")
        assert writer_tests([c], tw) == ([], [], []) and \
            check_writers({"bare": [], "unwritten": [], "missing": [], "skip_bare": []}) == []
        assert writer_tests([c], {"rows": {"pc.OTHER": {"class": "protection", "writer": "_held"}}})[1] == ["pc.OTHER"], \
            "calibration: a writer row whose module never calls _held for it must be named"
        assert writer_tests([c], {"rows": {"pc.HELD": {"class": "protection"}}})[2] == ["pc.HELD"], \
            "calibration: a protection row with no writer must stop"
        # the publish side's writer: called in publish_steps for a list another module imports
        s_ = Path(td) / "publish_steps.py"
        s_.write_text('LST = {"alma 7:16": "x"}\n\n\ndef hold(f):\n    _protect("LST", LST)\n', encoding="utf-8")
        e_ = Path(td) / "pe.py"
        e_.write_text('from publish_steps import LST\n', encoding="utf-8")
        tp = {"rows": {"pe.LST": {"class": "protection", "writer": "publish_steps._protect"}}}
        assert writer_tests([s_, e_], tp) == ([], [], []), f"calibration: the publish writer ({writer_tests([s_, e_], tp)})"
        s_.write_text('LST = {"alma 7:16": "x"}\n', encoding="utf-8")
        assert writer_tests([s_, e_], tp)[1] == ["pe.LST"], "calibration: a publish row whose writer is never called"
        # a verdict list (the literal: group): every load of it in a function goes through its writer - an `in`, an `&`, a
        # .get and a subscript each stop, in its own module or through another module's import; the writer call's own
        # arguments, a calibration and the module-level build do not
        lv, lm = Path(td) / "plit.py", Path(td) / "plm.py"
        good_l = ('LST = {"alma 7:16": "x"}\nLST.setdefault("ether 3:4", "y")\n\n\n'
                  'def rule(v, ws):\n    return _literal("LST", v, hit=any(w in LST.get(v, "") for w in ws))\n\n\n'
                  'def _calibrate_plit():\n    assert "alma 7:16" in LST\n')
        tl = {"rows": {"plit.LST": {"class": "verdict literal", "writer": "_literal"}}}
        lv.write_text(good_l, encoding="utf-8")
        lm.write_text("import plit as P\n", encoding="utf-8")
        assert writer_tests([lv, lm], tl) == ([], [], []), f"calibration: a verdict list read through its writer ({writer_tests([lv, lm], tl)})"
        for plant in ("    return v in LST\n", "    return {v} & set(LST)\n", "    return LST.get(v)\n", "    return LST[v]\n"):
            lv.write_text(good_l + "\n\ndef bad(v):\n" + plant, encoding="utf-8")
            assert writer_tests([lv, lm], tl)[0] == ["plit.py:14 LST"], f"calibration: a bare verdict-list load {plant!r} must stop"
        lv.write_text(good_l, encoding="utf-8")
        lm.write_text("import plit as P\n\n\ndef f(v):\n    return P.LST.get(v)\n", encoding="utf-8")
        assert writer_tests([lv, lm], tl)[0] == ["plm.py:5 LST"], "calibration: another module's load of a verdict list must stop"
        assert writer_tests([lv], {"rows": {"plit.LST": {"class": "verdict literal"}}})[2] == ["plit.LST"], \
            "calibration: a verdict-literal row with no writer must stop"
        # a step's writer, skip_protected, naming the list among its sources (group 3); a bare test of the list stops
        d_ = Path(td) / "pd.py"
        d_.write_text('RJ = {"alma 7:16"}\n\n\ndef ch(k, skip):\n    return skip_protected(k, {**skip, "RJ": RJ})\n', encoding="utf-8")
        tdr = {"rows": {"pd.RJ": {"class": "protection", "writer": "publish_steps.skip_protected"}}}
        assert writer_tests([d_], tdr) == ([], [], []), f"calibration: the step writer ({writer_tests([d_], tdr)})"
        d_.write_text('RJ = {"alma 7:16"}\n\n\ndef ch(k, skip):\n    return skip_protected(k, skip) or k in RJ\n', encoding="utf-8")
        assert writer_tests([d_], tdr) == (["pd.py:5 RJ"], ["pd.RJ"], []), f"calibration: a bare step test ({writer_tests([d_], tdr)})"
        # group 3: a step's apply path tests its protections only through skip_protected; its report may test them bare
        assert step_modules('    _step(oral, s, r, "F", "5-machinery/scripts/w9.py", "w9")\n'
                            '        _run_step(oral, "5-machinery/scripts/w8.py", "w8", ["--classes", x])\n'
                            '    import w7\n') == ["w8", "w9"], "calibration: the step list"
        st = Path(td) / "pstep.py"
        good_ = ('import json, sys\nfrom publish_steps import skip_protected\nHELD = REPO / "5-machinery/scripts/p-held.txt"\n\n\n'
                 'def _pins():\n    return set(json.loads(open("final-pins.json").read())["pins"])\n\n\n'
                 'def _changes(folder):\n    pins = {"final-pins.json": _pins()}\n'
                 '    held = {HELD.name: set(HELD.read_text().split())}\n    out = []\n'
                 '    for k in folder:\n        if skip_protected(k, {**pins, **held}):\n            continue\n        out.append(k)\n'
                 '    assert "alma 7:16" in _pins()\n    return out\n\n\n'
                 'def apply_folder(folder):\n    gone = _sizes(folder)\n    return [k for k in _changes(folder) if k not in gone]\n\n\n'
                 'def _sizes(folder):\n    pins = _pins()\n    return {len(k) for k in folder if k in pins}\n\n\n'
                 'def report(out):\n    pins = _pins()\n    return [k for k in out if k in pins]\n\n\n'
                 'if __name__ == "__main__":\n    if sys.argv[1] == "--apply-folder":\n        apply_folder(sys.argv[2])\n'
                 '    else:\n        report(sys.argv[1])\n')
        for plant, want in ((None, []), ("if k in pins:", ["pstep.py:15 _changes"]),
                            ("if k not in _pins():", ["pstep.py:15 _changes"]),
                            ("if k in held or skip_protected(k, pins):", ["pstep.py:15 _changes"])):
            # _sizes is on the apply path, so its bare `k in pins` is named too - the good module has one
            want = sorted(want + ["pstep.py:29 _sizes"], key=lambda s: int(s.split(":")[1].split()[0]))
            st.write_text(good_ if plant is None else good_.replace("if skip_protected(k, {**pins, **held}):", plant), encoding="utf-8")
            got_ = skip_tests([st], ["pstep"])
            assert got_ == want, f"calibration: the step tests with {plant!r} ({got_})"


def chain_modules():
    """import every module of the publish chain (env_guard's closure) in this process"""
    sys.path.insert(0, str(SCRIPTS))
    import env_guard
    out = {}
    for m in sorted(env_guard.modules(env_guard.roots())):
        if m in ("env_guard", "protections_scan"):
            continue
        out[m] = importlib.import_module(m)
    return out


if __name__ == "__main__":
    _calibrate()
    if sys.argv[1:2] == ["--inventory"]:
        mods = chain_modules()
        inv = inventory(mods)
        paths = sorted(Path(m.__file__) for m in mods.values())
        rw, un = file_reads(paths)
        wb, wu, wm = writer_tests(paths, load_table())
        steps = step_modules((SCRIPTS / "publish_edition.py").read_text(encoding="utf-8"))
        unseen = sorted(set(steps) - {p.stem for p in paths})
        assert steps and not unseen, f"protections scan: publish steps outside the chain's closure: {unseen}"
        wsk = skip_tests(paths, steps)
        Path(sys.argv[2]).write_text(json.dumps({"lists": inv, "reads": rw, "unresolved": un,
                                                 "writers": {"bare": wb, "unwritten": wu, "missing": wm, "skip_bare": wsk}},
                                                sort_keys=True, indent=0), encoding="utf-8")
        print(f"protections scan: {len(inv)} verse-keyed lists, {len(rw)} protection-file reads, {len(un)} unresolved, "
              f"{len(wb)} bare protection test(s), {len(steps)} steps, {len(wsk)} bare step test(s)")
    elif sys.argv[1:2] == ["--check"]:
        d = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
        bad = check(d["lists"], load_table()) + check_reads(d["reads"], d["unresolved"], load_table()) + \
            check_writers(d["writers"])
        print("\n".join(bad) or f"protections scan: every list and read classified ({tally(load_table())})")
        sys.exit(1 if bad else 0)
    elif sys.argv[1:2] == ["--write-hash"]:
        t = load_table()
        t["hash"] = table_hash(t["rows"], t.get("reads"))
        TABLE.write_text(json.dumps(t, sort_keys=True, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"protections.json: hash written over {len(t['rows'])} rows ({tally(t)})")
