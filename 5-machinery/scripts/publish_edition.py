"""Publish the edition: lay out the generator's assembled lines (data/text-files/v4-assembled/) with the
w37 seam simulation (seam_sim.py, read-aloud band) and write the result to data/text-files/v5-published/,
which build_book.py and the validators read. Shipped by Stan 2026-12-03 ("ship the preview version;
it's an improvement").

Refuses to write unless every verse's words, headers and order are identical to v4-assembled (only line
breaks may differ) and the simulation's own calibration passed (it exits non-zero otherwise).

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/publish_edition.py [--dry-run]
then: py -3 build_book.py --all booklist.txt --out books/ ; bump sw.js
"""
import re, sys, shutil, subprocess, tempfile, os, json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
ASSEMBLED = REPO / "data/text-files/v4-assembled"
PUBLISHED = REPO / "data/text-files/v5-published"
PINS = REPO / "data/text-files/v4-editorial/final-pins.json"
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
    return done


# Verses whose engine lines drifted from v5-published and failed the two-lens audit (atu-method's drift verdict on
# 2ae96b6, 2026-12-03, PASS-WITH-EXCLUSIONS): each keeps its v5 lines (l.144 / m41: "published lines kept
# meanwhile") until its engine fix passes. The lines are read from v5-published at publish time, so they cannot
# drift; words are checked as for a pin.
DRIFT_HELD = {
    # one line of 60 counted words (l.139); loses the licensed break before "because of the excellent qualities";
    # release when the "--but" elliptical conjunct / a61 round 3 fix passes
    "alma 46:40": "drift verdict 2ae96b6: 60-word line",
    # w170 (2)(c): the engine now divides "then is his grace sufficient for you, / that by his grace ye may be perfect" (it left
    # the engine-review set, so no other hold names it); the verse keeps its published lines until Stan has seen the divided form
    "moroni 10:32": "w170 (2)(c): engine divides before 'that by his grace'; held at the published lines until Stan sees it",
}
# "unto me / of thy seed, upon all the face of the earth" was a fragment (l.127): released with SEAM_REL_END (cleared in
# the oral band by atu-method's lenses, dd9fca4), which ships in edition-flags.json
if False and \
        json.loads((REPO / "5-machinery/scripts/edition-flags.json").read_text(encoding="utf-8"))["flags"].get("SEAM_REL_END") != "1":
    DRIFT_HELD["ether 1:43"] = "drift verdict 2ae96b6: relative-tail fragment"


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


# w111 (b)'s pilot freeze (3408961) is RETIRED: w113 (Stan 2026-12-05, atu-nlp-wiki 771bd1f) lifted it - the pilot
# readings are calibration weights, and rule changes at those places go through the normal lenses. Its list reader
# and in-script calibration went with it.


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
    name = next(f.name for f in PUBLISHED.glob("*-v5.txt") if _norm(re.sub(r"^\d+-|-2020.*$", "", f.stem)) == _norm(book))
    if _HELD is None and _STORING is None:
        _HELD = json.loads(HELD_LINES.read_text(encoding="utf-8"))["verses"]
    # --fill-holds (dry run only, for measuring a changed input): a verse newly held takes its published lines
    if _STORING is None and key not in _HELD and "--fill-holds" in sys.argv:
        assert "--dry-run" in sys.argv, "--fill-holds is a dry run: add --dry-run"
        src = (PUBLISHED / name).read_text(encoding="utf-8").splitlines()
        i, j = _verse_span(src, cv)
        _HELD[key] = {"reason": reason, "lines": src[i:j]}
        print("unstored hold:", key, "|", reason)
    if _STORING is not None:
        src = (PUBLISHED / name).read_text(encoding="utf-8").splitlines()
        i, j = _verse_span(src, cv)
        keep = src[i:j]
        _STORING[key] = {"reason": reason, "lines": keep}
    else:
        if key not in _HELD:
            sys.exit(f"hold {key}: no stored lines - run publish_edition.py --dry-run --store-holds first")
        keep = _HELD[key]["lines"]
    f = Path(folder) / name
    L = f.read_text(encoding="utf-8").splitlines()
    a, b = _verse_span(L, cv)
    # letters and digits compared (as validate_text_integrity does): a break at a dash ("blessed-- / unto", SEAM_DASH_SPLIT)
    # changes the whitespace split, not the words
    assert _words(L[a:b]) == _words(keep), f"drift hold {key}: words differ - refused"
    L[a:b] = keep
    f.write_text("\n".join(L) + "\n", encoding="utf-8")


