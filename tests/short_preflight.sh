#!/usr/bin/env bash
# The short run's own harness, in seconds, before its browser tests (F170, CodAM: the first short run spent 28 minutes
# reaching two faults of its harness that these cases show at once): runner-lanes with SHORT=1 as run.sh has it, and
# chapter-address on the subset that failed (Words of Mormon first, then Mosiah 1 to 3). With PREFLIGHT_ALL=1, all eight
# subsets a short run can give: each book of one chapter alone, the five together, that one, and chapters far apart; run
# them when the harness changes (CodAM: the eight start 32 browsers, too many for every short release).
# bash tests/short_preflight.sh <built site folder>
set -uo pipefail
T=$(cd "$(dirname "$0")" && pwd); site=${1:?site folder}
py=$(command -v py >/dev/null && echo "py -3" || echo python3)
win() { command -v cygpath >/dev/null && cygpath -w "$1" || echo "$1"; }
# a chapter-address log passes only with one line for each width, each 0 wrong of 5 x the chapters asked for (CodPipe)
widths_ok() { local out=$1 n=$(( 5 * $2 )) w
  for w in 764 420; do [ "$(echo "$out" | grep -c "^$w px: ")" = 1 ] || return 1
    echo "$out" | grep -qx "$w px: 0/$n wrong, extra failures 0" || return 1; done
  [ "$(echo "$out" | grep -cE '^[0-9]+ px: ')" = 2 ]; }
# sourced (the plants of tests/short_preflight_plants.sh): the function only
[ "${BASH_SOURCE[0]}" = "$0" ] || return 0
bad=0
bash "$T/short_preflight_plants.sh" > /dev/null 2>&1 && echo "preflight reading of the logs, eight plants: ok" || { echo "FAIL preflight plants"; bad=1; }
SHORT=1 bash "$T/runner_lanes.sh" > /dev/null 2>&1 && echo "preflight runner-lanes under SHORT=1: ok" || { echo "FAIL preflight runner-lanes under SHORT=1"; bad=1; }
subsets="words-of-mormon-1,mosiah-1,mosiah-2,mosiah-3"
[ "${PREFLIGHT_ALL:-}" = 1 ] && subsets="words-of-mormon-1 enos-1 jarom-1 omni-1 4nephi-1 $subsets enos-1,jarom-1,omni-1,words-of-mormon-1,4nephi-1 1nephi-1,alma-30,moroni-10"
for chs in $subsets; do
  out=$($py -X utf8 "$(win "$T/chapter_address.py")" "$(win "$site")" --jobs 2 --chapters "$chs" 2>&1); rc=$?
  k=$(echo "$chs" | tr ',' '\n' | grep -c .)
  if [ $rc -eq 0 ] && widths_ok "$out" "$k"; then echo "preflight chapter-address $chs: ok"
  else echo "FAIL preflight chapter-address $chs (exit $rc)"; echo "$out" | tail -3; bad=1; fi
done
[ $bad = 0 ] && echo "all passed" || exit 1
