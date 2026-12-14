"""Gold-study scorer (c): Stan's marks on a chapter vs the engine's lines, as Cohen's kappa on gaps (build plan (c), atu-method
2-evidence/gold-study-build-plan-2026-12-13.md; w304 (1)(a): a test chapter is scored once, against the engine at a commit that
predates the chapter's opening, with the commit recorded).

    py -3 -I gold_study_score.py --calibrate
    py -3 -I gold_study_score.py --gold <private gold-study folder> --data <page folder> --run <export>/_runs/base/oral
                           --chapter "1 Ne 2" --engine-commit 15da9d2 --derivation "<how the commit was chosen>"
                           [--expect-opened <ISO time>] [--repo <readers-bofm>] [--engine-python <exe>] [--atu-method <dir>]
    (holds is derived from the run's env file; see load_env)

The score runs at the FREEZE (wiki 49431f7: "closes" in w304 (1)(a) is the freeze). It refuses a chapter with no
S.sections entry, a missing frozen file, a frozen file with no recorded SHA-256 or one that does not match, a state whose
clock offset is not 0, or a state whose data version is not the page data's (2). A TEST chapter is scored at its first
freeze: the version-1 frozen file of pass 1, found in S.sections or, after a re-freeze, in S.sectionsOld (v1 stays on disk
and its section keeps its SHA-256); any other pass, no single v1 section, or a verse not lined blind is refused.

What it reads, inside this process only (no mark, verse key, word or line is ever printed or written for a test chapter):
  - Stan's marks, from the frozen file <gold>/frozen/<slug>-v<N>.json (the binding artifact, never overwritten):
    BLIND marks (records[ref].blind, committed before anything was revealed - the held-out measure) and FROZEN marks
    (gold[ref], what binds). {gap: "b" break | "u" unsure}; no mark is no break; gap k sits before word k; a key outside
    1 .. n-1 is ignored.
  - "awaits more" (a line Stan marked as not complete): for BLIND, records[ref].blindComplete (locked at commit, wiki
    fc03493), indexed against the blind marks' lines; for FROZEN, records[ref].complete, indexed against the final lines
    (revised, else blind) - the page re-keys it by where each line ends whenever a break is added or removed (wiki
    0b153e7). A record whose blindComplete was backfilled is scored and the file says so.
  - the opening time: the earliest records[ref].opened in the frozen file (page now(), so the clock offset must be 0). The
    engine commit must predate it (w304).
  - the words: the page's data files (data-1ne1.js and the chapters.js list), and S.dataVersion must be 2.
  - the engine's lines: the run's oral output, *-v5.txt ("c:v" then the verse's lines). The run must sit in an export whose
    MEASURE-MANIFEST.json (at run/../../..) names a commit that starts with --engine-commit. A verse's engine breaks are mapped
    to gaps by aligning non-space characters (a cut whose rest of the page word is only dashes maps to the next gap); a verse
    that does not align is refused.
  - the input guard's log, run/../input-guard.txt: its "V0 protected" rows for the chapter in the run's band (the verses the
    pins, ud-fold and switch-gate holds keep from the guard). Counts only.

Readings (wiki's call, 2026-12-13): the HEADLINE is blind kappa with every non-unsure gap scored as Stan marked it (his
awaits gaps as his breaks: "as_marked"). Beside it, labeled: "w305_join_unfiltered" (awaits gaps scored as joins; w305's
"nothing between" filter is not built) and "awaits_excluded". Unsure gaps are out of every reading. Per reading, for blind
and frozen: n_gaps, n_unsure, n_awaits, the 2x2 counts, agree, kappa, se_analytic (Cohen 1960), se_jackknife_verse
(delete-one-verse), precision, recall, F1 (Stan's breaks as the reference). Kappa is undefined (null) when chance agreement
is 1. The reading-voice column: n awaits gaps and how many the engine breaks.

What it writes: <gold>/backend/scores/<chapter>/<full commit>-holds-<on|off>.json, aggregates only, created exclusively
(O_EXCL): a duplicate of (chapter, commit, holds) is refused, a different commit or holds setting is not. With it: engine
commit, the manifest's fields, the edition flags' SHA-256 at the commit, the engine output's and the chapter data file's
SHA-256, the scorer's own SHA-256, guard_protected_verses / guard_protected_sites, the route probe and the status from it
("unheld in practice" when no verse of the chapter moves with every verse-named route emptied, else "provisional"), the
w304 role (from the commit: the last commit on main before the opening, holds on, is the one score), the in-sample count
and its warning (a diagnostic beside the headline), the in-sample kappas over the verses named in seam_sim's source at the
engine commit and over the unnamed ones (diagnostics; the split comes from the source alone, independent of the marks;
the Stan-cited subset as a count only; in a test chapter a subset under 5 verses is suppressed), awaits_filter, and the
opening time. A test chapter at any commit other than its w304 commit is refused unless --comparison is given.

Calibration (runs first, every time; the script refuses to score if it fails) - see calibrate(): each check prints.
"""
import argparse, hashlib, json, math, os, random, re, subprocess, sys, tempfile, time
from datetime import datetime, timezone
from pathlib import Path

STATE = "gold-study-state.json"
DATA_VERSION = 2
SUBSET_MIN = 5          # a test chapter's in-sample subset under this many verses is suppressed
# page book name -> (v5 file stem, the engine's verse-key book slug)
BOOK = {"1 Ne": ("1_nephi", "1nephi"), "2 Ne": ("2_nephi", "2nephi"), "Jacob": ("jacob", "jacob"), "Enos": ("enos", "enos"),
        "Jarom": ("jarom", "jarom"), "Omni": ("omni", "omni"), "W of M": ("words_of_mormon", "words-of-mormon"),
        "Mosiah": ("mosiah", "mosiah"), "Alma": ("alma", "alma"), "Hel": ("helaman", "helaman"),
        "3 Ne": ("3_nephi", "3nephi"), "4 Ne": ("4_nephi", "4nephi"), "Morm": ("mormon", "mormon"),
        "Ether": ("ether", "ether"), "Moro": ("moroni", "moroni")}
REF_LINE = re.compile(r"^\d+:\d+$")
READINGS = ("as_marked", "w305_join_unfiltered", "awaits_excluded")
HEADLINE = "blind.as_marked.kappa"


class Refused(Exception):
    pass


def chapter_of(ref):
    return ref.rsplit(":", 1)[0]


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


# ---- statistics -------------------------------------------------------------------------------------------------------

def kappa(pairs):
    """Cohen's kappa over (stan, engine) 0/1 pairs, with its large-sample standard error (Cohen 1960). Undefined (None, None)
    when chance agreement is 1."""
    n = len(pairs)
    if n == 0:
        raise Refused("no gaps to score")
    po = sum(1 for a, b in pairs if a == b) / n
    pa, pb = sum(a for a, _ in pairs) / n, sum(b for _, b in pairs) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    if pe >= 1:
        return None, None, po
    k = (po - pe) / (1 - pe)
    se = math.sqrt(po * (1 - po) / (n * (1 - pe) ** 2))
    return k, se, po


def jackknife_se(by_verse):
    """Delete-one-verse jackknife standard error of the pooled kappa. by_verse: list of pair lists (verses with no pair
    dropped). None if fewer than 2 verses or any leave-one-out kappa is undefined."""
    vs = [p for p in by_verse if p]
    n = len(vs)
    if n < 2:
        return None
    ks = []
    for i in range(n):
        rest = [x for j, p in enumerate(vs) if j != i for x in p]
        if not rest:
            return None
        k = kappa(rest)[0]
        if k is None:
            return None
        ks.append(k)
    m = sum(ks) / n
    return math.sqrt((n - 1) / n * sum((k - m) ** 2 for k in ks))


def prf(bb, bj, jb):
    """Precision, recall, F1 with Stan's breaks as the reference: bb both break, bj Stan break / engine join, jb Stan join /
    engine break. None where a denominator is 0."""
    p = bb / (bb + jb) if bb + jb else None
    r = bb / (bb + bj) if bb + bj else None
    f = 2 * p * r / (p + r) if p is not None and r is not None and p + r else None
    return p, r, f


def r4(x):
    return None if x is None else round(x, 4)


# ---- gaps -------------------------------------------------------------------------------------------------------------

def gaps_of(words, cuts):
    """Map character offsets (in the non-space stream) at which the engine breaks onto gap indices of `words`. A cut inside
    page word k whose rest of that word is only dashes maps to gap k+1 (1 Ne 21:5 "him--"); any other cut inside a word is
    refused."""
    bound, starts, acc = {}, [], 0
    toks = [re.sub(r"\s", "", w) for w in words]
    for k, w in enumerate(toks):
        if k > 0:
            bound[acc] = k
        starts.append(acc)
        acc += len(w)
    out = set()
    for c in cuts:
        if c in bound:
            out.add(bound[c]); continue
        k = max(i for i, s in enumerate(starts) if s <= c)
        rest = toks[k][c - starts[k]:]
        if rest and set(rest) <= {"-", "—", "–"} and k + 1 < len(words):
            out.add(k + 1); continue
        raise Refused("an engine break falls inside a page word")
    return out