def hold_drift(folder, release=False):
    """Put each DRIFT_HELD verse's current v5-published lines into the laid-out folder. Returns the held names."""
    done = []
    # an increment's interaction holds (edition-flags.json "holds"): verses where the shipped switches together give a
    # layout no single switch gave alone keep their published lines until that interaction is audited
    holds = dict(DRIFT_HELD)
    holds.update(json.loads((REPO / "5-machinery/scripts/edition-flags.json").read_text(encoding="utf-8")).get("holds", {}))
    # seam_sim's DASH_HELD verses "keep their published lines (m41)" - held here too, at publish, not only at the dash split
    # (atu-method 2026-12-04, ledger DASH_HELD_NOT_A_HOLD). Read from seam_sim.py's source, so there is one list
    holds.update(_dash_held())
    # the engine's review list (w102 (2): verses past the bound in an "it came to pass" verse keep their published layout
    # until Stan rules w103), written by seam_sim beside its band folders
    rv = Path(folder).parent / "review-held.txt"
    if rv.exists():
        holds.update({k.strip(): "engine review (w102 (2))" for k in rv.read_text(encoding="utf-8").splitlines() if k.strip()})
    # the parse-audit fold (atu-method's staged fold, 2026-12-05): every verse whose lines the corrected parse changes keeps
    # its published lines until the two lenses gate it (m41) - the list ud_fold_hold.py writes
    uf = REPO / "5-machinery/scripts/ud-fold-held.txt"
    if uf.exists() and not release:
        holds.update({k.strip(): "UD fold: lines held until gated (atu-method staged fold)"
                      for k in uf.read_text(encoding="utf-8").splitlines() if k.strip() and not k.startswith("#")})
    # a shipped switch set's verses the gate did not release (atu-method's release rule, 2026-12-06: "every other changed
    # verse is held at its current published lines") - written by switch_gate_hold.py, one 'book c:v' per line
    sg = REPO / "5-machinery/scripts/switch-gate-held.txt"
    if sg.exists() and not release:
        holds.update({k.strip(): "switch gate: changed by a shipped switch, not released (held at published lines)"
                      for k in sg.read_text(encoding="utf-8").splitlines() if k.strip() and not k.startswith("#")})
    # the retired a / an new-referent point (w163) is the engine default (SEAM_MOTREF_RETIRED); each verse it changes keeps its
    # published lines, with the reason - "waiting on Stan's yes" or "defect: <cause>" - the visible defect list (atu-method sec. 97)
    mh = REPO / "5-machinery/scripts/motref-held.txt"
    if mh.exists() and not release:
        for ln in mh.read_text(encoding="utf-8").splitlines():
            if ln.strip() and not ln.startswith("#"):
                k, _, why = ln.partition("#")
                holds[k.strip()] = "a/an point retired (w163): " + why.strip()
    # three-verb chains the two-verb join (w261 / w263) does not cover: held at the published lines (atu-method 2026-12-11, m147)
    ch = REPO / "5-machinery/scripts/chain3-held.txt"
    if ch.exists() and not release:
        for ln in ch.read_text(encoding="utf-8").splitlines():
            if ln.strip() and not ln.startswith("#"):
                k, _, why = ln.partition("#")
                holds[k.strip()] = "three-verb chain: " + why.strip()
    # the undo of the withdrawn w205 / w208 steps (w285 (c), w284 (c); atu-method 2026-12-11): a verse whose engine layout still
    # carries a break the step made is held at its pre-step lines, with the reason in held-lines.json
    uh = REPO / "5-machinery/scripts/undo-held.txt"
    if uh.exists() and not release:
        for ln in uh.read_text(encoding="utf-8").splitlines():
            if ln.strip() and not ln.startswith("#"):
                k, _, why = ln.partition("#")
                holds[k.strip()] = "undo of the withdrawn w205 / w208 step (w285 (c), w284 (c)): " + why.strip()
    # UD parse folds (2026-12-12): a verse whose fold moves a line the lenses rejected is held at its published lines, with the
    # reason and exit in held-lines.json (atu-method: Mormon 2:21 REJECT)
    fh = REPO / "5-machinery/scripts/fold-held.txt"
    if fh.exists() and not release:
        for ln in fh.read_text(encoding="utf-8").splitlines():
            if ln.strip() and not ln.startswith("#"):
                k, _, why = ln.partition("#")
                holds[k.strip()] = "UD parse fold, lenses rejected the moved line: " + why.strip()
    # verses carrying a break from a rule Stan has since withdrawn (w254 withdrew w211 and w214): kept as live until  [m187 TC1: FW-COMPLETE(settings)]
    # they have seen what would rejoin. Released under w258: the stored lines are now the rejoined ones
    # [m187 TC1: FW-COMPLETE(settings)]
    wd = REPO / "5-machinery/scripts/w254-held.txt"
    if wd.exists() and not release:
        # [m187 TC1: FW-COMPLETE(settings)]
        holds.update({k.split("#")[0].strip(): "w254 / w258: held at the released lines"
                      for k in wd.read_text(encoding="utf-8").splitlines() if k.strip() and not k.startswith("#")})
    # verses the regenerated v4-assembled would move (one-build step 3): held at their published lines until step 4
    rg = REPO / "5-machinery/scripts/regen-held.txt"
    if rg.exists() and not release:
        holds.update({k.strip(): "regeneration 2026-12"
                      for k in rg.read_text(encoding="utf-8").splitlines() if k.strip() and not k.startswith("#")})
    # a pin is Stan's line for the verse, and his lines outrank the engine (m92); a hold only keeps the engine's change
    # off the page, so it never undoes a pin (2026-12-06: Hel 3:33's new pin was silently restored to v5 by
    # switch-gate-held, because pins were applied first)
    pinned = set(json.loads(PINS.read_text(encoding="utf-8"))["pins"]) if PINS.exists() else set()
    # m140 (Stan 2026-12-06, 'Yes, narrowly'): past the bound, where no seam is open and the published break is one the canon
    # bars, the engine's long line replaces the cut - verse by verse, after atu-method's two-lens gate. A gated verse is
    # listed in m140-released.txt and takes the engine's lines through every hold (review included).
    m140 = REPO / "5-machinery/scripts/m140-released.txt"
    m140_rel = {k.strip() for k in m140.read_text(encoding="utf-8").splitlines()
                if k.strip() and not k.startswith("#")} if m140.exists() else set()
    # the pin and m140 checks compare keys exactly, so every hold must carry the engine's book key ("words-of-mormon"):
    # a hold keyed "wordsofmormon 1:7" still restored its verse (_restore normalizes) but would have outranked a pin on it
    bad = sorted(k for k in holds if k.rsplit(" ", 1)[0] not in BOOK_KEYS)
    assert not bad, f"holds keyed by a book name the pins and releases do not use: {bad}"
    for key in holds:
        if key in pinned or key in m140_rel:
            continue
        _restore(folder, key, holds[key])
        done.append(key)
    return done


