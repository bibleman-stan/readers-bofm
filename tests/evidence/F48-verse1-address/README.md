# After a jump to a chapter's first verse, the address names the chapter before (found by CodAM in its F42 sweep)

`node verse1-address.mjs <reader folder> <764|420> <cpu slowdown>`: front page, Alma, 32, verse 1, then the Lines
button (or, with ACT=scroll, a one-pixel scroll). It prints the address, the top-bar chapter, the verse at 110 px and
the top of #ch-alma-32, after the jump and after the action.

- Lines button: wrong in 24 of 24 runs (`lines-24-runs.log`), on the published 5252837 and on 9d1ddb9 alike, at 764 and
  420 px, at normal speed and 4x slower. After the jump: #alma-32-1, bar 32, chapter 32 begins at 72 px. After Lines:
  #alma-31, bar 31, verse 32:1 still at 110 px, chapter 32 beginning at 69-70 px.
- One-pixel scroll (ACT=scroll) on 9d1ddb9: the same at 764 and 420 px (#alma-31, bar 31, chapter 32 at 71 px).
- Cause: onScrollUpdateChapter (editions/reader.html) counts a chapter as shown only when its top is at or above
  52 + 1 px, but a verse jump places the verse at 72 px, so the first verse's chapter begins about 70 px down. The
  jump writes the verse address itself (the tracker is skipped while the jump is pending); the next tracker run,
  after any scroll or view switch, names the chapter before.
- Not part of F42: the fix changes reader.html, so it needs its own build and review.

Fixed in the build after 9d1ddb9 (editions/reader.html, F48 and F49), tested by `tests/browser/verse-address.mjs`:
46 checks fail on 9d1ddb9 (`verse-address-on-9d1ddb9.txt`), all pass on the fix (`verse-address-on-the-fix.txt`);
the whole suite on that build: `../suite-run-d6f7637.log`.
