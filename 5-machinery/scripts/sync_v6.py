"""m149: Stan's hand-editing folder, 6-stan-edits/ (design 4-process/design-m149-v6-stan-sync-2026-12-06.md, v3).

    python 5-machinery/scripts/sync_v6.py --init                 # design section 1: one .md per book, from HEAD's v5
    python 5-machinery/scripts/sync_v6.py --refresh [--apply]    # after a release: unedited verses to HEAD's v5

--init never overwrites: it refuses if the folder already holds a base record, so Stan's edits cannot be clobbered.

--refresh (design section 4, the form that needs no operations layer; the sync and its stored operations are not built):
  - a verse is Stan's edit when its folder text differs from ITS OWN base text. The base record (_base.json) keeps
    "files": {book: commit} and, per verse where it differs, "verses": {book: {c:v: commit}} - a verse refreshed into a
    book Stan has edited elsewhere gets today's base, so a later refresh still knows it is unedited;
  - an unedited verse that differs from HEAD's v5 is rewritten to it; an edited verse is never touched (reported);
  - every refreshed verse keeps its earlier bases in "previous": {book: {c:v: [commit, ...]}}. Contract for the sync
    when it is built (atu-method, 2026-12-14): a folder verse equal to one of its PREVIOUS base texts is a stale save
    (an editor that held the file open across a refresh wrote the old lines back) - the sync asks Stan and never applies
    it as his edit. And m194 (a), ruled by Stan 2026-12-14: on a verse his frozen gold covers, gold wins - the sync
    refuses a v6 change to a gold verse and tells him to reopen that verse on the gold page;
  - the folder is copied to bom-reader-private/stan-v6-snapshots/<time>/ first (M5); each file is written atomically,
    the target re-read just before the rename, and the file redone if Stan saved in between (N12);
  - v5 in the working tree must equal HEAD's. Calibrated first (m23) on a throwaway repository.
gold_publish.py runs --refresh after a gold publish goes live (Stan, 2026-12-11: v6 follows every release)."""
import json, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
FOLDER = REPO / "6-stan-edits"
V5 = "data/text-files/v5-published"
BASE = FOLDER / "_base.json"
SNAPS = Path.home() / "Dropbox/bom-reader-private/stan-v6-snapshots"


def git(*a, cwd=None):
    return subprocess.run(["git", *a], cwd=cwd or REPO, capture_output=True, check=True).stdout


def init():
    if BASE.exists():
        sys.exit(f"refused: {FOLDER.name} already initialised (base {json.loads(BASE.read_text())['commit'][:7]}) - "
                 "nothing written")
    ignored = subprocess.run(["git", "check-ignore", "-q", "6-stan-edits/x.md"], cwd=REPO).returncode == 0
    if not ignored:
        sys.exit("refused: 6-stan-edits/ is not gitignored")
    FOLDER.mkdir(exist_ok=True)
    commit = git("rev-parse", "HEAD").decode().strip()
    names = [n for n in git("ls-tree", "--name-only", commit, "--", V5 + "/").decode().split() if n.endswith(".txt")]
    assert len(names) == 15, names
    for n in names:
        out = FOLDER / (Path(n).stem + ".md")
        assert not out.exists(), f"refused: {out.name} exists"
        data = git("show", f"{commit}:{n}")
        out.write_bytes(data)
        assert out.read_bytes() == data
    BASE.write_text(json.dumps({"commit": commit, "time": time.strftime("%Y-%m-%dT%H:%M:%S")}) + "\n", encoding="utf-8")
    print(f"6-stan-edits ready: {len(names)} books, copied from {commit[:7]}")


# ---- refresh -------------------------------------------------------------------------------------------------------------

def blocks(text):
    """[kind, ...]: ['v', c:v, [lines]] for a verse, ['x', line] for anything else (a marker, a blank line)."""
    out, cur = [], None
    for ln in text.replace("\r\n", "\n").split("\n"):
        st = ln.strip()
        if re.fullmatch(r"\d+:\d+", st):
            cur = ["v", st, []]; out.append(cur)
        elif re.match(r"\s*#\s*read to", ln):
            cur = None; out.append(["x", ln])
        elif st and cur is not None:
            cur[2].append(st)
        elif not st:
            cur = None; out.append(["x", ""])
        else:
            out.append(["x", ln])
    return out


