# The site's tests

One command runs them all on a build, starting from the release readers have now:

    bash tests/run.sh <new commit> <old commit> [work folder]

It needs git, bash, Python 3, Node 20 or later and Chrome (set `CHROME` if Chrome is not at the usual Windows place).
Each site is taken from git as that commit publishes it (`site_at.sh`), so the test sees the same files as the site.
Exit 0 only if every test passed. A test that could not run, or ran out of time, is a failure, never a pass. Logs go to
`<work>/out/`. Each browser test keeps its Chrome profile in the system temp folder, not in `<work>`: on Windows, a
profile under a long work path pushes the offline store past the 260-character path limit, and the worker never takes
control (2026-12-23: the same test passed under `tw-e5` and failed under `tw-tbxxxxxx`).

Why each one stays: it guards something a reader would lose or see wrong, and a fault of that kind has happened or been
found. "Fails on" names an earlier build on which the test has been run and shown to fail. A test with no such build yet
says so.

| Test | What it guards | Fails on |
|---|---|---|
| `browser/switch.mjs` | the update from the last edition before 1830 (store bomreader-v584, books under `books/`): every saved book kept and readable offline, every verse address still opens (w405) | not yet shown on an earlier build |
| `browser/switch-fail.mjs` | the same update with faults forced (a book cut short, a wrong book, a busy server, the connection lost): no saved book lost or mixed, and while the new worker waits every saved book opens offline, from the stores and not the browser's own cache; run a second time from the last release (`site-old`). Its watch for the takeover sends the old worker nothing while a new one waits, since each message put the takeover off again (F90, F95); a command cut off is named with its step and the page loads beside it (F96) | not yet shown on an earlier build; `switch_fail_planted.sh` shows it stops or fails on four planted cases |
| `browser/page-choice.mjs` | which front page the offline worker shows once one is saved: a true next release is shown; a broken, mixed or earlier page is refused (w405 point 23) | not yet shown on an earlier build |
| `browser/cut-page.mjs` | a new front page that arrives cut short, or whole: offline, the page and its books still open, never mixed | not yet shown; it passes on revision 4 |
| `browser/jump-settle.mjs` | a verse jump ends at its verse even when its scroll is stopped on the way; a key pressed during the jump is not undone | not yet shown on an earlier build |
| `browser/verse-address.mjs` | after a jump to a chapter's first verse, the address keeps that chapter through a 1 px scroll either way and each view (F48); Back and Forward after a typed address, a verse-menu jump, a search result and a chapter link (F49); after the review of 942c8d3: Home, a search result, Back; the front page reloaded keeps its place; Next, a scroll back, Back; Back before a slow book arrives; a second move just after a typed address (F52); after the review of 6e94013, with a book's text sent late: Next, the right arrow and a swipe while the book arrives, a second typed address, Back twice (F66); after the review of e507f2f: the front page, a book, Home, Back, another verse, and Intro, Read Enos, Intro, Back, Read Ether (F75); a late book, Home, About, Back to reading (F75); the right arrow and a swipe on the front page (F76); after the review of 39d7968: a "?" in the address, a book, Home, Back, another verse; two chapters of a book still arriving, the later download first; a held arrow key, then another verse (F79) | 9d1ddb9 (see `evidence/F48-verse1-address/`, `evidence/F49-back-after-jump/`); 942c8d3: 20 checks (`evidence/review-942c8d3/`); 6e94013: 16 checks (`evidence/review-6e94013/`); e507f2f: 12 checks; the live site dab2973025: 4, F76 and an extra entry (`evidence/review-e507f2f/`); 67ea8e8: 8 checks; the live site b5cc9f6284: 2, the two chapters (`evidence/review-39d7968/`) |
| `browser/chapter-head.mjs` | a chapter opens with its head below the fixed bars (a chapter address on a fresh page, showChapter, both arrows; in an Isaiah chapter "Help with Isaiah", or the introduction with the help on), a verse address with its number below them, and the top bar names the chapter through a 1 px scroll either way (F48); at 320, 390 and 1280 px and the large text size (F110) | on 3097c6f: 32 of 38 fail (every landing put the chapter 40 px under the second bar row) |
| `browser/old-book.mjs` | a book saved by the release readers have now, shown by the new page (w405): each old book that carries Isaiah help goes in by the loader's steps without an error, with every verse, no help of the old kind and nothing about AI, and the new book's notes stay | 7d994c1 throws on f50b7b7's 2 Nephi (CodBM) |
| `browser/moves.mjs` | every sequence of four moves (three at 420 px) among opening a verse, Home, About, Back to reading, a book's Intro, its Back button, Read BOOK, Back, Forward and reload, from the front page, a verse and `#introductions`; the same after a book asked for 2.5 s late, with waiting as a move; random walks with books up to 7 s late; and ClAM's mixed walks (group `mix`, from atu-method `reviews/2026-12-23-site-d996556/mix.mjs`): 24 seeds at two widths, 16 moves each from six starting addresses, some with a "?" part, with verse jumps, held arrow keys, a query, Back twice, Forward then Back, books on time, late or with their body sent late (F83, F84). After each settled move: one view, its address and top bar, the entry held, one entry per move, Back and Forward to the place left (F74, F75, F76). Seven groups, each within the time; `ONLY=` picks sequences, `ONLYSEEDS=` mixed walks | the live site dab2973025: 2,030 of 12,083 checks (`evidence/review-e507f2f/`); `mix`: live d5c5cfe, 44 failures in 48 walks (ClAM) |
| `chapter_address.py` (CodBM) | every chapter at 764 and 420 px: the address, the top bar and the chapter on screen agree, through reload, hash changes, Back and Forward | f70085e: 547/1195 wrong at 764 px, 539/1195 at 420 px |
| `stan_chapters_test.py` | `editions/stan_chapters.py` on a copy of what it touches: Stan's whole table passes and its new chapter is named, also on a second run (the list as committed); a chapter cut short stops with the reason; a wrong SHA-256 stops; a stop changes nothing | 77b28d3: 4 checks (fault() called without words.tsv); the list read from the working file: the second run (`evidence/stan-chapters/`) |
| `fast_search.py` (CodBM) | search results typed in quickly are not replaced by recent searches (F18) | 5252837 |
| `browser/joins.mjs` | every drawn line of every view, Modern on and off: no line split, glued or left alone where its rule does not allow it | prints counts to compare with the old site |
| `browser/cmp.mjs` | each Compare column equals that version's own page | not yet shown on an earlier build |
| `browser/gear.mjs` | the settings on the reader and the Analysis pages: the same choices and defaults | not yet shown on an earlier build |
| `browser/keys.mjs` | the reader by keyboard alone: Tab reaches every control, a panel keeps the focus, Escape goes back | not yet shown on an earlier build |
| `browser/rapid.mjs` | quick moves between verses, chapters and books keep the verse; a book from the earlier saved copy is labelled | not yet shown on an earlier build |
| `browser/vm.mjs` | the Analysis pages' verse menu and panels: nothing covers the text, no sideways scrolling, the keyboard path | not yet shown on an earlier build |
| `release_check_refuses.py` | `editions/reader_release.py` passes the reader as built and refuses each of seven broken copies, for the right reason | the checker of 6ad12a7: three refused for the wrong reason, one passed |
| `live_matches.py` | after a push: every published file is the built one (by sha256) | shows 173 of 232 differ when the live site is compared with a32b210 |

Helpers: `site_at.sh` (the site as a commit publishes it), `switch_fail_planted.sh` (run whenever `browser/switch-fail.mjs` changes: a new worker that never takes over, and a saved book missing or wrong while it waits, and a changed page not renewed in the store, must each stop or fail that test), `next_release.sh` (a true next release of a build, for
page-choice).

`evidence/` keeps the record each finding in the shared register cites: the runs, scripts and logs that showed the fault
and its fix (F42 speed with the page-choice stall, F48, F49, the reviews of 942c8d3, 6e94013 and e507f2f, the take-back trial F8, the planted cases of F95). Local paths in the logs are written `<work>`.
