# F20: each of the ten tests (and joins) run on a build as built, where it must pass, and with its planted fault, where it
# must fail or stop. bash run_plants.sh <repo> <new commit> <old commit> <work folder> [cases...]
#   old  the release before new, that the update tests start from: it must be another release (its own stamp)
# Exit 0 only if every run came out as it must and every fault was planted; a planted run must exit nonzero (not 124 or 127)
# and say FAIL or STOPPED. Logs: <work>/out-f20/<case>-{plain,planted}.txt
set -uo pipefail
R=$(cd "$1" && pwd); C=$2; P=$3; W=$4; shift 4
here=$(cd "$(dirname "$0")" && pwd); T="$R/tests"; B="$T/browser"
cases=${*:-switch page-choice cut-page jump-settle keys rapid vm gear cmp joins switch-fail}
mkdir -p "$W"; W=$(cd "$W" && pwd); O="$W/out-f20"; mkdir -p "$O"
win() { command -v cygpath >/dev/null && cygpath -w "$1" || echo "$1"; }
WW=$(win "$W")
# the work folder as tests/run.sh makes it
[ -d "$W/site-old" ] || bash "$T/site_at.sh" "$P" "$W/site-old" || exit 1
[ -d "$W/site-v584" ] || bash "$T/site_at.sh" b53f7d1 "$W/site-v584" || exit 1
[ -d "$W/site-clean" ] || bash "$T/site_at.sh" "$C" "$W/site-clean" || exit 1
[ -f "$W/next.html" ] || bash "$T/next_release.sh" "$C" "$W/next.html" || exit 1
git -C "$R" show "$C:editions/layers.json" > "$W/layers.json" || exit 1
# the update tests need two releases: with one stamp in both, no new front page ever arrives and cut-page fails as built
stamp() { grep -o "var THIS_RELEASE = '[0-9a-f]*'" "$1/index.html" | head -1; }
so=$(stamp "$W/site-old"); sn=$(stamp "$W/site-clean")
if [ -z "$so" ] || [ -z "$sn" ] || [ "$so" = "$sn" ]; then
  echo "STOPPED: old and new must be two releases; site-old has [$so], the build under test [$sn]"; exit 2; fi
echo "new $C ($sn), old $P ($so)"
fresh() { rm -rf "$W/site-new" "$W/site-dbg"; cp -R "$W/site-clean" "$W/site-new"; cp -R "$W/site-clean" "$W/site-dbg"
  sed -i '0,/<title>[^<]*<\/title>/s//<title>changed<\/title>/' "$W/site-dbg/1830/enos.html"; }
port=${PORT:-8791}; U="http://127.0.0.1:$port/"
py -3 -m http.server "$port" --bind 127.0.0.1 --directory "$(win "$W/site-new")" > /dev/null 2>&1 & server=$!
trap 'kill $server 2>/dev/null' EXIT
one() { case $1 in
  switch) node "$B/switch.mjs" "$WW" ;;
  page-choice) node "$B/page-choice.mjs" "$WW" ;;
  cut-page) node "$B/cut-page.mjs" "$WW" site-old site-new cut ;;
  jump-settle) node "$B/jump-settle.mjs" "$WW" ;;
  *) node "$B/$1.mjs" "$WW" "$U" ;; esac; }
wrong=()
for c in $cases; do
  for how in plain planted; do
    fresh
    if [ "$c" = switch-fail ]; then
      # plain is the test itself; planted is its own four cases (F95), whose script exits 0 only if each stopped or failed
      if [ $how = plain ]; then timeout 900 node "$B/switch-fail.mjs" "$WW" > "$O/$c-$how.txt" 2>&1; rc=$?
      else timeout 1800 bash "$T/switch_fail_planted.sh" "$W" > "$O/$c-$how.txt" 2>&1; rc=$?; fi
      want=0
    else
      if [ $how = planted ] && ! py -3 -X utf8 "$(win "$here/plant.py")" "$(win "$W/site-new")" "$c" > "$O/$c-plant.txt" 2>&1; then
        echo "$c planted: the fault could not be planted"; cat "$O/$c-plant.txt"; wrong+=("$c-planted(not planted)"); continue; fi
      for i in $(seq 50); do curl -s -o /dev/null "$U" && break; sleep .1; done
      timeout 900 bash -c "$(declare -f one); B='$B' WW='$WW' U='$U' one $c" > "$O/$c-$how.txt" 2>&1; rc=$?
      [ $how = plain ] && want=0 || want=fail
    fi
    # a planted run counts as caught only with the test's own word for it (a FAIL or STOPPED line), never a bare exit
    # code: a timeout (124) or a command not found (127) is not the test catching the fault (CodBM)
    said=no; grep -qE '^(FAIL|STOPPED)' "$O/$c-$how.txt" && said=yes
    if { [ $want = 0 ] && [ $rc -eq 0 ]; } || { [ $want = fail ] && [ $rc -ne 0 ] && [ $rc -ne 124 ] && [ $rc -ne 127 ] && [ $said = yes ]; }; then v="as it must"; else v="UNEXPECTED"; wrong+=("$c-$how"); fi
    echo "$c $how: exit $rc, $(grep -c '^FAIL' "$O/$c-$how.txt") FAIL lines, $v"
  done
done
fresh
if [ ${#wrong[@]} -gt 0 ]; then echo "NOT AS THEY MUST: ${wrong[*]}"; exit 1; fi
echo "every run came out as it must"
