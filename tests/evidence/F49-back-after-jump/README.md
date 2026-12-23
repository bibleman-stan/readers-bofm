# Back after a jump to a verse address goes to the chapter, not to where the reader was (found by ClAM in its F42 review)

`node back-after-jump.mjs <reader folder> <764|420> 1`: open Ether 8:13 by its address, then type the address of
2 Nephi 25:23, then Back.

Wrong in 4 of 4 runs (published 5252837 and 9d1ddb9, 764 and 420 px), the same each time:
ether {"hash":"#ether-8-13","len":5,"at110":"8:13"}  jump {"hash":"#2nephi-25-23","len":8,"at110":"25:23"}
back {"hash":"#2nephi-25","len":8,"at110":"25:1"}

One typed address adds three history entries (5 to 8): the reader's own one, then showChapter writes the chapter's
address (`window.location.hash = bookId + '-' + chNum`) and the jump's end writes the verse's address again
(`window.location.hash = lastHashWeSet` in handleHash). Back therefore stops at #2nephi-25 and the chapter's top. A jump
from the verse menu does the same (chapter entry, then verse entry). The intended fix: within a jump, the in-between
writes replace the address (history.replaceState) instead of adding an entry, so each move the reader makes leaves one.

Fixed in the build after 9d1ddb9. A first change (one entry per jump) left Back from a verse-menu or search jump landing
elsewhere: the browser restored a scroll position saved for another layout, and the chapter tracker replaced the address
before handleHash read it. Back and Forward are now placed by the address only, and the entry being left is given the
verse being read. Test and logs: `tests/browser/verse-address.mjs`, `../F48-verse1-address/verse-address-on-*.txt`.