# SEAM_W174_AMEN_JOIN at publish (w174 (a), Stan 2026-12-07; FW-RBAR-LONE, atu-method 1010f17; design A, m151 (2)): the ruling
# names "all 42 published closing Amens", so the attach runs after the holds too - a held verse keeps every other line, and
# only the barred break before its closing Amen goes. The same test as seam_sim's w174_attach: the verse's last line is one
# word token, "Amen" - the token, never the string "Amen." (FW-PUNCT). A pin or a Stan override that ends in a lone Amen is
# Stan's own line against the ruling: refused (none today).
STAN_OV = REPO / "5-machinery/scripts/stan-overrides.json"
OVERRIDES = REPO / "data/text-files/v4-editorial/overrides.json"


def _amen_lone(line):
    """the line is one word token, 'Amen'"""
    return re.findall(r"[A-Za-z0-9']+", line) == ["Amen"]


def amen_attach_lines(lines):
    """the verse's lines with a closing lone Amen line attached to the line before it (idempotent)"""
    if len(lines) >= 2 and _amen_lone(lines[-1]):
        return list(lines[:-2]) + [lines[-2].rstrip() + " " + lines[-1].strip()]
    return list(lines)


def _amen_refusals():
    """pins and Stan overrides whose lines end in a lone Amen (each is a refusal)"""
    bad = []
    if PINS.exists():
        bad += [k for k, p in json.loads(PINS.read_text(encoding="utf-8"))["pins"].items()
                if p["lines"] and _amen_lone(p["lines"][-1])]
    if STAN_OV.exists() and OVERRIDES.exists():
        ov = json.loads(OVERRIDES.read_text(encoding="utf-8"))
        bad += [k for k in json.loads(STAN_OV.read_text(encoding="utf-8"))["verses"] if ov.get(k) and _amen_lone(ov[k][-1])]
    return bad