def engine_gaps(words, lines):
    stream_w = "".join(re.sub(r"\s", "", w) for w in words)
    stream_e = "".join(re.sub(r"\s", "", l) for l in lines)
    if stream_w != stream_e:
        raise Refused("a verse's engine text does not align with the page's words")
    cuts, acc = [], 0
    for l in lines[:-1]:
        acc += len(re.sub(r"\s", "", l)); cuts.append(acc)
    return gaps_of(words, cuts)


def clean(marks, n):
    """Keep gap marks 1 .. n-1 only (gap 0 and out-of-range keys are ignored)."""
    out = {}
    for k, x in (marks or {}).items():
        try:
            g = int(k)
        except (TypeError, ValueError):
            continue
        if 1 <= g < n:
            out[g] = x
    return out


def awaits_gaps(marks, complete, n):
    """Gaps that end a line marked "awaits more": complete[j] == "n" names line j of `marks`' lines, which ends at the j-th
    break (prototype.html linesOf / awaitingBreaks). Returned as gap positions."""
    ends = dict(enumerate(sorted(g for g, x in clean(marks, n).items() if x == "b")))
    out = set()
    for j, x in (complete or {}).items():
        try:
            j = int(j)
        except (TypeError, ValueError):
            continue
        if x == "n" and j in ends:
            out.add(ends[j])
    return out


def unmarked_lines(marks, complete, n):
    """Lines of `marks` (breaks + 1) that carry no completeness mark ("y" or "n") in `complete`."""
    nl = sum(1 for x in clean(marks, n).values() if x == "b") + 1
    c = {str(k): x for k, x in (complete or {}).items()}
    return sum(1 for j in range(nl) if c.get(str(j)) not in ("y", "n"))


def verse_gaps(words, marks, awaits, eng):
    """Per gap of one verse: (stan 0/1, engine 0/1, kind), kind "u" unsure, "a" a break of this mark set at an awaits gap,
    "" otherwise."""
    m = clean(marks, len(words))
    out = []
    for k in range(1, len(words)):
        x = m.get(k)
        out.append((1 if x == "b" else 0, 1 if k in eng else 0,
                    "u" if x == "u" else ("a" if (x == "b" and k in awaits) else "")))
    return out


def reading_pairs(vg, reading):
    if reading == "as_marked":
        return [(s, e) for s, e, kd in vg if kd != "u"]
    if reading == "w305_join_unfiltered":
        return [((0 if kd == "a" else s), e) for s, e, kd in vg if kd != "u"]
    if reading == "awaits_excluded":
        return [(s, e) for s, e, kd in vg if kd == ""]
    raise ValueError(reading)


def tally(by_verse):
    """by_verse: list of verse_gaps lists. Every reading, with raw counts."""
    flat = [g for vg in by_verse for g in vg]
    uns = [e for _, e, kd in flat if kd == "u"]
    aw = [e for _, e, kd in flat if kd == "a"]
    res = {"n_unsure": len(uns), "unsure_engine_break": sum(uns), "unsure_engine_join": len(uns) - sum(uns),
           "n_awaits": len(aw), "awaits_engine_break": sum(aw), "readings": {}}
    for rd in READINGS:
        bv = [reading_pairs(vg, rd) for vg in by_verse]
        pairs = [p for v in bv for p in v]
        k, se, po = kappa(pairs)
        bb = sum(1 for s, e in pairs if s and e); bj = sum(1 for s, e in pairs if s and not e)
        jb = sum(1 for s, e in pairs if not s and e); jj = sum(1 for s, e in pairs if not s and not e)
        p, r, f = prf(bb, bj, jb)
        res["readings"][rd] = {"n_gaps": len(pairs), "n_unsure": len(uns), "n_awaits": len(aw),
                               "stan_break_engine_break": bb, "stan_break_engine_join": bj,
                               "stan_join_engine_break": jb, "stan_join_engine_join": jj,
                               "agree": r4(po), "kappa": r4(k), "se_analytic": r4(se), "se_jackknife_verse": r4(jackknife_se(bv)),
                               "precision": r4(p), "recall": r4(r), "f1": r4(f)}
    return res


# ---- the chapter ------------------------------------------------------------------------------------------------------

def score_chapter(S, data, engine_lines, chapter, frozen, per_verse=False, named=None):
    """Score at the FREEZE. `frozen` is the parsed frozen file; both mark sets come from it. Aggregates only. `named`:
    (verse numbers named in seam_sim's source at the engine commit, comment-only included; those cited with Stan),
    computed from the source alone - after the frozen file is loaded, but independent of the marks - giving the in-sample
    diagnostic kappas over the named and the unnamed verses (wiki, w25 lane, 2026-12-13), counts only for the Stan-cited
    subset; in a test chapter a subset of under SUBSET_MIN verses is suppressed."""
    if (S.get("clockOffset") or 0) != 0:
        raise Refused("the page clock offset is not 0: opening and commit times are not wall-clock")
    split = (S.get("split") or {}).get(chapter)
    if per_verse and split != "dev":
        raise Refused("per-verse output is refused for a test chapter (or a chapter of unknown split)")
    refs = [r for r in data if chapter_of(r) == chapter]
    recs, gold = frozen.get("records") or {}, frozen.get("gold") or {}
    if not refs or any(not ((recs.get(r) or {}).get("committed")) or r not in gold for r in refs):
        raise Refused("the frozen record does not cover every verse of the chapter")
    if split == "test":
        if frozen.get("pass") != 1 or frozen.get("version") != 1:
            raise Refused("a test chapter is scored only on its first freeze of its first pass")
        if any((recs[r].get("mode") or "") != "blind" for r in refs):
            raise Refused("a test chapter has a verse not lined blind")
    vb_all, vf_all, per = [], [], {}
    n_backfilled, n_unmarked = 0, [0, 0]
    for r in refs:
        if r not in engine_lines:
            raise Refused("a verse has no engine lines in the run")
        words, rec = data[r]["words"], recs[r]
        n = len(words)
        eng = engine_gaps(words, engine_lines[r])
        if "blindComplete" not in rec:
            raise Refused("a committed record has no blindComplete (the page's lock at commit)")
        if rec.get("blindCompleteBackfilled"):
            n_backfilled += 1
        blind = rec.get("blind") or {}
        # the page re-keys completeness by where each line ends whenever a break is added or removed (wiki 0b153e7):
        # blindComplete indexes the blind lines, complete the final lines (revised, else blind)
        aw_b = awaits_gaps(blind, rec.get("blindComplete"), n)
        aw_f = awaits_gaps(rec.get("revised") or blind, rec.get("complete"), n)
        # lines with no completeness mark (the page refuses a commit without one since atu-nlp-wiki 173fd5f; a dev verse
        # committed before it may lack them): their gaps score as not awaits; a test chapter must have every blind line marked
        ub_, uf_ = unmarked_lines(blind, rec.get("blindComplete"), n), unmarked_lines(rec.get("revised") or blind,
                                                                                    rec.get("complete"), n)
        if split == "test" and ub_:
            raise Refused("a test verse has a line with no blind completeness mark")
        n_unmarked[0] += ub_; n_unmarked[1] += uf_
        vb = verse_gaps(words, blind, aw_b, eng)
        vb_all.append(vb)
        vf_all.append(verse_gaps(words, gold[r] or {}, aw_f, eng))
        if per_verse:
            p_ = reading_pairs(vb, "as_marked")
            per[r] = kappa(p_)[0] if p_ else None
    res = {"chapter": chapter, "split": split, "frozen_version": frozen.get("version"), "frozen_pass": frozen.get("pass"),
           "n_verses": len(refs), "n_correct_mode_verses": sum(1 for r in refs if recs[r].get("mode") == "correct"),
           "blind_complete": (f"backfilled ({n_backfilled} of {len(refs)} verses: committed before the lock; nothing shows "
                              f"whether an awaits mark changed after the reveal)") if n_backfilled else "locked at commit",
           "blind": tally(vb_all), "frozen": tally(vf_all), "awaits_filter": "none (w305 filter not built)"}
    res["blind"]["n_unmarked_lines"], res["frozen"]["n_unmarked_lines"] = n_unmarked
    res["headline"] = {"statistic": HEADLINE, "kappa": res["blind"]["readings"]["as_marked"]["kappa"],
                       "beside": {"w305 join, unfiltered (filter not built)": "blind.readings.w305_join_unfiltered",
                                  "awaits excluded": "blind.readings.awaits_excluded"}}
    if named is not None:
        nm, st = named
        vn = [int(r.rsplit(":", 1)[1]) for r in refs]

        def safe_tally(bv):             # an empty subset is reported, never a refusal of the whole score
            try:
                return tally(bv)
            except Refused:
                return {"readings": None, "note": "no scorable gap in this subset"}
        def sub(keep):
            n_ = sum(1 for v in vn if keep(v))
            if split == "test" and n_ < SUBSET_MIN:
                # a test chapter's subset of under 5 verses would come close to printing one verse's kappa (atu-method)
                return {"n_verses": n_, "suppressed": f"under {SUBSET_MIN} verses in a test chapter"}
            return {"n_verses": n_, "blind": safe_tally([g for g, v in zip(vb_all, vn) if keep(v)]),
                    "frozen": safe_tally([g for g, v in zip(vf_all, vn) if keep(v)])}
        res["in_sample"] = {"label": "diagnostic, not a correction; the headline stays all verses",
                            "named": "anywhere in seam_sim's source at the engine commit, comment-only included",
                            "named_verses": sub(lambda v: v in nm), "unnamed_verses": sub(lambda v: v not in nm),
                            "stan_cited": {"n_verses": sum(1 for v in vn if v in st), "kappa": "not computed (counts only)"}}
    return (res, per) if per_verse else res


