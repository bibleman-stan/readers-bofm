"""Reading the gold study's state for publication (b): the one shared test of whether a test chapter is scored, and the
reads the importer is allowed. A named gold reader (gold_wall.py lets only gold_* modules read the state or the frozen
files).

What it reads, in this order (r3 H8): the state file by its exact name (never a glob: the hourly copies hold test records);
for a chapter, S.split and S.sections[ch]'s file / sha256 / version / pass; for a test chapter, its score file FIRST, and
only once that holds, the frozen file. Never S.retest[].orig or .marks, never S.verses.

scored(gold, ch, S, repo) is atu-method's gold_snapshot.scored (c30d0f0 / fbf71d0, l.87-92) term for term:
  - the file is backend/scores/<ch>/<w304 commit>-holds-on.json (p.parent.name == ch; the flat scores/<ch>.json is
    never read);
  - a JSON object with chapter == ch, a non-empty "written", "w304" true, role "w304 (the chapter's one score)",
    holds "on";
  - a non-empty w304_engine_commit, the file name starting "<w304_engine_commit>-holds-on", engine_commit equal to it;
  - frozen_sha256 equal to the state's version-1 / pass-1 section (exactly one such section; None refuses).
Plus T9 (tactical lens on r4): the w304 commit is re-derived here, `git rev-list -1 --before=<the file's opened> main`
in readers-bofm, and must equal the file's. The writer (gold_study_score.py) runs the same derivation before it scores.
"""
import json, re, subprocess, sys, tempfile, time, hashlib
from pathlib import Path

STATE = "gold-study-state.json"
ROLE = "w304 (the chapter's one score)"
# page book name -> (v5 file stem, the engine's verse-key book slug); as gold_study_score.BOOK
BOOK = {"1 Ne": ("1_nephi", "1nephi"), "2 Ne": ("2_nephi", "2nephi"), "Jacob": ("jacob", "jacob"), "Enos": ("enos", "enos"),
        "Jarom": ("jarom", "jarom"), "Omni": ("omni", "omni"), "W of M": ("words_of_mormon", "words-of-mormon"),
        "Mosiah": ("mosiah", "mosiah"), "Alma": ("alma", "alma"), "Hel": ("helaman", "helaman"),
        "3 Ne": ("3_nephi", "3nephi"), "4 Ne": ("4_nephi", "4nephi"), "Morm": ("mormon", "mormon"),
        "Ether": ("ether", "ether"), "Moro": ("moroni", "moroni")}


class Refused(Exception):
    pass


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def chapter_of(ref):
    return ref.rsplit(":", 1)[0]


def load_state(gold, tries=20):
    """The page's state file, by its exact name, retried while the browser or Dropbox holds it."""
    p, last = Path(gold) / STATE, None
    for _ in range(tries):
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            last = e
        time.sleep(0.5)
    raise Refused(f"the state file cannot be read whole ({type(last).__name__})")


def v1_sha(S, ch):
    """The SHA-256 the state records for the chapter's version-1, pass-1 freeze (S.sections, or S.sectionsOld after a
    re-freeze); None unless exactly one such section exists (gold_snapshot._v1_sha)."""
    secs = [(S.get("sections") or {}).get(ch)] + list((S.get("sectionsOld") or {}).get(ch) or [])
    v1 = [s for s in secs if isinstance(s, dict) and s.get("version") == 1 and s.get("pass") == 1]
    return v1[0].get("sha256") if len(v1) == 1 else None


def w304_commit(repo, opened_iso):
    """The last commit on readers-bofm's main before the chapter opened (w304); None if git finds none."""
    r = subprocess.run(["git", "-C", str(repo), "rev-list", "-1", f"--before={opened_iso}", "main"],
                       capture_output=True, text=True)
    return r.stdout.strip() or None


