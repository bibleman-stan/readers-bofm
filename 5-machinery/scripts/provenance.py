"""Step provenance, the in-build step chain (design v5.1, 4-process/design-step-provenance-v5.1-2026-12-14.md, C1 and C3;
build order step 3, first part). publish_edition.py runs every writer of the oral folder after seam_sim through one Chain:
apply_pins, hold_drift, attach_amen, and the ruled subprocess steps in its order (w214, w218, series-in-twos, ...).

What it is (C1): a serialisation check. It records each writer's effect - the verses whose break set the writer changed -
and does not test that effect. The chain is what it tests:
  - the first before-snapshot equals the oral folder as seam_sim wrote it (the A7 read-back point; the record's kept
    seam_sim set is compared there once the record lands);
  - each writer's before-snapshot equals the previous writer's after-snapshot, so a write between two writers that no
    writer covers breaks a link and stops the build (ChainBroken);
  - close(): the folder at the end of the build (after gold_layer.build, so a write to it after the last writer is
    caught too, C10) equals the last after-snapshot.
A writer that is off takes no snapshot: the link runs from the last writer that ran.

Units (C3): a verse's break set is its line starts in al() units (seam_probe.al: letters and digits only, lower-cased) -
the same units the record and seam_sim use. al() cannot tell which side of a "--" a break falls on; where a layout has two
breaks at one al() offset (a line with no letter or digit) the snapshot stops the build and names the verse, and picks no
side. The file's sha256 is kept beside the break sets, so a write that changes the text and no break is still a write.

Calibrated on import (m23): on a planted two-verse folder, a covered write is recorded and passes; an uncovered write
between two writers is red; a write after the last writer is red at close(); two breaks at one offset are refused."""
import hashlib, re, tempfile
from pathlib import Path

_VERSE = re.compile(r"\d+:\d+")


def al(s):
    """seam_probe.al's units: letters and digits only, lower-cased (seam_probe.py l.30)"""
    return re.sub(r"[^a-z0-9]", "", s.lower())


class ChainBroken(Exception):
    """a link of the step chain does not hold: a write no writer covers"""


class OffsetCollision(Exception):
    """two breaks of one layout at one al() offset (C3): the comparison cannot place them"""


def _breaks(lines):
    """the verse's break set: each line start after the first, in al() units"""
    out, acc = [], 0
    for x in lines[:-1]:
        acc += len(al(x))
        out.append(acc)
    return tuple(out)


def snapshot(folder):
    """{"<file> <c:v>": break set} for every verse of every *-v5.txt book file, and {file: sha256}"""
    sets, hashes = {}, {}
    for f in sorted(Path(folder).glob("*-v5.txt")):
        raw = f.read_bytes()
        hashes[f.name] = hashlib.sha256(raw).hexdigest()
        cur, lines = None, []

        def flush():
            if cur is not None:
                b = _breaks(lines)
                if len(set(b)) != len(b) or (b and min(b) == 0):
                    raise OffsetCollision(f"{f.name} {cur}: two breaks at one al() offset (a line with no letter or "
                                          f"digit) - the comparison cannot place them (design v5.1 C3)")
                sets[f"{f.name} {cur}"] = b
        for ln in raw.decode("utf-8").splitlines():
            s = ln.strip()
            if not s:
                continue
            if _VERSE.fullmatch(s):
                flush()
                cur, lines = s, []
            elif cur is not None:
                lines.append(s)
        flush()
    return sets, hashes


def _diff(a, b):
    """the verse keys whose break sets differ between snapshots a and b, and the files whose bytes differ"""
    (sa, ha), (sb, hb) = a, b
    verses = sorted(k for k in set(sa) | set(sb) if sa.get(k) != sb.get(k))
    files = sorted(k for k in set(ha) | set(hb) if ha.get(k) != hb.get(k))
    return verses, files


def tree_hash(folder):
    """sha256 over every file of the folder, in name order: each name, then its bytes (a renamed, added or removed file
    changes it, as a changed byte does)"""
    h = hashlib.sha256()
    for f in sorted(p for p in Path(folder).iterdir() if p.is_file()):
        h.update(f.name.encode("utf-8") + b"\0")
        h.update(f.read_bytes())
        h.update(b"\0")
    return h.hexdigest()


V4_ASSEMBLED = "legacy-data/text-files/v4-assembled"


def v4_dirty(porcelain):
    """C2's dirty guard: the paths `git status --porcelain --untracked-files=all -- <v4-assembled>` reports (modified,
    added, deleted or untracked) - a build from such a tree reads a file no commit records"""
    return [ln[3:].strip() for ln in porcelain.splitlines() if ln.strip()]


def header(repo, dry, chain=None, git=None, gold=None):
    """the record's header (design v5 A4 (b), v5.1 C2): the build commit's sha, v4-assembled's tree hash (a later
    regeneration reads as stale at commit time, not as a leak), the dry flag (a committed record marked dry is red at
    commit time), and the sha256 of every file the chain read at its start - the oral folder as seam_sim wrote it.
    git(args) -> stdout, for a stub in calibration. `gold`, gold.json's path: its sha256 (None when it does not exist) and
    the line saying the published edition is this record's pregold edition with the gold layer over it (C4 (5))."""
    import subprocess
    run = git or (lambda a: subprocess.run(["git", *a], cwd=repo, capture_output=True, text=True, check=True).stdout)
    return {"build_commit": run(["rev-parse", "HEAD"]).strip(),
            "v4_assembled_sha256": tree_hash(Path(repo) / V4_ASSEMBLED),
            "dry": bool(dry),
            "read": dict(chain.start_hashes) if chain is not None else {},
            "gold_json_sha256": hashlib.sha256(Path(gold).read_bytes()).hexdigest() if gold and Path(gold).exists() else None,
            "published": GOLD_PUBLISHED}


# C4's publish-side writers (atu-method 2026-12-15): a writer that skips or holds a verse because a protection names it
# records it here - protect(source, keys) - and Chain.step files the step's records under the step. A source is a name from
# a closed vocabulary (protect_sources): a protection list's name, a protection file's name, or outranked:<file> - never a
# reason. The keys are record keys ('<book file> c:v').
_PROTECT = []
GOLD_PUBLISHED = "published = this record's pregold edition + gold_layer(gold.json)"


def protect(source, keys):
    _PROTECT.extend((source, k) for k in keys)


# C4's verdict lists on the publish side: a step whose verdict a list sets (w238's GATED) records the verses here -
# literal(LIST, keys) - and Chain.step files them under the step's "literal" entry. LIST is a verdict-literal row's name.
_LITERAL = []


def literal(name, keys):
    _LITERAL.extend((name, k) for k in keys)


def literals():
    """the verdict lists (C4): the names of protections.json's "verdict literal" rows - the only lists a literal: entry
    may name"""
    import json
    rows = json.loads(Path(__file__).with_name("protections.json").read_text(encoding="utf-8"))["rows"]
    return frozenset(k.split(".", 1)[1] for k, r in rows.items() if r.get("class") == "verdict literal")


def protect_sources():
    """the closed source vocabulary: protections.json's protection-list names and the file names of its read rows (the
    scan's pattern names edition-flags.json's "holds", m140-released.txt and gold.json too); and outranked:<any file>"""
    import json
    t = json.loads(Path(__file__).with_name("protections.json").read_text(encoding="utf-8"))
    files = {k.split(" ", 1)[1] for k in t.get("reads", {})}
    lists = {k.split(".", 1)[1] for k, r in t["rows"].items() if r.get("class") == "protection"}
    return frozenset(lists | files | {"outranked:" + f for f in files})


