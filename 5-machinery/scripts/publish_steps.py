"""The publish steps that act on a laid-out folder: the pins (final-pins.json) and the holds (hold_drift and its restore),
moved out of publish_edition.py so that no script needs to import publish_edition (publication (b), atu-method's tactical
lens T2/T3 (b)). Reads no edition but the pre-gold one (legacy-data/text-files/v5-pregold, for --store-holds / --fill-holds only)
and nothing of gold.
"""
import atexit, contextlib, json, re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "5-machinery/scripts"))
from edition_paths import PREGOLD

PINS = REPO / "legacy-data/text-files/v4-editorial/final-pins.json"
_norm = lambda x: re.sub(r"[^a-z0-9]", "", x.lower())   # book-file name matching only (not a word check)


def _words(lines):
    """The verse's exact tokens (atu-method's B1 ruling, 2026-12-06): whitespace-split, case and punctuation kept, so a
    fused word ('men,to'), a split word, a case or punctuation change, or a stray '+' / '/' is a word change. The one
    stated exception: SPACING beside a '--' dash is ignored ('--' is its own token). A line break at a dash records no
    space either way, and the source has both ('Jews--even' broken at the dash; Alma 9:28 'been-- if', Hel 12:13
    'Move-- it' - the m149 re-read showed a narrower rule false-refusing those two). Residual, stated: a pin may change
    the spacing at a dash; it cannot change, fuse or split a word or any other punctuation.
    Replaces _norm here, which kept letters and digits only and let all of those through (m149 audit, B1)."""
    return re.sub(r"\s*--\s*", " -- ", " ".join(l.strip() for l in lines)).split()


def _calibrate_words():
    """Must refuse each planted change; must accept a pure break move and a break at '--' (m23)."""
    v = ["and they are given by the manifestations of the Spirit of God unto men,", "to profit them."]
    ok = lambda new: _words(v) == _words(new)
    assert ok(["and they are given by the manifestations of the Spirit of God unto men, to profit them."]), "a join"
    assert ok(["and they are given by the manifestations", "of the Spirit of God unto men,", "to profit them."]), "a split"
    assert _words(["the Jews--", "even"]) == _words(["the Jews--even"]), "a break at -- is no word change"
    assert _words(["the Jews", "--even"]) == _words(["the Jews--even"]), "a break before -- is no word change"
    assert _words(["been--", "if they"]) == _words(["been-- if they"]), "Alma 9:28's shape: a break at a spaced dash"
    assert _words(["earth--Move--", "it is moved."]) == _words(["earth--Move-- it is moved."]), "Hel 12:13's shape"
    assert _words(["the Jews--even"]) != _words(["the Jews even"]), "a deleted -- is a word change"
    assert _words(["the ⁴Jews"]) != _words(["the Jews"]), "a dropped marker is a word change"
    for bad in (["and they are given by the manifestations of the Spirit of God unto men,to profit them."],
                ["and they are given by the manifestations of the Spirit of Godunto men,", "to profit them."],
                ["and they are given by the mani festations of the Spirit of God unto men,", "to profit them."],
                ["and they are given by the manifestations of the Spirit of God unto men,", "To profit them."],
                ["and they are given by the manifestations of the Spirit of God unto men, + to profit them."],
                ["and they are given by the manifestations of the Spirit of God unto men, / to profit them."],
                ["and they are given by the manifestations of the Spirit of God unto men", "to profit them."],
                ["and they are given by the manifestations of the Spirit of God unto men,", "to profit them;"],
                ["and they are given by the manifestations of the Spirit of God to men,", "to profit them."]):
        assert not ok(bad), f"calibration: _words must refuse {bad}"


_calibrate_words()


