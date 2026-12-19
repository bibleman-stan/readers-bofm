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


def _parse_switches(env):
    """the BOFM_R_* parse-repair switches `env` sets on (parse_repair reads any value but '' and '0' as on)"""
    return sorted(k for k, v in env.items() if k.startswith("BOFM_R_") and v not in ("", "0"))


def _seam_strays(env, shipped):
    """the SEAM_ switches `env` sets that edition-flags.json does not ship - SEAM_FORCE_CLOSE and SEAM_RETRY_OLD among them"""
    return sorted(k for k in env if k.startswith("SEAM_") and k not in shipped)


def _calibrate_seam_stray_guard(shipped):
    """m23 (atu-method 2026-12-15): must refuse SEAM_FORCE_CLOSE=1 and SEAM_RETRY_OLD=1 (layout switches read by seam_sim,
    shipped by no file); must pass a shipped flag set as shipped, and names outside SEAM_"""
    for k in ("SEAM_FORCE_CLOSE", "SEAM_RETRY_OLD"):
        assert k not in shipped and _seam_strays({k: "1"}, shipped) == [k], f"calibration: {k}=1 must be refused"
    on_ = sorted(shipped)[0]
    assert _seam_strays({on_: shipped[on_], "PATH": "x", "PYTHONHASHSEED": "0"}, shipped) == [], \
        "calibration: a shipped flag and names outside SEAM_ must pass"


def _calibrate_parse_switch_guard():
    """m23: must refuse BOFM_R_FTHAT=1; must pass with no BOFM_R_* set, with one set to '0' or '', and with other BOFM_ vars"""
    assert _parse_switches({"BOFM_R_FTHAT": "1"}) == ["BOFM_R_FTHAT"], "calibration: BOFM_R_FTHAT=1 must be refused"
    assert _parse_switches({}) == [], "calibration: no BOFM_R_* set must pass"
    assert _parse_switches({"BOFM_R_FTHAT": "0", "BOFM_R_ASIDE": "", "BOFM_AUDITED": "0", "BOFM_ALLOW_REPARSE": "1"}) == [], \
        "calibration: a switch set off, and the non-repair BOFM_ variables, must pass"


def _ruled(folder, stop=True):
    """every ruled verse case shows, or the publish fails (ruled_cases.py)"""
    import ruled_cases
    bad, pending = ruled_cases.check(folder)
    print(f"ruled cases: {len(bad)} failing, {len(pending)} pending")
    for x in bad:
        print("  FAIL", x)
    if bad and stop:
        sys.exit("publish refused: a ruled verse case is not shown")



_CHAIN = [None]   # the build's provenance.Chain over the oral folder (step-provenance v5.1 C1), set in main()


def _chained(label, fn, *args):
    """run the oral folder's writer fn(*args) inside the step chain (provenance.Chain.step); a broken link or an al() offset
    collision stops the build with nothing written"""
    import provenance
    if _CHAIN[0] is None:
        return fn(*args)
    try:
        return _CHAIN[0].step(label, fn, *args)
    except (provenance.ChainBroken, provenance.OffsetCollision) as e:
        sys.exit(f"step provenance (design v5.1 C1 / C3): {e} - nothing written")


def _run_step(oral, script, label, extra=()):
    """one ruled publish step: the script rewrites the oral folder in place (--apply-folder); a failure stops the build with
    nothing written. script: its repo-relative path, written out in full where it is named (anchor_replay.publish_chain finds the chain by that text). The one place every subprocess step runs, so the chain's before / after
    snapshots are taken here (step-provenance v5.1 C1, _chained). C4 (group 3): the step is given --protected-out <a file
    this call names>; the verses its protections made it skip come back there, by source, into this link's record. A step
    that does not create the file stops the build; one that writes nothing skipped nothing"""
    def run():
        with tempfile.TemporaryDirectory() as td_:
            po_ = Path(td_) / "protected.jsonl"
            w = subprocess.run([sys.executable, str(REPO / script), "--apply-folder", str(oral), *extra, "--protected-out", str(po_)],
                               cwd=REPO, env=os.environ.copy(), capture_output=True, text=True, encoding="utf-8")
            if w.returncode != 0:
                print(w.stdout[-2000:], w.stderr[-3000:])
                sys.exit(f"{label} step failed: nothing written")
            if not po_.exists():
                sys.exit(f"step provenance (C4): the {label} step did not take --protected-out, so its skips would go "
                         f"unrecorded - nothing written")
            try:
                got_ = publish_steps.read_protected_out(po_)
            except ValueError as e:
                sys.exit(f"step provenance (C4): the {label} step: {e} - nothing written")
        for src_, keys_ in got_.items():
            publish_steps._protect(src_, keys_)
        print(w.stdout.strip().splitlines()[-1])
    _chained(label, run)


