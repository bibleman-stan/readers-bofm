# F20: each of the ten tests (and joins) run on a build with its planted fault, and on the same build unplanted.
# bash run_plants.sh <repo> <commit> <work folder> [cases...]   Logs: <work>/out-f20/<case>-{plain,planted}.txt
set -uo pipefail
R=$(cd "$1" && pwd); C=$2; W=$3; shift 3
here=$(cd "$(dirname "$0")" && pwd); T="$R/tests"; B="$T/browser"
cases=${*:-switch page-choice cut-page jump-settle keys rapid vm gear cmp joins switch-fail}
mkdir -p "$W"; W=$(cd "$W" && pwd); O="$W/out-f20"; mkdir -p "$O"
win() { command -v cygpath >/dev/null && cygpath -w "$1" || echo "$1"; }
WW=$(win "$W")
# the work folder as tests/run.sh makes it, the build under test as both old and new (the release readers have now)
[ -d "$W/site-old" ] || bash "$T/site_at.sh" "$C" "$W/site-old" || exit 1
[ -d "$W/site-v584" ] || bash "$T/site_at.sh" b53f7d1 "$W/site-v584" || exit 1
[ -d "$W/site-clean" ] || bash "$T/site_at.sh" "$C" "$W/site-clean" || exit 1
[ -f "$W/next.html" ] || bash "$T/next_release.sh" "$C" "$W/next.html" || exit 1
git -C "$R" show "$C:editions/layers.json" > "$W/layers.json" || exit 1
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
for c in $cases; do
  for how in plain planted; do
    fresh
    if [ "$c" = switch-fail ]; then
      # its own four planted cases (F95); plain is the test itself
      if [ $how = plain ]; then timeout 900 node "$B/switch-fail.mjs" "$WW" > "$O/$c-$how.txt" 2>&1; rc=$?
      else timeout 1800 bash "$T/switch_fail_planted.sh" "$W" > "$O/$c-$how.txt" 2>&1; rc=$?; fi
    else
      [ $how = planted ] && { py -3 -X utf8 "$(win "$here/plant.py")" "$(win "$W/site-new")" "$c" > "$O/$c-plant.txt" 2>&1 || { echo "$c: plant failed"; cat "$O/$c-plant.txt"; continue; }; }
      for i in $(seq 50); do curl -s -o /dev/null "$U" && break; sleep .1; done
      timeout 900 bash -c "$(declare -f one); B='$B' WW='$WW' U='$U' one $c" > "$O/$c-$how.txt" 2>&1; rc=$?
    fi
    echo "$c $how: exit $rc, $(grep -c '^FAIL' "$O/$c-$how.txt") FAIL lines"
  done
done
fresh
