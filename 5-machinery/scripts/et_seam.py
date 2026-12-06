"""et_seam: one verse of the private Earliest Text parse laid out by seam_sim, beside v5 and the LDS twin. LOCAL DISPLAY.

Design: 2-evidence/et-parse-design-2026-12-06.md (atu-method's section 7.3 audit: PASS with amendments A1-A4). The parse
is et_parse.py's (private/substrate/et-parse/, gitignored). This tool reads it and v0-cache, and writes nothing tracked.

Three columns per band:
  v5        the published lines (data/text-files/v5-published/)
  LDS twin  the twin parse (the LDS verse, parsed in the same batch as the ET text), laid out by seam_sim.simulate
  ET        the ET parse (the structural rows spliced in), laid out the same way
Input lines for both simulated columns are the v4-assembled path without the editorial pins: bofm_generate's
verse_atu_lines + the matrix pass. ET vs twin is the wording's effect alone; v5 vs twin is what the edition adds.
Each break that differs between twin and ET is marked NEAR a row (within 3 tokens) or FAR (possible parser drift).

ATU problems (A1; m141's defaults, with atu-method's ruling on N2 - "barred" means barred by the canon at its current
force, an engine [grammar] tag is not enough):
  unclosed  a line past the outer bound (25 words), or the verse on seam_sim's OUTER_REVIEW (no complete-ATU seam)
  review    a w60 participle review case, or a break whose bar is [undecided]
  weighed   the speech-frame bar, and any [grammar] bar SEAM_W121's re-score frees: a weight in the canon (w121 (b),
            FW-BAR-COMP), so listed, never a problem
  barred    a break of the layout where every score is None for a [grammar] verdict the canon keeps, a [ruling ...], the
            subject-cut shape (FW-RBAR-SUBJ), or FW-RBAR-FLOOR (a one- or two-word side at an S-a seam)
  soft      any other None (another floor, an [ours] tendency): listed, never a problem; w102 / w108 (b) review: listed
  engine conflict  a bar on a break the generator makes by a ruled decision (decisions a1-a23, the a56 matrix): licensed,
            listed apart, never a candidate
A3: a correction dropped under Q2's rule, in a sentence whose twin and ET layouts differ, is printed "uncorrected".
A4: a row that adds or removes a vocative, an imperative or a that-stack is flagged (R3); the register is not recomputed.
Q7: both simulated columns run under the verse's real tag (the verse-keyed holds act alike); --neutral-tag runs both
under a tag no hold names. The holds that name the verse are printed.

The ET column is Skousen's wording: local display only. Until Stan approves an adoption (m141), committed gate records
carry the ref, the row ids and the break positions / counts only (Q5).

Usage (repo .venv, PYTHONPATH=atu-method):
  et_seam.py <book> <c:v> [--band oral|silent|both] [--row <variant id> | --all-rows] [--neutral-tag]
  et_seam.py --scan [--neutral-tag]      all structural verses: the m141 candidates (listed locally; a private copy is
                                         written to private/substrate/et-parse/ through et_parse's leak guard)
"""
import argparse, contextlib, io, json, re, sys
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(REPO / "5-machinery"))
import et_parse as P  # noqa: E402

NEAR = 3
BANDS = ("oral", "silent")
_ALNUM = re.compile(r"[a-z0-9]")


def _mods():
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        import bofm_generate as g
        import seam_probe as sp
        import seam_sim as ss
        import register_spans as rs
    return g, sp, ss, rs


def v5_lines(g, book, cv):
    out, cur = {}, None
    for ln in g._published_target(book).read_text(encoding="utf-8").split("\n"):
        m = re.fullmatch(r"(\d+):(\d+)", ln.strip())
        if m:
            cur = f"{m.group(1)}:{m.group(2)}"; out[cur] = []
        elif ln.strip() and cur:
            out[cur].append(ln.strip())
    return out.get(cv, [])


def _alnum_index(text):
    return [i for i, ch in enumerate(text) if _ALNUM.match(ch.lower())]


