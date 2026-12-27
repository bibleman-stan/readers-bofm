# F129: a browser command with no answer stops its test and names itself

keys (full run on e13d951) and rapid (full run on 171935e) each waited once until run.sh's 600 s limit with no FAIL line and
nothing to say where: a browser command whose answer never came, which the tests waited for without a limit. Each passed
alone 3 of 3. ClWiki and ClAM asked (2026-12-27) that every browser test stop at once on such a command and name the
command, the step and the time, before the combined release.

Each of the 15 tests in `tests/browser/` now carries, after its imports, the time it started, the last line it printed
(the step) and `cmdLost()`. Where `cmd` waited without a limit (ten tests, switch-fail with its own record of the
command among them), an answer missing for 30 s prints

    STOPPED no reply in 30 s to <command> (<expression or address>) at <seconds> s[, step "<step>"], after: <last line>

stops Chrome and ends the test with exit 1. moves, page-choice and verse-address already gave up after 30 s and stop in
their own catch; their message now names the expression, the time and the last line too.

Shown with `lost_reply.sh`: in a copy of each of ten tests the 40th command is replaced by one Chrome never answers (an
evaluation of a promise that never settles). Every copy stopped as it must, exit 1 in 32 to 39 s, with the line naming
the planted command (`run.log`, `logs/`). The unplanted tests pass in the full run of the commit that brings this.
