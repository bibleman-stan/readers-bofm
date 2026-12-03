"""Why seam_sim offers no candidate at each of the 40 "no seam opened" override breaks (atu-nlp-wiki's sort,
ed0feff; numbering = 2-evidence/no-seam-opened-2026-12-03.md, which override_classes.py --no-seam writes in this
same iteration order). For each break: is it the boundary between two parsed sentences (candidates are built
inside each sentence only)? If inside a sentence: the token there, its relation and head, whether seam_probe
vetoes it, and which seam types seam_probe / extra_seams give it. Counts and verse names only.

    PYTHONPATH=../atu-method python 5-machinery/scripts/no_seam_diagnose.py <engine_alone_dir> [--json out.json]
"""
import sys, io, re, json, contextlib
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import seam_sim as ss, seam_probe as sp, bofm_generate as g, skousen_column as sc
from override_classes import classify, SHIPPED, REPO


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    eng = Path(sys.argv[1])
    ov = json.loads((REPO / "data/text-files/v4-editorial/overrides.json").read_text(encoding="utf-8"))
    norm = lambda x: re.sub(r"[^a-z0-9]", "", x.lower())
    files = {norm(re.sub(r"^\d+-|-2020.*$", "", f.stem)): f.name for f in SHIPPED.glob("*-v5.txt")}
    by_book = defaultdict(list)
    for key in ov:
        book, cv = key.rsplit(" ", 1)
        by_book[book].append(cv)
    n, rows = 0, []
    for book, cvs in by_book.items():
        fn = files.get(norm(book))
        if fn is None:
            continue
        with contextlib.redirect_stderr(io.StringIO()):
            parsed = g.parse_book(book)
        ss.apply_a61(book, parsed)
        VS, VE = sc.verses(SHIPPED / fn), sc.verses(eng / fn)
        for cv in cvs:
            S_, E_ = VS.get(cv), VE.get(cv)
            if not S_ or not E_ or S_ == E_:
                continue
            c, v = map(int, cv.split(":"))
            sents = parsed.get((c, v), [])
            bs, be = sc.breaks(S_), sc.breaks(E_)
            for off in sorted(bs ^ be):
                if off not in bs:
                    continue
                try:
                    cls = classify(E_, sents, off)
                except Exception:
                    continue
                if cls != "no seam opened":
                    continue
                n += 1
                V = ss.Verse([" ".join(E_)], sents)
                hit = None
                for s in sents:
                    for t in s:
                        if id(t) in V.off and V.off[id(t)] == off and t.upos != "PUNCT":
                            hit = (s, t); break
                    if hit:
                        break
                if hit is None:
                    why = "no token starts at the break (it falls inside a token: a dash-glued word)"
                    rows.append((n, f"{book} {cv}", why, "")); continue
                s, t = hit
                first = next((x for x in s if x.upos != "PUNCT"), None)
                if first is t and sents.index(s) > 0:
                    why = "SENTENCE BOUNDARY: the break opens a new parsed sentence; candidates are built inside each sentence only"
                else:
                    by, kids, span = sp._tree(s)
                    i = int(t.id)
                    gov = by.get(int(t.head)) if t.head else None
                    seams, _ = sp.seams(s)
                    tys = seams.get(i, set())
                    vet = sp.vetoed(by, i)
                    why = (f"inside a sentence: '{t.form}' {t.deprel} of '{gov.form if gov else 'ROOT'}' ({gov.deprel if gov else ''}); "
                           f"seam_probe types here: {sorted(tys) or 'none'}" + ("; VETOED" if vet else ""))
                rows.append((n, f"{book} {cv}", why, ""))
    for r in rows:
        print(f"{r[0]:>2}. {r[1]}: {r[2]}")
    if "--json" in sys.argv:
        Path(sys.argv[sys.argv.index("--json") + 1]).write_text(json.dumps(rows, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