def break_chars(lines, text, ss):
    """the character offset in `text` where each line after the first begins"""
    idx = _alnum_index(text)
    return [idx[o] for o in ss._breaks(lines) if o < len(idx)]


def holds_naming(ss, tag):
    """the verse-keyed tables in seam_sim that name this verse (Q7)"""
    out = []
    for name in sorted(dir(ss)):
        if not (name.endswith("_HELD") or name.endswith("_LICENSED") or name.endswith("_NAMED") or name.endswith("_VERSES")
                or name.endswith("_HELD_NO_G7")):
            continue
        val = getattr(ss, name)
        if isinstance(val, (set, frozenset, dict, list, tuple)):
            try:
                if tag in val or any(isinstance(x, tuple) and x and x[0] == tag for x in val):
                    out.append(name)
            except TypeError:
                pass
    return out


def decision_breaks(g, ss, text, sents_fresh, book, key):
    """offsets (alnum) of the input breaks the generator makes by a ruled decision: the breaks of the input lines (decisions
    a1-a23 and the a56 matrix pass) that the decisions-off mechanical lines do not have. Such a break is licensed (atu-method
    on N2): an engine bar that fires on one is an engine conflict, never an ATU problem."""
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        on = g._matrix(g.verse_atu_lines(text, sents_fresh[0]), text, sents_fresh[0], book, key)
        with g._decisions.off():
            off = g._verse_atu_lines_mech(text, sents_fresh[1])
    return set(ss._breaks(on)) - set(ss._breaks(off))


def lay(book, cv, variant, band, tag):
    """one simulated column: the loaded verse, its input and output lines, its ATU problems, and its engine conflicts"""
    g, sp, ss, rs = _mods()
    key = tuple(int(x) for x in cv.split(":"))
    load = lambda: P.load_verse(book, cv, variant)
    with contextlib.redirect_stderr(io.StringIO()):
        L = load()
        lines = g._matrix(g.verse_atu_lines(L["text"], L["sents"]), L["text"], L["sents"], book, key)
        L2 = load()                                     # a fresh copy: the layout's own repairs act on its sentences
        dec = decision_breaks(g, ss, L["text"], (load()["sents"], load()["sents"]), book, key)
    for s_ in (ss.W102_REVIEW, ss.OUTER_REVIEW, ss.PART_REVIEW_LIST):
        s_.clear()
    ss.CURRENT_VERSE = sp.VERSE_TAG = tag
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        out, _added = ss.simulate(list(lines), L2["sents"], band)
    probs, info, conflicts = [], [], []
    if any(len(x.split()) > ss.OUTER for x in out) or (tag, band) in ss.OUTER_REVIEW:
        probs.append(("unclosed", "a line past the outer bound with no complete-ATU seam"))
    # review (atu-method on N2) = w60's participle list + [undecided]; w102 / w108 (b) review is listed, not a problem
    if ss.PART_REVIEW_LIST:
        probs.append(("review", "w60: a participle clause left for review"))
    if (tag, band) in ss.W102_REVIEW:
        info.append("w102 (2) review: past the bound in an 'it came to pass' sentence (listed, not a problem)")
    if ss.W108B and tag not in ss.W108B_LICENSED and (tag in ss.W108B_REVIEW_NAMED or ss.w108b_candidates(L2["sents"])):
        info.append("w108 (b) (2) review: an interrupted predicate / postponed subject (listed, not a problem)")
    with contextlib.redirect_stderr(io.StringIO()):
        L3 = load()
    rows, noseam = barred_breaks(ss, out, L3["sents"], band)
    for r in rows:
        kind, why = classify(r)
        at = f"break @{r['o']}: {r['why']}"
        if kind in ("barred", "review") and r["o"] in dec:
            conflicts.append(f"{at} - on a break a ruled decision makes (licensed)")
        elif kind in ("barred", "review"):
            probs.append((kind, at + (f" [{why}]" if why else "")))
        else:
            info.append(f"{kind}: {at}" + (f" [{why}]" if why else ""))
    return {"L": L, "lines_in": lines, "out": out, "probs": probs, "noseam": noseam, "info": info,
            "conflicts": conflicts, "breaks": break_chars(out, L["text"], ss)}