def complete_score(p, ch, v1sha, repo=None):
    """gold_snapshot._complete_score's terms, plus T9's re-derived w304 commit when `repo` is given."""
    try:
        d = json.loads(Path(p).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    ok = (isinstance(d, dict) and d.get("chapter") == ch and bool(d.get("written")) and d.get("w304") is True
          and Path(p).parent.name == ch
          and d.get("role") == ROLE and d.get("holds") == "on"
          and bool(d.get("w304_engine_commit")) and Path(p).name.startswith(f"{d['w304_engine_commit']}-holds-on")
          and d.get("engine_commit") == d.get("w304_engine_commit")
          and v1sha is not None and d.get("frozen_sha256") == v1sha)
    if ok and repo is not None:
        w = w304_commit(repo, d.get("opened") or "")
        ok = bool(w) and w == d["w304_engine_commit"]
    return ok


def scored(gold, ch, S, repo=None):
    """A test chapter is scored once its whole w304 score file exists (see the module doc)."""
    d = Path(gold) / "backend" / "scores" / ch
    v1 = v1_sha(S, ch)
    return any(complete_score(p, ch, v1, repo) for p in d.glob("*.json")) if d.is_dir() else False


def section_meta(S, ch):
    """Only the four fields the importer may read from the chapter's current section (r3 H8)."""
    sec = (S.get("sections") or {}).get(ch)
    if not isinstance(sec, dict):
        return None
    return {k: sec.get(k) for k in ("file", "sha256", "version", "pass")}


def load_frozen(gold, meta, ch):
    """The frozen file the section names, its SHA-256 checked against the state's."""
    if not meta.get("file") or not meta.get("sha256"):
        raise Refused("the section names no frozen file or records no SHA-256")
    f = Path(gold) / "frozen" / meta["file"]
    if f.parent != Path(gold) / "frozen" or not f.exists():
        raise Refused("the frozen file is missing")
    body = f.read_bytes()
    if sha256_bytes(body) != meta["sha256"]:
        raise Refused("the frozen file's SHA-256 does not match the state")
    fr = json.loads(body.decode("utf-8"))
    if fr.get("chapter") != ch or fr.get("version") != meta.get("version") or fr.get("pass") != meta.get("pass"):
        raise Refused("the frozen file is not the section's freeze")
    return fr


def load_words(data_folder, ch):
    """The page's words for the chapter's verses: {ref: [word, ...]} from data-<slug>.js."""
    f = Path(data_folder) / f"data-{re.sub(r'[^a-z0-9]', '', ch.lower())}.js"
    if not f.exists():
        raise Refused("the chapter's data file is missing")
    m = re.search(r"(?:=|\(\.\.\.)\s*(\[.*\])", f.read_text(encoding="utf-8"), re.S)
    if not m:
        raise Refused("the chapter's data file holds no verse list")
    return {v["ref"]: v["words"] for v in json.loads(m.group(1)) if chapter_of(v["ref"]) == ch}


def calibrate():
    """F6: gold_snapshot.calibrate's fixtures - a must-unseal, the flat layout as a must-not, each term off, a renamed
    commit - and T9's re-derivation (a stubbed git). Refuses on any failure."""
    S = {"sections": {"Test 1": {"version": 2, "pass": 1, "sha256": "v2sha"}},
         "sectionsOld": {"Test 1": [{"version": 1, "pass": 1, "sha256": "v1sha"}]}}
    assert v1_sha(S, "Test 1") == "v1sha", "calibration: gold_source - v1 found in sectionsOld"
    assert v1_sha({"sections": {"T": {"version": 1, "pass": 1, "sha256": "a"}},
                   "sectionsOld": {"T": [{"version": 1, "pass": 1, "sha256": "b"}]}}, "T") is None, \
        "calibration: gold_source - two version-1 sections refuse (None)"
    good = {"chapter": "Test 1", "written": "x", "w304": True, "role": ROLE, "holds": "on", "engine_commit": "15da9d2abc",
            "w304_engine_commit": "15da9d2abc", "frozen_sha256": "v1sha", "opened": "2026-12-13T23:05:34Z"}
    with tempfile.TemporaryDirectory() as td:
        sc = Path(td) / "backend" / "scores"
        (sc / "Test 1").mkdir(parents=True)
        flat = sc / "Test 1.json"
        flat.write_text(json.dumps(good), encoding="utf-8")
        assert not scored(td, "Test 1", S), "calibration: gold_source must-not - the flat layout never unseals"
        f = sc / "Test 1" / "15da9d2abc-holds-on.json"
        f.write_text(json.dumps(good), encoding="utf-8")
        assert scored(td, "Test 1", S), "calibration: gold_source must-unseal - the whole w304 score"
        for bad in ({"chapter": "Test 2"}, {"written": ""}, {"w304": False}, {"role": "comparison: another pre-open engine"},
                    {"holds": "off"}, {"w304_engine_commit": ""}, {"engine_commit": "3f5271b000"},
                    {"frozen_sha256": "v2sha"}):
            f.write_text(json.dumps({**good, **bad}), encoding="utf-8")
            assert not scored(td, "Test 1", S), f"calibration: gold_source must-not - one term off: {bad}"
        f.write_text(json.dumps(good)[:40], encoding="utf-8")
        assert not scored(td, "Test 1", S), "calibration: gold_source must-not - a partial file"
        f.write_text(json.dumps(good), encoding="utf-8")
        g = sc / "Test 1" / "2893c10abc-holds-on.json"
        f.rename(g)
        assert not scored(td, "Test 1", S), "calibration: gold_source must-not - the file name's commit is not the w304 commit"
        g.rename(f)
        assert not scored(td, "Test 1", {"sections": S["sections"]}), \
            "calibration: gold_source must-not - no version-1 section in the state"
        # T9: the re-derived w304 commit must equal the file's (git stubbed)
        real = globals()["w304_commit"]
        try:
            globals()["w304_commit"] = lambda repo, opened: "15da9d2abc"
            assert scored(td, "Test 1", S, repo="stub"), "calibration: gold_source T9 - the re-derived commit matches"
            globals()["w304_commit"] = lambda repo, opened: "3f5271b000"
            assert not scored(td, "Test 1", S, repo="stub"), "calibration: gold_source T9 must-not - another w304 commit"
        finally:
            globals()["w304_commit"] = real
    return "gold_source: calibration passed (must-unseal; flat, each of 8 terms off, partial, renamed commit, no v1; T9)"


if __name__ == "__main__":
    print(calibrate())
