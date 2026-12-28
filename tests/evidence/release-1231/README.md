# Release 12-31: four repairs, each shown to fail on the live site first

The live site when these were written was 83cc8dc (the reader of 5b26201). Each fault has a case of its own; each case
fails on 83cc8dc and passes on its repair. The reviewers' reports are kept outside this repository.

| Finding | Fault | Case | On 83cc8dc | On the repair |
|---|---|---|---|---|
| F82 | a copy of a verse with no height (a book's first download kept hidden) earlier in the page was the verse a jump went to | verse-address, "F82: a hidden copy of a verse earlier in the page" | `f82-live-83cc8dc.txt`: 2 checks fail (at 32:20, address 30:5) | `f82-fix-253961c.txt` |
| F61 3b | Back after a typed address went to where the page had opened, not the verse being read | verse-address, "F61 3b: read on, a typed address, Back" | `f61-live-83cc8dc.txt`: 2 checks fail (Back went to 32:5) | `f61-fix-49c73a5.txt` |
| F61 4 | keys typed in the first 200 ms after search opens were lost: the panel script focused the overlay | verse-address, "F61 4: keys typed 0/100/200/1500 ms after search opens" | the same log: 6 checks fail (at 0, 100 and 200 ms, nothing kept) | the same log |
| F93 | a wheel scroll during a verse jump left the address and the top bar on the chapter jumped to | jump-settle, the F93 case | `f93-jump-settle-live-83cc8dc.txt`: 1 check fails (shown 7, bar 8) | `f93-jump-settle-fix-aa307e7.txt` |
| F138 | a scroll while the book above came late was undone when that book was put in front | verse-address, "F138: a wheel scroll while the book above comes late" | `f138-live-83cc8dc.txt`: 2 checks fail (312 px back to 392) | `f138-fix-4659c84.txt` |

F61 3b's first repair (d160b0d) passed its own case but broke four others in verse-address: Back or Forward to a chapter
link's entry wrote its verse 1 (#helaman-9-1, #enos-1-1). Only the F61 cases had been run on it. The whole file's run
on the F138 build found it (`verse-address-on-aa307e7-plus-f138.txt`, 4 fail). 4659c84 repairs it: the verse kept in an
entry is used only where it is not where the address goes itself. `verse-address-4659c84.txt`: 180 checks, all pass.

## CodBM's NO on d2fb3ef: two F61 faults left

CodBM found both in Chrome at 390 and 764 px, and both have cases here:

1. A scroll made while a jump settles was never kept: the save, 300 ms after a scroll, returned while the jump was
   pending and was not tried again. Case "F61 3b: read on while a jump settles, an address, Back": #alma-32-5 typed,
   the wheel toward 32:12 while the jump is pending, #ether-12-27, Back. On 4659c84 Back gives 32:5.
2. 4659c84's exemption, that an entry kept at verse 1 stays a chapter's, is wrong where the chapter's opening is above
   its verse 1. Case "F61 3b: a chapter whose opening is above its verse 1 (Isaiah notes)": notes on, #2nephi-17, the
   wheel 466 px (638 at 420 px) down to 17:1, #ether-12-27, Back. On 4659c84 Back gives the opening, with no verse at the line.

The repair: an entry keeps the verse being read only once the reader has scrolled by their own hand in it (the wheel,
a touch moving, a scrolling key, the scrollbar). A chapter only landed on keeps none and stays a chapter's, and the
exemption is gone. The save waits while a jump is pending. F61 3b's first case now reads on with the wheel, not scrollBy.

CodBM also asked for F138's other path, where the book above was loaded before and is hidden and is put in front at once
(loadBook's useLoaded). Case "F138: the book above loaded before and hidden": Alma 5, #ether-1, #helaman-1-1, a 1 px
scroll. Chrome's own scroll anchoring held the text in place even with the page's correction taken out, so the case
turns it off, as Safari has none. With the edge() call in useLoaded removed (a plant) the verse in view drops by
Alma's height. On live it passes: there the book is put in at once, so the old measure was right.

- `f61-later-cases-on-4659c84.txt`: 4 checks fail (each case at both widths).
- `f138-hidden-book-planted.txt`: 2 checks fail (291 px to 437,328 px).
- `verse-address-repair.txt`: the whole file on the repair, all pass.

## CodBM's NO on 4eb4f77: a key in a panel

With the Isaiah notes on, CodBM opened 2 Nephi 16, went to #2nephi-17, opened search at once and pressed ArrowDown in
its box. Then it closed search, went to Ether 12:27 and pressed Back. Verse 1 came back at the line (112 px), where
before it had stood a screen down (578 px at 764, 792 at 390). The key had counted as the reader's own scroll, and
the landing's save, 300 ms after its scroll, then kept verse 1. Case "F61 3b: a key in the search box is not a scroll
of the reader": the key comes 60 ms after search opens, within that 300 ms (at 400 ms the case passed on 4eb4f77). The
repair: input inside a panel (each is role="dialog") or a text field does not count.

- `f61-panel-key-on-4eb4f77.txt`: 2 checks fail (verse 1 at 0 px from the line after Back, 466 and 638 before).

## fast_search.py after F61 4

The full run on c184a84 stopped fast_search.py (CodBM's F18 test) with "Opening callback changed". It held search's
opening callback by its 260 ms delay, and F61 4 took that callback out. Only tests/browser/ had been run on the F61
commits. The test now holds every timer openSearch schedules, whatever its delay, and runs them after the fast input.

- `fast-search-83cc8dc.txt` and `fast-search-c184a84.txt`: PASS.
- `fast-search-planted-late-history.txt`: c184a84 with `setTimeout(renderRecentSearches, 300)` added to openSearch:
  FAIL, search overwritten.
