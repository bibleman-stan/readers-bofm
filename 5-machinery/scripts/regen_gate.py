"""The regeneration's structural gate (atu-method 2026-12-17, ledger LEVER2_INPUT_BREAKS_STALE; protocol I8 step 3).

v4-assembled is the engine's input, and seam_sim keeps an input break: split_line scores only seams inside a line. So a
break the regenerated v4 ADDS (against the committed v4) reaches the edition unless something refuses it. atu-method's
ruling (the BAR test, third form, after the probes of 2026-12-17):
  "1. An added input break FAILS only where (i) score()'s bar check bars that seam AND no shipped, ruled pass takes it
  (DIRECT_SPEECH and the speech-frame passes; decide "takes it" from the engine's full layout plus its step provenance on
  the regenerated input, not from a list), or (ii) the engine's full layout of the REGENERATED input un-takes or
  contradicts it. Otherwise it passes.
  2. Bands: bars are band-independent, so a bar fails a break in both bands. Where a verdict differs by band (weights),
  the oral band governs. Report every break whose verdict differs by band.
  3. Failing breaks get the PARTIAL join-back: join only those breaks back into the regenerated lines; never a
  whole-verse fallback. line_cut_check must pass on the result, and every verse changed this way is a mover."
and, on the probe of the calibration cases: "No candidate seam at the offset" counts as a failing bar; Alma 45:16 flips
to join-back and is the gate's second must-find. Its two breaks are barred ("a speech frame is cut from what it says")
and SEAM_DIRECT_SPEECH does not take them: _ds_quote finds no own-speaker sign in a messenger formula ("Thus saith the
Lord God--Cursed ..."), and reads "saith the Lord God" as a postposed tag. Ledger DS_MESSENGER_FORMULA (owed): a
messenger formula as an own-speaker sign would let the engine take them.

How (i)'s two parts are read. The bar: each added break joined back alone (the verse's other lines as regenerated, the
verse's own spacing between the two pieces, bofm_decisions._seam_after), score() at that offset over the line holding it;
barred where every candidate seam there scores None, or where there is no candidate seam at all. "Takes it": a step of
the engine's full layout of the regenerated input (simulate()'s .steps, every _pass that changed the break set) adding
that offset. (ii): that layout does not hold the offset (an input pass joined it). Breaks are compared in al() units
(alphanumerics only), as the engine's own break sets are (seam_sim._bset). Logged GENERATOR_INPUT_BREAK_BARRED (verse,
band, offset, the reason); the oral band's verdict decides.

Calibrated on every run (m23), before any verse is read; a failed calibration refuses (AssertionError):
  must-find (join-back): Alma 8:29 "--Repent ye, / for thus saith the Lord," (a side under 3 words): the committed line;
  must-find (join-back): Alma 45:16 "And he said: / Thus saith the Lord God / --Cursed shall be the land," (speech frame,
    both breaks): one line "And he said: Thus saith the Lord God--Cursed shall be the land,", the rest as regenerated;
  knock-out: a break planted inside a noun phrase ("my fierce / anger away", no candidate seam) is joined back;
  identity: a verse with no added break is returned as regenerated, and no layout is run for it.
The fixtures are the verses' own text and the committed / regenerated line sets of 2026-12-17 (public-domain text).

    python 5-machinery/scripts/regen_gate.py <regenerated-dir> [--rev HEAD] [--out <dir>] [--log <file.tsv>]
<regenerated-dir> is bofm_generate's output (BOFM_ASSEMBLED_DIR); the committed lines are read from git (<rev>, default
HEAD). With --out, every book file is written there, the failing breaks joined back. The log rows name the verse, band,
break offset and reason (no line text).
"""
import contextlib
import io
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
sys.path.insert(0, str(HERE))
with contextlib.redirect_stdout(io.StringIO()):
    import seam_sim as S                     # imports edition_flags and applies the shipped flags
import bofm_generate as g
import bofm_decisions as _decisions

al = S.al
CV = re.compile(r"^(\d+):(\d+)$")
V4_REL = "data/text-files/v4-assembled"
GOVERNS = "oral"


def starts(lines):
    """al() offsets of each line start after the first (the break set, as seam_sim._bset)"""
    return S._bset(lines)


def added_breaks(committed, regen):
    """[(k, offset)]: line k of `regen` starts at a break the committed lines do not have"""
    old = starts(committed)
    out, acc = [], 0
    for k, ln in enumerate(regen):
        if k and acc not in old:
            out.append((k, acc))
        acc += len(al(ln))
    return out


def join_at(lines, offs, verse_text):
    """lines with the breaks at the al() offsets `offs` joined back, each with the verse's own spacing"""
    out = list(lines)
    for o in sorted(offs, reverse=True):
        acc, k = 0, None
        for j, ln in enumerate(out):
            if j and acc == o:
                k = j
            acc += len(al(ln))
        assert k is not None, f"join_at: no break at {o}"
        out = out[:k - 1] + [out[k - 1].rstrip() + _decisions._seam_after(out, k - 1, verse_text) + out[k].lstrip()] + out[k + 1:]
    assert al(" ".join(out)) == al(" ".join(lines)) and len(out) == len(lines) - len(set(offs))
    return out