def classify(r):
    """atu-method on N2: 'barred' means barred by the canon at its current force; an engine [grammar] tag is not enough.
      - a [grammar] bar that the canon weighs instead (w121 (b), FW-BAR-COMP: the speech frame and a speech verb's content
        clause; seam_sim has it behind SEAM_W121, default off) is review at most: re-scored with W121 on, it is no longer
        None;
      - [ruling ...] and the subject-cut shape (FW-RBAR-SUBJ) bar;
      - FW-RBAR-FLOOR bars a one- or two-word side at an S-a seam; every other floor is soft;
      - [undecided] is review; anything else is soft."""
    why = r["why"]
    # the speech-frame return is [grammar] in the engine only because SEAM_W121 is off; in the canon (FW-BAR-COMP, w121 (b))
    # it is a weight - "review at most", and review is w60 + [undecided] only, so it is listed, never a problem (atu-method:
    # Mosiah 2:21 leaves the list unless another problem keeps it). The same for any bar W121's re-score frees.
    if why.startswith("[grammar] a speech frame is cut from what it says") or (why.startswith("[grammar]") and r["w121_free"]):
        return "weighed", "w121 (b): a weight in the canon (FW-BAR-COMP), not a bar"
    if why.startswith("[grammar]"):
        return "barred", ""
    if why.startswith("[ruling") or why.startswith("a subject cut"):
        return "barred", ""
    if why == "a side under 3 words":
        if "S-a" in r["tys"] and 1 <= r["short"] <= 2:
            return "barred", "FW-RBAR-FLOOR: a one- or two-word side at an S-a seam"
        return "soft", ""
    if why.startswith("[undecided]"):
        return "review", ""
    return "soft", ""


def barred_breaks(ss, lines, sents, band):
    """[{o, why, tys, short, w121_free}] for every break of `lines` where a bar fires, and the no-seam breaks"""
    if len(lines) < 2:
        return [], []
    ss.CURRENT_BAND = band
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        v = ss.Verse(lines, sents)
        cands = defaultdict(list)
        for c in v.cands:
            cands[c[0]].append(c)
        bounds = [0] + ss._breaks(lines) + [len(ss.al(" ".join(lines)))]
        rows, noseam = [], []
        for k in range(1, len(bounds) - 1):
            a, o, b = bounds[k - 1], bounds[k], bounds[k + 1]
            w1 = [x for x in v.toks(a, o) if x.upos != "PUNCT"]
            w2 = [x for x in v.toks(o, b) if x.upos != "PUNCT"]
            if o in cands:
                res = []
                for (_oo, tys, s_, i_) in cands[o]:
                    ss.FORBID.clear()
                    res.append((ss.score(v, a, o, b, tys, s_, i_), tys, s_, i_))
                if res and all(r[0][0] is None for r in res):
                    # the canon's force for w121 (b): re-score with SEAM_W121 on; a bar that no longer fires is weighed
                    prev = ss.W121
                    ss.W121 = True
                    try:
                        free = False
                        for _r, tys, s_, i_ in res:
                            ss.FORBID.clear()
                            if ss.score(v, a, o, b, tys, s_, i_)[0] is not None:
                                free = True
                    finally:
                        ss.W121 = prev
                    tys_all = set().union(*[set(t_) for _r, t_, _s, _i in res])
                    rows.append({"o": o, "why": (res[0][0][2] or ["a bar"])[0], "tys": tys_all,
                                 "short": min(len(w1), len(w2)), "w121_free": free})
            else:
                if w1 and w2 and ss._subj_shape(v, o, w1, w2):
                    rows.append({"o": o, "why": "a subject cut from its predicate (FW-RBAR-SUBJ shape, no candidate seam)",
                                 "tys": set(), "short": min(len(w1), len(w2)), "w121_free": False})
                else:
                    noseam.append(o)
    return rows, noseam


