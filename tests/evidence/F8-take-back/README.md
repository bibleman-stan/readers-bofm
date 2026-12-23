# F8: the steps for taking back a release, tried on a copy (2026-12-23)

The steps are in the repository's `README.md`, "Taking back a release". `take_back_trial.sh` follows them on a new
worktree, with `stamp_top.py` for step 3 (both run from a work folder: `bash take_back_trial.sh <work> <P>`), where P
stands for the published commit and G is 9d1ddb9, the content taken back to. Nothing was published.

| Trial | P | Stamp of the take-back | Time | Log |
|---|---|---|---|---|
| 1 | 942c8d3 | d1158903a1 | 1332 s (steps 1-4: 2 min; the suite: the rest) | `trial-942c8d3.log`, `trial-942c8d3-suite.log` |
| 2 | e507f2f | e2d8c83726 | 1905 s (steps 1-4: 2 min; the suite, run beside another suite: the rest) | `trial-e507f2f.log`, `trial-e507f2f-suite.log` |

Saved books survive the move both times: switch-fail, switch-fail-from-last (books saved under P), page-choice,
cut-page-cut, cut-page-whole and release-check passed, and so did switch, whole, in trial 2 and in the three runs of
trial 1 made alone (41 steps each). Each take-back build's content equals G's, but for
`editions/earlier-releases.json` and the stamped reader files.

What failed, and why:

- verse-address (46 checks in trial 1, 70 in trial 2) and fast-search: they test fixes made after 9d1ddb9 (F48,
  F49, F52, F60, F66; F18), which a take-back to 9d1ddb9 removes. They are meant to fail there.
- switch, trial 1 only: one step, a search result opened by the keyboard, did not settle within the time allowed, in
  2 of 5 runs on the take-back build (`trial-942c8d3-switch.txt`, `trial-942c8d3-switch-again.txt`); it passed in the 3
  runs made alone (`trial-942c8d3-switch-alone-*.txt`) and in trial 2. In the two runs that stopped, the 14 steps
  before it (the update from the last edition before 1830, the saved books kept and checked) had passed, and the
  steps after it did not run. Most likely the old reader's timing, which the take-back brings back with it.
- chapter-address, trial 2 only: stopped at the suite's 600 s limit while another suite ran beside it (alone it
  takes about 330 s); at 764 px it had found 0 of 1195 chapters wrong.

Step 5 of the README says this: the tests that guard saved books must pass; a test of a fix being taken back fails.
