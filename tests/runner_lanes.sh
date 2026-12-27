#!/usr/bin/env bash
# Exercise the actual parallel lanes and verdict, with a fast stand-in for timeout.
set -euo pipefail
sourcefile=${1:-$(dirname "$0")/run.sh}
t=$(mktemp -d)
trap 'rm -rf "$t"' EXIT
sed -n '/^failed=()/,/^wait \$l1 /p; /^echo "--- lines with a failure"/,$p' "$sourcefile" > "$t/lanes"
grep -q '^wait ' "$t/lanes"
grep -q '^if .*failed.*exit 1' "$t/lanes"
for bad in none switch switch-fail joins; do
  O="$t/$bad"; mkdir "$O"
  rc=0
  (set +e; T=. WW=. U=.
   timeout() { echo "all passed"; if [ "$name" = "$bad" ]; then return 17; fi; return 0; }
   source "$t/lanes"
  ) > "$O/result" 2>&1 || rc=$?
  for testname in switch vm switch-fail rapid joins keys; do
    test -f "$O/$testname.txt" || { echo "FAIL missing $testname"; exit 2; }
  done
  if [ "$bad" = none ]; then
    test "$rc" = 0
    grep -Fxq "all passed (logs in $O)" "$O/result"
  else
    test "$rc" = 1
    grep -Fxq "FAILED: $bad (logs in $O)" "$O/result"
  fi
  echo "ok $bad => $rc"
done
echo "all passed"