def _tok_index(toks, pos):
    return next((j for j, t in enumerate(toks) if t.start >= pos), len(toks))


def differences(twin, et):
    """breaks in ET coordinates: [(char pos or None, side, distance in tokens to the nearest row, row id)]"""
    mp, segs = et["L"]["map"], et["L"]["segs"]
    E_ = set(et["breaks"])
    T_, inside = set(), []
    for p in twin["breaks"]:
        q = P.to_et(p, mp)
        (inside.append(p) if q is None else T_.add(q))
    toks = sorted((t for s in et["L"]["sents"] for t in s if t.upos != "PUNCT"), key=lambda t: t.start)
    ranges = []
    for es, ee, _ls, _le, vid, _op in segs:
        if ee > es:
            r0 = next((j for j, t in enumerate(toks) if t.end > es), len(toks))
            r1 = max((j for j, t in enumerate(toks) if t.start < ee), default=r0 - 1)
        else:
            r0 = _tok_index(toks, es); r1 = r0 - 1
        ranges.append((r0, r1, vid))

    def dist(pos):
        j = _tok_index(toks, pos)
        best = None
        for r0, r1, vid in ranges:
            d = 0 if r0 <= j <= r1 + 1 else min(abs(j - r0), abs(j - (r1 + 1)))
            if best is None or d < best[0]:
                best = (d, vid)
        return best or (999, None)
    out = []
    for p in sorted(E_ - T_):
        out.append((p, "ET only") + dist(p))
    for p in sorted(T_ - E_):
        out.append((p, "twin only") + dist(p))
    for p in inside:
        seg = next(s for s in segs if s[2] <= p < s[3])
        out.append((seg[0], "twin only, inside a row's span", 0, seg[4]))
    return out


def _sent_spans(sents):
    return [(min(t.start for t in s), max(t.end for t in s)) for s in sents if s]


def uncorrected(et, diffs):
    """A3: dropped corrections in an ET sentence whose twin and ET layouts differ"""
    spans = _sent_spans(et["L"]["sents"])
    bad = {i for i, (a, b) in enumerate(spans) for p, *_ in diffs if p is not None and a <= p <= b}
    out = []
    for lab, ent, why, lpos in et["L"]["dropped"]:
        if lpos is None:
            continue
        q = P.to_et(lpos, et["L"]["map"])
        if q is None:
            q = next((s[0] for s in et["L"]["segs"] if s[2] <= lpos < s[3]), None)
        si = next((i for i, (a, b) in enumerate(spans) if q is not None and a <= q <= b), None)
        if si in bad:
            out.append((lab, ent, why, si))
    return out


def r3_flags(book, cv, rows):
    """A4: a row that adds or removes a vocative, an imperative or a that-stack (compared with the twin; not recomputed)"""
    g, sp, ss, rs = _mods()
    with contextlib.redirect_stderr(io.StringIO()):
        tw = P.load_verse(book, cv, "lds")

    def feats(L):
        voc = sum(1 for s in L["sents"] for t in s if (t.deprel or "").startswith("vocative")) + len(rs.PL_VOC.findall(L["text"]))
        return {"vocative": voc, "imperative": rs.imperatives(L["sents"]), "that-stack": int(rs.stack(L["sents"]))}
    base = feats(tw)
    flags = []
    multi = len(rows) > 1
    for vid in rows:
        with contextlib.redirect_stderr(io.StringIO()):
            L = P.load_verse(book, cv, vid if multi else "et")
        f = feats(L)
        for k in base:
            if f[k] != base[k]:
                flags.append((vid, f"{'adds' if f[k] > base[k] else 'removes'} {'a ' if k != 'imperative' else 'an '}{k}"))
    return flags


