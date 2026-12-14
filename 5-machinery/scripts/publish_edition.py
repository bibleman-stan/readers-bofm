"""Publish the edition: lay out the generator's assembled lines (data/text-files/v4-assembled/) with the
w37 seam simulation (seam_sim.py, read-aloud band), apply the pins, holds and ruled steps, and write the result to
data/text-files/v5-pregold/ (what the engine, the gates, the calibrations and the validators read). Then lay Stan's
frozen gold lines over it (gold_layer.py, last; data/gold/gold.json) and write the reader's edition to
data/text-files/v5-published/, which build_book.py reads (publication (b), gold study). Both are written together or
neither is. Shipped by Stan 2026-12-03 ("ship the preview version; it's an improvement").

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
sys.path.insert(0, str(REPO / "5-machinery/scripts"))
# the pins, holds and word check live in publish_steps.py (publication (b), T2/T3 (b)); nothing else imports this file
import publish_steps
from publish_steps import (PINS, _norm, _words, apply_pins, DRIFT_HELD, _dash_held, _verse_span, HELD_LINES, BOOK_KEYS,
                           hold_drift)
from edition_paths import PREGOLD
# w111 (b)'s pilot freeze (3408961) is RETIRED: w113 (Stan 2026-12-05, atu-nlp-wiki 771bd1f) lifted it - the pilot
# readings are calibration weights, and rule changes at those places go through the normal lenses. Its list reader
# and in-script calibration went with it.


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
    src = (PREGOLD / "09-alma-2020-sb-v5.txt").read_text(encoding="utf-8").splitlines()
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


def _v5_dirty(head_text, folder=None):
    """The v5 book files whose working text differs from HEAD's (head_text(name) -> HEAD's text, or None if untracked).
    `folder`: the edition to check (default the reader's; main checks the pre-gold edition too)."""
    out = []
    for f in sorted(Path(folder or PUBLISHED).glob("*-v5.txt")):
        h = head_text(f.name)
        if h is None or h.replace("\r\n", "\n") != f.read_text(encoding="utf-8").replace("\r\n", "\n"):
            out.append(f.name)
    return out


def _git_head_text(name, sub="v5-published"):
    r = subprocess.run(["git", "show", f"HEAD:data/text-files/{sub}/{name}"], cwd=REPO, capture_output=True)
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
    if "--pins-only" in sys.argv:          # retired (publication (b)): it wrote v5 in place, outside the pipeline
        sys.exit("--pins-only is retired: it wrote v5-published in place, outside the pre-gold / gold pipeline. Run "
                 "publish_edition.py (a full publish applies the pins).")
    # the edition is laid out with exactly the shipped switches (edition-flags.json): an environment that overrides one,
    # or sets an unshipped SEAM_ switch, would publish an edition no file records - refused
    sys.path.insert(0, str(REPO / "5-machinery/scripts"))
    import edition_flags
    shipped = edition_flags.load()
    # holds restore from the working-tree v5: a v5 an earlier publish already wrote makes every hold hollow - refused
    # (atu-method 2026-12-04, after increment 29's 2 Ne 27:15 hold did nothing). Restore with git checkout first
    _calibrate_clean_v5()
    if not dry:
        for sub, folder in (("v5-published", PUBLISHED), ("v5-pregold", PREGOLD)):
            dirty = _v5_dirty(lambda n, s=sub: _git_head_text(n, s), folder)
            if dirty:
                sys.exit(f"publish refused: {sub} differs from HEAD in {len(dirty)} file(s) ({', '.join(dirty[:3])}); "
                         f"run git checkout -- data/text-files/{sub}/ first")
        # gold.json is the gold layer's only input: a working copy that differs from HEAD would publish lines no commit
        # records (r3 M3, the dirty guard)
        g_ = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", "data/gold/gold.json"], cwd=REPO)
        if g_.returncode != 0:
            sys.exit("publish refused: data/gold/gold.json differs from HEAD - commit the import first")
    if os.environ.get("BOFM_ASSEMBLED_DIR"):
        sys.exit("publish refused: BOFM_ASSEMBLED_DIR is set (a scratch generator output is never published)")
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
        _STORING = publish_steps._STORING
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
        # the gold layer, last (publication (b)): Stan's frozen lines over the pre-gold edition, for the reader only
        import gold_layer
        gold_dir = Path(td) / "gold"
        rep = gold_layer.build(oral, gold_dir)
        print(gold_layer.summary(rep))
        fl = gold_layer.enforce_flags(gold_dir, gold_layer.latest(gold_layer.load()))
        print("gold edition, ruled-case rows (enforce) on gold verses - report only (w314 (2) flags; "
              f"gold_publish writes the private file): {sum(len(v) for v in fl.values())}")
        if "--keep" in sys.argv:
            kg = Path(sys.argv[sys.argv.index("--keep") + 1]) / "published"
            kg.mkdir(parents=True, exist_ok=True)
            for f in sorted(gold_dir.glob("*-v5.txt")):
                shutil.copyfile(f, kg / f.name)
        if dry:
            print("dry run: v5-pregold and v5-published not written"); return
        # L1: both editions staged beside their folders, then swapped in; on a failure before the swap neither changes
        staged = []
        for src, dst in ((oral, PREGOLD), (gold_dir, PUBLISHED)):
            st = dst.parent / (dst.name + ".staging")
            shutil.rmtree(st, ignore_errors=True)
            st.mkdir()
            for f in sorted(src.glob("*-v5.txt")):
                shutil.copyfile(f, st / f.name)
            assert sorted(x.name for x in st.glob("*-v5.txt")) == sorted(x.name for x in oral.glob("*-v5.txt")), \
                f"staging {dst.name}: the book files"
            staged.append((st, dst))
        for st, dst in staged:
            for f in sorted(st.glob("*-v5.txt")):
                os.replace(f, dst / f.name)
            st.rmdir()
        print(f"wrote {PREGOLD} and {PUBLISHED}")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
