#!/usr/bin/env bash
# F129 shown: a browser command that never gets an answer stops the test at once and names itself. In a copy of each
# test whose cmd now has a limit (switch-fail with its own record of the command among them), the 40th command is replaced by one Chrome never answers (an evaluation of a promise
# that never settles). Each copy must exit 1 within 90 s with a "STOPPED no reply in 30 s to Runtime.evaluate (... planted
# F129 ...)" line; the same test unplanted is run by run.sh as usual.
#   bash lost_reply.sh <work folder with site-new> <base url of the new site> <log folder>
set -uo pipefail
here=$(git rev-parse --show-toplevel); W=$1; U=$2; L=$3; mkdir -p "$L"
tmp=$(mktemp -d); bad=0
for case in keys:U rapid:U cmp:U joins:U vm:U gear:U chapter-head:U old-book:U switch-fail: jump-settle:; do
  t=${case%%:*}; args=("$W"); [ "${case#*:}" = U ] && args+=("$U")
  sed 's#const cmd=(method,params={})=>new Promise(r=>{#let nCmd=0;const cmd=(method,params={})=>new Promise(r=>{if(++nCmd===40){method="Runtime.evaluate";params={expression:"new Promise(()=>{}) /* planted F129 */",awaitPromise:true}};#' \
    "$here/tests/browser/$t.mjs" > "$tmp/$t.mjs"
  grep -q 'planted F129' "$tmp/$t.mjs" || { echo "$t: could not plant"; bad=1; continue; }
  s=$SECONDS; timeout 120 node "$tmp/$t.mjs" "${args[@]}" > "$L/$t.txt" 2>&1; rc=$?; d=$((SECONDS-s))
  line=$(grep -m1 '^STOPPED no reply in 30 s to Runtime.evaluate (new Promise(()=>{}) /\* planted F129 \*/)' "$L/$t.txt")
  if [ $rc -eq 1 ] && [ -n "$line" ] && [ $d -le 90 ]; then echo "$t: stopped as it must, exit 1 in $d s: $line"
  else echo "$t: WRONG: exit $rc in $d s; STOPPED line: ${line:-none}"; bad=1; fi
done
rm -rf "$tmp"
exit $bad
