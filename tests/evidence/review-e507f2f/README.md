# Review of e507f2f: Intro and history faults F74, F75, F76, and the live site's record (2026-12-23)

ClWiki's and ClAM's reviews of e507f2f found more faults in moving between the introductions, the front page and a
book with Back and Forward: F74 (a view left on screen under another, or none; and the Intro Back button giving a
blank page), F75 (an address missing or doubled in the history) and F76 (the front page left by an arrow key or a
swipe). `tests/browser/verse-address.mjs` has a case for each, and `tests/browser/moves.mjs` tries every short
sequence of moves, so the same kind of fault is found wherever it occurs and not only in the reported case.

- `verse-address-F75-F76-on-e507f2f.txt`: the new cases on e507f2f, 12 failed.
- `verse-address-F75-F76-on-live.txt`: the same cases on the live site (dab2973025), 6 failed. Live keeps the address
  in these cases but adds an entry too many, and leaves the front page on an arrow key or a swipe.
- `moves-on-live-dab2973025.txt`: moves.mjs on the live site, run directly (not through `run.sh`, so not cut at 600
  s): six groups, 1,958 sequences, 12,083 checks, 2,030 failed. The groups took 340, 409, 224, 576, 774 and 79 s.
  The commonest failures: not one view shown, more than one entry for one move, and Back not where it was. These
  are the live site's own faults. They are the baseline that the fix build is measured against, and the reason the
  suite's moves groups fail on any build whose reader code is the live one.