def opened_of(frozen, refs):
    """The chapter's opening: the earliest records[ref].opened (page now(), ms since the epoch), as a UTC datetime."""
    ts = [(frozen.get("records") or {}).get(r, {}).get("opened") for r in refs]
    if not ts or any(not isinstance(t, (int, float)) for t in ts):
        raise Refused("a verse record has no opening time")
    return datetime.fromtimestamp(min(ts) / 1000, tz=timezone.utc)


def frozen_section(S, chapter):
    """The section to score. A TEST chapter is scored at its first freeze (w304): the version-1 section of pass 1, found in
    S.sections or, after a re-freeze, in S.sectionsOld (doFreeze moves the old section object there unchanged, with its
    file and SHA-256). A dev chapter: the current section."""
    cur = (S.get("sections") or {}).get(chapter)
    if not cur:
        raise Refused("the chapter is not frozen: a test chapter is scored at its freeze (w304 (1)(a), wiki 49431f7)")
    if (S.get("split") or {}).get(chapter) != "test":
        return cur
    v1 = [s for s in [cur] + list((S.get("sectionsOld") or {}).get(chapter) or []) if s and s.get("version") == 1]
    if len(v1) != 1:
        raise Refused("the state keeps no single version-1 section for the test chapter")
    if v1[0].get("pass") != 1:
        raise Refused("a test chapter is scored only on pass 1")
    return v1[0]


def load_frozen(gold, S, chapter):
    """The chapter's frozen file and its section, checked against the state: the section (frozen_section) must name its
    file and record a SHA-256, and the file's SHA-256 must match it."""
    sec = frozen_section(S, chapter)
    if not sec.get("file"):
        raise Refused("the freeze wrote no frozen file")
    if not sec.get("sha256"):
        raise Refused("the state records no SHA-256 for the frozen file")
    f = Path(gold) / "frozen" / sec["file"]
    if not f.exists():
        raise Refused("the frozen file is missing")
    body = f.read_bytes()
    if sha256_bytes(body) != sec["sha256"]:
        raise Refused("the frozen file's SHA-256 does not match the state")
    fr = json.loads(body.decode("utf-8"))
    if fr.get("chapter") != chapter or fr.get("version") != sec.get("version") or fr.get("pass") != sec.get("pass"):
        raise Refused("the frozen file is not the section's freeze")
    return fr, sec


def load_data(folder):
    """The page's data: data-1ne1.js (loaded by the page directly) and every file chapters.js lists. Returns (data,
    file_of ref)."""
    folder = Path(folder)
    names = ["data-1ne1.js"]
    cj = folder / "chapters.js"
    if cj.exists():
        m = re.search(r"GOLD_FILES\s*=\s*(\[.*?\])", cj.read_text(encoding="utf-8"), re.S)
        if not m:
            raise Refused("chapters.js has no GOLD_FILES list")
        names += json.loads(m.group(1))
    data, file_of = {}, {}
    for nm in names:
        f = folder / nm
        if not f.exists():
            raise Refused(f"a listed data file is missing")
        m = re.search(r"(?:=|\(\.\.\.)\s*(\[.*\])", f.read_text(encoding="utf-8"), re.S)
        for v in json.loads(m.group(1)):
            data[v["ref"]] = v; file_of[v["ref"]] = f
    return data, file_of


def load_engine(run, chapter):
    book, ch = chapter.rsplit(" ", 1)
    if book not in BOOK:
        raise Refused("unknown book")
    f = next(iter(Path(run).glob(f"*-{BOOK[book][0]}-2020-sb-v5.txt")), None)
    if f is None:
        raise Refused("no engine file for the book in the run folder")
    out, cur = {}, None
    for ln in f.read_text(encoding="utf-8").splitlines():
        s = ln.strip()
        if REF_LINE.match(s):
            cur = f"{book} {s}" if s.split(":")[0] == ch else None
            if cur:
                out[cur] = []
        elif s and cur:
            out[cur].append(s)
    return out, f


def load_manifest(run, engine_commit):
    """The export's MEASURE-MANIFEST.json at run/../../.. (<export>/_runs/<name>/<band>); its commit must start with
    --engine-commit (7+ hex)."""
    if not re.fullmatch(r"[0-9a-f]{7,40}", engine_commit or ""):
        raise Refused("--engine-commit must be 7 to 40 hex digits")
    run = Path(run).resolve()
    if len(run.parents) < 3:
        raise Refused("the run is not inside an export (<export>/_runs/<name>/<band>)")
    mf = run.parents[2] / "MEASURE-MANIFEST.json"
    if not mf.exists():
        raise Refused("the run has no MEASURE-MANIFEST.json at its export root")
    m = json.loads(mf.read_text(encoding="utf-8"))
    if not str(m.get("commit", "")).startswith(engine_commit):
        raise Refused("the run's manifest names a different commit than --engine-commit")
    return m, mf


def guard_exposure(run, chapter):
    """The input guard's "V0 protected" rows for the chapter in the run's band, from run/../input-guard.txt."""
    run = Path(run)
    gf = run.parent / "input-guard.txt"
    if not gf.exists():
        raise Refused("the run has no input-guard.txt beside its band folder: guard exposure unknown")
    book, ch = chapter.rsplit(" ", 1)
    pre = f"{BOOK[book][1]} {ch}:"
    rows = [l.rstrip("\n").split("\t") for l in gf.read_text(encoding="utf-8").splitlines() if l.strip()]
    hit = [r for r in rows if len(r) > 4 and r[0].startswith(pre) and r[1] == run.name and r[4].startswith("V0 protected")]
    return {"guard_protected_verses": len({r[0] for r in hit}), "guard_protected_sites": len(hit),
            "guard_log_sha256": sha256_bytes(gf.read_bytes())}


