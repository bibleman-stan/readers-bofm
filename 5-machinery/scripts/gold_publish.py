"""Freeze = go live (Stan, atu-method session 2026-12-14 04:46: "i hit the "freeze this chapter" button, i expect it to go
live"; w303 (3)(a), w304 (1)(a)). The one entry point that takes a newly frozen chapter onto bomreader.com.

    <repo>/.venv/Scripts/python.exe <repo>/5-machinery/scripts/gold_publish.py --on-freeze
        --gold <private gold-study folder> --data <page data folder> [--dry-run] [--no-push]

  1. Nothing new frozen (every chapter's S.sections sha256 is the one gold.json last imported, or the chapter is sealed)
     and no new retest done (w318: gold_import.retest_update_due): exit 0, touching nothing.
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
sys.path.insert(0, str(HERE.parent / "validators"))
import check_commit_scope as ccs        # the commit-msg hook's own classifier names the message's categories

WRITER = "readers-bofm gold_publish.py"
GOLD_PATHS = ["data/gold", "data/tf-gold", "data/text-files/v5-pregold", "data/text-files/v5-published", "books", "sw.js"]


class Stop(Exception):
    pass


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def git(*a, check=True, cwd=None):
    r = subprocess.run(["git", *a], cwd=cwd or REPO, capture_output=True, text=True, encoding="utf-8")
    if check and r.returncode != 0:
        raise Stop(f"git {' '.join(a[:2])} failed: {(r.stderr or r.stdout).strip()[-300:]}")
    return r.stdout


def run(cmd, what, timeout=1800):
    r = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True, encoding="utf-8", timeout=timeout,
                       env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    if r.returncode != 0:
        raise Stop(f"{what} failed: {(r.stdout[-600:] + r.stderr[-600:]).strip()}")
    return r.stdout


def commit_message(chapters, imported, lay, sw, staged):
    """The gold commit's message. Its categories are the scope check's own classification of the staged files, and it
    names every gold path, so each category is mentioned by the check's own aliases; refused here if one is not."""
    cats = sorted({ccs.classify(p) for p in staged} - {"other"})
    msg = (f"gold: publish {', '.join(chapters)} - Stan's frozen lines (freeze = go live, w303 (3)(a) / w304 (1)(a)). "
           f"Category: {', '.join(cats)}. Paths: {', '.join(g + ('' if '.' in g else '/') for g in GOLD_PATHS)}. "
           f"Lines move only through the gold layer; v5-pregold unchanged. "
           + "; ".join(f"{x['chapter']} v{x['version']}: {x['verses']} verses gold, {x['held']} held at pre-gold"
                       for x in imported)
           + f"; covered by gold: {lay['covered_pins']} pins, {lay['covered_holds']} holds (lists unchanged). sw.js {sw}."
           + "\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\n")
    low = ccs.strip_comment_lines(msg).lower()
    missing = [c for c in cats if not ccs.message_mentions(low, c)]
    if missing:
        raise Stop(f"the commit message does not mention categories {missing}")
    return msg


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


def restore(cwd=None):
    """Put every gold path back to HEAD (the run changes nothing when it refuses). First unstage them (a run that failed
    after `git add` leaves them in the index); then check out only the paths HEAD has (a path HEAD lacks, such as data/gold
    before the first publish, would fail the whole checkout); then clean the rest. Returns what is still not clean ("" when
    restored)."""
    for p in GOLD_PATHS:
        git("reset", "-q", "HEAD", "--", p, check=False, cwd=cwd)
    tracked = [p for p in GOLD_PATHS if git("ls-tree", "-r", "--name-only", "HEAD", "--", p, check=False, cwd=cwd).strip()]
    if tracked:
        git("checkout", "HEAD", "--", *tracked, check=False, cwd=cwd)
    git("clean", "-fdq", "--", *GOLD_PATHS, check=False, cwd=cwd)
    git("clean", "-fdxq", "--", "data/gold", "data/tf-gold", check=False, cwd=cwd)   # and their ignored files (a .tf/ cache)
    return git("status", "--porcelain", "--", *GOLD_PATHS, check=False, cwd=cwd).strip()


