# Review of 942c8d3: five things worse than 9d1ddb9, and the upward case (ClWiki, 2026-12-23)

ClWiki's reviewer compared 942c8d3 with the published 9d1ddb9 and found, worse than 9d1ddb9:

1. Home, a search result, Back: Back landed on Alma 1:1, never visited, and the front page's entry was written over.
   Cause: navigateToVerse hides the front page before switchBook, so markPlace no longer saw it; with no address of
   ours, markPlace now does nothing.
2. The front page reloaded lost its place (scrolled 300 px, then 0). Cause: manual scroll restoration everywhere; it is
   now manual only while reading (placeMode).
3. Alma 32, Next, a scroll back into 32, Back: nothing moved, both entries read #alma-32. Next, Previous and the swipes
   now mark the place left (readerMove), so Back returns to it; and handleHash no longer skips a hashchange because it
   names the address set last, only the hashchange of each address it set itself (ownHashes).
4. Back before a slow book arrived: the book still took the page and wrote over the entry Back went to. Each move is
   now counted (window._moveSeq); a book that arrives for an earlier move does not take the page.
5. F52 (ClAM): a second move within about 150 ms of a typed address replaced the address's entry. A new move ends a
   jump still under way, and the entry being left keeps that jump's verse.

And, in the same code: a 1 px scroll up from a chapter's first verse named the chapter before (verses rest at up to
about 72.25 px; the tracker's line was at 73 px, now 75).

`tests/browser/verse-address.mjs` has a case for each: on 942c8d3, 20 checks fail (`verse-address-on-942c8d3.txt`);
on the fix, all 110 pass (`verse-address-on-the-fix.txt`).

Seen in the review and left for a later build: with Alma 32:1 at the top, turning on section headings puts it at
130 px and names chapter 31, also on 9d1ddb9 (the place keeper anchors the last verse of chapter 31, whose box ends at
66 px).
