"""Reach report for FW-W240 (w240 (a), Stan 2026-12-10): two verbs under one "not" stay joined; a second negative (nor, neither, a
repeated not) still breaks; "or" pairs unchanged.
--apply-folder joins the sites (publisher: SEAM_W240_ONE_NOT); pins, w240-held.txt and the unclear ones are not touched.

    python 5-machinery/scripts/w240_reach.py <out.md>

A site: a published line that starts at the "and" of a second verb which the live parse hangs on a negated first
verb, with no subject, auxiliary or negative of its own."""
import io, os, re, sys, json, contextlib
from pathlib import Path
from publish_steps import skip_protected, take_protected_out   # C4's skip writer (step provenance, group 3)

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "5-machinery/scripts"))
from w214 import al, _tree, _sub  # noqa: E402

NEG = {"not", "no", "never", "neither", "nor", "nothing", "none"}
OWN = {"nsubj", "csubj", "expl", "aux"}


def sites(S, V, lines):
    """[(line index, first verb, second verb, coordinator, bare)] - bare is False when the second verb has its own
    subject or auxiliary (listed apart: "not" may not reach it)"""
    starts, x = {}, 0
    for n, ln in enumerate(lines):
        starts[x] = n
        x += len(al(ln))
    out = []
    for sent in V.sents:
        by, kids = _tree(sent)
        for k in sorted(by):
            t = by[k]
            h = int(t.head or 0)
            if (t.deprel or "").split(":")[0] != "conj" or t.upos not in ("VERB", "AUX") or h not in by or by[h].upos not in ("VERB", "AUX"):
                continue
            if not any(by[c].form.lower() == "not" for c in kids.get(h, [])):
                continue
            cc = [c for c in kids.get(k, []) if by[c].deprel == "cc"]
            if not cc or by[cc[0]].form.lower() != "and":          # "or" unchanged; "not X but Y" is a contrast
                continue
            if any(by[c].form.lower() in NEG for c in kids.get(k, [])) or by[cc[0]].form.lower() in NEG:
                continue
            if any(by[i].form.lower() == "but" for i in by if h < i < k):      # "doubt not, but be ... and begin"
                continue
            span = sorted(i for i in _sub(k, kids) if by[i].upos != "PUNCT")
            o = V.off.get(id(by[span[0]]))
            if o is None or o == 0 or o not in starts:
                continue
            words = lines[starts[o]].split()[:6]
            if any(al(w) in NEG for w in words):
                continue
            bare = not any((by[c].deprel or "").split(":")[0] in OWN for c in kids.get(k, []))
            out.append((starts[o], by[h].form, t.form, by[cc[0]].form.lower(), bare))
    return out


def main(out_path):
    os.chdir(REPO)
    import bofm_generate as g
    import seam_sim as S
    pins = set(json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"])
    found, errors = [], []
    for f in sorted((REPO / "data/text-files/v5-pregold").glob("*.txt")):
        book = f.stem.split("-2020")[0].split("-", 1)[1].replace("_", "")
        book = "words-of-mormon" if book == "wordsofmormon" else book
        with contextlib.redirect_stderr(io.StringIO()):
            P = g.parse_book(book)
        S.apply_a61(book, P)
        cv, lines = None, []
        for ln in f.read_text(encoding="utf-8").splitlines() + [""]:
            s = ln.strip()
            if re.fullmatch(r"\d+:\d+", s):
                cv, lines = s, []
            elif s:
                lines.append(s)
            elif cv:
                key = f"{book} {cv}"
                if any(re.search(r"\bnot\b", x, re.I) for x in lines):
                    S.CURRENT_VERSE, S.CURRENT_BAND = key, "oral"
                    try:
                        V = S.Verse(list(lines), P.get(tuple(int(x) for x in cv.split(":")), []))
                        for n, v1, v2, cc, bare in sites(S, V, lines):
                            found.append((key, key in pins, bare, v1, v2, lines[max(0, n - 2):n + 1], len(" ".join(lines[n - 1:n + 1]).split())))
                    except Exception as e:                    # reported, never silently skipped
                        errors.append((key, repr(e)[:150]))
                cv = None
    assert found, "calibration: the search found nothing at all"
    shared = [r for r in found if r[2] and not r[1]]
    own = [r for r in found if not r[2] and not r[1]]
    mine = [r for r in found if r[1]]
    show = lambda rows: sum([[f"**{k}**  ({v1} / {v2}; joined line {n} words)", ""] + [f"> {x}  " for x in ls] + [""]
                             for k, _p, _b, v1, v2, ls, n in rows], [])
    M = ["# Two verbs under one 'not' that are now on two lines (review only; nothing published)", "",
         f"- Would be joined: **{len(shared)}**.",
         f"- Unclear, the second verb has its own helper or subject ('not' may not reach it): {len(own)}.",
         f"- In verses you set by hand (yours stay): {len(mine)}.", "", "## Would be joined", ""] + show(shared) \
        + ["## Unclear", ""] + show(own) + ["## Your own lines", ""] + show(mine)
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).write_text("\n".join(M) + "\n", encoding="utf-8")
    print("join", len(shared), "| unclear", len(own), "| pins", len(mine), "| errors", len(errors), errors[:3])


def apply_folder(folder):
    os.chdir(REPO)
    import bofm_generate as g
    import seam_sim as S
    from w218 import _verses
    pins = {"final-pins.json": set(json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"])}
    held = {"w240-held.txt": {x.split("#")[0].strip() for x in (REPO / "5-machinery/scripts/w240-held.txt").read_text(encoding="utf-8").splitlines()}}
    done = []
    for f in sorted(Path(folder).glob("*.txt")):
        book = f.stem.split("-2020")[0].split("-", 1)[1].replace("_", "")
        book = "words-of-mormon" if book == "wordsofmormon" else book
        with contextlib.redirect_stderr(io.StringIO()):
            P = g.parse_book(book)
        S.apply_a61(book, P)
        L, nl, spans = _verses(f)
        for cv, i, e in reversed(spans):
            key = f"{book} {cv}"
            lines = [x.strip() for x in L[i:e]]
            if skip_protected(key, {**pins, **held}) or not any(re.search(r"\bnot\b", x, re.I) for x in lines):
                continue
            S.CURRENT_VERSE, S.CURRENT_BAND = key, "oral"
            V = S.Verse(list(lines), P.get(tuple(int(x) for x in cv.split(":")), []))
            gone = {n for n, _a, _b, _c, bare in sites(S, V, lines) if bare}
            if gone:
                new = []
                for n, ln in enumerate(lines):
                    if n in gone:
                        new[-1] += " " + ln
                    else:
                        new.append(ln)
                L[i:e] = new
                done.append(key)
        f.write_bytes(nl.join(L).encode("utf-8"))
    return done


if __name__ == "__main__":
    take_protected_out()   # C4: takes '--protected-out <path>' off sys.argv before anything reads it
    if sys.argv[1] == "--apply-folder":
        print(f"one 'not', two verbs: joined in {len(apply_folder(sys.argv[2]))} verses")
    else:
        main(sys.argv[1])