def calibrate_restore():
    """restore() on a throwaway repository: a tracked gold file changed and staged, a new gold file staged, an untracked one
    left - all must come back to HEAD (H2: a failure after `git add`)."""
    with tempfile.TemporaryDirectory() as td:
        t = Path(td)
        git("init", "-q", cwd=t)
        git("config", "user.email", "calibration@localhost", cwd=t); git("config", "user.name", "calibration", cwd=t)
        for rel, body in (("data/text-files/v5-published/a-v5.txt", "1:1\nold line\n"), ("books/a.html", "<p>old</p>\n"),
                          ("sw.js", "bomreader-v1\n"), ("data/tf-gold/.gitignore", ".tf/\n"), ("notes.md", "x\n")):
            (t / rel).parent.mkdir(parents=True, exist_ok=True); (t / rel).write_text(body, encoding="utf-8")
        git("add", "-A", cwd=t); git("commit", "-q", "-m", "base", cwd=t)   # a fresh repository: no hooks configured
        (t / "data/text-files/v5-published/a-v5.txt").write_text("1:1\nnew\nline\n", encoding="utf-8")
        (t / "sw.js").write_text("bomreader-v2\n", encoding="utf-8")
        (t / "data/gold").mkdir(parents=True); (t / "data/gold/gold.json").write_text("[]\n", encoding="utf-8")
        (t / "data/tf-gold/abc").mkdir(parents=True); (t / "data/tf-gold/abc/gold_line.tf").write_text("x\n", encoding="utf-8")
        git("add", "--", "data/text-files/v5-published", "data/gold", "sw.js", cwd=t)       # staged, as after `git add`
        (t / "books/a.html").write_text("<p>new</p>\n", encoding="utf-8")                   # changed, not staged
        (t / "notes.md").write_text("y\n", encoding="utf-8")                                # outside the gold paths
        left = restore(cwd=t)
        assert left == "", f"calibration: restore must-find - gold paths not restored after a staged failure: {left}"
        assert not (t / "data/gold").exists() and not (t / "data/tf-gold/abc").exists(), \
            "calibration: restore - new gold files must be removed"
        assert (t / "sw.js").read_text(encoding="utf-8") == "bomreader-v1\n", "calibration: restore - sw.js back to HEAD"
        assert (t / "notes.md").read_text(encoding="utf-8") == "y\n", \
            "calibration: restore must-not - a file outside the gold paths is never touched"
    return "gold_publish: restore calibration passed (staged change, staged new file, unstaged change, untracked module; " \
           "a file outside the gold paths untouched)"


def notify(gold, look, res, result, published, why=None):
    """F3: the outcome on Stan's page - the chapter's publish note (upserted by id, on its first verse not held for a
    retest) and, when published, its notes (unsure choices with their words; holds other than retest draws, which are
    never noted: blinding). A failure here is recorded, never raised: it must not mask the run's own result."""
    try:
        logs = look["logs"]
        day = look["now"][:10]
        st = {ch: gi.status_text(lg, result, day, why) for ch, lg in logs.items()}
        res["notes"] = gi.post_notes(gold, logs, look["now"], st, published)
    except Exception as e:
        res["notes"] = f"not posted: {type(e).__name__}: {e}"[:300]
        print("notes to Stan's page not posted:", res["notes"])


def refresh_v6(res):
    """Stan's editing copy follows every release (Stan, 2026-12-11): after the push, sync_v6 --refresh rewrites only the
    verses he has not edited, keeps each one's earlier base (a stale save is then recognisable, atu-method's condition
    (2)), and the refreshed verses go to the status file (3). Recorded, never raised."""
    try:
        import sync_v6
        if not sync_v6.BASE.exists():
            res["v6"] = "no 6-stan-edits base record here: not refreshed"; return
        print(sync_v6.calibrate())
        r = sync_v6.refresh(apply=True)
        res["v6"] = {"refreshed": r["refreshed"], "edited_left_untouched": len(r["edited"]), "snapshot": r["snapshot"]}
        print(f"v6 (6-stan-edits) refreshed: {len(r['refreshed'])} verses; his edited verses left untouched: {len(r['edited'])}")
    except Exception as e:
        res["v6"] = f"not refreshed: {type(e).__name__}: {e}"[:300]
        print("v6 not refreshed:", res["v6"])


