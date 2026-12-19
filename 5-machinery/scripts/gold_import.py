"""Import Stan's frozen gold into data/gold/gold.json (publication (b); design r3 / r4 and both lenses' conditions).

    python gold_import.py --gold <private gold-study folder> --data <page data folder> [--dry-run]

A chapter is imported when its current freeze (S.sections[ch].sha256) is not the one gold.json last imported for it:
  - dev chapter: at once (w303 (3)(a), "publishes at once");
  - test chapter: only once its w304 score exists (gold_source.scored, checked BEFORE the frozen file is opened; w304
    (1)(a)); until then nothing of it is read past S.split and the section's four fields;
  - any other split: skipped, named.
A freeze whose version is not above the chapter's last imported version is refused.

Per verse (the page's words, data-<slug>.js; the frozen gold marks {gap: "b" | "u"}):
  - the lines are cut from the PRE-GOLD verse text (data/text-files/v5-pregold: the generator's text after the editorial
    cross-verse merges, F7 / N4) at the gold breaks, so the words are the pre-gold verse's by construction. A verse whose
    page words do not align with its pre-gold text (it sits inside a cross-verse merge bound, cross-verse-merges.json) is
    held, with that reason;
  - an unsure gap ("u") takes the pre-gold line's choice here, at import, and is never recomputed (w317: the line changes
    only when Stan freezes again); each choice is logged privately (backend/gold-unsure-<slug>.json);
  - a typographic defect - a line with no word (a lone "--") or a line ending in an opening bracket - holds THAT verse
    with the reason, the rest of the chapter publishes, and the verse goes to Stan as a question in
    backend/replies-readers-bofm.json (F2 / F3; not a w317 (4) reopen).
Notes to Stan's page (F3; replies-readers-bofm.json, shown on a committed verse): each unsure choice with the words either
side of its gap, each hold other than a retest draw (never noted: blinding, w304 (2)(a)), and the chapter's publish note
on its first verse not held for a retest (live / not live / refused, upserted by id; written by gold_publish.py once the
outcome is known, run(post=False)). A new version's notes replace the chapter's earlier ones; a posted question is kept.
Retest draws (T5, w318): held = every not-done draw in the chapter, and every done draw closed by "pass k" while gold.json
has no freeze entry for the chapter with pass >= k (the entry being written counts). Release happens only in
release_done_retest (one named function, w318 (a)); every release is logged privately. A draw whose chapter cannot be read
refuses the import. A later import may shrink the held set only by such releases or by the chapter's re-freeze.
w318 (Stan 2026-12-14: "the site should always reflect my most recent judgment until or unless it violates something";
atu-method's design lens and the wiki's confirmation, 2026-12-14): a draw Stan has retested (done, no closedBy) against the
chapter's current freeze version is published in its RETEST line - cut from the pre-gold text at the retest's own marks,
as a freeze's are - until a later freeze of the chapter, whose line then shows. The entry records the source
(retest_lines: {ref: {source, pass, retested, read}}; the page shows the same gold asterisk, no other mark). A retest done
after the chapter's last import triggers a retest update: the same version on the same freeze (gold_layer allows it), no
new freeze needed. The reopen to Stan of a disagreeing retest (w317 (1)) is the page's, not this import's. No retest score
record exists yet (the self-kappa is computed on the page): each read of a done draw's marks is logged privately with its
time (backend/gold-retest-reads.json), so a later score can be shown to predate any publish; a score record, once a scorer
writes one, is to be required here first. Exposed draws (w323) take the same path: every pending draw is held, exposed or
not. Exposure is per draw, not per verse (w323 audit, atu-nlp-wiki 8adb829): an exposure entry covers the draw version it
names (an entry with no version covers every draw of its ref), and a later draw of the same verse made at a refreeze is
blind again and counts. Nothing here drops exposed draws from any score: no score record exists yet (the self-kappa is
computed on the page). A scorer that drops them must match on ref AND version.
Reads of the state: S.split, S.sections[ch]'s file / sha256 / version / pass, S.retest[].ref / done / closedBy / version /
t, and S.retest[].marks of a DONE draw only (w318; retest_lines) - never .orig, never a not-done draw's marks, never
S.verses.
"""
import argparse, json, os, re, sys, tempfile, time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from edition_paths import REPO, PREGOLD, GOLD_JSON
import gold_source as gs
from gold_source import Refused, chapter_of
import gold_layer as gl
from publish_steps import _verse_span, _words