# C4's skip writer for the subprocess steps (atu-method 2026-12-15, group 3). publish_edition's _run_step passes each step
# '--protected-out <path>'; the step's first call, take_protected_out, takes it off sys.argv, and every protection test on
# the step's apply path goes through skip_protected, which records [source, verse] there. A run without the argument (a
# report, a standalone run) records nothing; a step given the path that records nothing has skipped nothing.
_PROT_OUT = {"path": None, "rows": set(), "paused": False}


def take_protected_out():
    """a publish step's first call: take '--protected-out <path>' off sys.argv (before the step reads its own arguments),
    create the file empty, and write the recorded rows there at exit"""
    if "--protected-out" not in sys.argv:
        return
    n = sys.argv.index("--protected-out")
    _PROT_OUT["path"] = Path(sys.argv[n + 1])
    del sys.argv[n:n + 2]
    _PROT_OUT["path"].write_text("", encoding="utf-8")
    atexit.register(_write_protected_out)


def _write_protected_out():
    _PROT_OUT["path"].write_text("".join(json.dumps(list(r)) + "\n" for r in sorted(_PROT_OUT["rows"])), encoding="utf-8")


def skip_protected(key, sources):
    """C4's skip writer: True when a protection holds the verse - the truth value of `key in` the union of sources
    ({source: set of verse keys}, each source a protection list's or file's name) - and, in a run given --protected-out,
    the verse recorded under every source that holds it"""
    hit = [s for s, ks in sources.items() if key in ks]
    if hit and _PROT_OUT["path"] is not None and not _PROT_OUT["paused"]:
        _PROT_OUT["rows"].update((s, key) for s in hit)
    return bool(hit)


@contextlib.contextmanager
def unrecorded():
    """protection tests made on another edition than the one being built (w212b's calibration reads the published one)
    are not this build's skips"""
    was, _PROT_OUT["paused"] = _PROT_OUT["paused"], True
    try:
        yield
    finally:
        _PROT_OUT["paused"] = was


def literal_hit(name, key, table):
    """C4's verdict-list writer for a step (w238's GATED): the list's entry for the verse - a dict's value, True for a set
    member - or None; in a run given --protected-out, a verse the list names is recorded as literal:<name>"""
    if key not in table:
        return None
    if _PROT_OUT["path"] is not None and not _PROT_OUT["paused"]:
        _PROT_OUT["rows"].add(("literal:" + name, key))
    return table[key] if isinstance(table, dict) else True


def read_protected_out(path):
    """{source: sorted verse keys} from a step's --protected-out file; a source outside C4's closed vocabulary
    (provenance.protect_sources, or literal:<a verdict list>) stops the build"""
    import provenance
    ok, out = provenance.protect_sources() | {"literal:" + n for n in provenance.literals()}, {}
    for ln in Path(path).read_text(encoding="utf-8").splitlines():
        src, key = json.loads(ln)
        if src not in ok:
            raise ValueError(f"protection source {src!r} is not in C4's vocabulary")
        out.setdefault(src, set()).add(key)
    return {s: sorted(k) for s, k in sorted(out.items())}


