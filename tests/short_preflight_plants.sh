#!/usr/bin/env bash
# short_preflight.sh's reading of a chapter-address log, on made-up logs (CodPipe): only one line a width, each 0/5k, passes
set -uo pipefail
source "$(dirname "$0")/short_preflight.sh" x
ok=$'selected 2 of 239 chapters: enos-1,omni-1\n764 px: 0/10 wrong, extra failures 0\n420 px: 0/10 wrong, extra failures 0'
bad=0
widths_ok "$ok" 2 && echo "ok: the good log passes" || { echo "FAIL the good log"; bad=1; }
for plant in "$ok"$'\n764 px: 0/10 wrong, extra failures 0' \
             "${ok/420 px: 0\/10/764 px: 0/10}" \
             "${ok//0\/10/0/5}" \
             "${ok//0\/10/0/0}" \
             "$ok"$'\n600 px: 0/10 wrong, extra failures 0' \
             "${ok/420 px: 0\/10 wrong, extra failures 0/}" \
             "${ok/764 px: 0\/10 wrong, extra failures 0/764 px: 1/10 wrong, extra failures 0}" \
             "${ok/extra failures 0/extra failures 1}"; do
  widths_ok "$plant" 2 && { echo "FAIL a planted log passed:"; echo "$plant"; bad=1; } || echo "ok: refused $(echo "$plant" | tail -n +2 | tr '\n' '|')"
done
[ $bad = 0 ] && echo "all passed" || exit 1
