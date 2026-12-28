# F96: one command cut off by the old page loading itself is forgiven, and only that one

`browser/switch-fail.mjs` stopped once with "Inspected target navigated or closed" in its first step, "the site of
today", while the old v584 page loaded itself again (see `../F95-planted/README.md`, `stale-page.txt`). The test now
forgives one such cut, and only when all of these hold: the step is "the site of today", the command was cut off by a
navigation ("navigated or closed"), and the same tab asked to load itself (`Page.frameRequestedNavigation`) within 2 s.
It prints the forgiven cut and the load beside it. Any other cut is a script error, and the run fails.

Runs of 2026-12-28 with the switch-fail.mjs of this commit, alone on the machine. The work folder held site-v584
(b53f7d1), site-new and site-dbg (site-new with Enos's title changed), and site-old (932c3a2, stamp eee1d8222e).

| Log | Run | How it came out |
|---|---|---|
| `switch-fail-1.txt` to `-3.txt` | plain, from site-v584 to site-new (the site of 932c3a2) | all passed, three of three; no cut, so nothing forgiven |
| `switch-fail-from-last.txt` | from site-old to site-new, here the site of the next build with Modern table 10 (stamp 11da07d843), which differs from site-old | all passed |
| `planted.txt` | `bash tests/switch_fail_planted.sh <work>`: seven cases | "all seven planted cases came out as they must" |
| `out-planted/never.txt`, `never-missing-book.txt`, `never-wrong-book.txt` | the four F95 cases, as before | stopped "NOT DECIDED", exit 2; the book cases also FAIL 14 of 15 |
| `out-planted/stale-page.txt` | | FAIL "a page that changed without a new release is renewed in the store", exit 1 |
| `out-planted/cut-today.txt` | the page reloads itself once while a command of "the site of today" waits | "forgiven (F96)" printed, "script errors: none", all passed, exit 0 |
| `out-planted/cut-today-twice.txt` | twice there | the first forgiven, the second a script error; 1 FAILED, exit 1 |
| `out-planted/cut-elsewhere.txt` | once, in "after the takeover" | a script error; 1 FAILED, exit 1 |

A first from-last run did not count: its site-new was built before Modern table 10 was committed, so it was the same
site as site-old, and the update it waited for never came ("STOPPED timeout the failed step"). It was rerun with the
site of that build.