def _route_probe_child(export, run, chapters):
    """Runs in the ENGINE's interpreter (the export's seam_sim, the run's env). For each chapter [book slug, v5 file stem,
    chapter]: lay every verse out (oral) as the run did, check it reproduces the run's file, then empty every verse-named
    route - Stan's overrides (STAN_OV_VERSES), every *_HELD set / dict, the input guard's protections, the pins file - lay
    out again, and count what moves. Prints one JSON line, counts only (atu-method's route probe, method lens 2026-12-13)."""
    import contextlib, io
    E = Path(export)
    sys.path.insert(0, str(E / "5-machinery/scripts"))
    sys.argv = ["seam_sim.py", "x"]          # import only; main() is not called
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        import seam_sim as ss
    books, todo = {}, []
    for slug, stem, ch in chapters:
        if slug not in books:
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                pub, p = ss.sp.published(slug), ss.g.parse_book(slug)
                ss.apply_a61(slug, p)
            books[slug] = (pub, p)
        for c_ in (sorted({cv[0] for cv in books[slug][0]}) if ch == "*" else [ch]):
            todo.append((slug, stem, c_, sorted(cv for cv in books[slug][0] if cv[0] == c_)))

    def lay(slug, vs):
        pub, p = books[slug]
        out = {}
        for cv in vs:
            ss.CURRENT_VERSE = ss.sp.VERSE_TAG = f"{slug} {cv[0]}:{cv[1]}"
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                o = ss.simulate(list(pub[cv]), p.get(cv, []), "oral")
            out[cv] = [x.strip() for x in (o[0] if isinstance(o, tuple) else o)]
        ss.CURRENT_VERSE = None
        return out

    def run_file(stem, ch):
        f = next(iter(Path(run).glob(f"*-{stem}-2020-sb-v5.txt")))
        out, cur = {}, None
        for ln in f.read_text(encoding="utf-8").splitlines():
            s = ln.strip()
            if REF_LINE.match(s):
                c, v = map(int, s.split(":")); cur = (c, v) if c == ch else None
                if cur:
                    out[cur] = []
            elif s and cur:
                out[cur].append(s)
        return out
    A = {(slug, ch): lay(slug, vs) for slug, stem, ch, vs in todo}
    named = 0
    ss.STAN_OV_VERSES = type(ss.STAN_OV_VERSES)()
    # G4 / method lens 3 (fa11e07): every module-level container whose name CONTAINS "HELD" (BP_HELD_NO_G7,
    # SPEECH_ADJ_HELD_BAND as well as the *_HELD sets), and the verse-named review sets the lens listed
    review_ = {"W96_NONRESTRICTIVE", "W93_BOUND", "W147_EXTENT_REVIEW", "W108B_REVIEW_NAMED"}
    for n, x in list(vars(ss).items()):
        if ("HELD" in n or n in review_) and isinstance(x, (set, dict, list, frozenset, tuple)) and x:
            named += 1
            if isinstance(x, (set, dict, list)):
                x.clear()
            else:
                setattr(ss, n, type(x)())
    prot = ss._guard_protections()
    for k in prot:
        prot[k] = set()
    # overrides.json enters at the generator (v4-assembled, ss.sp.published's input), upstream of the engine: it is not
    # emptied here; its entries on the chapter's verses are counted and the status names them
    ovf = E / "data/text-files/v4-editorial/overrides.json"
    ov = set(json.loads(ovf.read_text(encoding="utf-8"))) if ovf.exists() else set()
    with tempfile.TemporaryDirectory() as td:
        pf = Path(td) / "final-pins.json"; pf.write_text('{"pins": {}}', encoding="utf-8")
        ss._PINS_FILE = pf
        B = {(slug, ch): lay(slug, vs) for slug, stem, ch, vs in todo}
    cut = lambda L: {sum(len(x.replace(" ", "")) for x in L[:i + 1]) for i in range(len(L) - 1)}
    res = {}
    for slug, stem, ch, vs in todo:
        a, b, rf = A[(slug, ch)], B[(slug, ch)], run_file(stem, ch)
        ch_ = [cv for cv in vs if a[cv] != b[cv]]
        res[f"{slug} {ch}"] = {"n_verses": len(vs), "reproduce_run": sum(1 for cv in vs if a[cv] == rf.get(cv)),
                               "verses_changed": len(ch_), "breaks_moved": sum(len(cut(a[cv]) ^ cut(b[cv])) for cv in ch_),
                               "held_names_emptied": named,
                               "overrides_upstream": sum(1 for cv in vs if f"{slug} {cv[0]}:{cv[1]}" in ov)}
    print("ROUTE-PROBE " + json.dumps(res, sort_keys=True))


def safe_out(gold, chapter, commit, holds):
    if holds not in ("on", "off"):
        raise Refused("--holds must be on or off")
    if not re.fullmatch(r"[0-9a-f]{40}", commit or ""):
        raise Refused("the output is keyed by the full 40-digit commit")
    gold = Path(gold).resolve()
    p = (gold / "backend" / "scores" / chapter / f"{commit}-holds-{holds}.json").resolve()
    if gold not in p.parents:
        raise Refused("the output path is outside the gold folder")
    return p


def write_excl(path, text):
    """Atomic and exclusive: the whole text goes to a temporary file in the same folder, which is then hard-linked to the
    final name (os.link fails if the name exists) - a partial file never appears under the final name, and an existing
    (chapter, commit, holds) score is refused, never replaced. The temporary file is removed either way."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tmp-score-")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(text.encode("utf-8"))
            f.flush(); os.fsync(f.fileno())
        try:
            os.link(tmp, path)
        except FileExistsError:
            raise Refused("a score for this chapter, commit and holds setting already exists (w304 (1)(a): scored once)")
        except OSError as e:
            raise Refused(f"the score folder's filesystem refused a hard link ({e.__class__.__name__}); nothing written")
    finally:
        try:
            os.unlink(tmp)
        except OSError:
            pass


def load_env(run, repo, commit):
    """The run's env file, <export>/_runs/<run>.env.json, written by atu-method's runner: its "run" must name the run
    folder; a SEAM_ / BOFM_ / A1_ value that differs from the commit's shipped flag is refused (as publish refuses
    edition_flags.overrides()); a holds or pins switch the scorer does not know is refused. --holds is DERIVED: no holds-off
    switch exists at the engine commits scored so far, so "on" unless one is named (then refused until it is known)."""
    run = Path(run).resolve()
    name = run.parent.name
    ef = run.parents[1] / f"{name}.env.json"
    if not ef.exists():
        raise Refused("the run has no <run>.env.json beside it")
    env = json.loads(ef.read_text(encoding="utf-8"))
    shipped = json.loads(subprocess.run(["git", "-C", repo, "show", f"{commit}:5-machinery/scripts/edition-flags.json"],
                                        capture_output=True, check=True).stdout.decode("utf-8")).get("flags", {})
    holds = env_check(env, name, shipped)
    log = run.parents[1] / f"{name}.log"
    if not log.exists():
        raise Refused("the run has no <run>.log beside it")
    return env, ef, log, holds


def env_check(env, name, shipped):
    """load_env's tests on the parsed env file; returns the derived holds setting."""
    if env.get("run") != name:
        raise Refused("the env file names a different run")
    flags = env.get("flags") or {}
    if any(not k.startswith(("SEAM_", "BOFM_", "A1_")) for k in flags):
        raise Refused("the env file holds a flag outside SEAM_ / BOFM_ / A1_")
    # G1 / G2 (correctness lens, fa11e07): every flag the env sets must be a shipped flag at the engine commit with the
    # same value - an unshipped switch turned on (SEAM_W108B=1) or a holds switch under another name (SEAM_M119_HELD_OFF)
    # is a different engine from the commit's edition, refused
    if any(k not in shipped or str(v) != str(shipped[k]) for k, v in flags.items()):
        raise Refused("the run's env sets a flag that is not the commit's shipped flag with the same value")
    if any(("HOLD" in k or "HELD" in k or "PIN" in k) for k in flags):
        raise Refused("the env names a holds / pins switch the scorer does not know")
    return "on"


def route_check(res, key):
    """The route probe's result, calibrated: every probed chapter must reproduce the run's own lines (the probe IS the run,
    routes in place), and some chapter must move when every verse-named route is emptied (the emptying acts: the
    must-find); the target's counts then give the status - 0 verses changed is "unheld in practice"."""
    if key not in res:
        raise Refused("the route probe did not lay out the chapter")
    if any(v["reproduce_run"] != v["n_verses"] for v in res.values()):
        raise Refused("route probe calibration: the probe does not reproduce the run's lines")
    if not any(v["verses_changed"] for v in res.values()):
        raise Refused("route probe calibration: no probed chapter moves with every verse-named route emptied (must-find)")
    t = res[key]
    rp = {"chapter_verses": t["n_verses"], "verses_changed": t["verses_changed"], "breaks_moved": t["breaks_moved"],
          "chapters_probed": len(res), "chapters_moving": sum(1 for v in res.values() if v["verses_changed"]),
          "held_names_emptied": t["held_names_emptied"], "overrides_upstream": t.get("overrides_upstream", 0)}
    what = ("the pins file, Stan's engine overrides, the guard's protections, every container named *HELD* and the "
            "verse-named review sets emptied")
    status = ("unheld in practice (route probe: 0 of {0} verses change, 0 breaks move with {1})".format(t["n_verses"], what)
              if not t["verses_changed"] else
              "provisional (route probe: {0} of {1} verses change, {2} breaks move with {3})"
              .format(t["verses_changed"], t["n_verses"], t["breaks_moved"], what))
    if rp["overrides_upstream"]:
        status += "; {0} of {1} verses carry a generator override (overrides.json, upstream of the engine, not emptied)" \
            .format(rp["overrides_upstream"], t["n_verses"])
    return rp, status


def route_probe(export, run, chapter, env, engine_python, atu):
    """Run _route_probe_child in the engine's interpreter under the run's env (flags and python env from the env file,
    every other SEAM_ / BOFM_ / A1_ / DUMP_ variable removed): the target's whole book, plus 1 Nephi when the book differs."""
    book, ch = chapter.rsplit(" ", 1)
    stem, slug = BOOK[book]
    chs = [[slug, stem, "*"]] + ([["1nephi", "1_nephi", "*"]] if slug != "1nephi" else [])
    e = {k: v for k, v in os.environ.items() if not k.startswith(("SEAM_", "BOFM_", "A1_", "DUMP_"))}
    e.update({k: str(v) for k, v in (env.get("python_env") or {}).items()})
    e.update({k: str(v) for k, v in (env.get("flags") or {}).items()})
    e["PYTHONPATH"] = atu
    r = subprocess.run([engine_python, "-B", "-s", "-P", str(Path(__file__).resolve()), "--route-probe-child", str(export),
                        str(run), json.dumps(chs)], env=e, capture_output=True, text=True, encoding="utf-8")
    line = [l for l in r.stdout.splitlines() if l.startswith("ROUTE-PROBE ")]
    if r.returncode or not line:
        raise Refused(f"the route probe failed (exit {r.returncode})")
    return route_check(json.loads(line[-1][len("ROUTE-PROBE "):]), f"{slug} {int(ch)}")