class Chain:
    """the ordered writers of one folder, each between a before- and an after-snapshot (C1)"""

    def __init__(self, folder, start="seam_sim"):
        self.folder = Path(folder)
        self.last = start
        self.prev = snapshot(self.folder)
        self.start_hashes = dict(self.prev[1])   # the files as the first writer found them (header "read")
        self.links = []          # (writer, verses whose break set it changed, files whose bytes it changed)
        self.moves = []          # per link: {verse: (break set before, break set after)} - the record's entries
        self.protected = []      # per link: {source: [verse keys]} - the step's protect() records (C4)
        self.literal = []        # per link: {verdict list: [verse keys]} - the step's literal() records (C4)
        self.start_sets = dict(self.prev[0])   # the break sets as the first writer found them (A7's read-back point)
        self.closed = False

    def _link(self, label):
        now = snapshot(self.folder)
        verses, files = _diff(self.prev, now)
        if verses or files:
            raise ChainBroken(f"step chain broken between '{self.last}' and '{label}': a write no writer covers - "
                              f"{len(verses)} verse(s) changed their breaks ({', '.join(verses[:3])}), "
                              f"{len(files)} file(s) their bytes ({', '.join(files[:3])})")
        return now

    def step(self, label, fn, *args, **kw):
        """run the writer fn(*args, **kw) between two snapshots; returns what fn returns"""
        assert not self.closed, f"step chain: '{label}' after close()"
        before = self._link(label)
        _PROTECT.clear()
        _LITERAL.clear()
        out = fn(*args, **kw)
        after = snapshot(self.folder)
        verses, files = _diff(before, after)
        self.links.append((label, verses, files))
        self.moves.append({k: (before[0].get(k), after[0].get(k)) for k in verses})
        pr_ = {}
        for src, k in _PROTECT:
            pr_.setdefault(src, set()).add(k)
        self.protected.append({s: sorted(v) for s, v in sorted(pr_.items())})
        _PROTECT.clear()
        li_ = {}
        for nm, k in _LITERAL:
            li_.setdefault(nm, set()).add(k)
        self.literal.append({s: sorted(v) for s, v in sorted(li_.items())})
        _LITERAL.clear()
        self.prev, self.last = after, label
        return out

    def close(self, label="close"):
        """the folder at the build's end equals the last writer's after-snapshot"""
        self._link(label)
        self.closed = True

    def record(self, hdr, band, withhold=frozenset(), seam=None, settle=None, gold=None):
        """the band's record (design v3 sec. 7, v5 A4 (b), v5.1 C1): the header; for each writer in order, the verses whose
        break set it changed, with the set before and after (offsets in al() units). Every replayed link must hold: the
        start sets with each writer's moves applied in order give the closed folder's sets (checked here, over every
        verse). Then the verses in `withhold` - the pending retest draws (w304 (2)(a), atu-method 2026-12-14) - leave the
        record: their layouts stay off every public file until the draw is done; only their count is kept. Each writer's
        entry carries the verses a protection made it skip or hold, by source (C4). `gold`, (source, verse keys) for the
        verses gold_layer laid over the published edition, adds its entry - the keys only, no break sets (atu-method
        2026-12-15 (5)). The caller, publish_edition (GOLD_SIDE), names the source: this module stays gold-blind
        (gold_wall rule 1, design v3 sec. 4)."""
        assert self.closed, "record: the chain is not closed"
        sets = dict(self.start_sets)
        for m in self.moves:
            for k, (b, a) in m.items():
                assert sets.get(k) == b, f"record: replay - {k}'s set before a writer is not the previous one's after"
                if a is None:
                    sets.pop(k, None)
                else:
                    sets[k] = a
        assert sets == self.prev[0], "record: replay of the writers' entries does not give the closed folder"
        seam, settle = seam or {}, settle or {}
        prot = list(self.protected) + [{}] * (len(self.links) - len(self.protected))
        lit = list(self.literal) + [{}] * (len(self.links) - len(self.literal))
        named = {k for m in self.moves for k in m} | set(seam) | set(settle) | {k for p in prot + lit for v in p.values()
                                                                               for k in v} | set(gold[1] if gold else ())
        writers = [dict({"writer": w, "verses": {k: [list(b) if b is not None else None, list(a) if a is not None else None]
                                                 for k, (b, a) in sorted(m.items()) if k not in withhold},
                         "protected": {s: [k for k in v if k not in withhold] for s, v in p.items()}},
                        **({"literal": {s: [k for k in v if k not in withhold] for s, v in li.items()}} if li else {}))
                   for (w, _v, _f), m, p, li in zip(self.links, self.moves, prot, lit)]
        if gold is not None:
            writers.append({"writer": "gold_layer", "verses": {},
                            "protected": {gold[0]: sorted(k for k in gold[1] if k not in withhold)}})
        return {"about": _ABOUT, "band": band, "header": hdr,
                "withheld": len(named & set(withhold)),
                "seam": {k: c for k, c in sorted(seam.items()) if k not in withhold},
                "settle": {k: r for k, r in sorted(settle.items()) if k not in withhold},
                "writers": writers}

    def summary(self):
        return (f"step chain: {len(self.links)} writers after seam_sim, every link holds; breaks changed per writer: "
                + ", ".join(f"{w} {len(v)}" for w, v, _f in self.links))


class ReadBackMismatch(Exception):
    """A7: seam_sim's record of its kept layout and the band files it wrote disagree"""


def read_back(seam, starts):
    """A7's read-back (design v4 A7, v5 A4 (b)): seam_sim's provenance-seam.json against the band folders as it wrote them,
    before the first writer runs. `starts` is {band: the band chain's start_sets}. Two gates:
      - the count: the header's verse-band iterations equal the record's entries, and equal the verses of the band files
        summed over the bands (every band file holds every verse);
      - the kept sets: each band's kept break set of every verse equals the file's.
    Raises ReadBackMismatch, naming at most three verses."""
    bands = seam.get("bands") or {}
    if set(bands) != set(starts):
        raise ReadBackMismatch(f"A7: the record's bands {sorted(bands)} are not the build's {sorted(starts)}")
    n_rec = sum(len(v) for v in bands.values())
    n_files = sum(len(v) for v in starts.values())
    n_hdr = (seam.get("header") or {}).get("iterations")
    if not (n_hdr == n_rec == n_files):
        raise ReadBackMismatch(f"A7: count - main-loop iterations {n_hdr}, record entries {n_rec}, band-file verses {n_files}")
    for b in sorted(starts):
        kept = {k: tuple(v) for k, v in bands[b].items()}
        bad = sorted(k for k in set(kept) | set(starts[b]) if kept.get(k) != starts[b].get(k))
        if bad:
            raise ReadBackMismatch(f"A7: {b} - {len(bad)} verse(s) whose kept set is not the file's ({', '.join(bad[:3])})")
    return n_rec


MARKERS = ("weighed:", "exempt:", "skip:protected:", "literal:")    # A6's stamp marker; C4's list entries - no verdict


def protected():
    """the protection lists (C4): the names of protections.json's "protection" rows - the only lists an exempt: or
    skip:protected: entry may name"""
    import json
    rows = json.loads(Path(__file__).with_name("protections.json").read_text(encoding="utf-8"))["rows"]
    return frozenset(k.split(".", 1)[1] for k, r in rows.items() if r.get("class") == "protection")


def resolve(gaps):
    """a seam's verdict (design v4 A2): the entry of the deepest call whose span strictly contains it - every entry's span
    does - and within one depth the later entry wins. Call-level markers (offset None) are no seam's; nor are A6's stamp
    markers and C4's protection entries (MARKERS). {offset: entry}"""
    best = {}
    for g in gaps:
        if g[4].startswith(MARKERS):
            continue
        if g[0] is not None and (g[0] not in best or g[1] >= best[g[0]][1]):
            best[g[0]] = g
    return best


class CarrierBroken(Exception):
    """seam_sim's carrier does not account for its own kept layout"""


