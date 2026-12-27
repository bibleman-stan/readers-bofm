# F20: each test shown to fail

Ten browser tests had never been shown to fail on any build (finding F20). Each is run here twice on the site of d209fef,
the release live on 2026-12-27, starting from the release before it, f50b7b7:
- as built (`logs/<test>-plain.txt`), where it must pass;
- with one fault planted that breaks only what that test guards (`logs/<test>-planted.txt`), where it must fail or stop.

`plant.py` plants each fault and says what it is. `run_plants.sh <repo> <new> <old> <work>` makes the work folder as
`tests/run.sh` does and runs both. joins is run as well. The runner exits 0 only if every run came out as it must and
every fault was planted. A planted run counts as caught only if it exits nonzero, not by a timeout (124) or a
command not found (127), and its log says FAIL or STOPPED (CodBM, after ff1e6bc); every planted log of `run.log` does.
It stops if old and new carry one release stamp, since then no new front page arrives and
cut-page fails as built. `run.log` is the run.

While reading the tests for this, six were found that could not fail the run at all: keys, rapid, vm and joins counted
their failed checks and still exited 0, and gear and cmp only printed values. They now exit 1 on a failed check, and
gear's and cmp's values are checks. cmp's column check also read a pair of lines that Compare shows as two (a `.g`
group, one line only while Modern is on) as one line: 22 false differences in 1 Nephi 1 on d209fef, 0 now. Each of its
two passes must also be in the wording it names, with all 140 comparisons made (7 versions by 20 verses).

| Test | Fault planted | Plain | Planted |
|---|---|---|---|
| switch | the new worker leaves out the earlier stores' books when it installs, and deletes those stores when it takes over | passes | stops: the worker installs without the saved Omni, so the step that waits for it never comes |
| switch-fail | its own four cases, `switch_fail_planted.sh` (F95) | passes | all four stop or fail as they must (`logs/switch-fail-planted-cases/`) |
| page-choice | any front page naming a stamp is shown: broken, mixed or earlier | passes | 6 checks fail |
| cut-page | the worker keeps a front page without checking it whole | passes | stops: the cut page (no closing tag) is kept, and offline Alma 32:21 never opens |
| jump-settle | a verse jump is not put right once its smooth scroll is stopped | passes | 2 checks fail |
| keys | Escape on a chapter's verses no longer goes back to the chapter | passes | 22 checks fail, the first that one |
| rapid | the earlier-copy label keeps its search wording when the reader scrolls into another book | passes | 3 checks fail |
| vm | on the Cola pages an opened verse lands under the bar | passes | 8 checks fail, all on Cola; every other version passes |
| gear | the Cola page loses one line break the reader has (Mosiah 2:1) | passes | 1 check fails, naming Mosiah 2:1 in both wordings and nothing else |
| cmp | the Clauses page loses one line break its Compare column has (1 Nephi 1:3) | passes | 2 checks fail, naming Clauses 1:3 in both wordings |
| joins | with Modern on, a joined pair of lines on the Clauses pages shows as two lines again | passes | 1 check fails: 1,346 of 1,346 pairs split |

The runner's own checks, asked for by CodBM in the review of the first version, are in `logs/runner-checks/`:
- `same-release.log`: d209fef as both old and new stops with exit 2 before any test;
- `clean-copy-faulty.log`: a clean copy that already carries gear's fault makes the plain run fail, and the runner exits 1.

`logs/first-pass/` is an earlier run with one release as old and new: cut-page failed as built. In that pass switch-fail
also failed once as built: every check passed, but one command was cut off by a page load at 1.2 s ("Inspected target
navigated or closed", step "the site of today"). It passed when run again and in the full run on d209fef. A timing race
fits, but the cause is not shown; it stays with F96.

Load during the run: another partner's check ran beside it at lowest priority from 01:39 to 01:49 local (about one core
of eight), and a file search ran at about 01:58 to 02:00. Every run came out as it must. Local paths in the logs are
written `<work>`, `<repo>` and `<temp>`.
