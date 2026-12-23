# five runs of Stan's path for each case; prints raw lines, then median and worst of "verse on screen" and the longest freeze
S=<work>; cd $S
for site in live fix; do src=$([ $site = live ] && echo https://bomreader.com/ || cygpath -w tw/site-C)
 for wc in "764 1" "420 4"; do for warm in "" warm; do
  for i in 1 2 3 4 5; do node perf-path.mjs "$src" $wc $warm 2>&1 | grep "click to settled\|STOPPED" | sed "s/^/$site /"; done
 done; done; done