def layout(ref, lines, sents, band):
    """the engine's full layout of `lines` in `band`: (break set, steps)"""
    S.CURRENT_VERSE = S.sp.VERSE_TAG = ref
    S.CURRENT_BAND = band
    try:
        out, _added = S.simulate(list(lines), sents, band)
    finally:
        S.CURRENT_VERSE = None
    return S._bset([x.strip() for x in out if x.strip()]), list(getattr(out, "steps", []))


def bar(ref, lines, o, sents, band):
    """score()'s bar at offset o over the line of `lines` holding it: None (not barred) or the reason"""
    S.CURRENT_VERSE, S.CURRENT_BAND = ref, band
    try:
        spans, acc = [], 0
        for ln in lines:
            spans.append((acc, acc + len(al(ln)))); acc += len(al(ln))
        lo, hi = next((a, b) for a, b in spans if a < o < b)
        vv = S.Verse(list(lines), sents)
        rs = [S.score(vv, lo, oo, hi, ty, s_, i_) for oo, ty, s_, i_ in vv.cands if oo == o]
    finally:
        S.CURRENT_VERSE = None
    if not rs:
        return "no candidate seam at the offset"
    barred = [r for r in rs if r[0] is None]
    return ("barred: " + "; ".join(barred[0][2])) if len(barred) == len(rs) else None


def gate_verse(ref, committed, regen, sents, verse_text):
    """(lines to keep, log rows, band-difference rows). rows: (ref, band, offset, 'GENERATOR_INPUT_BREAK_BARRED', why)"""
    adds = added_breaks(committed, regen)
    if not adds:
        return list(regen), [], []
    lay = {band: layout(ref, regen, sents, band) for band in S.BANDS}
    rows, diff, fail = [], [], set()
    for k, o in adds:
        joined = join_at(regen, [o], verse_text)
        verdict = {}
        for band in S.BANDS:
            b, steps = lay[band]
            why = None
            if o not in b:
                why = "(ii) the layout of the regenerated input un-takes it: " + ", ".join(
                    st[0] for st in steps if o in st[2])
            else:
                why_bar = bar(ref, joined, o, sents, band)
                if why_bar and not any(o in st[1] for st in steps):
                    why = "(i) " + why_bar
            verdict[band] = why
            if why:
                rows.append((ref, band, o, "GENERATOR_INPUT_BREAK_BARRED", why))
        if bool(verdict["oral"]) != bool(verdict["silent"]):
            diff.append((ref, o, {b_: bool(w_) for b_, w_ in verdict.items()}))
        if verdict[GOVERNS]:
            fail.add(o)
    return (join_at(regen, fail, verse_text) if fail else list(regen)), rows, diff


_LOADED = {}


def _sents(book, cv):
    if book not in _LOADED:
        with contextlib.redirect_stderr(io.StringIO()):
            p = g.parse_book(book)
        S.apply_a61(book, p)
        _LOADED[book] = (p, g.read_v0(book))
    p, v0 = _LOADED[book]
    return p.get(cv, []), v0[cv]


# Calibration fixtures (2026-12-17): committed (d7d1faf) and regenerated lines
_A829_OLD = ["And the word came to Alma, saying:", "Go; and also say unto my servant Amulek,",
             "go forth and prophesy unto this people, saying", "--Repent ye, for thus saith the Lord,",
             "except ye repent I will visit this people in mine anger;", "yea, and I will not turn my fierce anger away."]
_A829_NEW = _A829_OLD[:3] + ["--Repent ye,", "for thus saith the Lord,"] + _A829_OLD[4:]
_A4516_OLD = ["And he said: Thus saith", "the Lord God--Cursed shall be the land,", "yea, this land,",
              "unto every nation, kindred, tongue, and people, unto destruction, which do wickedly, when they are fully ripe;",
              "and as I have said so shall it be;", "for this is the cursing and the blessing of God upon the land,",
              "for the Lord cannot look upon sin with the least degree of allowance."]
_A4516_NEW = ["And he said:", "Thus saith the Lord God", "--Cursed shall be the land,"] + _A4516_OLD[2:]
_A4516_JOINED = ["And he said: Thus saith the Lord God--Cursed shall be the land,"] + _A4516_OLD[2:]