def check_carrier(seam):
    """the carrier's run checks (design v3 sec. 6, v4 A1 / A2 / A8, v5 A10), over every verse-band of provenance-seam.json:
      - every verse-band carries its record (no layout lost its carrier on the way out of simulate());
      - replaying its steps from its input breaks gives its kept set, and the layout step removes no input break;
      - every break the layout added resolves to a taken verdict, and no seam the layout left whole resolves to one.
    Then the must-finds drawn from the run (no verse named): a break taken at depth 1 or deeper whose shallower entry is
    superseded (A2); a whole:oc-min seam (A1); a break owned by taken:aside-close (A10); a seam a protection list
    exempted and a verse-band one skipped (C4); a literal: entry (a verdict list set a verdict, on a seam or the
    verse-band). Every protection entry names a protection list, a skip:protected: one on no seam; every literal: entry
    names a verdict list. Returns the counts; raises CarrierBroken naming at most three verses."""
    if (seam.get("header") or {}).get("carrier_lost"):
        raise CarrierBroken(f"carrier: {seam['header']['carrier_lost']} verse-band(s) lost their record in simulate()")
    car = seam.get("carrier") or {}
    if set(car) != set(seam.get("bands") or {}):
        raise CarrierBroken(f"carrier: bands {sorted(car)} are not the kept sets' {sorted(seam.get('bands') or {})}")
    n, bad, deep, ocmin, aside, drops, owners, w320b = 0, {}, 0, 0, 0, 0, {}, 0
    plists, llists, prot = protected(), literals(), {"exempt": {}, "skip:protected": {}, "literal": {}}
    for band in sorted(car):
        if set(car[band]) != set(seam["bands"][band]):
            raise CarrierBroken(f"carrier: {band} - its verses are not the kept sets' verses")
        for k, c in car[band].items():
            n += 1
            S, own = set(c["input"]), {o: "input" for o in c["input"]}
            lay_add, base_ = set(), set()
            for st in c["steps"]:
                if st[1] == "replace":
                    S, own = set(st[2]), {o: st[0] for o in st[2]}
                    continue
                if st[0] == "w320" and len(st) > 3:
                    base_ = set(st[3])     # D1: the breaks w320_apply took from SEAM_W320's base layout
                add, rm = set(st[1]), set(st[2])
                if not rm <= S or add & S or (st[0] == "layout" and rm):
                    bad.setdefault("a step's change does not fit the set before it", []).append(f"{band} {k}")
                S = (S - rm) | add
                for o in rm:
                    own.pop(o, None)
                for o in add:
                    own[o] = st[0]
                if st[0] == "layout":
                    lay_add = add
            if S != set(seam["bands"][band][k]):
                bad.setdefault("the replay is not the kept set", []).append(f"{band} {k}")
            for g in c["gaps"]:
                if g[4].startswith(("exempt:", "skip:protected:")):
                    kind, nm = g[4].rsplit(":", 1)
                    if nm not in plists or (kind == "skip:protected") != (g[0] is None):
                        bad.setdefault("a protection entry naming no protection list, or misplaced", []).append(f"{band} {k}")
                    prot[kind][nm] = prot[kind].get(nm, 0) + 1
                elif g[4].startswith("literal:"):
                    nm = g[4].split(":", 1)[1]
                    if nm not in llists:
                        bad.setdefault("a literal: entry naming no verdict list", []).append(f"{band} {k}")
                    prot["literal"][nm] = prot["literal"].get(nm, 0) + 1
            res = resolve(c["gaps"])
            for o in lay_add:
                if not (o in res and res[o][4].startswith("taken")):
                    bad.setdefault("a layout break whose verdict is not taken", []).append(f"{band} {k}")
            for o, g in res.items():
                if g[4].startswith("taken") and o not in lay_add:
                    bad.setdefault("a taken verdict on a seam the layout left whole", []).append(f"{band} {k}")
                if g[4] == "taken" and g[1] >= 1 and any(h[0] == o and h[1] < g[1] and not h[4].startswith(MARKERS)
                                                         for h in c["gaps"]):
                    deep += 1
                if g[4] == "whole:oc-min":
                    ocmin += 1
            for o in S:
                w = own.get(o)
                if w == "layout" and res[o][4] == "taken:aside-close":
                    aside += 1
                if w == "w320" and o in base_:
                    w320b += 1
                owners[w] = owners.get(w, 0) + 1
            drops += sum(1 for g in c["gaps"] if g[4] == "dropped:split-drops")
    if bad:
        raise CarrierBroken("carrier: " + "; ".join(f"{why} ({len(ks)}: {', '.join(ks[:3])})" for why, ks in sorted(bad.items())))
    for what, got in (("a deeper call's taken break superseding its parent's entry (A2)", deep),
                      ("a whole:oc-min seam (A1)", ocmin), ("a break owned by taken:aside-close (A10)", aside),
                      ("a seam a protection list exempted (C4)", sum(prot["exempt"].values())),
                      ("a verse-band a protection list skipped (C4)", sum(prot["skip:protected"].values())),
                      ("a literal: entry, a verdict a list set (C4)", sum(prot["literal"].values()))):
        if not got:
            raise CarrierBroken(f"carrier: must-find from the run - {what}: none found")
    return {"verse_bands": n, "deep_taken": deep, "oc_min_seams": ocmin, "aside_close": aside, "split_drops": drops,
            "w320_from_base": w320b, "owners": dict(sorted(owners.items(), key=lambda x: -x[1])),
            "protected": {kd: dict(sorted(v.items())) for kd, v in prot.items()}}


EVALUATORS = frozenset({"move_gen_breaks", "guard_veto", "_w84_apply", "_m107_site"})   # v5 A6
SETTLE_TESTS = ("cap", "W102_SYL")
FROM_KEPT = ("kept", "evaluator", "discarded")     # v5.1 C6's order


def w17x_from_kept(stamps, calls, chain):
    """A6 / C6: where a W17X_SEEN stamp came from, read through the layout it was evaluated on. `stamps` are its records
    [verse, band, offset, cap, via, the break set of the layout an evaluator weighs or None, the split_line call
    (offset, depth, a, b) or None]; `calls` the split_line calls the kept layout's carrier holds a weighed:w17x entry
    for; `chain` the break sets of every layout on the kept layout's way from its input. kept > evaluator > discarded:
    kept when one record's call is the kept layout's or its evaluator weighed a layout on the kept chain; else evaluator
    when one was made by an evaluator (the function in via); else discarded. Returns (from_kept, via)"""
    for x in stamps:
        if (x[6] is not None and tuple(x[6]) in calls) or (x[5] is not None and x[5] in chain):
            return "kept", x[4]
    for x in stamps:
        if x[4]:
            return "evaluator", x[4]
    return "discarded", None


def _check_settle_rows(settle, withhold):
    """the settle section by shape (A6): verse keys, none withheld; each row [round, offset, cap or None, the tests that
    fired, from_kept, via] - every value a number or from a closed list, never a reason"""
    isint = lambda x: isinstance(x, int) and not isinstance(x, bool)
    for k, rows in settle.items():
        assert _VKEY.fullmatch(k) and k not in withhold, "record: settle - a verse key, or a withheld verse"
        assert isinstance(rows, list) and rows, "record: settle - a verse's rows"
        for r in rows:
            assert isinstance(r, list) and len(r) == 6 and isint(r[0]) and r[0] >= 0 and isint(r[1]) \
                and (r[2] is None or isint(r[2])), "record: settle - a row's round, offset or cap"
            assert isinstance(r[3], list) and r[3] and all(x in SETTLE_TESTS for x in r[3]) and len(set(r[3])) == len(r[3]), \
                "record: settle - a row's tests"
            assert r[4] in FROM_KEPT and (r[5] is None or r[5] in EVALUATORS) and (r[4] != "evaluator" or r[5]), \
                "record: settle - a row's from_kept / via"


# C9's gate (atu-method 2026-12-15): the settle unit as measured at fba3d77. Each of its 31 selects was measured directly on
# the kept layout's own line - all fail their test there, the 16 whose stamp came from a discarded branch included, so
# from_kept = discarded is provenance only. A commit that moves the unit re-measures it, takes the counts to atu-method's
# lenses, and updates this in the same commit
# Re-set 2026-12-16 with SEAM_W130 (atu-method's W130 gate): +1 verse, Alma 18:43 oral offset 89 - W130 joins "for the
# space ..." and the line reaches 17 words, so w172 (2)(a) lapses at 17 words and the as-if seam is taken (FW-ACT)
# Re-set 2026-12-16 with SEAM_NAMED_IN_PP (atu-method's NAMED_IN_PP gate, a99 read of the settle diff): 32 -> 31 selects and
# rows, verses unchanged. Hel 9:26 loses its offset-63 select in both bands - round 3's right-edge fix turns the w171 pair
# weight off at the describing relative's right edge, so the settle has nothing left to veto and the lines are the lensed
# ones; Omni 1:26 gains one at offset 78 in the silent band only (inside SILENT_BAND_RELATIVE_RIGHT_EDGE, unpublished)
SETTLE_UNIT = {"verses": 19, "selects": 31, "rows": 31,
               "hash": "12e476af839103891c5a00e72f2c793f0e2a0f1ea05c35d3608121a9d6d0c418"}