def _calibrate_protected_out():
    """m23: skip_protected keeps the truth value of `in` and records every source that holds the verse, only when given a
    path and not paused; read_protected_out reads the rows back and refuses a source outside the vocabulary"""
    import tempfile
    saved = dict(_PROT_OUT, rows=set(_PROT_OUT["rows"]))
    src = {"final-pins.json": {"alma 7:16", "mosiah 2:1"}, "stan-overrides.json": {"alma 7:16"}}
    try:
        _PROT_OUT.update(path=None, rows=set(), paused=False)
        assert skip_protected("alma 7:16", src) and not _PROT_OUT["rows"], "calibration: a run with no path records nothing"
        with tempfile.TemporaryDirectory() as td:
            _PROT_OUT["path"] = Path(td) / "p.jsonl"
            for k in ("alma 7:16", "mosiah 2:1", "ether 3:4"):
                assert skip_protected(k, src) == (k in set().union(*src.values())), f"calibration: the truth value at {k}"
            with unrecorded():
                assert skip_protected("alma 7:16", {"w9-held.txt": {"alma 7:16"}})
            assert _PROT_OUT["rows"] == {("final-pins.json", "alma 7:16"), ("stan-overrides.json", "alma 7:16"),
                                         ("final-pins.json", "mosiah 2:1")}, f"calibration: the rows ({_PROT_OUT['rows']})"
            assert literal_hit("_LISTED", "alma 7:16", {"alma 7:16": "and he"}) == "and he" and \
                literal_hit("_LISTED", "ether 3:4", {"alma 7:16": "and he"}) is None, "calibration: literal_hit's value"
            _write_protected_out()
            assert read_protected_out(_PROT_OUT["path"]) == {"final-pins.json": ["alma 7:16", "mosiah 2:1"],
                                                             "literal:_LISTED": ["alma 7:16"],
                                                             "stan-overrides.json": ["alma 7:16"]}, "calibration: read back"
            _PROT_OUT["path"].write_text('["planted-list", "alma 7:16"]\n', encoding="utf-8")
            try:
                read_protected_out(_PROT_OUT["path"])
            except ValueError:
                pass
            else:
                raise AssertionError("calibration: a source outside the vocabulary must stop")
    finally:
        _PROT_OUT.clear()
        _PROT_OUT.update(saved)


_calibrate_protected_out()


def _protect(source, keys):
    """C4's publish-side writer: the verses (engine keys, 'alma 12:15') a protection made this step hold or skip, into the
    step provenance record as '<book file> c:v' under `source` - a list or file name, never a reason. A source
    literal:<LIST> (a verdict list set the step's verdict, w238's GATED) goes to the step's literal entry instead"""
    import provenance
    names = {_norm(re.sub(r"^\d+-|-2020.*$", "", f.stem)): f.name for f in PREGOLD.glob("*-v5.txt")}
    rk = [f"{names[_norm(k.rsplit(' ', 1)[0])]} {k.rsplit(' ', 1)[1]}" for k in keys]
    if source.startswith("literal:"):
        provenance.literal(source.split(":", 1)[1], rk)
    else:
        provenance.protect(source, rk)


def apply_pins(folder):
    """Lever-3 per-verse pins (final-pins.json): Stan's per-verse judgment, applied after the simulation; checked
    against the engine on every build and reported where it differs (pin_vs_rules.py). Refuses if a pin's words
    differ from the verse's. Returns the pinned verse names."""
    if not PINS.exists():
        return []
    pins = json.loads(PINS.read_text(encoding="utf-8"))["pins"]
    done = []
    for key, pin in pins.items():
        book, cv = key.rsplit(" ", 1)
        f = next((f for f in Path(folder).glob("*-v5.txt") if _norm(re.sub(r"^\d+-|-2020.*$", "", f.stem)) == _norm(book)), None)
        assert f is not None, f"pin {key}: no book file"
        L = f.read_text(encoding="utf-8").splitlines()
        i = L.index(cv)
        j = i + 1
        while j < len(L) and L[j].strip() and not re.fullmatch(r"\d+:\d+", L[j].strip()):
            j += 1
        old = L[i + 1:j]
        assert _words(old) == _words(pin["lines"]), f"pin {key}: words differ from the verse - refused"
        L[i + 1:j] = pin["lines"]
        f.write_text("\n".join(L) + "\n", encoding="utf-8")
        done.append(key)
    _protect("final-pins.json", done)
    return done


# Verses whose engine lines drifted and failed the two-lens audit (atu-method's drift verdict on 2ae96b6, 2026-12-03,
# PASS-WITH-EXCLUSIONS), and w170 (2)(c): each keeps its stored lines until its engine fix passes. A data file
# (drift-held.json), read here and by seam_sim, so the engine imports no publish code. (The dead "ether 1:43" branch,
# released with SEAM_REL_END, went with the move.)
DRIFT_HELD = json.loads((REPO / "5-machinery/scripts/drift-held.json").read_text(encoding="utf-8"))["verses"]


