# The site's tests, in one command: bash tests/run.sh [new] [old] [work folder]
#   new   the build under test: a commit, or "." for this working tree's committed and staged-or-not tracked files (default .)
#   old   the release readers have now, that the update starts from: a commit (default origin/main)
#   work  a folder this run may fill and empty (default: a new temporary folder)
# Needs: git, bash, Python 3, Node 20 or later, Chrome (set CHROME if it is not at the usual Windows place).
# Exit 0 only if every test passed; a test that could not run, or ran out of time, is a failure, never a pass.
# SHORT=1 bash tests/run.sh ...: the short run, for a release that changes only text, notes, lines or word swaps (rule 2 of
# atu-method reviews/2026-12-28-release-pace/README.md). It starts only if tests/short_gate.sh lets the release through
# (guard against SHORT_BASE, notes against old), and leaves out the tests named in SHORT_SKIPS.
set -uo pipefail
here=$(git rev-parse --show-toplevel); T="$here/tests"
new=${1:-.}; old=${2:-origin/main}; W=${3:-$(mktemp -d)}
mkdir -p "$W"; W=$(cd "$W" && pwd); O="$W/out"; rm -rf "$O"; mkdir "$O"
py=$(command -v py >/dev/null && echo "py -3" || echo python3)
win() { command -v cygpath >/dev/null && cygpath -w "$1" || echo "$1"; }
WW=$(win "$W")
if [ "$new" = "." ]; then
  # the tracked files as they are now, as a commit object that changes nothing (not a stash entry)
  snap=$(git -C "$here" stash create); newref=${snap:-HEAD}
else newref=$new; fi
SHORT_SKIPS="verse-address chapter-address moves-quick-front moves-quick-verse moves-quick-intro moves-late-front moves-late-verse moves-walks moves-mix"
# SHORT=1 exactly is the short run; unset or 0 is the full run; any other value stops here, so a typo never picks a run
# (CodAM: SHORT=0 picked the short run when any value did)
case "${SHORT:-}" in ""|0|1) ;; *) echo "SHORT is '$SHORT': give SHORT=1 for the short run, or leave it unset (or 0) for the full run"; exit 2;; esac
if [ "${SHORT:-}" = 1 ]; then
  # the guard, the rebuild comparison and the accepted content, in tests/short_gate.sh (F156: so a fault trial runs them alone)
  # the guard's base is the last release with a full run (SHORT_BASE); old stays the live release the update starts from.
  # After a short release they differ: name SHORT_BASE then (CodBM, 2026-12-29)
  base=${SHORT_BASE:-$old}; echo "SHORT RUN: the last release with a full run, $base; the live release, $old"
  bash "$T/short_gate.sh" "$base" "$newref" "$W" "$old" || exit 1
  echo "SHORT RUN: leaving out $SHORT_SKIPS"; fi
echo "work folder $W; new $new ($(git -C "$here" rev-parse --short "$newref")); old $old ($(git -C "$here" rev-parse --short "$old"))"