def w304_commit(repo, opened_iso):
    """The w304 engine: the last commit on main before the chapter's opening (method lens, fa11e07)."""
    return subprocess.run(["git", "-C", repo, "rev-list", "-1", f"--before={opened_iso}", "main"], capture_output=True,
                          text=True, check=True).stdout.strip()


def w304_role(full, w304c, split, holds):
    """The role follows the commit, not the file order (method lens, fa11e07): a test chapter's w304 score is the one at
    the last commit before its opening with holds on; the same commit with holds off is the w304 headline's recompute,
    never a second score (wiki 49431f7 reading (3)); any other pre-open commit is a comparison. Dev chapters: dev."""
    if split != "test":
        return False, "dev"
    if full == w304c:
        return (True, "w304 (the chapter's one score)") if holds == "on" else \
            (False, "w304 headline recompute (holds off)")
    return False, "comparison: another pre-open engine against the same v1"


def comparison_refused(split, full, w304c, comparison):
    """A test chapter at a commit other than its w304 commit is a comparison: refused unless --comparison is given."""
    if split == "test" and full != w304c and not comparison:
        raise Refused("this commit is not the test chapter's w304 commit (the last before its opening); pass "
                      "--comparison for a paired comparison")


def named_sets(src, book, ch):
    """The verse numbers behind named_verses: (named in code, named in a comment, cited with Stan). Used inside this
    process only (the subset kappas); never written - a test chapter's output names no verse."""
    slug = BOOK[book][1]
    pats = [rf'"{re.escape(slug)}",\s*\({ch},\s*(\d+)\)', rf"\b{re.escape(slug)} {ch}:(\d+)",
            rf"\b{re.escape(book)} {ch}:(\d+)"]
    code, comment, stan = set(), set(), set()
    for line in src.splitlines():
        h = line.find("#")
        for p_ in pats:
            for m in re.finditer(p_, line):
                v = int(m.group(1))
                (comment if 0 <= h < m.start() else code).add(v)
                if "Stan" in line:
                    stan.add(v)
    return code, comment, stan


def named_verses(src, book, ch):
    """In-sample diagnostic (w314 (3)) over seam_sim's source text: the chapter's verses named as "slug", (c, v) /
    "slug c:v" / "Book c:v". A verse is named in code when any match is not after a '#' on its line (asserts, fixtures,
    strings), comment-only otherwise; it cites Stan when a matching line contains "Stan". Source-text counts, approximate;
    the Stan test is a heuristic."""
    code, comment, stan = named_sets(src, book, ch)
    named = code | comment
    return {"named": len(named), "named_in_code": len(code), "comment_only": len(comment - code),
            "cites_stan": len(stan), "method": "seam_sim source text at the engine commit; approximate; the Stan "
                                               "citation is a heuristic (a matching line contains 'Stan')"}


def calib_named_verses(repo, commit, chapter):
    """(counts, (code, comment, stan) sets) from seam_sim's source at the commit - read before any mark (wiki, w25 lane)."""
    book, ch = chapter.rsplit(" ", 1)
    src = subprocess.run(["git", "-C", repo, "show", f"{commit}:5-machinery/scripts/seam_sim.py"], capture_output=True,
                         check=True).stdout.decode("utf-8")
    return named_verses(src, book, ch), named_sets(src, book, ch)


def in_sample_warning(nv, n_verses, unheld):
    """The label beside the headline (method lens, fa11e07) - a diagnostic, not a correction. Its last clause states the
    route probe's result, so it is only said when the probe found the chapter unheld."""
    return (f"In-sample warning: {nv['named']} of {n_verses} verses are named in seam_sim's source at the engine commit "
            f"(calibration cases, fixtures or rule examples; a source-text count, approximate); for {nv['cites_stan']} a "
            "source line cites Stan's earlier reading. The engine was developed with them in view; "
            + ("no pin or hold reaches their lines (route probe)." if unheld else
               "the route probe moves some of the chapter's lines (see status)."))


# ---- calibration ------------------------------------------------------------------------------------------------------