WRITER = "readers-bofm gold_import.py"


def nonspace(s):
    return re.sub(r"\s", "", s)


def pregold_lines(ref, folder=PREGOLD):
    f, cv = gl.book_file(folder, ref)
    T = f.read_text(encoding="utf-8").splitlines()
    a, b = _verse_span(T, cv)
    return T[a:b]


def word_starts(words):
    starts, acc = [], 0
    for w in words:
        starts.append(acc); acc += len(nonspace(w))
    return starts, acc


def pregold_gaps(words, lines):
    """The gaps (word indexes 1..n-1) at which the pre-gold lines break; a cut inside a page word whose rest is dashes
    maps to the next gap (gold_study_score.gaps_of); any other cut inside a word is not a gap."""
    starts, _ = word_starts(words)
    at = {s: k for k, s in enumerate(starts) if k > 0}
    out, acc = set(), 0
    for l in lines[:-1]:
        acc += len(nonspace(l))
        if acc in at:
            out.add(at[acc])
        else:
            k = max(i for i, s in enumerate(starts) if s <= acc)
            rest = nonspace(words[k])[acc - starts[k]:]
            if rest and set(rest) <= {"-", "—", "–"} and k + 1 < len(words):
                out.add(k + 1)
    return out


def cut(lines, words, breaks):
    """The pre-gold verse text cut at the gaps `breaks` (non-space offsets of the page words)."""
    text = " ".join(l.strip() for l in lines)
    pos = [i for i, c in enumerate(text) if not c.isspace()]
    starts, n = word_starts(words)
    if n != len(pos) or "".join(nonspace(w) for w in words) != "".join(text[i] for i in pos):
        return None
    out, prev = [], 0
    for k in sorted(breaks):
        i = pos[starts[k]]
        out.append(text[prev:i].strip()); prev = i
    out.append(text[prev:].strip())
    return out


def defect(lines):
    """A typographic defect that holds the verse (F2 / F3), or None."""
    for l in lines:
        if not re.search(r"[A-Za-z0-9]", l):
            return "a line with no word in it (a lone dash)"
        if l.endswith(("(", "[")):
            return "a line ends with an opening bracket"
    return None


def release_done_retest(draw, passes):
    """w318 (a): a done retest draw is released - no longer held - once Stan's later freeze covers it: a draw closed by
    "pass k" is released only when gold.json has (or this import writes) a freeze entry for the chapter with pass >= k;
    a done draw with no closedBy is released (w318 (a); a (b) ruling changes this one function). Returns (released, why)."""
    cb = draw.get("closedBy")
    if not cb:
        return True, "w318 (a): done, no closedBy"
    m = re.search(r"\d+", str(cb))
    if not m:
        return False, f"done, closedBy unreadable ({cb!r}): held"
    k = int(m.group())
    if any(p >= k for p in passes):
        return True, f"w318 (a): done, closed by pass {k}; a freeze entry with pass >= {k} exists"
    return False, f"retest draw done, closed by pass {k}: held until a freeze of pass >= {k} is imported"


def retest_lines(S, ch, version):
    """w318: {ref: (marks, retested time)} for the chapter's draws Stan has retested (done, no closedBy) against this freeze
    version. The only read of .marks, and only of a done draw; .orig is never read. A done draw whose marks are not a dict
    is returned with marks None (held by the caller)."""
    out = {}
    for d in S.get("retest") or []:
        if not isinstance(d, dict) or not d.get("done") or d.get("closedBy"):
            continue
        ref = d.get("ref")
        if not isinstance(ref, str) or chapter_of(ref) != ch or d.get("version") != version:
            continue
        m = d.get("marks")
        out[ref] = (m if isinstance(m, dict) else None, d.get("t"))
    return out


