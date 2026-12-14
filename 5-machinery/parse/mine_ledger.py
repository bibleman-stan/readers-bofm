"""Mine ledger records from cache commits made without them (build_cache.py's contract: a correction enters the cache
only as a ledger record). For each commit, in the order given, every verse whose cached parse differs from the commit's
parent becomes one record, its step named by the commit's short sha:
  set      only fields 0-4 (id, head, deprel, upos, lemma) changed, same sentences and words
  verse    the sentence split changed, same words in the same order (old_lengths, first five fields of every token)
  replace  anything else (the verse's words or offsets changed)
Prints the counts; --append adds the records to ledger.jsonl. Then build_cache.py must report the cache equal to
base + ledger.

    py -3 5-machinery/parse/mine_ledger.py <commit> [<commit> ...] [--append]
"""
import json, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
LEDGER = HERE / "ledger.jsonl"
CACHE = "data/parses/v0-cache"


def git(*a):
    return subprocess.run(["git", *a], cwd=REPO, capture_output=True, check=True).stdout.decode("utf-8")


def at(commit, book):
    return json.loads(git("show", f"{commit}:{CACHE}/{book}.json"))


def records(commit):
    sha = git("rev-parse", "--short=7", commit).strip()
    changed = [Path(p).stem for p in git("diff", "--name-only", f"{commit}^", commit, "--", CACHE).split()
               if p.endswith(".json")]
    out = []
    for book in sorted(changed):
        old, new = at(f"{commit}^", book), at(commit, book)
        if set(old) != set(new):
            raise SystemExit(f"{sha} {book}: the verse set changed - not a correction this tool can record")
        for cv in old:
            a, b = old[cv], new[cv]
            if a == b:
                continue
            ref = f"{book} {cv}"
            ta, tb = [t for s in a for t in s], [t for s in b for t in s]
            words_same = [t[5:] for t in ta] == [t[5:] for t in tb]
            if words_same and [len(s) for s in a] == [len(s) for s in b]:
                sets = [[si, ti, f, a[si][ti][f], b[si][ti][f]]
                        for si in range(len(a)) for ti in range(len(a[si])) for f in range(5)
                        if a[si][ti][f] != b[si][ti][f]]
                out.append({"n": 1, "step": sha, "ref": ref, "set": sets})
            elif words_same:
                out.append({"n": 1, "step": sha, "ref": ref, "old_lengths": [len(s) for s in a],
                            "verse": [[t[:5] for t in s] for s in b]})
            else:
                out.append({"n": 1, "step": sha, "ref": ref, "replace": b})
    return sha, out


def main():
    commits = [a for a in sys.argv[1:] if not a.startswith("--")]
    allr = []
    for c in commits:
        sha, rs = records(c)
        kinds = {k: sum(1 for r in rs if k in r) for k in ("set", "verse", "replace")}
        print(f"{sha}: {len(rs)} verses ({kinds})")
        allr += rs
    if "--append" in sys.argv:
        nl = "\r\n" if LEDGER.read_bytes().endswith(b"\r\n") else "\n"     # the working copy's own line ending
        with open(LEDGER, "a", encoding="utf-8", newline=nl) as f:
            for r in allr:
                f.write(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n")
        print(f"appended {len(allr)} records")


if __name__ == "__main__":
    main()