def calibrate():
    rnd = random.Random(20261213)
    ok = []
    words = [f"w{i}," if i % 7 == 6 else f"w{i}" for i in range(30)]

    def lines_from(gs):
        out, cur = [], []
        for k, w in enumerate(words):
            if k in gs:
                out.append(" ".join(cur)); cur = []
            cur.append(w)
        return out + [" ".join(cur)]
    stan = {f"T 1:{v}": {rnd.randrange(1, 30) for _ in range(6)} for v in range(1, 41)}
    data = {r: {"ref": r, "words": list(words)} for r in stan}
    S = {"split": {"T 1": "test", "D 1": "dev"}, "clockOffset": 0}

    def filled(g, given):          # every line marked complete ("y") unless given says otherwise
        d = {str(j): "y" for j in range(len(g) + 1)}
        d.update(given or {})
        return d

    def frozen_of(blind, gold=None, complete=None, bcomplete=None, **extra):
        return {"chapter": "T 1", "version": 1, "pass": 1,
                "records": {r: {"committed": True, "mode": "blind", "opened": 1765667134000 + i,
                                "blind": {str(k): "b" for k in g}, "complete": filled(g, complete),
                                "blindComplete": filled(g, bcomplete if bcomplete is not None else complete)}
                            for i, (r, g) in enumerate(blind.items())},
                "gold": {r: {str(k): "b" for k in g} for r, g in (gold or blind).items()}, **extra}
    F = frozen_of(stan)
    same = {r: lines_from(g) for r, g in stan.items()}
    hd = lambda res, side="blind", rd="as_marked": res[side]["readings"][rd]
    r1 = score_chapter(S, data, same, "T 1", F)
    ok.append(("identical marks give kappa 1 (blind and frozen); headline is blind as-marked",
               hd(r1)["kappa"] == hd(r1, "frozen")["kappa"] == 1.0 and r1["headline"]["kappa"] == 1.0
               and hd(r1)["se_jackknife_verse"] == 0.0))
    rand = {r: lines_from({rnd.randrange(1, 30) for _ in range(6)}) for r in stan}
    r2 = hd(score_chapter(S, data, rand, "T 1", F))
    ok.append(("independent marks give |kappa| < 3 se; jackknife se within 2x of analytic",
               abs(r2["kappa"]) < 3 * r2["se_analytic"] and r2["se_analytic"] > 0
               and 0.5 < r2["se_jackknife_verse"] / r2["se_analytic"] < 2))
    # in-sample subsets: the engine agrees on verses 1-20 (named) and is random on 21-40 (unnamed); the named kappa is 1,
    # the unnamed near 0, the headline still all 40; the Stan-cited subset is counts only; an empty subset is reported
    half = {r: (same[r] if int(r.rsplit(":", 1)[1]) <= 20 else rand[r]) for r in stan}
    ins = score_chapter(S, data, half, "T 1", F, named=(set(range(1, 21)), {1, 2}))
    nk, uk = hd(ins["in_sample"]["named_verses"]), hd(ins["in_sample"]["unnamed_verses"])
    ins_all = score_chapter(S, data, same, "T 1", F, named=(set(range(1, 41)), set()))["in_sample"]
    ok.append(("in-sample subsets: named kappa 1 and unnamed near 0 on a planted split, n verses 20 / 20, Stan-cited counts "
               "only, headline all verses, an empty subset reported not refused, none without a split",
               nk["kappa"] == 1.0 and abs(uk["kappa"]) < 3 * uk["se_analytic"]
               and ins["in_sample"]["named_verses"]["n_verses"] == ins["in_sample"]["unnamed_verses"]["n_verses"] == 20
               and ins["in_sample"]["stan_cited"]["n_verses"] == 2 and ins["n_verses"] == 40
               and ins["headline"]["kappa"] == hd(ins)["kappa"]
               and ins_all["unnamed_verses"]["n_verses"] == 0 and "suppressed" in ins_all["unnamed_verses"]
               and "in_sample" not in r1))
    # a test chapter's subset under SUBSET_MIN verses is suppressed (no kappa, no tally), the other side kept
    sm_ = score_chapter(S, data, same, "T 1", F, named=({1, 2, 3}, set()))["in_sample"]
    ok.append(("in-sample: a test chapter's subset under 5 verses is suppressed, the other side scored",
               sm_["named_verses"] == {"n_verses": 3, "suppressed": "under 5 verses in a test chapter"}
               and hd(sm_["unnamed_verses"])["kappa"] == 1.0))
    # a test chapter at another commit is refused unless --comparison; the w304 commit and dev chapters pass
    cmp_ = []
    for args_, want in ((("test", "b" * 40, "a" * 40, False), True), (("test", "b" * 40, "a" * 40, True), False),
                        (("test", "a" * 40, "a" * 40, False), False), (("dev", "b" * 40, "a" * 40, False), False)):
        try:
            comparison_refused(*args_); cmp_.append(not want)
        except Refused:
            cmp_.append(want)
    ok.append(("a test chapter off its w304 commit is refused without --comparison; with it, at w304, or dev it passes",
               all(cmp_)))
    # hand case: one gap of each cell; kappa 0, P = R = F1 = 0.5, se and jackknife by hand
    k_, se_, po_ = kappa([(1, 1), (1, 0), (0, 1), (0, 0)])
    jk = jackknife_se([[(1, 1)], [(1, 0)], [(0, 1)], [(0, 0)]])
    # leave-one-out kappas: drop (1,1) -> pairs (1,0),(0,1),(0,0): po 1/3, pa 1/3, pb 1/3, pe 5/9 -> k -1/2; by symmetry
    # dropping (0,0) gives -1/2; dropping (1,0) -> (1,1),(0,1),(0,0): po 2/3, pa 1/3, pb 2/3, pe 4/9 -> k 2/5; (0,1) the same
    ks = [-0.5, 0.4, 0.4, -0.5]; m_ = sum(ks) / 4
    jk_hand = math.sqrt(3 / 4 * sum((x - m_) ** 2 for x in ks))
    ok.append(("hand case: kappa 0, P = R = F1 = 0.5, analytic se 0.5, jackknife se by hand",
               abs(k_) < 1e-12 and prf(1, 1, 1) == (0.5, 0.5, 0.5) and abs(se_ - 0.5) < 1e-12
               and abs(jk - jk_hand) < 1e-12))
    ok.append(("kappa undefined (null) when chance agreement is 1", kappa([(1, 1)] * 5)[0] is None
               and kappa([(0, 0)] * 5)[1] is None))
    moved = {r: (g | {next(k for k in range(1, 30) if k not in g)}) for r, g in stan.items()}
    r1f = score_chapter(S, data, same, "T 1", frozen_of(stan, moved))
    ok.append(("blind and frozen marks are scored apart", hd(r1f)["kappa"] == 1.0 and hd(r1f, "frozen")["kappa"] < 1.0))
    # unsure: one gap per verse "u" where the engine and Stan disagree; flipping the engine there changes no kappa, and the
    # unsure split by engine side follows the flip
    F_u = json.loads(json.dumps(F))
    for r, g in stan.items():
        F_u["records"][r]["blind"][str(next(k for k in range(1, 30) if k not in g))] = "u"
    r3a = score_chapter(S, data, same, "T 1", F_u)["blind"]
    flip = {r: lines_from(stan[r] | {next(k for k in range(1, 30) if k not in stan[r])}) for r in stan}
    r3b = score_chapter(S, data, flip, "T 1", F_u)["blind"]
    ok.append(("unsure gaps are out of every reading; their engine split is counted",
               all(r3a["readings"][rd]["kappa"] == r3b["readings"][rd]["kappa"] == 1.0 for rd in READINGS)
               and r3a["n_unsure"] == 40 and r3a["unsure_engine_join"] == 40 and r3b["unsure_engine_break"] == 40
               and hd({"blind": r3a})["n_gaps"] == hd(r1)["n_gaps"] - 40))
    # awaits: line 0 of each verse marked "n" and the engine missing that break: as-marked below 1, w305 join 1, excluded 1
    F_a = frozen_of(stan, complete={"0": "n"})
    drop = {r: lines_from(stan[r] - {min(stan[r])}) for r in stan}
    r4_ = score_chapter(S, data, drop, "T 1", F_a)["blind"]
    ok.append(("awaits gaps: as marked, as w305's join and excluded read apart; the reading-voice column counts them",
               r4_["readings"]["awaits_excluded"]["kappa"] == 1.0 and r4_["readings"]["as_marked"]["kappa"] < 1.0
               and r4_["readings"]["w305_join_unfiltered"]["kappa"] == 1.0 and r4_["n_awaits"] == 40
               and r4_["awaits_engine_break"] == 0))
    # the blind reading uses blindComplete (locked at commit), not a later complete
    r4b = score_chapter(S, data, drop, "T 1", frozen_of(stan, complete={}, bcomplete={"0": "n"}))
    ok.append(("blind awaits come from blindComplete, frozen from complete",
               r4b["blind"]["n_awaits"] == 40 and r4b["frozen"]["n_awaits"] == 0))
    # a revision that adds an earlier break: complete indexes the REVISED lines; the awaits break is the same gap
    F_r = frozen_of(stan, gold={r: g | {1} for r, g in stan.items()})
    awb = {}
    for r, g in stan.items():
        rv = {str(k): "b" for k in (g | {1})}
        F_r["records"][r]["revised"] = rv
        awb[r] = min(g - {1}) if 1 in g else min(g)
        j = sorted(int(k) for k in rv).index(awb[r])
        F_r["records"][r]["complete"] = {str(j): "n"}
    r5 = score_chapter(S, data, same, "T 1", F_r)
    ok.append(("awaits maps by gap when a revision shifts the lines",
               r5["frozen"]["n_awaits"] == 40 and all(awaits_gaps(F_r["records"][r]["revised"], F_r["records"][r]["complete"],
                                                                 30) == {k} for r, k in awb.items())))
    # A4: the chapter-end review joins the first awaits break. The page re-keys complete to the final lines (wiki 0b153e7),
    # so line 0 of revised (ending at break 1) is the awaited line left; blindComplete keeps lines 0 and 1 of the blind
    # marks. The frozen awaits set is {break 1}, never break 2; the blind one {break 0, break 1}.
    st3 = {r: set(sorted(g)[:3]) if len(g) >= 3 else g for r, g in stan.items()}
    st3 = {r: g for r, g in st3.items() if len(g) == 3}
    data3 = {r: data[r] for r in st3}
    F_j = frozen_of(st3, gold={r: set(sorted(g)[1:]) for r, g in st3.items()}, complete={"0": "n"},
                    bcomplete={"0": "n", "1": "n"}, review={f"{r}#{sorted(g)[0]}": "join" for r, g in st3.items()})
    for r, g in st3.items():
        F_j["records"][r]["revised"] = {str(k): "b" for k in sorted(g)[1:]}
    r6 = score_chapter(S, data3, {r: lines_from(g) for r, g in st3.items()}, "T 1", F_j)
    ok.append(("A4: after a review join, frozen awaits read complete against revised, blind against the blind lines",
               len(st3) >= 10 and r6["frozen"]["n_awaits"] == len(st3) and r6["blind"]["n_awaits"] == 2 * len(st3)
               and all(awaits_gaps(F_j["records"][r]["revised"], {"0": "n"}, 30) == {sorted(g)[1]} for r, g in st3.items())))
    # a backfilled blindComplete is scored and labeled; a missing one is refused
    F_bf = json.loads(json.dumps(F)); next(iter(F_bf["records"].values()))["blindCompleteBackfilled"] = "2026-12-13T23:00:00Z"
    lab = score_chapter(S, data, same, "T 1", F_bf)["blind_complete"].startswith("backfilled (1 of 40")
    F_nb = json.loads(json.dumps(F)); del next(iter(F_nb["records"].values()))["blindComplete"]
    try:
        score_chapter(S, data, same, "T 1", F_nb); nb = False
    except Refused:
        nb = True
    ok.append(("a backfilled blindComplete is labeled; a missing one is refused", lab and nb))
    # out-of-range and gap-0 keys are ignored
    F_o = json.loads(json.dumps(F))
    for rec in F_o["records"].values():
        rec["blind"].update({"0": "b", "30": "b", "99": "u", "x": "b"}); rec["blindComplete"]["7"] = "n"
    r7 = score_chapter(S, data, same, "T 1", F_o)["blind"]
    ok.append(("gap 0 and out-of-range keys are ignored", hd({"blind": r7})["kappa"] == 1.0 and r7["n_unsure"] == 0
               and r7["n_awaits"] == 0))
    # dash-only remainder: a cut inside "him--" maps to the next gap; a cut inside a word otherwise is refused
    dash_ok = engine_gaps(["him--", "that", "x"], ["him", "--that", "x"]) == {1, 2}
    try:
        engine_gaps(["hi-m", "that"], ["hi", "-m that"]); dash_bad = False
    except Refused:
        dash_bad = True
    ok.append(("a cut before a dash-only rest maps to the next gap; inside a word otherwise is refused", dash_ok and dash_bad))
    refusals = []
    for name, S_, F_, kw in (
            ("per-verse on a test chapter", S, F, {"per_verse": True}),
            ("a clock offset", {**S, "clockOffset": 5}, F, {}),
            ("a test freeze of pass 2", S, {**F, "pass": 2}, {}),
            ("a test freeze of version 2", S, {**F, "version": 2}, {}),
            ("a test verse not lined blind", S, json.loads(json.dumps(F).replace('"mode": "blind"', '"mode": "correct"', 1)), {})):
        try:
            score_chapter(S_, data, same, "T 1", F_, **kw); refusals.append((name, False))
        except Refused:
            refusals.append((name, True))
    bad = dict(same); r0 = next(iter(bad)); bad[r0] = [bad[r0][0] + "x"] + bad[r0][1:]
    try:
        score_chapter(S, data, bad, "T 1", F); refusals.append(("a misaligned verse", False))
    except Refused:
        refusals.append(("a misaligned verse", True))
    for name, good in refusals:
        ok.append((f"refused: {name}", good))
    # a dev chapter in correct mode is scored and counted
    Fd = json.loads(json.dumps(F).replace('"T 1', '"D 1').replace('"mode": "blind"', '"mode": "correct"'))
    rd_ = score_chapter(S, {r.replace("T 1", "D 1"): {**v, "ref": r.replace("T 1", "D 1")} for r, v in data.items()},
                        {r.replace("T 1", "D 1"): v for r, v in same.items()}, "D 1", Fd)
    ok.append(("a dev chapter's correct-mode verses are scored and counted", rd_["n_correct_mode_verses"] == 40))
    # unmarked lines: a dev verse's line with no blind completeness mark is counted and scores as not awaits; a test
    # chapter's is refused
    Fdu = json.loads(json.dumps(Fd))
    for rec in Fdu["records"].values():
        rec["blindComplete"].pop("0", None)
    rdu_ = score_chapter(S, {r.replace("T 1", "D 1"): {**v, "ref": r.replace("T 1", "D 1")} for r, v in data.items()},
                         {r.replace("T 1", "D 1"): v for r, v in same.items()}, "D 1", Fdu)
    F_un = json.loads(json.dumps(F)); next(iter(F_un["records"].values()))["blindComplete"].pop("0")
    try:
        score_chapter(S, data, same, "T 1", F_un); un_refused = False
    except Refused:
        un_refused = True
    ok.append(("unmarked lines: counted on a dev chapter (not awaits), refused on a test chapter",
               rdu_["blind"]["n_unmarked_lines"] == 40 and rdu_["blind"]["n_awaits"] == 0 and un_refused))
    # the opening time is the earliest record's
    ok.append(("the opening time is the earliest verse record's",
               opened_of(F, list(stan)) == datetime.fromtimestamp(1765667134, tz=timezone.utc)))
    # the freeze is required: no section, no file, no recorded hash or a mismatch is refused
    with tempfile.TemporaryDirectory() as td:
        refused = []
        (Path(td) / "frozen").mkdir()
        body = json.dumps(F)
        (Path(td) / "frozen" / "t-1-v1.json").write_text(body, encoding="utf-8")
        good_sec = {"version": 1, "pass": 1, "file": "t-1-v1.json", "sha256": sha256_bytes(body.encode("utf-8"))}
        v2 = {"version": 2, "pass": 1, "file": "t-1-v2.json", "sha256": "f" * 64}
        sp = {"split": {"T 1": "test"}}
        for S_ in ({**sp, "sections": {}}, {**sp, "sections": {"T 1": {"version": 1, "pass": 1}}},
                   {**sp, "sections": {"T 1": {"version": 1, "pass": 1, "file": "t-1-v1.json"}}},
                   {**sp, "sections": {"T 1": {**good_sec, "sha256": None}}},
                   {**sp, "sections": {"T 1": {**good_sec, "sha256": "0" * 64}}},
                   {**sp, "sections": {"T 1": {**good_sec, "file": "t-1-v9.json"}}},
                   {**sp, "sections": {"T 1": {**good_sec, "pass": 2}}},
                   {**sp, "sections": {"T 1": v2}},
                   {**sp, "sections": {"T 1": v2}, "sectionsOld": {"T 1": [{**good_sec, "pass": 2}]}}):
            try:
                load_frozen(td, S_, "T 1"); refused.append(False)
            except Refused:
                refused.append(True)
        try:
            got_ok = (load_frozen(td, {**sp, "sections": {"T 1": good_sec}}, "T 1")[0] == F
                      and load_frozen(td, {**sp, "sections": {"T 1": v2}, "sectionsOld": {"T 1": [good_sec]}}, "T 1")
                      == (F, good_sec))
        except Refused:
            got_ok = False
        ok.append(("scoring needs the freeze: no section, file or hash, a null hash, a mismatch, pass 2 or no v1 is refused; "
                   "a re-frozen test chapter scores its v1 from sectionsOld", all(refused) and len(refused) == 9 and got_ok))
    # guard exposure: the chapter's "V0 protected" rows in the run's band only - not the other band, not 1 Ne 21, not a pass
    with tempfile.TemporaryDirectory() as td:
        (Path(td) / "oral").mkdir()
        rows = [("1nephi 2:4", "oral", "SUBJ", "a / b", "V0 protected: final-pins", "", ""),
                ("1nephi 2:4", "oral", "PAIR", "c / d", "V0 protected: final-pins", "", ""),
                ("1nephi 2:4", "silent", "SUBJ", "a / b", "V0 protected: final-pins", "", ""),
                ("1nephi 21:3", "oral", "SUBJ", "a / b", "V0 protected: ud-fold-held", "", ""),
                ("1nephi 2:5", "oral", "SUBJ", "a / b", "pass", "", "")]
        (Path(td) / "input-guard.txt").write_text("\n".join("\t".join(r) for r in rows) + "\n", encoding="utf-8")
        gx = guard_exposure(Path(td) / "oral", "1 Ne 2")
        ok.append(("guard exposure counts the chapter's V0-protected rows in the run's band only",
                   (gx["guard_protected_verses"], gx["guard_protected_sites"]) == (1, 2)))
    # the run's env: a shipped flag overridden, another run named, a flag outside the prefixes, an unshipped switch turned
    # on (SEAM_W108B) or a holds switch by another name (SEAM_M119_HELD_OFF) is refused; no flags or a shipped value
    # repeated is accepted, holds derived "on"
    sh_ = {"SEAM_W157": "1"}
    env_ok = env_check({"run": "base", "flags": {}}, "base", sh_) == "on" \
        and env_check({"run": "base", "flags": {"SEAM_W157": "1"}}, "base", sh_) == "on"
    env_bad = []
    for e_ in ({"run": "other", "flags": {}}, {"run": "base", "flags": {"SEAM_W157": "0"}},
               {"run": "base", "flags": {"PYTHONX": "1"}}, {"run": "base", "flags": {"BOFM_HOLDS_OFF": "1"}},
               {"run": "base", "flags": {"SEAM_W108B": "1"}}, {"run": "base", "flags": {"SEAM_M119_HELD_OFF": "1"}},
               {"run": "base", "flags": {"SEAM_W157": "1", "SEAM_W121": "1"}}):
        try:
            env_check(e_, "base", sh_); env_bad.append(False)
        except Refused:
            env_bad.append(True)
    ok.append(("env: overrides, wrong run, foreign, unshipped or holds flags refused; shipped repeats accepted, holds derived",
               env_ok and all(env_bad)))
    # route probe: must reproduce the run in every chapter, must find a moving chapter; the status follows the target
    rc_ = lambda n, rep, chg, mv: {"n_verses": n, "reproduce_run": rep, "verses_changed": chg, "breaks_moved": mv,
                                   "held_names_emptied": 11}
    rp0, st0 = route_check({"b 2": rc_(24, 24, 0, 0), "b 16": rc_(39, 39, 1, 1)}, "b 2")
    rp1, st1 = route_check({"b 2": rc_(24, 24, 2, 3), "b 16": rc_(39, 39, 1, 1)}, "b 2")
    rbad = []
    for r_ in ({"b 2": rc_(24, 23, 0, 0), "b 16": rc_(39, 39, 1, 1)}, {"b 2": rc_(24, 24, 0, 0), "b 16": rc_(39, 39, 0, 0)},
               {"b 16": rc_(39, 39, 1, 1)}):
        try:
            route_check(r_, "b 2"); rbad.append(False)
        except Refused:
            rbad.append(True)
    ov_ = dict(rc_(24, 24, 0, 0), overrides_upstream=2)
    rp2, st2 = route_check({"b 2": ov_, "b 16": rc_(39, 39, 1, 1)}, "b 2")
    ok.append(("route probe: unheld at 0, provisional with counts, overrides named, refused if it does not reproduce or "
               "finds nothing",
               st0.startswith("unheld in practice (route probe: 0 of 24") and st1.startswith("provisional (route probe: 2 of 24")
               and rp1["breaks_moved"] == 3 and all(rbad) and "generator override" not in st0
               and st2.endswith("2 of 24 verses carry a generator override (overrides.json, upstream of the engine, not "
                                "emptied)") and rp2["overrides_upstream"] == 2))
    # w304 from the commit, not the file order: the last pre-open commit with holds on is the one score, with holds off its
    # headline recompute; any other pre-open commit a comparison, whatever was written first; dev is dev
    W_, X_ = "a" * 40, "b" * 40
    r1_, r2_ = w304_role(W_, W_, "test", "on"), w304_role(W_, W_, "test", "off")
    r3_, r4_ = w304_role(X_, W_, "test", "on"), w304_role(W_, W_, "dev", "on")
    with tempfile.TemporaryDirectory() as td:
        o1 = safe_out(td, "T 1", X_, "on")
        write_excl(o1, '{"chapter": "T 1", "written": "x"}')
        r5_ = w304_role(W_, W_, "test", "on")          # an earlier comparison file does not take the one score's role
        left_ = [f.name for f in o1.parent.iterdir() if f.name.startswith(".tmp")]
    ok.append(("w304: role from the commit - one score at the last pre-open commit (holds on), its recompute holds off, "
               "another commit a comparison, dev dev; no temp file left",
               r1_ == (True, "w304 (the chapter's one score)") and r2_ == (False, "w304 headline recompute (holds off)")
               and r3_ == (False, "comparison: another pre-open engine against the same v1") and r4_ == (False, "dev")
               and r5_[0] and not left_))
    # in-sample count: code vs comment-only, the Stan heuristic, other chapters and books not counted
    src_ = "\n".join(['    ("1nephi", (2, 3)),   # Stan 2026-12-05', '    assert x  # 1 Ne 2:5 is a comment only',
                      '    k = "1nephi 2:7"', '    # 1nephi 2:7 again, in a comment', '    ("1nephi", (12, 3))',
                      '    ("alma", (2, 9))', '    s = "1 Ne 2:11"  # Stan'])
    nv_ = named_verses(src_, "1 Ne", "2")
    ok.append(("in-sample count: named in code vs comment-only, Stan-citing lines; other chapters / books not counted",
               (nv_["named"], nv_["named_in_code"], nv_["comment_only"], nv_["cites_stan"]) == (4, 3, 1, 2)
               and "no pin or hold reaches" in in_sample_warning(nv_, 24, True)
               and "no pin or hold reaches" not in in_sample_warning(nv_, 24, False)))
    # output: keyed by chapter / commit-holds; outside the gold folder refused; a duplicate triple refused, others not
    with tempfile.TemporaryDirectory() as td:
        c1, c2 = "a" * 40, "b" * 40
        try:
            safe_out(td, "../../../outside", c1, "on"); esc = False
        except Refused:
            esc = True
        try:
            safe_out(td, "T 1", "abc1234", "on"); short = False
        except Refused:
            short = True
        p1 = safe_out(td, "T 1", c1, "on"); write_excl(p1, "{}")
        try:
            write_excl(safe_out(td, "T 1", c1, "on"), "{}"); dup = False
        except Refused:
            dup = True
        write_excl(safe_out(td, "T 1", c1, "off"), "{}"); write_excl(safe_out(td, "T 1", c2, "on"), "{}")
        ok.append(("output: outside refused, short commit refused, a duplicate triple refused, other commit / holds written",
                   esc and short and dup and len(list((Path(td) / "backend" / "scores" / "T 1").iterdir())) == 3))
    for name, good in ok:
        print(f"calibration: {name}: {'pass' if good else 'FAIL'}")
    print(f"calibration values: identical kappa {hd(r1)['kappa']}; independent kappa {r2['kappa']} (se {r2['se_analytic']}, "
          f"jackknife {r2['se_jackknife_verse']}, n {r2['n_gaps']})")
    return all(g for _, g in ok)


