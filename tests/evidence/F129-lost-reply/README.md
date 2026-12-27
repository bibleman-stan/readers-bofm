# F129: a browser command with no answer stops its test and names itself

keys (full run on e13d951) and rapid (full run on 171935e) each waited once until run.sh's 600 s limit with no FAIL line and
nothing to say where: a browser command whose answer never came, which the tests waited for without a limit. Each passed
alone 3 of 3. ClWiki and ClAM asked (2026-12-27) that every browser test stop at once on such a command and name the
command, the step and the time, before the combined release.

Each of the 15 tests in `tests/browser/` now carries, after its imports, the time it started, the last line it printed
(the step) and `cmdLost()`. In all 15, an answer missing for 30 s prints

    STOPPED no reply in 30 s to <command> (<expression or address>) at <seconds> s[, step "<step>"], after: <last line>

stops Chrome and ends the test with exit 1 (switch-fail adds its step, page-choice its case). Twelve tests had no limit;
moves, page-choice and verse-address gave up after 30 s, but their until() caught that and polled on in silence (CodBM's
review of the first version). Exiting at once skips a test's own cleanup: Chrome is stopped, but its temporary profile
may stay in the system temp folder, as when run.sh's limit stops a test. Why keys and rapid lost an answer is not known;
the next time, the line names the command.

Shown with `lost_reply.sh`: in a copy of each of the 15 tests the 40th command is replaced by one Chrome never answers
(an evaluation of a promise that never settles). Every copy must stop with exit 1 within 90 s and the line naming the
planted command (`run.log`, `logs/`). The unplanted tests pass in the full run of the commit that brings this.
