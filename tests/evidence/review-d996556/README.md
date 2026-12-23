# Review of d996556: two faults (F81, ClWiki; F83, ClAM; 2026-12-23)

1. F81 (ClWiki's reviewer): at Alma 5:3, Ether 3:4 asked for with Ether's text late, then a book's introduction, then
   its Back after Ether came: Ether 1, not 3:4. The introductions stop the move that was bringing Ether, so the chapter it
   was going to was never recorded, and Back used `currentChapterMap[currentBook] || 1`. Live shows Ether 3:4 here (under
   `#ether-3`); d996556 was worse.
2. F83 (ClAM, atu-method reviews/2026-12-23-site-d996556/query.mjs): open `/?fbclid=abc`, Alma 5:3, Ether 3:4, Home, Back.
   Home writes `/` over Ether's entry, so Back changes both the "?" part and the hash; Chrome sends no hashchange then
   (it does only when the hash alone changes), and the popstate handler waited for one for good: no address was written
   again. Live fails the Back too (it shows Ether 3) but writes the next address.

The fix: switchBook records the verse a jump is going to; while the book asked for has not been shown, the
introductions' Back makes that jump again, in its own entry, and the chapter grid's highlight uses the same chapter.
The popstate handler waits for a hashchange only when the hash changed and the rest of the address did not (ClAM's
repair, checked against the rule above).

Every other `currentChapterMap[...] || 1`: backToReading uses it only once the book was shown; floatNavPrev, floatNavNext
and the swipe are guarded by readerMove, which does nothing while a book arrives or none is shown.

`tests/browser/verse-address.mjs` has a case for each, named F81 and F83 (`ONLY=F8`). Results here:
on d996556 6 FAIL (both cases, both widths); on live b5cc9f6284 2 FAIL (F83's Back, both widths); on the fix all pass.