def settle_moved(got, unit=None):
    """C9: the unit's counts and hash against SETTLE_UNIT - [] when they hold, else what moved"""
    unit = unit or SETTLE_UNIT
    return [f"{k} {unit[k]} -> {got[k]}" if k != "hash" else f"hash {unit[k][:12]} -> {got[k][:12]}"
            for k in ("verses", "selects", "rows", "hash") if got.get(k) != unit[k]]


class SettleBroken(Exception):
    """the settle's select rows are malformed, or a must-find from the run is missing"""


def check_settle(seam, must_find=True):
    """A6 / C6 / C9 over provenance-seam.json's settle section: every select row carries offset, cap, test and from_kept
    (by shape); C6's must-find from the run - a stamp of _m107_site's read as kept through the layout it weighed; and
    C9's unit: verses, verse-band selects, offset rows, and the hash over the sorted (verse, band, offset) rows. The
    counts are reported; the gate on them is set once the lenses have them (v5 A6). Raises SettleBroken"""
    import json
    st = seam.get("settle") or {}
    verses, vb, rows = set(), 0, set()
    for band in sorted(st):
        try:
            _check_settle_rows(st[band], frozenset())
        except AssertionError as e:
            raise SettleBroken(f"settle: {band} - {e}")
        for k, rs in st[band].items():
            vb += 1
            verses.add(k)
            rows.update((k, band, r[1]) for r in rs)
    cls = (seam.get("header") or {}).get("w17x_class") or {}
    if must_find and not cls.get("kept _m107_site"):
        raise SettleBroken("settle: must-find from the run - a stamp of _m107_site's read as kept through the layout it "
                           f"weighed (C6): none found (stamps read: {cls})")
    h = hashlib.sha256(json.dumps(sorted(rows)).encode("utf-8")).hexdigest()
    return {"verses": len(verses), "selects": vb, "rows": len(rows), "hash": h, "stamps": dict(sorted(cls.items())),
            "from_kept": {fk: sum(1 for b in st.values() for rs in b.values() for r in rs if r[4] == fk) for fk in FROM_KEPT}}


RECORD_DIR = "legacy-data/provenance"
RECORD_MAX = 30_000_000   # bytes per record file (design v3 sec. 6, must-not size)

# Rule 4p's closed owner list (gold_wall, a96, Stan 2026-12-15; design v5 A4 (b): "every owner in the closed list"). A break
# in a committed record is owned by the verse's input, by a seam_sim step (a _pass name; the layout; a Stan-override
# replace), or by a publish writer of the oral chain (publish_edition's _chained / _run_step / _step labels; gold_layer's
# entry carries verse keys only, never a break). gold_wall's calibration holds this list equal to the names in the code
# (owner_drift), so a new step or writer is added here in the same commit
SEAM_STEPS = frozenset({
    "layout", "stan-override", "gen-move", "insomuch", "w320", "w321", "w319", "w322", "w174", "w121-merge", "frame-veto",
    "input-guard", "g1", "inv-cop", "line-end", "lone-end", "lineend-prep", "aside-stranded", "comparative-than", "w99",
    "a34", "speechframe-tag", "frame-input-join", "w143", "w87b", "aictp", "m107", "pair-join", "w84", "remnant-floor", "w338", "w339", "w130-veto", "w285", "direct-speech", "fj-freeze-on-bound"})
PUBLISH_WRITERS = frozenset({
    "apply_pins", "hold_drift", "attach_amen", "w214", "w218", "series-in-twos", "repeated-opener", "w225", "w212b", "w215",
    "w211", "w205", "w208", "w238", "a79", "set-expression", "w240"})
OWNERS = frozenset({"input", "gold_layer"}) | SEAM_STEPS | PUBLISH_WRITERS


def owner_drift(seam_src, publish_src):
    """the step and writer names in the code against the closed list: (names in the code and not the list, names in the
    list and not the code). seam_sim: every _pass(x, "<name>", ...) and every literal step [name, ...] given to _laid;
    publish_edition: every _chained("<label>", ...), _run_step(oral, script, "<label>"), _step(..., "<label>") outside those
    three functions' own bodies. A name that is not a literal is returned as "(not a literal, <file> l.<n>)", so a step
    whose name the check cannot read is never let through"""
    import ast
    seam, pub = set(), set()
    for n in ast.walk(ast.parse(seam_src)):
        if not (isinstance(n, ast.Call) and isinstance(n.func, ast.Name)):
            continue
        if n.func.id == "_pass" and len(n.args) >= 2:
            a = n.args[1]
            seam.add(a.value if isinstance(a, ast.Constant) and isinstance(a.value, str) else f"(not a literal, seam_sim l.{n.lineno})")
        elif n.func.id == "_laid" and len(n.args) >= 3:
            for m in ast.walk(n.args[2]):
                if isinstance(m, ast.List) and m.elts and isinstance(m.elts[0], ast.Constant) and isinstance(m.elts[0].value, str):
                    seam.add(m.elts[0].value)
    WHERE = {"_chained": 0, "_run_step": 2, "_step": 5}
    tree = ast.parse(publish_src)
    inside = {id(m) for f in ast.walk(tree) if isinstance(f, ast.FunctionDef) and f.name in WHERE for m in ast.walk(f)}
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in WHERE and id(n) not in inside:
            i = WHERE[n.func.id]
            a = n.args[i] if len(n.args) > i else None
            pub.add(a.value if isinstance(a, ast.Constant) and isinstance(a.value, str)
                    else f"(not a literal, publish_edition l.{n.lineno})")
    code = seam | pub
    listed = SEAM_STEPS | PUBLISH_WRITERS
    return sorted(code - listed), sorted(listed - code)


def header_hash(hdr):
    """sha256 of the header as written (sorted keys) - the L1 staging assertion compares it with the closed record"""
    import json
    return hashlib.sha256(json.dumps(hdr, sort_keys=True).encode("utf-8")).hexdigest()


_WRITER = re.compile(r"[a-z0-9][a-z0-9_-]{0,39}")
_VKEY = re.compile(r"\d\d-[a-z0-9_]+-2020-sb-v5\.txt \d+:\d+")
_BOOKF = re.compile(r"\d\d-[a-z0-9_]+-2020-sb-v5\.txt")
_HEX = re.compile(r"[0-9a-f]{40}|[0-9a-f]{64}")
_ABOUT = ("step provenance (4-process/design-step-provenance-v5.1-2026-12-14.md): each writer's changed verses, break "
          "sets before and after, line starts in al() units")
# the seam_sim section's closed vocabulary (b00e07b's carrier; v3 sec. 2 as amended by v4 / v5 / v5.1)
SEAM_VERDICTS = frozenset({
    "skip:backtrack-set", "skip:forbid", "skip:sa-under", "skip:frame-whole", "skip:outer-frame", "skip:a73-tail",
    "floor:side-under-3", "shut:fj-short-clause", "shut:bar-comp-fix", "shut:outer-open", "shut:outer-content",
    "shut:outer-content2", "shut:w121-a95-line", "scored", "scored:rel-end-demoted", "whole:pressure", "whole:depth", "whole:oc-min",
    "call:whole:pressure", "call:whole:depth", "call:no-seam", "call:review", "call:whole:threshold", "backtrack:w57d",
    "backtrack:outer-content-frame", "backtrack:aside-refused", "held:join-default", "held:a21-neg-ceiling",
    "released:r5-ceiling", "retry:threshold", "taken", "taken:aside-close", "dropped:split-drops", "weighed:w17x"})
KEY_NAMES = frozenset({"rank", "score", "balance", "offset", "w102:score-first", "frame-join-yield", "w124-v4-short-join",
                       "outer-lean", "outer-content-release",
                       "rel-end"})      # SEAM_OUTER_RULED_PHRASE's pair key: REL_END's demotion as a key part
_UNTAGGED = re.compile(r"untagged-bar:[0-9a-f]{12}")