# the sites: as each commit publishes them
bash "$T/site_at.sh" "$old" "$W/site-old" || exit 1
# the last edition published before the 1830 front page (offline store bomreader-v584, books under books/): readers who
# saved books then and have not visited since are updated from it
bash "$T/site_at.sh" da5a41a "$W/site-v584" || exit 1
bash "$T/site_at.sh" "$newref" "$W/site-new" || exit 1
# F233: the two tests of an update from the live release need one. With the same reader in both sites (the same stamp,
# worker, front page and saved files, as in search-names-1) they are skipped and said so, never passed; anything in
# between fails them with its reason (tests/same_reader.py). switch-fail from site-v584 always runs.
SAME_SKIPS="switch-fail-from-last cut-page-cut"
$py -X utf8 "$(win "$T/same_reader.py")" "$(win "$W/site-old")" "$(win "$W/site-new")" > "$O/same-reader.txt" 2>&1; SAME=$?
echo "the reader in the two sites: $(tail -1 "$O/same-reader.txt")"
# the short run's own harness first, in seconds (F170)
if [ "${SHORT:-}" = 1 ]; then bash "$T/short_preflight.sh" "$W/site-new" || exit 1; fi
# the list of Stan's finished chapters in the build under test, for gear (the Cola page shows his lines nowhere)
git -C "$here" show "$newref:editions/layers.json" > "$W/layers.json" || exit 1
# a copy with one page changed, for the test that a changed page is fetched again
rm -rf "$W/site-dbg"; cp -R "$W/site-new" "$W/site-dbg"
sed -i '0,/<title>[^<]*<\/title>/s//<title>changed<\/title>/' "$W/site-dbg/analysis/enos.html"
grep -q '<title>changed' "$W/site-dbg/analysis/enos.html" || { echo "could not make site-dbg"; exit 1; }
# a true next release of the new build, for page-choice
bash "$T/next_release.sh" "$newref" "$W/next.html" || exit 1

# the new site served for the page tests
port=${PORT:-8767}
$py -m http.server "$port" --bind 127.0.0.1 --directory "$(win "$W/site-new")" > /dev/null 2>&1 & server=$!
trap 'kill $server 2>/dev/null' EXIT
for i in $(seq 100); do curl -s -o /dev/null "http://127.0.0.1:$port/" && break; sleep .1; done
U="http://127.0.0.1:$port/"

failed=()
# a test passes only with exit 0 AND its own line saying so: twice on 2026-12-27 a moves group ended with exit 0 and an
# empty log, which is no pass (ClAM; F129)
PASSED='^(all passed|all as expected|PASS )|^[0-9]+ px: 0/[0-9]+ wrong, extra failures 0$'
run() { local name=$1; shift; local t=$SECONDS
  if [ "${SHORT:-}" = 1 ] && [[ " $SHORT_SKIPS " == *" $name "* ]]; then echo "$name: left out (short run)"; return; fi
  if [[ " ${SAME_SKIPS:-} " == *" $name "* ]] && [ "${SAME:-10}" != 10 ]; then cp "$O/same-reader.txt" "$O/$name.txt"
    if [ "$SAME" = 0 ]; then echo "$name: skipped ($(tail -1 "$O/same-reader.txt"))"; touch "$O/SKIPPED-$name"; return; fi
    echo "STOPPED the reader check (tests/same_reader.py) failed, exit $SAME" >> "$O/$name.txt"
    echo "$name: exit 2 ($(tail -1 "$O/same-reader.txt"))"; touch "$O/FAILED-$name"; return; fi
  timeout "${LIMIT:-600}" "$@" > "$O/$name.txt" 2>&1; local rc=$?
  if [ $rc -eq 0 ] && ! grep -qE "$PASSED" "$O/$name.txt"; then rc=3; echo "STOPPED exit 0 but no line saying it passed" >> "$O/$name.txt"; fi
  echo "$name: exit $rc ($((SECONDS-t)) s)"; [ $rc -eq 0 ] || touch "$O/FAILED-$name"; }