def attach_amen(folder):
    """SEAM_W174_AMEN_JOIN after hold_drift: every closing lone Amen in the laid-out folder attached to the line before it.
    Words checked per verse (_words). Returns the verse names changed."""
    bad = _amen_refusals()
    assert not bad, f"w174 attach: a pin or Stan override ends in a lone Amen - refused (Stan's line against w174 (a)): {bad}"
    done = []
    for f in sorted(Path(folder).glob("*-v5.txt")):
        book = re.sub(r"^\d+-|-2020.*$", "", f.stem).replace("_", "")
        L = f.read_text(encoding="utf-8").splitlines()
        k, changed = 0, False
        while k < len(L):
            if re.fullmatch(r"\d+:\d+", L[k].strip()):
                a, b = _verse_span(L, L[k].strip())
                new = amen_attach_lines(L[a:b])
                if new != L[a:b]:
                    assert _words(new) == _words(L[a:b]), f"w174 attach {book} {L[k]}: words differ - refused"
                    done.append(f"{book} {L[k].strip()}")
                    L[a:b] = new
                    changed = True
                k = a + len(new)
            else:
                k += 1
        if changed:
            f.write_text("\n".join(L) + "\n", encoding="utf-8")
    return done


def _calibrate_amen():
    """m23 for the publish-time attach: must-find Alma 7:27 (held today - switch-gate-held and ud-fold-held - so only this
    step can join it) 'And thus I have spoken. Amen.' from its v5 lines, every other line kept; an unpunctuated 'Amen'
    attaches too (the token); must-not 'Look!' (1 Ne 11:19's shape), a verse whose last word is Amen on a longer line,
    an already-attached verse (idempotent); a planted pin ending in a lone Amen is refused."""
    held = set()
    for n in ("switch-gate-held.txt", "ud-fold-held.txt"):
        p = REPO / "5-machinery/scripts" / n
        if p.exists():
            held |= {k.split("#")[0].strip() for k in p.read_text(encoding="utf-8").splitlines()}
    assert "alma 7:27" in held, "calibration: w174 attach - Alma 7:27 is no longer held (re-derive the must-find)"
    src = (PUBLISHED / "09-alma-2020-sb-v5.txt").read_text(encoding="utf-8").splitlines()
    a, b = _verse_span(src, "7:27")
    v = src[a:b]
    if v[-1] != "Amen.":               # v5 already carries the join (a publish with the switch on): the shape re-made
        v = v[:-1] + [v[-1][:-len(" Amen.")], "Amen."]
    assert v[-2:] == ["And thus I have spoken.", "Amen."], f"calibration: w174 attach - Alma 7:27's v5 shape ({v[-2:]})"
    out = amen_attach_lines(v)
    assert out == v[:-2] + ["And thus I have spoken. Amen."], f"calibration: w174 attach must-find - Alma 7:27 ({out[-2:]})"
    assert _words(out) == _words(v), "calibration: w174 attach - Alma 7:27's words"
    assert amen_attach_lines(v[:-1] + ["Amen"])[-1] == "And thus I have spoken. Amen", \
        "calibration: w174 attach must-find - an unpunctuated Amen attaches (the token, not the string)"
    for keep in (["and after she had been carried away", "Look!"], ["And thus it is. Amen."], out,
                 ["Hosanna! Blessed be the name of the Most High God!", "And they did fall down"]):
        assert amen_attach_lines(keep) == keep, f"calibration: w174 attach must-not - {keep[-1]}"
    real = PINS
    try:
        import tempfile as _t
        with _t.TemporaryDirectory() as td:
            fake = Path(td) / "pins.json"
            fake.write_text(json.dumps({"pins": {"alma 7:27": {"lines": v}}}), encoding="utf-8")
            globals()["PINS"] = fake
            assert _amen_refusals() == ["alma 7:27"], "calibration: w174 attach - a pin ending in a lone Amen must be refused"
    finally:
        globals()["PINS"] = real
    assert _amen_refusals() == [], f"calibration: w174 attach - pins / Stan overrides ending in a lone Amen: {_amen_refusals()}"


_calibrate_amen()


def blocks(text):
    out, cur = [], None
    for ln in text.splitlines():
        s = ln.strip()
        if not s:
            continue
        if re.fullmatch(r"\d+:\d+", s):
            cur = [s, []]; out.append(cur)
        elif cur is None:
            out.append([s, []])
        else:
            cur[1].append(s)
    return out


