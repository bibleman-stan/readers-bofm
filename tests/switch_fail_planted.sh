# browser/switch-fail.mjs can still fail (F95): four planted cases, each of which must stop or fail it.
#   never               the new worker never takes over: the run stops "NOT DECIDED", not a pass
#   never-missing-book  as never, and a saved book taken out of every store before the books are opened while it waits
#   never-wrong-book    as never, and that book replaced by an empty page
#   stale-page          the takeover as usual; the changed Enos page replaced in the store by the one before it
# and two for F88, the old store that stays after the takeover (allowed, if nothing is lost and the next visit removes it):
#   old-stays           made again by hand with the old Jarom once it went: it PASSES, every book offline, the next visit removes it
#   old-stays-missing-book  as old-stays, and Jarom opened in the page, then taken out of every store: it fails, 14 of 15
# and three for F96, the one command cut off by the old page loading itself that is forgiven:
#   cut-today           the page reloads itself once while a command of "the site of today" waits: forgiven, it PASSES
#   cut-today-twice     twice there: the second is counted, it fails
#   cut-elsewhere       once, in "after the takeover": counted, it fails
#   cut-navigate        once in "the site of today", by a load the page asks for that is not a reload: counted, it fails
# and first, with no browser, JUDGE_TEST=1: the rule itself on ten made-up cases (a later reload, an unrelated load...)
# bash tests/switch_fail_planted.sh <work folder of tests/run.sh, with site-v584, site-new and site-dbg>
# Run it whenever browser/switch-fail.mjs changes. Exit 0 only if every case came out as it must. About 8 minutes.
set -uo pipefail
here=$(cd "$(dirname "$0")" && pwd); W=$(cd "$1" && pwd); O="$W/out-planted"; mkdir -p "$O"; bad=0
win() { command -v cygpath >/dev/null && cygpath -w "$1" || echo "$1"; }
must() { grep -q -- "$2" "$O/$1.txt" || { echo "$1: missing \"$2\""; bad=1; }; }
JUDGE_TEST=1 node "$here/browser/switch-fail.mjs" > "$O/judge.txt" 2>&1; rc=$?; echo "judge: exit $rc"
[ $rc -eq 0 ] || bad=1; must judge '^judge: all 10 cases as they must'
for c in never never-missing-book never-wrong-book stale-page; do
  PLANT=$c node "$here/browser/switch-fail.mjs" "$(win "$W")" > "$O/$c.txt" 2>&1; rc=$?
  echo "$c: exit $rc"; [ $rc -ne 0 ] || { echo "$c: passed, which it must not"; bad=1; }
  case $c in never*) must $c 'planted: the new sw.js served without its skipWaiting, [1-9]'; must $c 'STOPPED NOT DECIDED' ;; esac
  case $c in
    never) must $c '^ok   while the new worker waits, every saved book opens offline | 15 of 15' ;;
    never-missing-book) must $c 'planted: Jarom taken out of [1-9]'; must $c '^FAIL while the new worker waits, every saved book opens offline | 14 of 15' ;;
    never-wrong-book) must $c 'planted: Jarom replaced by an empty page in [1-9]'; must $c '^FAIL while the new worker waits, every saved book opens offline | 14 of 15' ;;
    stale-page) must $c 'planted: the Enos page before the change put back in [1-9]'; must $c '^ok   offline after that'; must $c '^FAIL a page that changed without a new release is renewed in the store' ;;
  esac
done
for c in old-stays old-stays-missing-book; do
  PLANT=$c node "$here/browser/switch-fail.mjs" "$(win "$W")" > "$O/$c.txt" 2>&1; rc=$?; echo "$c: exit $rc"
  must $c 'planted: the old store made again with the old Jarom: .*,'; must $c 'F88: the old store stayed after the takeover: '
  if [ $c = old-stays ]; then [ $rc -eq 0 ] || { echo "$c: did not pass"; bad=1; }
    must $c '^ok   F88: while the old store stays, every saved book opens offline, each in a fresh document | 15 of 15'
    must $c '^ok   F88: the next visit with a connection removes the old store'; must $c '^all passed'
  else [ $rc -ne 0 ] || { echo "$c: passed, which it must not"; bad=1; }; must $c 'planted: Jarom opened in the page, then taken out of [1-9]'
    must $c '^FAIL F88: while the old store stays, every saved book opens offline, each in a fresh document | 14 of 15'; fi
done
for c in cut-today cut-today-twice cut-elsewhere cut-navigate; do
  PLANT=$c node "$here/browser/switch-fail.mjs" "$(win "$W")" > "$O/$c.txt" 2>&1; rc=$?; echo "$c: exit $rc"
  must $c 'planted: a command cut off by the page loading itself'
  if [ $c = cut-today ]; then [ $rc -eq 0 ] || { echo "$c: did not pass"; bad=1; }; must $c 'forgiven (F96): command Runtime.evaluate.*the page asked to reload: .* reload '; must $c '^all passed'
  else [ $rc -ne 0 ] || { echo "$c: passed, which it must not"; bad=1; }; must $c 'script errors: command Runtime.evaluate .*navigated or closed'; fi
done
[ $bad -eq 0 ] && echo "the judge's ten cases and all ten planted cases came out as they must (logs in $O)" || echo "FAILED (logs in $O)"
exit $bad