B="$T/browser"
# three lanes, as many browsers as a laptop takes without the timing tests suffering
( run switch node "$B/switch.mjs" "$WW"; run vm node "$B/vm.mjs" "$WW" "$U" ) & l1=$!
( run switch-fail node "$B/switch-fail.mjs" "$WW"; run switch-fail-from-last node "$B/switch-fail.mjs" "$WW" site-old; run gear node "$B/gear.mjs" "$WW" "$U"; run rapid node "$B/rapid.mjs" "$WW" "$U" ) & l2=$!
( run joins node "$B/joins.mjs" "$WW" "$U"; run cmp node "$B/cmp.mjs" "$WW" "$U"; run keys node "$B/keys.mjs" "$WW" "$U" ) & l3=$!
wait $l1 $l2 $l3    # the lanes only: the server runs on until the end
# then one at a time: the tests that measure scrolling or the worker's timing
run page-choice node "$B/page-choice.mjs" "$WW"
run jump-settle node "$B/jump-settle.mjs" "$WW"
# 900 s: it took 590-596 s whole in the last full runs, and was cut off at 600 once (2026-12-28); a lost command still
# stops it within 30 s (F129)
LIMIT=900 run verse-address node "$B/verse-address.mjs" "$WW"
# the short run keeps part of verse-address at both widths (CodBM's list, 2026-12-28): F48, F49, Next-scroll-back-Back,
# Back before a slow book, F61 3b (CodWiki: a longer or shorter Isaiah introduction changes what it tests) and F138.
# ONLY can pick no case and still pass, so every result in tests/short_verse_address.txt must be in its log, by width and
# name, as often as listed, and nothing else
if [ "${SHORT:-}" = 1 ]; then run verse-address-subset env ONLY="F48 |F49 |Next, a scroll back, Back|Back before a slow book arrives|F61 3b|F138" node "$B/verse-address.mjs" "$WW"
  run verse-address-subset-names $py -X utf8 "$(win "$T/expect_results.py")" "$(win "$O/verse-address-subset.txt")" "$(win "$T/short_verse_address.txt")"; fi
run chapter-head node "$B/chapter-head.mjs" "$WW" "$U"
run view-place node "$B/view-place.mjs" "$WW" "$U"
run reading-line node "$B/reading-line.mjs" "$WW" "$U"
run f109-keys node "$B/f109-keys.mjs" "$WW" "$U"
run isa-copy node "$B/isa-copy.mjs" "$WW" "$U"
run font-late node "$B/font-late.mjs" "$WW" "$U"
run near node "$B/near.mjs" "$WW" "$U"
run first-book node "$B/first-book.mjs" "$(win "$W/site-new")"
run old-book node "$B/old-book.mjs" "$WW" "$U"
run cut-page-cut node "$B/cut-page.mjs" "$WW" site-old site-new cut
run cut-page-whole node "$B/cut-page.mjs" "$WW" site-old site-new whole
if [ "${SAME:-10}" = 0 ]; then echo "cut-page-whole: offline reading only (the reader is the same in both sites, so it shows no update)"; fi
run reader-output node "$T/reader_output.mjs" "$(win "$W/site-new")"
# the search on printed words (F215): hyphenated words, possessives, quoted words, in the reader and on the Analysis
# concordance, both halves since F210 round one passed them (CodAM, 2026-12-31; ClAM: the test was in no step)
run printed-words node "$T/printed-words.mjs" "$(win "$W/site-new")" both
run runner-lanes bash "$T/runner_lanes.sh"
run release-check $py -X utf8 "$(win "$T/release_check_refuses.py")" "$(win "$W/site-new")" "$WW"
if [ -f "$T/fast_search.py" ]; then run fast-search $py -X utf8 "$(win "$T/fast_search.py")" "$(win "$W/site-new")"; fi
run stan-chapters $py -X utf8 "$(win "$T/stan_chapters_test.py")"
if [ -f "$T/predicted_lines_test.py" ]; then run predicted-lines $py -X utf8 "$(win "$T/predicted_lines_test.py")"; fi
# the reader's Lines against the table that applies in each chapter (Stan's, predicted, Cola), from the build's own files
{ rm -rf "$W/src" && mkdir -p "$W/src" && git -C "$here" archive -o "$W/src.tar" "$newref" 0-data/1830/text 0-data/1830/parse 0-data/1830/layers editions/layers.json && tar -x -f "$W/src.tar" -C "$W/src"; } || exit 1
if [ -f "$T/reader_lines.py" ]; then run reader-lines $py -X utf8 "$(win "$T/reader_lines.py")" "$(win "$W/site-new")" "$(win "$W/src")"; fi
# the Analysis concordance (F175): pinned to this commit's text and parse, the public build only, kept out of the reader
run search-page $py -X utf8 "$(win "$T/search_page.py")" "$(win "$W/site-new")" "$(win "$W/src")"
run search-page-store node "$B/search-page.mjs" "$WW" "$U"
run forward node "$B/forward.mjs" "$(win "$W/site-new")" "$U"
run isaiah-links $py -X utf8 "$(win "$T/isaiah_links_test.py")"
# the capitals editions/sentence_caps.py keeps by name (KEEP, F243: "Rabbanah" twice in Alma 18:13), on every page
run kept-capitals $py -X utf8 "$(win "$T/kept_capitals.py")" "$(win "$W/site-new")"
if [ -f "$T/chapter_address.py" ]; then run chapter-address $py -X utf8 "$(win "$T/chapter_address.py")" "$(win "$W/site-new")"; fi
# the short run checks the chapters whose text changed and the chapter on each side, at both widths (CodBM). When none
# changed and the two sites' text/ is the same byte for byte, a fixed set named here runs instead, said so in the log;
# a selection that fails, or nothing selected while text/ differs, fails the step (F213: UD69 changed no reader text)
FIXED_CHAPTERS="1nephi-1,1nephi-2,enos-1,jarom-1,omni-1,words-of-mormon-1,mosiah-17,mosiah-18,mosiah-19,alma-29,alma-30,alma-31,4nephi-1,moroni-9,moroni-10"
if [ "${SHORT:-}" = 1 ]; then chs=$($py -X utf8 "$(win "$T/changed_chapters.py")" "$(win "$W/site-old")" "$(win "$W/site-new")"); sel=$?
  if [ $sel -ne 0 ]; then run chapter-address-subset sh -c "echo 'the chapter selection failed (exit $sel)'; exit 2"
  elif [ -z "$chs" ] && ! diff -rq "$W/site-old/text" "$W/site-new/text" > /dev/null; then
    run chapter-address-subset sh -c "echo 'nothing selected, but text/ differs between the two sites'; exit 2"
  elif [ -z "$chs" ]; then run chapter-address-subset sh -c 'echo "no reader chapter changed: text/ is the same in both sites, so the fixed set"; exec "$@"' _ \
    $py -X utf8 "$(win "$T/chapter_address.py")" "$(win "$W/site-new")" --chapters "$FIXED_CHAPTERS"
  else run chapter-address-subset $py -X utf8 "$(win "$T/chapter_address.py")" "$(win "$W/site-new")" --chapters "$chs"; fi; fi
