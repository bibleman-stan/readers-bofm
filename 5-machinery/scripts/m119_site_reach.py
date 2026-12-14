"""SEAM_M119_SITE's seam-level reach: every for / because / purpose seam of the published edition (v5), scored with the switch
off and on - the _m119_site verdicts that flip, the JD_PURPOSE tags that change, and the purpose join-defaults kept.

    PYTHONPATH=../atu-method python 5-machinery/scripts/m119_site_reach.py <out.txt>

For every candidate seam of a v5 verse with "for", "because" or "that" in it, scored on the merged span (inside a line =
JOINED, between two lines = BROKEN, the two lines it joins), oral band, shipped flags: the reasons with M119_SITE off and on.
Reported: the flips of _m119_site (off -> on), every seam whose JD_PURPOSE tag changes, and the count of purpose join-defaults
that keep their join (JD_PURPOSE + the reason / purpose join-default, a that + may / might, lest, R7 or for-to purpose),
which must be unchanged except where the fixed "to" test reads a finite "for … ought to" (Mosiah 15:26). Our lines only;
no third-party data.
"""
import sys, io, re, contextlib
from pathlib import Path
from collections import Counter
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.stdout.reconfigure(encoding="utf-8")
_argv = sys.argv
sys.argv = ["seam_sim.py", "x"]
with contextlib.redirect_stdout(io.StringIO()):
    import seam_sim as ss, seam_probe as sp, bofm_generate as g
sys.argv = _argv
REPO = HERE.parents[1]
OUT = Path(sys.argv[1])
assert ss.M119, "m119_site_reach: SEAM_M119 must be on (the shipped flags)"


def v5(path):
    out, cur = {}, None
    for ln in path.read_text(encoding="utf-8").split("\n"):
        m = re.fullmatch(r"(\d+):(\d+)", ln.strip())
        if m:
            cur = (int(m.group(1)), int(m.group(2))); out[cur] = []
        elif ln.strip() and cur:
            out[cur].append(ln.strip())
    return out


SITES = []
orig = ss._m119_site


def spy(h, w2, by, kids):
    r = orig(h, w2, by, kids)
    SITES.append(r)
    return r


ss._m119_site = spy
flips, tagchg, kept_off, kept_on = [], [], 0, 0
for ln in (REPO / "booklist.txt").read_text(encoding="utf-8").splitlines():
    ln = ln.strip()
    if not ln or ln.startswith("#"):
        continue
    bk, f = ln.split()[:2]
    from edition_paths import pregold_of
    f = pregold_of(f)   # booklist names the reader's edition; measure pre-gold
    with contextlib.redirect_stderr(io.StringIO()):
        parsed = g.parse_book(bk)
    ss.apply_a61(bk, parsed)
    for cv, lines in v5(REPO / f).items():
        if cv not in parsed or not re.search(r"\b(for|because|that|lest)\b", " ".join(lines).lower()):
            continue
        tag = f"{bk} {cv[0]}:{cv[1]}"
        ss.CURRENT_VERSE = sp.VERSE_TAG = tag
        ss.CURRENT_BAND = "oral"
        v = ss.Verse(lines, parsed[cv])
        starts, a = [], 0
        for l_ in lines:
            starts.append(a); a += len(ss.al(l_))
        ends = starts[1:] + [a]
        for o, tys, s, i in sorted(v.cands, key=lambda x: x[0]):
            if o in starts and starts.index(o) > 0:
                k = starts.index(o); grp, sa, sb, shown = "BROKEN", starts[k - 1], ends[k], lines[k - 1] + " / " + lines[k]
            else:
                k = max(n for n, st in enumerate(starts) if st <= o); grp, sa, sb, shown = "JOINED", starts[k], ends[k], lines[k]
                if not (sa < o < sb):
                    continue
            res = []
            for on in (False, True):
                ss.M119_SITE = on
                SITES.clear(); ss.FORBID.clear()
                sc, rank, why = ss.score(v, sa, o, sb, tys, s, i)
                res.append((sc, why or [], list(SITES)))
            ss.M119_SITE = False
            (sc0, w0, s0), (sc1, w1, s1) = res
            jd0 = "JD_PURPOSE" in w0 and any(x.startswith("join-default: reason / purpose") for x in w0)
            jd1 = "JD_PURPOSE" in w1 and any(x.startswith("join-default: reason / purpose") for x in w1)
            kept_off += jd0; kept_on += jd1
            if s0 != s1:
                flips.append((tag, grp, s0, s1, shown))
            if ("JD_PURPOSE" in w0) != ("JD_PURPOSE" in w1):
                tagchg.append((tag, grp, "JD_PURPOSE" in w0, "JD_PURPOSE" in w1, shown))
ss._m119_site = orig
L = [f"SEAM_M119_SITE seam-level reach (oral, shipped flags, v5 lines): {len(flips)} seams whose _m119_site verdict flips; "
     f"{len(tagchg)} whose JD_PURPOSE tag changes; purpose join-defaults kept {kept_off} off -> {kept_on} on", ""]
L += ["## flips (off -> on)", ""] + [f"- {t} {gp} {a} -> {b}\n    {sh}" for t, gp, a, b, sh in flips]
L += ["", "## JD_PURPOSE changes (off -> on)", ""] + [f"- {t} {gp} {a} -> {b}\n    {sh}" for t, gp, a, b, sh in tagchg]
OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
print(L[0])
print(Counter((gp, b[-1] if b else None) for _t, gp, _a, b, _s in flips))
