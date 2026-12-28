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