def calibrate(say=print):
    s, t = _sents("alma", (8, 29))
    assert added_breaks(_A829_OLD, _A829_NEW) == [(4, len(al(" ".join(_A829_NEW[:4]))))], "calibration: added-break finder"
    keep, rows, _d = gate_verse("alma 8:29", _A829_OLD, _A829_NEW, s, t)
    assert keep == _A829_OLD and rows and all(r[3] == "GENERATOR_INPUT_BREAK_BARRED" for r in rows), \
        f"calibration: must-find - Alma 8:29 '--Repent ye, / for thus saith the Lord' must be joined back ({rows})"
    say(f"  calibration: must-find Alma 8:29 '--Repent ye, / for thus saith' joined back ({len(rows)} band row(s))")
    s45, t45 = _sents("alma", (45, 16))
    assert len(added_breaks(_A4516_OLD, _A4516_NEW)) == 2, "calibration: Alma 45:16 has two added breaks"
    keep, rows, _d = gate_verse("alma 45:16", _A4516_OLD, _A4516_NEW, s45, t45)
    assert keep == _A4516_JOINED and len({r[2] for r in rows}) == 2, \
        f"calibration: must-find - Alma 45:16's two speech-frame breaks must be joined back, the rest kept ({keep}, {rows})"
    say("  calibration: must-find Alma 45:16 'And he said: / Thus saith the Lord God / --Cursed' joined back to one line, "
        "the rest as regenerated (DS_MESSENGER_FORMULA owed)")
    planted = _A829_OLD[:5] + ["yea, and I will not turn my fierce", "anger away."]
    keep, rows, _d = gate_verse("alma 8:29", _A829_OLD, planted, s, t)
    assert keep == _A829_OLD and rows and all("no candidate seam" in r[4] for r in rows), \
        f"calibration: knock-out - a break planted inside 'my fierce anger' must be joined back ({rows})"
    say("  calibration: knock-out, a break planted inside 'my fierce / anger' (no candidate seam) joined back")
    calls = []
    real = S.simulate
    S.simulate = lambda *a, **k: (calls.append(1), real(*a, **k))[1]
    try:
        removed = _A829_OLD[:3] + [_A829_OLD[3] + " " + _A829_OLD[4]] + _A829_OLD[5:]
        for regen in (list(_A829_OLD), removed):
            keep, rows, _d = gate_verse("alma 8:29", _A829_OLD, regen, s, t)
            assert keep == regen and not rows, "calibration: identity - a verse with no added break is untouched"
    finally:
        S.simulate = real
    assert not calls, "calibration: identity - no layout is run for a verse with no added break"
    say("  calibration: identity, a verse with no added break (unchanged, or a break removed) is untouched, no layout run")


def read_blocks(text):
    """[(c:v, [lines])] in file order"""
    out = []
    for ln in text.replace("\r\n", "\n").split("\n"):
        if CV.match(ln.strip()):
            out.append([ln.strip(), []])
        elif out and ln.strip():
            out[-1][1].append(ln.strip())
    return out


def emit(blocks):
    """the generator's own file shape (bofm_generate.generate + write_book): marker, lines, a blank line per verse"""
    out = []
    for cv, lines in blocks:
        out += [cv] + lines + [""]
    return "\n".join(out) + "\n"


def run(regen_dir, rev="HEAD", out_dir=None, say=print):
    calibrate(say)
    merges = g._load_cross_verse_merges()
    merged = {m["first_ref"].lower() for m in merges.values()} | {m["second_ref"].lower() for m in merges.values()}
    all_rows, joined, diffs = [], [], []
    for book in g.BOOKFILE:
        name = g._published_target(book).name
        com = subprocess.run(["git", "show", f"{rev}:{V4_REL}/{name}"], cwd=REPO, capture_output=True, check=True).stdout
        A = read_blocks(com.decode("utf-8"))
        rtext = (Path(regen_dir) / name).read_text(encoding="utf-8")
        B = read_blocks(rtext)
        assert emit(B) == rtext.replace("\r\n", "\n"), f"{name}: the regenerated file is not in the generator's shape"
        assert [x[0] for x in A] == [x[0] for x in B], f"{name}: verse markers differ"
        n_book = 0
        for i, ((cv, la), (_cv, lb)) in enumerate(zip(A, B)):
            if la == lb or not added_breaks(la, lb):
                continue
            c, v = (int(x) for x in cv.split(":"))
            ref = f"{book} {c}:{v}"
            assert ref not in merged, f"{ref}: an added break in a cross-verse merge - not gated; refuse"
            s, t = _sents(book, (c, v))
            keep, rows, diff = gate_verse(ref, la, lb, s, t)
            if keep != lb:
                B[i][1] = keep
                joined.append(ref)
                n_book += 1
            all_rows += rows
            diffs += diff
        say(f"{book}: {n_book} verse(s) with a break joined back")
        if out_dir:
            Path(out_dir).mkdir(parents=True, exist_ok=True)
            (Path(out_dir) / name).write_text(emit(B), encoding="utf-8")
    return joined, all_rows, diffs


def main():
    args = sys.argv[1:]
    assert args and not args[0].startswith("-"), __doc__
    regen = args[0]
    opt = lambda f, d=None: args[args.index(f) + 1] if f in args else d
    joined, rows, diffs = run(regen, opt("--rev", "HEAD"), opt("--out"))
    for r in rows:
        print("\t".join(str(x) for x in r))
    for d in diffs:
        print("band difference:", d)
    if opt("--log"):
        Path(opt("--log")).write_text("".join("\t".join(str(x) for x in r) + "\n" for r in rows), encoding="utf-8")
    print(f"regeneration gate: {len(joined)} verse(s) with a break joined back (GENERATOR_INPUT_BREAK_BARRED): "
          f"{', '.join(joined)}; {len(rows)} band row(s); {len(diffs)} break(s) whose verdict differs by band")


if __name__ == "__main__":
    main()
