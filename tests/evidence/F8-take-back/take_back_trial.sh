# F8 trial: README "Taking back a release", followed on a copy. P (default 942c8d3) stands for origin/main, G = 9d1ddb9.
# bash take_back_trial.sh <scratch folder>    (log on stdout)
set -uo pipefail
S=$1; P=${2:-942c8d3}; G=9d1ddb9; T=/c/tmp/bofm-tb
start=$SECONDS
step() { echo; echo "== $* ($((SECONDS-start)) s)"; }
cd <repo>
git worktree remove --force $T 2>/dev/null; git branch -D take-back-trial 2>/dev/null
step "1. git switch -c take-back <P>  (as a new worktree, the copy)"
git worktree add -q -b take-back-trial $T $P || exit 1
cd $T
step "2. git checkout G -- 0-data editions .github/site-files.txt; git checkout P -- editions/earlier-releases.json"
git checkout $G -- 0-data editions .github/site-files.txt && git checkout $P -- editions/earlier-releases.json || exit 1
step "3. P's stamp first in stamps"
PS=$(grep -o "THIS_RELEASE = '[0-9a-f]*'" 0-data/1830/reader/index.html | head -1)   # before the rebuild: still G's page
PS=$(git show $P:0-data/1830/reader/index.html | grep -o "THIS_RELEASE = '[0-9a-f]*'" | grep -o "[0-9a-f]\{10\}")
echo "P's stamp: $PS"
py -3 -I $S/stamp_top.py . $PS || exit 1
step "4. make_1830.py, make_reader.py"
py -3 -X utf8 editions/make_1830.py | tail -3 && py -3 -X utf8 editions/make_reader.py | tail -1 || exit 1
NS=$(grep -o "THIS_RELEASE = '[0-9a-f]*'" 0-data/1830/reader/index.html)
echo "new stamp: $NS"
step "5. commit, then tests/run.sh HEAD P"
git add -A 0-data editions .github/site-files.txt && git commit -q -m "take back: the content of $G again, as a new release listing $PS (F8 trial, not published)" || exit 1
git log --oneline -1
echo "content against G, outside earlier-releases.json and the stamped reader files:"
git diff --stat $G HEAD -- 0-data editions .github/site-files.txt ':(exclude)editions/earlier-releases.json' ':(exclude)0-data/1830/reader/index.html' ':(exclude)0-data/1830/reader/sw.js' | tail -2
echo "(end of difference list)"
bash tests/run.sh HEAD $P $S/tw-tb > $S/tb-suite.log 2>&1; rc=$?
grep -v "^site of\|^next release\|^work folder" $S/tb-suite.log | sed "s|$S|<work>|g"
echo "suite exit $rc"
step "done"