def _plant_uncovered_write(oral):
    """design v5.1 C1's fixture (dry runs only, --plant-uncovered-write): join the first two lines of the first verse with
    more than one line, outside any writer - the next link of the step chain must be red. It plants in the last book file
    (Moroni), away from the gold-study chapters"""
    for f in sorted(Path(oral).glob("*-v5.txt"), reverse=True):
        L = f.read_text(encoding="utf-8").splitlines()
        for k in range(len(L) - 2):
            if re.fullmatch(r"\d+:\d+", L[k].strip()) and L[k + 1].strip() and L[k + 2].strip() \
                    and not re.fullmatch(r"\d+:\d+", L[k + 2].strip()):
                L[k + 1:k + 3] = [L[k + 1].rstrip() + " " + L[k + 2].strip()]
                f.write_text("\n".join(L) + "\n", encoding="utf-8")
                print(f"planted: an uncovered write in {f.name} {L[k].strip()} (C1 fixture)")
                return
    raise AssertionError("C1 fixture: no verse with two lines to join")


V5_RECHECK_PASS = "v5 recheck: every calibration passed against "


def v5_recheck(oral, record):
    """CALIBRATION_V5_STALE_IN_DRY_RUN, the structural fix (atu-method ruled; Open-Work 2026-12-17): seam_sim's calibrations
    that compare with v5 run again against the v5 this build is about to write (its oral folder) and that folder's own oral
    step-provenance record (seam_sim.py --v5-recheck / --v5-record: _v5_dir(), _v5_record()). Before this, the comparison
    read the committed (pre-ship) v5, so a ship that moved a compared verse passed its own dry run and blocked every later
    publish (FJ_FREEZE's Alma 33:21). Returns (passed, the subprocess result); passed needs exit 0 AND the pass line"""
    with tempfile.TemporaryDirectory() as td_:
        r = subprocess.run([sys.executable, str(REPO / "5-machinery/scripts/seam_sim.py"), td_, "--v5-recheck", str(oral),
                            "--v5-record", str(record)], cwd=REPO, env=os.environ.copy(), capture_output=True, text=True,
                           encoding="utf-8")
    return r.returncode == 0 and V5_RECHECK_PASS in (r.stdout or ""), r


