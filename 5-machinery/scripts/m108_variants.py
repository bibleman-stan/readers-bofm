"""m108 design-space report (atu-method 13c6e53): the anchors' layout under V0 / V1 / V2 (seam_sim run
dirs given), and for each pair of coordinated verbs in an anchor the wiki's two-event signs as the parse
shows them (they license a break; they do not force one):
  subject  - the second verb has its own subject or auxiliary (Kehler: a re-mentioned subject / aux)
  negated  - the second verb is negated
  tense    - the two verbs differ in tense (Stanza's Tense feature; by form where it has none)
  between  - a word stands between "and" and the second verb (de Vos)
  one-only - an argument or adjunct belongs to one verb only (Andrason)

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/m108_variants.py <N0> <V0> <V1> <V2>
"""
import sys, io, re, contextlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import seam_sim as ss, seam_probe as sp, bofm_generate as g

ANCHORS = [("mosiah", 18, 16), ("mosiah", 18, 23), ("mosiah", 18, 25), ("1nephi", 17, 37), ("1nephi", 8, 5),
           ("1nephi", 8, 16), ("1nephi", 11, 8), ("1nephi", 15, 20), ("2nephi", 18, 3), ("alma", 1, 11),
           ("helaman", 9, 9), ("moroni", 6, 8)]
ARGS = ("obj", "iobj", "obl", "xcomp", "ccomp", "advcl", "advmod")


def lines(d, book, c, v):
    f = d / g._published_target(book).name
    out, cur = [], None
    for ln in f.read_text(encoding="utf-8").splitlines():
        if re.fullmatch(r"\d+:\d+", ln.strip()):
            cur = ln.strip() == f"{c}:{v}"
        elif cur and ln.strip():
            out.append(ln.strip())
    return out


def tense(t):
    m = re.search(r"Tense=(\w+)", getattr(t, "feats", "") or "")
    if m:
        return m.group(1)
    f = (t.form or "").lower()
    return "Past" if f.endswith("ed") or f in ("came", "went", "stood", "sat", "saw", "bare", "rose") else "Pres"


def signs(s):
    by = {int(t.id): t for t in s if str(t.id).isdigit()}
    kids = {}
    for t in by.values():
        if t.head:
            kids.setdefault(int(t.head), []).append(int(t.id))
    out = []
    for h, t in by.items():
        if (t.deprel or "").split(":")[0] != "conj" or t.upos not in ("VERB", "AUX") or not t.head:
            continue
        r = int(t.head)
        if r not in by or by[r].upos not in ("VERB", "AUX"):
            continue
        ks = kids.get(h, [])
        rel = lambda k: (by[k].deprel or "").split(":")[0]
        sg = []
        if any(rel(k) in ("nsubj", "aux", "expl") for k in ks):
            sg.append("subject")
        if any((by[k].form or "").lower() in ("not", "never", "nor") for k in ks):
            sg.append("negated")
        if tense(by[r]) != tense(t):
            sg.append("tense")
        cc = [k for k in ks if rel(k) == "cc"]
        if cc and any(j in by and by[j].upos != "PUNCT" for j in range(min(cc) + 1, h)):
            sg.append("between")
        # an argument or adjunct of one verb only: in UD a shared one hangs on the first verb AFTER the
        # second ("came and stood before me" shares nothing; "raiseth up a nation and destroyeth the
        # nations" gives each verb its own object) - so: any on the second verb, or any on the first that
        # stands before the second verb (atu-method on f58563b: compare dependents, not labels)
        if any(rel(k) in ARGS for k in ks) or any(rel(k) in ARGS and r < k < h for k in kids.get(r, [])):
            sg.append("one-only")
        out.append(f"{by[r].form} + {t.form}: {', '.join(sg) or 'none'}")
    return out


def calibrate(cache):
    """m23: the sign reader flags its known case and leaves its known non-case."""
    def pairs(book, c, v):
        if book not in cache:
            with contextlib.redirect_stderr(io.StringIO()):
                p = g.parse_book(book)
            ss.apply_a61(book, p)
            cache[book] = p
        return [x for s in cache[book].get((c, v), []) for x in signs(s)]
    p1737 = [x for x in pairs("1nephi", 17, 37) if x.startswith("raiseth + destroyeth")]
    assert p1737 and "one-only" in p1737[0], f"calibration: 1 Ne 17:37 must show one-only ({p1737})"
    p85 = [x for x in pairs("1nephi", 8, 5) if x.startswith("came + stood")]
    assert p85 and "between" not in p85[0] and "subject" not in p85[0],         f"calibration: 1 Ne 8:5 'came and stood' must show neither between nor subject ({p85})"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    dirs = [Path(a) / "oral" for a in sys.argv[1:5]]
    names = ["N=0", "V0", "V1", "V2"]
    cache = {}
    calibrate(cache)
    for book, c, v in ANCHORS:
        if book not in cache:
            with contextlib.redirect_stderr(io.StringIO()):
                p = g.parse_book(book)
            ss.apply_a61(book, p)
            cache[book] = p
        print(f"### {book} {c}:{v}\n")
        lay = {n: lines(d, book, c, v) for n, d in zip(names, dirs)}
        for n in names:
            same = [m for m in names[:names.index(n)] if lay[m] == lay[n]]
            if same:
                print(f"- **{n}**: as {same[0]}")
            else:
                print(f"- **{n}**:\n" + "\n".join(f"  > {x}" for x in lay[n]))
        sg = [x for s in cache[book].get((c, v), []) for x in signs(s)]
        print("- verb pairs and two-event signs: " + ("; ".join(sg) if sg else "no verb conjunct on a verb in the parse") + "\n")


if __name__ == "__main__":
    main()
