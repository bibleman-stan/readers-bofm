# F42: Stan's lag, front page -> Alma 32:1 -> verse button (ClBM's measurements, written before reading CodAM's or CodBM's)

Method: `perf-path.mjs <site or url> <width> <cpu slowdown> [warm]` clicks the front page's grid (Alma, chapter 32, verse 1)
with real mouse events in headless Chrome, and measures from the verse click: when Alma's book enters the page, when 32:1
is first on screen, the longest gap between frames (the freeze), long tasks, a CPU profile and a trace by kind of work.
"warm" reads Alma once first, so the browser and the worker hold it.

## What the time is
On the live reader 89c326a1d7, 764 px: Alma's text is in the page 0.2-0.35 s after the click, but 32:1 reaches the screen
at about 1.9 s. The gap is a smooth scroll: both scrollToVerse functions (reader.html, verse menu and hash; search)
scroll with behavior 'smooth' from the top of Alma through 31 chapters. Then one freeze of about 0.3 s (4x slower CPU:
about 1.7 s) when the browser first lays out Alma: 2.86 MB, each verse written twice (paragraph and lines).

## What did not help (measured, three runs each, 764 px)
- A: skipping elementFromPoint in the earlier-copy label check when no earlier copy is shown: blocked time unchanged
  (190-400 ms either way). The forced layout there only moves to the next thing that asks for a position.
- B: the turn-the-phone position keeper once a frame and by halving: unchanged at this path.
(The 825 ms of "HitTest" in the trace is the browser's own hover tests during the scroll.)

## The fix (C), branch speed-f42 commit 9d1ddb9, reader 0d81ceba3e
A move longer than one screen is made at once; shorter moves still glide. Five runs per case (perf-table.log):

| build | width, CPU | cache | verse on screen: median / worst | longest freeze: median / worst |
|---|---|---|---|---|
| live 89c326a1d7 | 764 px, normal | cold | 1951 / 2172 ms | 304 / 310 ms |
| fix 0d81ceba3e | 764 px, normal | cold | 396 / 439 ms | 313 / 354 ms |
| live 89c326a1d7 | 764 px, normal | warm | 1770 / 1786 ms | 326 / 328 ms |
| fix 0d81ceba3e | 764 px, normal | warm | 370 / 1223 ms | 301 / 303 ms |
| live 89c326a1d7 | 420 px, 4x slower | cold | 3563 / 4120 ms | 1517 / 1824 ms |
| fix 0d81ceba3e | 420 px, 4x slower | cold | 2056 / 2126 ms | 1690 / 1782 ms |
| live 89c326a1d7 | 420 px, 4x slower | warm | 3847 / 3896 ms | 1854 / 2021 ms |
| fix 0d81ceba3e | 420 px, 4x slower | warm | 1889 / 2093 ms | 1619 / 1796 ms |

(Live is fetched from bomreader.com; the fix is served locally, so its cold book arrives sooner. The 1223 ms worst
warm run of the fix is one outlier of five.)

## Still open: the freeze when a long book is first laid out
- D, measured only: `.chapter-content{content-visibility:auto;contain-intrinsic-size:auto 2500px}` cuts the freeze to about
  0.1 s at 764 px and about 0.5 s on the 4x slower phone (verse on screen 0.22 s and 0.7-0.9 s). Not proposed as is:
  Safari keeps no scroll anchor, so a reader scrolling up after a jump would see the text move as chapters are first laid
  out, and every position the reader measures (chapter address, verse jumps, the kept reading place) rests on estimates.
- Writing each verse once (paragraph or lines, the other made when the view changes) would halve the page. That is a
  redesign of the view switch and of the book files: full review and the upgrade test.

## The page-choice hang in the first suite run (2026-12-22): a fault in the test, not in the reader
The build under review: commit 9d1ddb9, stamp 0d81ceba3e, 233 files, listing sha256
cc48d8e0714098a99fd291d29fc44a034a7e2659d6c7b3dd60252844c90c7fbd (`listing-9d1ddb9.txt`, lines `<sha256>  <path>`
sorted in C order; the sum of that file is the listing sha256).

- First suite run (`page-choice-stall/suite-run-1.log`): page-choice hung for 600 s at its third case, after two passes
  (`suite-run-1-page-choice.txt`), and was stopped by the time limit; every other test passed. The request to the
  reviewers was put on hold.
- The test then gave each DevTools reply a 30 s limit naming its step. Alone, it passed 11 of 12 runs; run 11 stopped
  at "no reply in 30 s to Page.navigate" (`first-loop-12-runs.log`).
- `pc-diag.mjs` logs the test server's requests and Chrome's Page and Network events. Without a wait between the two
  navigations, 3 of 30 runs stalled; those raw logs were deleted by mistake before they were kept (their tails are quoted
  in the ClBM session of 2026-12-22). The no-wait run was then repeated with `pc-diag-no-wait.mjs`: 9 of 30 stalled
  (`without-wait/`, `summary.txt`), each with the same signature. In each, the navigation to the front page
  got `Page.frameStartedLoading` and then nothing: no `Network.requestWillBeSent` and no request at the server. So
  the stall came before any fetch the offline worker could have answered. In the good runs, about:blank had finished
  loading before the second navigation began.
- The cause is in the test: it navigated to about:blank and, without waiting, to the front page. The test now waits for
  about:blank to finish (`tests/browser/page-choice.mjs`, `go()`, in the tests suite, not in the build). With the
  wait, 30 of 30 passed (`with-wait/`).
- Second full suite run on 9d1ddb9 with 5252837 as the last release (`suite-run-2.log`): every test passed, including
  CodBM's `tests/chapter_address.py` (8785623) at 0/1195 wrong at 764 px and at 420 px.
- The worker's front-page path is bounded in any case: the first answer within 5 s when a page is saved
  (`FIRST`), 20 s of silence at most (`STALL`), 300 s in all (`WHOLE`); sw.js differs from 5252837 only in its stamps.

## Published 2026-12-23 00:31Z (main 9d1ddb9, Publish run 51209027191 succeeded)
- live_matches.py: 232 files compared with https://bomreader.com/, 0 differ (.nojekyll not served); the live page's
  stamp is 0d81ceba3e.
- Stan's path on the live site, 764 px, a fresh browser (the book downloaded), 3 runs: Alma's text in the page at
  0.40-0.66 s, verse 32:1 on screen at 0.79-1.10 s (was about 1.9 s), longest freeze 384-425 ms. What remains is
  the download of Alma (2.86 MB) and the freeze when it is first laid out: the joint audit with CodBM.
