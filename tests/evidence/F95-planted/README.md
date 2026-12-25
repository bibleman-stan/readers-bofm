# F95: switch-fail.mjs still fails on planted faults

`bash tests/switch_fail_planted.sh <work>` on 2026-12-25, with the switch-fail.mjs of this commit, alone on the machine.
The work folder was the way-back test of d918fd3: site-v584 (b53f7d1), site-new the way back e322652 (stamp 55a17a5d5a),
site-dbg. Each case starts from site-v584, as switch-fail does by default.

| Case | What was planted | How it came out |
|---|---|---|
| `never.txt` | the new sw.js served without its skipWaiting: the new worker never takes over | 15 of 15 books open offline while it waits; stopped "NOT DECIDED" at 60 s, exit 2 |
| `never-missing-book.txt` | as never, and Jarom taken out of both stores just before the books are opened | FAIL, 14 of 15; then "NOT DECIDED", exit 2 |
| `never-wrong-book.txt` | as never, and Jarom replaced in both stores by an empty page | FAIL, 14 of 15; then "NOT DECIDED", exit 2 |

The first two tries of the book cases did not count: the planting command had a stray bracket and did nothing, and then,
with Jarom gone from the stores, the browser's own cache still answered for it, so 15 of 15 opened. That is why the test
now empties the browser's cache before the books are opened while the new worker waits, in every run, not only in the
planted ones: a book missing from the stores must not be passed on the browser's cache.

`summary.txt` is the runner's own output.
