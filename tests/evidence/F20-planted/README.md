# F20: each test shown to fail

Ten browser tests had never been shown to fail on any build (finding F20). Each is run here twice on the site of d209fef,
the release live on 2026-12-27: as built (`logs/<test>-plain.txt`, which must pass) and with one fault planted that
breaks only what that test guards (`logs/<test>-planted.txt`, which must fail or stop). `plant.py` plants each fault
and says what it is; `run_plants.sh` makes the work folder as `tests/run.sh` does and runs both. joins is run as well.

While reading the tests for this, six were found that could not fail the run at all: keys, rapid, vm and joins counted
their failed checks and still exited 0, and gear and cmp only printed values. They now exit 1 on a failed check, and
gear's and cmp's values are checks. cmp's column check also read a pair of lines that Compare shows as two (a `.g`
group, one line only while Modern is on) as one line: 22 false differences in 1 Nephi 1 on d209fef, 0 now.

| Test | Fault planted | Plain | Planted |
|---|---|---|---|
| switch | the new worker leaves out the earlier stores' books when it installs, and deletes those stores when it takes over | passes | stops: the worker installs without the saved Omni, so the step that waits for it never comes |
| switch-fail | its own four cases, `switch_fail_planted.sh` (F95) | passes | all four stop or fail as they must |
| page-choice | any front page naming a stamp is shown: broken, mixed or earlier | passes | 6 checks fail |
| cut-page | the worker keeps a front page without checking it whole | passes | stops: the cut page (126,233 bytes, no closing tag) is kept, and offline Alma 32:21 never opens |
| jump-settle | a verse jump is not put right once its smooth scroll is stopped | passes | 2 checks fail |
| keys | Escape on a chapter's verses no longer goes back to the chapter | passes | 22 checks fail, the first that one |
| rapid | the earlier-copy label keeps its search wording when the reader scrolls into another book | passes | 3 checks fail |
| vm | on the Cola pages an opened verse lands under the bar | passes | 8 checks fail, all on Cola; every other version passes |
| gear | the Cola page loses one line break the reader has (Mosiah 2:1) | passes | 1 check fails, naming Mosiah 2:1 in both wordings and nothing else |
| cmp | the Clauses page loses one line break its Compare column has (1 Nephi 1:3) | passes | 2 checks fail, naming Clauses 1:3 in both wordings |
| joins | with Modern on, a joined pair of lines on the Clauses pages shows as two lines again | passes | 1 check fails: 1,346 of 1,346 pairs split |

`logs/first-pass/` is the first run, made with the same release as old and new. cut-page then failed as built, because
no new release arrives. The rerun (`run-2.log`) used the release before, f50b7b7, as `tests/run.sh` does. In the first
pass switch-fail failed once as built: every check passed, but one command was cut off by a page load at 1.2 s ("Inspected
target navigated or closed", step "the site of today"). It passed in the rerun and in the full run on d209fef, so it is
an occasional race in the test. Local paths in the logs are written `<work>`, `<repo>` and `<temp>`.
