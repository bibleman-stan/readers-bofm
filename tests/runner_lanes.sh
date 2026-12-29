#!/usr/bin/env bash
# Exercise the actual parallel lanes and verdict, with a fast stand-in for timeout.
set -euo pipefail
sourcefile=${1:-$(dirname "$0")/run.sh}
t=$(mktemp -d)
trap 'rm -rf "$t"' EXIT
# run.sh's SHORT_SKIPS line too: run() reads it under SHORT=1, and without it set -u stops run() before any log (F170)
sed -n '/^SHORT_SKIPS=/p; /^failed=()/,/^wait \$l1 /p; /^echo "--- lines with a failure"/,$p' "$sourcefile" > "$t/lanes"
grep -q '^SHORT_SKIPS=' "$t/lanes"
grep -q '^wait ' "$t/lanes"
grep -q '^if .*failed.*exit 1' "$t/lanes"
mapfile -t names < <(awk '/^\( run / {for(i=1;i<NF;i++) if($i=="run") print $(i+1)}' "$t/lanes")
mapfile -t first < <(awk '/^\( run / {print $3}' "$t/lanes")
(( ${#first[@]} > 0 && ${#names[@]} >= ${#first[@]} ))
for scenario in none "${first[@]}" silent; do
  bad=$scenario
  if [ "$scenario" = silent ]; then bad=${names[-1]}; fi
  O="$t/$scenario"; mkdir "$O"
  rc=0
  (set +e; T=. WW=. U=.
   timeout() {
     if [ "$name" = "$bad" ] && [ "$scenario" = silent ]; then return 0; fi
     echo "all passed"
     if [ "$name" = "$bad" ]; then return 17; fi
     return 0
   }
   source "$t/lanes"
  ) > "$O/result" 2>&1 || rc=$?
  for testname in "${names[@]}"; do
    test -f "$O/$testname.txt" || { echo "FAIL missing $testname"; exit 2; }
  done
  if [ "$bad" = none ]; then
    test "$rc" = 0 && grep -Fxq "all passed (logs in $O)" "$O/result" || {
      cat "$O/result"; echo "FAIL clean lanes"; exit 1; }
  else
    test "$rc" = 1 && grep -Fxq "FAILED: $bad (logs in $O)" "$O/result" || {
      cat "$O/result"; echo "FAIL verdict for $scenario ($bad)"; exit 1; }
    if [ "$scenario" = silent ]; then
      grep -Fxq "STOPPED exit 0 but no line saying it passed" "$O/$bad.txt" || {
        echo "FAIL missing STOPPED for $bad"; exit 1; }
    fi
  fi
  echo "ok $scenario ($bad) => $rc, ${#names[@]} logs"
done
echo "all passed"
