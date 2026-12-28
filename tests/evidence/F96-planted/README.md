# F96: one command cut off by the old page reloading itself is forgiven, and only that one

`browser/switch-fail.mjs` stopped once with "Inspected target navigated or closed" in its first step, "the site of
today", while the old v584 page loaded itself again (see `../F95-planted/README.md`, `stale-page.txt`). The test now
forgives one such cut in a run, and only when all of these hold: the command is a `Runtime.evaluate` of the step "the
site of today", it was cut off by a navigation ("navigated or closed"), and its own tab's top frame asked to reload
(`Page.frameRequestedNavigation`, reason `reload`) at most 2 s before the cut. It prints the forgiven cut and the reload.
Any other cut is a script error, and the run fails.

The first version (bb6601c) forgave a cut beside any load of that tab within 2 s either way; CodBM's review found it
forgave an unrelated link load 1.9 s after the cut. `JUDGE_TEST=1 node tests/browser/switch-fail.mjs` now runs the rule
on ten made-up cases with no browser (`judge.txt`); with bb6601c's rule put back, 4 of them fail
(`judge-old-rule-planted.txt`).

Runs of 2026-12-28 with the switch-fail.mjs of this commit, alone on the machine. The work folder held site-v584
(b53f7d1), site-new and site-dbg (site-new with Enos's title changed), and site-old (932c3a2, stamp eee1d8222e).

| Log | Run | How it came out |
|---|---|---|
| `switch-fail-1.txt` to `-3.txt` | plain, from site-v584 to site-new (the next build's site, stamp 11da07d843) | all passed, three of three; no cut, so nothing forgiven |
| `switch-fail-from-last.txt` | from site-old to site-new, here the site of the next build with Modern table 10 (stamp 11da07d843), which differs from site-old | all passed |
| `planted.txt` | `bash tests/switch_fail_planted.sh <work>`: the judge's ten cases, then eight browser cases | "the judge's ten cases and all eight planted cases came out as they must" |
| `out-planted/judge.txt` | the rule on ten made-up cases: a reload 0.1 s before; an unrelated load 1.9 s after; a reload 1.9 s after; a reload 2.1 s before; another kind of load before; the other tab; a frame inside the page; another command; another step; two cuts | all ten as they must |
| `out-planted/never.txt`, `never-missing-book.txt`, `never-wrong-book.txt` | the four F95 cases, as before | stopped "NOT DECIDED", exit 2; the book cases also FAIL 14 of 15 |
| `out-planted/stale-page.txt` | | FAIL "a page that changed without a new release is renewed in the store", exit 1 |
| `out-planted/cut-today.txt` | the page reloads itself once while a command of "the site of today" waits | "forgiven (F96)" printed, "script errors: none", all passed, exit 0 |
| `out-planted/cut-today-twice.txt` | twice there | the old page's own reload at 0.4 s forgiven (the F96 case itself), both planted cuts script errors; 1 FAILED, exit 1 |
| `out-planted/cut-elsewhere.txt` | once, in "after the takeover" | a script error; 1 FAILED, exit 1 |
| `out-planted/cut-navigate.txt` | once in "the site of today", by `location.href=...`, a load that is not a reload | a script error; 1 FAILED, exit 1 |

A first from-last run did not count: its site-new was built before Modern table 10 was committed, so it was the same
site as site-old, and the update it waited for never came ("STOPPED timeout the failed step"). It was rerun with the
site of that build.