def _v5_dirty(head_text):
    """The v5 book files whose working text differs from HEAD's (head_text(name) -> HEAD's text, or None if untracked)."""
    out = []
    for f in sorted(PUBLISHED.glob("*-v5.txt")):
        h = head_text(f.name)
        if h is None or h.replace("\r\n", "\n") != f.read_text(encoding="utf-8").replace("\r\n", "\n"):
            out.append(f.name)
    return out


def _git_head_text(name):
    r = subprocess.run(["git", "show", f"HEAD:data/text-files/v5-published/{name}"], cwd=REPO, capture_output=True)
    return r.stdout.decode("utf-8") if r.returncode == 0 else None


def _calibrate_clean_v5():
    """m23: the dirty check finds a changed file and passes an unchanged one (on stubbed HEAD texts, no git needed)."""
    files = sorted(PUBLISHED.glob("*-v5.txt"))
    real = {f.name: f.read_text(encoding="utf-8") for f in files}
    assert _v5_dirty(lambda n: real[n]) == [], "calibration: an unchanged v5 must read clean"
    first = files[0].name
    assert _v5_dirty(lambda n: real[n] + ("x" if n == first else "")) == [first], "calibration: a changed v5 file must be found"


def _ruled(folder, stop=True):
    """every ruled verse case shows, or the publish fails (ruled_cases.py)"""
    import ruled_cases
    bad, pending = ruled_cases.check(folder)
    print(f"ruled cases: {len(bad)} failing, {len(pending)} pending")
    for x in bad:
        print("  FAIL", x)
    if bad and stop:
        sys.exit("publish refused: a ruled verse case is not shown")


