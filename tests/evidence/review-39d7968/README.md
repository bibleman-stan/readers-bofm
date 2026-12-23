# Review of 39d7968: three faults the live site did not have (F79, ClWiki, 2026-12-23)

ClWiki's reviewer (its report and scripts are kept outside this repository) found, on 39d7968 and so on 67ea8e8,
which has the same reader:

1. A "?" in the address (a shared link's `?fbclid=...`, or the `?_=...` of Settings > Refresh): Alma 5:3, Home, Back,
   Ether 3:4 wrote no address, and reload went to the front page. Home drops the "?" part, so Back moved to an address
   that differed with no hashchange to come; the popstate handler waited for one, and the entry was never taken.
2. A second chapter of a book chosen while the book was still arriving: if the later download came first, the earlier one
   then removed that book and put a hidden copy in its place, and its own move had been overtaken, so the page was blank.
3. Right held for 40 chapters and Left for 40: the address stopped for good. writeHash took a new id even when the
   browser dropped the write, so the reader held no entry again.

The fix: Back waits for a hashchange only when the hash itself changed; a download never replaces a copy of the book
already here (unless that is an earlier release's copy and the new one is not), and the move uses it; a dropped write
keeps the entry held, the reader takes the entry it is in when no move of its own is still to come, and the moves of a
held arrow key stay in the entry of the key's first move.

`tests/browser/verse-address.mjs` has a case for each, named F79. Fault 2 is made to happen every time: the test server
sends Alma's headers at once and its text late, 2.5 s for the first download and 0.2 s for the second.

- `verse-address-F79-on-67ea8e8.txt`: 8 checks fail, all three faults at 764 and 420 px.
- `verse-address-F79-on-live-b5cc9f6284.txt`: the "?" and held-key cases pass. The two-chapter case fails there too, but
  differently: live shows Alma 3, the chapter asked for first, not Alma 5, with its text.
- `verse-address-F79-on-the-fix.txt`: all pass.
