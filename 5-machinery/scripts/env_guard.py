"""The publish chain's environment switches (atu-method 2026-12-15, the class of 839b87f): every name the chain reads from
the environment, found in its source on every build - publish_edition, parse_repair, each script publish_edition runs,
and every local module any of them imports, followed to closure. A real publish refuses a name the chain reads that is
set and is none of:
  - a SEAM_ switch (publish_edition's own refusal: set only as edition-flags.json ships it),
  - a BOFM_R_ parse-repair switch (publish_edition's own refusal: never on a real publish),
  - a name on ALLOWED (it changes no line: a diagnostic output path).
So a new switch read anywhere in the chain is refused the day it is written, whatever its prefix. A read whose name the
scan cannot resolve (a variable, not a literal) stops the build unless it is on DYNAMIC, with what it reads."""
import re, sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
ALLOWED = {
    "A1_RETYPE_OUT": "seam_sim: a diagnostic file the A1 retype rows are written to; no line changes",
    "A1_VETO_OUT": "seam_sim: a diagnostic file the A1 veto rows are written to; no line changes",
}
# reads by a variable, each with the names it can read (file name, the line's code as written)
DYNAMIC = {
    ("seam_sim.py", 'if os.environ.get(_k, "0") == "1":'): "SEAM_W322B / SEAM_W322_BOTH (retired; SEAM_ names)",
    ("edition_flags.py", "if k not in os.environ:"): "the shipped SEAM_ flags (edition_flags.apply)",
    ("edition_flags.py", "os.environ[k] = str(v)"): "the shipped SEAM_ flags (edition_flags.apply)",
    ("edition_flags.py", "return {k: os.environ[k] for k, v in load().items() if k in os.environ and os.environ[k] != str(v)}"):
        "the shipped SEAM_ flags (edition_flags.overrides)",
}
_IMP = re.compile(r"^\s*(?:import\s+([\w\s,.]+?)\s*(?:#.*)?$|from\s+([\w.]+)\s+import\b)")
_READ = re.compile(r"\benviron\.get\(|\bgetenv\(|\benviron\[|\benviron\.setdefault\(|\bin\s+(?:_?os\.)?environ\b"
                   r"|\benviron\.(?:items|keys|values)\(\)")
_LIT = re.compile(r"""(?:environ\.get\(|getenv\(|environ\[|environ\.setdefault\()\s*["']([^"'{}]+)["']"""
                  r"""|["']([A-Za-z_][A-Za-z0-9_]*)["']\s+(?:not\s+)?in\s+(?:_?os\.)?environ\b""")


def _bases():
    out = [SCRIPTS]
    for p in sys.path:
        q = Path(p) if p else None
        if q and q.is_dir() and "site-packages" not in str(q) and not str(q).startswith(sys.base_prefix) and q not in out:
            out.append(q)
    return out


def _find(mod, bases):
    for b in bases:
        p = b / (mod.replace(".", "/") + ".py")
        if p.exists():
            return p
    return None


def roots(pub=None):
    """publish_edition, parse_repair, and every script publish_edition runs (named as 5-machinery/scripts/<x>.py)"""
    pub = pub or SCRIPTS / "publish_edition.py"
    run = re.findall(r"5-machinery/scripts/(\w+)\.py", pub.read_text(encoding="utf-8"))
    return sorted({"publish_edition", "parse_repair"} | set(run))


def modules(names, bases=None):
    """the local modules `names` import, followed to closure: {module: path}"""
    bases = bases or _bases()
    seen, todo = {}, list(names)
    while todo:
        m = todo.pop()
        if m in seen:
            continue
        p = _find(m, bases)
        seen[m] = p
        if p is None:
            continue
        for ln in p.read_text(encoding="utf-8", errors="replace").splitlines():
            mm = _IMP.match(ln)
            if not mm:
                continue
            mods = [x.strip().split()[0] for x in mm.group(1).split(",") if x.strip()] if mm.group(1) else [mm.group(2)]
            todo.extend(x for x in mods if x and x not in seen and _find(x, bases) is not None)
    return {m: p for m, p in seen.items() if p is not None}