def recover_unpushed(cwd=None):
    """F4 / M1: a run that failed after its commit (the local page check, the push) leaves main ahead of origin/main.
    If main is ahead ONLY by gold-publish commits that touch only the gold paths, move main back to origin/main (soft) and
    restore the gold paths: this run imports and builds the chapter again from scratch. Not pushed as it stands, because
    the failure may have been the check of its pages. Anything else ahead, or main behind or diverged, is left for the
    guards, which refuse. Returns the commits reset (their shas stay in the reflog and the status file)."""
    git("fetch", "-q", "origin", "main", cwd=cwd)
    if git("rev-list", "HEAD..origin/main", cwd=cwd).strip():
        return []
    ahead = git("rev-list", "origin/main..HEAD", cwd=cwd).split()
    for c in ahead:
        if not git("log", "-1", "--format=%s", c, cwd=cwd).startswith("gold: publish "):
            return []
        touched = git("diff-tree", "--no-commit-id", "--name-only", "-r", c, cwd=cwd).split()
        if any(not any(p == g or p.startswith(g + "/") for g in GOLD_PATHS) for p in touched):
            return []
    if ahead:
        git("reset", "-q", "--soft", "origin/main", cwd=cwd)
        left = restore(cwd)
        if left:
            raise Stop(f"an unpushed gold commit was reset but the gold paths are not clean: {left[:80]}")
    return ahead


def calibrate_recover():
    """recover_unpushed on a throwaway repository with its own origin: an unpushed gold commit is reset and its files
    restored; a commit of any other kind, or one touching a path outside the gold paths, is left alone (the guards refuse)."""
    with tempfile.TemporaryDirectory() as td:
        t, o = Path(td) / "w", Path(td) / "o.git"
        git("init", "-q", "--bare", str(o), cwd=td)
        git("init", "-q", "-b", "main", str(t), cwd=td)
        git("config", "user.email", "calibration@localhost", cwd=t); git("config", "user.name", "calibration", cwd=t)
        for rel, body in (("sw.js", "bomreader-v1\n"), ("notes.md", "x\n")):
            (t / rel).write_text(body, encoding="utf-8")
        git("add", "-A", cwd=t); git("commit", "-q", "-m", "base", cwd=t)
        git("remote", "add", "origin", str(o), cwd=t); git("push", "-q", "origin", "main", cwd=t)
        base = git("rev-parse", "HEAD", cwd=t).strip()

        def commit(msg, rel, body):
            (t / rel).parent.mkdir(parents=True, exist_ok=True); (t / rel).write_text(body, encoding="utf-8")
            git("add", "--", rel, cwd=t); git("commit", "-q", "-m", msg, cwd=t)
        commit("gold: publish 1 Ne 9", "sw.js", "bomreader-v2\n")
        commit("gold: publish 1 Ne 9", "data/gold/gold.json", "[]\n")
        got = recover_unpushed(cwd=t)
        assert len(got) == 2 and git("rev-parse", "HEAD", cwd=t).strip() == base, \
            "calibration: recover must-find - an unpushed gold commit is reset to origin/main"
        assert (t / "sw.js").read_text(encoding="utf-8") == "bomreader-v1\n" and not (t / "data/gold").exists(), \
            "calibration: recover - the reset commit's gold files are restored"
        commit("script: x", "sw.js", "bomreader-v3\n")
        assert recover_unpushed(cwd=t) == [] and git("rev-parse", "HEAD", cwd=t).strip() != base, \
            "calibration: recover must-not - a commit of another kind is never reset"
        git("reset", "-q", "--hard", base, cwd=t)
        commit("gold: publish 1 Ne 9", "notes.md", "y\n")
        assert recover_unpushed(cwd=t) == [] and git("rev-parse", "HEAD", cwd=t).strip() != base, \
            "calibration: recover must-not - a 'gold: publish' commit touching a path outside the gold paths"
    return "gold_publish: recover calibration passed (unpushed gold commits reset and restored; another kind, and one " \
           "outside the gold paths, left alone)"


def build_inputs_dirty():
    """H3: the build reads the shared working tree, so a modified tracked file it could read refuses the run. Only notes
    (.md) and editor settings (.obsidian/, .vscode/) may be modified; untracked files are not read by the build."""
    out = []
    for ln in git("status", "--porcelain", "--untracked-files=no").splitlines():
        p = ln[3:].strip().strip('"')
        if not (p.endswith(".md") or p.startswith((".obsidian/", ".vscode/"))):
            out.append(p)
    return out


