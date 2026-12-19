"""The gold layer (publication (b), design r3 / r4): Stan's frozen lines laid over the pre-gold edition, last, for the
reader only. Imported only by publish_edition.main (gold_wall.py checks that), and by the gold_* tools.

legacy-data/gold/gold.json is a chain of import entries, newest last; each chapter's latest entry governs. An entry:
  {chapter, split, version, pass, frozen_file, frozen_sha256, imported, verses: {ref: [line, ...]}, held: {ref: reason},
   released: [ref, ...], unsure_resolved, prev_sha256}
prev_sha256 is the SHA-256 of the previous entry's canonical JSON (sorted keys, no spaces); the loader checks the chain and
that a chapter's versions only rise - save a retest update (w318: "retest_update": true), which repeats the chapter's
version on the same freeze (the same frozen_sha256) to publish a done retest's line. A verse in `held` (a retest draw, or a verse whose frozen lines could not be cut
cleanly) is not overlaid: it shows its pre-gold line, pins and holds on.

The lines were cut from the pre-gold verse text at import (gold_import.py), so a gold verse's words are the pre-gold
verse's words; the layer asserts it verse by verse (publish_steps._words), and refuses on any difference.
"""
import hashlib, json, re, shutil, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from edition_paths import REPO, GOLD_JSON
from publish_steps import _words, _verse_span, PINS
from gold_source import BOOK, chapter_of


