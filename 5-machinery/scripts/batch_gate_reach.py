"""The integration batch's per-switch gate packet (2026-12-06): one switch's reach against the default build, both bands.

    PYTHONPATH=../atu-method SEAM_<SWITCH>=1 python 5-machinery/scripts/batch_gate_reach.py <off_dir> <on_dir> <label> \
        <private.md> <summary.json>

<off_dir> / <on_dir>: seam_sim builds (oral/, silent/, review lists). Run it with the same SEAM_* switches as the on build:
the m140 test re-scores seams under them.

For every verse whose lines change (switch_reach.compare): the published (v5) lines and the on-build lines, marked with the
switch (label); per changed break, published yes/no and Skousen yes/no (PRIVATE only - <private.md>, never committed: a list
of Skousen's break positions with the public text reconstructs his arrangement). Marked too:
  review tier      the verse is on the on-build's review lists (review-held.txt, outer-review.txt): publish keeps its v5 lines
  new review       on the on-build's review lists and not on the default build's
  m140 candidate   a newly reviewed verse with an on-build line past the outer bound (35 syllables, seam_sim.within_bound)
                   that holds a v5 break the engine, under the switch, bars or does not license at all - so no open seam
                   took it and a published break there is one the canon bars: Stan's m140 (a long line that completes the
                   thought, kept whole) is the candidate reading
<summary.json> carries counts and our own lines only (the committed doc is built from it); Skousen appears there as
toward / away counts.
"""
import sys, io, re, json, contextlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.stdout.reconfigure(encoding="utf-8")
import switch_reach as sr
a = sys.argv[1:]
if len(a) < 5:
    print(__doc__); sys.exit(2)
off_dir, on_dir, label, priv, summ = Path(a[0]), Path(a[1]), a[2], Path(a[3]), Path(a[4])
# optional 6th argument: a TSV of flags a switch's own gate packet carries ("book c:v <TAB> band <TAB> flag ..."); each is
# kept on the verse's row here (band "*" = both bands)
FLAGS = {}
if len(a) > 5:
    for ln in Path(a[5]).read_text(encoding="utf-8").splitlines():
        f_ = ln.split("\t")
        if len(f_) >= 3 and f_[0].strip():
            FLAGS.setdefault((f_[0].strip(), f_[1].strip()), []).append(" ".join(x.strip() for x in f_[2:] if x.strip()))
_argv = sys.argv
sys.argv = ["seam_sim.py", "x"]
with contextlib.redirect_stdout(io.StringIO()):
    import seam_sim as ss, seam_probe as sp, bofm_generate as g
sys.argv = _argv
REPO = HERE.parents[1]


def review(d):
    out = set()
    for f in ("review-held.txt", "outer-review.txt"):
        q = d / f
        if q.exists():
            out |= {ln.strip() for ln in q.read_text(encoding="utf-8").splitlines() if ln.strip()}
    return out


_parsed = {}


def sents_of(ref):
    bk, c = ref.split()
    if bk not in _parsed:
        with contextlib.redirect_stderr(io.StringIO()):
            p = g.parse_book(bk)
        ss.apply_a61(bk, p)
        _parsed[bk] = p
    return _parsed[bk].get(tuple(int(x) for x in c.split(":")), [])


def m140(ref, on_lines, pub_lines):
    """[(long line, syllables, v5 break shown, why)] - on-build lines past the bound holding a v5 break the engine bars or
    does not license"""
    sents = sents_of(ref)
    if not sents:
        return []
    ss.CURRENT_VERSE = sp.VERSE_TAG = ref
    ss.CURRENT_BAND = "oral"
    v = ss.Verse(list(on_lines), sents)
    pb = sr.breaks(pub_lines)
    out, acc = [], 0
    for ln in on_lines:
        lo, hi = acc, acc + len(sr.al(ln)); acc = hi
        words = [x.form for x in v.toks(lo, hi) if x.upos != "PUNCT"]
        if ss.within_bound(words):
            continue
        syl = ss.line_syllables(words)
        for p in sorted(x for x in pb if lo < x < hi):
            c = [(tys, s_, i_) for o, tys, s_, i_ in v.cands if o == p]
            if not c:
                out.append((ln, syl, sr.at(on_lines, p), "no licensed seam"))
                continue
            ss.FORBID.clear()
            sc = ss.score(v, lo, p, hi, *c[0])
            if sc[0] is None:
                out.append((ln, syl, sr.at(on_lines, p), (sc[2] or ["barred"])[0][:120]))
    ss.CURRENT_VERSE = None
    return out


