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
_norm = lambda x: re.sub(r"[^a-z0-9]", "", x.lower())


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
        assert _norm(" ".join(old)) == _norm(" ".join(pin["lines"])), f"pin {key}: words differ from the verse - refused"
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
}
# "unto me / of thy seed, upon all the face of the earth" was a fragment (l.127): released with SEAM_REL_END (cleared in
# the oral band by atu-method's lenses, dd9fca4), which ships in edition-flags.json
if os.environ.get("SEAM_REL_END", "0") != "1" and \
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


# w111 (b), Stan 2026-12-04 (atu-nlp-wiki f194dad): a FREEZE - no rule change takes effect at the gold pilot's places until
# outside readers score them. The list is the wiki's, LOCAL and gitignored, read from disk by path; it is never copied into
# this repo (code, flags, reports, ship notes) - only counts are printed. Missing or unreadable: publish FAILS (a silent zero
# would ship frozen verses).
PILOT_PLACES = Path(r"C:\Users\bibleman\work\atu-nlp-wiki\admin\gold-pilot\pilot-places.tsv")


def _pilot_held():
    """The verse references of the pilot list (column "reference"), or SystemExit."""
    try:
        rows = PILOT_PLACES.read_text(encoding="utf-8").splitlines()
    except OSError as e:
        raise SystemExit(f"publish refused: the w111 pilot list cannot be read ({type(e).__name__}) - {PILOT_PLACES}")
    head = rows[0].split("\t") if rows else []
    if "reference" not in head:
        raise SystemExit(f"publish refused: the w111 pilot list has no 'reference' column - {PILOT_PLACES}")
    col = head.index("reference")
    refs = {r.split("\t")[col].strip() for r in rows[1:] if r.strip() and len(r.split("\t")) > col}
    bad = [r for r in refs if not re.fullmatch(r".+ \d+:\d+", r)]
    if not refs or bad:
        raise SystemExit(f"publish refused: the w111 pilot list is empty or has {len(bad)} unreadable references - {PILOT_PLACES}")
    return {r: "w111 (b) pilot freeze" for r in refs}


def _verse_span(lines, cv):
    a = lines.index(cv); b = a + 1
    while b < len(lines) and lines[b].strip() and not re.fullmatch(r"\d+:\d+", lines[b].strip()):
        b += 1
    return a + 1, b


def _restore(folder, key):
    """Put verse `key`'s current v5-published lines into the laid-out folder (words must be identical)."""
    book, cv = key.rsplit(" ", 1)
    name = next(f.name for f in PUBLISHED.glob("*-v5.txt") if _norm(re.sub(r"^\d+-|-2020.*$", "", f.stem)) == _norm(book))
    src = (PUBLISHED / name).read_text(encoding="utf-8").splitlines()
    i, j = _verse_span(src, cv)
    keep = src[i:j]
    f = Path(folder) / name
    L = f.read_text(encoding="utf-8").splitlines()
    a, b = _verse_span(L, cv)
    # letters and digits compared (as validate_text_integrity does): a break at a dash ("blessed-- / unto", SEAM_DASH_SPLIT)
    # changes the whitespace split, not the words
    assert _norm(" ".join(L[a:b])) == _norm(" ".join(keep)), f"drift hold {key}: words differ - refused"
    L[a:b] = keep
    f.write_text("\n".join(L) + "\n", encoding="utf-8")