def verse(book, cv, bands, variant="et", neutral=False, quiet=False):
    g, sp, ss, rs = _mods()
    tag = f"et-neutral {book} {cv}" if neutral else f"{book} {cv}"
    doc = P.read_book(book)
    e = doc["verses"][cv]
    res = {"book": book, "cv": cv, "rows": e["rows"], "bands": {}}
    for band in bands:
        tw = lay(book, cv, "lds", band, tag)
        et = lay(book, cv, variant, band, tag)
        diffs = differences(tw, et)
        res["bands"][band] = {"twin": tw, "et": et, "diffs": diffs, "uncorrected": uncorrected(et, diffs)}
    res["r3"] = r3_flags(book, cv, e["rows"])
    res["drift"] = res["bands"][bands[0]]["et"]["L"]["split_diff"]
    res["not_carried"] = dict(Counter(lab for lab, *_x in res["bands"][bands[0]]["et"]["L"]["dropped"]))
    res["holds"] = holds_naming(ss, f"{book} {cv}")
    res["pin"] = f"{book} {cv}" in g._overrides()
    return res


def candidate(res, band):
    """A1: the twin has an ATU problem, and the ET layout differs NEAR a row and is free of that problem"""
    b = res["bands"][band]
    kinds = {k for k, _w in b["twin"]["probs"]}
    if not kinds:
        return False
    if not any(d <= NEAR for _p, _s, d, _v in b["diffs"]):
        return False
    return not ({k for k, _w in b["et"]["probs"]} & kinds)


def show(res, v5):
    p = print
    p(f"{res['book']} {res['cv']}   rows {', '.join(res['rows'])}   editorial pin: {'yes' if res['pin'] else 'no'}   "
      f"holds naming the verse: {', '.join(res['holds']) or 'none'}")
    p(f"twin's sentence split differs from v0-cache's: {'YES' if res['drift'] else 'no'}   corrections not carried to the "
      f"ET parse: {res['not_carried']}")
    for vid, f in res["r3"]:
        p(f"R3 flag (A4): {vid} {f} - the register is inherited from the LDS verse, not recomputed")
    for band, b in res["bands"].items():
        p(f"\n== {band}")
        p("-- v5 (published)")
        for ln in v5:
            p("   " + ln)
        for name in ("twin", "et"):
            c = b[name]
            p(f"-- {'LDS twin' if name == 'twin' else 'ET (local display: Skousen wording)'}   problems: "
              + ("; ".join(f"{k}: {w}" for k, w in c["probs"]) or "none"))
            for ln in c["out"]:
                p("   " + ln)
            for w in c["conflicts"]:
                p(f"   engine conflict (not a problem): {w}")
            for w in c["info"]:
                p(f"   listed: {w}")
        for pos, side, d, vid in b["diffs"]:
            p(f"   break @{pos} {side}: {'NEAR' if d <= NEAR else 'FAR'} ({d} tokens from {vid})")
        for lab, ent, why, si in b["uncorrected"]:
            p(f"   uncorrected (A3): {lab} {ent}: {why} (ET sentence {si}, where twin and ET layouts differ)")
        p(f"   m141 candidate in this band (A1): {'YES' if candidate(res, band) else 'no'}")