sk_dir = REPO / "data/text-files/v1-skousen-breaks"
rows = sr.compare(off_dir, on_dir, sk_dir if sk_dir.exists() else None)
rv_on, rv_off = review(on_dir), review(off_dir)
yn = lambda b: "-" if b is None else ("yes" if b else "no")
P = [f"# {label}: reach against the default build (PRIVATE - Skousen per break; never commit)", ""]
S = {"label": label, "bands": {}, "verses": []}
for band in ("oral", "silent"):
    c = sr.counts(rows, band)
    S["bands"][band] = c
    P += [f"## {band}: {c['verses']} verses; breaks added {c['added']}, removed {c['removed']}; published toward "
          f"{c['pub_toward']} / away {c['pub_away']}; Skousen toward {c['sk_toward']} / away {c['sk_away']}", ""]
    for x in [r for r in rows if r["band"] == band]:
        ref = x["ref"]
        tier, new = ref in rv_on, ref in rv_on and ref not in rv_off
        cands = m140(ref, x["on"], x["pub"]) if new else []
        flags = [f"[{label}]"] + (["REVIEW TIER (publish keeps v5)"] if tier else []) + (["NEW REVIEW"] if new else []) \
            + (["m140 CANDIDATE"] if cands else []) + (["UD-fold held"] if x["held"] else []) \
            + [f"FLAG: {f_}" for f_ in FLAGS.get((ref, band), []) + FLAGS.get((ref, "*"), [])]
        P += [f"### {band} {ref} " + " ".join(flags), "", "v5 (published):"] + [f"    {s}" for s in x["pub"]] \
            + ["on-build:"] + [f"    {s}" for s in x["on"]]
        P += [f"- {k['kind']} `{k['at']}` - published {yn(k['pub'])}; Skousen {yn(k['sk'])}" for k in x["marks"]]
        P += [f"- m140: line of {syl} syllables holds the v5 break `{shown}` - {why}" for _l, syl, shown, why in cands] + [""]
        S["verses"].append({"band": band, "ref": ref, "review_tier": tier, "new_review": new, "m140": bool(cands),
                            "held": x["held"], "pub": x["pub"], "on": x["on"],
                            "flags": FLAGS.get((ref, band), []) + FLAGS.get((ref, "*"), []),
                            "added": sum(k["kind"] == "added" for k in x["marks"]),
                            "removed": sum(k["kind"] == "removed" for k in x["marks"])})
# verses newly in review whose lines do not change (the review list moved, the layout did not)
moved = sorted(rv_on - rv_off)
S["new_review_all"] = moved
S["left_review"] = sorted(rv_off - rv_on)
# the m140 test on newly reviewed verses whose oral lines did not change
num = {v: k for k, v in sr.KEYS.items()}
changed_oral = {x["ref"] for x in rows if x["band"] == "oral"}
S["m140_unchanged"] = []
for ref in moved:
    if ref in changed_oral:
        continue
    bk, c = ref.split()
    fo = sorted((on_dir / "oral").glob(f"{num[bk]}-*.txt"))
    fp = sorted((sr.PUB).glob(f"{num[bk]}-*.txt"))
    if not fo or not fp:
        continue
    on_l, pub_l = sr.verses(fo[0]).get(c, []), sr.verses(fp[0]).get(c, [])
    cands = m140(ref, on_l, pub_l) if on_l and pub_l else []
    if cands:
        S["m140_unchanged"].append(ref)
        P += [f"### oral {ref} [{label}] NEW REVIEW m140 CANDIDATE (lines unchanged)", "", "v5 (published):"] \
            + [f"    {s}" for s in pub_l] + ["on-build:"] + [f"    {s}" for s in on_l]
        P += [f"- m140: line of {syl} syllables holds the v5 break `{shown}` - {why}" for _l, syl, shown, why in cands] + [""]
priv.parent.mkdir(parents=True, exist_ok=True)
priv.write_text("\n".join(P + ["## review list", "", f"newly in review (oral): {', '.join(moved) or 'none'}",
                               f"left review (oral): {', '.join(S['left_review']) or 'none'}", ""]) + "\n", encoding="utf-8")
summ.write_text(json.dumps(S, indent=1, ensure_ascii=False), encoding="utf-8")
print(label, {b: (S["bands"][b]["verses"], S["bands"][b]["sk_toward"], S["bands"][b]["sk_away"]) for b in S["bands"]},
      "review tier", sum(v["review_tier"] for v in S["verses"]), "new review", len(moved),
      "m140", sum(v["m140"] for v in S["verses"]))