def vmap(text):
    return {b[1]: b[2] for b in blocks(text) if b[0] == "v"}


def rebuild(text, new_lines):
    """text with the verses in new_lines {c:v: [lines]} replaced; everything else as it was."""
    nl = "\r\n" if "\r\n" in text else "\n"
    out = []
    for b in blocks(text):
        if b[0] == "v":
            out.append(b[1]); out += new_lines.get(b[1], b[2])
        else:
            out.append(b[1])
    return nl.join(out)


def refresh(apply=False, repo=None, folder=None, snaps=None):
    """Returns {"refreshed": [book c:v], "edited": [book c:v], "head", "snapshot"}; refuses (RuntimeError) on a v5
    working tree that differs from HEAD or a book whose verse set differs from HEAD's."""
    repo, folder, snaps = Path(repo or REPO), Path(folder or FOLDER), Path(snaps or SNAPS)
    basef = folder / "_base.json"
    B = json.loads(basef.read_text(encoding="utf-8"))
    if git("status", "--porcelain", "--", V5, cwd=repo).strip():
        raise RuntimeError("v5 in the working tree differs from HEAD")
    head = git("rev-parse", "HEAD", cwd=repo).decode().strip()
    files = B.setdefault("files", {})
    if not files:                                         # an --init record: one commit for every book
        for n in git("ls-tree", "--name-only", head, "--", V5 + "/", cwd=repo).decode().split():
            if n.endswith(".txt"):
                files[Path(n).stem] = B["commit"]
    vb, prev = B.setdefault("verses", {}), B.setdefault("previous", {})
    shown = {}

    def at(commit, stem):
        if (commit, stem) not in shown:
            shown[(commit, stem)] = vmap(git("show", f"{commit}:{V5}/{stem}.txt", cwd=repo).decode("utf-8"))
        return shown[(commit, stem)]

    def plan_for(stem, text):
        cur, hv = vmap(text), at(head, stem)
        if set(cur) != set(hv):
            raise RuntimeError(f"{stem}: the folder's verse set differs from HEAD's")
        todo, edited = [], []
        for cv in cur:
            if cur[cv] != at(vb.get(stem, {}).get(cv, files[stem]), stem)[cv]:
                edited.append(cv)
            elif cur[cv] != hv[cv]:
                todo.append(cv)
        return todo, edited, hv

    report = {"head": head, "refreshed": [], "edited": [], "snapshot": None}
    plans = {}
    for stem in sorted(files):
        todo, edited, _ = plan_for(stem, (folder / f"{stem}.md").read_text(encoding="utf-8"))
        plans[stem] = todo
        report["edited"] += [f"{stem} {cv}" for cv in edited]
    if not apply:
        report["refreshed"] = [f"{s} {cv}" for s, t in plans.items() for cv in t]
        return report
    stamp, k = time.strftime("%Y%m%d-%H%M%S"), 1
    snaps.mkdir(parents=True, exist_ok=True)
    while True:                                           # two refreshes in one second never share a snapshot
        snap = snaps / (stamp if k == 1 else f"{stamp}-{k}")
        try:
            snap.mkdir(); break
        except FileExistsError:
            k += 1
    for p in folder.iterdir():
        if p.is_file():
            shutil.copy2(p, snap / p.name)
    report["snapshot"] = str(snap)
    edited_now = {}
    for stem in sorted(files):
        f = folder / f"{stem}.md"
        for _ in range(5):                                # N12: redo the file if Stan saved it in between
            t0 = f.read_text(encoding="utf-8")
            todo, edited, hv = plan_for(stem, t0)
            edited_now[stem] = edited
            if not todo:
                break
            new = rebuild(t0, {cv: hv[cv] for cv in todo})
            fd, tmp = tempfile.mkstemp(dir=folder, prefix=".tmp-")
            with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
                fh.write(new)
            if f.read_text(encoding="utf-8") != t0:
                os.unlink(tmp); continue
            os.replace(tmp, f)
            assert vmap(f.read_text(encoding="utf-8")) == {k: (hv[k] if k in todo else v) for k, v in vmap(t0).items()}
            for cv in todo:
                old = vb.get(stem, {}).get(cv, files[stem])
                prev.setdefault(stem, {}).setdefault(cv, [])
                if old not in prev[stem][cv]:
                    prev[stem][cv].append(old)
                report["refreshed"].append(f"{stem} {cv}")
            break
        else:
            raise RuntimeError(f"{stem}: the file kept changing during the refresh; nothing more written to it")
    # every verse not edited now equals HEAD: its base is HEAD. A book with no edit takes HEAD as a whole.
    for stem in sorted(files):
        keep = {cv: vb.get(stem, {}).get(cv, files[stem]) for cv in edited_now.get(stem, [])}
        files[stem] = head
        vb[stem] = {cv: c for cv, c in keep.items() if c != head}
        if not vb[stem]:
            del vb[stem]
    report["edited"] = [f"{s} {cv}" for s, e in edited_now.items() for cv in e]
    B.update(commit=head, time=time.strftime("%Y-%m-%dT%H:%M:%S"))
    fd, tmp = tempfile.mkstemp(dir=folder, prefix=".tmp-")
    with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
        fh.write(json.dumps(B, indent=1, sort_keys=True) + "\n")
    os.replace(tmp, basef)
    return report