def _dash_held():
    """seam_sim.DASH_HELD, read as a literal from seam_sim.py (no import of the engine here)."""
    import ast
    tree = ast.parse((REPO / "5-machinery/scripts/seam_sim.py").read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "DASH_HELD" for t in node.targets):
            d = ast.literal_eval(node.value)
            assert "3nephi 6:17" in d, "DASH_HELD: 3 Ne 6:17 must be on the list (calibration)"
            return d
    raise AssertionError("DASH_HELD not found in seam_sim.py")


def _verse_span(lines, cv):
    a = lines.index(cv); b = a + 1
    while b < len(lines) and lines[b].strip() and not re.fullmatch(r"\d+:\d+", lines[b].strip()):
        b += 1
    return a + 1, b


# the held verses' lines are data, each with its reason (atu-nlp-wiki w251; step 1 of the parse-first order): a build
# does not read them back from the edition it is writing. --store-holds (dry run) writes the file from the live edition
HELD_LINES = REPO / "5-machinery/scripts/held-lines.json"
_STORING = {} if "--store-holds" in sys.argv else None
_HELD = None


BOOK_KEYS = {"1nephi", "2nephi", "jacob", "enos", "jarom", "omni", "words-of-mormon", "mosiah", "alma", "helaman", "3nephi",
             "4nephi", "mormon", "ether", "moroni"}   # the engine's book keys (bofm_generate BOOKFILE)


def _restore(folder, key, reason=""):
    """Put verse `key`'s held lines into the laid-out folder (words must be identical)."""
    global _HELD
    book, cv = key.rsplit(" ", 1)
    name = next(f.name for f in PREGOLD.glob("*-v5.txt") if _norm(re.sub(r"^\d+-|-2020.*$", "", f.stem)) == _norm(book))
    if _HELD is None and _STORING is None:
        _HELD = json.loads(HELD_LINES.read_text(encoding="utf-8"))["verses"]
    # --fill-holds (dry run only, for measuring a changed input): a verse newly held takes its published lines
    if _STORING is None and key not in _HELD and "--fill-holds" in sys.argv:
        assert "--dry-run" in sys.argv, "--fill-holds is a dry run: add --dry-run"
        src = (PREGOLD / name).read_text(encoding="utf-8").splitlines()
        i, j = _verse_span(src, cv)
        _HELD[key] = {"reason": reason, "lines": src[i:j]}
        print("unstored hold:", key, "|", reason)
    if _STORING is not None:
        src = (PREGOLD / name).read_text(encoding="utf-8").splitlines()
        i, j = _verse_span(src, cv)
        keep = src[i:j]
        _STORING[key] = {"reason": reason, "lines": keep}
    else:
        if key not in _HELD:
            sys.exit(f"hold {key}: no stored lines - run publish_edition.py --dry-run --store-holds first")
        keep = _HELD[key]["lines"]
    _put_lines(folder, key, keep)


def _put_lines(folder, key, keep, what="drift hold"):
    """Put lines `keep` in place of verse `key`'s lines in the laid-out folder (the words must be identical)."""
    book, cv = key.rsplit(" ", 1)
    name = next(f.name for f in PREGOLD.glob("*-v5.txt") if _norm(re.sub(r"^\d+-|-2020.*$", "", f.stem)) == _norm(book))
    f = Path(folder) / name
    L = f.read_text(encoding="utf-8").splitlines()
    a, b = _verse_span(L, cv)
    # letters and digits compared (as validate_text_integrity does): a break at a dash ("blessed-- / unto", SEAM_DASH_SPLIT)
    # changes the whitespace split, not the words
    assert _words(L[a:b]) == _words(keep), f"{what} {key}: words differ - refused"
    L[a:b] = keep
    f.write_text("\n".join(L) + "\n", encoding="utf-8")


