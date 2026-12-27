#!/usr/bin/env bash
# F134 shown: run.sh's run() counts a test as passed only with exit 0 and its own line saying so. Four planted tests go
# through run() as run.sh defines it (taken from run.sh itself): exit 0 with an empty log, exit 0 with checks but no
# final line, exit 1, and a plain pass. Only the last may pass.   bash empty_log.sh
here=$(git rev-parse --show-toplevel); O=$(mktemp -d); bad=0
eval "$(sed -n '/^PASSED=/p;/^run() {/,/; }$/p' "$here/tests/run.sh")"
type run >/dev/null && [ -n "$PASSED" ] || { echo "could not take run() from run.sh"; exit 2; }
run empty-exit0 bash -c 'exit 0'
run no-final-line bash -c 'echo "ok   a check"; exit 0'
run exit1 bash -c 'echo "1 FAILED"; exit 1'
run plain-pass bash -c 'echo "ok   a check"; echo "all passed"'
for n in empty-exit0 no-final-line exit1; do [ -e "$O/FAILED-$n" ] && echo "$n: failed, as it must" || { echo "$n: WRONG, counted as passed"; bad=1; }; done
[ -e "$O/FAILED-plain-pass" ] && { echo "plain-pass: WRONG, counted as failed"; bad=1; } || echo "plain-pass: passed, as it must"
rm -rf "$O"; exit $bad
