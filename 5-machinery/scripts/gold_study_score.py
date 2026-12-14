"""Gold-study scorer (c): Stan's marks on a chapter vs the engine's lines, as Cohen's kappa on gaps (build plan (c), atu-method
2-evidence/gold-study-build-plan-2026-12-13.md; w304 (1)(a): a test chapter is scored once, against the engine at a commit that
predates the chapter's opening, with the commit recorded).

    py -3 -I gold_study_score.py --calibrate
    py -3 -I gold_study_score.py --gold <private gold-study folder> --data <page folder> --run <export>/_runs/base/oral
                           --chapter "1 Ne 2" --engine-commit 15da9d2 --holds on --derivation "<how the commit was chosen>"
                           [--expect-opened <ISO time>] [--repo <readers-bofm>]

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
SHA-256, the scorer's own SHA-256, guard_protected_verses / guard_protected_sites and the status ("provisional" unless no
site), awaits_filter, and the opening time.

Calibration (runs first, every time; the script refuses to score if it fails) - see calibrate(): each check prints.
"""
import argparse, hashlib, json, math, os, random, re, subprocess, sys, tempfile, time
from datetime import datetime, timezone
from pathlib import Path

STATE = "gold-study-state.json"
DATA_VERSION = 2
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

def score_chapter(S, data, engine_lines, chapter, frozen, per_verse=False):
    """Score at the FREEZE. `frozen` is the parsed frozen file; both mark sets come from it. Aggregates only."""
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
    n_backfilled = 0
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
    res["headline"] = {"statistic": HEADLINE, "kappa": res["blind"]["readings"]["as_marked"]["kappa"],
                       "beside": {"w305 join, unfiltered (filter not built)": "blind.readings.w305_join_unfiltered",
                                  "awaits excluded": "blind.readings.awaits_excluded"}}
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
    """Create the file exclusively: an existing (chapter, commit, holds) score is refused, never replaced."""
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0))
    except FileExistsError:
        raise Refused("a score for this chapter, commit and holds setting already exists (w304 (1)(a): scored once)")
    ok = False
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(text.encode("utf-8"))
        ok = True
    finally:
        if not ok:
            try:
                path.unlink()
            except OSError:
                pass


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

    def frozen_of(blind, gold=None, complete=None, bcomplete=None, **extra):
        return {"chapter": "T 1", "version": 1, "pass": 1,
                "records": {r: {"committed": True, "mode": "blind", "opened": 1765667134000 + i,
                                "blind": {str(k): "b" for k in g}, "complete": dict(complete or {}),
                                "blindComplete": dict(bcomplete if bcomplete is not None else (complete or {}))}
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
        rec["blind"].update({"0": "b", "30": "b", "99": "u", "x": "b"}); rec["blindComplete"] = {"7": "n"}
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
    ap = argparse.ArgumentParser()
    ap.add_argument("--calibrate", action="store_true")
    ap.add_argument("--align-only", action="store_true",
                    help="check the run's lines align with the page's words for the chapter; reads no marks, prints counts")
    for a in ("--gold", "--data", "--run", "--chapter", "--engine-commit", "--derivation", "--holds", "--expect-opened",
              "--repo"):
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
    for k in ("gold", "data", "run", "chapter", "engine_commit", "derivation", "holds"):
        if not getattr(a, k):
            sys.exit(f"refusing: --{k.replace('_', '-')} is required")
    try:
        manifest, mf = load_manifest(a.run, a.engine_commit)
        full = manifest["commit"]
        out = safe_out(a.gold, a.chapter, full, a.holds)
        if out.exists():
            raise Refused("a score for this chapter, commit and holds setting already exists (w304 (1)(a): scored once)")
        S = json.loads((Path(a.gold) / STATE).read_text(encoding="utf-8"))
        if S.get("dataVersion") != DATA_VERSION:
            raise Refused("the state's data version is not the page data's")
        fr, sec = load_frozen(a.gold, S, a.chapter)
        data, file_of = load_data(a.data)
        refs = [r for r in data if chapter_of(r) == a.chapter]
        opened = opened_of(fr, refs)
        repo = a.repo or str(Path(__file__).resolve().parents[2])
        ct = subprocess.run(["git", "-C", repo, "show", "-s", "--format=%cI", full], capture_output=True, text=True,
                            check=True).stdout.strip()
        if not datetime.fromisoformat(ct) < opened:
            raise Refused("the engine commit does not predate the chapter's opening (w304)")
        opened_iso = opened.strftime("%Y-%m-%dT%H:%M:%SZ")
        if a.expect_opened and a.expect_opened != opened_iso:
            raise Refused(f"the derived opening {opened_iso} differs from --expect-opened")
        flags = subprocess.run(["git", "-C", repo, "show", f"{full}:5-machinery/scripts/edition-flags.json"],
                               capture_output=True, check=True).stdout
        eng, eng_file = load_engine(a.run, a.chapter)
        guard = guard_exposure(a.run, a.chapter)
        res = score_chapter(S, data, eng, a.chapter, fr)
        dfiles = sorted({file_of[r] for r in refs})
        res.update(
            engine_commit=full, engine_commit_time=ct, holds=a.holds, derivation=a.derivation, opened=opened_iso,
            manifest={"file_sha256": sha256_bytes(mf.read_bytes()), "commit": full, "atu_method": manifest.get("atu_method"),
                      "missing": manifest.get("missing"), "env": manifest.get("env", "not recorded by the export manifest"),
                      "flags": manifest.get("flags", "not recorded by the export manifest")},
            edition_flags_sha256_at_commit=sha256_bytes(flags), engine_output={"file": eng_file.name, "band": Path(a.run).name,
                                                                                "sha256": sha256_bytes(eng_file.read_bytes())},
            data_files={f.name: sha256_bytes(f.read_bytes()) for f in dfiles}, data_version=S.get("dataVersion"),
            scorer_sha256=sha256_bytes(Path(__file__).read_bytes()), frozen_file=sec.get("file"),
            frozen_sha256=sec.get("sha256"), **guard,
            status="provisional" if guard["guard_protected_sites"] else "unheld in practice (no guard-protected site)",
            written=time.strftime("%Y-%m-%dT%H:%M:%S%z"))
        text = json.dumps(res, indent=1, sort_keys=True)
        write_excl(out, text)
        print(text)
    except Refused as e:
        sys.exit(f"refusing: {e}")


if __name__ == "__main__":
    main()