class UnmappedTag(Exception):
    """a seam bar's tag with no row in the committed tag table, or an untagged reason not on its list"""


def public_seam(carrier_band, rows, untagged):
    """the record's seam_sim section for one band (D3): each verse-band's input breaks, carrier entries and steps, with
    every bar tag mapped to its public ID through the committed tag table (provenance_tags.json, C8). A tag with no row,
    or an untagged reason whose hash is not on the committed list, raises UnmappedTag - printing only the tag's first
    word, or the hash (v4 A3, v5 A3)"""
    out, miss, unk = {}, set(), set()
    for k, c in carrier_band.items():
        gaps = []
        for g in c["gaps"]:
            v = g[4]
            if v.startswith(("barred:", "undecided:")):
                kind, tag = v.split(":", 1)
                if not (rows.get(tag) or {}).get("id"):
                    miss.add(tag.split()[0] if tag.split() else "(empty)")
                    continue
                v = f"{kind}:{rows[tag]['id']}"
            elif v.startswith("untagged-bar:") and v.split(":", 1)[1] not in untagged:
                unk.add(v.split(":", 1)[1])
            gaps.append(list(g[:4]) + [v] + list(g[5:]))
        out[k] = {"input": list(c["input"]), "gaps": gaps, "steps": c["steps"]}
    if miss or unk:
        raise UnmappedTag(f"tag table: {len(miss)} tag(s) with no row (first words: {sorted(miss)}); "
                          f"{len(unk)} untagged reason(s) not on the list (hashes: {sorted(unk)})")
    return out


def _check_seam(seam, withhold, ids):
    """the seam_sim section by shape (D3): verse keys; input offsets; entries [offset or None, depth, a, b, verdict
    (, detail)] with the verdict from the closed vocabulary, a bar's public ID from the tag table, or an untagged hash;
    a scored entry's detail only its key's numbers, the key's part names and the winning offset; steps [name, added,
    removed (, from the base layout)] or [name, 'replace', set]"""
    isint = lambda x: isinstance(x, int) and not isinstance(x, bool)
    ints = lambda xs: isinstance(xs, list) and all(isint(x) for x in xs)
    for k, c in seam.items():
        assert _VKEY.fullmatch(k) and k not in withhold, "record: seam - a verse key, or a withheld verse"
        assert set(c) == {"input", "gaps", "steps"} and ints(c["input"]), "record: seam - a verse-band's keys or input"
        for g in c["gaps"]:
            assert isinstance(g, list) and len(g) in (5, 6) and (g[0] is None or isint(g[0])) and all(isint(x) for x in g[1:4]), \
                "record: seam - an entry's shape"
            v = g[4]
            ok = v in SEAM_VERDICTS or bool(_UNTAGGED.fullmatch(v)) or (
                v.startswith(("barred:", "undecided:")) and v.split(":", 1)[1] in ids) or (
                v.startswith(("exempt:", "skip:protected:")) and v.rsplit(":", 1)[1] in protected()) or (
                v.startswith("literal:") and v.split(":", 1)[1] in literals())
            assert ok, f"record: seam - a verdict outside the vocabulary and the tag table ({v.split(':')[0]})"
            if len(g) == 6:
                d = g[5]
                assert v.startswith("scored") and set(d) == {"key", "names", "won"} and set(d["names"]) <= KEY_NAMES \
                    and all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in d["key"]) \
                    and (d["won"] is None or isint(d["won"])), "record: seam - a scored entry's detail"
        for st in c["steps"]:
            assert isinstance(st, list) and _WRITER.fullmatch(st[0]), "record: seam - a step's name"
            assert (st[1] == "replace" and len(st) == 3 and ints(st[2])) or (
                ints(st[1]) and ints(st[2]) and (len(st) == 3 or (len(st) == 4 and ints(st[3])))), "record: seam - a step"


def check_public(rec, withhold=frozenset(), ids=frozenset()):
    """the record is a public file (atu-method 2026-12-14): it may carry writer names, verse keys, book-file names,
    hashes, offsets, counts and the seam section's closed vocabulary and tag-table IDs only - never a reason from a pin,
    hold or override (some carry another witness's strings), nor a bar's reason text - and no withheld verse (a pending
    retest draw). Checked by shape, every key and value. Raises AssertionError."""
    assert set(rec) == {"about", "band", "header", "withheld", "writers", "seam", "settle"}, f"record: keys {sorted(rec)}"
    _check_seam(rec["seam"], withhold, ids)
    _check_settle_rows(rec["settle"], withhold)
    assert rec["about"] == _ABOUT and rec["band"] in ("oral", "silent"), "record: about / band"
    assert isinstance(rec["withheld"], int) and not isinstance(rec["withheld"], bool), "record: withheld is a count"
    h = rec["header"]
    assert set(h) == {"build_commit", "v4_assembled_sha256", "dry", "read", "gold_json_sha256", "published"}, \
        f"record: header keys {sorted(h)}"
    assert h["published"] == GOLD_PUBLISHED and (h["gold_json_sha256"] is None or _HEX.fullmatch(h["gold_json_sha256"])), \
        "record: header gold"
    assert _HEX.fullmatch(h["build_commit"]) and _HEX.fullmatch(h["v4_assembled_sha256"]), "record: header hashes"
    assert isinstance(h["dry"], bool), "record: header dry"
    assert all(_BOOKF.fullmatch(k) and _HEX.fullmatch(v) for k, v in h["read"].items()), "record: header read"
    srcs, lnames = protect_sources(), literals()
    for w in rec["writers"]:
        assert {"writer", "verses", "protected"} <= set(w) <= {"writer", "verses", "protected", "literal"} and \
            _WRITER.fullmatch(w["writer"]), \
            f"record: a writer entry is not a name, its verses, its protected (and literal) ({len(str(w.get('writer')))} chars)"
        assert "literal" not in w or (w["literal"] and w["writer"] != "gold_layer" and all(
            s in lnames and isinstance(v, list) and all(isinstance(k, str) and _VKEY.fullmatch(k) and k not in withhold
                                                        for k in v) for s, v in w["literal"].items())), \
            "record: a literal entry naming no verdict list, empty, on gold_layer, or with a withheld verse (C4)"
        assert isinstance(w["protected"], dict) and all(s in srcs and isinstance(v, list) for s, v in w["protected"].items()), \
            "record: a protected source outside the closed vocabulary (C4)"
        for v in w["protected"].values():
            assert all(isinstance(k, str) and _VKEY.fullmatch(k) and k not in withhold for k in v), \
                "record: a protected verse key, or a withheld verse"
        assert w["writer"] != "gold_layer" or (w["verses"] == {} and len(w["protected"]) <= 1), \
            "record: the gold_layer entry carries gold verse keys under its one source only, never a break set (C4 (5))"
        for k, ba in w["verses"].items():
            assert _VKEY.fullmatch(k), "record: a verse key is not '<book file> c:v'"
            assert k not in withhold, "record: a withheld verse (pending retest draw) has an entry"
            assert len(ba) == 2 and all(s is None or (isinstance(s, list) and all(isinstance(o, int) and
                                        not isinstance(o, bool) for o in s)) for s in ba), "record: a set is not offsets"