def held_draws(S, ch, passes):
    """T5: {ref: reason} held, and [(ref, why)] released, for the chapter's retest draws."""
    held, released = {}, []
    for d in S.get("retest") or []:
        ref = d.get("ref") if isinstance(d, dict) else None
        if not isinstance(ref, str) or not re.fullmatch(r".+ \d+:\d+", ref):
            raise Refused("a retest draw's chapter cannot be read")
        if chapter_of(ref) != ch:
            continue
        if not d.get("done"):
            held[ref] = "retest draw, not done"
            continue
        ok, why = release_done_retest({"closedBy": d.get("closedBy")}, passes)
        if ok:
            released.append((ref, why))
        else:
            held[ref] = why
    return held, released


def write_json_atomic(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tmp-")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(json.dumps(obj, ensure_ascii=False, indent=1, sort_keys=True) + "\n")
    os.replace(tmp, path)


# ---- F3: notes to Stan's page (backend/replies-readers-bofm.json; the page shows them on a committed verse, as text) ----
NOTE_NO_GOLD = "Your freeze has no lines for this verse, so the site keeps the engine's lines here."
NOTE_ALIGN = ("This verse keeps the engine's lines on the site: in the edition its words run across a verse boundary "
              "(an editorial join of two verses), so your lines cannot be laid over it yet.")


def slug(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def unsure_text(words, choices):
    """The unsure gaps of one verse, each with the two words either side, and the line the site took there."""
    def at(g):
        g = int(g)
        return f"“{' '.join(words[max(0, g - 2):g])} | {' '.join(words[g:g + 2])}”"
    parts = [f"{at(g)} {'breaks' if c == 'break' else 'stays on one line'}" for g, c in sorted(choices.items(), key=lambda x: int(x[0]))]
    n = len(parts)
    return (f"You marked {n} place{'s' if n > 1 else ''} in this verse unsure, so the site follows the engine's lines there: "
            + "; ".join(parts) + f". To change {'one' if n > 1 else 'it'}, mark it firmly and freeze the chapter again.")


def anchor_of(words, retest):
    """The verse a chapter's publish note goes on: its first verse not held for a blind retest (the page shows nothing
    on a verse waiting for its retest)."""
    refs = sorted((r for r in words if r not in retest), key=lambda r: int(r.rsplit(":", 1)[1]))
    return refs[0] if refs else None


def status_text(lg, result, date, why=None):
    ch, v = lg["chapter"], lg["version"]
    if result == "live":
        return (f"Version {v} of {ch} is live on bomreader.com ({date}): {lg['verses']} verses in your lines, "
                f"{lg['held']} still in the engine's lines for now.")
    if result.startswith("pushed"):
        return (f"Version {v} of {ch} was published ({date}) but had not appeared on bomreader.com after 15 minutes. "
                "readers-bofm is checking; nothing for you to do.")
    return (f"Your freeze of {ch} (version {v}) did not go live ({date}): a safety check stopped it, so nothing changed "
            f"on the site. readers-bofm is fixing it; nothing for you to do. The check said: {str(why or '')[:240]}")


def build_replies(old, logs, now, status=None, published=True):
    """The replies file's new data. Upserts by id: when a chapter publishes, its earlier notes (any version) are replaced
    by this version's and its questions are added if new (an answered question keeps its id); the chapter's publish note
    (id gold-publish-<chapter>) is replaced every time. Other chapters' entries and other ids are kept."""
    out, day = list(old), now[:10]
    for ch, lg in logs.items():
        s = slug(ch)
        if published:
            out = [q for q in out if not str(q.get("id", "")).startswith(f"gold-note-{s}-")]
            out += [{"id": f"gold-note-{s}-v{n['ref'].rsplit(':', 1)[1]}-{n['kind']}", "ref": n["ref"], "from": "readers-bofm",
                     "asked": day, "question": False, "text": n["text"]} for n in lg.get("notes", [])]
            have = {q.get("id") for q in out}
            out += [q for q in lg.get("questions", []) if q["id"] not in have]
        if status and ch in status and lg.get("anchor"):
            sid = f"gold-publish-{s}"
            out = [q for q in out if q.get("id") != sid]
            out.append({"id": sid, "ref": lg["anchor"], "from": "readers-bofm", "asked": day, "question": False,
                        "text": status[ch]})
    return out


def post_notes(gold, logs, now, status=None, published=True):
    """Write the page-facing notes (and, for a published import, the private unsure logs). One writer: readers-bofm."""
    be = Path(gold) / "backend"
    if published:
        for ch, lg in logs.items():
            write_json_atomic(be / f"gold-unsure-{slug(ch)}.json", {"writer": WRITER, "version": 1, "data": {
                "unsure": lg["unsure"], "released": [{"ref": r, "why": w} for r, w in lg["released"]]}})
    rp = be / "replies-readers-bofm.json"
    old = json.loads(rp.read_text(encoding="utf-8")).get("data", []) if rp.exists() else []
    new = build_replies(old, logs, now, status, published)
    if new != old:
        write_json_atomic(rp, {"writer": WRITER, "version": 1, "data": new})
    return len(new) - len(old)


def import_chapter(gold, data, S, ch, meta, ents, now):
    """One chapter's entry (not yet chained), and its private logs."""
    fr = gs.load_frozen(gold, meta, ch)
    words = gs.load_words(data, ch)
    marks = fr.get("gold") or {}
    passes = [e["pass"] for e in ents if e["chapter"] == ch] + [meta["pass"]]
    held, released = held_draws(S, ch, passes)
    rl = retest_lines(S, ch, meta["version"])           # w318: the retest's line replaces the freeze's for these verses
    rt_src, rt_reads = {}, []
    retest = set(held)                   # no note is ever posted on these (blinding, w304 (2)(a)); the page marks them itself
    prev = gl.latest(ents).get(ch)
    if prev:
        shrunk = set(prev.get("held") or {}) - set(held) - {r for r, _ in released}
        if shrunk and meta["version"] <= prev["version"]:
            raise Refused("the held set shrank without a release")
    verses, unsure, questions, notes = {}, {}, [], []
    for ref in sorted(words, key=lambda r: int(r.rsplit(":", 1)[1])):
        if ref in held:
            continue
        src = marks.get(ref)
        if ref in rl:
            if rl[ref][0] is None:
                held[ref] = "retest done, its marks unreadable (w318)"; continue
            src = rl[ref][0]
            rt_src[ref] = {"source": "retest", "pass": meta["pass"], "retested": rl[ref][1], "read": now}
            rt_reads.append({"ref": ref, "what": "retest line", "read": now, "retested": rl[ref][1]})
        elif ref not in marks:
            held[ref] = "no frozen gold for this verse"
            notes.append({"ref": ref, "kind": "held", "text": NOTE_NO_GOLD}); continue
        pl = pregold_lines(ref)
        w = words[ref]
        m = {}
        for k, x in (src or {}).items():
            try:
                g = int(k)
            except (TypeError, ValueError):
                continue
            if 1 <= g < len(w):
                m[g] = x
        pg = pregold_gaps(w, pl)
        br = {g for g, x in m.items() if x == "b"} | {g for g, x in m.items() if x == "u" and g in pg}
        lines = cut(pl, w, br)
        if lines is None:
            held[ref] = "its words do not align with the pre-gold text (an editorial cross-verse merge bound, F7)"
            notes.append({"ref": ref, "kind": "held", "text": NOTE_ALIGN})
            continue
        assert _words(lines) == _words(pl), f"{ref}: cut words differ"
        dfx = defect(lines)
        if dfx:
            held[ref] = f"typographic defect: {dfx}"
            questions.append({"id": f"gold-defect-{re.sub(r'[^a-z0-9]', '', ref.lower())}-v{meta['version']}", "ref": ref,
                              "from": "readers-bofm", "asked": now, "question": True,
                              "text": f"Your frozen lines for {ref} (version {meta['version']}) give {dfx}. The verse keeps "
                                      "its current line on the site until you freeze it again. Is that break meant?"})
            continue
        u = sorted(g for g, x in m.items() if x == "u")
        if u and ref not in rt_src:
            unsure[ref] = {str(g): ("break" if g in pg else "join") for g in u}
            notes.append({"ref": ref, "kind": "unsure", "text": unsure_text(w, unsure[ref])})
        verses[ref] = lines
    # the chapter's opening (gold_study_score.opened_of's reading: the earliest records[ref].opened, page ms since the epoch),
    # kept on the entry for gold_wall rule 4: a file that held a verse's layout at the last commit before the opening cannot
    # hold it from the gold. None when a record lacks the time (rule 4 then spares nothing)
    ts_ = [((fr.get("records") or {}).get(r) or {}).get("opened") for r in words]
    opened = (datetime.fromtimestamp(min(ts_) / 1000, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
              if ts_ and all(isinstance(t, (int, float)) for t in ts_) else None)
    e = {"chapter": ch, "split": (S.get("split") or {}).get(ch), "version": meta["version"], "pass": meta["pass"],
         "frozen_file": meta["file"], "frozen_sha256": meta["sha256"], "imported": now, "opened": opened,
         "verses": verses, "held": held,
         "released": sorted(r for r, _ in released), "unsure_resolved": sum(len(x) for x in unsure.values()),
         "retest_lines": {r: x for r, x in rt_src.items() if r in verses}}
    return e, {"unsure": unsure, "released": released, "questions": questions, "notes": notes, "chapter": ch,
               "retest_reads": rt_reads,
               "version": meta["version"], "verses": len(verses), "held": len(held),
               "anchor": anchor_of(words, retest)}


def retest_update_due(last_e, S, ch, meta):
    """w318's trigger: the chapter's freeze is the one last imported, and Stan has since retested a draw of it - a done,
    unclosed draw of this version not yet published in its retest line"""
    return bool(set(retest_lines(S, ch, meta["version"])) - set(last_e.get("retest_lines") or {}))


def post_retest_reads(gold, logs):
    """w318: the private log of every read of a done draw's marks - ref, "retest line", the read's time and the retest's;
    never the marks. Appended to backend/gold-retest-reads.json"""
    rows = [r for lg in logs.values() for r in lg.get("retest_reads", [])]
    if not rows:
        return 0
    p = Path(gold) / "backend" / "gold-retest-reads.json"
    old = json.loads(p.read_text(encoding="utf-8")).get("data", []) if p.exists() else []
    write_json_atomic(p, {"writer": WRITER, "version": 1, "about": "w318: reads of a done retest draw's marks (no retest "
                          "score record exists yet; the times show a later score predates any publish)", "data": old + rows})
    return len(rows)


UNWRITTEN = "freeze recorded, file unwritten: Stan to reopen the gold page"


def unwritten_freeze(S, ch):
    """The page recorded a freeze (version and pass) but its write of the frozen file failed: fileErr or pendingBody set,
    no SHA-256 recorded (Omni 1, 2026-12-17; atu-method gold_snapshot.unwritten_freeze). Reads only the keys' presence -
    never pendingBody's contents. Such a chapter is not imported (the page's retry writes the file when Stan connects
    the folder; atu-method 2026-12-18: no pendingBody import path) but it is frozen: warned, and counted by
    frozen_chapters."""
    sec = (S.get("sections") or {}).get(ch)
    if not isinstance(sec, dict) or sec.get("version") is None or sec.get("pass") is None or sec.get("sha256"):
        return False
    return bool(sec.get("fileErr")) or "pendingBody" in sec


def frozen_chapters(S):
    """Every frozen chapter in gold-study state: a written freeze (SHA-256 recorded) or an unwritten one."""
    return sorted(ch for ch, sec in (S.get("sections") or {}).items()
                  if (isinstance(sec, dict) and sec.get("sha256")) or unwritten_freeze(S, ch))


def run(gold, data, dry=False, path=None, repo=REPO, post=None):
    """Import every newly frozen chapter. Returns the report {imported: [...], skipped: {ch: why}, nothing_new: bool,
    logs: {ch: ...}, now}. post: write the notes to Stan's page (default: when not dry)."""
    S = gs.load_state(gold)
    ents = gl.load(path)
    last = gl.latest(ents)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    rep, logs = {"imported": [], "skipped": {}, "held": {}}, {}
    for ch in sorted(S.get("sections") or {}):
        split = (S.get("split") or {}).get(ch)
        meta = gs.section_meta(S, ch)
        if not meta or not meta.get("sha256"):
            if unwritten_freeze(S, ch):
                rep["skipped"][ch] = UNWRITTEN
                rep.setdefault("unwritten_freeze", []).append(ch)
                print(f"WARN {ch}: {UNWRITTEN}")
            else:
                rep["skipped"][ch] = "no frozen section"
            continue
        update = ch in last and last[ch]["frozen_sha256"] == meta["sha256"]
        if update and not retest_update_due(last[ch], S, ch, meta):
            continue                                     # nothing new for this chapter
        if split == "test":
            if not gs.scored(gold, ch, S, repo):         # before anything of the chapter is opened (r3 H8)
                rep["skipped"][ch] = "test chapter, not yet scored (w304): sealed"; continue
        elif split != "dev":
            rep["skipped"][ch] = f"split {split!r} is neither dev nor test"; continue
        if ch in last and meta["version"] <= last[ch]["version"] and not update:
            raise Refused(f"{ch}: a freeze whose version is not above the chapter's last import")
        if meta.get("version") is None or meta.get("pass") is None:
            raise Refused(f"{ch}: the section records no version or pass")
        e, lg = import_chapter(gold, data, S, ch, meta, ents, now)
        if update:
            e["retest_update"] = True                    # w318: the same freeze, a done retest's line published
        e["prev_sha256"] = gl.entry_sha(ents[-1]) if ents else None
        ents.append(e)
        logs[ch] = lg
        rep["imported"].append({"chapter": ch, "version": e["version"], "verses": len(e["verses"]), "held": len(e["held"]),
                                "unsure_resolved": e["unsure_resolved"], "questions": len(lg["questions"])})
    rep["nothing_new"] = not rep["imported"]
    rep["logs"], rep["now"] = logs, now
    if dry or rep["nothing_new"]:
        return rep, ents
    write_json_atomic(Path(path or GOLD_JSON), {
        "about": "Stan's frozen gold lines, laid over the pre-gold edition for the reader (publication (b); gold_layer.py). "
                 "One entry per imported freeze, newest last, chained by prev_sha256. Written by gold_import.py only.",
        "entries": ents})
    post_retest_reads(gold, logs)
    if post is None or post:             # gold_publish passes post=False and posts once it knows the outcome (F3)
        post_notes(gold, logs, now)
    return rep, ents


def calibrate():
    """m23: the cut, the unsure choice, the defects, and T5's held set (freeze v1, pass 2 started before the v1 import:
    the draws stay held)."""
    w = ["I", "had", "cast", "lots--", "who", "of", "us"]
    pl = ["I had cast lots--who of us"]
    assert cut(pl, w, {4}) == ["I had cast lots--", "who of us"], "calibration: gold_import - 1 Ne 3:11's dash cut"
    assert cut(pl, w, set()) == ["I had cast lots--who of us"], "calibration: gold_import - joined at the dash"
    assert pregold_gaps(w, ["I had cast lots--", "who of us"]) == {4}, "calibration: gold_import - the pre-gold gap at a dash"
    assert cut(["I had cast lots"], w, {4}) is None, "calibration: gold_import must-not - text that does not align"
    assert defect(["Jews", "--", "even"]) and defect(["a (", "b"]) and not defect(["lots--", "who"]), \
        "calibration: gold_import - the defects"
    S = {"retest": [{"ref": "1 Ne 9:2", "done": False}, {"ref": "1 Ne 9:3", "done": True, "closedBy": "pass 2"},
                    {"ref": "1 Ne 9:4", "done": True}, {"ref": "1 Ne 8:1", "done": False}]}
    h, r = held_draws(S, "1 Ne 9", [1])
    assert set(h) == {"1 Ne 9:2", "1 Ne 9:3"} and [x for x, _ in r] == ["1 Ne 9:4"], \
        f"calibration: gold_import T5 - v1 imported after pass 2 began: the draws stay held ({h}, {r})"
    h, r = held_draws(S, "1 Ne 9", [1, 2])
    assert set(h) == {"1 Ne 9:2"} and sorted(x for x, _ in r) == ["1 Ne 9:3", "1 Ne 9:4"], \
        "calibration: gold_import T5 - a pass-2 freeze entry releases the draw it closed"
    try:
        held_draws({"retest": [{"ref": None}]}, "1 Ne 9", [1]); raise RuntimeError("no refusal")
    except Refused:
        pass
    # w318: a done, unclosed draw of the current version is read (its marks); a not-done one, one closed by a pass, or one
    # of an earlier version is not; the trigger fires only for a retest not yet published
    S2 = {"retest": [{"ref": "1 Ne 9:2", "done": True, "version": 1, "marks": {"2": "b"}, "t": 5, "orig": {"9": "b"}},
                     {"ref": "1 Ne 9:3", "done": False, "version": 1, "marks": {}},
                     {"ref": "1 Ne 9:4", "done": True, "version": 1, "closedBy": "pass 2", "marks": {}},
                     {"ref": "1 Ne 9:5", "done": True, "version": 2, "marks": {}}]}
    rl_ = retest_lines(S2, "1 Ne 9", 1)
    assert rl_ == {"1 Ne 9:2": ({"2": "b"}, 5)}, f"calibration: gold_import w318 - only the done, unclosed draw of v1 ({rl_})"
    assert retest_update_due({"retest_lines": {}}, S2, "1 Ne 9", {"version": 1}) and \
        not retest_update_due({"retest_lines": {"1 Ne 9:2": {}}}, S2, "1 Ne 9", {"version": 1}), \
        "calibration: gold_import w318 - the trigger fires once per retest"
    assert retest_lines(S2, "1 Ne 9", 2) == {"1 Ne 9:5": ({}, None)}, \
        "calibration: gold_import w318 must-not - a later freeze version does not take an earlier version's retest"
    # the lines: a disagreeing retest publishes its own line, an agreeing one the freeze's line, a not-done draw stays held
    w9 = ["And", "it", "came", "to", "pass"]
    pl9 = ["And it came to pass"]
    frozen_ = {"3": "b"}
    assert cut(pl9, w9, {2}) == ["And it", "came to pass"] and cut(pl9, w9, {3}) == ["And it came", "to pass"], \
        "calibration: gold_import w318 - the retest's line differs from the freeze's where the marks differ"
    assert cut(pl9, w9, {int(k) for k, x in frozen_.items() if x == "b"}) == cut(pl9, w9, {3}), \
        "calibration: gold_import w318 - an agreeing retest gives the freeze's line"
    h2, _r2 = held_draws(S2, "1 Ne 9", [1])
    assert "1 Ne 9:3" in h2 and "1 Ne 9:2" not in h2, "calibration: gold_import w318 - a not-done draw stays held at pre-gold"
    # F3: the notes. The unsure text names the words either side of each gap and the line taken there.
    t = unsure_text(["And", "my", "father", "dwelt", "in", "a", "tent"], {"3": "join", "5": "break"})
    assert "“my father | dwelt in” stays on one line" in t and "“dwelt in | a tent” breaks" in t \
        and t.startswith("You marked 2 places"), f"calibration: gold_import F3 - the unsure note's words ({t})"
    W = {"1 Ne 9:1": [], "1 Ne 9:2": [], "1 Ne 9:10": []}
    assert anchor_of(W, {"1 Ne 9:1"}) == "1 Ne 9:2" and anchor_of(W, set()) == "1 Ne 9:1", \
        "calibration: gold_import F3 - the publish note skips a verse held for its retest"
    lg = {"chapter": "1 Ne 9", "version": 2, "verses": 2, "held": 1, "anchor": "1 Ne 9:2",
          "notes": [{"ref": "1 Ne 9:2", "kind": "unsure", "text": "u2"}],
          "questions": [{"id": "gold-defect-1ne910-v2", "ref": "1 Ne 9:10", "question": True, "text": "q"}]}
    old = [{"id": "gold-note-1ne9-v6-unsure", "ref": "1 Ne 9:6", "text": "a version 1 note"},
           {"id": "gold-note-1ne8-v1-held", "ref": "1 Ne 8:1", "text": "another chapter"},
           {"id": "gold-defect-1ne910-v2", "ref": "1 Ne 9:10", "question": True, "text": "asked before"},
           {"id": "gold-publish-1ne9", "ref": "1 Ne 9:2", "text": "refused earlier"}]
    new = build_replies(old, {"1 Ne 9": lg}, "2026-12-14T00:00:00Z", {"1 Ne 9": "live"})
    ids = [q["id"] for q in new]
    assert "gold-note-1ne9-v6-unsure" not in ids and "gold-note-1ne8-v1-held" in ids and "gold-note-1ne9-v2-unsure" in ids, \
        f"calibration: gold_import F3 - a new version replaces only its own chapter's notes ({ids})"
    assert ids.count("gold-defect-1ne910-v2") == 1 and \
        next(q for q in new if q["id"] == "gold-defect-1ne910-v2")["text"] == "asked before", \
        "calibration: gold_import F3 must-not - a question already posted (maybe answered) is never replaced"
    assert ids.count("gold-publish-1ne9") == 1 and next(q for q in new if q["id"] == "gold-publish-1ne9")["text"] == "live", \
        "calibration: gold_import F3 - the publish note is upserted by id"
    ref_ = build_replies(old, {"1 Ne 9": lg}, "2026-12-14T00:00:00Z", {"1 Ne 9": "refused"}, published=False)
    assert [q["id"] for q in ref_ if q["id"] != "gold-publish-1ne9"] == [q["id"] for q in old if q["id"] != "gold-publish-1ne9"], \
        "calibration: gold_import F3 must-not - a refused run posts only its publish note"
    # an unwritten freeze (atu-method 2026-12-18): a recorded freeze with fileErr / pendingBody and no SHA-256 warns and
    # counts frozen; a plain unfrozen section, a written freeze, and a pendingBody with no freeze record do not warn
    Su = {"sections": {"Pend 1": {"version": 1, "pass": 1, "fileErr": "write failed", "pendingBody": "{}"},
                       "Err 1": {"version": 1, "pass": 1, "fileErr": "x"},
                       "Open 1": {"version": None, "pass": None},
                       "Done 1": {"version": 1, "pass": 1, "file": "done1-v1.json", "sha256": "ab"},
                       "Stray 1": {"pendingBody": "{}"}}}
    assert unwritten_freeze(Su, "Pend 1") and unwritten_freeze(Su, "Err 1"), \
        "calibration: gold_import - a recorded freeze whose file write failed must warn"
    assert not unwritten_freeze(Su, "Open 1") and not unwritten_freeze(Su, "Done 1") and not unwritten_freeze(Su, "Stray 1") \
        and not unwritten_freeze(Su, "Absent 1"), \
        "calibration: gold_import must-not - an unfrozen section, a written freeze, a body with no freeze record"
    assert frozen_chapters(Su) == ["Done 1", "Err 1", "Pend 1"], \
        f"calibration: gold_import - frozen_chapters counts written and unwritten freezes ({frozen_chapters(Su)})"
    return ("gold_import: calibration passed (unwritten freeze warned and counted frozen, unfrozen not; "
            "dash cut, joined, alignment, defects, T5 held set, unreadable draw refused; "
            "w318: a done retest's marks read, a not-done or closed draw's never, the trigger once per retest, a later "
            "version's freeze not taking an earlier retest, a disagreeing retest's own line, an agreeing one the freeze's; "
            "F3: unsure words, retest-free anchor, notes replaced per version, questions kept, publish note upserted, "
            "refusal posts only its note)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gold", required=True)
    ap.add_argument("--data", required=True)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    print(gs.calibrate()); print(gl.calibrate()); print(calibrate())
    try:
        rep, _ = run(a.gold, a.data, a.dry_run)
    except Refused as e:
        sys.exit(f"refusing: {e}")
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