# ---- main -------------------------------------------------------------------------------------------------------------

def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--route-probe-child":
        _route_probe_child(sys.argv[2], sys.argv[3], json.loads(sys.argv[4]))
        return
    ap = argparse.ArgumentParser()
    ap.add_argument("--calibrate", action="store_true")
    ap.add_argument("--align-only", action="store_true",
                    help="check the run's lines align with the page's words for the chapter; reads no marks, prints counts")
    ap.add_argument("--comparison", action="store_true",
                    help="allow a test chapter at a commit other than its w304 commit (a paired comparison, never the score)")
    for a in ("--gold", "--data", "--run", "--chapter", "--engine-commit", "--derivation", "--expect-opened", "--repo",
              "--engine-python", "--atu-method"):
        ap.add_argument(a)
    a = ap.parse_args()
    if not calibrate():
        sys.exit("calibration failed; nothing scored")
    if a.calibrate:
        return
    if a.align_only:
        try:
            data, _ = load_data(a.data)
            eng, _ = load_engine(a.run, a.chapter)
            refs = [r for r in data if chapter_of(r) == a.chapter]
            if any(r not in eng for r in refs):
                raise Refused("a verse has no engine lines in the run")
            nb = sum(len(engine_gaps(data[r]["words"], eng[r])) for r in refs)
            print(f"aligned: {len(refs)} verses, {nb} engine breaks mapped to page gaps (no marks read)")
        except Refused as e:
            sys.exit(f"refusing: {e}")
        return
    for k in ("gold", "data", "run", "chapter", "engine_commit", "derivation"):
        if not getattr(a, k):
            sys.exit(f"refusing: --{k.replace('_', '-')} is required")
    try:
        repo = a.repo or str(Path(__file__).resolve().parents[2])
        manifest, mf = load_manifest(a.run, a.engine_commit)
        full = manifest["commit"]
        env, ef, runlog, holds = load_env(a.run, repo, full)
        out = safe_out(a.gold, a.chapter, full, holds)
        if out.exists():
            raise Refused("a score for this chapter, commit and holds setting already exists (w304 (1)(a): scored once)")
        S = json.loads((Path(a.gold) / STATE).read_text(encoding="utf-8"))
        if S.get("dataVersion") != DATA_VERSION:
            raise Refused("the state's data version is not the page data's")
        fr, sec = load_frozen(a.gold, S, a.chapter)
        data, file_of = load_data(a.data)
        refs = [r for r in data if chapter_of(r) == a.chapter]
        opened = opened_of(fr, refs)
        ct = subprocess.run(["git", "-C", repo, "show", "-s", "--format=%cI", full], capture_output=True, text=True,
                            check=True).stdout.strip()
        if not datetime.fromisoformat(ct) < opened:
            raise Refused("the engine commit does not predate the chapter's opening (w304)")
        opened_iso = opened.strftime("%Y-%m-%dT%H:%M:%SZ")
        if a.expect_opened and a.expect_opened != opened_iso:
            raise Refused(f"the derived opening {opened_iso} differs from --expect-opened")
        # a test chapter is scored at its w304 commit; any other commit is a comparison, and only on --comparison -
        # checked here, before the route probe and the scoring (atu-method, after e3d6234)
        w304c = w304_commit(repo, opened_iso)
        comparison_refused(((S.get("split") or {}).get(a.chapter)), full, w304c, a.comparison)
        flags = subprocess.run(["git", "-C", repo, "show", f"{full}:5-machinery/scripts/edition-flags.json"],
                               capture_output=True, check=True).stdout
        eng, eng_file = load_engine(a.run, a.chapter)
        guard = guard_exposure(a.run, a.chapter)
        # the named / unnamed split comes from the source at the engine commit, before any mark is read
        nv, (nc_, nm_, ns_) = calib_named_verses(repo, full, a.chapter)
        res = score_chapter(S, data, eng, a.chapter, fr, named=(nc_ | nm_, ns_))
        export = Path(a.run).resolve().parents[2]
        rp, status = route_probe(export, a.run, a.chapter, env,
                                 a.engine_python or str(Path(repo) / ".venv" / "Scripts" / "python.exe"),
                                 a.atu_method or str(Path(repo).parent / "atu-method"))
        w304, role = w304_role(full, w304c, res["split"], holds)
        dfiles = sorted({file_of[r] for r in refs})
        res.update(
            chapter=a.chapter, engine_commit=full, engine_commit_time=ct, holds=holds, derivation=a.derivation,
            opened=opened_iso, w304=w304, role=role, w304_engine_commit=w304c,
            manifest={"file_sha256": sha256_bytes(mf.read_bytes()), "commit": full, "atu_method": manifest.get("atu_method"),
                      "missing": manifest.get("missing")},
            run_env={"file": ef.name, "sha256": sha256_bytes(ef.read_bytes()), "contents": env,
                     "label": env.get("note") or "no provenance note"},
            run_log_sha256=sha256_bytes(runlog.read_bytes()),
            edition_flags_sha256_at_commit=sha256_bytes(flags), engine_output={"file": eng_file.name, "band": Path(a.run).name,
                                                                                "sha256": sha256_bytes(eng_file.read_bytes())},
            data_files={f.name: sha256_bytes(f.read_bytes()) for f in dfiles}, data_version=S.get("dataVersion"),
            scorer_sha256=sha256_bytes(Path(__file__).read_bytes()), frozen_file=sec.get("file"),
            frozen_sha256=sec.get("sha256"), **guard, route_probe=rp, status=status,
            calibration_named_verses=nv,
            in_sample_warning={"label": "diagnostic, not a correction",
                               "text": in_sample_warning(nv, len(refs), rp["verses_changed"] == 0)},
            written=time.strftime("%Y-%m-%dT%H:%M:%S%z"))
        text = json.dumps(res, indent=1, sort_keys=True)
        write_excl(out, text)
        print(text)
    except Refused as e:
        sys.exit(f"refusing: {e}")


if __name__ == "__main__":
    main()
