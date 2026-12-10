"""m149: Stan's hand-editing folder, 6-stan-edits/ (design 4-process/design-m149-v6-stan-sync-2026-12-06.md, v3).

    python 5-machinery/scripts/sync_v6.py --init     # design section 1: one .md per book, copied from HEAD's v5

Only --init is built so far; the sync (diff against the recorded base, break operations, publish layer) is next. --init
never overwrites: it refuses if the folder already holds a base record, so Stan's edits cannot be clobbered."""
import json, subprocess, sys, time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
FOLDER = REPO / "6-stan-edits"
V5 = "data/text-files/v5-published"
BASE = FOLDER / "_base.json"


def git(*a):
    return subprocess.run(["git", *a], cwd=REPO, capture_output=True, check=True).stdout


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


if __name__ == "__main__":
    if sys.argv[1:] == ["--init"]:
        init()
    else:
        print(__doc__)
