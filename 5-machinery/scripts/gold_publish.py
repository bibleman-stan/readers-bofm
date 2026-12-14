"""Freeze = go live (Stan, atu-method session 2026-12-14 04:46: "i hit the "freeze this chapter" button, i expect it to go
live"; w303 (3)(a), w304 (1)(a)). The one entry point that takes a newly frozen chapter onto bomreader.com.

    <repo>/.venv/Scripts/python.exe <repo>/5-machinery/scripts/gold_publish.py --on-freeze
        --gold <private gold-study folder> --data <page data folder> [--dry-run] [--no-push]

  1. Nothing new frozen (every chapter's S.sections sha256 is the one gold.json last imported, or the chapter is sealed):
     exit 0, touching nothing.
  2. Guards: on branch main, at origin/main, nothing staged, and the gold paths (data/gold, both editions, books/, sw.js)
     clean against HEAD; the reader's edition equals the gold layer over pre-gold (no other difference).
  3. gold_import (gold.json), the gold layer over the UNCHANGED pre-gold edition (asserted byte for byte: this trigger
     never carries an engine change), the tf-gold module, gold_wall.py and every gold calibration, the w314 (2) flags file (private), the
     pages (build_book.py) and the sw.js bump, live_check --local.
  4. Commit the named paths, push, then fetch bomreader.com until the moved verses are live (live_check.py; up to 15 min).
On any failure before the commit, every gold path is restored (git checkout / clean) and the reason is written to
<gold>/backend/publish-readers-bofm.json, which the page shows; the result of every run that does something is written there.
A lock file keeps two runs from overlapping.
--dry-run is a full rehearsal: every step through the pages and the sw.js bump, then every gold path is restored and
checked clean; nothing is committed or pushed (gold_import's private backend files are written as in a real run).
"""
import argparse, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from edition_paths import REPO, PREGOLD, PUBLISHED, GOLD_JSON
import gold_source as gs
import gold_layer as gl
import gold_import as gi

WRITER = "readers-bofm gold_publish.py"
GOLD_PATHS = ["data/gold", "data/tf-gold", "data/text-files/v5-pregold", "data/text-files/v5-published", "books", "sw.js"]


class Stop(Exception):
    pass


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def git(*a, check=True):
    r = subprocess.run(["git", *a], cwd=REPO, capture_output=True, text=True, encoding="utf-8")
    if check and r.returncode != 0:
        raise Stop(f"git {' '.join(a[:2])} failed: {(r.stderr or r.stdout).strip()[-300:]}")
    return r.stdout


def run(cmd, what, timeout=1800):
    r = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True, encoding="utf-8", timeout=timeout,
                       env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    if r.returncode != 0:
        raise Stop(f"{what} failed: {(r.stdout[-600:] + r.stderr[-600:]).strip()}")
    return r.stdout


def tree_sha(folder):
    h = hashlib.sha256()
    for f in sorted(Path(folder).glob("*-v5.txt")):
        h.update(f.name.encode()); h.update(f.read_bytes())
    return h.hexdigest()


def status(gold, obj, dry):
    # a rehearsal writes its record beside the real one, never over it (the page reads only publish-readers-bofm.json)
    name = "publish-readers-bofm.dryrun.json" if dry else "publish-readers-bofm.json"
    gi.write_json_atomic(Path(gold) / "backend" / name, {"writer": WRITER, "version": 1, "data": obj})
    print(f"status written to backend/{name}:", json.dumps(obj))


def restore():
    """Put every gold path back to HEAD (the run changes nothing when it refuses). Only paths HEAD has are checked out (a
    path git does not know, such as data/gold before the first publish, would fail the whole checkout). Returns what is
    still not clean ("" when restored)."""
    tracked = [p for p in GOLD_PATHS if git("ls-files", "--", p, check=False).strip()]
    if tracked:
        git("checkout", "HEAD", "--", *tracked, check=False)
    git("clean", "-fdq", "--", *GOLD_PATHS, check=False)
    git("clean", "-fdxq", "--", "data/gold", "data/tf-gold", check=False)   # and their ignored files (a .tf/ cache)
    return git("status", "--porcelain", "--", *GOLD_PATHS, check=False).strip()


def guards():
    if git("rev-parse", "--abbrev-ref", "HEAD").strip() != "main":
        raise Stop("the repo is not on branch main")
    if git("diff", "--cached", "--name-only").strip():
        raise Stop("something is staged in the repo: a run never commits another change")
    dirty = git("status", "--porcelain", "--", *GOLD_PATHS).strip()
    if dirty:
        raise Stop(f"gold paths differ from HEAD ({dirty.splitlines()[0][:80]} ...)")
    git("fetch", "-q", "origin", "main")
    if git("rev-parse", "HEAD").strip() != git("rev-parse", "origin/main").strip():
        raise Stop("main is not at origin/main (pull or push first)")
    with tempfile.TemporaryDirectory() as td:
        gl.build(PREGOLD, td)
        if tree_sha(td) != tree_sha(PUBLISHED):
            raise Stop("v5-published is not the gold layer over v5-pregold: some other difference is in the reader's edition")


def bump_sw():
    p = REPO / "sw.js"
    t = p.read_text(encoding="utf-8")
    m = re.search(r"bomreader-v(\d+)", t)
    p.write_text(t.replace(m.group(0), f"bomreader-v{int(m.group(1)) + 1}", 1), encoding="utf-8")
    return f"bomreader-v{int(m.group(1)) + 1}"


