"""Every line boundary in an edition, checked against the engine's grammar bars (atu-method's a68 audit,
2026-12-03, class 2: seam_sim only checks the breaks IT makes; a break the generator made under older rules
ships unchecked). Measurement only.

For each boundary between two lines of a verse, the window is the two lines; the boundary is scored as the
engine scores a seam there (seam_sim.score: the guard, grammar_bar, licensing). A boundary the engine would
refuse with a grammar / ruling / undecided bar is counted under that bar's reason. "A side under 3 words"
is step 3's floor, not a bar, and is counted apart.

    PYTHONPATH=../atu-method python 5-machinery/scripts/bar_audit.py <edition_dir> [--examples N]
"""
import sys, io, re, contextlib
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import seam_sim as ss, seam_probe as sp, bofm_generate as g


def verses(f):
    out, cur = {}, None
    for ln in Path(f).read_text(encoding="utf-8").splitlines():
        x = ln.strip()
        if re.fullmatch(r"\d+:\d+", x):
            cur = tuple(int(y) for y in x.split(":")); out[cur] = []
        elif cur and x:
            out[cur].append(x)
    return out


def boundary_verdicts(lines, sents):
    """[(boundary index, line before, line after, verdict, reason)] for one verse's lines."""
    v = ss.Verse(lines, sents)
    starts, acc = [], 0
    for ln in lines:
        starts.append(acc); acc += len(ss.al(ln))
    starts.append(acc)
    cand = {o: (tys, s, i) for o, tys, s, i in v.cands}
    out = []
    for k in range(1, len(lines)):
        a, o, b = starts[k - 1], starts[k], starts[k + 1]
        if o in cand:
            tys, s, i = cand[o]
        else:
            nxt = [x for x in v.toks(o, b) if x.upos != "PUNCT"]
            if not nxt:
                continue
            t0 = nxt[0]
            s = next((sn for sn in sents if any(x is t0 for x in sn)), None)
            if s is None:
                continue
            tys, i = {"none"}, int(t0.id)
        try:
            sc, rank, why = ss.score(v, a, o, b, tys, s, i)
        except Exception as e:            # a parse the engine cannot score here: counted, not hidden
            out.append((k, lines[k - 1], lines[k], "error", type(e).__name__)); continue
        if sc is None:
            r = why[0] if why else "?"
            kind = "floor" if "under 3 words" in r else "bar"
            out.append((k, lines[k - 1], lines[k], kind, r))
        elif o not in cand:
            out.append((k, lines[k - 1], lines[k], "no-seam", "the engine opens no seam here"))
    return out


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ed = Path(sys.argv[1])
    nex = int(sys.argv[sys.argv.index("--examples") + 1]) if "--examples" in sys.argv else 3
    tally, ex, kinds = Counter(), defaultdict(list), Counter()
    sk_agree = Counter()                 # per bar: boundaries where Skousen breaks too (counts only, w73)
    import skousen_column as sc_
    SK = {}
    seen_cal = False
    for book in g.BOOKFILE:
        with contextlib.redirect_stderr(io.StringIO()):
            parsed = g.parse_book(book)
        ss.apply_a61(book, parsed)
        f = ed / g._published_target(book).name
        skf = sc_.skousen_file(f, sc_.SKOUSEN)
        SK = sc_.verses(skf) if skf else {}
        for cv, lines in verses(f).items():
            if len(lines) < 2:
                continue
            sk = SK.get(f"{cv[0]}:{cv[1]}")
            skb = sc_.breaks(sk) if sk and sc_.al(" ".join(sk)) == sc_.al(" ".join(lines)) else None
            pos = [sum(len(sc_.al(x)) for x in lines[:k]) for k in range(len(lines) + 1)]
            for k, l1, l2, kind, reason in boundary_verdicts(lines, parsed.get(cv, [])):
                kinds[kind] += 1
                if kind == "bar":
                    key = re.sub(r"\s*\(.*$", "", reason)[:110]
                    tally[key] += 1
                    if skb is not None:
                        sk_agree[(key, "compared")] += 1
                        sk_agree[(key, "skousen breaks too")] += pos[k] in skb
                    if len(ex[key]) < nex:
                        ex[key].append(f"{book} {cv[0]}:{cv[1]}: ...{l1[-45:]} / {l2[:45]}...")
                    if book == "helaman" and cv == (9, 36) and l1.rstrip().lower().endswith("save it"):
                        seen_cal = True
    # m23: a known generator breach the engine's own bar must find (Hel 9:36 "save it / were"). NOTE: 1 Ne
    # 16:38 "did / my brother Laman stir up" is NOT found - the parse makes "did" a VERB with subject
    # "manner", so the break reads as a clause edge: a breach hidden by the parse, beyond any bar audit
    assert seen_cal, "calibration: Hel 9:36 'save it / were' must be flagged as a bar breach"
    print(f"line boundaries checked, by verdict: {dict(kinds)}")
    print(f"\nboundaries the engine's bars would refuse: {sum(tally.values())}\n")
    for key, n in tally.most_common():
        c, y = sk_agree[(key, "compared")], sk_agree[(key, "skousen breaks too")]
        print(f"- {n:4d}  {key}   [Skousen breaks here too: {y} of {c} compared]")
        for e in ex[key]:
            print(f"        {e}")


if __name__ == "__main__":
    main()