def scan(paths):
    """(names, unresolved): {name: ['file:line', ...]} for every literal read; [(file name, code)] for a read by a variable
    not on DYNAMIC"""
    names, unres = {}, []
    for p in sorted(paths):
        for n, ln in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            code = ln.split("#")[0] if not re.search(r"""["'][^"']*#""", ln) else ln
            if not _READ.search(code):
                continue
            lits = [a or b for a, b in _LIT.findall(code)]
            for x in lits:
                names.setdefault(x, []).append(f"{p.name}:{n}")
            if not lits and (p.name, ln.strip()) not in DYNAMIC:
                unres.append((p.name, ln.strip()))
    return names, unres


def refused(env, names):
    """the names the chain reads that env sets and no other guard or ALLOWED covers"""
    return sorted(k for k in names if k in env and not k.startswith(("SEAM_", "BOFM_R_")) and k not in ALLOWED)


def chain_reads():
    """the chain's modules and reads - this file left out: it reads no environment, and its DYNAMIC table quotes reads"""
    mods = {m: p for m, p in modules(roots()).items() if p.resolve() != Path(__file__).resolve()}
    names, unres = scan(mods.values())
    return mods, names, unres


def _calibrate():
    """m23. must-find: the scan finds BOFM_V0_CACHE_DIR (bofm_generate), BOFM_MATRIX (matrix_pass), SEAM_FORCE_CLOSE (seam_sim)
    and parse_repair's BOFM_R_ASIDE (BOFM_R_FTHAT until its fold, a94), and a planted read by a variable is unresolved; must-refuse BOFM_V0_CACHE_DIR and
    BOFM_MATRIX set (to any value, '0' included); must-pass: an environment with only names the chain does not read (PATH,
    PYTHON*, logging), the ALLOWED paths, and SEAM_ / BOFM_R_ names (their own guards)"""
    import tempfile
    mods, names, unres = chain_reads()
    for want, where in (("BOFM_V0_CACHE_DIR", "bofm_generate.py"), ("BOFM_MATRIX", "matrix_pass.py"),
                        ("SEAM_FORCE_CLOSE", "seam_sim.py"), ("BOFM_R_ASIDE", "parse_repair.py")):
        assert any(x.startswith(where + ":") for x in names.get(want, [])), \
            f"calibration: env guard - the scan must find {want} in {where} ({len(mods)} modules followed)"
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "planted.py"
        f.write_text("import os\nX = os.environ.get(name_)\nY = os.environ.get('LOG_LEVEL', '')\n", encoding="utf-8")
        n_, u_ = scan([f])
        assert u_ == [("planted.py", "X = os.environ.get(name_)")] and n_ == {"LOG_LEVEL": ["planted.py:3"]}, \
            f"calibration: env guard - a read by a variable must be unresolved ({u_}, {n_})"
    for env in ({"BOFM_V0_CACHE_DIR": "C:/elsewhere"}, {"BOFM_MATRIX": "0"}, {"BOFM_ALLOW_REPARSE": "1"}):
        assert refused(env, names) == sorted(env), f"calibration: env guard - must refuse {sorted(env)}"
    ok = {"PATH": "x", "PYTHONPATH": "x", "PYTHONIOENCODING": "utf-8", "PYTHONHASHSEED": "0", "PYTHONUTF8": "1",
          "LOGLEVEL": "DEBUG", "A1_VETO_OUT": "x", "A1_RETYPE_OUT": "x", "SEAM_W320": "1", "BOFM_R_FTHAT": "1"}
    assert refused(ok, names) == [], f"calibration: env guard - must pass {refused(ok, names)}"
    return mods, names, unres


if __name__ == "__main__":
    mods, names, unres = _calibrate()
    print(f"env guard: {len(mods)} modules, {len(names)} names read; unresolved {len(unres)}")
    for k in sorted(names):
        kind = "SEAM_ guard" if k.startswith("SEAM_") else "BOFM_R_ guard" if k.startswith("BOFM_R_") else \
            "allowed" if k in ALLOWED else "REFUSED on a real publish"
        print(f"  {k:28s} {kind:26s} {', '.join(names[k][:3])}")
    for u in unres:
        print("  unresolved:", u)
