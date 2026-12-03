"""w57 (d)'s audit list (atu-nlp-wiki on w57: "every long line the simulation keeps is listed with its
reason"): for one chapter under SEAM_W57D, every output line past the strong point (W57D_STRONG counted
words, frame formulas not counted), with each clause seam (S-a) inside it and the keep-reason that held
it - or "no clause seam" when only phrase seams (w59 (a): length never reaches them) or none exist.
    SEAM_W57D=V2 PYTHONPATH=../atu-method python 5-machinery/scripts/w57d_longlines.py mosiah 18"""
import sys, io, re, contextlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import seam_sim as ss, seam_probe as sp, bofm_generate as g

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
assert ss.W57D != "0", "run with SEAM_W57D=V1 or V2"
book, chap = sys.argv[1], int(sys.argv[2])
with contextlib.redirect_stderr(io.StringIO()):
    pub, p = sp.published(book), g.parse_book(book)
ss.apply_a61(book, p)
print(f"# {book} {chap}: lines past {ss.W57D_STRONG} counted words under w57 (d) {ss.W57D}, ceiling {ss.W57D_CEIL}\n")
for cv in sorted(k for k in pub if k[0] == chap):
    out, _ = ss.simulate(pub[cv], p.get(cv, []), "oral")
    v = ss.Verse(out, p.get(cv, []))           # the engine's own spans: cumulative al() units per line
    acc = 0
    for ln in out:
        a, b = acc, acc + len(ss.al(ln)); acc = b
        n_words = len([x for x in v.toks(a, b) if x.upos != "PUNCT"])
        counted = n_words - ss.frame_words_tok(v.toks(a, b))
        if counted <= ss.W57D_STRONG:
            continue
        reasons = []
        for o, tys, s, i in v.cands:
            if a < o < b and "S-a" in tys:
                sc, rank, why = ss.score(v, a, o, b, tys, s, i)
                at = (v.toks(o, b) or [None])[0].form if v.toks(o, b) else '?'
                if sc is None:
                    reasons.append(f"before '{at}': grammar bar - {why[0]}")
                else:
                    keeps = ss.w57d_keeps(why)
                    reasons.append(f"before '{at}': " + (("kept by " + "; ".join(keeps)) if keeps else "no keep-reason (taken unless it failed another test)"))
        print(f"- {cv[0]}:{cv[1]} ({counted} words) {ln}")
        print("    " + ("\n    ".join(reasons) if reasons else "no clause seam: phrase seams only (w59 (a)) or none"))