def _folder_lines(folder, key):
    """Verse `key`'s lines in the laid-out folder, or None when the verse is not there."""
    book, cv = key.rsplit(" ", 1)
    name = next((f.name for f in PREGOLD.glob("*-v5.txt") if _norm(re.sub(r"^\d+-|-2020.*$", "", f.stem)) == _norm(book)), None)
    f = Path(folder) / name if name else None
    if f is None or not f.exists():
        return None
    L = f.read_text(encoding="utf-8").splitlines()
    if cv not in L:
        return None
    a, b = _verse_span(L, cv)
    return L[a:b]


def _review_release_ok(engine_lines, lensed_lines):
    """A review release holds only while the engine's lines equal the lensed lines exactly (atu-method 2026-12-16)."""
    return engine_lines is not None and [l.rstrip() for l in engine_lines] == [l.rstrip() for l in lensed_lines]


def _calibrate_review_release():
    """m23: must-release (lines equal), must-hold (a line moved; a verse missing)."""
    lensed = ["For the Lord would not suffer,", "that: Inasmuch as ye will not keep"]
    assert _review_release_ok(list(lensed), lensed), "calibration: review release - equal lines must release"
    assert not _review_release_ok(["For the Lord would not suffer, that:", "Inasmuch as ye will not keep"], lensed), \
        "calibration: review release - moved lines must hold"
    assert not _review_release_ok(None, lensed), "calibration: review release - a missing verse must hold"


def _review_releases(folder, rr_rows, pinned=frozenset(), m140_rel=frozenset()):
    """The review-released rows split (REVIEW_RELEASED_STALE_UNHELD, atu-method gates sec. 115, 4949840): released - the
    engine's lines here equal the lensed lines, and the verse passes every hold - or stale - moved since. A stale row
    holds its verse at its lensed lines here, whatever other hold names it. Before, a stale row was only reported, and
    restored only if another hold list named it (at that list's older lines); otherwise the verse moved, unread. A pin or
    an m140 release outranks a stale row, as it outranks every hold. Returns (released, stale held, stale outranked)."""
    rel = {k for k, row in rr_rows.items() if _review_release_ok(_folder_lines(folder, k), row["lines"])}
    held, outr = [], []
    for k in sorted(set(rr_rows) - rel):
        if k in pinned or k in m140_rel:
            print(f"review-released: {k} - the engine's lines differ from the lensed lines; a pin or m140 release outranks "
                  "the hold, back to atu-method")
            outr.append(k)
            continue
        _put_lines(folder, k, rr_rows[k]["lines"], "stale review release")
        print(f"review-released: {k} - the engine's lines differ from the lensed lines; held at its lensed lines, "
              "back to atu-method")
        held.append(k)
    return rel, held, outr