def on_freeze(gold, data, dry=False, push=True):
    rep, _ = gi.run(gold, data, dry=True)
    if rep["nothing_new"]:
        print("nothing new frozen" + (f"; skipped: {rep['skipped']}" if rep["skipped"] else ""))
        return 0
    chapters = [x["chapter"] for x in rep["imported"]]
    lock = Path(gold) / "backend" / ".publish-readers-bofm.lock"
    try:
        if lock.exists() and time.time() - lock.stat().st_mtime > 7200:
            lock.unlink()
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.close(fd)
    except FileExistsError:
        print("another run holds the lock"); return 0
    res = {"time": now(), "chapters": chapters, "result": "refused", "reason": None, "commit": None, "live": None}
    wrote = False
    try:
        guards()
        pg0 = tree_sha(PREGOLD)
        wrote = True
        rep, ents = gi.run(gold, data, dry=False)
        with tempfile.TemporaryDirectory() as td:
            lay = gl.build(PREGOLD, td)
            for f in sorted(Path(td).glob("*-v5.txt")):
                shutil.copyfile(f, PUBLISHED / f.name)
        if tree_sha(PREGOLD) != pg0:
            raise Stop("the pre-gold edition changed: a gold publish never carries an engine change")
        print(gl.summary(lay))
        import tf_gold_feature
        tf_gold_feature.build()          # data/tf-gold/<gold.json sha12>/ (F4, T4 / T6)
        for c in (gs.calibrate, gl.calibrate, gi.calibrate):
            print(c())
        print(run([sys.executable, str(HERE / "gold_wall.py")], "gold_wall").strip().splitlines()[-1])
        L = gl.latest(ents)
        flags = gl.enforce_flags(PUBLISHED, L)
        gi.write_json_atomic(Path(gold) / "backend" / "flags-w314-2.json", {
            "writer": WRITER, "version": 1, "label": "ruled-case rows (enforce) only; not a w314 (2) census",
            "data": {ch: {"frozen_sha256": e["frozen_sha256"], "flags": flags.get(ch, [])} for ch, e in sorted(L.items())}})
        print("w314 (2) flags (ruled-case rows, enforce):", sum(len(v) for v in flags.values()))
        run([sys.executable, "build_book.py", "--all", "booklist.txt", "--out", "books/"], "build_book")
        sw = bump_sw()
        if dry:
            changed = git("status", "--porcelain", "--", *GOLD_PATHS).strip().splitlines()
            if restore():
                raise Stop("rehearsal: the gold paths were not restored")
            res.update(result="rehearsal passed (nothing committed; every gold path restored)", imported=rep["imported"],
                       would_change=len(changed))
            print(f"rehearsal passed: {len(changed)} paths would change; restored")
            status(gold, res, dry); return 0
        git("add", "--", *GOLD_PATHS)
        moved = [x for x in rep["imported"]]
        msg = (f"gold: publish {', '.join(chapters)} - Stan's frozen lines (freeze = go live, w303 (3)(a) / w304 (1)(a)). "
               f"Category: gold. Lines move only through the gold layer; v5-pregold unchanged. "
               + "; ".join(f"{x['chapter']} v{x['version']}: {x['verses']} verses gold, {x['held']} held at pre-gold"
                           for x in moved)
               + f"; covered by gold: {lay['covered_pins']} pins, {lay['covered_holds']} holds (lists unchanged). sw.js {sw}."
               + "\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\n")
        mf = Path(tempfile.mkstemp(suffix=".txt")[1])
        mf.write_text(msg, encoding="utf-8")
        git("commit", "-q", "-F", str(mf))
        mf.unlink()
        commit = git("rev-parse", "HEAD").strip()
        res["commit"] = commit
        out = run([sys.executable, str(HERE / "live_check.py"), "--commit", commit, "--local"], "live_check --local")
        print(out.strip().splitlines()[-1])
        if not push:
            res.update(result="committed, not pushed (--no-push)"); return 0
        git("push", "-q", "origin", "main")
        res.update(result="pushed")
        for _ in range(15):
            time.sleep(60)
            r = subprocess.run([sys.executable, str(HERE / "live_check.py"), "--commit", commit], cwd=REPO,
                               capture_output=True, text=True, encoding="utf-8")
            if r.returncode == 0:
                res.update(result="live", live="pass: " + r.stdout.strip().splitlines()[-1]); break
        else:
            res["live"] = "fail: the live site did not carry the moved verses within 15 minutes"
        return 0
    except (Stop, gs.Refused, AssertionError) as e:
        res["reason"] = str(e)[:1000]
        if res["commit"]:
            res["result"] = "committed; " + ("push failed" if res["result"] != "pushed" else "after the push")
        elif wrote:
            left = restore()
            if left:
                res["reason"] += f" | RESTORE INCOMPLETE - these gold paths still differ from HEAD: {left[:300]}"
        print("refused:", res["reason"])
        return 1
    finally:
        if not dry or res["reason"]:
            status(gold, res, dry)
        try:
            lock.unlink()
        except OSError:
            pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--on-freeze", action="store_true", required=True)
    ap.add_argument("--gold", required=True)
    ap.add_argument("--data", required=True)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-push", action="store_true")
    a = ap.parse_args()
    sys.exit(on_freeze(a.gold, a.data, a.dry_run, not a.no_push))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