def main():
    sys.path.insert(0, str(REPO / "5-machinery/scripts"))
    dry = "--dry-run" in sys.argv
    if "--pins-only" in sys.argv:          # apply the pins to the current edition, no simulation run
        print("pinned:", ", ".join(apply_pins(PUBLISHED)) or "none"); _ruled(PUBLISHED); return
    # the edition is laid out with exactly the shipped switches (edition-flags.json): an environment that overrides one,
    # or sets an unshipped SEAM_ switch, would publish an edition no file records - refused
    sys.path.insert(0, str(REPO / "5-machinery/scripts"))
    import edition_flags
    shipped = edition_flags.load()
    # holds restore from the working-tree v5: a v5 an earlier publish already wrote makes every hold hollow - refused
    # (atu-method 2026-12-04, after increment 29's 2 Ne 27:15 hold did nothing). Restore with git checkout first
    _calibrate_clean_v5()
    if not dry and "--pins-only" not in sys.argv:
        dirty = _v5_dirty(_git_head_text)
        if dirty:
            sys.exit(f"publish refused: v5 differs from HEAD in {len(dirty)} file(s) ({', '.join(dirty[:3])}) - holds would "
                     "restore from it; run git checkout -- data/text-files/v5-published/ first")
    stray = sorted(k for k in os.environ if k.startswith("SEAM_") and k not in shipped)
    if edition_flags.overrides() or stray:
        sys.exit(f"publish refused: the environment overrides shipped flags {edition_flags.overrides()} or sets unshipped "
                 f"ones {stray} - ship a switch by adding it to edition-flags.json")
    print("edition flags:", ", ".join(f"{k}={v}" for k, v in sorted(shipped.items())) or "none")
    # m185 (1): the anchor registry is replayed on every build, dry runs included; a red entry (a rule colliding with an
    # older one, or a known collision a change has moved) stops the build before anything is laid out
    a = subprocess.run([sys.executable, str(REPO / "5-machinery/scripts/anchor_replay.py")],
                       cwd=REPO, env=os.environ.copy(), capture_output=True, text=True, encoding="utf-8")
    if a.returncode != 0:
        print(a.stdout[-3000:], a.stderr[-3000:])
        sys.exit("anchor registry red (m185): nothing written - fix the rule, or rewrite the entry in the fixing commit")
    print(a.stdout.strip().splitlines()[-1])
    with tempfile.TemporaryDirectory() as td:
        r = subprocess.run([sys.executable, str(REPO / "5-machinery/scripts/seam_sim.py"), td],
                           cwd=REPO, env=os.environ.copy(), capture_output=True, text=True, encoding="utf-8")
        if r.returncode != 0:
            print(r.stdout[-2000:], r.stderr[-3000:])
            sys.exit("seam_sim failed (calibration or error): nothing written")
        oral = Path(td) / "oral"
        print("pinned:", ", ".join(apply_pins(oral)) or "none")
        # --release-holds <out> (dry run only): leave the switch-gate and UD-fold holds off and keep the result for comparison
        release = sys.argv[sys.argv.index("--release-holds") + 1] if "--release-holds" in sys.argv else None
        assert dry or not release, "--release-holds is a dry run: add --dry-run"
        # --no-holds (dry run only): every hold list off, to measure what the current rules produce on their own
        if "--no-holds" in sys.argv:
            assert dry, "--no-holds is a dry run: add --dry-run"
            print("holds: all off (measurement)")
        else:
            print("drift held at v5:", ", ".join(hold_drift(oral, bool(release))) or "none")
        # a ruled step applies after the holds (w250): a hold keeps back unreviewed engine drift, never a ruled change
        # [m187 TC1: FW-COMPLETE(settings)]
        if shipped.get("SEAM_W214_AICTP_LONG_OPENINGS") == "1" or "SEAM_W214_AICTP_LONG_OPENINGS" in set(
                json.loads((REPO / "5-machinery/scripts/edition-flags.json").read_text(encoding="utf-8")).get("retired", [])):
            # [m187 TC1: FW-COMPLETE(settings)]
            w = subprocess.run([sys.executable, str(REPO / "5-machinery/scripts/w214.py"), "--apply-folder", str(oral)],
                               cwd=REPO, env=os.environ.copy(), capture_output=True, text=True, encoding="utf-8")
            if w.returncode != 0:
                print(w.stdout[-2000:], w.stderr[-3000:])
                # [m187 TC1: FW-COMPLETE(settings)]
                sys.exit("w214 step failed: nothing written")
            print(w.stdout.strip().splitlines()[-1])
        # m151 (2): after the holds, so a held verse's closing Amen joins too. A retired switch is shipped for good (its
        # seam_sim global is a constant), so the attach keeps running once the flag leaves "flags" for "retired"
        _retired = set(json.loads((REPO / "5-machinery/scripts/edition-flags.json").read_text(encoding="utf-8")).get("retired", []))
        if shipped.get("SEAM_W174_AMEN_JOIN") == "1" or "SEAM_W174_AMEN_JOIN" in _retired:
            print("w174 closing Amen attached:", len(attach_amen(oral)), "verses")
        # w218 runs after the holds (a held verse takes the new breaks too) and skips pinned verses itself
        w218 = [c for c, f in (("pairs", "SEAM_W218_PAIRS"), ("series", "SEAM_W218_SERIES"), ("singles", "SEAM_W218_SINGLES"))
                if shipped.get(f) == "1" or f in _retired]
        if w218:
            w = subprocess.run([sys.executable, str(REPO / "5-machinery/scripts/w218.py"), "--apply-folder", str(oral),
                                "--classes", ",".join(w218)],
                               cwd=REPO, env=os.environ.copy(), capture_output=True, text=True, encoding="utf-8")
            if w.returncode != 0:
                print(w.stdout[-2000:], w.stderr[-3000:])
                sys.exit("w218 step failed: nothing written")
            print(w.stdout.strip().splitlines()[-1])
        # lists two items to a line (Stan 2026-12-10): after w218; skips pinned and review-rejected verses itself
        if shipped.get("SEAM_SERIES_IN_TWOS") == "1" or "SEAM_SERIES_IN_TWOS" in _retired:
            w = subprocess.run([sys.executable, str(REPO / "5-machinery/scripts/series_groups.py"), "--apply-folder", str(oral)],
                               cwd=REPO, env=os.environ.copy(), capture_output=True, text=True, encoding="utf-8")
            if w.returncode != 0:
                print(w.stdout[-2000:], w.stderr[-3000:])
                sys.exit("series-in-twos step failed: nothing written")
            print(w.stdout.strip().splitlines()[-1])
        # members that repeat their opening word, one to a line (w222 (a), Stan 2026-12-10): after the lists in twos
        if shipped.get("SEAM_W222_OPENERS") == "1" or "SEAM_W222_OPENERS" in _retired:
            w = subprocess.run([sys.executable, str(REPO / "5-machinery/scripts/w222_reach.py"), "--apply-folder", str(oral)],
                               cwd=REPO, env=os.environ.copy(), capture_output=True, text=True, encoding="utf-8")
            if w.returncode != 0:
                print(w.stdout[-2000:], w.stderr[-3000:])
                sys.exit("repeated-opener step failed: nothing written")
            print(w.stdout.strip().splitlines()[-1])
        # an adverbial clause between a subject and its verb takes its own line (w225): a ruled step, after the holds
        if shipped.get("SEAM_W225_ADVERBIAL") == "1" or "SEAM_W225_ADVERBIAL" in _retired:
            w = subprocess.run([sys.executable, str(REPO / "5-machinery/scripts/w225.py"), "--apply-folder", str(oral)],
                               cwd=REPO, env=os.environ.copy(), capture_output=True, text=True, encoding="utf-8")
            if w.returncode != 0:
                print(w.stdout[-2000:], w.stderr[-3000:])
                sys.exit("w225 step failed: nothing written")
            print(w.stdout.strip().splitlines()[-1])
        # the "according to" step on Stan's w296 ruling (w212b: length alone, a cut at about 20 syllables; replaces w212): a ruled step, after the holds
        if shipped.get("SEAM_W212_ACCORDING_TO") == "1" or "SEAM_W212_ACCORDING_TO" in _retired:
            w = subprocess.run([sys.executable, str(REPO / "5-machinery/scripts/w212b.py"), "--apply-folder", str(oral)],
                               cwd=REPO, env=os.environ.copy(), capture_output=True, text=True, encoding="utf-8")
            if w.returncode != 0:
                print(w.stdout[-2000:], w.stderr[-3000:])
                sys.exit("w212b step failed: nothing written")
            print(w.stdout.strip().splitlines()[-1])
        # further time settings and absolute clauses in a dated opening, each on its own line (w215): after the holds  [m187 TC1: FW-W215]
        if shipped.get("SEAM_W215_STACKED") == "1" or "SEAM_W215_STACKED" in _retired:
            # [m187 TC1: FW-W215]
            w = subprocess.run([sys.executable, str(REPO / "5-machinery/scripts/w215.py"), "--apply-folder", str(oral)],
                               cwd=REPO, env=os.environ.copy(), capture_output=True, text=True, encoding="utf-8")
            if w.returncode != 0:
                print(w.stdout[-2000:], w.stderr[-3000:])
                # [m187 TC1: FW-W215]
                sys.exit("w215 step failed: nothing written")
            print(w.stdout.strip().splitlines()[-1])
        # a break after a long opening "when / after / if" clause (w211): a ruled step, after the holds
        # [m187 TC1: FW-COMPLETE(settings)]
        if shipped.get("SEAM_W211_OPENING") == "1" or "SEAM_W211_OPENING" in _retired:
            w = subprocess.run([sys.executable, str(REPO / "5-machinery/scripts/w211.py"), "--apply-folder", str(oral)],
                               cwd=REPO, env=os.environ.copy(), capture_output=True, text=True, encoding="utf-8")
            if w.returncode != 0:
                print(w.stdout[-2000:], w.stderr[-3000:])
                sys.exit("w211 step failed: nothing written")
            print(w.stdout.strip().splitlines()[-1])
        # a break before a finite trailing purpose clause (w205 / w237): a ruled step, after the holds
        if shipped.get("SEAM_W205_PURPOSE") == "1" or "SEAM_W205_PURPOSE" in _retired:
            w = subprocess.run([sys.executable, str(REPO / "5-machinery/scripts/w205.py"), "--apply-folder", str(oral)],
                               cwd=REPO, env=os.environ.copy(), capture_output=True, text=True, encoding="utf-8")
            if w.returncode != 0:
                print(w.stdout[-2000:], w.stderr[-3000:])
                sys.exit("w205 step failed: nothing written")
            print(w.stdout.strip().splitlines()[-1])
        # a describing aside between subject and verb takes its line (w208): a ruled step, after the holds
        if shipped.get("SEAM_W208_ASIDE") == "1" or "SEAM_W208_ASIDE" in _retired:
            w = subprocess.run([sys.executable, str(REPO / "5-machinery/scripts/w208.py"), "--apply-folder", str(oral)],
                               cwd=REPO, env=os.environ.copy(), capture_output=True, text=True, encoding="utf-8")
            if w.returncode != 0:
                print(w.stdout[-2000:], w.stderr[-3000:])
                sys.exit("w208 step failed: nothing written")
            print(w.stdout.strip().splitlines()[-1])
        # no break before a denied "because" clause (w238, gated verses): a ruled step, after the holds
        if shipped.get("SEAM_W238_DENIED") == "1" or "SEAM_W238_DENIED" in _retired:
            w = subprocess.run([sys.executable, str(REPO / "5-machinery/scripts/w238.py"), "--apply-folder", str(oral)],
                               cwd=REPO, env=os.environ.copy(), capture_output=True, text=True, encoding="utf-8")
            if w.returncode != 0:
                print(w.stdout[-2000:], w.stderr[-3000:])
                sys.exit("w238 step failed: nothing written")
            print(w.stdout.strip().splitlines()[-1])
        # a short line that says nothing of its own joins the line it hangs on (a79): a ruled step, after the holds
        if shipped.get("SEAM_A79_SHORT_TAILS") == "1" or "SEAM_A79_SHORT_TAILS" in _retired:
            w = subprocess.run([sys.executable, str(REPO / "5-machinery/scripts/a79.py"), "--apply-folder", str(oral)],
                               cwd=REPO, env=os.environ.copy(), capture_output=True, text=True, encoding="utf-8")
            if w.returncode != 0:
                print(w.stdout[-2000:], w.stderr[-3000:])
                sys.exit("a79 step failed: nothing written")
            print(w.stdout.strip().splitlines()[-1])
        # set expressions stay whole (w230 / w231; Stan 2026-12-10): last, so no earlier step's break survives inside one
        if shipped.get("SEAM_W231_SET_EXPRESSIONS") == "1" or "SEAM_W231_SET_EXPRESSIONS" in _retired:
            w = subprocess.run([sys.executable, str(REPO / "5-machinery/scripts/set_expressions.py"), "--apply-folder", str(oral)],
                               cwd=REPO, env=os.environ.copy(), capture_output=True, text=True, encoding="utf-8")
            if w.returncode != 0:
                print(w.stdout[-2000:], w.stderr[-3000:])
                sys.exit("set-expression step failed: nothing written")
            print(w.stdout.strip().splitlines()[-1])
        # two verbs under one "not" stay joined (w240 (a), Stan 2026-12-10)
        if shipped.get("SEAM_W240_ONE_NOT") == "1" or "SEAM_W240_ONE_NOT" in _retired:
            w = subprocess.run([sys.executable, str(REPO / "5-machinery/scripts/w240_reach.py"), "--apply-folder", str(oral)],
                               cwd=REPO, env=os.environ.copy(), capture_output=True, text=True, encoding="utf-8")
            if w.returncode != 0:
                print(w.stdout[-2000:], w.stderr[-3000:])
                sys.exit("w240 step failed: nothing written")
            print(w.stdout.strip().splitlines()[-1])
        bad, lines_old, lines_new = 0, 0, 0
        for f in sorted(ASSEMBLED.glob("*-v5.txt")):
            A, B = blocks(f.read_text(encoding="utf-8")), blocks((oral / f.name).read_text(encoding="utf-8"))
            if [x[0] for x in A] != [x[0] for x in B]:
                print(f.name, "verse headers or order differ"); bad += 1; continue
            for x, y in zip(A, B):
                if _words(x[1]) != _words(y[1]):   # exact tokens; a break at a "--" dash (SEAM_DASH_SPLIT) is no word change
                    print(f.name, x[0], "words differ"); bad += 1
            lines_old += sum(len(x[1]) for x in A); lines_new += sum(len(x[1]) for x in B)
        if bad:
            sys.exit(f"{bad} parity failures: nothing written")
        print(f"parity: words identical in all books; lines {lines_old:,} assembled -> {lines_new:,} published")
        if release:
            Path(release).mkdir(parents=True, exist_ok=True)
            for f in sorted(oral.glob("*-v5.txt")):
                shutil.copyfile(f, Path(release) / f.name)
        if _STORING is not None:
            assert dry, "--store-holds is a dry run: add --dry-run"
            HELD_LINES.write_text(json.dumps({"about": "Lines of every verse a publish holds back, with the reason: the "
                                             "build reads these, not the edition it writes (publish_edition._restore)",
                                             "verses": dict(sorted(_STORING.items()))}, ensure_ascii=False, indent=1) + "\n",
                                  encoding="utf-8")
            print(f"stored held lines: {len(_STORING)} verses")
        # --keep <out> (dry run only): the built edition, holds and ruled steps applied, for comparison with the live one
        if "--keep" in sys.argv:
            assert dry, "--keep is for a dry run: add --dry-run"
            keep = Path(sys.argv[sys.argv.index("--keep") + 1])
            keep.mkdir(parents=True, exist_ok=True)
            for f in sorted(oral.glob("*-v5.txt")):
                shutil.copyfile(f, keep / f.name)
        _ruled(oral, stop=not dry)
        if dry:
            print("dry run: v5-published not written"); return
        for f in sorted(oral.glob("*-v5.txt")):
            shutil.copyfile(f, PUBLISHED / f.name)
        print(f"wrote {PUBLISHED}")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