def write_records(records, folder, withhold=frozenset(), ids=frozenset()):
    """write each band's record as step-provenance-<band>.json into folder; returns the paths. Refuses a record that
    fails check_public, and a file over RECORD_MAX bytes."""
    import json
    Path(folder).mkdir(parents=True, exist_ok=True)
    out = []
    for rec in records:
        check_public(rec, withhold, ids)
        p = Path(folder) / f"step-provenance-{rec['band']}.json"
        txt = json.dumps(rec, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
        assert len(txt.encode("utf-8")) < RECORD_MAX, f"record {p.name}: {len(txt):,} bytes, over {RECORD_MAX:,} (v3 sec. 6)"
        p.write_text(txt, encoding="utf-8")
        out.append(p)
    return out


def check_staged(folder, bands, hdr):
    """L1's provenance assertion (v5 A4 L1): every band's record file is present in the staging folder, and its header's
    hash equals the closed record's. Raises AssertionError."""
    import json
    for b in bands:
        p = Path(folder) / f"step-provenance-{b}.json"
        assert p.exists(), f"staging {folder}: {p.name} missing (L1)"
        got = header_hash(json.loads(p.read_text(encoding="utf-8"))["header"])
        assert got == header_hash(hdr), f"staging {folder}: {p.name}'s header is not the closed record's (L1)"


def _calibrate():
    """m23: must-find - an uncovered write between two writers, and one after the last; must-not - covered writes"""
    with tempfile.TemporaryDirectory() as td:
        d = Path(td)
        f = d / "01-x-2020-sb-v5.txt"
        f.write_text("Header\n\n1:1\nAnd it came to pass\nthat he went\n\n1:2\nAnd he did go forth\n", encoding="utf-8")

        def join_first(folder):
            p = Path(folder) / f.name
            p.write_text(p.read_text(encoding="utf-8").replace("to pass\nthat", "to pass that"), encoding="utf-8")
        ch = Chain(d)
        ch.step("w-a", join_first, d)
        ch.step("w-b", lambda: None)
        assert ch.links[0][1] == [f"{f.name} 1:1"] and ch.links[1][1] == [], \
            f"calibration: step chain - the covered write is recorded on its writer ({ch.links})"
        ch.close()
        # the record: the covered write's entry carries the set before and after; it replays to the closed folder; the
        # staged pair passes L1's check, and a missing band file or a different header is refused
        hdr = {"build_commit": "a" * 40, "v4_assembled_sha256": "b" * 64, "dry": True, "read": dict(ch.start_hashes),
               "gold_json_sha256": None, "published": GOLD_PUBLISHED}
        rec = ch.record(hdr, "oral")
        assert all(w["protected"] == {} for w in rec["writers"]), "calibration: C4 - no protect() call, no protected entry"
        e = rec["writers"][0]["verses"][f"{f.name} 1:1"]
        assert rec["writers"][0]["writer"] == "w-a" and e[0] != e[1] and len(e[1]) == len(e[0]) - 1 \
            and rec["writers"][1]["verses"] == {} and rec["withheld"] == 0, \
            f"calibration: record - the writer's entry ({rec['writers']})"
        # C4: a writer's protect() records land under it, by source; the gold entry carries keys only; a withheld verse leaves
        # both and is counted
        chp = Chain(d)
        chp.step("w-p", lambda: protect("final-pins.json", [f"{f.name} 1:2", f"{f.name} 1:1"]))
        chp.close()
        rp = chp.record(hdr, "oral", withhold=frozenset({f"{f.name} 1:1"}),
                        gold=("final-pins.json", [f"{f.name} 1:2", f"{f.name} 1:1"]))
        assert rp["writers"][0]["protected"] == {"final-pins.json": [f"{f.name} 1:2"]} and rp["writers"][1] == {
            "writer": "gold_layer", "verses": {}, "protected": {"final-pins.json": [f"{f.name} 1:2"]}} and rp["withheld"] == 1, \
            f"calibration: C4 - protected and gold entries ({rp['writers']}, withheld {rp['withheld']})"
        check_public(rp, frozenset({f"{f.name} 1:1"}))
        import copy
        chl = Chain(d)
        chl.step("w-l", lambda: literal("_LISTED", [f"{f.name} 1:2"]))
        chl.close()
        rl = chl.record(hdr, "oral")
        assert rl["writers"][0]["literal"] == {"_LISTED": [f"{f.name} 1:2"]} and "literal" not in rp["writers"][0], \
            f"calibration: C4 - a step's literal() records, and none where it made none ({rl['writers']})"
        check_public(rl)
        for name_, plant_ in (("a literal entry naming a protection list", {"PAIR_HELD": [f"{f.name} 1:2"]}),
                              ("an empty literal entry", {})):
            r_l = copy.deepcopy(rl)
            r_l["writers"][0]["literal"] = plant_
            try:
                check_public(r_l)
                raise AssertionError(f"calibration: C4 - {name_} must be refused")
            except AssertionError as x:
                assert "literal" in str(x), str(x)
        # a pending retest draw leaves the record (only its count stays), and a record that still names it is refused
        wk = frozenset({f"{f.name} 1:1"})
        rw = ch.record(hdr, "oral", withhold=wk)
        assert rw["withheld"] == 1 and all(f"{f.name} 1:1" not in w["verses"] for w in rw["writers"]), \
            f"calibration: withhold - a pending draw must leave the record ({rw['writers']})"
        # public shape: reason text as a writer name, an extra key, a string in a set, a non-verse key - each refused
        import copy
        bad = []
        for name, plant in (("withheld verse", None),
                            ("reason as writer", lambda r: r["writers"][0].update(writer="held: the other witness breaks here")),
                            ("extra reason key", lambda r: r["writers"][0].update(reason="pin ruling")),
                            ("string in a set", lambda r: r["writers"][0]["verses"][f"{f.name} 1:1"].__setitem__(1, ["x"])),
                            ("reason as verse key", lambda r: r["writers"][0]["verses"].update({"see Skousen 1:1": [None, []]})),
                            ("reason as a protected source",
                             lambda r: r["writers"][0]["protected"].update({"held: the other witness": [f"{f.name} 1:2"]})),
                            ("an unknown protected source", lambda r: r["writers"][0]["protected"].update({"NOT_A_LIST": []})),
                            ("a break set under gold_layer", lambda r: r["writers"].append(
                                {"writer": "gold_layer", "verses": {f"{f.name} 1:2": [[1], [2]]}, "protected": {}})),
                            ("two sources under gold_layer", lambda r: r["writers"].append(
                                {"writer": "gold_layer", "verses": {},
                                 "protected": {"final-pins.json": [], "held-lines.json": []}})),
                            ("a header without the published line", lambda r: r["header"].update(published="x"))):
            r = copy.deepcopy(rec)
            if plant is not None:
                plant(r)
            try:
                check_public(r, wk if plant is None else frozenset())
                bad.append(name)
            except AssertionError:
                pass
        assert not bad, f"calibration: public shape - must refuse {bad}"
        check_public(rec)
        sil = Chain(d)
        sil.close()
        out = Path(td) / "_staged"
        try:
            write_records([rec], Path(td) / "_refused", withhold=wk)
            raise AssertionError("calibration: write_records - a record naming a withheld verse must be refused")
        except AssertionError as x:
            assert "withheld" in str(x), str(x)
        write_records([rec, sil.record(hdr, "silent")], out)
        check_staged(out, ("oral", "silent"), hdr)
        try:
            check_staged(out, ("oral", "silent"), dict(hdr, dry=False))
            raise AssertionError("calibration: L1 - a header that is not the closed record's must be refused")
        except AssertionError as x:
            assert "header is not" in str(x), str(x)
        (out / "step-provenance-silent.json").unlink()
        try:
            check_staged(out, ("oral", "silent"), hdr)
            raise AssertionError("calibration: L1 - a missing band file must be refused")
        except AssertionError as x:
            assert "missing" in str(x), str(x)
        ch.moves[0][f"{f.name} 1:1"] = (ch.moves[0][f"{f.name} 1:1"][0], (99,))
        try:
            ch.record(hdr, "oral")
            raise AssertionError("calibration: record - an entry that does not replay to the closed folder must be red")
        except AssertionError as x:
            assert "replay" in str(x), str(x)
        # A7: the read-back passes on seam_sim's own sets; a changed kept set, a missing verse-band and a wrong count are red
        st0 = Chain(d).start_sets
        good = {"header": {"iterations": 2 * len(st0)}, "bands": {b: {k: list(v) for k, v in st0.items()}
                                                                   for b in ("oral", "silent")}}
        assert read_back(good, {"oral": st0, "silent": st0}) == 2 * len(st0), "calibration: A7 - the read-back must pass"
        import copy
        k0 = f"{f.name} 1:1"
        for name, plant in (("a changed kept set", lambda s: s["bands"]["oral"].__setitem__(k0, [1])),
                            ("a missing verse-band", lambda s: (s["bands"]["silent"].pop(k0),
                                                                s["header"].__setitem__("iterations", 2 * len(st0) - 1))),
                            ("a wrong count", lambda s: s["header"].__setitem__("iterations", 2 * len(st0) + 1))):
            s_ = copy.deepcopy(good)
            plant(s_)
            try:
                read_back(s_, {"oral": st0, "silent": st0})
                raise AssertionError(f"calibration: A7 - {name} must be red")
            except ReadBackMismatch:
                pass
        # the carrier (A1 / A2 / A10): line 1 [0, 10) takes 5; line 2 [10, 30) takes 25 at depth 0, its left part takes 20
        # at depth 1 (superseding the parent's scored entry), an aside close at 22 inside [20, 25), and its right part is
        # an oc-min literal with a seam at 27
        gp = [[5, 0, 0, 10, "taken"], [20, 0, 10, 30, "scored", {}], [25, 0, 10, 30, "taken"], [20, 1, 10, 25, "taken"],
              [27, 1, 25, 30, "whole:oc-min"], [22, 2, 20, 25, "whole:pressure"], [22, 2, 20, 25, "taken:aside-close"],
              [None, 2, 20, 25, "call:whole:pressure"], [27, 1, 25, 30, "exempt:PAIR_HELD"],
              [None, 0, 0, 0, "skip:protected:STAN_OV_VERSES"], [27, 1, 25, 30, "literal:W93_BOUND"],
              [None, 0, 0, 0, "literal:_LISTED"]]
        cg = {"header": {"iterations": 1, "carrier_lost": 0}, "bands": {"oral": {"k": [5, 10, 20, 22, 25]}},
              "carrier": {"oral": {"k": {"input": [10], "gaps": gp, "steps": [["layout", [5, 20, 22, 25], []]]}}}}
        r_ = resolve(gp)
        assert r_[20][4] == "taken" and r_[20][1] == 1 and r_[22][4] == "taken:aside-close" and None not in r_, \
            f"calibration: A2 - the deepest entry, the later at one depth ({r_})"
        cc = check_carrier(cg)
        assert cc["deep_taken"] == 1 and cc["oc_min_seams"] == 1 and cc["aside_close"] == 1 and cc["protected"] == {
            "exempt": {"PAIR_HELD": 1}, "skip:protected": {"STAN_OV_VERSES": 1},
            "literal": {"W93_BOUND": 1, "_LISTED": 1}}, f"calibration: carrier ({cc})"
        assert r_[27][4] == "whole:oc-min", f"calibration: C4 - resolve must skip exempt: and literal: entries ({r_[27]})"
        for name, plant in (("a kept set the replay does not give", lambda s: s["bands"]["oral"]["k"].append(27)),
                            ("a layout break whose verdict is not taken",
                             lambda s: s["carrier"]["oral"]["k"]["gaps"].append([25, 0, 10, 30, "scored", {}])),
                            ("a lost carrier", lambda s: s["header"].__setitem__("carrier_lost", 1)),
                            ("a taken verdict on a seam left whole",
                             lambda s: s["carrier"]["oral"]["k"]["gaps"].append([27, 2, 25, 30, "taken"])),
                            ("no aside close (the must-find)",
                             lambda s: s["carrier"]["oral"]["k"]["gaps"][6].__setitem__(4, "taken")),
                            ("an exempt entry naming a verdict list", lambda s: s["carrier"]["oral"]["k"]["gaps"][8]
                             .__setitem__(4, "exempt:W93_BOUND")),
                            ("a skip:protected entry on a seam", lambda s: s["carrier"]["oral"]["k"]["gaps"][9]
                             .__setitem__(0, 27)),
                            ("no exempt entry (the must-find)", lambda s: s["carrier"]["oral"]["k"]["gaps"].pop(8)),
                            ("a literal entry naming a protection list", lambda s: s["carrier"]["oral"]["k"]["gaps"][10]
                             .__setitem__(4, "literal:PAIR_HELD")),
                            ("no literal entry (the must-find)", lambda s: s["carrier"]["oral"]["k"].__setitem__(
                                "gaps", s["carrier"]["oral"]["k"]["gaps"][:10]))):
            s_ = copy.deepcopy(cg)
            plant(s_)
            try:
                check_carrier(s_)
                raise AssertionError(f"calibration: carrier - {name} must be red")
            except CarrierBroken as x:
                assert name != "no aside close (the must-find)" or "must-find" in str(x), str(x)
        # the record's seam section (D3, C8): tags map to their public IDs; the shape check refuses reason text in a verdict,
        # a raw tag, a detail off a scored entry, an unknown key part and a withheld verse; an unmapped tag or an unknown
        # untagged reason stops the mapping
        vk = f"{f.name} 1:1"
        rows_ = {"w128 (ii) applied to a pair topic: unruled, review": {"id": "w128 (ii)"}}
        ids_ = {"w128 (ii)"}
        cb = {vk: {"input": [10], "steps": [["layout", [5], []]],
                   "gaps": [[5, 0, 0, 10, "barred:w128 (ii) applied to a pair topic: unruled, review"],
                            [7, 0, 0, 10, "scored", {"key": [1, 2.5, -1, -7], "names": ["rank", "score", "balance", "offset"],
                                                     "won": 5}], [None, 0, 0, 10, "call:no-seam"]]}}
        ps = public_seam(cb, rows_, set())
        assert ps[vk]["gaps"][0][4] == "barred:w128 (ii)", f"calibration: seam section - tag mapping ({ps[vk]['gaps'][0]})"
        _check_seam(ps, frozenset(), ids_)
        bad = []
        for name, plant in (("raw tag text", lambda s: s[vk]["gaps"][0].__setitem__(4, "barred:w128 (ii) applied to a pair")),
                            ("reason text as a verdict", lambda s: s[vk]["gaps"].append([6, 0, 0, 10, "held: and the words"])),
                            ("an exempt entry naming no protection list",
                             lambda s: s[vk]["gaps"].append([6, 0, 0, 10, "exempt:the other witness breaks here"])),
                            ("a literal entry naming no verdict list",
                             lambda s: s[vk]["gaps"].append([6, 0, 0, 10, "literal:the other witness breaks here"])),
                            ("a detail off a scored entry",
                             lambda s: s[vk]["gaps"][0].append({"key": [], "names": [], "won": None})),
                            ("an unknown key part", lambda s: s[vk]["gaps"][1][5]["names"].append("why")),
                            ("a withheld verse", None)):
            s_ = copy.deepcopy(ps)
            if plant is not None:
                plant(s_)
            try:
                _check_seam(s_, frozenset({vk}) if plant is None else frozenset(), ids_)
                bad.append(name)
            except AssertionError:
                pass
        assert not bad, f"calibration: seam section - must refuse {bad}"
        for name, cb_, unt in (("an unmapped tag", {vk: dict(cb[vk], gaps=[[5, 0, 0, 10, "barred:grammar FW-NEW"]])}, set()),
                               ("an unknown untagged reason", {vk: dict(cb[vk], gaps=[[5, 0, 0, 10, "untagged-bar:0123456789ab"]])},
                                {"ba9876543210"})):
            try:
                public_seam(cb_, rows_, unt)
                raise AssertionError(f"calibration: seam section - {name} must stop the mapping")
            except UnmappedTag as x:
                assert "and the words" not in str(x), str(x)
        assert public_seam({vk: dict(cb[vk], gaps=[[5, 0, 0, 10, "untagged-bar:0123456789ab"]])}, rows_,
                           {"0123456789ab"})[vk]["gaps"][0][4] == "untagged-bar:0123456789ab", "calibration: a known untagged hash"
        # A6 / C6: a stamp's source, read through the layout it weighed - kept > evaluator > discarded
        L0, L1 = frozenset({5}), frozenset({5, 9})
        chain_, call_ = {frozenset(), L0}, (9, 1, 0, 20)
        sl_ = [vk, "oral", 9, 12, None, None, call_]
        assert w17x_from_kept([sl_], {call_}, chain_) == ("kept", None), "calibration: A6 - a kept split_line stamp"
        assert w17x_from_kept([sl_], set(), chain_) == ("discarded", None), "calibration: A6 - a dropped split_line stamp"
        assert w17x_from_kept([[vk, "oral", 9, 12, "_m107_site", L0, None]], set(), chain_) == ("kept", "_m107_site"), \
            "calibration: A6 - an _m107_site stamp on the kept chain reads kept (the run's must-find, in shape)"
        for fn_ in ("move_gen_breaks", "guard_veto", "_w84_apply"):     # planted: no stamps of theirs in the run (C6)
            assert w17x_from_kept([[vk, "oral", 9, 12, fn_, L1, None]], set(), chain_) == ("evaluator", fn_), \
                f"calibration: A6 - {fn_}'s stamp off the kept chain reads evaluator"
        ev_ = [vk, "oral", 9, 12, "guard_veto", L1, None]
        assert w17x_from_kept([ev_, sl_], {call_}, chain_) == ("kept", None), "calibration: C6 - kept before evaluator"
        assert w17x_from_kept([sl_, ev_], set(), chain_) == ("evaluator", "guard_veto"), "calibration: C6 - evaluator before discarded"
        # the weighed:w17x marker is no seam's verdict
        assert resolve([[9, 1, 0, 20, "weighed:w17x"], [9, 0, 0, 20, "scored"]])[9][4] == "scored", \
            "calibration: A6 - resolve must skip a weighed:w17x marker"
        # the settle rows by shape (A6), and C9's unit
        set_ = {vk: [[0, 9, 12, ["cap"], "kept", None], [1, 14, None, ["W102_SYL"], "evaluator", "guard_veto"]]}
        _check_settle_rows(set_, frozenset())
        bad = []
        for name, plant in (("a reason as via", lambda s: s[vk][0].__setitem__(5, "held: and the words")),
                            ("an unknown test", lambda s: s[vk][0].__setitem__(3, ["cap", "why"])),
                            ("evaluator with no via", lambda s: s[vk][1].__setitem__(5, None)),
                            ("a seventh field", lambda s: s[vk][0].append("x")),
                            ("a withheld verse", None)):
            s_ = copy.deepcopy(set_)
            if plant is not None:
                plant(s_)
            try:
                _check_settle_rows(s_, frozenset({vk}) if plant is None else frozenset())
                bad.append(name)
            except AssertionError:
                pass
        assert not bad, f"calibration: settle rows - must refuse {bad}"
        sd_ = {"header": {"w17x_class": {"kept _m107_site": 1}}, "settle": {"oral": set_, "silent": {vk: set_[vk][:1]}}}
        c9_ = check_settle(sd_)
        assert (c9_["verses"], c9_["selects"], c9_["rows"]) == (1, 2, 3), f"calibration: C9 - the unit's counts ({c9_})"
        sd2_ = copy.deepcopy(sd_)
        sd2_["settle"]["oral"][vk].reverse()
        assert check_settle(sd2_)["hash"] == c9_["hash"], "calibration: C9 - the hash is over the sorted rows"
        sd2_["settle"]["oral"][vk][0][1] = 15
        assert check_settle(sd2_)["hash"] != c9_["hash"], "calibration: C9 - a moved offset changes the hash"
        assert settle_moved(c9_, c9_) == [], "calibration: C9's gate - the same unit holds"
        assert settle_moved(check_settle(sd2_), c9_) == [f"hash {c9_['hash'][:12]} -> {check_settle(sd2_)['hash'][:12]}"], \
            "calibration: C9's gate - a moved offset alone must be caught"
        assert settle_moved(dict(c9_, verses=2), c9_)[0] == "verses 1 -> 2", "calibration: C9's gate - a count moved"
        try:
            check_settle({"header": {"w17x_class": {"evaluator _m107_site": 3}}, "settle": {}})
            raise AssertionError("calibration: C6 - a run with no kept _m107_site stamp must fail the must-find")
        except SettleBroken:
            pass
        # must-find: a write between w-c and w-d
        ch = Chain(d)
        ch.step("w-c", lambda: None)
        f.write_text(f.read_text(encoding="utf-8").replace("And he did go forth", "And he did\ngo forth"), encoding="utf-8")
        try:
            ch.step("w-d", lambda: None)
            raise AssertionError("calibration: step chain - an uncovered write between two writers must be red")
        except ChainBroken as e:
            assert "between 'w-c' and 'w-d'" in str(e) and "1:2" in str(e), f"calibration: step chain - the red names ({e})"
        # must-find: a write after the last writer, at close()
        ch = Chain(d)
        ch.step("w-e", lambda: None)
        f.write_text(f.read_text(encoding="utf-8") + "\n", encoding="utf-8")   # bytes only, no break
        try:
            ch.close()
            raise AssertionError("calibration: step chain - a write after the last writer must be red at close()")
        except ChainBroken as e:
            assert "0 verse(s)" in str(e) and "1 file(s)" in str(e), f"calibration: step chain - bytes-only write ({e})"
        # header: the tree hash moves with a changed byte, an added file and a rename; the read hashes are the start's
        f.write_text("Header\n\n1:1\nAnd it came to pass\nthat he went\n", encoding="utf-8")
        h0 = tree_hash(d)
        assert tree_hash(d) == h0, "calibration: header - the tree hash is stable"
        f.write_text(f.read_text(encoding="utf-8") + " ", encoding="utf-8")
        h1 = tree_hash(d)
        assert h1 != h0, "calibration: header - a changed byte must change the tree hash"
        (d / "02-y-2020-sb-v5.txt").write_text("1:1\nx\n", encoding="utf-8")
        assert tree_hash(d) != h1, "calibration: header - an added file must change the tree hash"
        (d / "02-y-2020-sb-v5.txt").rename(d / "03-y-2020-sb-v5.txt")
        h2 = tree_hash(d)
        (d / "03-y-2020-sb-v5.txt").rename(d / "02-y-2020-sb-v5.txt")
        assert tree_hash(d) != h2, "calibration: header - a renamed file must change the tree hash"
        ch = Chain(d)
        start = dict(ch.start_hashes)
        ch.step("w-f", lambda: f.write_text(f.read_text(encoding="utf-8").replace("to pass\nthat", "to pass that"),
                                            encoding="utf-8"))
        repo = Path(td) / "_repo"
        (repo / V4_ASSEMBLED).mkdir(parents=True)
        (repo / V4_ASSEMBLED / "01-x-2020-sb-v5.txt").write_text("1:1\nAnd it came to pass\n", encoding="utf-8")
        hd = header(repo, True, ch, git=lambda a: "abc123\n")
        assert hd["gold_json_sha256"] is None and hd["published"] == GOLD_PUBLISHED, f"calibration: header gold ({hd})"
        assert header(repo, True, ch, git=lambda a: "abc123\n", gold=f)["gold_json_sha256"] == hashlib.sha256(
            f.read_bytes()).hexdigest(), "calibration: header - gold.json's sha256"
        assert hd["build_commit"] == "abc123" and hd["dry"] is True and hd["read"] == start \
            and hd["read"][f.name] != ch.prev[1][f.name], f"calibration: header - read hashes are the chain's start ({hd})"
        (repo / V4_ASSEMBLED / "01-x-2020-sb-v5.txt").write_text("1:1\nAnd it came\nto pass\n", encoding="utf-8")
        assert header(repo, False, ch, git=lambda a: "abc123\n")["v4_assembled_sha256"] != hd["v4_assembled_sha256"], \
            "calibration: header - a regenerated v4-assembled must change its hash (stale at commit time)"
        # C2's dirty guard: modified, added and untracked paths found; a clean status passes
        assert v4_dirty("") == [], "calibration: C2 - a clean v4-assembled must pass"
        st = f" M {V4_ASSEMBLED}/01-x.txt\n?? {V4_ASSEMBLED}/new.txt\nD  {V4_ASSEMBLED}/02-y.txt\n"
        assert v4_dirty(st) == [f"{V4_ASSEMBLED}/01-x.txt", f"{V4_ASSEMBLED}/new.txt", f"{V4_ASSEMBLED}/02-y.txt"], \
            f"calibration: C2 - modified, untracked and deleted paths must be found ({v4_dirty(st)})"
        # C3: two breaks at one al() offset are refused
        f.write_text("1:1\nAnd he said\n--\nthat\n", encoding="utf-8")
        try:
            snapshot(d)
            raise AssertionError("calibration: C3 - two breaks at one al() offset must be refused")
        except OffsetCollision:
            pass


_calibrate()
