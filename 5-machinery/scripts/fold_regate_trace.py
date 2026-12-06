"""Trace a verse through seam_sim with the shipped switches (edition-flags.json) on the live (folded) parse: the generator's
input lines (v4-assembled), the engine's read-aloud and silent layouts, the published (v5) lines, the parse, and every
candidate seam inside each built line with its score, rank and reasons, the line's words / syllables and its pressure.

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/fold_regate_trace.py "mormon 3:4" ["1nephi 19:24" ...]
    [--tree] prints the parse; [--whole] also scores every seam against the verse as one line

Written for 2-evidence/fold-regate-held-traces-2026-12-05.md (the two-lens gate's held verses).
"""
import sys, io, re, contextlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import seam_sim as ss
import seam_probe as sp
import bofm_generate as g
import skousen_column as sc

REPO = Path(__file__).resolve().parents[2]
V5 = REPO / "data/text-files/v5-published"
al = ss.al
_cache = {}


def load(book):
    if book not in _cache:
        with contextlib.redirect_stderr(io.StringIO()):
            _cache[book] = (sp.published(book), g.parse_book(book))
        ss.apply_a61(book, _cache[book][1])
    return _cache[book]


def v5_lines(book, cv):
    f = V5 / g._published_target(book).name
    return sc.verses(f).get(f"{cv[0]}:{cv[1]}", [])


def spans(lines):
    out, acc = [], 0
    for ln in lines:
        n = len(al(ln)); out.append((acc, acc + n)); acc += n
    return out


def trace(ref, tree=False, whole=False):
    book, cv_ = ref.rsplit(" ", 1)
    cv = tuple(int(x) for x in cv_.split(":"))
    pub, p = load(book)
    lines, sents = pub[cv], p.get(cv, [])
    print(f"\n######## {ref}")
    print("v4-assembled (engine input):")
    for ln in lines:
        print(f"   [{len(ln.split()):2d}w] {ln}")
    print("v5-published:")
    for ln in v5_lines(book, cv):
        print(f"   [{len(ln.split()):2d}w] {ln}")
    if tree:
        for k, s in enumerate(sents):
            print(f"-- sentence {k}")
            for t in s:
                print(f"   {t.id:>3} {t.form:<14} {t.upos:<6} {t.deprel:<14} {t.head}")
    for band in ("oral", "silent"):
        ss.CURRENT_VERSE = sp.VERSE_TAG = ref
        out, added = ss.simulate(lines, sents, band)
        print(f"built {band}:")
        for ln in out:
            ws = ln.split()
            print(f"   [{len(ws):2d}w {ss.line_syllables(ws):2d}syl] {ln}")
        for w, inf in added:
            if inf:
                print(f"     + break before '{w}': strength {inf[0]} {inf[1]} why={inf[2]}")
        if band == "oral":
            oral = out
    ss.CURRENT_VERSE = ref
    ss.CURRENT_BAND = "oral"
    v = ss.Verse(oral, sents)
    J = " ".join(oral)
    rows = [("built line", a, b) for a, b in spans(oral)]
    if whole:
        rows.append(("whole verse", 0, len(al(J))))
    for label, a, b in rows:
        ws = [x.form for x in v.toks(a, b) if x.upos != "PUNCT"]
        n = len(" ".join(ws).split()) - ss.frame_words(ws)
        print(f"== seams inside {label} [{a},{b}) {len(ws)}w (counted {n}) {ss.line_syllables(ws)}syl "
              f"pressure(oral)={ss.pressure('oral', n)}: {' '.join(ws)[:90]}")
        for o, tys, s, i in sorted(v.cands, key=lambda c: c[0]):
            if not (a < o < b):
                continue
            by = {int(t.id): t for t in s if str(t.id).isdigit()}
            r = ss.score(v, a, o, b, tys, s, i)
            print(f"   / {by[i].form:<12} t{i:<3} {sorted(tys)} -> score={r[0]} rank={r[1]}")
            for w in r[2]:
                print(f"        - {w}")
    ss.CURRENT_VERSE = None


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    for ref in args:
        trace(ref, tree="--tree" in sys.argv, whole="--whole" in sys.argv)


if __name__ == "__main__":
    main()
