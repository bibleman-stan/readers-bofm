# Review of 6e94013: two faults with a book's text arriving late (ClWiki, 2026-12-23, F66)

ClWiki's reviewer found two things 6e94013 did wrong that 9d1ddb9 did right, each 3 of 3 times:

A. Next pressed while a book's text was still arriving left a blank page (#ether-2 after a jump to Ether 8:13; #alma-2
   when #alma-32-5 had just been opened). Cause: Next counted as a new move, so the arriving book was not shown.
   Now Next, Previous, the arrow keys and the swipes do nothing while the book asked for is still arriving
   (window._arriving); the verse asked for opens.
B. A second typed address could be lost: #alma-40-5 typed with Alma's text 1 s late, #ether-12-27 typed 1.05 to 1.3 s
   later, and the page ended at Alma 40:5 with Ether gone from the history. Cause: Alma's jump, finishing, wrote its
   address over the new entry before that entry's hashchange ran (Alma's first layout held it up).

The fix is one rule for the address, as ClWiki suggested: the reader writes only into the history entry it holds.
Each entry of the reader's has its own id; the reader holds one, the entry it made or the one a move of the reader's
went to, from the moment that move's handler runs. An entry not yet reached by its handler is left alone. The same
rule mends Back pressed twice while a book arrives, which the reviewer's probes showed for 6e94013 in some runs and
for 9d1ddb9 in all of them. A jump's entry also names its verse from the start, and Home or About, pressed while a
book arrives, keeps the front page.

`tests/browser/verse-address.mjs` has the cases under "late text": Next, the right arrow key and a swipe, warm and
cold; the second typed address; Back twice. On 6e94013, 16 checks fail (`verse-address-late-text-on-6e94013.txt`).
On the fix, e507f2f, all 132 pass (`verse-address-on-e507f2f.txt`), and the whole suite passed, 17 of 17, from
e920f57 as the release readers have now (`suite-e507f2f.log`, 2026-12-23, 1145 s).