def calibrate():
    """m23, on a throwaway repository: an unedited verse is refreshed and its earlier base kept; an edited verse is never
    touched; a verse refreshed into an edited book is refreshed again at the next release (the per-file base missed it)."""
    with tempfile.TemporaryDirectory() as td:
        t = Path(td) / "r"; fo = t / "6-stan-edits"; v = t / V5
        v.mkdir(parents=True); fo.mkdir()
        git("init", "-q", str(t), cwd=td)
        git("config", "user.email", "calibration@localhost", cwd=t); git("config", "user.name", "calibration", cwd=t)

        def release(a, b, msg):
            (v / "bk.txt").write_text(f"1:1\n{a}\n\n1:2\n{b}\n", encoding="utf-8")
            git("add", "-A", cwd=t); git("commit", "-q", "-m", msg, cwd=t)
            return git("rev-parse", "HEAD", cwd=t).decode().strip()
        c1 = release("I Nephi", "having been born", "one")
        (fo / "bk.md").write_bytes((v / "bk.txt").read_bytes())
        (fo / "_base.json").write_text(json.dumps({"commit": c1, "files": {"bk": c1}}), encoding="utf-8")
        (fo / "bk.md").write_text("1:1\nI Nephi\n\n1:2\nhaving been\nborn\n", encoding="utf-8")       # Stan edits 1:2
        c2 = release("I,\nNephi", "having been born", "two")
        r = refresh(True, t, fo, Path(td) / "snaps")
        cur = vmap((fo / "bk.md").read_text(encoding="utf-8"))
        assert r["refreshed"] == ["bk 1:1"] and cur["1:1"] == ["I,", "Nephi"], f"calibration: sync_v6 must-find - refresh ({r})"
        assert r["edited"] == ["bk 1:2"] and cur["1:2"] == ["having been", "born"], \
            "calibration: sync_v6 must-not - an edited verse is never touched"
        B = json.loads((fo / "_base.json").read_text(encoding="utf-8"))
        assert B["previous"]["bk"]["1:1"] == [c1] and B["verses"]["bk"] == {"1:2": c1} and B["files"]["bk"] == c2, \
            f"calibration: sync_v6 - the base record ({B})"
        release("I, Nephi,", "having been born", "three")
        r = refresh(True, t, fo, Path(td) / "snaps")
        assert r["refreshed"] == ["bk 1:1"] and r["edited"] == ["bk 1:2"], \
            f"calibration: sync_v6 must-find - a verse refreshed into an edited book is refreshed again ({r})"
        assert json.loads((fo / "_base.json").read_text(encoding="utf-8"))["previous"]["bk"]["1:1"] == [c1, c2], \
            "calibration: sync_v6 - every earlier base is kept"
    return "sync_v6: calibration passed (refresh, edited verse untouched, per-verse base, earlier bases kept)"


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    if a == ["--init"]:
        init()
    elif a and a[0] == "--refresh":
        print(calibrate())
        r = refresh("--apply" in a)
        print(f"{'refreshed' if '--apply' in a else 'would refresh'}: {len(r['refreshed'])} verses; Stan's edited verses "
              f"left untouched: {len(r['edited'])} {r['edited'][:8]}" + (f"; snapshot {r['snapshot']}" if r["snapshot"] else ""))
    else:
        print(__doc__)
