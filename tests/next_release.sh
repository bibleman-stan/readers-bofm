# A true next release of a build, for the page-choice test: bash tests/next_release.sh <commit> <out file>
# In a temporary worktree of <commit>, the commit's own reader stamp is put at the top of editions/earlier-releases.json
# and the reader is built again (editions/make_reader.py), as the next release will be. Its front page is written to
# <out file>. For a commit older than the published release, that release is listed too. Nothing in this checkout
# changes; the temporary worktree is removed.
set -euo pipefail
ref=$1; out=$2
here=$(git rev-parse --show-toplevel)
tmp=$(mktemp -d)/next
git -C "$here" -c core.autocrlf=false worktree add -q --detach "$tmp" "$ref"
trap 'git -C "$here" worktree remove --force "$tmp"' EXIT
cd "$tmp"
py=$(command -v py >/dev/null && echo "py -3" || echo python3)
$py -X utf8 - <<'EOF'
import json, re, pathlib
stamp = re.search(r"const VERSION = '([0-9a-f]{10})'", pathlib.Path("0-data/1830/reader/sw.js").read_text(encoding="utf-8"))[1]
p = pathlib.Path("editions/earlier-releases.json"); listed = json.loads(p.read_text(encoding="utf-8"))
assert stamp not in listed["stamps"], stamp
listed["stamps"].insert(0, stamp)
# a commit older than the published release (to show an old fault) must list that release too, or the build stops
import subprocess
shown = subprocess.run(["git", "show", "origin/main:0-data/1830/reader/sw.js"], capture_output=True, text=True, encoding="utf-8").stdout
published = re.search(r"const VERSION = '([0-9a-f]{10})'", shown)
if published and published[1] not in listed["stamps"]:
    listed["stamps"].insert(1, published[1]); print("also lists the published release", published[1])
p.write_text(json.dumps(listed, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
print("next release lists", stamp)
EOF
$py -X utf8 editions/make_reader.py > /dev/null
cp 0-data/1830/reader/index.html "$out"
echo "next release $(grep -o "THIS_RELEASE = '[0-9a-f]*'" "$out") written to $out"
