# F84: a book asked for by scrolling, arriving late, shown above the book chosen meanwhile

Seen first in ClAM's mixed walk, seed 5 (atu-method `reviews/2026-12-23-site-d996556/mix.mjs`): after "read Ether" and a
held Right, the address and top bar said Alma 63 over the text of Ether 1:1.

Cause, found by reading the code: at the top of Helaman, `_tryExtendBackward` asks for Alma; when its text comes after the
reader has moved to another book, `loadBook` still put it on screen ("prepend-visible"), above the new book, and the
chapter tracker then took Alma 63 for the place. The fix (567a7d1): `loadBook` knows the move it was asked for in
(`seq`, `window._moveSeq`); a book that comes after a newer move stays hidden, and its callback gets nothing.

| file | what |
|---|---|
| `f84-case-old.txt`, `-live2.txt`, `-fix84.txt` | `ONLY=F84 node tests/browser/verse-address.mjs`: Alma's text 3 s late, asked for by a 1 px scroll at Helaman 1, then Ether 3:4 chosen. d996556 and live 1d343e2 fail at both widths (Alma shown above Ether); the fix (c54fd27) passes |
| `seed5x20-fix.txt`, `seed5x20-live.txt` | `ONLYSEEDS=5 node mix.mjs`, 20 runs each, 2026-12-24: the fix 0 failures in 20; live 1d343e2 failures in all 20 |
| `seed5x20-live-failures.txt` | live's failures in those runs, counted by kind; most are "the reader does not hold the entry it is on" (F83's kind) |

Sites built with `tests/site_at.sh`. The walks are now the suite's `moves-mix` group.

The whole suite on the fix branch with this fix and live merged in (532a2df) passed, all 25 tests: `../suite-532a2df/`.
