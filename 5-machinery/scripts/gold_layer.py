"""The gold layer (publication (b), design r3 / r4): Stan's frozen lines laid over the pre-gold edition, last, for the
reader only. Imported only by publish_edition.main (gold_wall.py checks that), and by the gold_* tools.

data/gold/gold.json is a chain of import entries, newest last; each chapter's latest entry governs. An entry:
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


def build(pregold, out, path=None):
    """Copy the pre-gold edition to `out` and lay every chapter's latest gold entry over it. Returns the report."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for f in sorted(Path(pregold).glob("*-v5.txt")):
        shutil.copyfile(f, out / f.name)
    L = latest(load(path))
    applied, held, files = [], {}, {}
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
    for f, T in files.items():
        f.write_text("\n".join(T) + "\n", encoding="utf-8")
    pins = set(json.loads(PINS.read_text(encoding="utf-8"))["pins"]) if PINS.exists() else set()
    hl = REPO / "5-machinery/scripts/held-lines.json"
    holds = set(json.loads(hl.read_text(encoding="utf-8"))["verses"]) if hl.exists() else set()
    keys = {engine_key(r) for r in applied}
    return {"chapters": sorted(L), "applied": applied, "held": held,
            "covered_pins": len(keys & pins), "covered_holds": len(keys & holds)}


def summary(rep):
    return (f"gold layer: {len(rep['applied'])} verses in {len(rep['chapters'])} chapters "
            f"({', '.join(rep['chapters']) or 'none'}); {len(rep['held'])} held at pre-gold; covered by gold: "
            f"{rep['covered_pins']} pins, {rep['covered_holds']} holds (their lists unchanged)")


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
        rep = build(pg, out, gj)
        t = (out / "01-1_nephi-2020-sb-v5.txt").read_text(encoding="utf-8")
        assert "I, Nephi,\nhaving been born of goodly parents, therefore I was taught\n" in t, "calibration: gold layer must-find"
        assert "1:2\nYea, I make a record\n" in t, "calibration: gold layer must-not - a held verse keeps its pre-gold line"
        assert rep["applied"] == ["1 Ne 1:1"], f"calibration: gold layer - applied {rep['applied']}"
        bad = dict(e1, verses={"1 Ne 1:1": ["I, Nephi, having been born of goodly parents, therefore I was"]})
        gj.write_text(json.dumps({"entries": [bad]}), encoding="utf-8")
        try:
            build(pg, Path(td) / "o2", gj); raise RuntimeError("no refusal")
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
            "retest update on the same freeze loads, on another freeze refuses)")


if __name__ == "__main__":
    print(calibrate())