def canon(entry):
    return json.dumps(entry, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def entry_sha(entry):
    return hashlib.sha256(canon(entry).encode("utf-8")).hexdigest()


def load(path=None):
    """gold.json's entries, the chain and the version order checked. [] when the file does not exist yet."""
    p = Path(path or GOLD_JSON)
    if not p.exists():
        return []
    d = json.loads(p.read_text(encoding="utf-8"))
    ents = d.get("entries") or []
    prev, last_v, last_sha = None, {}, {}
    for i, e in enumerate(ents):
        assert e.get("prev_sha256") == (entry_sha(prev) if prev is not None else None), \
            f"gold.json: entry {i} ({e.get('chapter')}) breaks the chain (prev_sha256)"
        ch = e["chapter"]
        same_ = e.get("retest_update") and ch in last_v and e["version"] == last_v[ch] \
            and e.get("frozen_sha256") == last_sha.get(ch)
        assert ch not in last_v or e["version"] > last_v[ch] or same_, \
            f"gold.json: entry {i} ({ch} v{e['version']}) is not above the chapter's last version (v{last_v.get(ch)})"
        last_v[ch], last_sha[ch] = e["version"], e.get("frozen_sha256")
        prev = e
    return ents


def latest(ents):
    """{chapter: its latest entry}"""
    out = {}
    for e in ents:
        out[e["chapter"]] = e
    return out


def book_file(folder, ref):
    """The edition's book file for a page ref ("1 Ne 3:11") and the verse's c:v."""
    book, cv = ref.rsplit(" ", 1)
    stem = BOOK[book][0]
    fs = [f for f in Path(folder).glob("*-v5.txt") if re.sub(r"^\d+-|-2020.*$", "", f.stem) == stem]
    assert len(fs) == 1, f"gold layer: no single book file for {ref}"
    return fs[0], cv


def engine_key(ref):
    book, cv = ref.rsplit(" ", 1)
    return f"{BOOK[book][1]} {cv}"


def pending_draw(why):
    """A held verse that is a retest draw not yet released (w304 (2)(a)): not done, done but held until the closing
    freeze (w318 (a)), or done with unreadable marks. Read from gold.json's held reasons only (gold_import.held_draws
    writes them) - never the study file, never marks."""
    return why.startswith("retest")


def build(pregold, out, path=None, prev=None):
    """Copy the pre-gold edition to `out` and lay every chapter's latest gold entry over it. Returns the report.

    The pending-draw hold (atu-method and atu-nlp-wiki 2026-12-14, under w304 (2)(a); the wiki's reading of w25): a verse
    still awaiting Stan's blind retest keeps the line the site already shows - `prev`, the published edition before this
    build (default legacy-data/text-files/v5-published, which is written only after this returns) - whatever a switch or a ruled
    step now gives its pre-gold line, so no change puts a layout in front of him before his retest. Every pending draw
    alike, exposed ones too. It lifts when gold_import releases the draw (w318 (a): only once a freeze covers its
    closing pass), and that build lays Stan's retest line over the verse, so a held change never shows in the build that
    first sees the draw done. Never counted as applied; the summary gives the pending total and, of it, the draws whose
    line was put back (draw_held)."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for f in sorted(Path(pregold).glob("*-v5.txt")):
        shutil.copyfile(f, out / f.name)
    prev = Path(prev) if prev is not None else REPO / "legacy-data/text-files/v5-published"
    L = latest(load(path))
    applied, held, files, draws = [], {}, {}, []
    for ch, e in sorted(L.items()):
        for ref, lines in sorted(e.get("verses", {}).items()):
            assert chapter_of(ref) == ch, f"gold layer: {ref} is not in {ch}"
            if ref in (e.get("held") or {}):
                continue
            f, cv = book_file(out, ref)
            T = files.setdefault(f, f.read_text(encoding="utf-8").splitlines())
            a, b = _verse_span(T, cv)
            assert _words(T[a:b]) == _words(lines), f"gold layer: {ref}'s gold words differ from pre-gold - refused"
            T[a:b] = list(lines)
            applied.append(ref)
        for ref, why in (e.get("held") or {}).items():
            held[ref] = why
            if not pending_draw(why):
                continue
            f, cv = book_file(out, ref)
            pf = prev / f.name
            if not pf.exists():
                continue    # no published edition yet (a first publish): nothing on the site to keep
            P = pf.read_text(encoding="utf-8").splitlines()
            T = files.setdefault(f, f.read_text(encoding="utf-8").splitlines())
            a, b = _verse_span(T, cv)
            pa, pb = _verse_span(P, cv)
            if T[a:b] == P[pa:pb]:
                continue
            assert _words(T[a:b]) == _words(P[pa:pb]), f"gold layer: pending draw {ref}'s words differ from the site - refused"
            T[a:b] = P[pa:pb]
            draws.append(ref)
    for f, T in files.items():
        f.write_text("\n".join(T) + "\n", encoding="utf-8")
    pins = set(json.loads(PINS.read_text(encoding="utf-8"))["pins"]) if PINS.exists() else set()
    hl = REPO / "5-machinery/scripts/held-lines.json"
    holds = set(json.loads(hl.read_text(encoding="utf-8"))["verses"]) if hl.exists() else set()
    keys = {engine_key(r) for r in applied}
    return {"chapters": sorted(L), "applied": applied, "held": held, "draw_held": draws,
            "covered_pins": len(keys & pins), "covered_holds": len(keys & holds)}


def summary(rep):
    # the counts only: a pending draw is not named in a build log (w304 (2)(a)). Every pending draw keeps the site's line;
    # draw_held counts the ones whose line in this build differed from the site's and was put back - a part of the
    # pending total, never the total itself (atu-method 2026-12-15: an auditor read the part as the total)
    n_ = sum(1 for w in rep["held"].values() if pending_draw(w))
    return (f"gold layer: {len(rep['applied'])} verses in {len(rep['chapters'])} chapters "
            f"({', '.join(rep['chapters']) or 'none'}); {len(rep['held'])} held at pre-gold; covered by gold: "
            f"{rep['covered_pins']} pins, {rep['covered_holds']} holds (their lists unchanged); "
            f"pending retest draws (w304): {n_}, all at the site's line, none applied - of them "
            f"{len(rep.get('draw_held', []))} whose line in this build differed from the site's, put back")


def enforce_flags(gold_edition, entries_latest):
    """F5: the ruled-case rows marked "enforce" (ruled-cases.tsv) run against the gold lines - report only, never a
    refusal; "ruled-case rows (enforce) only; not a w314 (2) census". {chapter: [{ref, kind, words, row, rule, detail}]}
    (kind and words are the row's own, so a consumer can turn a flag into a check)"""
    import ruled_cases as rc
    V = rc.verses(gold_edition)
    gold_keys = {}
    for ch, e in entries_latest.items():
        for ref in e.get("verses", {}):
            if ref not in (e.get("held") or {}):
                gold_keys[rc._key(engine_key(ref))] = (ch, ref)
    out = {}
    for n, row in enumerate(rc.CASES.read_text(encoding="utf-8").splitlines(), 1):
        if not row.strip() or row.startswith("#"):
            continue
        k, kind, words, ruling, state = row.split("\t")
        if state != "enforce" or rc._key(k) not in gold_keys:
            continue
        if not rc.shows(V.get(rc._key(k), []), kind, words):
            ch, ref = gold_keys[rc._key(k)]
            out.setdefault(ch, []).append({"ref": ref, "kind": kind, "words": words, "row": n, "rule": ruling,
                                           "detail": f"{kind} '{words}' not shown"})
    return out


def calibrate():
    """m23: a gold verse is laid over its pre-gold lines with the words kept; a held verse is not; a word change refuses;
    a broken chain and a falling version refuse."""
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        pg, out, gj = Path(td) / "pg", Path(td) / "out", Path(td) / "gold.json"
        pg.mkdir()
        (pg / "01-1_nephi-2020-sb-v5.txt").write_text("1:1\nI, Nephi, having been born of goodly parents,\ntherefore I was taught\n\n"
                                                      "1:2\nYea, I make a record\n", encoding="utf-8")
        e1 = {"chapter": "1 Ne 1", "split": "dev", "version": 1, "pass": 1, "prev_sha256": None,
              "verses": {"1 Ne 1:1": ["I, Nephi,", "having been born of goodly parents, therefore I was taught"],
                         "1 Ne 1:2": ["Yea,", "I make a record"]},
              "held": {"1 Ne 1:2": "retest draw, not done"}}
        gj.write_text(json.dumps({"entries": [e1]}), encoding="utf-8")
        pv = Path(td) / "prev"     # the site's edition before the build: here the same lines as pre-gold
        pv.mkdir()
        shutil.copyfile(pg / "01-1_nephi-2020-sb-v5.txt", pv / "01-1_nephi-2020-sb-v5.txt")
        rep = build(pg, out, gj, prev=pv)
        t = (out / "01-1_nephi-2020-sb-v5.txt").read_text(encoding="utf-8")
        assert "I, Nephi,\nhaving been born of goodly parents, therefore I was taught\n" in t, "calibration: gold layer must-find"
        assert "1:2\nYea, I make a record\n" in t, "calibration: gold layer must-not - a held verse keeps its pre-gold line"
        assert rep["applied"] == ["1 Ne 1:1"], f"calibration: gold layer - applied {rep['applied']}"
        assert rep["draw_held"] == [], "calibration: pending-draw hold - nothing to keep when the line did not move"
        # the pending-draw hold (w304 (2)(a)): a switch moves three verses' pre-gold lines - a pending draw (1:2), a done
        # draw released with its retest line (1:3), a verse never drawn and not overlaid (1:4) - and one held for a
        # reason that is not a draw (1:5)
        site = ("1:1\nI, Nephi, having been born of goodly parents,\ntherefore I was taught\n\n1:2\nYea, I make a record\n\n"
                "1:3\nAnd I know that the record is true\n\n1:4\nAnd I make it with mine own hand\n\n"
                "1:5\nAnd I make it according to my knowledge\n")
        (pv / "01-1_nephi-2020-sb-v5.txt").write_text(site, encoding="utf-8")
        (pg / "01-1_nephi-2020-sb-v5.txt").write_text(
            "1:1\nI, Nephi, having been born of goodly parents,\ntherefore I was taught\n\n1:2\nYea,\nI make a record\n\n"
            "1:3\nAnd I know\nthat the record is true\n\n1:4\nAnd I make it\nwith mine own hand\n\n"
            "1:5\nAnd I make it\naccording to my knowledge\n", encoding="utf-8")
        e3 = dict(e1, verses=dict(e1["verses"], **{"1 Ne 1:3": ["And I know that the record", "is true"]}),
                  held={"1 Ne 1:2": "retest draw, not done", "1 Ne 1:5": "typographic defect: x"}, released=["1 Ne 1:3"])
        gj.write_text(json.dumps({"entries": [e3]}), encoding="utf-8")
        rep = build(pg, out, gj, prev=pv)
        t = (out / "01-1_nephi-2020-sb-v5.txt").read_text(encoding="utf-8")
        assert "1:2\nYea, I make a record\n" in t, "calibration: pending-draw hold must-find - a pending draw keeps the site's line"
        assert rep["draw_held"] == ["1 Ne 1:2"], f"calibration: pending-draw hold counted {rep['draw_held']}"
        assert "1:3\nAnd I know that the record\nis true\n" in t, \
            "calibration: pending-draw hold must-not - a released (done) draw takes its retest line, not the held one"
        assert "1:4\nAnd I make it\nwith mine own hand\n" in t, "calibration: pending-draw hold must-not - a verse never drawn"
        assert "1:5\nAnd I make it\naccording to my knowledge\n" in t, \
            "calibration: pending-draw hold must-not - a verse held for another reason keeps its pre-gold line"
        assert pending_draw("retest draw done, closed by pass 2: held until a freeze of pass >= 2 is imported") \
            and pending_draw("retest done, its marks unreadable (w318)") and not pending_draw("no frozen gold for this verse")
        (pv / "01-1_nephi-2020-sb-v5.txt").write_text(site.replace("Yea, I make a record", "Yea, I make records"), encoding="utf-8")
        try:
            build(pg, Path(td) / "o3", gj, prev=pv); raise RuntimeError("no refusal")
        except AssertionError:
            pass
        (pg / "01-1_nephi-2020-sb-v5.txt").write_text("1:1\nI, Nephi, having been born of goodly parents,\ntherefore I was taught\n\n"
                                                      "1:2\nYea, I make a record\n", encoding="utf-8")
        bad = dict(e1, verses={"1 Ne 1:1": ["I, Nephi, having been born of goodly parents, therefore I was"]})
        gj.write_text(json.dumps({"entries": [bad]}), encoding="utf-8")
        try:
            build(pg, Path(td) / "o2", gj, prev=pv); raise RuntimeError("no refusal")
        except AssertionError:
            pass
        e2 = dict(e1, version=1, prev_sha256=entry_sha(e1))
        gj.write_text(json.dumps({"entries": [e1, e2]}), encoding="utf-8")
        try:
            load(gj); raise RuntimeError("no refusal")
        except AssertionError:
            pass
        # w318: a retest update repeats the version on the same freeze; on another freeze it still refuses
        e1s = dict(e1, frozen_sha256="a" * 64)
        e2 = dict(e1s, retest_update=True, prev_sha256=entry_sha(e1s))
        gj.write_text(json.dumps({"entries": [e1s, e2]}), encoding="utf-8")
        assert len(load(gj)) == 2, "calibration: gold layer - a retest update on the same freeze loads"
        e2 = dict(e1s, retest_update=True, frozen_sha256="b" * 64, prev_sha256=entry_sha(e1s))
        gj.write_text(json.dumps({"entries": [e1s, e2]}), encoding="utf-8")
        try:
            load(gj); raise RuntimeError("no refusal")
        except AssertionError:
            pass
        e2 = dict(e1, version=2, prev_sha256="0" * 64)
        gj.write_text(json.dumps({"entries": [e1, e2]}), encoding="utf-8")
        try:
            load(gj); raise RuntimeError("no refusal")
        except AssertionError:
            pass
    return ("gold_layer: calibration passed (overlay, held verse kept, word change refused, chain and version order; a w318 "
            "retest update on the same freeze loads, on another freeze refuses; the pending-draw hold keeps a pending draw "
            "at the site's line, releases a done draw to its retest line, leaves a verse never drawn and a verse held for "
            "another reason alone, and refuses a word difference)")


if __name__ == "__main__":
    print(calibrate())