def guards():
    if git("rev-parse", "--abbrev-ref", "HEAD").strip() != "main":
        raise Stop("the repo is not on branch main")
    if git("diff", "--cached", "--name-only").strip():
        raise Stop("something is staged in the repo: a run never commits another change")
    dirty_in = build_inputs_dirty()
    if dirty_in:
        raise Stop(f"tracked files the build could read are modified ({', '.join(dirty_in[:4])}): commit or stash them first")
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


def text_file(text):
    """A temporary .txt holding text, its handle closed (on Windows an open mkstemp handle blocks the later unlink)."""
    fd, p = tempfile.mkstemp(suffix=".txt")
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        fh.write(text)
    return Path(p)


def venv_python():
    return (REPO / ".venv" / "Scripts" / "python.exe").resolve()


def on_freeze(gold, data, dry=False, push=True):
    # H1: Text-Fabric (the tf-gold module) and the engine's imports exist only in the repo's .venv
    if Path(sys.executable).resolve() != venv_python():
        print(f"refused: run with {venv_python()} (this is {sys.executable})"); return 1
    lock = Path(gold) / "backend" / ".publish-readers-bofm.lock"
    try:
        if lock.exists() and time.time() - lock.stat().st_mtime > 7200:
            lock.unlink()
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.close(fd)
    except FileExistsError:
        print("another run holds the lock"); return 0
    res = {"time": now(), "chapters": [], "result": "refused", "reason": None, "commit": None, "live": None}
    wrote, quiet, look = False, False, None
    try:
        # F4 / M1: before the first look (an unpushed commit's gold.json would make its chapter look imported already)
        if not dry and git("rev-list", "origin/main..HEAD").strip():
            print(calibrate_recover())
            reset = recover_unpushed()
            if reset:
                res["reset_unpushed"] = reset
                print(f"reset {len(reset)} unpushed gold commit(s) left by an earlier run: {', '.join(c[:7] for c in reset)}")
        # M2: the first look at the gold-study state is inside the guarded block too
        rep, _ = gi.run(gold, data, dry=True)
        look = rep
        if rep["nothing_new"]:
            quiet = True                 # nothing to publish: the last run's status stays as it was
            print("nothing new frozen" + (f"; skipped: {rep['skipped']}" if rep["skipped"] else ""))
            return 0
        chapters = res["chapters"] = [x["chapter"] for x in rep["imported"]]
        print(calibrate_restore())
        guards()
        pg0 = tree_sha(PREGOLD)
        wrote = True
        rep, ents = gi.run(gold, data, dry=False, post=False)    # F3: the notes are posted once the outcome is known
        look = rep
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
        # H3: stage the gold paths only (guards refused anything else staged, and any modified build input). Both modes:
        # the rehearsal runs the commit-msg hook's checks on the real message and the real staged set (the second
        # real run was refused there: the message named a category, "gold", the scope check does not have).
        git("add", "--", *GOLD_PATHS)
        staged = git("diff", "--cached", "--name-only").splitlines()
        outside = [p for p in staged if not any(p == g or p.startswith(g + "/") for g in GOLD_PATHS)]
        if outside:
            raise Stop(f"staged files outside the gold paths: {outside[:4]}")
        msg = commit_message(chapters, rep["imported"], lay, sw, staged)
        mf = text_file(msg)
        try:
            for chk in ("check_canon_extensions.py", "check_commit_scope.py"):
                run(["py", "-3", f"5-machinery/validators/{chk}", str(mf)], f"the commit-msg hook's {chk}")
            print("commit-msg checks passed on the staged gold paths")
            if not dry:
                git("commit", "-q", "-F", str(mf), "--", *GOLD_PATHS)
        finally:
            mf.unlink(missing_ok=True)
        if dry:
            # F2 through the real build: live_check --local --gold on the built pages. Its lines check takes one non-gold
            # verse per book (unchanged since HEAD); its mark check reads every gold verse on those pages.
            gk = {(gs.BOOK[r.rsplit(" ", 1)[0]][0], r.rsplit(" ", 1)[1]) for e in gl.latest(ents).values()
                  for r in e.get("verses", {}) if r not in (e.get("held") or {})}
            lines_ = []
            for stem in sorted({s for s, _ in gk}):
                f_ = next(f for f in PUBLISHED.glob("*-v5.txt") if re.sub(r"^\d+-|-2020.*$", "", f.stem) == stem)
                cvs_ = re.findall(r"(?m)^(\d+:\d+)\s*$", f_.read_text(encoding="utf-8"))
                lines_.append(f"{stem.replace('_', '').lower()} {next(cv for cv in cvs_ if (stem, cv) not in gk)}")
            vf = text_file("\n".join(lines_) + "\n")
            try:
                out = run([sys.executable, str(HERE / "live_check.py"), "--local", "--gold", "--verses", str(vf)],
                          "live_check --local --gold (rehearsal)")
            finally:
                vf.unlink()
            print(" | ".join(x for x in out.strip().splitlines() if x.startswith(("gold verses", "calibration: the hand"))))
            # the commit's own gate on the built state: the pre-commit hook's validators, as the hook runs them (py -3).
            # The first real run was refused there (validate_text_integrity's page reader missed the hand-lined verses).
            out = run(["py", "-3", "5-machinery/validators/run_all.py", "--baseline-check"], "the pre-commit validators")
            print(" | ".join(x for x in out.strip().splitlines() if x.startswith(("TOTAL VIOLATIONS", "No regressions"))))
            would = gi.build_replies([], rep["logs"], rep["now"], {ch: "live" for ch in rep["logs"]})
            print(f"notes for Stan's page (a rehearsal posts none): {len(would)} "
                  f"({sum(1 for q in would if q['id'].startswith('gold-publish-'))} publish notes)")
            changed = git("status", "--porcelain", "--", *GOLD_PATHS).strip().splitlines()
            if restore():
                raise Stop("rehearsal: the gold paths were not restored")
            res.update(result="rehearsal passed (nothing committed; every gold path restored)", imported=rep["imported"],
                       would_change=len(changed))
            print(f"rehearsal passed: {len(changed)} paths would change; restored")
            status(gold, res, dry); return 0
        commit = git("rev-parse", "HEAD").strip()
        res["commit"] = commit
        out = run([sys.executable, str(HERE / "live_check.py"), "--commit", commit, "--local", "--gold"], "live_check --local")
        print(out.strip().splitlines()[-1])
        if not push:
            res.update(result="committed, not pushed (--no-push)"); return 0
        git("push", "-q", "origin", "main")
        res.update(result="pushed")
        last = ""
        for _ in range(15):
            time.sleep(60)
            r = subprocess.run([sys.executable, str(HERE / "live_check.py"), "--commit", commit, "--gold"], cwd=REPO,
                               capture_output=True, text=True, encoding="utf-8")
            last = (r.stdout or r.stderr or "").strip()
            if r.returncode == 0:
                res.update(result="live", live="pass: " + last.splitlines()[-1]); break
        else:
            # M3: a publish the site never showed is a failure, in the exit code and the status
            res.update(result="pushed; not live", live="fail: the live site did not carry the moved verses within 15 "
                       f"minutes: {last[-400:]}")
            print("refused:", res["live"])
            notify(gold, look, res, "pushed; not live", published=True)
            refresh_v6(res)
            return 1
        notify(gold, look, res, "live", published=True)
        refresh_v6(res)
        return 0
    except Exception as e:           # H1: whatever fails, the gold paths go back and the reason is reported
        res["reason"] = f"{type(e).__name__}: {e}"[:1000]
        if res["commit"]:
            res["result"] = "committed; " + ("push failed" if res["result"] != "pushed" else "after the push")
        elif wrote:
            left = restore()
            if left:
                res["reason"] += f" | RESTORE INCOMPLETE - these gold paths still differ from HEAD: {left[:300]}"
        print("refused:", res["reason"])
        if not dry and look:             # F3: a freeze that publishes nothing tells Stan so, on the page
            pushed = res["result"].endswith("after the push")
            notify(gold, look, res, "pushed; not live" if pushed else "refused", published=pushed, why=res["reason"])
            if pushed:
                refresh_v6(res)
        return 1
    finally:
        if not quiet and (not dry or res["reason"]):
            try:
                status(gold, res, dry)
            except Exception as e:
                print("status not written:", e)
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