def _step(oral, shipped, retired, flag, script, label):
    """a ruled step gated on its switch: shipped in edition-flags, or retired (a retired switch is shipped for good)"""
    if shipped.get(flag) == "1" or flag in retired:
        _run_step(oral, script, label)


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
        # step-provenance v5.1 C2: v4-assembled is the engine's input, and the record's header names it by the build
        # commit and its hash - a tree where it is modified, added to or untracked builds from a file no commit records
        import provenance
        v4_ = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all", "--", provenance.V4_ASSEMBLED],
                             cwd=REPO, capture_output=True, text=True, check=True)
        bad_ = provenance.v4_dirty(v4_.stdout)
        if bad_:
            sys.exit(f"publish refused: {provenance.V4_ASSEMBLED} differs from HEAD in {len(bad_)} path(s) "
                     f"({', '.join(bad_[:3])}) - commit or restore it first (step provenance v5.1 C2)")
    if os.environ.get("BOFM_ASSEMBLED_DIR"):
        sys.exit("publish refused: BOFM_ASSEMBLED_DIR is set (a scratch generator output is never published)")
    _calibrate_seam_stray_guard(shipped)
    stray = _seam_strays(os.environ, shipped)
    if edition_flags.overrides() or stray:
        sys.exit(f"publish refused: the environment overrides shipped flags {edition_flags.overrides()} or sets unshipped "
                 f"ones {stray} - ship a switch by adding it to edition-flags.json")
    # the same refusal for the parse-repair switches (BOFM_R_*, read by parse_repair at load): a parse repair ships as a code
    # default (m147 (4)), never as a flag, so one set in the environment is unshipped - a real publish with it would lay out
    # lines no commit records. Dry runs keep it (that is how a repair's reach is measured) and say so (atu-method 2026-12-15)
    _calibrate_parse_switch_guard()
    on_ = _parse_switches(os.environ)
    if on_ and not dry:
        sys.exit(f"publish refused: the environment sets parse-repair switches {on_} - a parse repair ships as a code "
                 "default in parse_repair.repair(); unset them")
    if on_:
        print(f"parse-repair switches set (dry run only): {', '.join(on_)}")
    # every other switch the publish chain reads, whatever its prefix (env_guard, atu-method 2026-12-15): the names are found in
    # the chain's source on every build, so a switch written tomorrow is refused the day it is written. A real publish with one
    # set would lay out lines no file records; dry runs keep them (that is how they measure) and say so. A read by a variable
    # the scan cannot name stops every build until env_guard.DYNAMIC says what it reads
    import env_guard
    mods_, names_, unres_ = env_guard._calibrate()
    if unres_:
        sys.exit(f"publish refused: {len(unres_)} environment read(s) by a variable the env guard cannot name "
                 f"({'; '.join(f'{f}: {c}' for f, c in unres_[:2])}) - add each to env_guard.DYNAMIC with what it reads")
    bad_ = env_guard.refused(os.environ, names_)
    if bad_ and not dry:
        sys.exit(f"publish refused: the environment sets {bad_}, read by the publish chain "
                 f"({', '.join(names_[k][0] for k in bad_)}) and shipped by no file - unset them")
    if bad_:
        print(f"environment switches set (dry run only): {', '.join(bad_)}")
    print(f"env guard: {len(mods_)} modules scanned, {len(names_)} names read, none set outside the shipped flags"
          if not bad_ else f"env guard: {len(mods_)} modules scanned, {len(names_)} names read")
    # the protections scan (step provenance A5 / C4): every verse-keyed list in the chain's modules, read at run time in a
    # process of its own (seam_sim runs as __main__, so importing the chain inside it would load a second seam_sim), against
    # the committed table protections.json (asserted by hash). A list with no row, a row the scan no longer finds, or a
    # class outside the five stops every build, dry runs included
    with tempfile.TemporaryDirectory() as ptd_:
        inv_p_ = Path(ptd_) / "protections-inventory.json"
        ps_ = subprocess.run([sys.executable, "-B", str(REPO / "5-machinery/scripts/protections_scan.py"), "--inventory", str(inv_p_)],
                             cwd=REPO, env=os.environ.copy(), capture_output=True, text=True, encoding="utf-8")
        if ps_.returncode != 0:
            print(ps_.stdout[-2000:], ps_.stderr[-3000:])
            sys.exit("protections scan failed (calibration or import): nothing written")
        import protections_scan
        pinv_, ptab_ = json.loads(inv_p_.read_text(encoding="utf-8")), protections_scan.load_table()
        # part two: every protection-file read by function, and none the scan cannot resolve to a literal
        pbad_ = protections_scan.check(pinv_["lists"], ptab_) + protections_scan.check_reads(pinv_["reads"], pinv_["unresolved"], ptab_) + \
            protections_scan.check_writers(pinv_["writers"])
        if pbad_:
            sys.exit("step provenance (A5 / C4, the protections scan): " + "; ".join(pbad_) + " - nothing written")
        print(f"protections scan: every verse-keyed list classified ({protections_scan.tally(ptab_)}); "
              f"{len(pinv_['reads'])} protection-file reads classified, none unresolved; every protection list tested "
              f"only through its writer, and every step's apply path through skip_protected")
    print("edition flags:", ", ".join(f"{k}={v}" for k, v in sorted(shipped.items())) or "none")
    # m185 (1): the anchor registry is replayed on every build, dry runs included; a red entry (a rule colliding with an
    # older one, or a known collision a change has moved) stops the build before anything is laid out
    a = subprocess.run([sys.executable, str(REPO / "5-machinery/scripts/anchor_replay.py")],
                       cwd=REPO, env=os.environ.copy(), capture_output=True, text=True, encoding="utf-8")
    if a.returncode != 0:
        print(a.stdout[-3000:], a.stderr[-3000:])
        sys.exit("anchor registry red (m185): nothing written - fix the rule, or rewrite the entry in the fixing commit")
    print(a.stdout.strip().splitlines()[-1])
    with tempfile.TemporaryDirectory() as td, tempfile.TemporaryDirectory() as raw_td:
        # TF 1.1's engine table (Open-Work 2026-12-15, route (3)): tf_labels.py needs the raw run as seam_sim left it, so
        # the veto list (A1_VETO_OUT: a diagnostic file, no line changes) and a copy of the raw run are kept before any
        # post-step rewrites the oral folder; the table is rebuilt after the swap, from the new v5-pregold
        raw_run = Path(raw_td) / "run"
        env_ = os.environ.copy()
        env_["A1_VETO_OUT"] = str(Path(raw_td) / "run-a1veto.tsv")
        r = subprocess.run([sys.executable, str(REPO / "5-machinery/scripts/seam_sim.py"), td],
                           cwd=REPO, env=env_, capture_output=True, text=True, encoding="utf-8")
        if r.returncode != 0:
            print(r.stdout[-2000:], r.stderr[-3000:])
            sys.exit("seam_sim failed (calibration or error): nothing written")
        shutil.copytree(Path(td) / "oral", raw_run / "oral")
        for n_ in ("changed-oral.json", "review-held.txt"):
            if (Path(td) / n_).exists():
                shutil.copyfile(Path(td) / n_, raw_run / n_)
        (Path(raw_td) / "run.log").write_text(r.stdout + r.stderr, encoding="utf-8")
        # a84 (Stan 2026-12-14 "a84 - yes"; atu-method: "a stale copy is worse than none"): SEAM_DENIED_LIST's review list
        # names verses, so it goes to the private folder on every real publish, named for the commit the build was made from
        dl = Path(td) / "denied-list.txt"
        if not dry and dl.exists():
            priv = Path.home() / "Dropbox/bom-reader-private/reviews/denied-list"
            if priv.parent.exists():
                head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, capture_output=True,
                                      text=True).stdout.strip() or "unknown"
                priv.mkdir(exist_ok=True)
                shutil.copyfile(dl, priv / f"denied-list-{head}.txt")
                print(f"denied list: copied to the private folder (denied-list-{head}.txt)")
            else:
                print("denied list: no private folder on this machine - not copied")
        oral = Path(td) / "oral"
        # step-provenance v5.1 C1: every writer of the oral folder from here on runs inside one chain; its first
        # before-snapshot is the folder as seam_sim wrote it (the A7 read-back point)
        import provenance
        try:
            _CHAIN[0] = provenance.Chain(oral)
            # the silent band has no writer after seam_sim: its chain only closes, so a write to it is caught too
            silent_chain = provenance.Chain(Path(td) / "silent")
        except provenance.OffsetCollision as e:
            sys.exit(f"step provenance (design v5.1 C3): {e} - nothing written")
        # A7 (design v4 A7, v5 A4 (b)): seam_sim's own record of its kept layout read back against the band files it
        # wrote - the last point they are unmodified - before the first writer. --plant-kept-mismatch (dry only) is the
        # in-build fixture: one kept set changed, which must stop the build
        seam_ = json.loads((Path(td) / "provenance-seam.json").read_text(encoding="utf-8"))
        if "--plant-kept-mismatch" in sys.argv:
            assert dry, "--plant-kept-mismatch is a dry run (the A7 fixture): add --dry-run"
            k_ = sorted(seam_["bands"]["oral"])[0]
            seam_["bands"]["oral"][k_] = seam_["bands"]["oral"][k_] + [10 ** 9]
        try:
            n_ = provenance.read_back(seam_, {"oral": _CHAIN[0].start_sets, "silent": silent_chain.start_sets})
        except provenance.ReadBackMismatch as e:
            sys.exit(f"step provenance (A7 read-back): {e} - nothing written")
        print(f"provenance A7: seam_sim's kept sets equal its band files ({n_:,} verse-bands, oral and silent)")
        # the carrier (v3 sec. 2 / 6, v4 A1 / A2 / A8, v5 A10, D1 / D2): every verse-band's record replays to its kept set,
        # every break the layout took resolves to a taken verdict, and the must-finds hold on this run
        try:
            cc_ = provenance.check_carrier(seam_)
            if shipped.get("SEAM_W320") == "1" and not cc_["w320_from_base"]:
                raise provenance.CarrierBroken("carrier: must-find from the run - a break w320_apply took from SEAM_W320's "
                                               "base layout, owned by the w320 pass (D1): none found")
        except provenance.CarrierBroken as e:
            sys.exit(f"step provenance (the seam_sim carrier): {e} - nothing written")
        print(f"provenance carrier: every verse-band replays; taken at depth 1+ over a parent {cc_['deep_taken']:,}, "
              f"oc-min seams {cc_['oc_min_seams']:,}, aside closes {cc_['aside_close']}, split drops {cc_['split_drops']}, "
              f"w320 from its base layout {cc_['w320_from_base']}; final breaks by owner: "
              + ", ".join(f"{k} {v:,}" for k, v in cc_["owners"].items()))
        print("provenance protections (C4): " + "; ".join(
            f"{kd} " + (", ".join(f"{n} {c:,}" for n, c in v.items()) or "none") for kd, v in cc_["protected"].items()))
        # the settle's selects (A6 / C6 / C9): each row's offset, cap, test and where its stamp came from; C6's must-find from
        # the run; C9's unit counted and hashed - reported, the gate on them set once the lenses have the counts (v5 A6)
        try:
            cs_ = provenance.check_settle(seam_)
        except provenance.SettleBroken as e:
            sys.exit(f"step provenance (the settle, A6): {e} - nothing written")
        print(f"provenance settle (A6 / C9): {cs_['verses']} verses, {cs_['selects']} verse-band selects, {cs_['rows']} "
              f"offset rows, hash {cs_['hash']}; rows by source: "
              + ", ".join(f"{k} {v}" for k, v in cs_["from_kept"].items())
              + "; stamps read: " + ", ".join(f"{k} {v:,}" for k, v in cs_["stamps"].items()))
        # C9's gate (atu-method 2026-12-15): a real publish whose settle unit moved stops - the commit that moves it re-measures
        # the unit, takes it to atu-method's lenses and updates provenance.SETTLE_UNIT. A dry run reports it (reach runs move it)
        mv_ = provenance.settle_moved(cs_)
        if mv_ and not dry:
            sys.exit(f"step provenance (C9's gate): the settle unit moved ({'; '.join(mv_)}) - re-measure it, take it to "
                     "atu-method's lenses, and update provenance.SETTLE_UNIT in the commit that moves it. Nothing written")
        print(f"provenance settle (C9's gate): {'moved (dry run only): ' + '; '.join(mv_) if mv_ else 'the unit holds'}")
        print("pinned:", ", ".join(_chained("apply_pins", apply_pins, oral)) or "none")
        # --release-holds <out> (dry run only): leave the switch-gate and UD-fold holds off and keep the result for comparison
        release = sys.argv[sys.argv.index("--release-holds") + 1] if "--release-holds" in sys.argv else None
        assert dry or not release, "--release-holds is a dry run: add --dry-run"
        # --no-holds (dry run only): every hold list off, to measure what the current rules produce on their own
        if "--no-holds" in sys.argv:
            assert dry, "--no-holds is a dry run: add --dry-run"
            print("holds: all off (measurement)")
        else:
            print("drift held at v5:", ", ".join(_chained("hold_drift", hold_drift, oral, bool(release))) or "none")
        if "--plant-uncovered-write" in sys.argv:
            assert dry, "--plant-uncovered-write is a dry run (the C1 fixture): add --dry-run"
            _plant_uncovered_write(oral)
        # a ruled step applies after the holds (w250): a hold keeps back unreviewed engine drift, never a ruled change
        # [m187 TC1: FW-COMPLETE(settings)]
        _retired = set(json.loads((REPO / "5-machinery/scripts/edition-flags.json").read_text(encoding="utf-8")).get("retired", []))
        _step(oral, shipped, _retired, "SEAM_W214_AICTP_LONG_OPENINGS", "5-machinery/scripts/w214.py", "w214")
        # m151 (2): after the holds, so a held verse's closing Amen joins too. A retired switch is shipped for good (its
        # seam_sim global is a constant), so the attach keeps running once the flag leaves "flags" for "retired"
        if shipped.get("SEAM_W174_AMEN_JOIN") == "1" or "SEAM_W174_AMEN_JOIN" in _retired:
            print("w174 closing Amen attached:", len(_chained("attach_amen", attach_amen, oral)), "verses")
        # w218 runs after the holds (a held verse takes the new breaks too) and skips pinned verses itself
        w218 = [c for c, f in (("pairs", "SEAM_W218_PAIRS"), ("series", "SEAM_W218_SERIES"), ("singles", "SEAM_W218_SINGLES"))
                if shipped.get(f) == "1" or f in _retired]
        if w218:
            _run_step(oral, "5-machinery/scripts/w218.py", "w218", ["--classes", ",".join(w218)])
        # lists two items to a line (Stan 2026-12-10): after w218; skips pinned and review-rejected verses itself
        _step(oral, shipped, _retired, "SEAM_SERIES_IN_TWOS", "5-machinery/scripts/series_groups.py", "series-in-twos")
        # members that repeat their opening word, one to a line (w222 (a), Stan 2026-12-10): after the lists in twos
        _step(oral, shipped, _retired, "SEAM_W222_OPENERS", "5-machinery/scripts/w222_reach.py", "repeated-opener")
        # an adverbial clause between a subject and its verb takes its own line (w225): a ruled step, after the holds
        _step(oral, shipped, _retired, "SEAM_W225_ADVERBIAL", "5-machinery/scripts/w225.py", "w225")
        # the "according to" step on Stan's w296 ruling (w212b: length alone, a cut at about 20 syllables; replaces w212): a ruled step, after the holds
        _step(oral, shipped, _retired, "SEAM_W212_ACCORDING_TO", "5-machinery/scripts/w212b.py", "w212b")
        # further time settings and absolute clauses in a dated opening, each on its own line (w215): after the holds  [m187 TC1: FW-W215]
        # [m187 TC1: FW-W215]
        _step(oral, shipped, _retired, "SEAM_W215_STACKED", "5-machinery/scripts/w215.py", "w215")
        # a break after a long opening "when / after / if" clause (w211): a ruled step, after the holds
        # [m187 TC1: FW-COMPLETE(settings)]
        _step(oral, shipped, _retired, "SEAM_W211_OPENING", "5-machinery/scripts/w211.py", "w211")
        # a break before a finite trailing purpose clause (w205 / w237): a ruled step, after the holds
        _step(oral, shipped, _retired, "SEAM_W205_PURPOSE", "5-machinery/scripts/w205.py", "w205")
        # a describing aside between subject and verb takes its line (w208): a ruled step, after the holds
        _step(oral, shipped, _retired, "SEAM_W208_ASIDE", "5-machinery/scripts/w208.py", "w208")
        # no break before a denied "because" clause (w238, gated verses): a ruled step, after the holds
        _step(oral, shipped, _retired, "SEAM_W238_DENIED", "5-machinery/scripts/w238.py", "w238")
        # a short line that says nothing of its own joins the line it hangs on (a79): a ruled step, after the holds
        _step(oral, shipped, _retired, "SEAM_A79_SHORT_TAILS", "5-machinery/scripts/a79.py", "a79")
        # set expressions stay whole (w230 / w231; Stan 2026-12-10): last, so no earlier step's break survives inside one
        _step(oral, shipped, _retired, "SEAM_W231_SET_EXPRESSIONS", "5-machinery/scripts/set_expressions.py", "set-expression")
        # two verbs under one "not" stay joined (w240 (a), Stan 2026-12-10)
        _step(oral, shipped, _retired, "SEAM_W240_ONE_NOT", "5-machinery/scripts/w240_reach.py", "w240")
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
            # SEAM_W319's rows as seam_sim wrote them (a98's reach reads the joined-line words there), when the switch ran;
            # SEAM_W341's weight log and site list (its reach report counts the seams the weight fired on there)
            # (SEAM_W121's a95 joined-line tests, w121-a95.txt, when the switch ran);
            # SEAM_FJ_NONVERBAL_PRED's knock-on and past-the-figure rows (its reach report lists them, ledger 80a60b6)
            for n_ in ("w319.txt", "w329.txt", "w341-log.txt", "w121-a95.txt", "w121-kept.txt", "w299.txt",
                       "fj-nonverbal-pred-knock.txt", "fj-nonverbal-pred-past.txt"):
                if (Path(td) / n_).exists():
                    shutil.copyfile(Path(td) / n_, keep / n_)
        _ruled(oral, stop=not dry)
        # the gold layer, last (publication (b)): Stan's frozen lines over the pre-gold edition, for the reader only
        import gold_layer
        gold_dir = Path(td) / "gold"
        rep = gold_layer.build(oral, gold_dir)
        print(gold_layer.summary(rep))
        fl = gold_layer.enforce_flags(gold_dir, gold_layer.latest(gold_layer.load()))
        print("gold edition, ruled-case rows (enforce) on gold verses - report only (w314 (2) flags; "
              f"gold_publish writes the private file): {sum(len(v) for v in fl.values())}")
        # step-provenance v5.1 C1 / C10: the oral folder after the gold layer (which reads it) equals the last writer's
        # after-snapshot - a write after the last writer, or by the gold layer, breaks the chain
        try:
            _CHAIN[0].close("gold_layer / close")
            silent_chain.close("gold_layer / close")
        except (provenance.ChainBroken, provenance.OffsetCollision) as e:
            sys.exit(f"step provenance (design v5.1 C1 / C10): {e} - nothing written")
        print(_CHAIN[0].summary())
        # the record's header (v5 A4 (b), v5.1 C2): build commit, v4-assembled's hash, the dry flag, the files the chain read
        hd_ = provenance.header(REPO, dry, _CHAIN[0], gold=gold_layer.GOLD_JSON)
        print(f"provenance header: build {hd_['build_commit'][:12]}, v4-assembled {hd_['v4_assembled_sha256'][:12]}, "
              f"dry {hd_['dry']}, {len(hd_['read'])} files read")
        # the record, one file per band (design v3 sec. 7): written in td, kept on a dry run with --keep, staged on a real one
        # a pending retest draw's layouts stay off the public record (w304 (2)(a), atu-method 2026-12-14): the same draws
        # gold_layer.build keeps at the site's line, read from gold.json's held reasons only; the log gives the count
        draws_ = set()
        for e_ in gold_layer.latest(gold_layer.load()).values():
            for ref_, why_ in (e_.get("held") or {}).items():
                if gold_layer.pending_draw(why_):
                    f_, cv_ = gold_layer.book_file(oral, ref_)
                    draws_.add(f"{f_.name} {cv_}")
        draws_ = frozenset(draws_)
        rec_dir = Path(td) / "provenance"
        # the seam_sim section (D3): the carrier with every bar tag mapped to its public ID through the committed tag table
        # (C8); a tag with no row, or an unknown untagged reason, stops the build
        import provenance_tags
        rows_ = provenance_tags.load()
        try:
            seams_ = {b_: provenance.public_seam(seam_["carrier"][b_], rows_, provenance_tags.known_untagged())
                      for b_ in ("oral", "silent")}
        except provenance.UnmappedTag as e:
            sys.exit(f"step provenance (C8): {e} - nothing written")
        # C4 (5): gold_layer is the published edition's writer - its gold verse keys only, no break sets
        gold_keys_ = set()
        for r_ in rep["applied"]:
            f_, cv_ = gold_layer.book_file(oral, r_)
            gold_keys_.add(f"{f_.name} {cv_}")
        recs_ = [_CHAIN[0].record(hd_, "oral", draws_, seams_["oral"], seam_["settle"]["oral"],
                                  gold=("gold.json", gold_keys_)),
                 silent_chain.record(hd_, "silent", draws_, seams_["silent"], seam_["settle"]["silent"])]
        print(f"provenance record: {len(draws_)} pending retest draws withheld; verses dropped: "
              + ", ".join(f"{r['band']} {r['withheld']}" for r in recs_))
        rec_paths = provenance.write_records(recs_, rec_dir, draws_, {r_["id"] for r_ in rows_.values() if r_.get("id")})
        print("provenance record: " + ", ".join(f"{p.name} {p.stat().st_size:,} bytes" for p in rec_paths))
        if "--keep" in sys.argv:
            kp = Path(sys.argv[sys.argv.index("--keep") + 1]) / "provenance"
            kp.mkdir(parents=True, exist_ok=True)
            for p in rec_paths:
                shutil.copyfile(p, kp / p.name)
        if "--keep" in sys.argv:
            kg = Path(sys.argv[sys.argv.index("--keep") + 1]) / "published"
            kg.mkdir(parents=True, exist_ok=True)
            for f in sorted(gold_dir.glob("*-v5.txt")):
                shutil.copyfile(f, kg / f.name)
        # CALIBRATION_V5_STALE_IN_DRY_RUN: every v5-reading calibration re-run against the v5 about to be written (the oral
        # folder, final since the chain closed) and its own oral record, before anything is written - dry runs too, after
        # --keep has kept its files, so the ship's own dry run is the one refused, not the next publish
        rec_oral_ = next(p for p in rec_paths if p.name == "step-provenance-oral.json")
        ok_, rr_ = v5_recheck(oral, rec_oral_)
        if not ok_:
            print((rr_.stdout or "")[-2000:], (rr_.stderr or "")[-3000:])
            sys.exit("publish refused (CALIBRATION_V5_STALE_IN_DRY_RUN): a seam_sim calibration that compares with v5 fails "
                     "against the v5 this build would write - re-derive that calibration's v5 site in the same commit. "
                     + ("Dry run: nothing written (--keep's files are kept)" if dry else "Nothing written"))
        print(rr_.stdout.strip().splitlines()[-1])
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
        # the provenance record goes in the same swap (v5 A4 L1): both band files present, headers the closed record's
        prov = REPO / provenance.RECORD_DIR
        prov.mkdir(parents=True, exist_ok=True)
        stp = prov.parent / (prov.name + ".staging")
        shutil.rmtree(stp, ignore_errors=True)
        stp.mkdir()
        for p in rec_paths:
            shutil.copyfile(p, stp / p.name)
        provenance.check_staged(stp, ("oral", "silent"), hd_)
        for st, dst in staged:
            for f in sorted(st.glob("*-v5.txt")):
                os.replace(f, dst / f.name)
            st.rmdir()
        for p in sorted(stp.glob("*.json")):
            os.replace(p, prov / p.name)
        stp.rmdir()
        print(f"wrote {PREGOLD}, {PUBLISHED} and {prov}")
        # TF 1.1's engine table, rebuilt from this run against the v5-pregold just written. It never blocks the edition:
        # on a failure the old table stays, reads as stale, and the next gold module carries no labels (its MANIFEST and
        # log say so)
        t_ = subprocess.run([sys.executable, str(REPO / "5-machinery/scripts/tf_labels.py"), str(raw_run)],
                            cwd=REPO, env=os.environ.copy(), capture_output=True, text=True, encoding="utf-8")
        if t_.returncode != 0:
            print(t_.stdout[-2000:], t_.stderr[-3000:])
            print("ENGINE LABEL TABLE NOT REBUILT: tf_labels.py's table is stale, so gold modules carry no line labels "
                  "until it is rebuilt - the edition itself was written")
        else:
            print(t_.stdout.strip().splitlines()[-1] + " (tf_labels.py's table rebuilt: commit it with the edition)")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
