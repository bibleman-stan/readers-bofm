# The three steps that decide whether a release may take the short run (rule 2 of atu-method
# reviews/2026-12-28-release-pace/README.md), with no browser: run.sh's SHORT block runs them first, and a fault trial can
# run them alone (F156: two planted faults in the built books passed the two Python checks and waited for the rebuild).
#   bash tests/short_gate.sh <full-run base> <new commit> [work folder] [live commit, defaults to base]
# 1. tests/short_guard.py: only text, notes, lines or word swaps changed against the full-run base;
# 2. every built file is what the new commit's sources make: the commit is built again in a folder of its own, its two
#    generated folders (0-data/1830/pages, forward and reader) emptied first as tests/display_only.py does, and nothing under 0-data
#    may differ (a file changed by hand, left from an older build, or written by neither generator means the full run;
#    ClAM, CodBM);
# 3. tests/accepted_content.py in the new commit: the content is what the partners accepted, against the export and the
#    records named in its editions/accepted.json, found through ACCEPTED_EXPORT, ACCEPTED_WIKI, ACCEPTED_PIPELINE (CodWiki)
#    and ACCEPTED_METHOD (atu-method, for the Analysis concordance's build, F175).
# Exit 0 only if all three pass, with the line "SHORT GATE: passed"; otherwise the first refusal is printed and exit 1.
set -uo pipefail
here=$(git rev-parse --show-toplevel); T="$here/tests"
base=${1:?full-run base}; new=${2:?new commit}; W=${3:-$(mktemp -d)}
# Resolve here because HEAD in the detached rebuild worktree is the candidate.
live=$(git rev-parse --verify --end-of-options "${4-$base}^{commit}") || { echo "SHORT RUN REFUSED: cannot resolve live commit"; exit 1; }
mkdir -p "$W"; W=$(cd "$W" && pwd)
py=$(command -v py >/dev/null && echo "py -3" || echo python3)
win() { command -v cygpath >/dev/null && cygpath -w "$1" || echo "$1"; }
(cd "$here" && $py -X utf8 "$(win "$T/short_guard.py")" "$base" "$new") || { echo "SHORT RUN REFUSED: this release needs the full run"; exit 1; }
rb="$W/rebuild"; rm -rf "$rb"; git -C "$here" worktree add -q --detach "$rb" "$new" || exit 1
(cd "$rb" && rm -rf 0-data/1830/pages 0-data/1830/forward 0-data/1830/reader && $py -X utf8 editions/make_1830.py > /dev/null && $py -X utf8 editions/make_reader.py > /dev/null &&
 left=$(git status --porcelain --untracked-files=all -- 0-data) && { [ -z "$left" ] || { echo "$left" | head -20; false; }; })
same=$?; git -C "$here" worktree remove --force "$rb"
[ $same -eq 0 ] || { echo "SHORT RUN REFUSED: the built files are not what the sources make"; exit 1; }
git -C "$here" worktree add -q --detach "$rb" "$new" || exit 1
(cd "$rb" && ACCEPTED_LIVE="$live" $py -X utf8 tests/accepted_content.py); acc=$?; git -C "$here" worktree remove --force "$rb"
[ $acc -eq 0 ] || { echo "SHORT RUN REFUSED: the content is not what was accepted"; exit 1; }
echo "SHORT GATE: passed"