def _calibrate_pilot(pilot, other_holds):
    """m23: on a scratch copy of v5, a synthetic edit to a listed verse is restored (must-find) and an edit to an unlisted,
    unheld verse passes (must-not). Messages name no verse (the list stays blind)."""
    import tempfile, shutil
    with tempfile.TemporaryDirectory() as tmp:
        for f in PUBLISHED.glob("*-v5.txt"):
            shutil.copy(f, Path(tmp) / f.name)
        def join_verse(key):
            book, cv = key.rsplit(" ", 1)
            name = next(f.name for f in PUBLISHED.glob("*-v5.txt") if _norm(re.sub(r"^\d+-|-2020.*$", "", f.stem)) == _norm(book))
            f = Path(tmp) / name
            L = f.read_text(encoding="utf-8").splitlines()
            a, b = _verse_span(L, cv)
            if b - a < 2:
                return None
            L[a:b] = [" ".join(x.strip() for x in L[a:b])]
            f.write_text("\n".join(L) + "\n", encoding="utf-8")
            return f, a
        hit = next(((k, r) for k in sorted(pilot) for r in [join_verse(k)] if r), None)
        assert hit, "calibration: no multi-line pilot verse to edit"
        free = None
        for f in sorted(PUBLISHED.glob("*-v5.txt")):
            book = re.sub(r"^\d+-|-2020.*$", "", f.stem)
            for ln in f.read_text(encoding="utf-8").splitlines():
                if re.fullmatch(r"\d+:\d+", ln.strip()):
                    k = f"{book} {ln.strip()}"
                    if not any(_norm(h.rsplit(' ', 1)[0]) == _norm(book) and h.rsplit(' ', 1)[1] == ln.strip()
                               for h in list(pilot) + list(other_holds)):
                        r = join_verse(k)
                        if r:
                            free = (k, r); break
            if free:
                break
        assert free, "calibration: no unheld multi-line verse to edit"
        for k in pilot:
            _restore(tmp, k)
        def span_of(key, folder):
            book, cv = key.rsplit(" ", 1)
            name = next(f.name for f in PUBLISHED.glob("*-v5.txt") if _norm(re.sub(r"^\d+-|-2020.*$", "", f.stem)) == _norm(book))
            L = (Path(folder) / name).read_text(encoding="utf-8").splitlines()
            i, j = _verse_span(L, cv)
            return L[i:j]
        assert span_of(hit[0], tmp) == span_of(hit[0], PUBLISHED), "calibration: the pilot freeze did not restore an edited listed verse"
        assert span_of(free[0], tmp) != span_of(free[0], PUBLISHED), "calibration: the pilot freeze restored an unlisted verse"


def hold_drift(folder):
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
    pilot = _pilot_held()
    _calibrate_pilot(pilot, holds)
    for key in holds:
        _restore(folder, key)
        done.append(key)
    for key in pilot:
        if key not in holds:
            _restore(folder, key)
    # counts only: the pilot list stays blind (w111 (b))
    done.append(f"[w111 pilot freeze: {len(pilot)} verses held, by path {PILOT_PLACES.name}]")
    return done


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


def main():
    dry = "--dry-run" in sys.argv
    if "--pins-only" in sys.argv:          # apply the pins to the current edition, no simulation run
        print("pinned:", ", ".join(apply_pins(PUBLISHED)) or "none"); return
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
    with tempfile.TemporaryDirectory() as td:
        r = subprocess.run([sys.executable, str(REPO / "5-machinery/scripts/seam_sim.py"), td],
                           cwd=REPO, env=os.environ.copy(), capture_output=True, text=True, encoding="utf-8")
        if r.returncode != 0:
            print(r.stdout[-2000:], r.stderr[-3000:])
            sys.exit("seam_sim failed (calibration or error): nothing written")
        oral = Path(td) / "oral"
        print("pinned:", ", ".join(apply_pins(oral)) or "none")
        print("drift held at v5:", ", ".join(hold_drift(oral)) or "none")
        bad, lines_old, lines_new = 0, 0, 0
        for f in sorted(ASSEMBLED.glob("*-v5.txt")):
            A, B = blocks(f.read_text(encoding="utf-8")), blocks((oral / f.name).read_text(encoding="utf-8"))
            if [x[0] for x in A] != [x[0] for x in B]:
                print(f.name, "verse headers or order differ"); bad += 1; continue
            for x, y in zip(A, B):
                if _norm(" ".join(x[1])) != _norm(" ".join(y[1])):   # letters and digits: a break at a dash (SEAM_DASH_SPLIT) is no word change
                    print(f.name, x[0], "words differ"); bad += 1
            lines_old += sum(len(x[1]) for x in A); lines_new += sum(len(x[1]) for x in B)
        if bad:
            sys.exit(f"{bad} parity failures: nothing written")
        print(f"parity: words identical in all books; lines {lines_old:,} assembled -> {lines_new:,} published")
        if dry:
            print("dry run: v5-published not written"); return
        for f in sorted(oral.glob("*-v5.txt")):
            shutil.copyfile(f, PUBLISHED / f.name)
        print(f"wrote {PUBLISHED}")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
