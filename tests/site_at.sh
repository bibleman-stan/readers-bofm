# The site exactly as a commit publishes it: bash tests/site_at.sh <commit | .> <out folder>
# A commit is taken from git as it is, line endings untouched (core.autocrlf=false), and assembled by that commit's own
# publishing step (.github/workflows/pages.yml, "Assemble the site"). "." assembles this working tree with its own step.
# The generated pages and the reader are committed, so nothing is rebuilt. <out folder> is replaced.
set -euo pipefail
ref=$1; out=$2
here=$(git rev-parse --show-toplevel)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
if [ "$ref" = "." ]; then
  src=$here
else
  git -C "$here" -c core.autocrlf=false archive "$ref" | tar -x -C "$tmp"
  src=$tmp
fi
# the shell lines of the step, as the workflow runs them
awk '/name: Assemble the site/{f=1;next} f&&/run: \|/{r=1;next} r&&/^      - /{exit} r{sub(/^          /,"");print}' \
  "$src/.github/workflows/pages.yml" > "$tmp/assemble-step.sh"
[ -s "$tmp/assemble-step.sh" ] || { echo "no assembly step found in $ref's pages.yml"; exit 1; }
( cd "$src" && rm -rf _site && bash "$tmp/assemble-step.sh" > /dev/null )
rm -rf "$out"; mkdir -p "$(dirname "$out")"; mv "$src/_site" "$out"
echo "site of $ref: $(find "$out" -type f | wc -l) files in $out"