def scan(neutral=False):
    g, sp, ss, rs = _mods()
    rows = P.rows_by_verse()
    found, counts, per_row, conflicts = [], Counter(), [], []
    for (book, cv) in sorted(rows, key=lambda k: (list(P.E.BOOKS.values()).index(k[0]), tuple(int(x) for x in k[1].split(":")))):
        res = verse(book, cv, BANDS, neutral=neutral)
        counts["verses"] += 1
        # engine conflicts (atu-method on N2): an engine bar on a break a ruled decision makes - listed apart, never a candidate
        cf = sorted({re.sub(r"^break @\d+: ", "", w) for b in BANDS for w in res["bands"][b]["twin"]["conflicts"]})
        if cf:
            conflicts.append({"ref": f"{book} {cv}", "bars": cf})
            counts["twin engine conflicts (verses)"] += 1
        if counts["verses"] % 50 == 0:
            print(f"... {counts['verses']} verses scanned ({book} {cv})", file=sys.stderr, flush=True)
        hit = [b for b in BANDS if candidate(res, b)]
        for b in BANDS:
            if res["bands"][b]["twin"]["probs"]:
                counts[f"twin has a problem ({b})"] += 1
            for k in sorted({k for k, _w in res["bands"][b]["twin"]["probs"]}):
                counts[f"twin {k} ({b})"] += 1
            if candidate(res, b):
                counts[f"candidates ({b})"] += 1
        if hit:
            kinds = sorted({k for b in hit for k, _w in res["bands"][b]["twin"]["probs"]})
            found.append({"ref": f"{book} {cv}", "bands": hit, "twin_problems": kinds,
                          "twin_reasons": sorted({re.sub(r"^break @\d+: ", "", w) for b in hit
                                                  for _k, w in res["bands"][b]["twin"]["probs"]}),
                          "rows": res["rows"],
                          "drift": res["drift"], "not_carried": res["not_carried"], "r3": [f"{v} {f}" for v, f in res["r3"]],
                          "uncorrected": sum(len(res["bands"][b]["uncorrected"]) for b in hit)})
            if len(res["rows"]) > 1:
                for vid in res["rows"]:
                    r1 = verse(book, cv, hit, variant=vid, neutral=neutral)
                    if any(candidate(r1, b) for b in hit):
                        per_row.append(f"{book} {cv} {vid}")
    counts["candidates (either band)"] = len(found)
    return found, counts, per_row, conflicts


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("book", nargs="?")
    ap.add_argument("cv", nargs="?")
    ap.add_argument("--band", default="both", choices=["oral", "silent", "both"])
    ap.add_argument("--row")
    ap.add_argument("--all-rows", action="store_true", help="Q1: the whole ET verse (all rows), parsed now, never stored")
    ap.add_argument("--neutral-tag", action="store_true")
    ap.add_argument("--scan", action="store_true")
    a = ap.parse_args()
    P.leak_check()                      # A2: refuse to run if the parse has leaked into a tracked file
    if a.scan:
        found, counts, per_row, conflicts = scan(a.neutral_tag)
        for f in found:
            print(f"{f['ref']:<18} bands {'/'.join(f['bands']):<12} twin problem {', '.join(f['twin_problems']):<22} rows "
                  f"{', '.join(f['rows'])}" + ("  SPLIT-DIFF" if f["drift"] else "") + (f"  R3: {'; '.join(f['r3'])}" if f["r3"] else "")
                  + (f"  uncorrected {f['uncorrected']}" if f["uncorrected"] else ""))
            for w in f["twin_reasons"]:
                print(f"{'':<20}twin: {w}")
        if per_row:
            print("multi-row verses whose single row qualifies alone:", ", ".join(per_row))
        print(f"engine conflicts in the twin (an engine bar on a break a ruled decision makes; not candidates): {len(conflicts)} verses")
        for c in conflicts:
            print(f"  {c['ref']:<18} " + " | ".join(c["bars"]))
        print(json.dumps(dict(counts), indent=1))
        out = P.OUT_DIR / ("scan-neutral.json" if a.neutral_tag else "scan.json")
        P.guard(P.OUT_DIR, [out])
        out.write_text(json.dumps({"counts": dict(counts), "candidates": found, "per_row": per_row,
                                   "engine_conflicts": conflicts}, indent=1), encoding="utf-8")
        P.guard(P.OUT_DIR, [out])
        return
    if not (a.book and a.cv):
        print(__doc__); sys.exit(2)
    g, sp, ss, rs = _mods()
    book = P.E._slug(a.book)
    bands = BANDS if a.band == "both" else (a.band,)
    res = verse(book, a.cv, bands, variant="all-rows" if a.all_rows else (a.row or "et"), neutral=a.neutral_tag)
    show(res, v5_lines(g, book, a.cv))


if __name__ == "__main__":
    main()