def _calibrate_stale_release():
    """m23 for REVIEW_RELEASED_STALE_UNHELD, on a scratch folder: must-hold Alma 4:14 (its lensed lines, m204 wave 4; the
    engine's lines planted from SEAM_OUTER_RULED_PHRASE's layout, which breaks before 'because of the resurrection') is put
    back at its lensed lines; must-pass Alma 25:5 (its lensed lines unmoved) publishes as it is; a pin outranks the hold"""
    import io, tempfile
    l414 = ["Looking forward to that day,", "thus retaining a remission of their sins;",
            "being filled with great joy because of the resurrection of the dead, according to the will and power and "
            "deliverance of Jesus Christ from the bands of death."]
    a414 = l414[:2] + ["being filled with great joy",
                       "because of the resurrection of the dead, according to the will and power and deliverance of Jesus "
                       "Christ from the bands of death."]
    l255 = ["And the remainder,", "having fled into the east wilderness, and having usurped the power and authority over "
            "the Lamanites,", "caused that many of the Lamanites should perish by fire because of their belief--"]
    rows = {"alma 4:14": {"lines": l414}, "alma 25:5": {"lines": l255}}
    name = next(f.name for f in PREGOLD.glob("*-v5.txt") if _norm(re.sub(r"^\d+-|-2020.*$", "", f.stem)) == "alma")
    with tempfile.TemporaryDirectory() as td:
        bf = Path(td) / name
        for pin in (frozenset(), frozenset({"alma 4:14"})):
            bf.write_text("\n".join(["4:14", *a414, "", "25:5", *l255, ""]) + "\n", encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                rel, held, outr = _review_releases(td, rows, pinned=pin)
            assert "alma 25:5" in rel and _folder_lines(td, "alma 25:5") == l255, \
                "calibration: stale review release - must-pass Alma 25:5 (lines unmoved) publishes as it is"
            if not pin:
                assert held == ["alma 4:14"] and _folder_lines(td, "alma 4:14") == l414, \
                    "calibration: stale review release - must-hold Alma 4:14 is put back at its lensed lines"
            else:
                assert outr == ["alma 4:14"] and not held and _folder_lines(td, "alma 4:14") == a414, \
                    "calibration: stale review release - a pin outranks the hold"


def hold_drift(folder, release=False):
    """Put each held verse's stored lines (held-lines.json) into the laid-out folder. Returns the held names."""
    done = []
    # C4: every source's verses, each list a verse is on (a later .update overwrites only the reason); recorded at the end
    srcs = {}

    class _Holds(dict):
        def add(self, src, d):
            self.update(d)
            srcs.setdefault(src, set()).update(d)
    # an increment's interaction holds (edition-flags.json "holds"): verses where the shipped switches together give a
    # layout no single switch gave alone keep their published lines until that interaction is audited
    holds = _Holds()
    holds.add("DRIFT_HELD", DRIFT_HELD)    # drift-held.json
    holds.add("edition-flags.json", json.loads((REPO / "5-machinery/scripts/edition-flags.json").read_text(
        encoding="utf-8")).get("holds", {}))
    # seam_sim's DASH_HELD verses "keep their published lines (m41)" - held here too, at publish, not only at the dash split
    # (atu-method 2026-12-04, ledger DASH_HELD_NOT_A_HOLD). Read from seam_sim.py's source, so there is one list
    holds.add("DASH_HELD", _dash_held())
    # the engine's review list (w102 (2): verses past the bound in an "it came to pass" verse keep their published layout
    # until Stan rules w103), written by seam_sim beside its band folders
    rv = Path(folder).parent / "review-held.txt"
    if rv.exists():
        holds.add("review-held.txt", {k.strip(): "engine review (w102 (2))" for k in rv.read_text(encoding="utf-8").splitlines() if k.strip()})
    # the parse-audit fold (atu-method's staged fold, 2026-12-05): every verse whose lines the corrected parse changes keeps
    # its published lines until the two lenses gate it (m41) - the list ud_fold_hold.py writes
    uf = REPO / "5-machinery/scripts/ud-fold-held.txt"
    if uf.exists() and not release:
        holds.add("ud-fold-held.txt", {k.strip(): "UD fold: lines held until gated (atu-method staged fold)"
                      for k in uf.read_text(encoding="utf-8").splitlines() if k.strip() and not k.startswith("#")})
    # a shipped switch set's verses the gate did not release (atu-method's release rule, 2026-12-06: "every other changed
    # verse is held at its current published lines") - written by switch_gate_hold.py, one 'book c:v' per line
    sg = REPO / "5-machinery/scripts/switch-gate-held.txt"
    if sg.exists() and not release:
        holds.add("switch-gate-held.txt", {k.strip(): "switch gate: changed by a shipped switch, not released (held at published lines)"
                      for k in sg.read_text(encoding="utf-8").splitlines() if k.strip() and not k.startswith("#")})
    # the retired a / an new-referent point (w163) is the engine default (SEAM_MOTREF_RETIRED); each verse it changes keeps its
    # published lines, with the reason - "waiting on Stan's yes" or "defect: <cause>" - the visible defect list (atu-method sec. 97)
    mh = REPO / "5-machinery/scripts/motref-held.txt"
    if mh.exists() and not release:
        for ln in mh.read_text(encoding="utf-8").splitlines():
            if ln.strip() and not ln.startswith("#"):
                k, _, why = ln.partition("#")
                holds[k.strip()] = "a/an point retired (w163): " + why.strip()
                srcs.setdefault("motref-held.txt", set()).add(k.strip())
    # three-verb chains the two-verb join (w261 / w263) does not cover: held at the published lines (atu-method 2026-12-11, m147)
    ch = REPO / "5-machinery/scripts/chain3-held.txt"
    if ch.exists() and not release:
        for ln in ch.read_text(encoding="utf-8").splitlines():
            if ln.strip() and not ln.startswith("#"):
                k, _, why = ln.partition("#")
                holds[k.strip()] = "three-verb chain: " + why.strip()
                srcs.setdefault("chain3-held.txt", set()).add(k.strip())
    # the undo of the withdrawn w205 / w208 steps (w285 (c), w284 (c); atu-method 2026-12-11): a verse whose engine layout still
    # carries a break the step made is held at its pre-step lines, with the reason in held-lines.json
    uh = REPO / "5-machinery/scripts/undo-held.txt"
    if uh.exists() and not release:
        for ln in uh.read_text(encoding="utf-8").splitlines():
            if ln.strip() and not ln.startswith("#"):
                k, _, why = ln.partition("#")
                holds[k.strip()] = "undo of the withdrawn w205 / w208 step (w285 (c), w284 (c)): " + why.strip()
                srcs.setdefault("undo-held.txt", set()).add(k.strip())
    # UD parse folds (2026-12-12): a verse whose fold moves a line the lenses rejected is held at its published lines, with the
    # reason and exit in held-lines.json (atu-method: Mormon 2:21 REJECT)
    fh = REPO / "5-machinery/scripts/fold-held.txt"
    if fh.exists() and not release:
        for ln in fh.read_text(encoding="utf-8").splitlines():
            if ln.strip() and not ln.startswith("#"):
                k, _, why = ln.partition("#")
                holds[k.strip()] = "UD parse fold, lenses rejected the moved line: " + why.strip()
                srcs.setdefault("fold-held.txt", set()).add(k.strip())
    # verses carrying a break from a rule Stan has since withdrawn (w254 withdrew w211 and w214): kept as live until  [m187 TC1: FW-COMPLETE(settings)]
    # they have seen what would rejoin. Released under w258: the stored lines are now the rejoined ones
    # [m187 TC1: FW-COMPLETE(settings)]
    wd = REPO / "5-machinery/scripts/w254-held.txt"
    if wd.exists() and not release:
        # [m187 TC1: FW-COMPLETE(settings)]
        holds.add("w254-held.txt", {k.split("#")[0].strip(): "w254 / w258: held at the released lines"
                      for k in wd.read_text(encoding="utf-8").splitlines() if k.strip() and not k.startswith("#")})
    # verses the regenerated v4-assembled would move (one-build step 3): held at their published lines until step 4
    rg = REPO / "5-machinery/scripts/regen-held.txt"
    if rg.exists() and not release:
        holds.add("regen-held.txt", {k.strip(): "regeneration 2026-12"
                      for k in rg.read_text(encoding="utf-8").splitlines() if k.strip() and not k.startswith("#")})
    # a pin is Stan's line for the verse, and Stan's lines outrank the engine (m92); a hold only keeps the engine's change
    # off the page, so it never undoes a pin (2026-12-06: Hel 3:33's new pin was silently restored to v5 by
    # switch-gate-held, because pins were applied first)
    pinned = set(json.loads(PINS.read_text(encoding="utf-8"))["pins"]) if PINS.exists() else set()
    # m140 (Stan 2026-12-06, 'Yes, narrowly'): past the bound, where no seam is open and the published break is one the canon
    # bars, the engine's long line replaces the cut - verse by verse, after atu-method's two-lens gate. A gated verse is
    # listed in m140-released.txt and takes the engine's lines through every hold (review included).
    m140 = REPO / "5-machinery/scripts/m140-released.txt"
    m140_rel = {k.strip() for k in m140.read_text(encoding="utf-8").splitlines()
                if k.strip() and not k.startswith("#")} if m140.exists() else set()
    # review releases (atu-method 2026-12-16, option (b); review-released.json's "about"): a lensed verse passes every hold,
    # but only while the engine's lines here equal the lines the lenses cleared; moved since, it is held and reported
    rr = REPO / "5-machinery/scripts/review-released.json"
    rr_rows = json.loads(rr.read_text(encoding="utf-8"))["verses"] if rr.exists() else {}
    _calibrate_review_release()
    _calibrate_stale_release()
    rr_rel, rr_stale, rr_out = _review_releases(folder, rr_rows, pinned, m140_rel)
    if rr_stale:
        srcs.setdefault("review-released.json", set()).update(rr_stale)     # C4: held at the lensed lines
        done.extend(rr_stale)
    for src_, ks_ in (("outranked:final-pins.json", set(rr_out) & pinned), ("outranked:m140-released.txt", set(rr_out) & m140_rel)):
        if ks_:
            srcs.setdefault(src_, set()).update(ks_)
    # the pin and m140 checks compare keys exactly, so every hold must carry the engine's book key ("words-of-mormon"):
    # a hold keyed "wordsofmormon 1:7" still restored its verse (_restore normalizes) but would have outranked a pin on it
    bad = sorted(k for k in holds if k.rsplit(" ", 1)[0] not in BOOK_KEYS)
    bad += sorted(k for k in rr_rows if k.rsplit(" ", 1)[0] not in BOOK_KEYS)
    assert not bad, f"holds keyed by a book name the pins and releases do not use: {bad}"
    for key in holds:
        if key in pinned or key in m140_rel or key in rr_rel or key in rr_stale:
            srcs.setdefault("outranked:final-pins.json", set()).update({key} & pinned)    # C4: the hold the pin outranks
            srcs.setdefault("outranked:m140-released.txt", set()).update({key} & m140_rel)
            srcs.setdefault("outranked:review-released.json", set()).update({key} & (rr_rel | set(rr_stale)))
            continue
        _restore(folder, key, holds[key])
        done.append(key)
    if release:
        # --release-holds lifts the released lists only: every DRIFT_HELD verse (an engine gap held until its fix passes,
        # the v4-assembled regeneration's W115C_NEEDS_INPUT_BREAK and removed-input-break holds among them, atu-method
        # 2026-12-17) still stands at its stored lines after the release, unless a pin, m140 or a review release outranks
        # it as above
        if _STORING is None:
            for key in sorted(set(DRIFT_HELD) - pinned - m140_rel - rr_rel - set(rr_stale)):
                book, cv = key.rsplit(" ", 1)
                name = next(f.name for f in PREGOLD.glob("*-v5.txt") if _norm(re.sub(r"^\d+-|-2020.*$", "", f.stem)) == _norm(book))
                got = (Path(folder) / name).read_text(encoding="utf-8").splitlines()
                i, j = _verse_span(got, cv)
                assert key in done and got[i:j] == _HELD[key]["lines"], \
                    f"--release-holds: DRIFT_HELD verse {key} is not at its stored lines after the release ({got[i:j]})"
    _protect("DRIFT_HELD", sorted(srcs.pop("DRIFT_HELD", ())))    # the protection list by name (the scan's writer check)
    for src_, ks_ in sorted(srcs.items()):
        _protect(src_, sorted(ks_))
    return done


