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
import hashlib, importlib, json, re, sys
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
_PFILE = re.compile(r"[A-Za-z0-9_.-]*(?:held[A-Za-z0-9_.-]*|final-pins|overrides|released[A-Za-z0-9_.-]*|gold)\.(?:txt|json)")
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
# test cannot bypass the record. The publish-side protections get their writers in the next groups (atu-method's
# order, 2026-12-15); until then they are named here, and any other protection row without a writer stops the build.
WRITER_PENDING = frozenset({"w205.RULED_JOINED"})
# a row's writer: "_held" (seam_sim's, called in the row's own module) or "<module>._protect" (the publish side's,
# called in that module, group 2) - a bare `in NAME` in the row's own module stops the build either way
WRITERS = {"_held": None, "publish_steps._protect": "publish_steps"}
_READ_ONLY_FN = re.compile(r"_calibrate\w*|_guard_protections")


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


def writer_tests(paths, table):
    """(bare, unwritten, missing): bare membership tests of a written protection list ["file:line NAME"]; the rows whose
    writer is never called for them; protection rows with no writer that are not on WRITER_PENDING"""
    src = {p.stem: p.read_text(encoding="utf-8", errors="replace").splitlines() for p in paths}
    bare, unwritten, missing = [], [], []
    for key, r in sorted(table["rows"].items()):
        if r.get("class") != "protection":
            continue
        m, name = key.split(".", 1)
        if r.get("writer") is None:
            if key not in WRITER_PENDING:
                missing.append(key)
            continue
        assert r["writer"] in WRITERS, f"protections.json: {key}'s writer {r['writer']!r} is not one the scan knows"
        test = re.compile(rf"\bin\s+{re.escape(name)}\b")
        call = re.compile(rf"{re.escape(r['writer'].split('.')[-1])}\(\s*[\"']{re.escape(name)}[\"']")
        wm = WRITERS[r["writer"]] or m
        found = any(call.search(code) for _i, _fn, code in _functions(src.get(wm, [])))
        for i, fn, code in _functions(src.get(m, [])):
            if test.search(code.split("#")[0]) and not _READ_ONLY_FN.fullmatch(fn):
                bare.append(f"{m}.py:{i} {name}")
        if not found:
            unwritten.append(key)
    return bare, unwritten, missing


def check_writers(w):
    """[] when every protection list is tested only through its writer, else what stops the build"""
    bad = []
    if w["bare"]:
        bad.append(f"{len(w['bare'])} membership test(s) of a protection list outside its writer _held (C4): "
                   f"{', '.join(w['bare'][:5])}")
    if w["unwritten"]:
        bad.append(f"protection row(s) whose module never calls _held for them: {', '.join(w['unwritten'][:5])}")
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
        assert writer_tests([c], tw) == ([], [], []) and check_writers({"bare": [], "unwritten": [], "missing": []}) == []
        assert writer_tests([c], {"rows": {"pc.OTHER": {"class": "protection", "writer": "_held"}}})[1] == ["pc.OTHER"], \
            "calibration: a writer row whose module never calls _held for it must be named"
        assert writer_tests([c], {"rows": {"pc.HELD": {"class": "protection"}}})[2] == ["pc.HELD"], \
            "calibration: a protection row with no writer must stop"
        assert writer_tests([c], {"rows": {"w205.RULED_JOINED": {"class": "protection"}}})[2] == [], \
            "calibration: a pending writer row does not stop"
        # the publish side's writer: called in publish_steps for a list another module imports
        s_ = Path(td) / "publish_steps.py"
        s_.write_text('LST = {"alma 7:16": "x"}\n\n\ndef hold(f):\n    _protect("LST", LST)\n', encoding="utf-8")
        e_ = Path(td) / "pe.py"
        e_.write_text('from publish_steps import LST\n', encoding="utf-8")
        tp = {"rows": {"pe.LST": {"class": "protection", "writer": "publish_steps._protect"}}}
        assert writer_tests([s_, e_], tp) == ([], [], []), f"calibration: the publish writer ({writer_tests([s_, e_], tp)})"
        s_.write_text('LST = {"alma 7:16": "x"}\n', encoding="utf-8")
        assert writer_tests([s_, e_], tp)[1] == ["pe.LST"], "calibration: a publish row whose writer is never called"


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
        Path(sys.argv[2]).write_text(json.dumps({"lists": inv, "reads": rw, "unresolved": un,
                                                 "writers": {"bare": wb, "unwritten": wu, "missing": wm}},
                                                sort_keys=True, indent=0), encoding="utf-8")
        print(f"protections scan: {len(inv)} verse-keyed lists, {len(rw)} protection-file reads, {len(un)} unresolved, "
              f"{len(wb)} bare protection test(s)")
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
