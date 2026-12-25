# F95: switch-fail.mjs still fails on planted faults

`bash tests/switch_fail_planted.sh <work>` on 2026-12-25, with the switch-fail.mjs of this commit, alone on the machine.
The work folder held site-v584 (b53f7d1), site-new 6eacced (the site of d918fd3, stamp 8fe1bb05dc) and site-dbg. Each
case starts from site-v584, as switch-fail does by default.

| Case | What was planted | How it came out |
|---|---|---|
| `never.txt` | the new sw.js served without its skipWaiting: the new worker never takes over | 15 of 15 books open offline while it waits; stopped "NOT DECIDED" at 60 s, exit 2 |
| `never-missing-book.txt` | as never, and Jarom taken out of both stores just before the books are opened | FAIL, 14 of 15; then "NOT DECIDED", exit 2 |
| `never-wrong-book.txt` | as never, and Jarom replaced in both stores by an empty page | FAIL, 14 of 15; then "NOT DECIDED", exit 2 |
| `stale-page.txt` | the takeover as usual; just before going offline, the changed Enos page replaced in the store by the one before it | "offline after that" ok; FAIL "a page that changed without a new release is renewed in the store", exit 1 |

The first tries of the book cases did not count: the planting command had a stray bracket and did nothing, and then,
with Jarom gone from the stores, the browser's own cache still answered for it, so 15 of 15 opened. That is why the test
now empties the browser's cache before every opening offline (the books while the new worker waits, Alma after the
takeover, the changed Enos page), in every run, not only in the planted ones: the stores must answer, not the browser's
cache. ClAM found the same for the Enos check (atu-method reviews/2026-12-25-f95).

`stale-page.txt` also has a command cut off at 0.5 s, in the first step, and its page loads show why: tab a loaded `/`
at 0.4 s and again at 0.8 s, with no navigation by the test between them, so the old page loaded itself again (F96).

`summary.txt` is the runner's own output.