# every short sequence of moves (F74, F75, F76) and ClAM's mixed walks (F83, F84): seven groups, each its own six browsers, so each stays within its time
for g in quick-front quick-verse quick-intro late-front late-verse walks mix; do run moves-$g node "$B/moves.mjs" "$WW" site-new $g; done

echo "--- lines with a failure"
grep -H "^FAIL\|STOPPED\|FAILED" "$O"/*.txt | cut -c1-300
# allowed, but shown, so that a worker that always leaves the old store until the next visit is seen (F88, ClAM)
echo "--- the old store stayed after the takeover (F88, allowed)"
grep -H "F88: the old store stayed" "$O"/*.txt | cut -c1-300 || echo "none"
for f in "$O"/FAILED-*; do [ -e "$f" ] && failed+=("${f##*/FAILED-}"); done
if [ ${#failed[@]} -gt 0 ]; then echo "FAILED: ${failed[*]} (logs in $O)"; exit 1; fi
skipped=(); for f in "$O"/SKIPPED-*; do [ -e "$f" ] && skipped+=("${f##*/SKIPPED-}"); done
if [ ${#skipped[@]} -gt 0 ]; then echo "all passed, and skipped, not passed: ${skipped[*]} (the reader is the same in both sites; $O/same-reader.txt)"; exit 0; fi
echo "all passed (logs in $O)"
