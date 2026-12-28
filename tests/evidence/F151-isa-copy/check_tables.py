# F150: the tables taken equal ClWiki's sums (first 16 places), and against a commit's tables only "text" and "source"
# change, with the same rows. py -3 -I -X utf8 check_tables.py <worktree> <commit of the live tables> <sums file: "name sum" a line>
import csv, hashlib, io, subprocess, sys
from pathlib import Path
wt, ref = Path(sys.argv[1]), sys.argv[2]
SUMS = dict(x.split() for x in open(sys.argv[3], encoding="utf-8").read().replace("|", "\n").splitlines() if x.strip())
rows = lambda t: list(csv.DictReader(io.StringIO(t), delimiter="\t", quoting=csv.QUOTE_NONE))
bad, changed = 0, {"text": 0, "source": 0}
for name, want in SUMS.items():
    f = wt / f"0-data/1830/isaiah/notes-{name}.tsv"; b = f.read_bytes()
    got = hashlib.sha256(b).hexdigest()[:16]
    if got != want: bad += 1; print("SUM DIFFERS", name, got, want)
    old = rows(subprocess.run(["git", "-C", str(wt), "show", f"{ref}:0-data/1830/isaiah/{f.name}"], capture_output=True, check=True).stdout.decode("utf-8"))
    new = rows(b.decode("utf-8"))
    if len(old) != len(new) or (old and list(old[0]) != list(new[0])): bad += 1; print("ROWS OR COLUMNS DIFFER", name); continue
    for o, n in zip(old, new):
        other = [k for k in o if k not in ("text", "source") and o[k] != n[k]]
        if other: bad += 1; print("OTHER FIELD CHANGED", name, o["verse"], other)
        for k in ("text", "source"): changed[k] += o[k] != n[k]
print(len(SUMS), "tables;", "rows changed: text", changed["text"], "source", changed["source"], ";", "ALL AS CLWIKI SAYS" if not bad else f"{bad} PROBLEMS")
